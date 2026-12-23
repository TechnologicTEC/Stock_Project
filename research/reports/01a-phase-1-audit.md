# Report 01a: the audit of Phase 1

Started 13 Dec 2026, 6:09pm NZ (from the clock), by the lead session, on
the owner's prompt: the audit of Phase 1, before the merge and Gate 1. **It finds
and reports; it fixes nothing.** Nothing in the lab, its tests, its tables,
its rules or production was changed. Production was not read and no outside
source was called. Nothing below is acted on until he rules.

It was written as the parts came in and committed after each. All eight
parts are in (the last at 7:34pm NZ, commit `f50952a`).

## Bottom line

**What holds.** Where it was checked, the lab does what the records say.

- The 2021-26 baseline reproduces exactly from a fresh worktree: 231 rows,
  2,079 values, none differs (+0.0275 at t 1.81 and +0.0203 at t 1.49).
  P1-G1, P1-G2, P1-G4 and P1-G5 reproduce too.
- All 142 sampled rows of the 35 ruled tables agree with their saved
  filing or record. The price door's level check passes again with 0
  differences.
- No wrong figure was found in the report, the hand-over or the two
  registries (1,193 registry figures compared; 239 number checks, 0
  failed). Every commit cited in the named records is there.
- Every refusal the harness makes for a new feature has a test that can
  fail, under a name that is not exempt. None lost its only test on 12
  Dec.
- The branch changes no production code. The Phase 4 list has 13 items;
  none was ever removed or reworded.

**What does not.** The lab is not ready for Section 6 to be frozen or for
Phase 2 to start as it stands. 66 findings, a few of them found twice by
parts working apart. The ranked list is under "Findings, ranked".

- **Seven could let a Phase 2 run give a wrong or unguarded number, or
  decide what every Phase 2 number is measured on.** His decision of 4 Dec
  that returns are built from raw closes plus events is not what the
  returns door does, and no record replaces it (1.1). A `freeze` argument
  opens the lockbox for a new feature (4.1, measured by the lead). The
  returns door hands out a return whose hold ends inside the lockbox
  period (6.3). No document tells a feature how to read new data safely
  (6.1). A verdict is given on whatever months a run is handed (6.2). The
  registry folder and the control table's result file are the run's to
  name (4.2). No price-only figure stands beside total return (1.2).
- **A workstream session that follows the skill and the prompt to the
  letter stops at its first step** (6.4), and the hook refuses its first
  commit for registry fields no document names (6.6).
- **Two gate records are out of date.** P1-C1 does not pass on the door
  as it stands, by design of the fixes of 8 to 12 Dec, and no record says
  so (3.1). Five gates' counts have moved by 1 or 2 since they ran, with
  no verdict changed (3.2).
- **The merge as it stands goes wrong in three quiet ways:** the lock
  paragraph twice in `CLAUDE.md` (7.1), a push the repo's own check
  refuses (7.2), and one account's usage figures in two more files than
  the merge list names (7.3).

**What the audit did not cover.** The inventory of rulings is not every
ruling: the changelogs (15,551 lines) were searched and read in parts, not
whole, and 31 rulings were found but not checked in the code. No test was
changed to prove it can fail. P1-C3 was not run again. Each part's own
"Not checked" list says the rest.

**What went wrong in the audit itself.** The hook refused one commit for
want of memory (H1). Part 5's subagent deleted its own first result file
and ran again. Part 2's subagent reported that 27 download records would
be lost; the lead checked and they are all tracked in git. One subagent
wrote a finishing time ahead of the clock in its hand-back; it is not in
this report.

## How the audit was run

- Eight parts, one fresh subagent each, as his prompt lists them. Parts 1, 4
  and 6 ran on the lead's own model (fable); parts 2, 3, 7 and 8 on opus;
  part 5 on sonnet. Each read only what its part needed and handed back
  findings with their evidence.
- The lead checked each hand-back against the files before it went in. What
  the lead opened and saw is marked "checked by the lead"; what rests on the
  subagent's word alone is marked so.
- The audit's own files are in `research/workstreams/phase-1/audit/`
  (scripts, hand-made tables) and `audit/results/` (result files). The only
  commits are these, this report and the hand-over.
- `WS00-H2016`, `P1-KNOWN-NULL` and `P1-KNOWN-NULL-2` were not run. SPY was
  not pulled. State Street's file was not downloaded.

## On arrival

Measured by the lead on 13 Dec 2026, from 5:55pm NZ (the clock), in the
working copy, before anything was written.

| Check | Expected | Found |
|---|---|---|
| `git status` | clean | clean, at `0029117` |
| Tag `research/ws00-h2016-run-2` | `2c34003` | `2c34003` |
| Tag `research/ws00-h2016-run` | `1c8cc0b` | `1c8cc0b` |
| `python -m pytest tests/research -q -n auto` | 1,928 passed, 3 skipped | 1,928 passed, 3 skipped (78.95 s) |
| The whole suite, `python -m pytest -q`, from PowerShell | 3,838 passed, 18 skipped | 3,838 passed, 18 skipped (238.66 s) |
| `check_report_numbers.py` | 0 failed | 239 checks, 0 failed |

