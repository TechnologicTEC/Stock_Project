# WS-18 hand-over: checked before the runs, and nothing found stops them; what was found waits for a ruling

Written 29 Dec 2026, from 8:14pm NZ (from the clock), by the checking session. It replaces the one of 10:16am that day.

## Where it stands: registered, built, checked. Nothing is run

- **WS18-RDM, WS18-OCFP and WS18-ALL are registered** (`research/registry/ws_18.yaml`, `5186965`) and their features built (`research/lab/features/ws_18/`, `a5efc8a`). The run scripts are written and not run: `rdm_run.py`, `ocfp_run.py`, `all_run.py`.
- **A checking session that did not build them has been through all of it**: `research/reviews/ws_18/before_the_runs.md`. **Nothing it found stops the runs.**
- **Its findings wait for a ruling.** No run is made before it.
- No return was read, no IC worked out, no entry or gate run, no call made, nothing pushed. `main` is at `c975192`, which the branch holds.
- The rulings F1 to F20 are in `LOG.md`, word for word. **The program's count of tests is 65**: 41 of WS-00's, 13 of WS-06's, 8 of WS-02's and these 3.

## What the check found

Each figure is in a result file of `research/reviews/ws_18/results/`, which the review names.

- **The values are the same.** A second version, written blind from the registry's words and the lab's tables, gives the features' own value in every one of the S&P 500's 50,953 member months and the S&P 400's 40,400, for all three entries, to the last digit.
- **Nothing is used before it was public.** Of 30,789 figures behind a value, 30,779 are dated on their filing day in SEC's facts, nine within eight days after and one 111 days after. None is dated or used before its report was filed.
- **The registry entries are the design's drafts** word for word but for the six marked places, and all 152 figures filled in are their result files'. Ruling F18 is in WS18-RDM word for word.
- **Fifteen faults planted one at a time each fail a test**, and the three run scripts hand on only what the skill's lines make.
- **Twenty values followed by hand** from SEC's facts on disk to the value all hold.

### What waits for a ruling

**Stops the runs: nothing.**

**To put right, but it changes no value and no run**
1. Both entries quote the valuation factor's 2021 to 2026 rows as report 00 has them, +0.0218 (t 1.17) and +0.0249 (t 1.48). The lab's baseline of 28 Dec 2026 gives +0.0218 to +0.0219 (t 1.16 to 1.17) and +0.0229 to +0.0230 (t 1.35). The registry's words are not changed after registration; the findings report would say which record it quotes.
2. `research/HANDOFF.md` still says 62 tests, and `PROGRAM.md` Section 7 has no WS-18. Both are the lead's.

**Known limits**, for the findings report, under "Data"
1. The first tag's figure is taken even where the second tag has a newer one: 25 and 4 values of WS18-RDM, 28 and 41 of WS18-OCFP, S&P 500 then S&P 400, under 0.2% of each entry's values. It is the registered rule.
2. Where a year as filed and twelve months put together end on one day, the words do not say which is taken. 36 and 6 values of WS18-OCFP turn on it. Both versions read it the same way.
3. Twelve months are put together from pieces as first filed, so a later restatement of one piece is not in the sum.
4. A report filed on the scoring day is used, whatever the hour.
5. Ten figures are dated after their filing day: eight by one day, one by eight and one by 111.

**What the check could not check** is the review's Section 7: the market cap beyond its share count times its close, SEC's acceptance day, whose filings a name is handed, the likenesses themselves, the tier, and the harness.

## What must be said beside a result, whatever later file gives it

- **WS18-RDM (ruling F18).** It is 0.5104 alike with the site's valuation factor in the S&P 500 and 0.4561 in the S&P 400. A clear result for it is always reported with the valuation factor's own rows beside it, with its incremental row, and with the words that the factor already leaned the same way.
- **WS18-OCFP (ruling F7).** A clear result is always reported with three rows beside it, the site's valuation factor, WS02-CFOA and WS02-PACC, and with the words that two of them already leaned the same way. Its incremental row carries the words on the fourth quarter.
- The valuation factor's own rows, as the entries have them: 2016 to 2021 +0.0113 (t 0.55) and +0.0068 (t 0.37), 2021 to 2026 +0.0218 (t 1.17) and +0.0249 (t 1.48), S&P 500 then S&P 400. Point 1 above bears on the last. The other two rows are in the registry entry.
- **The false-discovery step is over 65 tests** (ruling F20). Where ruling L6 says 66, it was written before WS18-NSI was dropped.
- What each result would mean was written before any is seen: the design, Section 7. "Not shown" is the likeliest for all three. After these entries the search closes, whatever they show (F3).

