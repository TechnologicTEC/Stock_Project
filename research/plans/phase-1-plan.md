<!-- Copied into the repo on 4 Dec 2026 from the planning session.
     Approved by the owner on 4 Dec 2026 with the five changes and the additions it already contains.
     The task list at the end was added on the same day. Progress against it is in
     research/HANDOFF.md and research/LOG.md. -->

# Phase 1 plan: build the Factor Lab

## Context

Phase 0 is accepted. Phase 1 builds the one shared research tool every later
workstream uses (`research/lab/`), proves it gives the same answers as the
numbers we already have, and then runs the one-time 2016-2021 test.

**The Phase 1 gate (PROGRAM.md Section 5):** the lab reproduces the monthly
validation's IC and t within noise, then reports the survivorship-corrected
numbers.

**Decided by the owner on 4 Dec 2026, before this plan:**

1. Time splits stay as written: discovery Jan 2016 to Oct 2021 (70 months),
   validation Nov 2021 to May 2024 (31), lockbox from Jun 2024 (30 on 3 Dec).
2. The lockbox grows with each finished month until the Phase 3 freeze.
   Months after the freeze are live-forward data.
3. A month counts in a split only if its whole holding period ends before the
   next split starts. Otherwise it is dropped, not moved.

**Added by the owner the same day, a sequencing rule:**

4. Discovery (2016-2021) is also the WS00-H2016 period. A workstream measures
   what a feature adds beyond the existing factors, so any discovery run would
   compute the existing score on those dates. So **WS00-H2016 runs once, as
   soon as the lab reproduces the Phase 0 baseline and the owner says go, and
   before any workstream or other analysis touches a return dated before
   September 2021.** The lab enforces it in code.

How I will build rule 4:

- **One door for returns.** Every forward return comes from one function. It
  refuses any return whose holding period starts before 1 September 2021
  while the registry's `WS00-H2016` entry still says `result: not run`. A
  workstream cannot get round it by skipping the harness.
- **One key.** The WS00-H2016 run itself is the only thing allowed through,
  in a named mode the lead uses after the owner's go, the same way the lockbox
  mode works.
- **Prices yes, returns no.** Before the test, the lab may pull and check
  2016-2021 prices and filings and count coverage (the test's own gates need
  that and read no return). It builds no forward return for those dates.
- **Tests for the lock:** refused while "not run"; allowed once a result is
  recorded; refused again if the registry entry is missing or unreadable.
- **How I read "before Sep 2021".** One lock date, 1 September 2021, for both
  indexes. One exception that is already in the registry: reproducing the
  stored S&P 400 result uses its own window, which starts 28 July 2021. Those
  five weeks were measured long ago. Say if you want that read differently.

