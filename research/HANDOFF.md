# Research hand-over: what a Phase 2 workstream starts from

Written 22 Dec 2026 by the lead session M2 (the merge of Phase 1), and brought
up to date on 23 Dec 2026, last from 10:02pm NZ (from the clock), after all 13 of
WS-06's entries and the approval of two designs; and again on 24 Dec from
12:13am, with the filed figures built, and that morning, with the owner's two rounds of
rulings on them built and checked. It is written for a workstream
session. It replaces the hand-over before it. The standing rules are `research/RULES.md`; the
protocol is `research/PROGRAM.md` Section 6. Where this note and the registry,
`LOG.md` or `CHANGELOG.md` disagree, they win.

**GATE 1 PASSED on 22 Dec 2026.** His words (registry `phase-1.yaml`,
`gate_1`):

> Gate 1 passes. The Factor Lab gives back the stored validation and the Phase
> 0 baseline, and refuses the lookahead, the lockbox and a second run. P1-G7
> failed and stays failed on the record; the noise bar, checked by G8, G9 and
> G10, is its remedy. The site's score is not shown to predict returns in
> either period. The known limits stand as listed. Section 6 is frozen. Phase 2
> starts with one workstream, WS-06, alone: no second one starts until its
> first entry has run on both indexes and I have seen it.

**WS-06's first entry has run on both indexes and he has seen it** (23 Dec
2026): WS06-REV1M, one-month reversal, is "not shown". He has not started a
second workstream. If you are the session of any other than WS-06, stop and
ask the owner.

**All 13 of WS-06's entries have run, each once in both indexes, and none is
shown** (23 Dec 2026, on its branch, not yet on `main`). Its findings report is
written there too: `research/findings/ws_06.md` (`9c7581e`). **"Not shown" is a weak word there**: at a true IC of 0.03 an
entry clears Tier A's bars 23% to 31% of the time, and Tier B's 4% to 7%
(`research/reports/02a-what-the-bars-miss.md`).

Phase 1 is one commit on `main`. The commits of Phase 1 that the records name
by their short hash are on the lead's PC only, under a local tag that is never
pushed: do not look for them. From Phase 2 on, every commit is on `main`.

## Where you start

1. Your prompt is `research/PROGRAM.md` Section 11.2, with your number and
   name filled in. It lists what you read. Read it in parts, by heading.
