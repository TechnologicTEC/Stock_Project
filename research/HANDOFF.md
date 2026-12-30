# Research hand-over: the program's search is closed, the closing report is written and checked, and the check's eighteen issues wait for rulings

**The answer**: the site's score is not shown to predict returns in either period, and none of the 24 new signals is shown. Nothing passes the false-discovery step and nothing is promoted (30 Dec 2026). The report is `research/reports/03-closing.md`; its first page is for a reader who has not followed the program.

**The search is closed** (ruling F3): "After these entries the search closes, whatever they show. It opens again only for a new source of data or a longer history, by a new ruling." So no workstream starts and no entry is registered or run without one.

**Phase 3 ended with that report** (ruling L9): "No shortlist, no model comparison (WS-14) and no freeze is made, and the lockbox stays closed and unread for a later search. The site's score is not changed on this evidence."

Brought up to date on 30 Dec 2026, from 10:17pm NZ (from the clock), by the session that checked the report, on branch `lead/closing-report`. The standing rules are `research/RULES.md`; the protocol is `research/PROGRAM.md` Section 6. Where this note and the registry, `LOG.md` or `CHANGELOG.md` disagree, they win.

## What comes next

1. **The check is done: `research/reviews/closing_report_review.md`.** Nothing found changes the answer. Both steps come back to every cell of the report's tables, and the order of the commits is clean. It found no high issue, 5 medium and 13 low, each with what it touches and the words that would settle it. The branch is not pushed.
2. **The owner's rulings on the eighteen issues.** Then one session settles them on this branch, through the report's words, and makes the report again. Its starter prompt is below. Then its session may push its own branch and open one pull request (`RULES.md`, "Who pushes"). The owner decides the merge.
3. **Nothing else of the search.** The site's words, the Phase 4 list, the bots (Phase 5) and the cleanup (Phase 6) are each the owner's to start. For the site's words the check left a list of 37 places, each held to its file and lines: `research/reviews/closing_report/site_words.csv`.

**The five medium issues**, in a line each:

- The first page does not say that the watchlist's reading was chosen after every result was known, and calls the other reading "slightly stricter".
- Section 6 names three places where the site's words go too far; the check found 37. Three claims the site makes have no row: the projection's lean, one stock's track record, and the bots' page.
- Two claims marked "Yes" would not be read by a visitor as the evidence has them: "Since 2021 it has pointed the right way", and "have never been tested against returns".
- Section 4 says that longer holds were not judged. Each entry has a verdict at 63 and 126 trading days, and 7 of the 96 clear both bars, 2 of them on the predicted side.
- Section 7 says that the simulator reproduces the bots, and gives the backtests, without the limits report 00 gives: six runs each for the three bots that buy on the score, and four-factor backtests of six-factor bots.

**Of the low ones, one is a wrong date**: "Seven builds of the universe table, 25 to 28 Dec 2026". Five of the seven were made on 5, 5, 7, 7 and 11 Dec.

### The starter prompt for the session that settles the check

```
This session settles what the check of the closing report found. Follow research/RULES.md.

Work in the worktree .claude/worktrees/closing-report, on branch lead/closing-report, which is not on GitHub. Set RESEARCH_DATA_ROOT to the main folder's research/data. Write neutrally, with no names.

Read RULES.md; research/HANDOFF.md to the end of "Open points for the lead"; the review, research/reviews/closing_report_review.md, whole; and the closing report, research/reports/03-closing.md, whole. The owner's rulings on the eighteen issues are given with this prompt: record them word for word in research/LOG.md before any file is changed under them.

For each issue that is accepted, change the words in research/workstreams/phase_3/closing_words.md and make the report again with closing_report.py: the report is never edited by hand. Tests first: tests/research/test_report_03.py holds the report to its sources, so a changed sentence needs its test changed or added, and seen to fail. Then say in the log where each of the eighteen is settled.

Change no recorded result, registry entry, findings report or review, and nothing under research/reviews/closing_report/. Change nothing of README.md, app/ or engine/: the site's words are production work for the owner. Run no entry and no gate, register nothing, and do not make either step again. Read no return. Make no call to SEC, Alpaca or Finnhub.

Commit each step, read the hook's pass line and log its time. If a check or a test fails, stop and show it. When every ruling is carried out, search every commit and message on the branch for what RULES.md keeps out, bring the hand-over, the log and the changelog up to date, then push the branch and open one pull request. Never merge.
```

## Where things are

