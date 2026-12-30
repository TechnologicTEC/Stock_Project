# Research hand-over: WS-18 is closed with none of its three entries shown, the search is closed, and the closing report is next

**The search is closed** (ruling F3): "After these entries the search closes, whatever they show. It opens again only for a new source of data or a longer history, by a new ruling." So no workstream starts and no entry is registered or run, WS-01's among them, without one.

Brought up to date 30 Dec 2026, from 9:07am NZ (from the clock), by the lead, on branch
`research/ws-18-final-three`. The next three sections are where the work stands. The standing rules are `research/RULES.md`; the
protocol is `research/PROGRAM.md` Section 6. Where this note and the registry,
`LOG.md` or `CHANGELOG.md` disagree, they win.

## WS-18, the final three: closed

**None of the three entries is shown** (29 Dec 2026). Each ran once in each index, on the tables in use since 28 Dec 2026. None is promoted, and none is run again. **They bring the program's count of tests to 65**: 41 of WS-00's, 13 of WS-06's, 8 of WS-02's and these 3.

| Entry | Tier | S&P 500: mean rank IC, 21 trading days (t) | Its two bars | Verdict | S&P 400: mean rank IC | The S&P 400's clause |
|---|---|---|---|---|---|---|
| WS18-RDM, research spending over market value | A | +0.0329 (+2.19) | 1.98 and 2.40 | not shown | +0.0042 | on the predicted side: yes |
| WS18-OCFP, operating cash flow over market value | A | +0.0003 (+0.02) | 1.98 and 2.23 | not shown | +0.0036 | on the predicted side: yes |
| WS18-ALL, the two together | B | +0.0083 (+0.51) | 2.87 and 3.24 | not shown | +0.0025 | on the predicted side: yes; clears both bars at 5%: no |

- **"Not shown" is a weak word here too.** At a true rank IC of 0.03 the three clear their bars 34.8%, 27.2% and 8.8% of the time, and 0.01, 0.02 and 0.03 are all consistent with their months.
- **WS18-RDM passed Student's bar and not the noise bar.** By Section 7 of its design, written before any run, it is treated as any other "not shown".
- **A fourth idea, WS18-NSI (net share issues), was dropped before registration** by rulings F15 and F19. No return was read for it.
- Where things are: the report, `research/findings/ws_18.md`; the review, `research/reviews/ws_18_review.md`, whose nine issues are each settled where `research/workstreams/ws_18/LOG.md`, 30 Dec 2026, says; the check before the runs, `research/reviews/ws_18/before_the_runs.md`; its own hand-over.
  Its notes on papers are in `research/workstreams/ws_18/design.md`, Section 1, so there was none to move to `research/literature/`.

## The closing report: what it has to do

It is the next piece of work, and starts once this branch is on `main`. The rulings are word for word in `LOG.md` (L5 and L6, 28 Dec 2026; L7, 30 Dec 2026) and in `research/workstreams/ws_18/LOG.md` (F3 and F20). **Neither the false-discovery step nor ruling L5 has been applied.**

1. **The false-discovery step, once, over 65 tests** (F20: "62 and these three. Where ruling L6 says 66, it was written before WS18-NSI was dropped"). It reads the recorded figures (L6). For the 24 entries of WS-06, WS-02 and WS-18 the input is `fdr_input` in the entry's S&P 500 report. **WS-00's 41 have no such field in any report**, so that session first finds what stands for each. A harness check, the known nulls among them, is outside the family (`PROGRAM.md` Section 6.4).
2. **Ruling L5, the watchlist's one rule, once**, to the entries of WS-06, WS-02 and WS-18 together, read from the recorded reports. Beside it stands when it was written: with the results of WS-06 and WS-02 known, and those of WS-18 not.
3. **Ruling L7: "in the S&P 400" in L5 is that index's headline mean IC at 21 trading days, on the predicted side.** The report says that this was settled on 30 Dec 2026, when every result was known; gives the other reading beside it (discovery, validation and the incremental row of the S&P 400 on the predicted side as well); and names each entry that the choice changes. WS18-RDM's incremental row there is -0.0003.
4. **The nine verdicts, by name** (L6; they are listed in the next section but one): "could have changed in the worst case", never "could not have changed".
5. **Each entry whose range of t in the bound crosses L5's line, by name** (L6): WS02-NOA and WS02-CFOA, and the seven the log measured on 28 Dec 2026, WS06-HIGH52, INDMOM, LOWVOL, RESMOM, REVIND, RSI and STEADY.
6. **WS02-DGPA's "yes" is read together with its side.** In the S&P 400 its report says `clears_both_at_5_percent: true`, on the side that was not predicted (mean rank IC -0.0230, t -2.32). The field is the size of the t alone, so whatever reads the reports reads `on_the_predicted_side` with it. A dated note beside the entry says so.
7. **WS-18 joins `CLOSED`** in `research/lab/hook_set.py`, in that session and not before, since its findings report must be on `main` first. It needs a line in `READS_TOO`: its tests and scripts read files of WS-02's, WS-06's, `ws-00`'s and `phase_2`'s, reports 02b to 02d, the planning note and two literature notes.

## Open points for the lead

None touches a recorded result.

- **The date of Salesforce's report.** The table of filed figures was made on 24 Dec 2026 and the older filing lists were fetched on 25 Dec. They give the report filed on 1 June 2020 (0001108524-22-000007) an acceptance day of 24 February 2022, so a table made again today would date its figures 20 months later. The table in use carries no such date behind a value of WS-18's.
- **FFIN's fault** (ruling F19): a later split is already in its report's share count, and the lab puts it in again. A known limit of the filed share counts. No registered entry of WS-18 reads one.
- **The filed-figures helper stops with a KeyError in one odd month** (`research/lab/features/filed.py`, `_with_the_year_before`): one where no name has a figure a year before and some figure had been filed again. No month of either index is like that.
- **The hashes of the lab's tables, written into each result made from them.** The tables are not in git, so a result that names only its commit does not say which tables it was made on (the review of WS-02, issue 9: `features_match_*.json` and `enough_values_*.json`).

## The returns: done, and the recorded results stand

**In one line**: 57 days of 44 keys give what a holder had; the universe table (its seventh build), the control table and the baseline are made again from them; and no recorded entry is run again. All of it is on `main` since pull request 18.

**The decision is made** (ruling L6, 28 Dec 2026, word for word in `LOG.md`): the 21 entries of WS-06 and WS-02 stand as recorded, and none is run again for the returns or the market caps. **The 2016 to 2021 test is never run again.**

