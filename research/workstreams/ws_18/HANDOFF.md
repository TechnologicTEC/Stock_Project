# WS-18 hand-over: the six runs are made, and all three entries are "not shown"; the findings report is next

Written 29 Dec 2026, from 9:36pm NZ (from the clock), by the session that made the runs. It replaces the one of 8:14pm that day.

## Where it stands: run and recorded. The findings report is not written

- **WS18-RDM, WS18-OCFP and WS18-ALL each ran once in each index**, and each result is in `research/registry/ws_18.yaml` in its two reports' own words. No report is stamped, and no run stopped partway.
- **No entry is run again, varied or added.** By ruling F3 the search closes with these three, whatever they show.
- The rulings F1 to F21 are in `LOG.md`, word for word. F21 accepts the review of before the runs and says what the findings report gives.
- **The program's count of tests is 65**: 41 of WS-00's, 13 of WS-06's, 8 of WS-02's and these 3.
- `main` is at `c975192`, which the branch holds. Nothing is pushed.

## The results

Rank IC at 21 trading days, every month, 100 dates in each, from `results/WS18-*_sp500.json` and `_sp400.json`. The words are the reports' own: the verdict is the S&P 500's, the clause the S&P 400's. The bars are at 5%, and at 0.5% for WS18-ALL (tier B) in the S&P 500.

| Entry and index | Mean IC | t | Student's bar | Noise bar | The report's words |
|---|---|---|---|---|---|
| WS18-RDM, S&P 500 | +0.0329 | 2.19 | 1.98 | 2.40 | not shown |
| WS18-RDM, S&P 400 | +0.0042 | 0.28 | 1.98 | 1.96 | on the predicted side: yes |
| WS18-OCFP, S&P 500 | +0.0003 | 0.02 | 1.98 | 2.23 | not shown |
| WS18-OCFP, S&P 400 | +0.0036 | 0.21 | 1.98 | 2.07 | on the predicted side: yes |
| WS18-ALL, S&P 500 | +0.0083 | 0.51 | 2.87 | 3.24 | not shown |
| WS18-ALL, S&P 400 | +0.0025 | 0.17 | 1.98 | 2.12 | on the predicted side: yes; clears both bars at 5%: no |

The rows judged by their sign, in the S&P 500 (no verdict is taken from them):

| Entry | Discovery, the predicted sign | Validation, the predicted sign | Incremental, in the predicted direction |
|---|---|---|---|
| WS18-RDM | yes (+0.0397) | yes (+0.0179) | yes (+0.0190) |
| WS18-OCFP | no (-0.0177) | yes (+0.0402) | no (-0.0134) |
| WS18-ALL | no (-0.0036) | yes (+0.0346) | no (-0.0041) |

- **WS18-RDM is what the design calls "a result close to the bar"** (Section 7, written before any run): on the predicted side, with a t at or above about 1.66. It is recorded as "not shown" and is treated in every way as any other. The word gives it no second look, no other window and no other universe.
- **"Not shown" is not "no effect"**: the same section has what a null here leaves open.
- **Not applied, and not to be before the closing report**: the false-discovery step, over 65 tests (F20), and ruling L5, the watchlist's rule.

## What the findings report owes

1. The template of `research/PROGRAM.md` Section 8, with its tests in `tests/research/ws_18/test_findings.py`: every figure held to the exact path in its result file.
2. **Under "Data", the five known limits of the review**, `research/reviews/ws_18/before_the_runs.md`, Section 6 (ruling F21), with the lab's own that touch these entries, in `research/HANDOFF.md`, "Known limits that stand".
3. **Wherever the valuation factor's 2021 to 2026 rows are given beside a result, both records, named** (F21), S&P 500 then S&P 400:
   - report 00's: +0.0218 (t 1.17) and +0.0249 (t 1.48);
   - the lab's baseline of 28 Dec 2026, without and with the ruled returns: +0.0218 and +0.0219 (t 1.16 and 1.17), and +0.0229 and +0.0230 (t 1.35 for both) (`phase_2/results/returns_baseline_compare.json`).