2. Your worktree and branch, from the main folder, once `main` holds Phase 1
   (WS-06 as the example):

   ```
   git worktree add .claude/worktrees/ws-06-price -b research/ws-06-price main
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
   nowhere else. Do not push: when a piece of work is finished and the lead
   has checked it, the owner pushes the branch, opens its pull request and merges
   it with a merge commit. Every commit on your branch becomes public that
   way (`RULES.md`, "Where the work happens", says what none may hold).
6. At most two workstream sessions run at once, and each starts on the owner's
   word.

## What you start from

- **Not a score that works.** The site's score is "not shown in 2016-2021" in
  both indexes (`WS00-H2016`), and on 2021 to 2026 it points the right way
  but does not clear its bar (S&P 500 +0.0275, t 1.81; S&P 400 +0.0203, t
  1.49). No factor is promoted. "Already-promoted features" is none.
- **A tool that is hard to fool.** One call evaluates one feature, with every
  metric of Section 6.2, from its registry entry or not at all.
- **The months.** January 2016 to May 2024: 70 months of discovery and 31 of
  validation in each index. The lockbox, June 2024 on, is refused.
- **The literature report** of your area, `research/literature/ws-XX-*.md`,
  and `methods.md`.
- **The program's count of tests stands at 42**: 41 of WS-00's and WS-06's
  first. It is 54 once WS-06's branch is merged. Each entry you register adds to
  it, the failures included.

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
   (`<ENTRY-ID>_<index>_record1.json`), then the report
   (`<ENTRY-ID>_<index>.json` and `.md`).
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
recorded results or notes runs a short set, in about half a minute. Any code
change runs every research test, and so does the commit that holds a hand-over,
your session's last. The hook says which it ran, and why. Your branch has the
short set once you have merged `main`. Everything takes three to four minutes:
185 to 244 seconds at WS-06's commits and 188 to 227 at the lead's, on 23 Dec
2026. The line is five minutes with one session and seven with two; a time over
it goes in your log, and you tell the lead. Run nothing of your own beside a
commit. On 23 Dec 2026 everything read 2,588 passed, 3 skipped, at `789cc53`; at
`58ca4b5` that day it took 281 seconds. On 24 Dec it read 3,043 passed, 3 skipped, in
229 seconds, at `6aba6dc`.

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
- **The filed figures** (the owner, 24 Dec 2026; sizes in report 02b, Sections 5 and 6):
  - a report can give a figure a thousand or a million times too large or too small, and
    nothing blanks it: 0.16% of member months at most in any item, where it can be shown.
    An entry that uses a change in the filed share count says in its registered definition
    what size of change it treats as blank. The lab's market caps are not touched;
  - a new holding company's own small balance sheet is handed over until its first report
    after a merger (WestRock, Amcor, Linde);
  - a wrong sign stays in a line that can be below zero (debt due in a year, depreciation);
  - twelve months put together from pieces are held to a second version of their earlier
    part, and often there is none: for up to 3.5% of member months (debt_raised, S&P 500).
    Nor is the year held to its own parts;
  - transition reports (10-KT, 10-QT) are not read: 0.1% of member months or less;
  - gross profit is thinner in 2016 to 2018. An entry that uses it gives its coverage by
    year;
  - a bank's revenue is before its interest cost. An entry that uses revenue says what it
    does with banks.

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

**Before the next harness check is run**, the registry check is made to open its
reports (the owner, 23 Dec 2026). A test in `tests/research/test_lab_registry.py`
fails when one is registered, and says what to build.

**The hook** is `research/lab/pre-commit.sh`, copied as `git show` gives it to
the main folder's `.git/hooks/pre-commit`; the one before it is beside it, as
`pre-commit.before-23-dec-2026`. A change to the file is not in force until it
is copied again, on the owner's word.

**When the lab's code changes**, the baseline is run and compared the same way:
`research/workstreams/phase_2/baseline_names_rerun.py` and
`baseline_names_compare.py` are the pattern: its rule names the pin's fields, and
it passed on 23 Dec 2026. The baseline does not call the harness. For a change to
`engine/`, the pattern is `baseline_engine_words_rerun.py` and its compare.

**The latest baseline is `filed_24_dec_2_...`**, on today's pin
(`baseline_below_zero_rerun.py` and its compare). Hold the next one to it.

**Merging `main` into a branch, where `main` brings a workstream's reports and the log
conflicts.** The hook then runs before the merge is a commit, and the registry check
refuses every report it brings ("has a change git has not committed"). Merge the
workstream's own last commit first, which does not touch the log, then `main`. The files
come out the same, and the hook passes on them all (done on 24 Dec 2026).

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

**At a workstream's merge**: before the owner pushes its branch, check that it
changes nothing outside Section 9's list, `research/lab/` and the lead's
registry files above all, and that none of its commits or commit messages
holds what `RULES.md` keeps out of them. Then add the lead's own part: one
line in `LOG.md`, and its literature notes moved to `research/literature/`.
It goes on the workstream's branch as the last commit before its pull request,
after the lead has checked that the branch touches only its own paths (his
ruling, 23 Dec). Then give him the push command and the pull request's title
and description.

**The lists**: Phase 4 holds 19 items (`registry/ws-00.yaml`, `phase_4_list`),
Phase 3 holds 4 (`phase_3_list`: the one lockbox run needs a code change
first).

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

1. **The filed figures are done: built, ruled on twice, checked.** Report 02b
   (`research/reports/02b-filed-figures.md`). **An entry may use them once branch
   `lead/filed-figures` is on `main`**: the owner pushes it, opens its pull request and
   merges it. Nothing on them waits for a ruling. What is left wrong is written down as
   known limits (above).
   - **If the table is ever made again**: rename the four table files, the record and each
     check's result to the next `_run`, and commit that; then `filed_figures_make.py`, the
     five checks and the baseline. The tables take 1 min 15 s; checks 2, 3 and 4 together
     3 min 30 s; check 1 seven minutes and check 5 six and a half, one after the other,
     for want of memory.
   - **For the next lead session**: the list on WS-06 at the end of `LOG.md`'s entry "WS-06
     IS CLOSED" (24 Dec 2026) is not done. It changes this file too.
2. **WS-06's branch**, `research/ws-06-price` at `cfbb927`: the lead's check that
   it touches only its own paths, the lead's line in `LOG.md`, then its pull
   request. Its reports were written before a blank by-sector row gave its
   reason. They stay as they are.
3. **Approved on 23 Dec 2026 and not built.** Each is the lead's to build, tests
   first, and none is started without a go. (WS-01, WS-02 and WS-03 needed the filed
   figures, and have them once item 1's branch is merged.)
   - `research/plans/combination-entry-design.md`: one extra entry for each new
     workstream, the equal-weight combination of its entries. It comes before a
     new workstream registers anything. Section 6 does not change for it.
   - The first table of the S&P 400's report says that 63 and 126 trading days
     have verdicts (WS-06's place 9).
   - The hook's short set runs a findings report's own tests when the report or
     its words change. Until then such a commit is made with `RESEARCH_HOOK=all`.
4. **WS-06's places 8 to 10 are settled**: its readings of 8 and 9 are right, and
   10 needs no change (`CHANGELOG.md`, 23 Dec 2026, "THE TWO DESIGNS APPROVED").
5. **Still open for WS-06**: the FDR step across the program, and the lead's check
   of its findings report.