- **The nine whose verdict could have changed in the worst case**: WS06-INDMOM, WS06-RESMOM, WS06-REVIND, WS06-SEASON, WS02-ACCR, WS02-NOA, P1-KNOWN-NULL-3 and the 2016 to 2021 test in the S&P 500, and that test in the S&P 400. None is shown to have changed. Only ACCR, NOA and the known null turn on the returns
  alone; the others are there because a feature's own move is not known (`phase_2/results/returns_d_bound.json`; report 02d, D.4). What the closing report says of them is above, points 4 and 5.
- **The control table is new** (28 Dec 2026): 412 of 91,353 rows changed in a control, each with a named cause (`returns_d_controls.json`). The old one is kept as `control_table_run1`, its file and its result. The recorded runs name the old one by its hash and are not touched.
- **The latest baseline is `returns_with_...`**, at `0f8b77f` (`baseline_returns_rerun.py with`, and `returns_baseline_compare.json`): S&P 500 +0.0275 (t 1.81), S&P 400 +0.0205 (t 1.51). Hold the next one to it. With the ruled rows taken out in a copy, 2,902 of 2,905 values equal the one before.
- **Rulings L1 to L6** are word for word in `LOG.md`, 28 Dec 2026. L1 to L4 are carried out. L5, and what L6 asks of the closing report, wait for it.
- **What was done**: `research/reports/02d-returns.md`. Part B is the fixes. Part C is the review settled and the last six calls (27 Dec 2026). Part D is the tables. The review: `research/reports/02d-returns-review.md`; its files in `research/reviews/returns/` are not edited (ruling EE).
- **The list of what was ruled in**: `phase_2/returns_b_ruled.csv`, 57 rows, with its terms in `returns_b_terms.csv`. What each filing says and what was decided: `returns_b_said.csv` and `returns_b_decided.csv`, and for the last six calls `returns_cc_said.csv` and `returns_cc_decided.csv`. The closes:
  `results/returns_b_first_closes.json` and `returns_cc_first_closes.json`.
- **Where the fixes live**: `phase-1/spin_offs_in_no_list.csv` (53 rows), `phase-1/split_list_fixes.csv` (67) and `phase_2/days_as_ruled.csv` (17 single days), all read through the price door. Aimco's row of 21 Feb 2019 has a kind of its own, "remove for momentum alone":
  it takes the reverse split out of momentum and the share count, and its return stays with `days_as_ruled.csv`.
- **The second reading** is `phase_2/returns_second_reading.py`. **After any change to one of the tables it reads, a test fails until it is run again**: rename `results/returns_second_reading.json` first, run it, and commit both together. An event added later needs its own row in `returns_second_terms.csv` and
  `returns_second_closes.json`, made from the filing by a subagent that is not shown the first reading.
- **Calls**: every one allowed is spent, so another at SEC or Alpaca for the returns needs a new word. SEC: 30 for part B, 40 for the review and 3 for ruling CC. Alpaca: 26 and 3.
- **In the data folder**: the review's 40 filings are in `raw/edgar_phase1/filings_read/returns_review/`, ruling CC's 3 in `returns_cc/` beside it and its 3 answers in `raw/alpaca/phase2_returns_cc/`. In its scratch, `returns_part_b_cc.parquet` is every key day as the lab stands now, and `returns_part_b_merged.parquet` the same after `main` came in, equal to the last digit: **keep `cc`, any later change to a price
  is held to it**. Keep `returns_part_b_before.parquet` and `_after.parquet` too: neither can be made again from today's tables. Delete `returns_part_a_carried.parquet` after any change to a price; the checks make it again.

### The rulings that still bind, word for word (the owner, 27 Dec 2026)

Rulings Q to CC are carried out, and are word for word in `LOG.md`, 26 Dec 2026. These two still say what is done when an event is added or a day is in doubt:

> EE. Fault 1: the review's own_terms.csv and own_closes.json become a standing second reading. A test holds every ruled term, day and close to it, and holds momentum's day and the share count on each ruled day to what its kind of event should do. The review's files are not edited. An event added later gets its own second reading, in a new file, made from the filing by a subagent that is not shown the first reading.
> GG. A day stands where a filing gives the day of completion without the hour, the next trading day is the vendor's day, and the close fell on it. The eight days in the review stand on that. Where the three disagree, the event stays out. For Pfizer and Starwood this replaces ruling CC's sentence on the day; Occidental still needs its terms from a filing.

**What to know:**

- `phase-1/check_report_numbers.py` counts 48 and 26 rows in the two older tables, as report 01 says. They now hold 67 and 53, so those lines of it fail. Report 01 is a record of its day: the check is run on the tables of before 26 Dec 2026, or not at all.

## The market caps: done, the seventh build in use

**In one line**: the seventh build of the universe table is in use since 28 Dec 2026. It passes its four checks, and its 115 changed rows are all of names the rulings give (`phase_2/results/market_caps_seventh_changes.json`; report 02d, D.2).
**A branch made before pull request 18 refuses the new table, by its hash, and the new control table too**, until it merges `main`.

- What was measured, ruled, done and found: `research/reports/02c-market-caps.md`. The review: `research/reviews/market_caps_review.md`; its files are not edited.
- Every ruling, step and result, as this file held them: `research/archive/market-caps-handoff.md`, word for word.
- The old tables are beside the new one in the data folder, as `_build1` to `_build6`. The record of the hashes is `phase_2/results/feature_tables.json`; the ones before are `feature_tables_run1.json` and `feature_tables_run2.json`.
- **The counts ruled for named months** are in `phase_2/market_cap_count_rulings.csv`, 81 member months of nine names, read by `research/lab/ruled_counts.py`. Each is looked up in the report it names, and a row that does not open exactly its months stops a build.
- **Known and left**: Garmin's count to January 2020 (4% to 10% too large), Caesars' of 30 Oct 2020, GameStop's of September to November 2026 and Repligen's of October and November 2026 (not settled until a later report is on disk).
- Rulings I to L and N to P are carried out. I to L and N are word for word in the archive file above, O and P in `LOG.md`, the night of 28 Dec 2026. The list of covers beside their own balance sheets is `phase_2/market_caps_cover_list.csv`.

### If the universe table is made again

- To a new file, by `phase-1/build_universe.py` (about 8 minutes; its file and result names are of the seventh build, so they are changed first). Then the row-by-row comparison (`market_caps_seventh_changes.py` is the pattern: which rows may change needs a ruling) and the four checks
  (`market_caps_checks.py rebuild|average|close|filings <ending>`, three minutes side by side), all passing before it is used.
- Then the renames, held to their hashes, and `feature_tables_record.py`, its earlier result renamed first. Its rule holds the rows that lose or gain a market cap to the ones the comparison names.
- Then `market_caps_table_facts.py`, its earlier result renamed first: tests hold the README, the skill and the limit a report prints to it.