4. Beside the incremental rows, that the four controls skip the fourth quarter on about 84% of name-dates and these figures do not.
5. For WS18-RDM: the share of its values from each tag (the first in 88.8% and 96.3%, the second in the rest, `results/values_only_*.json`); that it speaks only for companies that file research spending, 30.2% and 26.2% of member months; and coverage by year, which its entry has.
6. For WS18-ALL: that for most names it is one entry and not the average of two, and that companies which file research spending are over-represented in its top and bottom fifths (the design, Section 6 and its notes on the combination).
7. WS18-NSI: registered never, dropped by rulings F15 and F19, and why (the design, Section 12). It goes under "Ideas not tested and why".
8. What each result means was written before any was seen: the design, Section 7. The report uses those words and adds none that go further.
9. **No row without a verdict is quoted as evidence.** The words and rows of rulings F7 and F18 go beside a clear result, and none is clear.

## What comes next, in order

1. The findings report, in a session of its own, by the prompt below.
2. The red team: `research/reviews/ws_18_review.md`. It runs nothing again but on the lead's word.
3. The lead's check, its last commit, the push and the pull request (`RULES.md`, "Who pushes").

## For the lead

- **At the merge** (F21): `research/HANDOFF.md` still says 62 tests, and it is 65; `PROGRAM.md` Section 7 has no WS-18.
- **The runs took longer than the "about six and a half minutes" on file**: 7 min 24 s, 8 min 32 s and 8 min 44 s in the S&P 500, 5 min 32 s, 6 min 48 s and 6 min 15 s in the S&P 400 (`LOG.md`).
- **The review's files** are in `research/reviews/ws_18/`, with 78 tests in `tests/research/ws_18/test_review_*.py`. The second version's values are in the data folder's `scratch/ws_18_review/`, two files that git does not hold, each held to a hash in its committed result.
- **The date of Salesforce's report.** The lab's table of filed figures was made on 24 Dec 2026 and the older filing lists were fetched on 25 Dec. They give Salesforce's report filed on 1 June 2020 (0001108524-22-000007) an acceptance day of 24 February 2022, so a table made again today would date its figures 20 months later. The days check shows that the table in use carries no such date for any figure behind a value of these entries.
- **FFIN's fault** (ruling F19): a later split already in a report's count and put in again by the lab. A known limit of the filed share counts. Neither entry here reads one.
- **The filed-figures helper stops with a KeyError in one odd month** (`research/lab/features/filed.py`, in `_with_the_year_before`): one where no name has a figure a year before and some figure had been filed again. No month of either index is like that.
- The branch started from `lead/next-workstream`, so it carries that branch's files: `research/plans/next-workstream*.md`, `next_workstream_*` in `research/workstreams/phase_2/` with their results, one test file, and its lines in `research/LOG.md` and `CHANGELOG.md`. The pull's manifest under `research/data/raw/` is here by ruling F14.

## Starter prompt for the session that writes the findings report

> This session writes WS-18's findings report. Follow research/RULES.md. Work in the existing worktree of branch research/ws-18-final-three. Its last commit should be the hand-over of the session that made the runs, with a clean working copy. If not, stop and say so. Set RESEARCH_DATA_ROOT to the main folder's research/data. If main has moved past c975192, stop and say so before merging.
> Read RULES.md, research/HANDOFF.md, WS-18's HANDOFF.md, the last two entries of its LOG.md, the three entries of research/registry/ws_18.yaml, Sections 7 and 12 of its design, Section 6 of research/reviews/ws_18/before_the_runs.md, and PROGRAM.md Section 8. WS-02's report, its script and its tests are the worked example.
> All three entries are run and recorded. Run none again, register none, and change no definition, feature, run script, result file or registered word.
> Write research/findings/ws_18.md in the template, with its tests in tests/research/ws_18/test_findings.py, seen to fail first, and every figure held to the exact path in its result file. Give everything the hand-over lists under "What the findings report owes".
> Give each report's own verdict and no other. Quote no row without a verdict as evidence. Say "not shown", never "no effect". Do not apply the false-discovery step or ruling L5: both wait for the closing report.
> Write neutrally, with no names. Make no call and push nothing. Bring WS-18's LOG.md and HANDOFF.md up to date, with a starter prompt for the red team, commit, and stop.
