# Phase 0 hand-over

First written 3 Dec 2026 (12:30pm NZ) for the session that wrote the report.
**Updated the evening of 3 Dec 2026 (NZ), part-way through Tane's review of
that report.** The first section below is the current state. Everything after
it is the earlier note, kept because its detail still holds.

Read this, then `research/PROGRAM.md`, then `research/plans/phase-0-plan.md`.
The full record is `research/LOG.md`, `research/CHANGELOG.md` and
`research/registry/ws-00.yaml`. Where this note and those disagree, they win.

## Read this first: Tane's review, in progress

**Phase 0 is finished and accepted (3 Dec 2026).** The report is
`research/reports/00-audit.md`. All 11 decisions in its Section 11 are
answered, and the five gate items in its Section 14 are done. **Phase 1
starts in a fresh session:** begin with the plan items in the report's
Section 15, `research/PROGRAM.md` Section 6.3 (the time splits wait for
Tane's confirmation), and the one-time 2016-2021 test (report, Section 8).

### Branches (nothing is pushed)

| Branch | At | What |
|---|---|---|
| `research/phase-0` | merged into `main` on 3 Dec | The research work and the report. It was squashed for publication first. **The full history is the local tag `research/phase-0-archive`, which is never pushed** |
| `main` | holds everything, research included | **The main folder is on `main` and stays there.** Tane does every push |

**Everything is on `main` (3 Dec 2026).** The eight production branches
(`test-broker-keys`, `harness-guard`, `lean-lock`, `spy-line-note`,
`pre-push-hook`, `snapshot-job`, `track-record-note`,
`guest-readonly-pages`) were merged and Tane pushed them to GitHub and to
the website. `research/phase-0` was merged after that, on his word. The suite
passed after every merge: 2,176 passed, 15 skipped at the end (2,191 tests).

**Live since 3 Dec:** the snapshot job (first real run 10:14pm NZ; timers in
place; first timed run Monday 7 Dec, 4:30am NZ), the monthly copy to Tane's
personal OneDrive (a Windows scheduled task), the lean lock, the guest
pages, the track-record wording, the SPY note and the bot guard.

**Still open, small:** the first timed snapshot run on Monday 7 Dec proves
the GitHub secret holds the write token (a same-day manual run wrote
nothing); the snapshot job is not yet in the daily log check.

**Working copies.** Tane uses the main folder for his own local runs. Do not
switch its branch. Do branch work in a working copy under
`.claude/worktrees/` (ignored by git). A working copy has no `.env`, so
anything run there falls back to an empty local database: run things that
need the real settings from the main folder. The research raw data
(`research/data/raw/`) exists only in the main folder; the number check
needs it, so run that from the main folder.

### The 11 decisions

| # | Decision | State |
|---|---|---|
| 1 | Accept the report and the cleanup list (the Phase 0 gate) | **Accepted by Tane on 3 Dec.** The five gate items are done (report, Section 14). Phase 1 starts in a fresh session |
| 2 | The `WS00-H2016` pre-registration | Approved, 90% gate as written, plus a comparability check and an Alpaca source test that comes first |
| 3 | Paid delisted data | Stay free. The source test ran: 8 of 8 covered |
| 4 | Each index on its own stored window | Confirmed for Phase 0. From Phase 1 on, one shared month-end calendar. Led to the identity rule, the 254-name re-check, the ACE ruling, a replacement sample (6 of 6), the measured splice effect, the padding rule and a new limit in the pre-registration |
| 5 | Finnhub | The one pull is accepted; "ask first" stays, with a call count, a pace no faster than 30 a minute and a window away from the live jobs. No live job ran during the pull. Survivorship column C was corrected |
| 6 | The snapshot job | Build it. Built on `snapshot-job`. Tane ruled "save what passed", then **approved it for deploy as built (3 Dec)**. The PC's read-only token is `HF_SNAPSHOT_READ_TOKEN`; the monthly copy is a Windows scheduled task writing to his personal OneDrive. **Waiting on Tane's deploy steps** |
| 7 | The 37 feature labels | Approved 3 Dec, with row 38 added (MEASURE-FIRST) and three changes: row 11 stays CUT but removal waits for WS-05 and WS-10; the track-record note is changed now, on its own branch; a demo-value column is added. Report Section 5 |
| 8 | Golden cross shares the harness's Alpaca account | Leave the account as it is (3 Dec); three points recorded; a guard in code on branch `harness-guard`; dividends checked: Alpaca credits stock dividends to the bots but did not credit SPY's $24.79. Report, end of Section 6.1 |
| 9 | Top 15 is outside its backtest's range | Left running (3 Dec). Six possible reasons recorded; the universe question is checked first when Phase 5 starts; a live bug before 29 Nov cannot be ruled out. First job of Phase 5. Report, end of Section 6.3 |
| 10 | The bot page's SPY line starts a day late and leaves out dividends | A note under the chart now (branch `spy-line-note`); the line itself is fixed in Phase 5 |
| 11 | A public-repo check before any push of this branch | Decided 3 Dec: every per-account figure taken out (4 accounts, 1 active user); the branch squashed, the full history kept as a local tag; a pre-push check installed as a git hook |

After 11, go back to decision 1.

### How Tane runs this review

- One decision at a time. Present it in plain English with the measured
  numbers and a recommendation, then end on one question.
- **Commit to `research/phase-0` after each decision.** No Claude attribution.
  No push.
- His answers often add work. Do it, measure it, log it, then go on.
- "Stop and report if any fails" means exactly that: bring the failed names
  before doing anything else. Do not work around a failure.
- Measure, don't assume. When a reported number changes, the report keeps the
  first figure beside the new one, and `CHANGELOG.md` and `LOG.md` say why.
- Record each decision in the report (Section 11 and the section it belongs
  to), the registry where it binds, `CHANGELOG.md` and `LOG.md`.

### Rules made during the review (where each is written down)

| Rule | Where |
|---|---|
| Finnhub: ask first, with the call count, a pace of at most 30 a minute, and a time window away from the live jobs' scheduled starts | `research/data/LIMITS.md` |
| Do not read the `fundamentals_cache` table whole again (it is 200 MB) | `research/data/LIMITS.md` |
| A price series is used only if it passes the identity rule; length is never the reason to keep an answer; a series ends at its last bar with volume | `research/lab0/identity.py`, `past_prices.py`; registry `WS00-H2016` `identity_rule` and `phase_1_conventions` |
| From Phase 1 on, one shared month-end calendar for both indexes | registry `phase_1_conventions` |
| Before 2021, identity rests on the change log alone | registry `WS00-H2016`, limit 6 |
| The 2016-2021 test: gate 0 passed (8 of 8, then 6 of 6 on the replacement sample); ACE is a change-log quirk | registry `WS00-H2016` |

### Before any push

- **The pre-push check is this PC's git hook.** It blocks a push that adds a
  token, a database address with a password, a personal email, a user folder
  path or an account number, and it refuses to push anything named
  "archive". Source: `scripts/pre_push_check.py`. After changing it,
  run `python scripts/install_pre_push_hook.py` again. Git hooks are
  not part of a commit, so a fresh clone on another PC needs the install
  step.
- **Nothing per account is published.** Usage evidence keeps aggregates only
  (`research/lab0/publishable.py`). The full figures are in the archive tag.
- **Never push `research/phase-0-archive`.**

### The number check

`research/workstreams/ws-00/check_report_numbers.py` reads every number the
report quotes back from its result file. Last run: 528 checks, 0 failed.
**Run it after any edit to the report**, and add a check for any new number.

```
python research/workstreams/ws-00/check_report_numbers.py
```

(Set `PYTHONPATH=.` first, or run it with the repo root on the path.)

### The snapshot job (decision 6)

- **Approved for deploy by Tane on 3 Dec, as built,** including the per-index
  leaderboard checks and `SNAPSHOT_ALLOW_SMALLER`.
- Code: `engine/snapshot.py`, `scripts/snapshot_data.py`,
  `scripts/mirror_snapshots.py`, `scripts/setup_snapshot_copy_task.py`,
  `.github/workflows/snapshot-data.yml`, on branch `snapshot-job` only.
  Deploy checklist: `git show snapshot-job:docs/snapshot-job-deploy.md`.
- Tests on that branch: 1,791 passed, 12 skipped (the 12 need a scratch
  Postgres).
- The second copy reads the dataset with `HF_SNAPSHOT_READ_TOKEN`, never the
  write token. It goes to Tane's **personal** OneDrive
  (`$env:OneDriveConsumer`); on this PC `$env:OneDrive` is the university
  one. A Windows scheduled task runs it on the first of each month, catches
  up after a missed start, and writes a log file.
- Checked on the real database: the job runs as `copilot_app` in a read-only
  transaction, and the owner role is refused before anything is read.
- **Waiting on Tane:** create the private Hugging Face dataset and its two
  tokens (write for GitHub, read-only for the PC), set the GitHub secret
  `HF_SNAPSHOT_TOKEN` and variable `SNAPSHOT_DATASET`, do the first real run
  from the PC, set up the scheduled task, merge, then re-run
  `python scripts/setup_github_timer.py --apply`.
- **Still open:** the Hugging Face store has never met the real service (the
  checklist's step 4 is that test); the scheduled-task setup has never
  created a real task (its `--apply` reads the task back); the Postgres-only
  tests have not been run.
- **By-hand copies until it is live.** One was taken on 3 Dec. The
  leaderboards written on 5 and 6 Dec (UTC) are overwritten on 12 and 13 Dec,
  so the job must be live by Thursday 10 Dec NZ, or another by-hand copy is
  needed before then. Take it with the job's own script on the `snapshot-job`
  branch (`SNAPSHOT_FOLDER=research/data/snapshots python scripts/snapshot_data.py`),
  which reads about 25 MB. `snapshot_prod.py --weekly` reads 244 MB; do not use
  it again.

### Open items that are not one of the 11

- The Screener's track-record note: every stored result expired by 22 Nov,
  and the page then prints "Not validated yet". The fix (say plainly there is
  no current result, and why) is built on branch `track-record-note` and
  waits for Tane to look at it before merge. Where the result should come
  from is a Phase 1 decision.
- **Dividends: one rule (Tane, 3 Dec).** Every account is measured on total
  return; a dividend owed and not paid is added back in the measurement, not
  the account. **Before Phase 5:** check owed against paid for the three
  stock-holding bots. Not done yet.
- **The projection's lean is off for every viewer today, but only just.**
  The stored S&P 500 result is t 2.05 against a bar of 2.09 (20 independent
  dates). The lean does not look at who is viewing. A later monthly run
  above the bar would switch it on for everyone, on a number the audit found
  overstated. Flagged to Tane; no change made. (`lean_check.json`.)
- **A test on `main` needs Alpaca keys in the environment:**
  `tests/test_price_history.py::test_a_raw_choice_is_remembered_and_handed_back`
  fails in a working copy with no `.env`. Not touched. Flagged to Tane.
- **The test set-up does not clear broker keys.** On this PC a bot-runner
  test that got past the rails would reach the real paper broker. The
  guard's runner tests carry a tripwire for that. Flagged to Tane.
- Feature audit row 38 (the raw-numbers table's history block) needs two
  checks before anything changes: how much space the table would hand back,
  and that nothing outside the repo reads it.
- The survivorship table's column D still holds Healthcare Realty's and
  WestRock's saved returns. The repair is measured beside it (report, Section
  3.5), not folded in.
- 22 of 1,052 names have no analyst recommendation rows stored.
- The feature audit's MEASURE-FIRST rows that wait on the page-view counter
  should be re-read in mid-January 2027.

### Things that bit during this session

- **This PC's `.env` `DATABASE_URL` is production, as `copilot_app`.** Any
  script that imports `db.session` reads production unless it starts with
  `research/lab0/guard.use_scratch()`.
- **Do not write a file that contains backslashes through a shell heredoc.**
  `\n` arrives as a real line break and `\b` as a control character. Use the
  Write tool, or write a patch script with it and run that.
- Switching between `research/phase-0` and `snapshot-job` in the one checkout
  works only with a clean tree. `research/data/` is ignored on both branches,
  so the data on disk survives the switch.
- Research tests: 270 passed, 3 skipped.

---

*The earlier note follows. Its "Where things stand", "Waiting on Tane", "What
Step 8 must still produce" and "Starter prompt" sections are superseded by the
section above.*

## Where things stand

Branch `research/phase-0`, last results commit (see local archive); the commit after it
adds this note. Not pushed. It differs from `main` only under `research/`,
`tests/research/` and `.gitignore`.

Tests on this branch: full suite 1,936 passed, 13 skipped. Research tests 247
passed, 3 skipped (the 3 need `TEST_POSTGRES_URL`).

| Plan step | State | Where the result is |
|---|---|---|
| 0 Setup, guard, production copy, pre-registration | Done | `LOG.md` |
| 1 Provider limits | Done | `research/data/LIMITS.md` |
| 2 Rebuild loop, Gate 1, Gate 2 | Done, both gates passed | `results/gate1.json`, `gate2a.json`, `gate2b_*.json` |
| 3 Survivorship, stages 0 to 5 | Done | `results/membership_stage1.json`, `survivorship_stage2.json`, `survivorship_stage34.json` |
| 3 Decision matrix for delisted data (stage 6) | **Not written. Step 8 writes it.** | See "What Step 8 must still produce" |
| 4 Baseline autopsy (15 registered questions) | Done | `results/s1_split_test.json`, `factor_tables.json`, `step4_rescored.json`, `step4_panel_tests.json` |
| 5 Feature usage audit | Done | `results/feature_usage_audit.md` |
| 6 Bot audit and backtests | Done | `results/bot_audit.md` |
| 7 Snapshot job proposal | Done, design only | `results/snapshot_proposal.md` |
| 7b Was 2016-2021 ever looked at | Done: no trace found | `results/holdout_2016_2021_search.md` |
| 8 Report `research/reports/00-audit.md` | **Not started. Next.** | |

All `results/` paths are under `research/workstreams/ws-00/`.

**After the report: stop for Tane's review. Phase 1 must not start.**

## What Phase 0 found

Numbers are in the log and the result files; this is the short version. The
report must take every number from its result file, not from this list.

### The score (Steps 2 to 4)

1. **The validated score has four factors, not six.** Sentiment and analyst are
   off in the monthly job. This goes in the report's opening lines (Tane's
   change 6).
2. **Survivorship is real in both indexes.** Today's lists are applied to every
   past date. Membership was rebuilt by date (exactly 500 and 400 companies on
   every date) and 254 past members were added back with prices and filings.
3. **Split look-ahead in historical market cap is real.** The engine multiplies
   a split-adjusted price by an unadjusted share count. Affects 7.3% of S&P 500
   and 3.7% of S&P 400 name-dates. The same error applies before spin-offs.
4. **Together those two take S&P 500 valuation from t 3.11 to t 1.05** (91-day
   grid), and bring the S&P 400 composite up to the S&P 500's level.
5. **Cleanest test (60 separate months, true members, corrected market cap,
   dividends included):** composite +0.027 (t 1.80) in the S&P 500 and +0.023
   (t 1.66) in the S&P 400, against a bar of 2.00. No factor clears the
   four-factor bar of 2.58. The composite is not distinguishable from valuation
   alone. About a third of its IC is sector lean.
6. **More input faults, measured:** the "trailing twelve months" skips the
   fourth quarter for about 84% of name-dates; share counts over 400 days old
   on 13% of S&P 500 name-dates; no share count at all for about 19% of names;
   EPS growth across a split on 1 to 4%. Repairing the quarter and the EPS
   changes most scores by about 5 points but does not move the IC beyond noise.
7. **Sector thresholds are not shown to help.** Generic curves do as well.
8. **64 of 500 and 68 of 400 names are scored on generic curves** because no
   keyword matches their industry.
9. **Ticker reuse in the platform's price data:** SharkNinja (SN) and Talen
   (TLN) carry another company's bars before they listed.
10. **Filing times:** about 60% of annual and quarterly reports arrive after
    the close; the 91-day grid buys at the as-of close.
11. **Four against six factors on the live leaderboard:** rank correlation
    0.985, but a cut-off of 75 picks about four times as many names on four
    factors (45 against 11 in the S&P 500).

### Feature usage (Step 5)

12. **One active user.** 4 accounts, 1 active user.
13. **37 rows labelled:** KEEP 16, MEASURE-FIRST 10, SIMPLIFY 5, CUT 3, MERGE 3.
    Nothing deleted.
14. **Clear evidence of no use:** the manual Paper Trading page (7 orders ever,
    last 24 Aug 2026); saved scores and saved backtests (0 rows each, ever);
    the historical analyst and news-tone inputs (last run 25 Jul 2026).
15. **Seven features leave no trace** (Health, News page, cross-signal box,
    Backtesting, Assistant, on-demand screens, bot page views).
16. **A protected warning has gone quiet.** The Screener's per-ticker
    track-record note reads a result that lasts 120 days; the newest is from
    25 Jul, so all expired by 22 Nov.
17. **Sentiment and analyst carry 25% of the score's weight and are not
    validated.** Headlines take 61.1 MB, 17% of the database.

### Bots (Step 6)

18. **All five trail SPY after three months** (31 Aug to 1 Dec 2026, SPY total
    return -3.41%): golden cross -3.00%, Strong Buy -5.98%, top decile -6.52%,
    top 15 -13.43%, creator -14.46%.
19. **Golden cross has never traded.** It shares one Alpaca account with the
    SPY harness; the account's only order is the harness's $10,000 SPY buy of
    1 Sep. It holds 100% SPY, not 95%, and received no SPY dividend.
20. **Fills cost 17.9 basis points on average** against the official open (224
    fills; median 2.0; 32.0 when filled later than a minute after the bell).
21. **The simulator reproduces the live bots.** Every replayed run matches the
    journal for all five, bar the harness's launch-day order. Path check inside
    tolerance.
22. **Score-bot backtests, 58 months to Jul 2026, SPY 13.4% a year:** platform
    scores 17.2% to 25.7% a year; corrected scores and true members 5.9% to
    18.9%. Corrected is lower in all 8 pairs, by 8.6 points on average.
23. **Nothing clears the luck bar.** 16 runs counted. Highest Deflated Sharpe
    Ratio 0.88 (platform), 0.18 (corrected); bar 0.95.
24. **Top 15's live result is outside its backtest's range** (the 1% point).
    Strong Buy, top decile and golden cross are inside.
25. **Golden cross, 1993 to 2026:** 9.21% a year against SPY's 10.68%; largest
    fall -32.3% against -55.2%; 16 round trips.
26. **Predictions:** 2, 3 and 5 held; 1 (fill cost) and 4 (all bots inside
    their range) did not.

### Snapshot proposal (Step 7)

27. **Lost every week today:** 898 leaderboard rows (overwritten) and about
    20,000 headlines (deleted after 10 days).
28. **A year of snapshots is about 185 MB as files** (about 50 MB without
    headline web addresses). The database is ruled out: headlines alone would
    need about 1.3 GB a year and it has 137 MB free.
29. **Recommended store:** a private Hugging Face dataset (94 of 105), then a
    private GitHub repository (81), then Supabase Storage (65). Twice a week,
    read-only against the database, files never overwritten.

### PROGRAM.md figures to correct in the report

- The "2.58" multi-factor bar: the stored run used 2.76; 2.58 is the four-factor
  bar at 60 monthly dates.
- "15 clients": 14 exist.
- "Holdout looked at twice": nothing in the repo supports it; it entered the
  file on 2 Dec 2026.
- "Golden cross level with SPY": true only because its account is the SPY
  harness's. It has never placed an order of its own.
- "All five trail SPY (-3.8%) ... creator at -17.1%": those were the figures on
  an earlier day. As of 1 Dec, SPY is -3.41% with dividends and creator is
  -14.46%. Say which date a figure is for.
- "1,674 tests": pytest collects 1,699 outside `tests/research` on this branch;
  `main` now has 24 more (the page-view counter).
- Right as written: t = 2.05, 30,027 points, valuation t = 3.12, Sharpe error
  about +-2.0.

## The page-view counter (not part of the research branch)

Tane approved it after Step 5. It is production code, so it was built on its
own branch from `main`, not on `research/phase-0`.

- Commit `8e2ae4a` ("Count page views by day, page and role"). Merged to `main`
  and pushed to GitHub on 3 Dec at Tane's request. Tane applied migration
  `b1f4e6a2c9d0` and deployed the Space.
- **Live and verified on 3 Dec, 12:30pm NZ.** The Space runs `8e2ae4a`. A guest
  visit to the home page produced one row in `page_views` (`main`, `guest`, 1).
  That first row is the lead session's own test visit.
- The table: `page_views (day, page, role, views)`. `day` is the UTC date.
  A count only: no user id, email, ticker or typed text. Code:
  `engine/page_views.py`, the hook in `app/_auth.py`.
- **Re-read the MEASURE-FIRST rows after about six weeks** (mid-January 2027):
  Portfolio Health, cross-signal box, Backtesting, Assistant, News page.
- `research/phase-0` was cut before that commit, so `engine/page_views.py` does
  not exist on this branch. Read `page_views` through `prod_read.py`.

## Tane's decisions that are not in the plan file

- **2016-2021:** "Not sure: treat as untouched." No score-versus-return number
  before each index's stored window. The search (Step 7b) found no trace of an
  earlier evaluation, but cannot prove there was none. So the Phase 1
  pre-registration must say the period **may have been seen**: a pass there is
  supporting evidence, not a clean holdout, and live forward data stays the
  decisive test. `WS00-H2016` in the registry still has to be written this way
  (Step 8). WS00-X1 bears on it: on 1 Jan 2016 the engine can score all three
  fundamental factors for only 59% of the names.
- **Stopgap:** one read-only copy of production (done, 2 Dec). The recurring
  snapshot job is only proposed.
- **Delisted data:** free routes only. Financial Datasets has no plan and a
  zero balance; it stays in the priced-options table as untested.
- **Forward returns:** total return is the main figure, price-only beside it.
  Gate 2 reproduces on price-only.
- **Share counts and splits:** scale the count by the ratio where a split falls
  between the share count's date and the as-of date; flag and count.
- **Page-view counter:** approved 3 Dec; built, deployed, verified.
- **Pushing:** Tane asked for `main` to be pushed once, for the counter. That
  does not extend to the research branch. `research/phase-0` is not pushed.

## Waiting on Tane

The report should list these as the decisions waiting on him.

1. **S&P 400 window.** Run on its own stored window (from 28 Jul 2021); the
   S&P 500 from 1 Sep 2021. Asked twice, not answered. Keep using these.
2. **Finnhub.** `LIMITS.md` said research does not call Finnhub. The lead
   relaxed that once (260 paced calls for past members' sectors). Flagged, no
   objection yet. Do not call Finnhub again without asking.
3. **The snapshot proposal's five answers:** build it or not; where to keep it;
   headlines with or without web addresses; whether to keep the raw numbers the
   score read; twice a week or daily. Each week that passes loses that week's
   scores. The next leaderboards are written on 6 and 7 Dec NZ time.
4. **The feature audit's labels.** 37 proposals; nothing is acted on until he
   approves each one. The one that touches an honesty feature is the expired
   track-record note.
5. **Golden cross sharing the harness's account.** A bot matter; nothing was
   changed.
6. **Top 15 outside its backtest's range.** Reported, not acted on.
7. **The bot page's SPY line** starts a day late and leaves out dividends (up
   to 0.7 points on a bot's gap to SPY).
8. **A public-repo check before any push of this branch:** decided 3 Dec.
   Every per-account figure came out (see the first section).

## Rules that hold

- Every research script starts with `research/lab0/guard.use_scratch()`, before
  any `engine` or `db` import. `.env`'s `DATABASE_URL` is Postgres on this
  machine, not SQLite.
- Production is read-only, through `research/lab0/prod_read.py` only. Never
  write to it. No production code, schema, bot, schedule or production-data
  change without asking Tane first.
- Alpaca: reading accounts and orders is fine. Never place, cancel or change an
  order, and never touch `bot_config`.
- Pre-register in the registry before computing. Count every variant. A change
  of method goes in `CHANGELOG.md` before the run.
- No score-versus-return number before each index's stored window.
- Test-driven development for every `lab0` module. Tests live in
  `tests/research/` only.
- Commit to `research/phase-0` after each finished step. No Claude attribution
  in any commit. No push. Nothing to `main`.
- Free tiers only. No sign-ups, even free ones, without asking.
- Alpha Vantage: at most 8 calls a day, each written in `LOG.md` before it is
  spent. 4 were used on 2 Dec 2026; none on 3 Dec.
- Plain English, bottom line first, numbers grounded in data, NZ time.
- Stop and report after each step, and wait for Tane's go-ahead.
- Skills (PROGRAM.md Section 9A): `research-desk:decision-matrix` for the
  delisted-data options, `superpowers:systematic-debugging` for any failure or
  any number that looks too good, `superpowers:verification-before-completion`
  before the report is called done.

## What Step 8 must still produce

The report is `research/reports/00-audit.md`. The folder exists and is empty.

1. **Bottom line first.** "The validated score has four factors, not six" in
   the opening lines.
2. **The five Phase 0 sections** (PROGRAM.md Section 5):
   - Data audit: one row per client (14, not 15): what it provides, history
     depth, point-in-time or not, rate limits, failure modes, coverage. Limits
     are in `LIMITS.md`. Survivorship and sector assignment go here. So does
     how far back usable filings go (WS00-X1).
   - Baseline autopsy, including the mid-cap diagnosis.
   - Feature usage (summarise `feature_usage_audit.md`; link it).
   - Bot audit (summarise `bot_audit.md`; link it).
   - Snapshot proposal (summarise `snapshot_proposal.md`; link it).
3. **PROGRAM.md corrections** (list above).
4. **The pre-registration of the one-time 2016-2021 test,** written as "may have
   been seen", and the `WS00-H2016` registry entry. It runs in Phase 1, once.
   Nothing is computed for it now.
5. **The decisions waiting on Tane** (list above).
6. **The priced options for paid data** (plan Step 3, stage 6). Not written yet.
   Alpaca's free data covered every delisted name, so no paid source is needed;
   the report says that and still lists the options (Tiingo, EODHD, Sharadar,
   Polygon, FMP, Financial Datasets) with price, history and delisting
   coverage, in a `research-desk:decision-matrix`. Prices must be read from the
   providers' pages on the day and dated; `LIMITS.md` says delisted coverage at
   Tiingo and EODHD is not verified. Do not sign up for anything.
7. **The known gaps** (below), stated, not fixed quietly.
8. **Every number names the script and result file it came from.**
9. Append to `research/LOG.md`. Run `superpowers:verification-before-completion`.
   Commit. **Stop for Tane.**

The report quotes results; it computes nothing new. If a number is needed that
no result file holds, say so rather than produce it in the report.

## Known gaps to state in the report

From Steps 2 to 4:
- The registered membership overlap check was not done (no free dated holdings
  list). The S&P 400's membership rests on the count check alone.
- John Wiley has no return on 9 dates; Signature Bank's price after its failure
  is not believable (it is unscored); Talen has no total return on 36 rows.
- First Republic, Signature Bank and Cadence Bank have no SEC filings, so they
  are in no IC.
- S2, S3, T1 and the filled-sector test were run on the monthly grid only.
- H1's sector-matched repeat was not done (it needs Tane's holdings).
- Whether sector labels changed over time was not measured (no free source).
- The corrected market cap still uses the engine's share count, however old.

From Step 5:
- No page views existed when the audit was made. "Fixes" is a count of commit
  subjects, not of faults.
- The manual paper account was read through the `.env` keys; a different
  account under the owner's stored keys would not be counted.

From Step 6:
- The backtests are four-factor proxies of six-factor bots.
- The score bots' decision check covers four days of runs (29 Nov to 2 Dec),
  because earlier leaderboards were overwritten. Strong Buy's path check
  covers 2 sessions.
- The creator bot's replayed window holds no order.
- Score-bot backtests use monthly scores; Strong Buy acts once a month there.
- Full-history score-bot backtests wait for the 2016-2021 test in Phase 1.

From Step 7:
- Short interest is believed to be fetchable later from FINRA; not checked.
- Two GitHub facts in the proposal are from memory, not re-read that day.

Still not verified in `LIMITS.md`: Finnhub's documented limit, FMP's free
limit, BigQuery's allowance, Gemini's daily limit, Supabase's read-only
trigger and its data-transfer allowance, delisted coverage at Tiingo and EODHD.

## What is on disk, and what is not in git

`research/data/` is git-ignored except `LIMITS.md` and each folder's
`MANIFEST.json`. The data exists only on Tane's PC. Do not re-download it.

- `research/data/raw/prod_snapshot/2026-12-02/`: the production copy (20 files).
- `research/data/raw/prod_snapshot/2026-12-03-bots/`: a fresher copy of the
  three bot tables.
- `research/data/raw/alpaca_bots/2026-12-02/`: each bot account's orders,
  official daily equity, positions and calendar, plus raw daily bars
  (`bars_raw/`, `bars_raw_from_june/`) and pre-market marks.
  `2026-12-02-ledger/` holds the full cash ledgers. Use the ledger folder for
  dividends; the `.activities` files in the first folder stop at 100 rows.
- `research/data/raw/yfinance/SPY/`: SPY from 1993.
- `research/data/raw/` (rest): SEC facts and filing indexes, Wikipedia change
  logs, archived SEC ticker lists, Alpaca bars for past members, raw,
  split-adjusted and fully adjusted closes for 1,154 names, Finnhub profiles
  for past members, Alpha Vantage's delisted list.
- `research/data/scratch/lab.db`: the scratch SQLite database. Prices for
  today's 900 names live here.
- `research/data/panels/phase0/`: the scored panels (`panel_M_<index>.parquet`,
  `panel_R_<index>.parquet`, the four rescored variants, membership).

## The research library (`research/lab0/`)

Written so Phase 1 can absorb it. Pure functions, each with tests.

| Module | What it does |
|---|---|
| `guard` | Points everything at the scratch database, and proves it |
| `prod_read` | Read-only production access |
| `manifest` | Records what was downloaded, with hashes |
| `edgar_raw` | Cached SEC company facts and filing indexes, by company number |
| `identity` | Which company a ticker meant on a past date |
| `membership` | Index members on a date, from the change logs |
| `load` | Loads filings, prices and sector for current and past names |
| `past_prices` | Alpaca bars "as of" a past date; raw, split or fully adjusted |
| `rebuild` | Scores every name on every date with the engine's own functions |
| `splits`, `market_cap` | Splits read off prices; the market-cap correction |
| `fundamentals_fix` | Derives the missing fourth quarter; EPS on one share basis |
| `returns` | Forward returns with the delisting rule; the monthly grid |
| `stats` | Per-date IC, honest t, paired tests, sector-neutral, incremental |
| `sectors`, `seed` | Sector coverage and fallback; seeding the scratch cache |
| `usage` | Counters for the feature audit (code lines, tests, imports, fix commits) |
| `bot_audit` | Fill cost against the open, market hours, turnover, volatility |
| `bot_sim` | A simulated broker and journal around the bots' REAL decision code |
| `perf` | Growth per year; Probabilistic and Deflated Sharpe Ratio |

## Practical notes

- **Megabytes.** Every database size in the log is in the unit Postgres prints
  (bytes / 1024 squared). Dividing raw bytes by a million gives a figure 5%
  larger and looks like growth that is not there. The lead nearly reported it.
- **`prod_read` refuses any statement containing a write word,** even inside a
  quoted string (`'INSERT'`). Pass such a word as a parameter.
- **A shell here-document with an apostrophe or a stray quote can fail to
  parse,** and then nothing in the command runs. Write longer Python to a file
  with the Write tool and run that. This bit three times.
- **The scratch database is one SQLite file.** Do not run two scripts that use
  it at the same time if one of them writes.
- **A cached price file is never re-asked.** A longer date span needs its own
  folder, or orders before the cached span are cancelled for "no price".
- **Rebuilding what a live bot run saw:** an order the run itself placed must
  not be read as already waiting (match on `client_order_id`), and holdings
  must be valued at the last trade before the run, not the prior close.
- Long jobs: run in the background and wait for the notice.
- Alpaca: asked by today's ticker it follows a company back through renames,
  but can return another company's bars under a reused ticker (SN, TLN). Three
  parallel workers stay under the 200-a-minute limit.
- The Internet Archive refuses connections when asked quickly; 8 seconds apart
  works.
- Follow-ups from the 2 Dec price-cache fix belong to Tane or a side session,
  not to Phase 0: the warm-cache log after 10:30am NZ on 3 Dec, DD's momentum
  at the 6 Dec screen, the Alpaca unadjusted-bars lead on 6 Dec.

## Starter prompt for the Phase 1 session

Paste this to a fresh session:

```
You are the lead session for the research program. Phase 0 is finished and
accepted. This session starts Phase 1 (build the Factor Lab), as described in
research/PROGRAM.md.

Where the work is: on main. Cut a new branch, research/phase-1, from main,
in its own working copy under .claude/worktrees. Do not switch the main
folder's branch: I use that folder for my own runs. A working copy has no
.env, and the research raw data (research/data/raw/) is only in the main
folder.

Read these first, in this order:
1. research/PROGRAM.md
2. research/HANDOFF.md, first section
3. research/reports/00-audit.md: Sections 1, 14 and 15, then Section 8
4. research/registry/ws-00.yaml: phase_1_conventions, phase_1_plan_items,
   WS00-H2016 and not_a_result
5. research/data/LIMITS.md

Before any code:
- Ask me to confirm or change the time splits in PROGRAM.md Section 6.3.
  They are arithmetic from a rule, not yet my decision.
- Give me a short Phase 1 plan that includes the plan items in the report's
  Section 15, and wait for my go-ahead.

Rules that hold:
- Every research script starts with research/lab0/guard.use_scratch().
- Production is read-only, through research/lab0/prod_read.py only. No
  production code, schema, bot, schedule or production-data change without
  asking.
- Alpaca: read only. Do not call Finnhub without asking, and never without a
  call count, a pace of at most 30 a minute and a time window away from the
  live jobs. Do not read the fundamentals_cache table whole.
- No score-versus-return number before each index's stored window until the
  one-time 2016-2021 test (WS00-H2016) has run as registered.
- Nothing per account is published: usage evidence is aggregates only. The
  tag research/phase-0-archive is local and is never pushed. A pre-push
  check guards every push; I do every push myself.
- Run research/workstreams/ws-00/check_report_numbers.py after any edit to
  the Phase 0 report. If a check fails, stop and bring me what failed before
  anything else.
- Commit when I ask or after each decision I make. No Claude attribution.
  No push, nothing to main.
- Plain English, bottom line first, numbers grounded in data, NZ time.
```