| What | Where |
|---|---|
| The answer, and everything it rests on | `research/reports/03-closing.md` |
| The false-discovery step and the watchlist: rules and results | `research/workstreams/phase_3/`: `false_discovery.py`, `ws00_tests.csv`, `watchlist.py`, `results/` |
| The report's words, and what puts its tables in | `phase_3/closing_words.md`, `closing_report.py`. The report is changed through its words, and made again |
| The check of the closing report | `research/reviews/closing_report_review.md`; its rules, its two tables and its result in `research/reviews/closing_report/` (`checks.py`, `held.csv`, `site_words.csv`, `results/checks.json`) |
| Each workstream's findings, and its review | `research/findings/ws_06.md`, `ws_02.md`, `ws_18.md`; `research/reviews/ws_06_review.md`, `ws_02_review.md`, `ws_18_review.md` |
| The audit, the lab, and the data put right | `research/reports/00-audit.md`, `01-factor-lab.md`, `02a` to `02d` |
| How a workstream starts, how a feature is run, the scans, what bit Phase 1, what can be read of the filed figures, the returns, the market caps, the stock lists | `research/archive/closing-handoff.md`: this file's old opening and fifteen of its sections, moved word for word on 30 Dec 2026. Read it first if a ruling opens the search again |

**The watchlist** is WS02-NOA and WS18-RDM, by ruling L5 as ruling L7 reads it; in the other reading it is empty. Ruling L5: "Being on it gives no second run, no place in the score, the site or a bot, and no claim. It names what to look at first if the search opens again."

**The program's count of tests is 65**: 41 of WS-00's, 13 of WS-06's, 8 of WS-02's and 3 of WS-18's. A later entry adds to it, and an entry close to a row already seen goes to the owner before it is registered.

**Never run again**: `WS00-H2016`, the four known nulls, any gate, any of the 24 entries, and now the false-discovery step and the watchlist.

## What must not be lost

- **Data that git does not hold.** Worktree `.claude/worktrees/filed-figures-review` has some: do not remove or clean it without the owner's word. In the data folder's scratch keep `returns_part_b_cc.parquet`, to which any later change to a price is held, and `returns_part_b_before.parquet` and `_after.parquet`, which cannot be made again. The older universe tables stay beside the one in use, as `_build1` to `_build6`, and the older control table as `control_table_run1`.
- **What is in use**: the seventh build of the universe table, the control table of 28 Dec 2026 and the filed figures of 24 Dec 2026, each held to its hash (`phase_2/results/feature_tables.json`, `returns_d_controls.json`). The engine pin is `403f7325`. The lab's own copy of the stock lists is changed only on the owner's word.
- **After any change to a table the second reading of the returns reads, a test fails until it is run again.** How: the archive file, "The returns".
- **Two rulings still bind if an event is added or a day is in doubt**, EE and GG: word for word in the archive file, under "The returns".
- **Every call allowed at SEC and Alpaca is spent.** Another needs a new word.
- **The hook is the check.** A commit of nothing but run files, recorded results or notes runs the short set, in under a minute. Any other runs every research test, and so does the commit that holds a hand-over, a session's last: about three and a half to four minutes on 30 Dec 2026. "Every" leaves out the tests of the closed WS-06, WS-02 and WS-18 where nothing they read has changed. A file under `phase_3/` runs everything.
- **The whole suite runs on six workers, not eight**, and GitHub runs it on Linux, with newer packages than this PC, on every pull request.

## Open points for the lead

None touches a recorded result.

- **Two files say that the lockbox is locked "until Phase 3"**: `RULES.md` ("The locks") and `CLAUDE.md`. Phase 3 has ended and the lockbox stays closed (ruling L9). The words were not changed here: they are the owner's to reword.
- **Report 00's first page says that all five bots trail SPY**, and its own table has golden cross 0.41 points ahead. It is a record of its day and was not changed. The closing report says four.
- **The date of Salesforce's report.** The table of filed figures was made on 24 Dec 2026 and the older filing lists were fetched on 25 Dec. They give the report filed on 1 June 2020 (0001108524-22-000007) an acceptance day of 24 February 2022, so a table made again today would date its figures 20 months later. The table in use carries no such date behind a value of WS-18's.
- **FFIN's fault** (ruling F19): a later split is already in its report's share count, and the lab puts it in again. A known limit of the filed share counts. No registered entry of WS-18 reads one.
- **The filed-figures helper stops with a KeyError in one odd month** (`research/lab/features/filed.py`, `_with_the_year_before`): one where no name has a figure a year before and some figure had been filed again. No month of either index is like that.
- **The hashes of the lab's tables, written into each result made from them.** The tables are not in git, so a result that names only its commit does not say which tables it was made on (the review of WS-02, issue 9: `features_match_*.json` and `enough_values_*.json`).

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

## For the lead

What is open is above: "What comes next" and "Open points for the lead".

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

**The latest baseline is `returns_with_...`** (the archive file, "The returns"). Hold the next one to it. For a change to the prices the pattern is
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