## What was measured of the values (`results/values_only_*.json`, before registration)

| | WS18-RDM, S&P 500 / S&P 400 | WS18-OCFP, S&P 500 / S&P 400 | WS18-ALL, S&P 500 / S&P 400 |
|---|---|---|---|
| Member months with a value | 30.2% / 26.2% | 73.0% / 68.8% | 74.0% / 70.0% |
| Names in the middle month | 149 / 101 | 381 / 281 | 384 / 285 |
| First month | February 2016 | February 2016 | February 2016 |

- Each of the three has 20 names or more in 100 of the 101 months, in both indexes (`results/enough_values_*.json`). The second version counts the same.
- WS18-RDM's values come from the first tag in 88.8% and 96.3%, and from the second in the rest. The findings report gives this.
- WS18-NSI stays dropped (ruling F19). What was measured of it is in the design's Section 12.

## What comes next, in order

1. **A ruling on the review's findings**, recorded word for word in `LOG.md` before anything is done under it.
2. Whatever it asks is put right, before any run.
3. **The runs, in a session of their own, one at a time**, by the prompt below.
4. The findings report, the red team, and the lead's check.

## For the lead

- **The review's files** are in `research/reviews/ws_18/`, with 78 tests in `tests/research/ws_18/test_review_*.py`. The second version's values are in the data folder's `scratch/ws_18_review/`, two files that git does not hold, each held to a hash in its committed result.
- **The date of Salesforce's report.** The lab's table of filed figures was made on 24 Dec 2026 and the older filing lists were fetched on 25 Dec. They give Salesforce's report filed on 1 June 2020 (0001108524-22-000007) an acceptance day of 24 February 2022, so a table made again today would date its figures 20 months later. The days check shows that the table in use carries no such date for any figure behind a value of these entries.
- **FFIN's fault** (ruling F19): a later split already in a report's count and put in again by the lab. A known limit of the filed share counts. Neither entry here reads one.
- **The filed-figures helper stops with a KeyError in one odd month** (`research/lab/features/filed.py`, in `_with_the_year_before`): one where no name has a figure a year before and some figure had been filed again. No month of either index is like that: the features went through all 101 again in the check.
- `research/HANDOFF.md` says that the count of tests is 62. It is 65 since `5186965`. `PROGRAM.md` Section 7 has no WS-18.
- The branch started from `lead/next-workstream`, so it carries that branch's files: `research/plans/next-workstream*.md`, `next_workstream_*` in `research/workstreams/phase_2/` with their results, one test file, and its lines in `research/LOG.md` and `CHANGELOG.md`. The pull's manifest under `research/data/raw/` is here by ruling F14.
- The check's comparison took 4 minutes 52 seconds for the S&P 500, alone on the PC. `enough_values` had taken 6 minutes 11 seconds and 4 minutes 59 seconds, side by side.

## Starter prompt for the session that makes the runs

**To be used only when the review's findings are ruled on.**

> You are the session that makes WS-18's runs. Follow research/RULES.md and the evaluate-factor skill, steps 6 to 13. Work in the existing worktree of branch research/ws-18-final-three. Its working copy should be clean, and its last commits should be the checking session's hand-over and, after it, only the rulings on research/reviews/ws_18/before_the_runs.md and what they ask. If the rulings are not in WS-18's LOG.md word for word, or anything else is there, stop and say so.
> Set RESEARCH_DATA_ROOT to the main folder's research/data; no other session may use the data folder meanwhile. Merge main if it has moved. Read research/HANDOFF.md, WS-18's HANDOFF.md, the last two entries of its LOG.md, the review's Section 6, and the three entries of research/registry/ws_18.yaml.
> Change no definition, feature, test or run script. Make no call, push nothing, and give no verdict of your own.
> The runs, one at a time, from the worktree's top: python -m research.workstreams.ws_18.rdm_run sp500; commit its four files unchanged and read the hook's line; then rdm_run sp400, committed; then record WS18-RDM's result in its registry entry in the two reports' own words, in quotes, with their paths. The same for ocfp_run. Then all_run, last, whatever the two show.
> A run counts from its record: one that stops partway is committed and brought back, and is not run again. A report stamped "suspect" stops the work: commit its files, write "suspect: with the lead", and run nothing more.
> Quote no row without a verdict as evidence. Beside a clear result for WS18-RDM go the words ruling F18 asks for, and beside one for WS18-OCFP those of ruling F7.
> Bring WS-18's LOG.md and HANDOFF.md up to date, with each run's time and the hook's lines, and stop. The findings report, the red team and the lead's check come after, each in a session of its own.