**Approved by the owner on 4 Dec 2026 with five changes** (each is marked "change
N" below) and two choices: storage is Parquet with pandas; `statsmodels` and
`matplotlib` go in a research-only requirements file.

## Where the work happens

- New branch `research/phase-1`, cut from `main` (`49d6c4f`), in its own
  working copy `.claude/worktrees/research-phase-1`. The main folder's branch
  is never switched.
- Code and tests live in the working copy. Data stays where it is, in the main
  folder's `research/data/` (git-ignored, 719 MB raw). The lab reads it through
  one path setting. New panels are written there too. No tracked file in the
  main folder is touched.
- Every script starts with `research/lab0/guard.use_scratch()`. The first
  thing I show you is the proof that a run from the working copy is on the
  scratch database and not production.

## The steps

**Step 1. Paperwork, no code.**
- Write today's four decisions into PROGRAM.md 6.3, the registry
  (`phase_1_plan_items`, and the sequencing rule under `phase_1_conventions`
  and `WS00-H2016`), `CHANGELOG.md` and `LOG.md`. Commit.
- **Change 5.** The pre-September-2021 rule also goes into `CLAUDE.md`, into
  prompt 11.2 of PROGRAM.md (the workstream kickoff), and into the red team's
  checklist (PROGRAM.md Section 7 and prompt 11.3). These land on the
  `research/phase-1` branch. **The owner, 4 Dec:** the `CLAUDE.md` rule also goes
  on its own small branch cut from `main`, shown to him before merge.
- Save the task-by-task build plan as `research/plans/phase-1-plan.md`.
- A one-page design record for the lab, with the two choices as decided:
  - **Storage:** Parquet files read with pandas and pyarrow (both installed).
  - **Libraries:** `statsmodels` and `matplotlib` in
    `research/requirements.txt`, so the website's install does not change.
    I install them on this PC only.

**Step 2. Build the lab, test-first** (tests in `tests/research/`). `lab0` is
not edited, so every Phase 0 number still rebuilds. The lab imports what it
reuses.

| Piece | What it is | Reuses |
|---|---|---|
| Calendar and splits | **One shared month-end calendar for both indexes (plan item 2).** The three splits, the boundary rule, the lockbox refusal and the pre-September-2021 lock (rule 4), in code. Prints the exact months per split per holding period | `lab0/returns.month_starts` |
| Universe table | Members on each date back to 2016, keyed on SEC company number. Sector, market cap, dollar volume, stale-price flag. **Change 2:** the 25 unresolved S&P 400 rows (420 names against 400) are resolved before the test, and the 2016 member counts are reported against the gate (within 5 of 500, within 12 of 400). Any row I cannot resolve is named | `lab0/membership`, `identity` |
| Sectors | **Change 3: one source for every name, SEC industry codes, mapped once** in one tested table. The Finnhub buckets are kept only to reproduce platform numbers. I report how often the two disagree, overall and by sector | `lab0/sectors` |
| Prices and returns | Daily bars from 4 Jan 2016. **A series is used only if it passes the identity rule (plan item 3).** Forward returns at 21, 63, 126, 252 trading days, against the equal-weighted index and the sector, with the delisting rule | `lab0/past_prices`, `returns`, `splits` |
| Fundamentals | The existing SEC filing pipeline, by acceptance time | `lab0/edgar_raw`, `load`, `rebuild` |
| Market cap | **From a share count dated at the as-of date (plan item 1).** Phase 0's version is kept beside it, because the 2016-2021 test is registered on Phase 0's version | `lab0/market_cap` |
| Feature interface | `compute(panel, as_of)` plus its label (id, inputs, lag rule, expected sign, paper). The four existing factors are wrapped first, calling the engine's own functions | `lab0/rebuild` |
| Harness | `evaluate(feature, config)` writes every Section 6.2 metric as Markdown and JSON. Refuses lockbox dates. Student's t at the number of independent dates, never 1.96 | `lab0/stats`, `engine.screener_validation.t_critical` |
| Registry tools | Checks each registry file's shape and adds up the program's test count | PyYAML (installed) |

**Change 1: dividends back to January 2016, checked before the test.** The
test is registered on total return. I check the saved files first, then a
sample fixed by rule before any price is asked for: members whose own SEC
filings report a dividend per share in 2016. Alpaca's adjusted prices must
show each of those dividends. This reads dividend amounts, not returns. If
any are missing I stop and bring you the options.

**A question change 3 raises, for you before the test.** The 2016-2021 test
is registered on Phase 0's score, and Phase 0 used the Finnhub buckets. Names
that left before 2021 have no Finnhub bucket. I will measure the disagreement
first, then ask you which the test uses: Finnhub where we hold it and the SEC
code elsewhere, or the SEC code for every name (a recorded change to the
registration, made before the run).
**The owner's lean (4 Dec, not yet confirmed):** Finnhub where held and SEC codes
elsewhere, with the fallback share reported. He confirms after seeing the
disagreement numbers.

Two more things inside Step 2 come back to you before I go on:
- **The share-count rule.** 19% of names have no count under the engine's tag
  and 13 to 15% of name-dates use one over 400 days old (report, Section 4.5).
  I will measure what other filing tags and a maximum age would cover, show
  you the coverage, and you pick the rule.
- **Any new data pull.** The 2016-2021 members need prices (Alpaca, read-only)
  and filings (SEC, 0.11 s apart, saved once). Before the first call I give
  you the count of names, the number of calls and the time it takes. **No
  Finnhub call is planned.** Sectors come from the SEC industry code (change
  3); I report how many names that covers.

**Step 3. Gate checks, on 2021-26 only.** Tolerances are fixed here, before
anything runs:

| Check | Must match | Tolerance |
|---|---|---|
| Stored monthly validation | S&P 500 IC +0.050, t 2.05. S&P 400 IC +0.015, t 0.72 | IC within 0.005, t within 0.30 (the WS00-G2 rule) |
| Phase 0 baseline, from the saved panels | S&P 500 +0.0274 (t 1.80). S&P 400 +0.0226 (t 1.66) | Exact to the report's rounding |
| Planted lookahead (change 4) | A feature built from the next month's return, mixed with noise | The alarm must trip. **Threshold fixed now: an average IC of 0.10 or more, either sign, at any holding period** |
| Lockbox | A new feature asked for a June 2024 date | Refused |
| Pre-September-2021 lock | Any return starting before 1 Sep 2021 while WS00-H2016 is "not run" | Refused |
| Calibration (change 4) | 400 random features, 1-month returns, validation months, S&P 500, one fixed seed written down before the run | **12 to 29 of the 400 clear the bar** (3.0% to 7.25%). Expected 20 |

| Calibration at 63 days (added by the owner, 4 Dec) | The same 400, plain and sticky, 63-trading-day returns sampled monthly, same seed rule | **12 to 29 of the 400**, for each. Overlapping returns are where a t-statistic is most likely to be off |

Written before the run: at 63 days the plain (re-drawn each month) features
may land under 12. Their monthly ICs do not overlap even when the returns do,
so the overlap correction is stricter than it needs to be for them. The
sticky features are the real test of the correction. Both counts are reported
for the platform's t and for the Newey-West t. Outside the range either way,
I stop and bring it to you.

Where the two change-4 numbers come from:

- **12 to 29.** If the bar is honest, 5% of pure-noise features clear it: 20
  of 400, give or take 4.4. A correct harness lands in 12 to 29 on 96% of
  seeds (binomial, 400 at 5%, computed 4 Dec). The seed is fixed first, so it
  cannot be re-drawn until it passes. The same 400 are also run as "sticky"
  features (one random value per name, held all period), which is closer to a
  real factor. Same range. If either lands outside, I stop and bring it to you.
- **0.10.** PROGRAM.md Section 1 calls +0.02 to +0.05 good for one factor and
  +0.05 to +0.08 excellent for a combined model. For scale: the largest IC in
  the Phase 0 report's monthly factor table is +0.0407, and the stored 91-day
  composite is +0.050. A report at 0.10 or more is stamped "suspect: treat as
  a bug until explained" and cannot be recorded as tested until the lead
  clears it.
- **What the alarm cannot catch:** a small leak, say 0.03. The guard for that
  is structural: a feature is handed only the rows dated at or before its
  as-of date, and a feature that asks for a later row gets an error. That is
  tested too.

If one fails I stop and bring you what failed. Then I report and wait.

**Step 4. The one-time 2016-2021 test (WS00-H2016, plan item 4).** Exactly as
registered, on Phase 0's definition of the score. It comes straight after
Step 3 passes, before Step 5 and before any workstream opens. Until its result
is recorded, the lab hands out no return dated before September 2021 (rule 4).
- Before it: the dividend check (change 1), the S&P 400 rows resolved and the
  2016 member counts (change 2), and your answer on the sector source.
- Then the checks that read no return: member counts, the 90% coverage gate,
  the valuation and momentum comparability limits. I report those.
- You say go. It runs once. The result is written to the registry whatever it
  is. If a gate fails it is reported as "not run", with the reason.

**Step 5. Corrected numbers and the freeze (plan item 5).**
- Register, then measure, the existing score on the shared calendar with the
  as-of share count, both indexes. This is the second half of the gate.
- Register the full-history backtests of the three score bots (the test's
  registration says they wait for it). Running them is your call then.
- Propose the `evaluate-factor` skill from Section 6. You see it before it is
  saved.
- Lab README, `HANDOFF.md`, and the gate report
  `research/reports/01-factor-lab.md`.
- Freeze PROGRAM.md Section 6, with a `CHANGELOG.md` entry. After that a
  protocol change needs your written approval.

## Where I stop for you

1. The scratch-database proof and the design record (storage, libraries).
2. The share-count rule.
3. Before any new data pull.
4. The dividend check, the S&P 400 member counts, and the sector question.
5. The gate results.
6. The 2016-2021 test: before the run, and with the result.
7. The corrected numbers, the skill, and the freeze.

I commit after each decision you make, or when you ask. No Claude
attribution. No push. Nothing to `main`.

## What I will not do

- Change production code, schema, bots, schedules or production data.
- Write to production. Reads go through `research/lab0/prod_read.py` only, and
  never the `fundamentals_cache` table whole.
- Call Finnhub without asking first with a call count, a pace of at most 30 a
  minute and a time window away from the live jobs.
- Place, cancel or change any Alpaca order.
- Compute any new feature's result on lockbox dates.
- Compute or read any return dated before September 2021 until WS00-H2016's
  result is recorded, other than in that one run.
- Publish anything per account, or push the `research/phase-0-archive` tag.
- Edit the Phase 0 report without then running
  `research/workstreams/ws-00/check_report_numbers.py` from the main folder. If
  a check fails I stop and bring it to you.

## How it is checked

- `python -m pytest tests/research -q` after every change (275 passed, 3
  skipped on 4 Dec 2026, before any lab code), and the whole suite before each commit.
- The Step 3 table, with the script and result file behind every number.
- Every data build prints rows in, rows out, and what is missing by date and
  by sector.
- `guard.assert_scratch()` at the top of every run.

## Task list (added 4 Dec 2026)

Each task is test-first: the failing test, then the code, then the research
tests, then the next task. Tests go in `tests/research/`. Code goes in
`research/lab/`. "STOP" means the work waits for the owner.

**Step 1. Paperwork.**

| # | Task | State |
|---|---|---|
| 1.1 | Working copy `research/phase-1`; proof that a run there is on the scratch database | Done 4 Dec |
| 1.2 | Decisions into PROGRAM.md 6.3, prompts 11.2 and 11.3, the red team's checklist, the registry, `CHANGELOG.md`, `LOG.md` | Done 4 Dec |
| 1.3 | The rule in `CLAUDE.md`, here and on its own branch `claude-md-h2016-rule` for `main` | Done 4 Dec; the small branch was merged into `main` on the owner's word the same day (`c3461ad`), not pushed |
| 1.4 | Gate checks pre-registered with their tolerances: `research/registry/phase-1.yaml` | Done 4 Dec |
| 1.5 | Design record `research/lab/ADR-001-factor-lab.md`; `research/requirements.txt` | Done 4 Dec |

**Step 2. Build.** In this order, because each needs the one before.

| # | Task | Tests that come first |
|---|---|---|
| 2.1 | `lab/paths.py`: one setting for where the data is | Default is the repo's own folder; the setting moves it; a missing folder is an error, not an empty answer. **Done 4 Dec** |
| 2.2 | `lab/calendar.py`: the shared month-end calendar; the three splits; the boundary rule; the growing lockbox | Month counts per split and per holding period match a hand count; a return crossing a boundary is in neither split. **Done 4 Dec** |
| 2.3 | `lab/locks.py`: the lockbox refusal and the pre-September-2021 lock, read from the registry | P1-G5 and P1-G6 as registered, including the unreadable-registry case. **Done 4 Dec** |
| 2.4 | `lab/sectors.py`: SEC industry code to sector, one table | Every code in the saved filings maps or is listed as unmapped; disagreement with Finnhub counted. **Done 4 Dec** |
| 2.5 | **Sector numbers to the owner.** How often the two sources disagree, and the share of names on the fallback | **STOP: the owner confirms the test's sector source**. **Decided 4 Dec:** the Phase 0 baseline's sectors exactly (Finnhub where held, Phase 0's fallback elsewhere, biotech quirk included) |
| 2.6 | Membership back to 2016; the 25 unresolved S&P 400 rows | 2016 member counts against the gate (within 5 of 500, within 12 of 400); every unresolved row named. **Done 4 Dec:** 500 and 400 on all 68 months; no row left |
| 2.7 | **What must be pulled.** Names, calls and minutes for prices (Alpaca) and filings (SEC) | **STOP: the owner says go before the first call**. **Approved 4 Dec** with three conditions (CHANGELOG.md) |
| 2.8 | Prices from 4 Jan 2016, identity rule applied, asked only as of days the name still traded | A spliced or padded series is rejected; coverage printed by date and sector. **Pulled 4 Dec:** 1,178 names, 3,794 calls; company numbers and filings for all 262 new names; seven series ruled on; 24 earlier-ticker requests approved by the owner on 4 Dec and pulled the same evening (94 calls); every answer checked and each piece's own bars ruled (`price_pieces.csv`); DPS's special dividend and the BMS join checked; the eleven predecessor companies' SEC numbers and filings found; the gap rule and one series per name in `lab/series.py`. Price coverage at entry: S&P 500 99.0% to 99.2%, S&P 400 100%. **OPEN for the owner:** how a return crosses the 13 joins that are not ruled |
| 2.9 | **Dividend check** back to January 2016, against dividends in the companies' own SEC filings | Sample rule written before any price is asked for. **STOP if any are missing**. **Run 4 Dec: 212 of 213 filed dividends are in the series; ONE IS MISSING (Cracker Barrel, July 2017: 4.70 filed, 1.21 in the series; it looks like one of two dividends with the same ex-date is dropped). STOPPED for the owner.** 53 of 120 name-years could not be judged (no declared-dividend fact). **Later the same evening:** Alpaca's own list lacks the dividend (Cracker Barrel's Julys 2016 to 2019; Ford, Jan 2016); the check was extended to paid-dividend and whole-year facts (the sample: 261 of 265 found). **The owner ruled (11:10pm NZ), NOT YET CARRIED OUT:** the 2016-2021 test keeps the adjusted series; fix the matching so a period cannot borrow another's step and re-run the counts; record the limit in the registry and the report; add it to `LIMITS.md` (`research/HANDOFF.md`). **CARRIED OUT 5 Dec:** matching fixed, tests first; the five known cases all flagged; registered sample 211 of 213 found (2 flagged: Cracker Barrel 2017, and Tractor Supply 2017 which is cent rounding behind a split); every name 10,139 of 10,388 found, 249 flagged (2.4%), which is a flag rate and not a miss rate (a planted missing dividend is seen about 6 times in 10); the limit is `WS00-H2016` limit (7) and in `LIMITS.md`. **Task 2.9 done** |
| 2.10 | Share counts: measure what other filing tags and a maximum age would cover | **STOP: the owner picks the rule**. **Measured 5 Dec** (`share_counts_cover.py`, `results/share_counts_cover.json`; 119,347 name-dates, no price or return read). Share of name-dates with a count no more than 200 days old: the engine's tag alone 61.6%; the cover-page count alone 91.2%; either 91.9%; either, else the period average 97.3%. The cover-page count is within 2% of the engine's tag on 95.4% of the name-dates that have both. Shares issued is not a stand-in. **STOPPED for the owner's choice.** Found on the way: 56 names are held under a company number that starts filing after their membership (1,008 name-dates with no filings at all; Exxon, BlackRock, Disney, Cigna among them) |
| 2.11 | `lab/market_cap.py`: the as-of market cap, beside Phase 0's | Walmart on 1 June 2024 no longer uses a 2012 count; Phase 0's version unchanged. **The owner's rule, 5 Dec:** the newer of the cover-page count and the engine's tag, at most 200 days old, source on every row; the quarter's average as a marked fallback only if within 2% of a real count on 90% of name-dates. **Measured 87.51%: no fallback.** **Done 5 Dec** (`market_cap.on_day`, `counts_from`; 10 tests, each seen to fail against a stub). It is applied to every name-date when the universe table is built (2.12) |
| 2.12 | `lab/universe.py`: the universe table, keyed on SEC company number | Columns as PROGRAM.md Section 5; stale-price flag matches the leaderboard's 14-day rule. **Built 5 Dec** (`universe.py`, `prices.own_bars`, `own_splits`, 17 tests; `build_universe.py`; 66,547 and 52,800 rows, rows in equal rows out). No market cap on 8.3% of rows in each index. **NOT FINISHED, STOPPED for the owner:** some share counts in SEC's files are wrong by a factor of a thousand or more (Garmin, Packaging Corp, Public Storage, NetApp found by looking; at most 168 month-to-month jumps of more than double in 121 names) and the rule has no check for it. Also his to confirm: dollar volume over 21 traded bars; no market cap where the price is stale |
| 2.13 | `lab/returns.py`: the one door. Forward returns at 21, 63, 126, 252 trading days, against the equal-weighted index and the sector, with the delisting rule | Matches `lab0/returns` on Phase 0's dates; refuses through 2.3. **Part done 4 Dec:** `forward_return` for one name on its stretches (locks first, gone at a gap, joins crossed only where shown, by chained returns), 22 tests. Then the loader (`lab/prices.py`), a month of members through the door, and the excess over the index and the sector (40 more tests). **The match against Phase 0's numbers DID NOT PASS (4 Dec, 9:10pm NZ) and the work STOPPED for the owner:** 238 names that joined an index after August 2021 have no price file in the lab; four names differ by up to 0.08 percentage points (rounding on a re-based series, it seems); the calendar ran two days past the price files. `research/HANDOFF.md` has the detail. **Second run, 9:45pm NZ, after the owner's rulings (the 238 pulled, the calendar from the files, the wider tolerance only for a confirmed dividend): S&P 500 passes at all four holds; S&P 400 passes at 21 days and has six rows of two names (ONB, MLI) over 0.1 at the longer holds. STOPPED again for the owner**. **Third run, 10:12pm NZ, by the owner's series check (registered first as `P1-C1` in `registry/phase-1.yaml`): PASSES in both indexes at all four holds. Task 2.13 done 4 Dec** |
| 2.14 | `lab/features/`: the interface, and the four existing factors wrapped | A feature asking for a row after its as-of date gets an error (P1-G4); wrapped factors equal `lab0/rebuild` point for point |
| 2.15 | `lab/stats.py` and `lab/harness.py`: every Section 6.2 metric; Markdown and JSON; the 0.10 alarm | Each metric against a hand-worked example; P1-G3 |
| 2.16 | `lab/registry.py`: shape check and the program's test count | A bad entry is named; counts add up across files |
| 2.17 | **Total returns from raw closes plus dividend and split events** (added by the owner on 4 Dec 2026, after two pulls two days apart gave different adjusted closes for names with a dividend in between). The events do not change from one pull to the next; a fully adjusted close does. Fully adjusted series stay ONLY for reproducing Phase 0. Events from Alpaca's corporate actions, checked against the companies' own filings in 2.9. Goes with 2.9, before any new measurement | A return is the same whether it is computed before or after a later dividend goes ex; a dividend and a split on one day; a name with no event equals its raw price change; on names with no event between the two pulls it equals the adjusted-series return to rounding, and every difference is listed. **Decided by the owner, 4 Dec:** `WS00-H2016`'s main result uses the adjusted series, as registered; these returns are then a data check that the two agree on its dates, not a second test, and any disagreement is investigated as a data problem |

**Tasks 2.10 to 2.12, as they stand on the evening of 5 Dec 2026** (the rows
above are kept as written through the day):

- **2.10 and 2.11 are done: the lab's market cap is version 1**
  (`lab/market_cap.py`, `v1_on_day`; `lab/share_count_candidates.py`;
  `lab/share_classes.py`). The newer of the two counts at most 200 days old,
  a zero count no count; rule C for when a new level is accepted; the
  rulings for names with more than one class of share; the owner's plausibility
  check. Its limits are in `research/lab/README.md`.
- **2.12 is done: the universe tables are rebuilt** with every fix together
  (5 Dec, 7:54pm NZ). No market cap on 3.7% of rows.
- **Open from this, for the owner:** the split lists hold events that are not
  splits of the company's shares (Community Health, May 2016), not counted;
  Phase 0's market-cap correction reads the same lists.

**Step 3. Gate checks** P1-G1 to P1-G7 as registered. **STOP** with the
results, pass or fail. They start in a fresh session (the owner, 5 Dec).

**Step 4. The 2016-2021 test.** The no-return checks, then **STOP**; the owner's
go; one run; the result into the registry; **STOP**. **State on 8 Dec 2026,
night:** the run script is written and not run
(`research/workstreams/phase-1/ws00_h2016_run.py`: `--go gates` for the
no-return checks, `--go run` for the run, each only on his go; the rules in
`research/lab/h2016.py`). It waits for his go.

**Step 5.** Register and measure the corrected numbers; register the three
score bots' backtests; propose the `evaluate-factor` skill; README, hand-over
and the gate report; freeze Section 6. **STOP** at each of the owner's calls.