**One thing went wrong on the way in.** The hook refused the audit's first
commit (the sample's seed). Its lines: `ERROR
tests/research/test_lab_stats.py - ImportError while importing test mod...`,
`ERROR tests/research/test_lab_spy_record.py - OSError: [WinError 1450]
Insuff...`, `ERROR gw8` and `ERROR gw10` ("Different tests were collected
between gw1 and ..."), last line `16 warnings, 4 errors in 36.74s`. Windows
error 1450 is "insufficient system resources". The commit was made seconds
after the whole suite finished. A check straight after showed no Python
process running, 5,638 MB of 15,743 MB of memory free, and 22 logical
processors, so `-n auto` starts 22 test workers. Nothing was changed; the
same commit went through on the second try (1,928 passed, 3 skipped, 77.24
s; commit `44a9216`). It is finding H1 under "The hook", below.

**The plugin switches of 13 Dec mostly did not take in the desktop app**
(the owner, from this session's list of skills and servers): of the 13 plugins
set false in the main folder's `.claude/settings.local.json`, only
career-compass, github and browser-use are gone. Ten were still offered:
exa, website-design, career-desk, writing-skills, writing-quality,
humanizer, frontend-design, modern-web-guidance, figma and design.

## Findings, ranked

Ranked by how much each could affect Phase 2. The number is the finding's
in its part's section below, where its evidence and its suggested fix are
written out. Where two parts met at the same place the numbers are given
together. The ranking is the lead's; the "high", "medium" and "low" beside
each finding in a part's section are that part's own.

**A. Could let a Phase 2 run give a wrong or unguarded number, or decides
what every Phase 2 number is measured on**

| Rank | Finding | In one line | Suggested fix, short |
|---|---|---|---|
| 1 | 1.1 | The returns door reads Alpaca's fully adjusted closes; his decision of 4 Dec says the lab builds total returns from raw closes plus events, and no record replaces it | His ruling before the freeze: the door stays (recorded, and in Section 6.5) or is switched |
| 2 | 4.1, 6.7 | A `freeze` argument opens the lockbox for a new feature (measured by the lead) | The freeze is read from one recorded place; refused until Phase 3 |
| 3 | 6.3 | The returns door asks the locks about the entry day only: a 252-day return entered in May 2024 is handed out. ADR-001 says the boundary rule sits at the door | The boundary rule at the door for "new_feature" |
| 4 | 6.1 | No document tells a feature how to read new data; one that reads its own file is not cut at the as-of day | One sentence in the skill's step 6; a scan test |
| 5 | 6.2, 4.3 | A tier verdict is given on whatever months, step and holds a run is handed | Refuse any window but the protocol's, or stamp "no verdict" |
| 6 | 4.2, 1.3 | The registry folder, the control table's result file, SPY's closes and the factor table can each be named by the run | Refuse any but the working copy's own under "new_feature" |
| 7 | 1.2 | No price-only figure beside total return in a harness report (his standing decision) | A price-only headline, no verdict; a line in Section 6.2 |

**B. Would stop or mislead a workstream session, or let a result be
recorded wrongly**

| Rank | Finding | In one line | Suggested fix, short |
|---|---|---|---|
| 8 | 3.1 | P1-C1 ("the door gives Phase 0's returns") does not pass if run again on the door as it stands; report 01 says it passes and no record says otherwise | A fifth run, registered, that counts the four later tables; or the limit recorded |
| 9 | 6.4, 1.5 | The skill's step 1 tells a session to do what "the hook is the check" forbids; every session stops there | Reword step 1 on his word |
| 10 | 6.6 | The registry fields the lab's check requires are in no document a workstream reads; the hook refuses its first commit | A template entry in the skill |
| 11 | 6.5 | Three documents give three lists of where a workstream may write; the features folder's name cannot be imported; no list has `tests/` | One list in Section 9 |
| 12 | H1, 7.5 | The hook with `-n auto` failed once today for want of memory; the change to it has no go on record; Phase 2 runs it in several sessions at once | A fixed worker count; his word recorded |
| 13 | 4.4 | Nothing ties a new feature's report to committed code | `require_clean` under "new_feature"; the commit in the report |
| 14 | 4.5, 6.9 | An entry can be run any number of times; a "suspect" run has no status; the registry check never opens a report | A status for it; the check reads the report |
| 15 | 4.6 | A name the price door cannot load becomes "no price series" without a word in the report (0 names today) | The refused names in every report |
| 16 | 4.7, 1.4 | The tests that hold scripts to the rules scan the Phase 1 folder only | Scan `research/workstreams/**` |
| 17 | 3.3 | P1-C3's script can write into the scratch database through the engine; its saved run left 808 rows there that no record holds, on a night recorded as "No call to Alpaca" | Record the rows; stored bars only, inside `no_network`; run it again, registered |
| 18 | 3.2, 3.4, 3.5 | The gates' figures are the door's at each gate's commit: five gates' counts have moved by 1 or 2; two checks cannot pass again as written | One registry line a gate |
| 19 | 6.8 | Report 01's "For Phase 2" section, which the prompt sends a workstream to, is out of date | A dated line at its top |
| 20 | 6.12, 6.11, 6.14 | `RULES.md`'s 13 Dec section and a workstream; Section 8's template; Section 9A's tools | One sentence each, before the freeze |
| 21 | 6.10 | No new feature can be run on the lockbox through the harness (Phase 3 needs a code change) | Recorded as a known item for Phase 3 |

**C. The merge**

| Rank | Finding | In one line | Suggested fix, short |
|---|---|---|---|
| 22 | 7.1 | The merge writes the lock paragraph into `CLAUDE.md` twice, with no conflict | Set `CLAUDE.md` by hand; count the heading |
| 23 | 7.2 | The pre-push check refuses the squashed push: two made-up test emails | Change the two emails to `example.test` |
| 24 | 7.3 | One account's usage figures are in `HANDOFF.md` and `LOG.md` too | His ruling on those lines before the squash |
| 25 | 7.4, 6.13 | `CLAUDE.md`'s test count and requirements; stale lock wording in six more places | Added to the merge list |

**D. The live site (no bias to Phase 2)**

| Rank | Finding | In one line | Suggested fix, short |
|---|---|---|---|
| 26 | 8.1 | The Phase 4 list names one spin-off day inside 2021-26; the lab found 22 (235 member months) | A dated addition to item 9 |
| 27 | 8.2 | The platform's own t at long holds, measured as not calibrated, is not on the list | A candidate item 14 |
| 28 | 8.3 to 8.7 | Dell's day half listed; item 10 still "not yet checked"; a fix on `main` in no record; two possible items | Dated additions |

**E. Records and tables (the values stand)**

| Rank | Finding | In one line | Suggested fix, short |
|---|---|---|---|
| 29 | 2.1, 2.2 | Two dividend tables cite no filing; 58 rows cite a check that never read their day | His word on the exception; correct the citation |
| 30 | 2.5, 2.6 | Rows with the wrong number of fields in two tables; SunPower's split not settled (lockbox) | Repair; his ruling |
| 31 | 5.1 to 5.4 | One archived hash off the branch; "six kinds" over seven rows; the number check's soft spot | One line each |
| 32 | 1.6, 1.7, 2.3, 2.4, 2.7, 3.6, 4.8 to 4.12, 6.15, 7.6, 7.7 | Smaller items | In each part |

## The hook

- **H1. The hook can fail for want of memory, with errors that look like
  broken tests.** Evidence: the lines above (13 Dec, the first try of
  `44a9216`, between 5:55pm and that commit's own time, 6:02pm NZ). The
  hook runs `-n auto`; on this PC that is 22
  workers, each loading pandas and the lab. With other work running (here,
  just after the whole suite) Windows refused a worker. Why it matters for
  Phase 2: several workstream sessions will commit on this PC at once, each
  running the hook; a refusal for memory reads like a red test, and the
  rule then asks for the FAILED lines before anything is run again.
  Suggested fix (not applied): a fixed worker count in the hook (for
  example `-n 8`), measured for time against his three-minute line; and one
  line in `RULES.md` saying what `WinError 1450` at collection means.

## Part 1. Rulings against what was built

In (fable). **Bottom line: most of what he ruled is carried by code with a
test, or by `RULES.md` and `PROGRAM.md`. Of 185 rulings in the inventory,
123 are carried, 8 were replaced by a later ruling that is carried, 18 have
nothing to carry, 31 could not be checked in the time, and 5 are not
carried or differ from his words. The two that matter most for Phase 2 are
both about returns: his decision of 4 Dec that the lab builds total returns
from raw closes plus events is not what the returns door does, and no
record replaces it; and his standing decision "total return as the main
figure, price-only beside it" is not in the harness.**

The inventory is `audit/part1_rulings.csv` (185 rows: 86 rules the code
must follow, 41 data rulings, 42 process rules, 16 decisions of scope; the
lead's count from the file). The lead's readings are in
`audit/part1_readings.csv` (102 rows). **The inventory is not every
ruling.** It holds his rulings from the "answers" entries, his quoted
blocks (251 lines in 12 blocks in `CHANGELOG.md`, 518 lines in 21 blocks
in the archive, all read) and the registry's decision blocks. What was not
read is listed under "Not checked".

### Findings

- **1.1 (high). The returns door reads Alpaca's fully adjusted closes; his
  decision of 4 Dec says the lab builds total returns from raw closes plus
  events.** His decision, checked by the lead: `registry/ws-00.yaml`
  1489-1498, "DECIDED BY THE OWNER ON 4 DEC 2026 ... The lab builds total
  returns from raw closes plus dividend and split events, which do not
  change between pulls. Fully adjusted series stay only for reproducing
  Phase 0. ... Plan task 2.17. NOT YET BUILT." What was built, checked by
  the lead: `prices.stretches_for` defaults to "the fully adjusted closes
  that total returns are read from" (`prices.py` 501-509), and that is
  what the returns door and the run's settings use. The module for task
  2.17 exists (`research/lab/event_returns.py`) and is imported by data
  checks, by `double_dividends.py` and by the `WS00-H2016` run script,
  never by the harness, the returns door or `run_settings`. For
  `WS00-H2016` he confirmed the adjusted series as registered, with the
  events as a data check (`ws-00.yaml` 1499-1503). For new features no
  later ruling was found (the subagent searched both changelogs, the
  registry, `RULES.md`, `PROGRAM.md`, the hand-over and the report). His
  later rulings of 8 to 12 Dec all repair the adjusted series, and the
  materiality reading he confirmed names "the fully adjusted closes behind
  the returns door", so he has seen it; the subagent's reading is that it
  was accepted in passing and never ruled. Why it matters: every Phase 2
  return comes through this door, and Section 6 is about to be frozen.
  The size measured on 4 Dec was in the second decimal of a return, so
  this is about the record, and about Phase 3: a new pull for lockbox
  months re-bases every adjusted close. Also stale: the registry still
  says "NOT YET BUILT". Suggested fix: put it to him before the freeze.
  Either a dated registry entry that the door stays on the adjusted
  series with the ruled fixes and the events stay the check (and Section
  6.5 says so), or the door is switched.
- **1.2 (medium to high). No price-only figure beside total return in any
  harness report.** His words, checked by the lead:
  `archive/CHANGELOG-archive.md` 15-18 (2 Dec: "New measurements report
  total returns as the main figure with price-only beside them") and
  `CHANGELOG.md` 453-455 (10 Dec: "overruled on 'no price-only figure'. My
  standing decision is total return as the main figure, price-only beside
  it"). Built only in the `WS00-H2016` run script. Checked by the lead:
  "price-only" is in no line of `harness.py`, and Section 6 of
  `PROGRAM.md` does not ask for it. Why it matters: every Phase 2 report
  is a new measurement, and the lead was overruled on exactly this once.
  Suggested fix: a price-only headline beside the total-return one (a
  figure, no verdict), or his word that the harness is exempt; then a line
  in Section 6.2.
- **1.3 (medium). Under "new_feature" a run can still pass by hand things
  that decide what is measured.** The same ground as 4.1, 4.2 and 6.7,
  with two points on the record: that a run "may still pass its own" SPY
  closes and factor table (`run_settings.py` 240-243; `CHANGELOG.md`
  6062) was **never put to him**; for the controls the same freedom was
  put to him and he ruled the harness must refuse it. And that the
  control table is held to the hash in a result file the run may name was
  put to him and stands, but leaves "no other controls" open.
- **1.4 (medium). Two of his code rules are tested only on the Phase 1
  folder:** "Make every result file refuse to overwrite" and "A dry run
  makes no network call, with a test". The same as 4.7.
- **1.5 (medium to low). The skill's step 1 contradicts "the hook is the
  check".** The same as 6.4. The step was approved at 3:08pm on 12 Dec,
  before the hook rule of 7:32pm, and was not listed for him as a step
  that stopped being true.
- **1.6 (low). Charts.** `archive/CHANGELOG-archive.md` 4209, his words:
  "Charts: after the gates, before the Phase 1 report, from result files
  only." Report 01 says "NOT BUILT, said plainly: charts". No entry from
  10 Dec on holds a line where he dropped them. Suggested fix: his word,
  recorded.
- **1.7 (low). Smaller gaps.**
  - His line for the hook, "three minutes for now" (`CHANGELOG.md` 7262),
    is in `HANDOFF.md` only, which is replaced each session; so is the
    open sentence for Section 6.4.
  - The controls are scored on the sector profile rule registered under
    `WS00-H2016` (Finnhub where held; `CHANGELOG.md` 5493-5500). That
    reading is not in the list put to him (5771-5776), and sits beside
    his ruling of 4 Dec that Finnhub buckets are only for reproducing the
    platform's numbers (archive 683).
  - "The gate scripts ... refused if run again" (`CHANGELOG.md` 4669): no
    test, and neither was run to see it.
  - The noise-seed ranges by workstream are in prompt 11.2 only; no code
    checks the range (6.15).

### Rulings that no code, test, table or rule file carries

Five, from `audit/part1_rulings.csv` (the lead's reading of the file):

| Date | Where | Ruling | Verdict |
|---|---|---|---|
| 2 Dec | archive 15 | Total returns as the main figure with price-only beside them | not carried (1.2) |
| 4 Dec | `ws-00.yaml` 1489 | The lab builds total returns from raw closes plus events | differs (1.1) |
| 7 Dec | archive 4209 | Charts, after the gates, before the Phase 1 report | not carried (1.6) |
| 12 Dec | `SKILL.md` 18 | The skill's step 1 against "the hook is the check" | differs (1.5) |
| 13 Dec | `CHANGELOG.md` 7262 | His line for the hook is three minutes for now | not carried (in the hand-over only) |

And 31 rows read "not checked": the ruling was found but the code that
should carry it was not read (`identity.py`, `loader.py`, `series.py`,
`spin_off_rules.py`, `split_lists.py`, `h2016.py`, `spy.py`, `french.py`
beyond their names; the level check; `LIMITS.md`). They are named in the
file. Part 2 covers the data tables behind most of them.

### The lead's readings never put to him

102 readings found (the lead's counts from the file). 61 have an answer
of his on record (37 confirmed, 12 answered, and 12 confirmed in part,
overruled in part, overtaken or carried forward); 15 in the archive were
not traced to an answer; the other 26 are below. The hand-over's sentence "The lead's
readings of 12 Dec on SPY's rulings and on the harness's control rule
stand (his word, 13 Dec)" is right: `CHANGELOG.md` 7257 ("3, 4: stand"),
and points 3 and 4 of the hand-over at `46b41f0` are those readings.

Two worth his eye:

| Where | The reading | State |
|---|---|---|
| `CHANGELOG.md` 6062 | A run may still pass SPY closes and a factor table of its own, under every purpose | never put to him (1.3) |
| `CHANGELOG.md` 5493 | The controls are scored on the `WS00-H2016` sector profile rule (Finnhub where held) | in the record, not in the list put to him (1.7) |

24 more with no answer found (line numbers are `CHANGELOG.md`'s):

- About `WS00-H2016` only, which has run and stands (7): 78 (both stages
  refuse any change), 494 (no month passes the gates), 708 (the January
  2016 sentence), 842 (two files that are three), 869 ("equal `_run1`'s
  exactly"), 887 (a smoke count that differs is a stop), 1291 ("reading
  only").
- About the data, built and since checked by the level check (7): 1810
  (the two new keys' names), 1869 ("by the materiality rule": a discovery
  member hold moved by more than 1%), 3141 ("Fix it" for DOC), 3194 (how
  the filed-amount rule is built), 3238 ("held to the fit" for SVC), 4159
  (the share-count gaps), 6626 (where the State Street download is
  saved).
- About calls (2): 2270 (a call in none of the counts shown is not
  covered by his go), 2302 ("no cited rate").
- About the harness and the report (7): 3723 (the run-settings module is
  built from what the gate script's world does), 4138 (how many secondary
  figures the run gave), 4705 (where the sentence on figures with no
  verdict stands), 4736 (the harness tells an existing-score feature by
  the feature itself, not its name), 4777 (the hook clears git's own
  environment variables), 5465 (the rest of the S&P 400's report), 6505
  ("names" in the incremental row's coverage is name-months).
- Open (1): 7278, the session that applies the audit's fixes writes the
  Section 6.4 sentence.

### Clean

- Rules the code must follow, read in the code with a named test each:
  the registry rule, the S&P 400's clause, the FDR input, both bars, Tier
  B at 0.5% on 20,000, the sign rows, "in the predicted direction", costs
  of 10 and 20, the remedy at 63, 126 and 252 days, the exact Student's
  bar, the Newey-West lag, the alarm at 0.10, the splits and the boundary
  rule (in the harness), the control rule, the coverage line and the
  download date. The test names are in the inventory.
- Every process ruling found is in `RULES.md`, prompt 11.2 or the skill,
  except the two hand-over-only lines and the skill's step 1.
- Tests run plainly by the subagent: 252, 95 and 19 passed (locks,
  calendar, registry, results; the harness's registry tests; the script
  scan).

### Not checked

- `archive/CHANGELOG-archive.md` 29-651 (Phase 0's review decisions of 3
  Dec); the archive's text outside his quoted blocks except eleven
  ranges; `CHANGELOG.md`'s work entries outside the "answers" entries,
  read only in windows. So a ruling of 4 or 5 Dec recorded in prose and
  not in a quote may be missing from the inventory.
- The registry: `phase-1.yaml` 708-767 and 1215-1414 and block names;
  `ws-00.yaml` 8-22 and 1306-1537 and the marker lines;
  `ws-00-archive.yaml` by marker lines and block names only.
- The data rulings row by row (part 2 samples them).
- The two hooks, which are outside the repository.

## Part 2. The data tables

The sample's seed and rule were committed before any row was read
(`44a9216`, `audit/part2_sample.py`): seed 20261213; one row in ten of each
table, rounded up, never fewer than one a table. The sample was drawn at
that commit (`cb0ebbb`, `audit/results/part2_sample.json`): **142 rows of
the 1,234 in Phase 1's 35 ruled tables**, every table sampled.

In (opus). **Bottom line: no sampled value is wrong. All 142 sampled rows
were re-read against the saved filing or record: 132 agree, and 10 cite no
source but their values agree with the saved records. None differs, no
quoted sentence is missing, and no source had to be fetched. The price
door's level check passes again, reading exactly as its saved run. What was
found is about citations, not values: two dividend tables that change the
return series cite no filing.**

### Every row cites its source

`audit/part2_sources.py`, result `audit/results/part2_sources.json`: 35
tables, 1,234 rows. **No row's source is empty.** By what a row cites: 557
a filing, 338 a saved record (a list or log, some named without a file
name), 214 a lab result file, 24 a ruling of his only, 101 prose only.

- Rows that properly rest on another ruled table: all 48 of
  `split_list_fixes.csv` (each joins to a row of `split_list_rulings.csv`
  or `unchecked_jump_rulings.csv` by key and day); 25 of the 26 of
  `spin_offs_in_no_list.csv` (they join to the `spin_off_terms_*` tables);
  the rows of `price_pieces.csv` that say "the first pull's file".
- The other prose-only rows name the S&P logs, SEC's former names or a
  release; where sampled they agree with the saved logs and filing lists.

### The sample, re-read

`audit/part2_reread.csv` holds all 142 rows with where each was read (the
lead's count from the file: 142 rows over 35 tables; 132 "agrees", 10 "no
source cited"). The matching is in `audit/results/part2_reread_find.json`.

- 101 of the 102 accession numbers cited are saved; the one that is not
  (a Form 25-NSE) agrees in form and date with the saved filing list. All
  102 match SEC's saved lists in company number, form and filing date.
- 96 quoted pieces: 53 found word for word by the script, 12 more once
  quotes, dashes and case are made plain or in the S&P releases, and the
  other 31 read by hand (14 are there once punctuation is ignored; the
  rest are his words, names and dates confirmed in the saved lists, or
  words the row itself says are absent).
- Recomputed and matching: the series steps of 17 dividend and spin-off
  rows, from the stored price files; Berkshire's class counts (5 rows),
  Visa's as-converted totals (5) and the share-class cover counts (11),
  from the saved XBRL; the 27 `new_members.csv` rows' counts.
- **Checked by the lead:** two sampled rows opened against their saved
  filings. `big_steps_read.csv` row 19 (BDX, 10 February 2026) and row 7
  (GE, 4 January 2023): in each the accession is the saved file's and the
  quoted sentence is in the filing word for word.

### The price door's level check

- The latest saved run, `results/price_door_level_check.json`, ran at
  `5ee9c40` (12 Dec) and passes.
- Run again by the audit at `6fa4d7f` (`audit/part2_level_check_rerun.py`,
  inside `no_network`, its output sent to
  `audit/results/part2_price_door_level_check.json`): **it passes, with 0
  differences from the saved run outside the run's own stamp**
  (`audit/results/part2_level_check_compare.json`, read by the lead:
  saved passes, new passes, 0 differences). The saved file is untouched
  (no change in git, checked by the lead).
- What it holds: 42 rows of the table of fixes, the 46 dividends listed
  twice that have a fix, 26 spin-offs in no list, 196 dividends of another
  company and 1 at the filed amount; none failed. One row is listed under
  its second rule (Silgan, 30 May 2017), as recorded.

### Findings

- **2.1 (medium). Two dividend tables that change the return series cite
  no filing.** `RULES.md` (7 Dec): "Every ruling on what an event is cites
  a filing and a sentence." `dividends_of_another_company.csv` (196 rows)
  cites lab result files and his rulings; `dividends_listed_twice.csv` (48
  rows) holds no accession number at all, 3 rows name a result file and
  25 name "the scan of 6:38pm" with no file (the lead's counts). In the
  sample (20 and 5 rows) every value agrees with Alpaca's saved dividend
  list, the result files, and the step recomputed from the stored prices.
  So the values stand; the rule is not met as written. Suggested fix: his
  word that these two tables are ruled from the vendor's lists and his
  rulings (an exception, recorded), and a result-file column for
  `dividends_listed_twice.csv`.
- **2.2 (low to medium). 58 rows cite a check that never read their
  day.** 146 rows of `dividends_of_another_company.csv` cite
  `results/whose_dividends_match.json: confirmed` (BNY 122, COR 24). That
  file read 68 of BNY's days and 20 of COR's (checked by the lead in the
  file). The other 54 and 4 rows are supported by
  `results/other_companys_dividends.json` instead. Suggested fix: correct
  the citation on those 58 rows (a ruled table: on his word).
- **2.3 (low). MAC's row hides two facts.**
  `dividends_at_the_filed_amount.csv` row 1: the listed rate of 1.9 is the
  sum of two rows Alpaca lists that day (1.4 and 0.5), and the cited 10-Q
  says the 0.50 was paid in cash and shares. Suggested fix: a note on the
  row.
- **2.4 (low). Quoted sentences differ from the filing in punctuation
  only,** in 18 sampled rows (quotation marks round a symbol or a defined
  term left out; curly quotes made straight). The words agree in every
  case. Suggested fix: none, or one line in `RULES.md` on the convention.
- **2.5 (low). Two tables have rows with the wrong number of fields.**
  Checked by the lead: `price_requests_earlier.csv` has 2 rows of 8 fields
  under a heading of 7 (escaped quotes split the evidence);
  `dividends_listed_twice.csv` has 45 rows of 9 fields under a heading of
  10. A reader that goes by position drops or shifts the last field.
  Suggested fix: repair the two rows and the heading, with the level check
  run after.
- **2.6 (low, open). One split ruling is not settled and cites nothing.**
  `split_list_rulings.csv` row 63, SunPower, 18 November 2026, list factor
  0.0286, kind "not settled", marked "FOR THE OWNER" (checked by the lead). It
  has no row in `split_list_fixes.csv`, so the series takes the list's
  factor as it is. The day is inside the lockbox.
- **2.7 (low). The level check's script does not run inside
  `pull.no_network()`** (checked by the lead: the script does not name
  it), against the rule of 7 Dec. The audit's re-run supplied the wrapper.

### Claimed by the subagent, checked by the lead, not a finding

- The subagent reported that the download records (`MANIFEST.json`) of 27
  raw folders "exist only inside the Phase 1 working copy, in a folder git
  ignores" and would be lost with it. Checked: the working copy holds 46
  manifests and the data folder 19, but **all 46 are tracked in git on the
  branch** (`.gitignore` ignores `research/data/**` and excepts
  `MANIFEST.json`); `main` tracks 17, so the squash carries the other 29
  to `main`, where they land beside their files. Nothing is lost. What is
  worth keeping from the check: all 7,405 hashes recorded in the manifests
  match the data folder's files today (the subagent's measurement).

### Not checked

- `new_members.csv`'s count of companies of a name in SEC's list;
  `share_class_rulings.csv`'s name-months without a count; membership
  dates; the inner working of the lab results the tables cite; his quoted
  rulings against the changelog (part 1's).

## Part 3. Reproducibility

In (opus). **Bottom line: 16 committed scripts were run again from a fresh
worktree at `00f73d9`, one at a time, with no call, into new files in the
audit's folder. The 2021-26 baseline reproduces exactly. So do P1-G1's
figures, both halves of P1-G2, P1-G4, P1-G5 and three of the P1-G7
studies. Two verdicts change: P1-C1 no longer passes, and P1-G6 can no
longer pass (expected: `WS00-H2016` now has a result). Five gates' counts
move by 1 or 2 with no verdict changed. The cause is found and proved: the
price door's tables were changed by rulings after each gate ran. One check,
P1-C3, was not run, because its script can write into the scratch
database; and its saved run of 7 Dec did.**

No saved result was written over or moved (checked by the lead: no tracked
change in the working copy; the fresh worktree is clean at `00f73d9`). The
data folder's 12,886 files have the same size and time before and after
(the subagent's measurement). The runner is `audit/part3_rerun.py`; the
comparison is `audit/part3_compare.py`, result
`audit/results/part3_compare.json` (17 pairs, read by the lead).

### The table

| Gate or check | Script | Seed | Saved run's commit | Run again | Verdict |
|---|---|---|---|---|---|
| Baseline 2021-26 | `fixes_to_12_dec_baseline_effect.py` | none | `99b62a7` | ran | **identical** but for the run's stamp: 231 rows, 2,079 values, none differs; +0.0275 (t 1.81) and +0.0203 (t 1.49) |
| P1-G1 | `gate_checks.py` | none | `9a46033` | ran | PASSES, the same figures: +0.049865 (t 2.0519), +0.014838 (t 0.7319) |
| P1-G2 | `gate_checks.py`, `p1g2_sp400_60_months.py` | none | `4e9d102` | ran | PASSES, identical: +0.0226 (t 1.66) |
| P1-G3 | `gate_checks.py` | 20261208 | `9a46033` | ran | PASSES, the same alarm; the mean IC moves in the fourth decimal (3.6) |
| P1-G4 | `gate_checks.py` | none | `9a46033` | ran | PASSES, identical |
| P1-G5 | `gate_checks.py` | none | `9a46033` | ran | PASSES, identical: 30 of 30 refused in each index |
| P1-G6 | `gate_checks.py` | none | `9a46033` | ran | **was PASS, now DOES NOT PASS** (the registry's state, 3.4) |
| P1-G7 | `gate_checks.py` | 20261204 | `9a46033` | ran | DOES NOT PASS, as saved; counts down by 1 or 2 (3.2) |
| P1-G7, second run | `p1g7_second_run.py` | 8122026 | `6b8b028` | ran | DOES NOT PASS, as saved; two counts down by 1 |
| P1-G7, control at 21 days | `p1g7_control_21_days.py` | 40002112 | `31302e1` | ran | PASSES, identical |
| P1-G7, cause study | `p1g7_cause_study.py` | 63126252 | `4412ff2` | ran | only the arm on real returns differs |
| P1-G7, overlap days | `p1g7_month_overlap_days.py` | none | `7a5cc94` | ran | identical |
| P1-G7, 4,000 features | `p1g7_real_returns_4000.py` | 21004000 | `ea3b92d` | ran | no verdict; sticky at 21 days 290 to 289 |
| P1-G8 | `p1g8_placebo_bar.py` | 26120808 | `d6117ae` | ran | PASSES; two sticky counts down by 1 |
| P1-G9 | `p1g9_row_bars.py` | 26121109 | `405353c` | ran | PASSES; two counts down by 1 |
| P1-G10 | `p1g10_tier_b_bar.py` | 26121210 | `522426b` | ran | PASSES; counts the same; the 0.5% bar 3.2405 to 3.2428 |
| P1-C1 | `returns_match_phase0.py` | none | `6461139` (run 4) | ran | **was PASS, now DOES NOT PASS** (3.1) |
| P1-C2 | `split_list_count.py` | none | `5e71186` | ran | no pass mark; 197 events to 195 (3.5) |
| P1-C3 | `wrapped_match_phase0.py` | none | `ee09477` | **not run** | it can write into the scratch database (3.3) |
| P1-C4 | `p1c4_faster_path.py` | 26121104 | `7eed241` | ran | PASSES, 16 parts of 16; the 400-feature bar 2.1278 to 2.1190 |
| Beside P1-G1 | `p1g1_inputs_both_ways.py` | none | `29a4f51` | ran | identical |

The runs took about 77 minutes in all (the subagent's clock). Nothing was
left unrun but P1-C3.

### Findings

- **3.1 (high for the record, medium for Phase 2). P1-C1 does not pass if
  run again on the door as it stands, and nothing records that.** Checked
  by the lead: the saved `results/returns_match_phase0.json` (run at
  `6461139`, 7 Dec) reads `passes` true; the audit's run
  (`audit/results/part3_returns_match_phase0.json`) reads `passes` false.
  At 21 trading days 85 S&P 500 rows in 22 names and 27 S&P 400 rows in 13
  names differ from Phase 0; the largest are FTV (13.9 points, June 2025),
  WDC 9.4, MMM 6.4, TDG 6.1 and DELL 5.8 (the subagent's figures). The
  subagent's reading of the cause: these are the spin-off-day and dividend
  fixes of 8 to 12 Dec, differences by design; but the check counts a name
  as ruled only if it has a row in `series_rulings.csv` or
  `price_pieces.csv`, and the four tables added later are not in that
  test. Report 01 says "PASSES on its third run (4 Dec) and again on 7
  Dec" (line 149, checked by the lead); no record says it would not pass
  now. Why it matters: "the door gives Phase 0's returns" is out of date,
  and any Phase 2 comparison with Phase 0's panels will differ on these
  names. Suggested fix: a fifth run, registered first, in which a name
  with a row in the four later tables is counted as ruled (the saved
  result renamed and committed first); or the limit recorded in the
  registry and the report.
- **3.2 (medium). The gates' returns moved after they ran, and only part
  of that is recorded.** `audit/part3_rows_moved.py` compares the door's
  tables now with the tables at each gate's commit
  (`audit/results/part3_rows_moved.json`). In P1-G7's validation months,
  52 of 15,607 rows differ at 21 trading days, 88 of 14,601 at 63, and 103
  of 12,589 at 126, in 13 names (BNY 31 rows, DOC 7, GE 3, EXC 2, and one
  or two each in nine more). Every name that differs has a table that
  changed. **Proved: with the tables as they were at `9a46033`, P1-G7's
  six counts are exactly the saved ones** (checked by the lead in the
  file: `the_tables_as_at_9a46033_give_the_saved_counts` is true; saved
  18, 23, 0, 20, 9, 40; the audit's run 17, 22, 0, 20, 8, 38). The registry
  records only 3, 8 and 13 rows for three names (`phase-1.yaml` 1468, "no
  gate run again"); BNY's, DOC's, COR's and the spin-off days' effect on
  the gates is not recorded. No verdict changes, and report 01 quotes the
  saved figures. Suggested fix: one registry line a gate, saying its
  figures are the door's at its commit, with these row counts.
- **3.3 (medium). P1-C3 was not run; and its saved run wrote 808 rows into
  the scratch database on a night recorded as "No call to Alpaca".** The
  script calls the engine's `price_history.get_history_df`
  (`wrapped_match_phase0.py` 135, 167), which can write notes into the
  cache table, and it does not run inside `no_network` (checked by the
  lead). Checked by the lead with a read-only look at the scratch
  database: 806 rows `pricefloor:<ticker>:alpaca` stamped 07:35:01 to
  07:37:03 UTC on 7 Dec, and 2 rows `pricefetch:BKH:alpaca` and
  `pricefetch:NWE:alpaca` at 07:35. That is 8:35pm to 8:37pm NZ, inside
  P1-C3's run (registry: "8:35pm to 8:45pm NZ"). A `pricefetch` row is the
  engine's note that it tried to fetch. The records hold the four Yahoo
  marker rows of that night, which were removed; these rows are in no
  record. Whether either try left the computer was not measured (the
  subagent's reading of the code: no key was set, so nothing was sent).
  There are 31 more `pricefloor` rows from 5:49pm NZ that day whose script
  was not found. Why it matters: a floor note tells the engine there is
  nothing older for a ticker; the lab's door reads saved files and does
  not use them, but any script that asks the engine does
  (`earlier_numbers_baseline_effect.py` 167 calls the same function).
  Suggested fix: record the rows; make the script read stored bars only,
  inside `no_network`; then run P1-C3 again, registered.
- **3.4 (low to medium). Two checks cannot pass again as written.** P1-G6
  needs the registry to read "not run" for `WS00-H2016`; it now holds a
  result, so the audit's run reads DOES NOT PASS (checked by the lead in
  the comparison: `P1-G6/passes` true to false). That is the registry's
  state, not a fault in the lock; no real return was computed (the
  feature was made up). And P1-G7's "tie" between the harness and the
  direct path reads false at `00f73d9`, because the harness there gives
  no verdict without a noise bar. Suggested fix: a registry note that
  both are bound to the code and state of 8 Dec.
- **3.5 (low). P1-C2's count has changed since it ran.** 1,422 keys to
  1,424 (the two keys added on 11 Dec); 197 events to 195 (two removed by
  later identity cuts); "go to the filings" 86 to 84. It has no pass
  mark; its self-check still holds. Report 01 quotes 197.
- **3.6 (low). P1-G3: the same alarm and verdict;** the mean IC moves in
  the fourth decimal (0.11757 to 0.11773 at 126 days), and the harness's
  report has gained fields since.

### Not checked

- Whether either fetch try of 7 Dec left the computer.
- The other baseline-effect scripts, which were not run again.

### Left in place

- The fresh worktree, `.claude/worktrees/audit-00f73d9` under the main
  folder (detached at `00f73d9`, clean, no `.env`). It is his to remove.

## Part 4. Code and tests

In (fable). **Bottom line: the harness's refusals for a new feature are
real, and each has a test that can fail, under a feature name that is not
exempt. No refusal lost its only test on 12 Dec. But several refusals hold
only while the caller leaves certain arguments alone. The worst: naming a
`freeze` month opens the lockbox for a new feature (measured by the
subagent and again by the lead). No damage from shell edits was found in
601 tracked files.** "By reading" below means it was not run. Parts 4 and 6
were made apart and met at the same places: where they did, the finding is
given once here and named in part 6.

### Findings

- **4.1 (high). A `freeze` argument opens the lockbox for a new feature.**
  Measured by the lead: `locks.check_entry(date(2024, 7, 1),
  universe="sp500", purpose="new_feature")` raises Locked; the same call
  with `freeze="2024-06"` is allowed. Why: `calendar.split_of_month` calls
  any month at or after `freeze` "live" (`calendar.py` 77-78, checked by
  the lead), and the lock refuses only "lockbox" (`locks.py` 123-124). The
  freeze is whatever the caller passes; nothing reads it from a record.
  It can be passed to `returns.forward_return` and `returns.for_members`,
  to `calibration.returns_table`, and as `harness.Config.freeze`
  (`harness.py` 338); it is not among the five settings a new feature's
  run may not pass by hand (`harness.py` 238). In the harness there is a
  backstop by accident: the control table holds no lockbox month, so a
  control fails (`controls.py` 196-198). The returns door has none. A test
  asserts the opening as designed for Phase 3
  (`tests/research/test_lab_locks.py` 138-143). No Phase 1 script passes
  `freeze`. (Part 6 found the same: 6.7.) Suggested fix: the freeze is
  read from one recorded place, as the 2016-2021 lock reads its result;
  any freeze is refused until Phase 3 records one; a test that a new
  feature with a freeze is refused at the door.
- **4.2 (high). "Runs from its registry entry" and "the control table held
  to its hash" accept a folder and a result file the caller names.**
  Checked by the lead in `harness.py` 533 and 539: the entry is read from
  `config.registry_folder` and the controls are held to the hash in
  `config.control_result`; neither is among the five refused settings.
  The tests do exactly this, with a registry in a throwaway git repository
  and a made-up table with its own result file
  (`test_lab_harness_registry.py` 116-159). The report prints only the
  registry file's name and a commit (`harness.py` 902), so a reader cannot
  tell it was not the program's registry. By reading: the table's hash is
  an attribute compared with the result's, not recomputed from what the
  controls read. Suggested fix: under "new_feature" refuse any
  `registry_folder` or `control_result` but the working copy's own (tests
  can patch the two module constants); or stamp the report with which was
  used.
- **4.3 (medium to high). A new feature's window and several other
  settings are still the caller's.** Any subset of the index's months is
  accepted (`run_settings.py` 236-239, checked by the lead: only that each
  month is the index's). The fixed offset at 63 and 126 days is anchored
  on the first month given (`harness.py` 458), so dropping a month moves
  it. Also free under "new_feature": `step` (only checked to be among the
  holds; a step of 63 makes a 63-day hold "one step"), `min_names`,
  `load_name`, `no_return`, `sectors`, `market_caps`, `spy_closes`,
  `factor_days`, `trading_days`, `registry` (the 2016-2021 lock's file)
  and `run`. (Part 6: 6.2 and 6.7.) Suggested fix: as 6.2, and refuse a
  `step` and `min_names` that are not the defaults.
- **4.4 (medium). Nothing ties a new feature's report to committed
  code.** The harness does not require a clean working copy.
  `engine_pin.stamp()` refuses only a changed sector classification and
  records the rest as flags; its "uncommitted" flag covers `research/lab`
  and `research/lab0` only (`engine_pin.py` 98-114), and a workstream's
  feature code is elsewhere. A `run` passed by hand skips the stamp
  (`harness.py` 640-643, checked by the lead). The written Markdown never
  prints the stamp. The skill's step 6 does not ask for
  `working_copy.require_clean`; `known_null_2_run.py` does it itself.
  Suggested fix: under "new_feature" call `require_clean`, write the
  commit into the report and its Markdown, and refuse `run` by hand.
- **4.5 (medium). "One test per entry" and "record it as the report gives
  it" rest on the session.** `evaluate` can be called any number of times
  on a "pre-registered" entry; the status changes only by a hand edit.
  The registry check never opens the report: "tested" needs only a
  non-empty report path (`registry.py` 314-329), so a report stamped
  "suspect" can be recorded as tested unseen. An entry is left out of the
  program's test count by the name of its block, in any file
  (`registry.py` 68, 259, 350): a block named "gates" in a workstream's
  file would not be counted. (Part 6: 6.9.) Suggested fix: limit those
  block names to the lead's files; have the registry check read the report
  a tested entry names.
- **4.6 (medium). A name the price door cannot load becomes "no price
  series", and the report does not say so.** Checked by the lead:
  `Settings.load_name` catches `ValueError` and `FileNotFoundError` and
  hands back an empty list (`run_settings.py` 103-112). That covers a
  missing file, a ruling that no longer matches its file, traded days
  missing from a file, and a file that cannot be parsed. The reason is
  kept on `settings.not_loaded` only; the harness's report carries
  neither it nor a count. Measured today: 0 names refused in both indexes
  (`results/known_null_2_run.json`, checked by the lead), so this is a
  risk and not a present fault. Suggested fix: the refused names and
  their reasons go into every report; under "new_feature" stop on any
  reason but "no price file".
- **4.7 (medium). The tests that hold scripts to the rules cover the
  Phase 1 folder only.** The results-door test scans
  `research/workstreams/phase-1/*.py`, not sub-folders, and matches the
  literal names `OUT.write_text(` and `OUT = `
  (`tests/research/test_lab_results.py` 21, 108-120); the dry-run test is
  the same folder. No test checks that a script starts on the scratch
  database or runs inside `no_network`: 50 of the 179 Phase 1 scripts have
  neither `no_network` nor a pull's start-up (the subagent's count). So a
  Phase 2 script in `research/workstreams/ws-XX/` is checked by the
  price-source scan alone. (The audit's own scripts, in a sub-folder, are
  outside the results-door test too.) Suggested fix: scan
  `research/workstreams/**`, and match any write into a results folder.
- **4.8 (low to medium). The price-source guard fails open.**
  `price_source.active()` returns False on any exception (`price_source.py`
  57-68, checked by the lead): the only broad except in `research/lab`.
  Suggested fix: catch the import error alone.
- **4.9 (low). The registry rule lives only in `harness.evaluate`.** The
  returns door takes the purpose from the caller and checks no feature
  (`locks.py` 23-24 says so). A script can compute ICs on 2016-2024 with
  `returns.for_members` and `stats` and no entry. A known limit; worth a
  line in the skill.
- **4.10 (low). Weak tests, by reading.**
  `test_a_report_is_written_as_json_and_markdown_and_never_over_an_earlier_one`
  (`test_lab_harness.py` 1030-1043) does not check that the first JSON is
  unchanged. `test_lab_harness.py` runs every test with all four switches
  off and `is_own` answered "yes" (two autouse fixtures, 104-121, checked
  by the lead): its 52 tests that build a Config describe a harness that
  does not ship; the shipped state is tested in
  `test_lab_harness_registry.py`.
- **4.11 (low). Hard-coded figures that are copies.** "7.25%" is written
  into the sentence every report prints (`harness.py` 114, 135, checked by
  the lead) and is the S&P 500's measurement, printed for either index.
  The step of 21 is a literal in four modules. `stats.MIN_NAMES = 20`
  copies an engine constant with no test tying them. The split months are
  written twice in `calendar.py`; half a cent has three homes. Clean: no
  bar (2.09, 1.98, 1.96) is hard-coded in lab code; bars are computed.
- **4.12 (low).** A feature value that is not a number becomes "no value"
  without a word (`harness.py` 624); infinite values and repeated keys
  are not refused. One file has no final newline
  (`research/workstreams/phase-1/big_steps_terms_proposed.json`).

### The tests changed on 12 Dec

- **What changed.** `09eda50` (12 Dec, 4:25pm): the helper `_config` in
  `test_lab_harness.py` went from "new_feature" to "existing_score", with
  an autouse fixture that answers `existing.is_own` "yes"; the same in
  `test_lab_calibration.py`. Measured on the commit before: 58 tests, 52
  of which build a Config; the changelog's "55" is those 52 and 3
  calibration tests. `59f5d05` (12 Dec, 10:09pm): `_config` in
  `test_lab_harness_registry.py` hands every new feature's run a made-up
  control table with its own result file.
- **Every refusal the harness makes for a new feature has a test today,
  under a feature id that is not exempt and with no `is_own` patch**
  (the lead confirmed each test named below is in
  `test_lab_harness_registry.py`):

  | Refusal | Test today |
  |---|---|
  | Another purpose, feature not the existing score's own | `test_any_feature_but_the_existing_scores_own_is_refused_under_another_purpose` (4 purposes) |
  | No entry | `test_an_id_with_no_entry_is_refused_before_anything_is_computed` |
  | Entry not "pre-registered" | `test_an_entry_whose_result_is_recorded_is_refused` |
  | Registry file with an uncommitted change | `test_a_registry_file_with_an_uncommitted_change_is_refused` |
  | Untracked, ignored or no git; two entries; a bad tier, sign or seed | `tests/research/test_lab_registered.py` (25 tests, at the registry function) |
  | The Label's sign differs from the entry's | `test_a_label_whose_sign_is_not_the_entrys_is_refused` |
  | A seed, Tier B switch or noise size by hand | `test_a_seed_a_tier_b_switch_or_a_size_of_noise_passed_by_hand_is_refused` |
  | No 21-day hold | `test_a_new_features_run_without_the_hold_its_tier_is_judged_at_is_refused` |
  | Controls: none, others, a plain copy, one added or removed, another table, the other index, not the lab's result | the tests at lines 270-325 |
  | A lockbox month | `test_the_lockbox_is_still_refused_for_a_registered_feature` |

- **Did any refusal lose its only test? No.** One test guarded a new
  feature's refusal before the change:
  `test_a_new_feature_is_refused_on_a_lockbox_month_before_anything_is_computed`.
  It was replaced in that file and re-homed as
  `test_the_lockbox_is_still_refused_for_a_registered_feature`, which
  checks that the feature was never asked for a value (lines 444-450,
  read by the lead). The other moved tests guard paths that do not depend
  on the purpose. By reading, each test in the table would fail if its
  refusal were removed; none was mutated to prove it.
- **What "existing_score" is exempt from:** no registry entry, no sign
  check, no ban on a seed or noise size by hand, no need for the 21-day
  hold, any controls or none, no verdict or FDR input, and no lockbox
  refusal. Not exempt: costs, the factor date, the 2016-2021 lock,
  look-ahead, the alarm.
- **Can a workstream get the exemption? Not by naming a feature, and not
  by an argument alone.** The test is whether the feature is the very
  object `existing.features()` made. It can be got only by patching
  `existing.is_own`, adding to `existing._MADE`, or forcing a new function
  onto a made feature: all deliberate (6.7's scan test would catch them).

### Clean

- Broad excepts: 1 in `research/lab` (4.8); 21 in Phase 1 scripts, each
  writing the error into its result. No bare `except:`, no
  `BaseException`, no `contextlib.suppress`.
- Tests, by a scan of 85 files and 1,463 test functions: 2 with no
  assertion (both "is allowed" tests that fail by raising); no try
  blocks; no skips in the lab's tests; 5 parametrised over a computed
  list, none of which can be empty.
- Shell damage, 601 tracked files: no byte-order mark, no mixed line
  endings, no stray EOF line, no doubled long line; 319 of 319 Python
  files parse. Four recorded slips changed a file (`press_releases.py`,
  `spin_off_rules.py`, `test_lab_series.py`, `predecessors.py`): each is
  recorded as repaired or checked, and all four look intact.
- The engine folder is the pinned one.

### Not checked

- No test or source was changed to see a test fail.
- Not read: `h2016.py`, `overlap_study.py` and the data-cleaning modules
  beyond their constants and excepts; `prices.py` above line 456. Of 179
  Phase 1 scripts three were read in part; the rest were searched.
- Lost backslashes and dropped words were looked for only in the four
  files with a recorded slip.

## Part 5. The records

In (sonnet; run at `cb0ebbb`). **Bottom line: no wrong figure was found in
the report, in `HANDOFF.md` or in the two registries, and every commit
cited in the records the prompt names is on the branch. The report's
number check reads 239 checks, 0 failed. What was found is small: one hash
in an archive that is no longer on the branch, one count in the report
that does not match its table, and a soft spot in the number check
itself.**

### Every commit hash cited exists

`audit/part5_hashes.py`, result `audit/results/part5_hashes.json` (counts
read from the file by the lead).

| File | Cited | Not on the branch |
|---|---|---|
| `reports/01-factor-lab.md` | 0 | 0 |
| `registry/phase-1.yaml` | 19 | 0 |
| `registry/ws-00.yaml` | 10 | 0 |
| `registry/ws-00-archive.yaml` | 23 | 0 |
| `HANDOFF.md` | 11 | 0 |
| `LOG.md` | 146 | 0 |
| `CHANGELOG.md` | 212 | 6 |
| Counted apart: `archive/CHANGELOG-archive.md` | 169 | 2 |
| Counted apart: `archive/LOG-archive.md` | 286 | 6 |
| Counted apart: `archive/HANDOFF-archive.md` | 43 | 5 |

- 421 citations in the seven named files, 498 in the three archives: 919
  in all. (The subagent's hand-back says 1,132 in one place; the result
  file's counts, which add to 919, are what is used here.) The lead's own
  count of back-quoted hashes agrees closely where the files use back
  quotes: 210 in `CHANGELOG.md`, 146 in `LOG.md`.
- The 19 "not on the branch", read line by line by the subagent: 12 are
  commits on `main` or on old fix branches, cited as such (for example
  `8bd6e64`, "the main folder is on `main` at `8bd6e64`"); 6 are not
  commits at all (the start of the control table's hash, three times; an
  engine tree; a migration id, twice); 1 is finding 5.1.
- 60 references of the kind "the commit that holds this note" name no
  hash and cannot be checked.
- The report itself cites no hash.

### Every figure matches its result file

- **The report.** `check_report_numbers.py`: "239 checks, 0 failed" (the
  subagent's run and the lead's on arrival). The subagent then went
  through the report's 12 sections for figures the checker does not cover
  and checked about 30 of them by hand against their result files: all
  agree (the list is in its hand-back; among them the S&P 400's
  sector-neutral t of -2.063 against a bar of 1.997, the 3,041 values of
  the stage 1 comparison, and "33 of 36").
- **`HANDOFF.md`.** Every cell of the `P1-KNOWN-NULL-2` table agrees with
  `results/known_null_2_run.json` (t 1.0322, Student's bar 1.984, noise bar
  2.207, mean IC +0.0053 and -0.00117, incremental +0.00299 at t 0.614 and
  -0.00416 at t -0.777, 101 months, 428.0 seconds). "About seven
  name-months in ten" is 36,230 of 50,493 (71.8%). SPY's figures agree
  with `results/spy_series.json` (41 of 41; 1.82257 against 1.796999; 2.56
  cents; 0.003875%). The usage figures agree with report 01b.
- **The registry** (`audit/part5_registry_figures.py`, result
  `audit/results/part5_registry_figures.json`): 40 entries that name a
  result file (19 in `phase-1.yaml`, 21 in `ws-00.yaml`), 1,193 figures
  compared. 1,088 agree; 10 agree in size but not in sign or digits, each
  read and explained (seven in WS00-T1, where the entry states the
  difference the other way round from the file, by definition; two in
  WS00-U1, which the entry itself says are an earlier variant's); 95 were
  not found as a single value in the named file and were read by hand: all
  are sums, shares, labels, or figures held in another Phase 0 file. **No
  figure differs.** What "agrees" proves: some value in the named file
  rounds to the figure with the right sign, not that it is the right
  value.
- **Facts that must agree across files:** the two tags (`2c34003`,
  `1c8cc0b`), the verdict's words ("not shown in 2016-2021", the same in
  `ws-00.yaml` 1096 and 1104, the report 56 and 239, and `HANDOFF.md` 18),
  and the test counts of 13 Dec in `HANDOFF.md` and `LOG.md`: all agree.

### Findings

- **5.1 (low). One cited commit is no longer on the branch and would be
  lost.** `archive/LOG-archive.md` 2767 cites `b7d9b14`. Checked by the
  lead: it is a commit (5 Dec 2026, 3:02pm, "the earlier SEC numbers of
  the 21 names found"), not an ancestor of HEAD, in no tag and no branch.
  `b0843f0` on the branch has the same message and time, so the commit was
  rewritten and the log kept the old hash. Git will one day drop it.
  Suggested fix: an archive is not reworded (`RULES.md`), so add one line
  to `LOG.md` saying `b7d9b14` is `b0843f0`.
- **5.2 (low). The report says "six kinds of fault" and its table has
  seven rows.** `reports/01-factor-lab.md` 309, and the table at 314-322
  (checked by the lead: seven rows). The number check does not look at this
  count. Suggested fix: "seven", or say which two rows are one kind; and a
  check for it.
- **5.3 (low). The number check accepts any value on a matching path.**
  `check_report_numbers.py` 76-87: a figure passes if any numeric value on
  a path holding every hint rounds to it (checked by the lead). A wrong
  figure can pass by matching another value; its `said` checks prove only
  that a phrase is in a record. The hand check above found no figure that
  passed wrongly. Why it matters for Phase 2: workstream reports will lean
  on the same kind of check. Suggested fix: where a hint list matches more
  than one value, the check names the exact path.
- **5.4 (trivial). Two roundings.** `registry/phase-1.yaml` 938 writes
  "plain 199 (4.97%)"; 199 of 4,000 is 4.975%. And Silgan's "about 0.14%"
  (report 363) against a field of the level check that reads 0.148%; the
  subagent is not sure that field is the same measurement. Both are under
  any line that matters.

### What went wrong in this part

- **The subagent deleted its own first result file and ran its script
  again.** It changed `part5_registry_figures.py` after a first run (to
  read the file names in an entry's own text), deleted the first
  `audit/results/part5_registry_figures.json` and ran once more. The rule
  is to rename the earlier result and commit it first. The first result
  was never committed and is gone; the one kept is the later run.

### Not checked

- Test counts and timings in the records (they cannot be measured again).
- Figures that exist only in `LIMITS.md` or the log and changelog
  ("10,388 / 249 / 2.4%", Cracker Barrel and Ford, Technip's hold count):
  the checker proves the phrase is in the record, not the figure.
- The figures of `ws-00-archive.yaml`; the registry's decision blocks that
  name no result file.
- Whether each cited commit did what the record says it did: only that it
  exists and where.

## Part 6. Consistency

In (fable). **Bottom line: every number in Section 6 that the code holds
matches the code, and the saved skill is its approved draft word for word.
The gaps are at the edges of the harness. Three of them could let a Phase 2
session produce a result Section 6 does not allow with nothing refusing: a
feature that reads its own data file, a tier verdict on a hand-picked set
of months, and a return read through the returns door whose hold ends
inside the lockbox period. And a workstream session is told several things
that are no longer true or that contradict each other.** No feature was run
through the harness for this part; the findings rest on the code, read by
the subagent and, where marked, by the lead.

### Findings

- **6.1 (high). The skill gives a feature no stated way to read new data,
  and the harness cannot see a feature that reads its own file.** The
  skill's step 6 call is `settings.config(settings.months_in(),
  purpose="new_feature", source=settings.source())`, with "Do not put a
  run's settings together any other way" (`SKILL.md` 47, 61). That hands a
  feature only what the loader hands: split-adjusted closes, the engine's
  filing series, splits and a profile (`research/lab/loader.py` 73-85).
  Anything else (analysts, insiders, text, short interest, other tags) has
  to come through the panel's tables: `config(..., tables=...)`
  (`run_settings.py` 212-214) and `view.table(name)`
  (`features/interface.py` 132-139), which cuts rows at the as-of day.
  Checked by the lead: both exist, and a search for `tables=`,
  `view.table` and `.table(` in the skill, `PROGRAM.md`, `RULES.md`, the
  lab's README, report 01 and `HANDOFF.md` finds nothing. Why it matters:
  most workstreams use new data. With no stated route, the likely one is a
  feature that reads its own file, which nothing cuts at the as-of day;
  the lookahead alarm trips only at a mean IC of 0.10 (`stats.py` 39), so
  a small leak passes. Suggested fix: one sentence in step 6, on his word
  (new data goes in as a table with a "date" column, dated by the day it
  became public, and is read with `view.table`); and a scan test that
  fails a feature module that opens a file.
- **6.2 (high). Under "new_feature" the harness gives "the verdict at the
  registered tier" on whatever months and holds it is handed.** Section
  6.4 asks the tier's bar of the headline "on every discovery and
  validation month". Checked by the lead in `harness.py` 505-542
  (`_from_the_registry`): it checks the purpose, the five settings that
  may not be passed by hand, that the 21-day hold is among the holds, the
  entry, the sign and the controls. It does not check the months or the
  other holds. The lab's own tests run a new feature on a few validation
  months with holds (21, 63) and read a tier verdict
  (`tests/research/test_lab_harness_registry.py` 166). Why it matters: a
  workstream whose data starts late, or that passes
  `months_in("validation")`, gets an official-looking verdict and an FDR
  input on a window Section 6 does not judge. Suggested fix: under
  "new_feature", refuse a run whose months are not exactly `months_in()`
  for the index and whose holds are not the four; or stamp such a report
  "not the protocol's window: no verdict".
- **6.3 (high). The returns door hands a new feature a return whose hold
  ends inside the lockbox period.** Checked by the lead:
  `returns.forward_return` asks the locks about the entry day only
  (`returns.py` 145; `locks.py` 123-126), and the boundary rule of Section
  6.3 ("a month counts in a split only if its whole holding period ends
  before the next split starts") is in `calendar.place`, called by the
  harness (`harness.py` 650) and nowhere in `returns.py`. ADR-001 decision
  4 says "Both locks and the boundary rule sit there"
  (`ADR-001-factor-lab.md` 36-37). The subagent measured it on a made-up
  series: purpose "new_feature", entered 1 May 2024, 252 trading days, a
  return was handed out for a hold ending 18 April 2025; `calendar.place`
  drops the same month as "crosses into lockbox". Why it matters: Section
  6.5 and the skill's step 5 name `research.lab.returns` as a door a
  workstream may use. Exploring with it at 63, 126 or 252 days reads
  lockbox-period prices for the last validation months, and nothing
  refuses. Suggested fix: the boundary rule in `forward_return` for
  "new_feature" (refuse, with the reason); or his word that a workstream
  never calls the door itself, with a scan test.
- **6.4 (medium). The skill's step 1 tells a session to do what `RULES.md`
  now forbids.** `SKILL.md` 18-23: "run the research tests in a command of
  their own and READ THE LINE ... Only then commit". `RULES.md` 228-238:
  the hook is the check, "make no second run by hand just before a
  commit". The skill also says to stop and ask when it and the rules
  disagree, so every workstream session stops at step 1 or runs the tests
  twice a commit. Suggested fix: reword step 1 on his word; the draft and
  the saved file change together (a test holds them equal).
- **6.5 (medium). "Write only inside the paths Section 9 allows" cannot be
  followed: three documents give three lists.** Checked by the lead:
  `PROGRAM.md` 400 (Section 9) allows `research/lab/features/ws-XX/`,
  `research/workstreams/ws-XX/` and a request in `research/requests/`;
  `PROGRAM.md` 225 (Section 7) allows `research/workstreams/ws-XX/`, "its
  own registry file, and its findings report"; prompt 11.2 and `RULES.md`
  need `research/registry/ws-XX.yaml`, `research/findings/ws-XX.md` and
  the workstream's own hand-over and log. None lists `tests/`, though the
  skill says test first and `CLAUDE.md` says no test outside `tests/`.
  Also: `features/ws-XX/` has a hyphen and cannot be named in an ordinary
  import; `research/requests/`, `research/findings/` and
  `research/reviews/` do not exist yet; nothing in the lab checks where a
  workstream writes. Suggested fix: one list, in Section 9, with an
  importable folder name (`ws_XX`) and the tests' place.
- **6.6 (medium). The registry fields the lab's own check requires are in
  no document a workstream reads.** The subagent's measurement on a
  made-up file holding only the fields the skill's step 1 names:
  `registry.check_file` gives three problems ("the file names no
  workstream", "the file does not say when it was registered", "no name";
  the messages are at `registry.py` 295, 297, 311, checked by the lead).
  After step 13, an entry with no `n_variants_tried` fails the test count
  (`tests/research/test_lab_registry.py` 186). So the hook refuses a
  workstream's commit at step 1 and again at step 13. No document says
  what number a Phase 2 entry writes there (1, on the subagent's reading:
  Section 6.4 makes each variant an entry of its own). Suggested fix: a
  template entry in the skill, with the file's header lines and every
  field.
- **6.7 (medium). Settings a new feature's run may still pass by hand,
  each of which changes what is judged.** The refused list is five names
  (`harness.py` 238, checked by the lead). Not refused: `freeze`
  (`harness.py` 338; the subagent measured that an entry on 3 June 2024 is
  locked, and allowed with `freeze="2024-06"`); `registry_folder` (the
  entry, tier, sign and seed are read from any folder); `control_result`
  with a matching table (the controls are held to the hash in whatever
  result file the run names); `step`, `min_names`, the order of the holds,
  `sectors`, `market_caps`, `no_return`, `spy_closes`, `factor_days`; and
  another purpose altogether, since `existing.is_own` rests on a list any
  script can add to (`features/existing.py` 123-131), which the older
  tests do in one line. These are deliberate acts, not accidents, and
  `locks.py` says the locks stop accidents only; but the red team needs
  the list. Suggested fix: a scan test over the workstreams' folders that
  fails on any purpose but "new_feature" and on `freeze=`,
  `registry_folder=`, `control_result=`, `_MADE`, `is_own` or a hand-built
  `harness.Config(`.
- **6.8 (medium). Report 01's "For Phase 2" section, which prompt 11.2
  sends a workstream to, is out of date.** Checked by the lead:
  `reports/01-factor-lab.md` 426-432 says the skill "is not saved" and the
  refreshed prompt "is in `research/plans/prompt-11-2-draft.md`". The
  skill is saved and the applied prompt differs from that draft. Lines
  472-474 say Tier B's bar is made "only when a run asks for it"; it is
  now made in every new feature's run. Suggested fix: a dated line at the
  top of that section saying what is saved and where.
- **6.9 (medium). A run stamped "suspect" has no honest place in the
  registry.** A stamped result "cannot be recorded as tested" (Section
  6.5; `harness.py` 762). The registry's check allows "pre-registered"
  only with a result that reads "not run" (`registry.py` 326-327, checked
  by the lead), and there are six statuses (`registry.py` 65). So the
  entry of a feature that has run must read "not run", and the harness
  will run it again. Related: while the status reads "pre-registered" an
  entry runs any number of times, and the feature's code is not held to a
  commit. Suggested fix: a status such as "run: suspect, with the lead",
  accepted by the check and refused by the harness.
- **6.10 (medium for the program, low for Phase 2). No new feature can be
  run on the lockbox through the harness, though four places say it
  can.** Checked by the lead: `harness.py` 519-524 refuses any feature but
  the existing score's own under every purpose other than "new_feature",
  "lockbox" included, and a test holds it
  (`test_lab_harness_registry.py` 455-463). Yet `harness.py` 15-16,
  `locks.py` 5-8 and 125-126, and `PROGRAM.md` 117 describe a lockbox mode
  for a new feature. The control table holds no lockbox month either
  (`controls.py` 46-47). Suggested fix: record it as a known item for
  Phase 3: code must change before the one lockbox run.
- **6.11 (medium to low). Section 8's findings template asks for things
  the harness does not give.** `PROGRAM.md` 375-378: a "Verdict" column
  with no definition, "Variants tried", "t / df (U2)" where the S&P 400
  has a clause and no verdict, "Sector-neutral IC" (a figure with no
  verdict), "stability charts" (not built), "correlation with existing
  factors" (the harness gives the incremental IC). Suggested fix: bring
  the template into line before the freeze.
- **6.12 (medium to low). `RULES.md`, "Added on 13 Dec 2026", does not say
  whether it holds for a workstream.** The 12 Dec section says "Every
  rule above holds"; the 13 Dec section is below it. Its starter reading
  names `LOG.md`, which a workstream does not write; its line "Rulings,
  statistics, design ...: the lead" would, read to the letter, forbid a
  workstream its own statistics. Suggested fix: one sentence.
- **6.13 (low to medium). Stale lock wording beyond the two known
  places.** The table below. The two a session is most likely to read:
  `PROGRAM.md` 360 (Section 7's red-team paragraph, the same words as
  prompt 11.3) and `PROGRAM.md` 78 ("The 2016–2021 years have not been
  looked at").
- **6.14 (low to medium). Section 9A assigns tools that were switched off,
  and still speaks of pull requests.** `PROGRAM.md` 434 gives every
  workstream `deep-research`, `exa:search` and `exa:exa-agent`; 449 gives
  "branches and pull requests for each workstream". The hand-over set exa
  and github off for this project (though the switches did not take, see
  "On arrival"), and `RULES.md` says a workstream does not push.
- **6.15 (low). Smaller items.**
  - Noise seeds: prompt 11.2 says one number in the ranges is already
    used; the registry files hold four that the harness would refuse as a
    seed (1,901,735; 2,252,278; 5,470,189; 8,122,026). No code checks the
    range rule.
  - A missing metric is not refused: with no SPY closes, factor table,
    sectors or market caps a new feature's run still completes with "Not
    computed" (`harness.py` 359-362, 746-755). The skill's call hands all
    of them.
  - Tier B's "reason registered before its run" is not read from the
    entry by any code.
  - `stats.py` 75 quotes "At least the overlap length" from Section 6.2,
    which no longer has those words (checked by the lead: 0 matches).
  - The clock test reads the lead's four files and the registry, not a
    workstream's hand-over or log; the results-door test reads
    `research/workstreams/phase-1` only.
  - Three starter readings: `PROGRAM.md` 3 ("Every Claude Code session in
    this program starts by reading it"), `CLAUDE.md` 3 ("read
    `research/PROGRAM.md` first"), and `RULES.md` with prompt 11.2 (do not
    read it whole).
  - `PROGRAM.md` 32 says 1,723 tests on 3 Dec 2026; `CLAUDE.md` 58 says
    2,191 on the same day. `PROGRAM.md` 39 says two improvements "were
    tested against a 2016–2021 holdout"; line 78 says nothing supports
    that.
  - The lab's README says it "will be completed at the end of Phase 1"
    (lines 3-7, checked by the lead); its module table has no harness,
    registry, run settings, controls, stats or placebo. ADR-001 lists as
    open two things since settled (111-116).
  - `RULES.md` 5-6: "the last section holds what was added that day"; there
    are seven added sections now.

### Section 6 against the harness

Every number in Section 6 that the code holds matches (14 groups: the
holds, every third and sixth month, 5% of 4,000, 0.5% of 20,000, the costs,
the three splits, the two lock dates, the alarm at 0.10, the 15 and 45 days,
and from result files the months counted and dropped at each hold).

**The code does; Section 6 does not say:**

1. At least 20 names a date for an IC (`stats.py` 38); effective dates
   never under 1 (178); "clears" is strictly above the bar (`placebo.py`
   75).
2. Noise features take a value only for names the feature has one for
   (`harness.py` 375-379); the noise bar is the quantile of the features
   that have a t (`stats.py` 148).
3. IC-IR is annualised by the root of 252 over the step at every hold, and
   printed at long holds where the t's are withheld (`stats.py` 185).
4. Quintiles need 20 usable names; ties go by key; the larger groups are
   the top ones (`stats.py` 259-283).
5. Turnover is at the monthly step whatever the hold; cost drag is
   turnover x 2 x cost x 12 a year (`stats.py` 315-341). No cost-adjusted
   return is printed.
6. The incremental IC is the value's rank fitted on the controls' ranks,
   date by date; a date with fewer names than controls plus two is
   skipped (`stats.py` 346-365). The valuation control is on Phase 0's
   fixed market cap (`controls.py` 62).
7. The incremental row's months and name-months are printed beside the
   headline's (`harness.py` 674-683). This is the sentence the hand-over
   holds open for Section 6.4.
8. Three-year blocks count from the first date's year; up and down
   markets are by the mean forward return of the same hold (`stats.py`
   370-394).
9. Sector-neutral and size-neutral: inside groups of at least 5; five
   size groups (`stats.py` 405-437). In the registry, not in Section 6.
10. Factor exposure is fitted on the top quintile's return less the
    universe's, at the first hold only (`harness.py` 755-757); a factor
    table with no download date is refused, and so is a hold with a
    missing factor day.
11. Coverage is rounded to one decimal; the report shows the three lowest
    months only.
12. Refusals not in 6.4: an entry not "pre-registered"; an id held by two
    entries; a tier, sign or seed of the wrong kind (`registry.py`
    171-199); a run without the 21-day hold; an unknown purpose or index.
13. The exemption: under any purpose but "new_feature" the existing
    score's own features run with no entry, a seed by hand, any controls,
    and on lockbox months (`harness.py` 519-524, `locks.py` 124).
14. The verdicts read "not shown" and "clears both bars"; the FDR input is
    in the S&P 500's report only.

**Section 6 says; the code does not do:**

1. 6.2 item 9, "the effect of missing-data handling": the report states
   the rule and measures no effect.
2. 6.4, Benjamini-Hochberg at 10%: no function in the lab. Only its input
   is made.
3. 6.4, the promotion decision: no code joins the five conditions or the
   two indexes' reports.
4. 6.4, the Deflated Sharpe Ratio: not in the lab (Phase 5's).
5. 6.3, the lockbox range stated in advance and "must not reverse sign":
   not in the lab (Phase 3's); and finding 6.10.
6. 6.1 and 6.4, a reason registered for working in one index only: not
   read from the entry.
7. 6.4, "over discovery+validation": not enforced (finding 6.2).
8. 6.3, the boundary rule: not at the returns door (finding 6.3).
9. 6.1, a winsorised z-score: rank only (Section 6 offers it as an
   alternative).
10. 6.2 item 6, costs refined from the bots' graded fills: not done.
11. 6.5, one door, the materiality rule, "cannot be recorded as tested":
    conventions; no scan or registry check enforces them.
12. Charts (Section 5): not built, and the harness says so.

### The skill, and prompt 11.2

- The saved skill against its approved draft: identical, 117 lines; its
  test file passes (5 tests). Everything it names exists as named. Its
  letter gives a run (`P1-KNOWN-NULL-2` was run by step 6's exact call),
  with `RESEARCH_DATA_ROOT` set, which `RULES.md` says and the skill does
  not. Where its letter stops or misleads: step 1 (6.4), steps 1 and 13
  (6.6), step 6 for new data (6.1), step 11 (6.9).
- Prompt 11.2 against its draft: his five changes are all there, with
  three more small differences ("frozen" dropped from the reading list's
  Section 6; "and his go" added to the pull sentence; "its noise seed"
  added to step 3). Every file it names is there.

### Lock wording

The two known places are confirmed stale: `CLAUDE.md` 9-18 and prompt 11.3
(`PROGRAM.md` 619-622, which also says nothing of the lockbox).

| Where | Words | Note |
|---|---|---|
| `PROGRAM.md` 360 | "the pre-September-2021 lock (was any return dated before September 2021 computed or read ...)" | Section 7's red-team paragraph; not on the merge list |
| `PROGRAM.md` 78 | "The 2016–2021 years have not been looked at ... kept for one pre-registered test" | The test ran on 10 Dec |
| `research/lab/README.md` 14-15, 28 | "No return dated before 1 September 2021 comes out of the lab until the one-time 2016-2021 test has a recorded result" | True as a condition; reads as locked |
| `research/lab/locks.py` 108-109 | "A re-run forced by a fault is written in research/CHANGELOG.md before it is made." | `RULES.md`: no re-run of any kind |
| `research/lab/returns.py` 215-216 | the stored S&P 400 window "is the one thing let through before 1 September 2021" | Everything is let through now |
| `harness.py` 15-16; `locks.py` 5-8, 125-126 | a new feature in "lockbox mode" | The harness refuses it (6.10) |
| `reports/01-factor-lab.md` 478-479 | at the merge, the lock's words in "PROGRAM.md Section 6.3, prompt 11.2" | Both were changed on the branch on 12 Dec |

Records of their time, left as they are: ADR-001 (dated 4 Dec), the plans
and drafts in `research/plans/`, the registry's dated entries, the
archives, the log and the changelog. Current and right: `RULES.md` 39-46,
`PROGRAM.md` 178 and 572-575, the skill 58-60, `HANDOFF.md` 157-158.

### Not checked

- Section 6.5's identity rule against `prices.py`, `series.py` and
  `identity.py`.
- The hand-over's six names with no price file ("... UA and ACE") against
  the README's six second share classes ("... TFCF") and known limit 7's
  eight keys: the lists differ and were not resolved against the data.
- Whether the switched-off plugins apply inside a workstream's worktree.

## Part 7. The branch

In (opus; checked at `6fa4d7f`). **Bottom line: the branch changes four
files outside `research/` and `tests/research/`, none of them production
code, and a merge with `main` reports no conflict. But the merge as it
stands would go wrong in three quiet ways: `CLAUDE.md` would carry the lock
paragraph twice, the repo's own pre-push check would refuse the push, and
one account's usage figures are in two more files than the merge list
names.**

Measured: the branch is 515 commits ahead of `main` at the start of the
audit and `main` is 8 ahead of it; the merge base is `49d6c4f`.

### What the branch changes outside `research/` and `tests/research/`

`git diff --name-status main...research/phase-1`, those two folders left
out (checked by the lead): four files.

| File | Change | Commit | Why | His go |
|---|---|---|---|---|
| `tests/test_price_history_consistency.py` | +31/-8 | `abd0644` (5 Dec) | The weekend failure: a fixed date and a held clock, and the reverse test | Recorded: `archive/LOG-archive.md` 2818 ("Merge the weekend test"), 2903. The same change is on `main` (`37e6d3b`, `269699d`); the file is identical on both |
| `requirements-dev.txt` | +1 | `ee3649d` (13 Dec) | pytest-xdist, for the parallel hook | Not in the record: finding 7.5 |
| `.claude/skills/evaluate-factor/SKILL.md` | added, 117 lines | `3b220c8`, `59f5d05` | The skill for a workstream's test of a feature | Recorded: `CHANGELOG.md` 5074-5078 |
| `CLAUDE.md` | +13/-1 | `980eaa5`, `a8f758d` | The lock paragraph (also on `main`, as `9b77430`) and the pointer to `RULES.md` | The paragraph is his of 4 Dec |

- Production code (`engine/`, `app/`, `db/`, `alembic/`, `scripts/`,
  `.github/`): **no file changed.**
- `tests/conftest.py`, `pytest.ini`, `.gitignore`, `.gitattributes`:
  unchanged. There is no conftest under `tests/research/`.

### What `main` has that the branch has not

Eight commits (`9b77430`, `c3461ad`, `37e6d3b`, `269699d`, `4a5dc75`,
`d24d162`, `bb47fb9`, `8bd6e64`), touching ten files (the snapshot job, the
Alpaca client, four test files, `CLAUDE.md`, one doc). Two of the ten are
also changed by the branch: the price-history test (identical on both) and
`CLAUDE.md` (finding 7.1).

### Findings

- **7.1 (high). The merge writes the lock paragraph into `CLAUDE.md`
  twice, without a conflict.** Evidence, checked by the lead: `git
  merge-tree --write-tree main research/phase-1` exits clean (tree
  `63cb663`), and in that tree `CLAUDE.md` holds the line "**Research lock:
  no return dated before September 2021**" at lines 9 and 20. `main` added
  the paragraph in `9b77430`; the branch added the same words in `980eaa5`
  with two lines before them, so git keeps both. Why it matters: every
  Phase 2 session reads `CLAUDE.md` first, and would read a lock that was
  lifted on 10 Dec, twice. Suggested fix: at the merge, set `CLAUDE.md` by
  hand (one paragraph, reworded as lifted, his words), then count the
  heading: it must be 1. Add it to the merge list.
- **7.2 (high). The pre-push check would refuse the push of the squashed
  `main`.** The check can be run alone: it reads the pushed range from its
  standard input and looks at every line each pushed commit adds. Run by
  the subagent on the branch, it exits 1 with "PUSH BLOCKED: 4 thing(s)
  found": two emails (`tests/research/test_lab_registered.py:62`,
  `tests/research/test_lab_working_copy.py:20`) and two database addresses
  in `tests/research/test_lab_env_keys.py:27-28` (commit `5dea4745`).
  Imitating the squash (the check's own line scan over everything the
  merge adds, 650,518 lines) leaves 2: the two emails. The database lines
  were since changed and drop out of a squash. All are false alarms.
  Checked by the lead: both lines hold a made-up `user.email` on the
  `.invalid` domain, and the check's list of example domains
  (`scripts/pre_push_check.py:43-44`) does not have `invalid`. The check's
  own run is the subagent's. Why it matters: `git push origin main` after
  the squash is refused, at the moment of the merge. Suggested fix: change
  the two test emails to an address on `example.test` (research tests
  only). The other way, adding `invalid` to the check's list, changes a
  production script and needs his go and a test.
- **7.3 (high, the privacy rule). One account's usage figures are in
  `HANDOFF.md` and `LOG.md` too, not only in report 01b.** Evidence,
  checked by the lead: `research/HANDOFF.md` 47-50 and `research/LOG.md`
  931-939 (measured; the report is kept in the archive tag: the figures
  quoted here were taken out on 22 Dec 2026). The merge list removes only
  `01b-usage-check.md`. Also: `usage_check.py:36` shows the start of one
  session's id in its example command (low); and once 01b is removed,
  `RULES.md` 243 and lines in `HANDOFF.md`, `LOG.md`, `CHANGELOG.md` and
  `archive/LOG-archive.md` point at a file that is not there. Suggested
  fix: he rules whether those lines are cut or reduced to "measured; the
  report is kept in the archive tag" before the squash. (The next
  hand-over replaces `HANDOFF.md` anyway; `LOG.md` does not replace
  itself.)
- **7.4 (medium). `CLAUDE.md` will be untrue on `main` in three more
  places than the merge list names.** Line 58 says "2,191 tests on 3 Dec
  2026" (the whole suite is 3,838 passed, 18 skipped today). "Running and
  testing" says `python -m pytest -q` needs nothing more, but the research
  tests import scipy and statsmodels: `research/requirements.txt` is new
  with the branch (not on `main`, checked by the lead) and `CLAUDE.md` does
  not name it. Suggested fix: add both to the merge list.
- **7.5 (medium). pytest-xdist was installed and the hook changed to `-n
  auto` with no go in the record.** Evidence, checked by the lead:
  `CHANGELOG.md` 7308-7316 holds his answers ("Adopt 1 (in smaller
  sessions), 2, 3, 4, 5, 6 and 8. Skip 7"); none of report 01b's eight
  fixes (01b, 307-358) names xdist or a parallel hook, and the one that
  touches the hook, 7 ("Quieter hook and tests ... it touches the hook or a
  git setting, which are his"), is the one he skipped. `ee3649d` then
  installed xdist and changed the hook. He may have said it in his prompt
  for session 5: the record does not hold it. With H1 above (the parallel
  hook failed once for memory today) this is his to confirm or reverse.
  Suggested fix: his word, recorded; and H1's fixed worker count.
- **7.6 (low). The squash adds 24.88 MiB to `main`** (616 files added or
  changed, measured by the lead at `6fa4d7f`; 19.56 MiB under
  `research/workstreams/phase-1`, the subagent's figure). The largest is
  `results/data_check_2016_2021_sort.json` (1.20 MiB); four runs of
  `split_list_filings` are about 0.7 MiB each. No file is near a size
  limit. The Dockerfile copies the whole repository (`COPY . /app`, line
  32) and `.dockerignore` does not name `research/`, so the Space's image
  carries all of it. Suggested fix: his call whether `research/` goes in
  `.dockerignore` (a production file: Phase 4 list or its own branch).
- **7.7 (low). The two run tags are on the branch and their names do not
  hold "archive".** The pre-push check refuses them only once
  `research/phase-1-archive` exists. Suggested fix: make the archive tag
  before any push that carries tags (already the first line of the merge
  list); never push with `--tags`.

### Clean

- No secret, key, real email, account id or path naming a folder on one
  computer in anything the squash adds (the check's own patterns and eight
  plain words, over 650,518 added lines; the subagent's search). Drive
  paths found are made-up test paths; key lines are fake test values.
- `.claude/settings.local.json` and `.claude/worktrees/` are not tracked.
- The only data files added are 29 `MANIFEST.json` files and `LIMITS.md`.

### Not checked

- `tests/test_pre_push_check.py` was not run; the Docker image was not
  built.

## Part 8. The Phase 4 list against the changelog

In (opus; read at `cb0ebbb`). **Bottom line: the list has one home and 13
items, every item has a changelog entry behind it, no item was ever
removed, reworded or marked done, and the branch changes no production
code. But the list is behind in two places that matter for the live site:
22 spin-off days of 2021-26 that item 9 does not name, and the platform's
own significance test, measured as not calibrated at long holds. Neither
biases a Phase 2 measurement: the lab already handles both.**

### Where the list is, and that it was not changed

- The list: `research/registry/ws-00.yaml`, from line 1779, key
  `phase_4_list`, **13 items** (counted by the lead). Report 01's Section
  11 (lines 445-465) repeats them as 13 one-liners in the same order;
  `check_report_numbers.py` holds the count to 13. `00-audit.md` 1585-1591
  is Phase 0's list of one (the same as item 2). No other copy.
- **Nothing on it was changed, in either sense.**
  1. No listed fault was fixed or touched on the branch: `git diff --stat
     main...research/phase-1 -- engine app db alembic scripts .github` is
     empty (part 7 found the same).
  2. The list was never quietly altered: `git log -L` over the block shows
     12 commits, from `90cfa17` (3 Dec) to `3863152` (12 Dec), and no line
     removed (checked by the lead: 0 removed lines). Each item came in by
     its own commit.
- No record says a production fix was made, a production table written,
  or a bot or schedule changed in Phase 1. Every `--apply` was on the
  scratch database or on files. Production was read on two days, through
  `prod_read`, from the main folder: 7 Dec (`prod_bars_read.py`, 4
  statements) and 8 Dec (`prod_store_spans_read.py` and
  `prod_yahoo_spans_read.py`, 1 each). From 10 to 13 Dec every entry says
  production was not read.

### Findings

- **8.1 (high for the live site, low for Phase 2). Item 9 names one
  spin-off day inside 2021-26; the lab later found 22.** The list says
  (`ws-00.yaml` 1948) "THE ONE THAT REACHES 2021-26: DTE". After that item
  was written (10 Dec, `d51c921`) the lab ruled 22 spin-off days inside
  2021-26 on which the split-adjusted file "carries no step". Checked by
  the lead in `results/big_steps_months_touched.json`: 22 events, all 22
  days without a step, touching **235 member months of momentum in
  2021-26** (15 days in the terms table: 68 validation and 90 lockbox;
  7 not in it: 58 validation and 19 lockbox). On those months momentum
  read the day as a fall of 14.5% to 37% that never happened
  (`CHANGELOG.md` 2654-2706, 3613-3625, 3855-3902). Production's monthly
  validation is price-only on split-adjusted closes, so a hold across such
  a day reads the fall as a loss there too. The subagent's reading, not
  measured (production was not read): production's own
  `spinoff_adjustments` table covers four of the companies and not the
  rest. Phase 2 is not biased: the lab's series fixes all of them
  (`spin_offs_in_no_list.csv`). Suggested fix: a dated addition to item 9
  (nothing above it edited) naming the 22 days and the 235 member months.
- **8.2 (medium). The platform's own t at a hold longer than its step was
  measured as not calibrated, and that is not on the list.** Evidence,
  checked by the lead: `registry/phase-1.yaml` 257-279 (P1-G7: at 63
  trading days the platform's t lets through 0 plain and 9 sticky of 400
  noise features, where an honest test lets through about 20) and 761-762
  ("NOT TOUCHED: the platform's own monthly validation (91 days every 30)
  is production's, and is not the lab's to relabel"). The list holds only
  the separate fault in the bar function (item 7). The site shows
  significance labels from this t. The subagent's reading: at that hold
  the error mostly runs strict, so the site's label under-claims rather
  than over-claims. Phase 2 is not biased: the lab uses its own bars.
  Suggested fix: bring it to him as a candidate item 14.
- **8.3 (low to medium). Dell's 2 November 2021 is only half on the
  list.** `archive/CHANGELOG-archive.md` 7484-7494: "DELL's does not:
  5.52%", marked "A PRODUCTION ITEM TOO", and line 8019 says it is
  "already on the Phase 4 list". Item 3 (`ws-00.yaml` 1795-1806) covers
  Dell's market cap before the day, not the 5.52% gap in the factor across
  it. Suggested fix: one dated sentence added to item 3.
- **8.4 (low). Item 10's second part still reads "THE LEAD'S READING OF 10
  DEC, NOT YET CHECKED"** (`ws-00.yaml` 1977). It was checked on 11 Dec
  (BNY and COR, `CHANGELOG.md` 2337, 2365-2366), and DOC and CADE were
  ruled on 12 Dec (3091-3094, 3136). A Phase 4 reader would take it as
  unconfirmed. Suggested fix: a dated addition saying it was confirmed.
- **8.5 (low). A production fix made on `main` during Phase 1 is in no
  research record.** `bb47fb9` (10 Dec 2026, 11:14pm NZ, on `main`:
  "Spin-offs: the ex-date close lookup no longer asks Alpaca for the last
  15 minutes") touches the same ground as item 11, which has only his one
  line behind it and no measurement. No research file names the commit
  (checked by the lead). It was made off this branch, by him, so it breaks
  no rule; but item 11 does not say what is already fixed. Suggested fix:
  a dated addition to item 11.
- **8.6 (low; the subagent's reading, never called a fault in the
  record). A price fetch in the monthly job that fails says nothing.**
  `archive/CHANGELOG-archive.md` 4940-4941, of the engine's `ensure_cached`:
  "A fetch that fails gives nothing and raises nothing." That is against
  `CLAUDE.md`'s "fail loudly" rule and is not on the list. Suggested fix:
  his call whether it is an item.
- **8.7 (low; outside Phase 1). Phase 0's market-cap split error has no
  item of its own.** Item 3 cites it as background, and report 01's line
  454 says "as it was before a split", which can be read as fixed. It is
  not: `engine/screener_history.py:146` is unchanged on the branch
  (`00-audit.md` 4.2). Suggested fix: his call; one word in the report
  ("as it is before a split").

### Clean

- All 13 items traced to their changelog entries (the table is in the
  subagent's hand-back; items 1 to 8 in the archive, 9 to 13 in
  `CHANGELOG.md`).
- Faults read and rightly not listed: Silgan's missing split (2017), the
  reversed spin-off factors (2016-2020), DHC, SVC and AVNT (2019-20),
  SunPower (no member months), the GOOG and GOOGL split scaling (lab and
  Phase 0 code).

### Not checked

- Whether production's `spinoff_adjustments` covers any of 8.1's days
  today: that needs a production read.
- The changelogs were searched, not read whole (7,362 and 8,189 lines): a
  fault recorded in words the searches did not use could be missed.