## The filed figures: done

The tables of filed figures were made again on 24 Dec 2026 after their review and are on `main`. Their decisions and checks, as this file held them: `research/archive/filed-figures-handoff.md`, word for word. The
results: `research/reports/02b-filed-figures.md`. The rules in words: `research/plans/filed-figures-design.md` and `filed-figures-items.md`. Three things from there still hold:
- A table made again passes its six standing checks first (`RULES.md`), and that file says how to run them on this PC.
- **The second reader's author must stay blind**: whoever extends it has not opened the lab's code for the rules, and is told which files are barred.
- **Worktree `.claude/worktrees/filed-figures-review` holds data that git does not.** Do not remove or clean it without the owner's word.

## The lab's own copy of the stock lists, and the engine pin moved (28 Dec 2026, branch `lead/stock-lists-and-pin`)

- **The pin is `403f7325`**, `engine/` as `main` has it after pull requests 15 and 16. What changed since `975364f`: the bots' cash rule and the site's two stock lists. Nothing in `research/lab` reaches either
  (`phase_2/results/engine_change_reach_28_dec*.json`). A branch made before it is off the pin until it merges `main`.
- **The baseline of that change is `stock_lists_...`** (the latest is now `returns_with_...`, above), at `2bfbbf2` (`baseline_stock_lists_rerun.py` and its compare): 2,901 of 2,905 values equal, the other four the commit and the engine's three fields. It ran just before the pin moved, so
  it says it is off the pin. The next one is expected to differ from it in `run/pinned_engine_tree` and `run/on_pinned_engine` too: its rule names them.
- **The lab reads its own copy of the S&P 500 and 400 lists**, `research/lab/stock_lists_17_nov_2026/`, through `research/lab/stock_lists.py`: as at `cbb3b65`, held to their hashes, a changed copy refused. Only the sector rule (`profiles.py`) uses it: which
  sector a past member with no profile is scored on, in the control table. **A refresh of the site's lists no longer reaches the lab**, and the copy is changed only on the owner's word.
- **Measured** (`phase_2/results/stock_lists_sectors.json`): all 119,347 member months have the sector they had at `cbb3b65`. The site's new lists would have moved one name, Granite (GVA), in 48 months of the S&P 400, 2016 to 2019.
- **A scan refuses a new reader of the site's lists** (`rule_scan.reads_the_sites_lists`), by any import, function or file name. 44 files are named in its test as records of past runs and stay as they are. It cannot see a script started by its path.
- **Two records to know of before they are run again.** `phase-1/membership_2016.py` made the membership tables from the site's lists: it is brought to the lab's copy first. `research/lab0/bot_sim.py`, Phase 0's bot simulation, now runs the new cash rule, so its results would
  not be those on file.

## Gate 1, and the workstreams closed so far

**GATE 1 PASSED on 22 Dec 2026.** His words (registry `phase-1.yaml`,
`gate_1`):

> Gate 1 passes. The Factor Lab gives back the stored validation and the Phase
> 0 baseline, and refuses the lookahead, the lockbox and a second run. P1-G7
> failed and stays failed on the record; the noise bar, checked by G8, G9 and
> G10, is its remedy. The site's score is not shown to predict returns in
> either period. The known limits stand as listed. Section 6 is frozen. Phase 2
> starts with one workstream, WS-06, alone: no second one starts until its
> first entry has run on both indexes and I have seen it.

**WS-06 is closed** (24 Dec 2026). Its 13 price signals each ran once in both
indexes and none is shown. Its findings report, `research/findings/ws_06.md`, its
review, `research/reviews/ws_06_review.md`, and all its files are on `main`.
**"Not shown" is a weak word there.** From each entry's own spread, months and bars,
at a true IC of 0.03 the five Tier A entries clear theirs 14% to 36% of the time and
the eight Tier B entries 4% to 16%; at 0.05 it is 35% to 81% and 17% to 69% (the
review, issue 1; the program's middle figures are in
`research/reports/02a-what-the-bars-miss.md`).

**WS-02, quality, is closed** (25 Dec 2026). Its seven signals and their combination each ran
once in both indexes, and none is shown. Its section is the last one here.

**WS-18, the final three, is closed** (30 Dec 2026). Its section is the first one here.

Phase 1 is one commit on `main`. The commits of Phase 1 that the records name
by their short hash are on the lead's PC only, under a local tag that is never
pushed: do not look for them. From Phase 2 on, every commit is on `main`.

## Where you start

**This section and the two after it are for a workstream's session.** None starts while the search is closed; they are kept for the day a ruling opens it again.

1. Your prompt is `research/PROGRAM.md` Section 11.2, with your number and
   name filled in. It lists what you read. Read it in parts, by heading.
2. Your worktree and branch, from the main folder, off GitHub's `main`:

   ```
   git fetch origin
   git worktree add .claude/worktrees/ws-XX-<name> -b research/ws-XX-<name> origin/main --no-track
   ```

3. **The data is in the main folder only.** Your worktree has the manifests
   and no data. In every shell that runs a lab script, set
   `RESEARCH_DATA_ROOT` to the main folder's `research/data`. A missing folder
   or file is an error, never an empty answer.
4. The libraries: `requirements.txt`, `requirements-dev.txt` and
   `research/requirements.txt`.
5. Your folders do not exist yet; you make them. They are the ones Section 9
   lists: `research/lab/features/ws_XX/`, `research/workstreams/ws_XX/`,
   `research/registry/ws_XX.yaml`, `research/findings/ws_XX.md`,
   `tests/research/ws_XX/`, and a request in `research/requests/`. Write
   nowhere else. When a piece of work is finished, the lead has checked it and
   added its last commit, its session may push its own branch and open its pull
   request (`RULES.md`, "Who pushes"). The owner decides the merge, which is made
   with a merge commit. Every commit on your branch becomes public that
   way (`RULES.md`, "Where the work happens", says what none may hold).
6. At most two workstream sessions run at once, and each starts on the owner's
   word.

## What you start from

- **Not a score that works.** The site's score is "not shown in 2016-2021" in
  both indexes (`WS00-H2016`), and on 2021 to 2026 it points the right way
  but does not clear its bar (S&P 500 +0.0275, t 1.81; S&P 400 +0.0205, t
  1.51). No factor is promoted. "Already-promoted features" is none.
- **A tool that is hard to fool.** One call evaluates one feature, with every
  metric of Section 6.2, from its registry entry or not at all.
- **The months.** January 2016 to May 2024: 70 months of discovery and 31 of
  validation in each index. The lockbox, June 2024 on, is refused.
- **The literature report** of your area, `research/literature/ws-XX-*.md`,
  and `methods.md`.
- **The program's count of tests stands at 65**: 41 of WS-00's, WS-06's 13,
  WS-02's 8 and WS-18's 3. Each entry you register adds to it, the failures included.

**`WS00-H2016` has run: no re-run and no variation of any kind.** The S&P
400's sector-neutral figure (t -2.06) gets no follow-up. `P1-KNOWN-NULL`, `-2`,
`-3` and `-4` are not run again. No gate is run again. SPY's closes, the Kenneth
French factors and State Street's file are downloaded: nothing of them is
pulled again.

## How a new feature is run

The order of work is the `evaluate-factor` skill
(`.claude/skills/evaluate-factor/SKILL.md`). In short:

1. **Register and commit** the entry in `research/registry/ws_XX.yaml`:
   definition, prior evidence, predicted sign (always +1: a higher value is
   the one predicted to do better), tier, noise seed in your range, status
   "pre-registered". The harness refuses an entry whose tier, sign or seed was
   changed after its first commit. A batch may be registered in one commit and
   its features built in one or a few; the entries are then run one at a time.
   **In that same commit goes `WSXX-ALL`, the combination of them all**, and before
   the first entry runs a script shows that each gives enough values (the skill,
   "The combination entry"; the steps in order are in WS-02's section, below).
2. **Build the feature, test first.** It reads only the view it is handed, cut
   off at its day. The skill has one table of everything that is, and is not.
   SIC codes, SPY's closes, company numbers by the day each became public, and
   market caps are ready made and need no request. Other new data comes in as a table with a "date" column, the day it became public,
   read through `view.table`.
3. **Run the S&P 500, commit its files, then run the S&P 400, commit its
   files.** The run's settings come from
   `research.lab.run_settings.for_index(index)` and are handed on unchanged.
   The first reading in a process takes about 14 seconds.
4. **The harness writes the files itself**, into your `results/` folder: a
   record before the first return is read
   (`<ENTRY-ID>_<index>_record1.json`), then the noise features' t values
   (`<ENTRY-ID>_<index>_noise1.json`, about 230 KB), then the report
   (`<ENTRY-ID>_<index>.json` and `.md`). Commit all four.
5. **A run counts from its record.** One that stops partway has been used:
   commit its record and tell the lead. A second run is refused.
6. **Record the result in the entry in the report's own words, in quotes**
   (the S&P 400's clause holds a colon).

**A worked example**: WS06-REV1M, run on 23 Dec 2026 by the skill to the letter.
Its entry is in `registry/ws_06.yaml`, its feature
`research/lab/features/ws_06/rev1m.py`, its run script
`research/workstreams/ws_06/rev1m_run.py`, its test
`tests/research/ws_06/test_rev1m.py`, and its six files in
`research/workstreams/ws_06/results/`. Its runs took about 6 and a half minutes
in the S&P 500 and 5 and a half in the S&P 400.

What stops you, and what to do:

| What the harness says | What it means |
|---|---|
| The working copy is not clean | Commit the last run's files. Never delete, stash or clean them |
| `TooFewValues` | No month has 20 names with a value and two different values among them. No run was used |
| "Not the lab's own: ..." | A setting was changed by hand. Hand on what `for_index` makes |
| "no headline t" in the report | The report is whole. The reason is in `no_headline_t`; the FDR step's p is 1 |
| `Lookahead` | The feature asked for something dated after its day. An error to fix, never to catch |
| A name refused for any reason but "no price file" | The run stops. Bring it to the lead |
| `Locked` | The lockbox, or a freeze passed by hand. Do not work around it |
| A report stamped "suspect" (a mean IC of 0.10 or more) | Treat it as a bug. Commit the files, write "suspect: with the lead", and STOP. The other index is not run until the owner rules |

**How the lead's word reaches you** (a run again, a stamp cleared): the lead
writes a dated line in `phase-1.yaml` to `phase-4.yaml`, it reaches `main` by
pull request, and you merge `main` into your branch. After a stamp is cleared the entry goes back to
"pre-registered" with the result "not run in the sp400; the sp500 run, stamped
and cleared".

**Data you do not have**: you do not pull. Write a request in
`research/requests/` (its README says how) and tell the owner.

**The hook is the check.** It runs in your worktree at each commit and refuses
the commit on a failure. Since 23 Dec 2026 a commit of nothing but run files,
recorded results or notes runs a short set, in about 40 seconds, with your findings
report's own tests once you have them (`tests/research/ws_XX/test_findings.py`). **Since 25 Dec
2026 a red team's result files are run files too**: a `.json` or `.md` added to
`research/reviews/ws_XX/results/`. Any code there runs everything, and so does a result file that is
changed, renamed or deleted, in either folder. Any code
change runs every research test, and so does the commit that holds a hand-over,
your session's last. "Every" leaves out the closed WS-06's tests where nothing they
read has changed. The hook says which it ran, and why. Everything takes three and a half to a little over
four minutes since 25 Dec 2026, WS-02's tests in it and one session working: 211 seconds at `8192cfd`, 225 when it
was timed, 250 at `81a9721`, each 4,308 passed, 3 skipped. The line is five minutes
with one session and seven with two; a time over it goes in your log, and you tell the
lead. Run nothing of your own beside a commit.

## The scans that read your code

They read source only, at every commit (`tests/research/test_lab_rule_scan.py`
and `test_lab_script_scan.py`), and they over-count on purpose. A false alarm
is never an exemption: rename your code, or bring it to the lead. They fail:

- a feature module that opens a file, or reaches the lab by any way but
  `research.lab.features`;
- a feature that reaches behind the view;
- a result written any way but `research.lab.results.write_new`;
- a script with neither the scratch start nor `pull.no_network()`, a dry run
  that could reach the network, or one that asks the engine for bars outside
  `no_network()`;
- a setting passed by hand;
- any file under `research/workstreams/` that names the freeze.

Run a script from your worktree's top as a module: `python -m
research.workstreams.ws_XX.<script>`.

## Known limits that stand

If your result leans on one of these, say so in your findings report, under
"Data". The longer list is report 01, Section 7.

**The data**

- A sector is today's label applied to the past (registry WS00-L1). The
  controls are scored on it, and they stand (his word, 14 Dec).
- **The industry codes' dates.** A SIC code is today's too, applied to the past: no
  free dated source was found, so how many names changed industry in the window is not
  known, and ten codes against EDGAR were not checked (project decision, 24 Dec 2026).
- The incremental row is measured on the names that have all four controls:
  about seven name-months in ten in the S&P 500 (99 of the 101 months), three
  in four in the S&P 400. Each report prints both counts.
- **The four controls keep the skipped quarter.** The engine's "twelve months"
  misses the fourth quarter on about 84% of name-dates. So a value or quality
  entry can look new only because it repairs that flaw. Every findings report on
  one says so beside its incremental row, as well as under "Data".
- Six S&P 500 names have no price file: GOOG, NWS, FOX, DISCK, UA and ACE. A
  report lists them as refused for "no price file".
- Before January 2021 the check that a ticker's prices are one company's is
  weaker (Section 6.5).
- **The lab's LIST of dividend events is matched by symbol.** It lacks what a
  renamed company paid under its earlier ticker; for BNY, COR, DOC and CADE it
  holds another company's rows, and it still holds what Alpaca gives for
  MAC's day. Nothing the harness reads uses it. A dividend feature must not,
  for these keys.
- Alpaca's dividend list misses some special dividends, and the adjusted
  series follows it (Cracker Barrel 2016 to 2019; Ford in early 2016).
- CADE's own dividend of 14 December 2021 (0.20 a share, 0.69% of the close)
  is not in the series.
- The rule for a dividend listed at another amount than the filing's is used
  for one day only (MAC's, 21 April 2020).
- BFH's 12 S&P 400 rows whose momentum looks back over 8 November 2021 are not
  re-scored in the baseline measurement.
- The Kenneth French Data Library revises past values. An exposure in a report
  is to the factors as downloaded on 8 December 2026 NZ (CRSP vintage 202609).
  The files end on 30 September 2026: a lockbox run whose holds run past that
  is refused until a newer download, a new named pull.
- SPY, 20 March 2026: Alpaca's series takes out 1.8226 a unit where State
  Street's record says 1.796999 (2.56 cents, 0.003875% of the price). His
  ruling. SPY's distribution of 18 December 2015 is before the first bar (4
  January 2016), so no hold spans it.
- SunPower, 18 November 2026, "not settled" in `split_list_rulings.csv`: a
  known limit, settled only if it ever touches a member month.
- Visa's ruling cell in `share_class_rulings.csv` keeps its old words, with a
  dated note that the code uses the company's own as-converted total.
- **The filed figures** (the owner, 24 Dec 2026; sizes in report 02b, Sections 5, 6 and 7):
  - a figure a year before can be another business's after a merger in which the other side counts as the
    buyer. For the five names known (JCI, KNX, CHFC, HR, COLB) it still stands in 47 of 57 member months;
    CBS and Viacom in 2020 is a milder form. An entry on a change over a year gives the coverage of `before`;
  - `may_be_zero` rests on lists of tags that are not complete: a line filed under a tag outside them can
    still be read as zero. Tags that fewer than five companies filed were not read;
  - JCI, CB, KNX, AVGO and ARRS are blank in 15 member months of 2015 to 2017, where the right company's
    facts are not on disk. The universe table and the controls keep the company they had there;
  - DISCK has no filings and no price file;
  - an item is what the company tagged, not a definition;
  - a report can give a figure a thousand or a million times too large or too small, and
    nothing blanks it: 0.16% of member months at most in any item, where it can be shown.
    An entry that uses a change in the filed share count says in its registered definition
    what size of change it treats as blank;
  - a new holding company's own small balance sheet is handed over until its first report
    after a merger (WestRock, Amcor, Linde);
  - a wrong sign stays in a line that can be below zero (debt due in a year, depreciation);
  - twelve months put together from pieces are held to a second version of their earlier
    part, and often there is none: for up to 3.5% of member months (debt_raised, S&P 500).
    Nor is the year held to its own parts;
  - transition reports (10-KT, 10-QT) are not read: 0.1% of member months or less (the market caps' share counts do read them);
  - gross profit is thinner in 2016 to 2018. An entry that uses it gives its coverage by
    year;
  - a bank's revenue is before its interest cost. An entry that uses revenue says what it
    does with banks.
- **The market caps** (the owner, 25 and 26 Dec 2026; the longer list is in `research/lab/README.md`, "Limits of version 1"; report 02c):
  - Garmin's count is 4% to 10% too large to January 2020, Caesars' is old on 30 Oct 2020, and GameStop's and Repligen's of autumn 2026 are not settled
    (81 other months go by a ruling since the seventh build);
  - a cover's count under 10% from its own report's balance sheet is not looked at, and 38,839 member months on a cover
    have no balance sheet count to set beside it;
  - Pinnacle's January and February 2026 stand on a count from before its deal, whose S-4 was not seen;
  - issue 9 of the review: a split's factor is not exact (71 member months, by at most 0.017%);
  - issue 10: a count filed on the as-of day is used even if it came after the close (1,210 member months);
  - issue 11: a cover's count can be copied from a year before (Cardinal Health, one quarter, 1% to 2%), which one source
    cannot show.

- **The recorded entries** (ruling L6, 28 Dec 2026; report 02d, D.4 and D.6): the 21 of WS-06 and WS-02, the known nulls and the 2016 to 2021 test ran before the returns and
  the last market caps were put right, and stand as recorded. Nine verdicts could have changed in the worst case, and none is shown to have. For WS06-INDMOM, RESMOM, REVIND and
  SEASON the bound settles nothing.
- **The returns** (the owner, 26 and 27 Dec 2026; report 02d, Sections B.2 to B.4 and C.3 to C.5):
  - three events stay out: Occidental's warrants (3 Aug 2020, about 3.8%) cross member holds; GameStop's warrants (3 Oct 2025) and
    Park's dividend of 17 Jan 2017 cross none to May 2024;
  - Aimco, 3 Nov 2020: momentum reads -16.1% where the day with the shares paid put in is +6.9%. No member month's momentum reads
    across it (ruling FF);
  - Pfizer's day stands on the 17th of November 2020 by ruling GG, and one of its reports gives an hour that points to the 16th. No
    member hold or month of momentum would differ;
  - Mueller's debentures of 2017 ($5.00 of its $8.00) are general knowledge, not read in a filing. Its day stands (ruling HH);
  - an event nobody has listed, and a mistake both readings make, are seen by no check;
  - the ten that touch nothing (report 02d, Section 2), the other keys HLS and OAS, and FBHS, which lacks its later key's MasterBrand row;
  - Tootsie Roll's $1.03 of 2020 to 2025 stands as cash, and its share counts of those years carry no 3%;
  - a large cash dividend that puts the day under 1 point from a holder's is left as Alpaca carries it (Healthcare Realty and Chord among them);
  - Kellogg (0.7 points), MDU (0.9) and W. P. Carey (0.9) in 2023 stay at Alpaca's own amount, each under ruling V's 1 point;
  - momentum reads closes with no dividend in them, so it still sees the fall of a large cash dividend (Dr Pepper Snapple, -82%);
  - 929 of the 969 reports of a completed deal beside a small fall are not read (rulings W and HH). The review read 40, the 20 largest
    falls and 20 at random, and none was a missed hand-out. The 20 at random still leave room for up to 130 of the other 949 (13.7%) at 95%.
    By part A's own estimate about one hand-out in sixteen could still be missed (report 02d, Section 3).

**What the lab cannot see** (his ruling 1 of 20 Dec: "What takes a deliberate
trick is a known limit; the red team and the lockbox hold against that")

- Of report 01c: 1.4 and 2.3 (apart from 2d), 1.5 (apart from 2j), 1.9, 1.10,
  1.11, 1.13, and a module's setting assigned by hand.
- Four that each need a deliberate act: a run's record deleted before any
  commit together with its report; git's reflog expired or a run's commit
  removed from it; a report edited by hand before it is first committed; a
  report written by hand and committed with fields that match its entry.
- The look-ahead alarm does not see a small leak (an IC of 0.03, say).

**Phase 1's own scripts**

- A gate script run again stops partway and can write no record. No code
  refuses it as a whole; gates are never run again.
- Scripts that ran once, are records, and would now be refused:
  `run_settings_check.py`, `fresh_worktree_check.py`, the three known-null run
  scripts, `audit2/part1_b_runs.py`, and the delta check's probes of 1.2, 1.3,
  2.1 and 2.2 (F03, R13, D13, T13, D12, D10, W10 and V14 among them). The
  reports of `P1-KNOWN-NULL` and `-2` were named before the one-report rule.
- P1-C1 would not pass on today's door, by design of the fixes of 8 to 12 Dec.
  A comparison of your figure with Phase 0's panels differs on those names.
- The 808 rows of 7 Dec in the scratch database's cache table stay (P1-C3).
  The lab's door does not read them.
- `WS00-H2016`'s entry reads differently from the commit that first added it
  (its `predicted_sign` words moved to `ws-00-archive.yaml` on 11 Dec).
  `registered` refuses it first for its status.

## Things that bit Phase 1

- **"Refused" proves nothing unless a control gets through.** Test the honest
  version beside the one that must be refused.
- **A test that matches one common word cannot fail.** Match the refusal's own
  part, then take the rule out in a scratch process and see the test fail.
- **A figure goes into a file after the run that gives it, copied from its
  output.** Slips on 8 Dec and again on 22 Dec 2026.
- **YAML reads a leading zero as octal**, and a result with a second colon
  outside quotes breaks the whole file.
- **A commit command that shows only its last lines hides the hook's line.**
  Search the output for "passed".
- **A shell that moves into a folder stays there.** Start each command from
  your worktree's top.
- **`WinError 1450` at collection means the PC ran short of memory**, not that
  a test is broken (`RULES.md`).
- **When a test fails, write down its name before running anything again.**
- **A subagent's hand-back is a claim, not a finding.** Check it before use.
- **Files are changed with the file tools only**: no shell here-documents and
  no `sed -i`.

## For the lead

What is open is at the top: "The closing report: what it has to do" and "Open points for the lead".

### Standing notes

**Before the next harness check is run**, the registry check is made to open its
reports (the owner, 23 Dec 2026). A test in `tests/research/test_lab_registry.py`
fails when one is registered, and says what to build.

**The hook** is `research/lab/pre-commit.sh`, copied as `git show` gives it to
the main folder's `.git/hooks/pre-commit`; the one before it is beside it, as
`pre-commit.before-24-dec-2026`. A change to the file is not in force until it
is copied again, on the owner's word. The change of 24 Dec 2026, in the comment alone, was
copied that day at 12:34pm NZ. Which tests are run is `research/lab/hook_set.py`, which the hook
reads from the branch it runs in. A workstream that closes is added to `CLOSED` there.

**Its time, before and after 25 Dec 2026** (`phase_2/results/hook_times_*.json`; no other test run was on the PC):

| Run | Tests | Seconds | Seconds of work, over four workers |
|---|---|---|---|
| Before, three runs | 3,712 | 308.5, 277.5, 295.7 | 1,051, 1,009, 896 |
| After, two runs, turn about with the last two | 3,759 | 217.9, 195.6 | 725, 648 |
| After, with WS-02's tests in it, one run | 4,311 | 227.2 | 774 |

- **Nothing was measured with two sessions working.** The work is 28% less, so those runs should fall in step, and nobody has seen it.
- **The PC's own speed moves the times.** Under a long load its processor slowed from over twice its base speed to about 80% of it,
  and files nobody had changed took up to 70% longer (read off the screen that day, in no result file). Compare two commits turn about, never one now and one an hour ago.
- **Where the time goes now** (774 seconds of work): 25% `test_lab_harness_registry.py`, 17% WS-02's tests, 13%
  `test_lab_registry.py`, 5% `test_lab_registry_combination.py`, 3% WS-06's.
- **What is left is mostly git.** The registry check asks git four questions for each report. One test, the check of the program's
  own registry, takes 16 seconds with 42 reports, is in the short set too, and grows with every workstream. If the time comes back,
  asking git once for a file's reports is the place to start.
- To time it again: `python -m research.workstreams.phase_2.hook_times <name>`, with nothing beside it.

**How the tests share what they set up** (25 Dec 2026). A made-up run that many tests read is made once in a process
(`_the_run`, `test_lab_harness_registry.py`), a small repository once (`tests/research/kept.py`), a made-up name of WS-06's once
(`ws_06/made_up.py`). Each test gets a copy of its own. **A test that changes the lab, or the registry first, makes its own run
with `harness.evaluate`**; `_the_run` refuses it. That the tests still catch what they are for was shown with 79 planted faults
(`phase_2/hook_faults.py`, `results/hook_faults_1.json` and `_2.json`).

**When the lab's code changes**, the baseline is run and compared the same way:
`research/workstreams/phase_2/baseline_names_rerun.py` and
`baseline_names_compare.py` are the pattern: its rule names the pin's fields, and
it passed on 23 Dec 2026. The baseline does not call the harness. For a change to
`engine/`, the pattern is `baseline_engine_words_rerun.py` and its compare.

**The latest baseline is `returns_with_...`** ("The returns", at the top). Hold the next one to it. For a change to the prices the pattern is
`baseline_returns_rerun.py` and its compare: once with the change taken out in a copy, which must be equal, and once with it in.

**An unfinished merge** (the owner, 25 Dec 2026: "the registry check must not read an unfinished merge as a finished one").
Merge `main` in one step, whatever conflicts: the way round of 24 Dec 2026, in two steps, is not needed any more. When a merge stops at
a conflict the hook runs before the merge is a commit, and `HEAD` has nothing of what the merge brings. So where `HEAD` does not
hold a thing, the check now asks the commit being merged in:
- a report counts as committed where it is staged, and on disk, exactly as that commit has it. One changed on the way, staged or
  not, is refused, and so is one the other branch changed after it was added;
- a combination entry is held to its first commit there. Until then a bad one a merge brought was let through without a word;
- a lead's clearance a merge brings is read, by the check alone. A run still refuses it, and still needs a clean working copy.

Met for real that day: with WS-02 being merged in, the old check found 16 problems, one for each of its reports, and the new one
none. **A merge with no conflict runs no test on this PC**: git does
not call the pre-commit hook for it. GitHub's run on the pull request is its check. `git merge --no-commit --no-ff`
and then `git commit` runs the hook on it.

**The pin moved on 23 Dec 2026**, on the owner's word, to `975364f`: only the
engine's comments changed, and the baseline gave the same figures. A branch made
before it is off the pin until it merges `main`; its reports would say so.

**The owner's name** stays in 12 files, 61 times, and no more is to be taken out
(`RULES.md`, "Where the work happens", says which and why).

**A run again** (his choice A, 14 Dec) and **a stamp cleared** (22 Dec) are
blocks in a lead's file. `phase-2.yaml` does not exist yet: make it
with the first of them, on a branch of the lead's own. It reaches `main` by
pull request, which is the owner's to merge.

```
runs_again_20_dec_2026:
  WS06-MOM:
    sp500:
      his_words: "..."
      reason: ...
      earlier_report: research/workstreams/ws_06/results/WS06-MOM_sp500_run1.json
clears_20_dec_2026:
  WS06-MOM:
    sp500:
      his_words: "..."
      reason: ...
      report: research/workstreams/ws_06/results/WS06-MOM_sp500.json
```

Each `runs_again` line allows one more run. The earlier report is renamed
(`_run1`, the `.json` and the `.md`) and committed first. After a run that
stopped partway, the line names its record.

**When a change to `engine/` reaches `main`** (his word, 22 Dec 2026): the lab
is then off its pinned engine, and every report would say so. The lead runs
the 2021-26 baseline and compares it with the saved one, value by value, and
the pin (`research/lab/engine_pin.py`) moves only on the owner's word. No
workstream moves it. The pattern is of 22 Dec, in
`research/workstreams/phase-1/audit2/`: `gate1_baseline_rerun.py` (from a
fresh worktree), `gate1_baseline_compare.py`, and `engine_change_reach.py` with
`engine_change_reach_links.py`, which say whether the lab reaches what changed.
Each writes a new result file and never over an old one.

**At a workstream's merge**: before its branch is pushed, check that it
changes nothing outside Section 9's list, `research/lab/` and the lead's
registry files above all, but for its red team's own path
(`research/reviews/ws_XX_review.md` and `research/reviews/ws_XX/`), and that none of its commits or commit messages
holds what `RULES.md` keeps out of them. Then add the lead's own part: one
line in `LOG.md`, and its literature notes moved to `research/literature/`.
It goes on the workstream's branch as the last commit before its pull request,
after the lead has checked that the branch touches only its own paths (his
ruling, 23 Dec). Then the branch is finished, and its session may push its own branch
and open its pull request (`RULES.md`, "Who pushes"). The owner decides the merge.

**The lists**: Phase 4 holds 20 items (`registry/ws-00.yaml`, `phase_4_list`),
Phase 3 holds 5 (`phase_3_list`: the one lockbox run needs a code change
first; the 13 spin-offs of ruling V, by name, are settled before the lockbox is opened).

**When the scheduled jobs run, NZ time** (daylight time, UTC+13; on the
24-hour clock). A push to `main` starts none of them and disturbs none under
way.

| Job | When (NZ) |
|---|---|
| Creator scan | every day 01:00, 07:00, 13:00, 19:00 |
| Bots, before the US open | Tue to Sat 01:30 |
| Bots, the daily run | Mon to Fri 10:45 |
| Warm caches | Tue to Sat 10:30 |
| Leaderboards | Sun 02:10 (S&P 400), Mon 02:10 (S&P 500) |
| Snapshot | Mon and Thu 04:30 |
| Validation | the 1st 17:00 and the 2nd 05:00 |

A clear time to push: 14:00 to 18:30 NZ, any day but the 1st of a month.

## Tests

- After `main` was merged into the branch (22 Dec 2026): the whole suite,
  4,341 tests, 4,323 passed, 18 skipped. The skipped: 15 want a Postgres
  address (`TEST_POSTGRES_URL`), 3 want `bash`, which PowerShell lacks. Gate
  1's runs added 17 research tests, so 4,358 are collected.
- **The whole suite runs on six workers, not eight.** On eight, one web page
  test passed its own limit of 30 s.
- The number check of report 01
  (`research/workstreams/phase-1/check_report_numbers.py`): 239 checks, 0
  failed.
- **GitHub runs the whole suite on Linux**, on every pull request and on every
  push to `main` (`.github/workflows/tests.yml`; item 17 of the Phase 4 list,
  built early). It installs the newest versions the requirements files allow,
  so it can fail on a package's new version when nothing here changed (item 19
  is the remedy). This PC's packages are older and are not upgraded without
  the owner's word. The hook on this PC is still the check at each commit.

## What comes next

1. **The pull request of branch `research/ws-18-final-three`**, and its merge, which is the owner's.
2. **The closing report**, in a session of its own, by the list near the top. WS-06's reports were written before a blank by-sector row gave
   its reason, and before a run saved its noise t values. They stay as they are.
3. **Nothing else of the search.** It opens again only by a new ruling (F3).

## WS-02, quality: closed

**All eight entries are not shown** (25 Dec 2026). Seven signals and their combination, `WS02-ALL`, each ran once in
each index, on the tables of filed figures of 24 Dec 2026. None is promoted and none is on the watchlist. **They bring the
program's count of tests to 62.** The FDR step waits for the whole program.

| Entry | S&P 500: mean rank IC, 21 trading days (t) | S&P 400: mean rank IC |
|---|---|---|
| WS02-GPA, gross profit over assets | -0.0020 (-0.14) | -0.0083 |
| WS02-NOA, low net operating assets | +0.0142 (+1.83) | +0.0040 |
| WS02-INVCH, low growth of inventory | +0.0017 (+0.15) | +0.0049 |
| WS02-PACC, low percent operating accruals | -0.0045 (-0.42) | -0.0031 |
| WS02-ACCR, low balance sheet accruals | -0.0150 (-1.43) | -0.0053 |
| WS02-CFOA, operating cash flow over assets | +0.0178 (+1.44) | +0.0087 |
| WS02-DGPA, a year's rise in gross profit over assets | -0.0136 (-1.23) | -0.0230 |
| WS02-ALL, the combination | +0.0041 (+0.51) | -0.0064 |

- **"Not shown" is not "no effect".** Each entry by itself at 95%, in the S&P 500: a true rank IC of 0.05 is
  outside what the months are consistent with for all eight, and 0.03 for six; the size expected before the runs is
  inside for five and at the edge for three. With all eight read at once it is inside for all.
- **WS02-NOA is the nearest**: it meets every rule judged by a sign and fails the bars (1.98 and 2.25).
- **WS02-DGPA's "yes" in the S&P 400 counts against it**: see "The closing report: what it has to do", point 6.

Where things are: the report, `research/findings/ws_02.md`; the review, `research/reviews/ws_02_review.md`, whose ten
issues are each settled where `research/workstreams/ws_02/LOG.md`, part 6, says; the notes on papers,
`research/literature/ws-02-quality.md`, `ws-02-additions.md` and `ws-02-papers-reopened.md`; its own hand-over,
`research/workstreams/ws_02/HANDOFF.md`. **One comment still names the notes' old folder**, at the head of
`registry/ws_02.yaml`: the registry's words are not changed. Read `research/literature/` there.

**No entry is run again, and none is registered because of these results.**

The rest of this section is what WS-02 started from. It is kept for the next workstream that reads the filed figures.

### What a workstream can read of the filed figures

Everything below is ready made and needs no request. The run script asks for
`settings.lab_tables("filed_figures", "filed_for", "market_caps")`, and a feature reads
`filed.figures(view, "<item>")` and `filed.market_caps(view)`. The skill has all 40 items.

| Idea | Items | Member months with every input, S&P 500 / S&P 400 |
|---|---|---|
| Return on equity | net_income, equity | 97.6% / 96.4% |
| Accruals | net_income, operating_cash_flow, assets | 93.8% / 92.4% |
| Gross profit over assets | gross_profit, assets | 53.9% / 54.3%; in 2016 44.7% / 49.2%, in 2024 59.6% / 59.9% |
| Piotroski's score, this year's inputs alone | net_income, operating_cash_flow, assets, long_term_debt, current_assets, current_liabilities, gross_profit, revenue, a share count | 39.0% / 34.3% |
| Operating profitability with overheads | gross_profit, overheads | gross_profit alone 53.7% / 54.2%, overheads alone 53.2% / 47.4%; the two together are not counted |

From `workstreams/phase_2/results/filed_check_two_ways.json` (report 02b, Sections 2 and 3). Every one of them is far
above "enough values" (20 names in half of the months). Coverage is the narrower question:
a signal on half of the index is a signal about that half, banks and property left out.

**What it cannot read without a request**
- **More than one year back.** `filed.figures` gives the newest figure and the one a year
  before. Five years of margins or earnings (quality minus junk, stability, earnings
  volatility) are not handed over, and an earlier scoring day (`view.at`) reaches back to
  January 2016 and no further. The lab's table does hold figures made public from April 2009
  on, so this needs no pull: a request asks the lead to let the helper hand them over.
- **Prepaid costs, deferred revenue and accrued costs.** They are not among the 40 items,
  so the cash-based profitability of Ball and others (2016) cannot be built from its own
  parts. Operating cash flow over assets can, and is another definition.
- Invested capital has no item of its own: the definition says what it is made of.

### What is already seen

- **WS-02's eight rows**, above. An entry close to one of them goes to the owner before it is
  registered (`RULES.md`, 23 Dec).
- **The site's profitability factor is gross margin, net margin, return on equity and
  debt to equity** (`engine/screener.py`, `_score_profitability`). Its result alone has been
  read in both periods, as figures with no verdict: 2016 to 2021, S&P 500 +0.0061 (t 0.43)
  and S&P 400 -0.0134 (t -1.05) (`registry/ws-00.yaml`); 2021 to 2026, -0.0023 (t -0.20) and
  +0.0078 (t 0.72) (report 00, the baseline). So an entry on a margin or on return on equity
  is close to a row already seen: it goes to the owner before it is registered (`RULES.md`,
  23 Dec).
- **That factor is also one of the four controls**, and the controls skip the fourth quarter
  on about 84% of name-dates. An entry here can look new only because it repairs that. Its
  findings report says so beside the incremental row.

### The known limits that touch it

All are under "Known limits that stand" above, with their sizes in report 02b.

| Limit | What it asks of an entry |
|---|---|
| Gross profit is thinner in 2016 to 2018 | Give coverage by year |
| Banks and property companies have no gross profit and no current assets, and a bank's revenue is before its interest cost | The definition says what it does with them |
| Overheads are filed by about half of the companies | A blank is not a zero: a company that files none has costs elsewhere |
| A figure at another scale: 0.16% of member months at most in any item; share counts 0.13% | An entry on a change in the share count (Piotroski's) registers the size of change it treats as blank |
| Two bases with no second version: up to 5.6% of the cost_of_revenue figures put together from pieces | Known limit in the findings report |
| A line that can be below zero keeps a wrong sign (depreciation) | The same |
| net_income, equity, pretax_income, interest_expense, receivables and research_and_development come from tags that differ in meaning | An entry on the level of receivables or interest_expense gives the share from each tag (`filed.share_by_tag`) |
| A new holding company's small balance sheet before its merger | Known limit in the findings report |

**Two more from WS-06's review.** A feature built from counts, as Piotroski's is, takes the
difference of the counts first and divides after: two names with the same count must get the
same number. And a score from 0 to 9 has many equal values, so the ticker decides who is in
which fifth: read those rows with that in mind.

### The combination's steps, in order

The skill has the template and the words ("The combination entry, WSXX-ALL").

1. Settle the list. Two near copies count twice: look at how alike the entries rank the
   names, from rankings alone, before anything is registered.
2. Register every entry and `WSXX-ALL` in one commit.
3. Build every feature, and `research/lab/features/ws_XX/combined.py`.
4. Show enough values, one index a run, and commit each file. The two can run side by side,
   and take up to about seven minutes: `python -m research.lab.enough_values ws_XX sp500`,
   then `sp400`.
5. An entry that does not give enough is taken out by a dated line under `taken_out`, before
   the first run. Rename both files (`_run1`) and show the rest again.
6. Run the entries one at a time, each index's files committed before the next.
7. Run `WSXX-ALL` last. After step 6 has begun nobody leaves the list, whatever it shows.

WS-02 took all seven. Its files are the worked example of the combination.
