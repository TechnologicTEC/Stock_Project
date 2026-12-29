# WS-18 hand-over: the red team has read the report and nothing changes a verdict; one medium issue and eight low wait to be settled

Written 30 Dec 2026, from 8:24am NZ (from the clock), by the red-team session. It replaces the one of 30 Dec 2026, 7:29am.

## Where it stands

- **The review is written**: `research/reviews/ws_18_review.md`. Nothing in it is settled yet, and the findings report is unchanged since `e4b758e`.
- **Nothing found changes a verdict.** WS18-RDM, WS18-OCFP and WS18-ALL each ran once in each index, and all three read "not shown". Each result is in `research/registry/ws_18.yaml` in its two reports' own words. No report is stamped.
- **The branch can go to `main` once the one medium issue is settled.** There is no high issue.
- **No entry is run again, varied or added.** By ruling F3 the search closes with these three, whatever they show.
- The rulings F1 to F21 are in `LOG.md`, word for word.
- **The program's count of tests is 65**: 41 of WS-00's, 13 of WS-06's, 8 of WS-02's and these 3.
- `main` is at `c975192`, which the branch holds. Nothing is pushed.

## The results

Rank IC at 21 trading days, every month, 100 dates in each, from `results/WS18-*_sp500.json` and `_sp400.json`. The words are the reports' own: the verdict is the S&P 500's, the clause the S&P 400's. The bars are at 5%, and at 0.5% for WS18-ALL (tier B) in the S&P 500. The red team made every figure of this table again from the saved months and the saved noise values.

| Entry and index | Mean IC | t | Student's bar | Noise bar | The report's words |
|---|---|---|---|---|---|
| WS18-RDM, S&P 500 | +0.0329 | 2.19 | 1.98 | 2.40 | not shown |
| WS18-RDM, S&P 400 | +0.0042 | 0.28 | 1.98 | 1.96 | on the predicted side: yes |
| WS18-OCFP, S&P 500 | +0.0003 | 0.02 | 1.98 | 2.23 | not shown |
| WS18-OCFP, S&P 400 | +0.0036 | 0.21 | 1.98 | 2.07 | on the predicted side: yes |
| WS18-ALL, S&P 500 | +0.0083 | 0.51 | 2.87 | 3.24 | not shown |
| WS18-ALL, S&P 400 | +0.0025 | 0.17 | 1.98 | 2.12 | on the predicted side: yes; clears both bars at 5%: no |

## What the review found

Issues: 0 high, 1 medium, 8 low. Each has the exact words that would settle it, in the review.

- **What came back.** Of 676 figures held to the reports, the two files on size and the findings report as printed, 675 come back, and the one that does not is a rounding of saved values (`research/reviews/ws_18/results/numbers_again.json`). All ten rules on the order of the commits and on each run's record hold (`process_order.json`).
- **WS18-RDM's verdict turns on the noise bar alone, and the bar is solid.** Its t is 2.19 and the bar 2.40. The five sets of 4,000 saved noise values give bars of 2.34 to 2.42. Another draw of the noise could not have changed the verdict, short of a chance under 1 in 1,000.
- **The medium issue**: two figures with no verdict stand where they read as evidence against WS18-RDM. The size of its S&P 400 figure ("near zero", findings lines 9 and 165), and the table of its sector-neutral row with a t, given for this entry alone (lines 170 to 175). WS18-RDM passed Student's bar and not the noise bar in the S&P 500, and is on the predicted side in the S&P 400 (+0.0042): that is all its clause asks.
- **The eight low ones** are in one table of the review. None changes what a reader concludes.
- **The papers.** All five have a record in a public index, the two that had none beside them included. The list rates both signals clear predictors, so tier A is right.
- **Not checked**: Hou, Xue and Zhang's table, which the report's two reasons, the registry and the design quote. The publisher's page shows the abstract alone, and no other copy was opened.

## What the report says

- **What the months could and could not have seen.** With a true rank IC of 0.01, 0.02 or 0.03 each entry would mostly have been missed: at 0.03 the chance of clearing the bars is 34.8% (WS18-RDM), 27.2% (WS18-OCFP) and 8.8% (WS18-ALL). At 0.05 none would almost surely have been seen (`results/power.json`).
- **What the results leave possible.** 0.01, 0.02 and 0.03 are inside for all three, in both indexes (`results/left_possible.json`). So "not shown" is a weak word here, and is not proof that a signal is worth nothing.
- **By Section 7 of the design, written before any run**, WS18-RDM is treated as any other "not shown": no second look, no other window, no other universe, no sector version.
- **Nothing changes in the screener or the bots.** Nothing in it speaks for or against the site's own valuation factor.

## What waits for the closing report

Neither is applied in the report or in the review, and neither says how either would come out for an entry.

1. The false-discovery step, over 65 tests (ruling F20). Each entry's input is in its S&P 500 report and copied into the report's table of rules.
2. Ruling L5, the watchlist's one rule, applied once to the entries of WS-06, WS-02 and WS-18 together (`research/LOG.md`, 28 Dec 2026).

## How the report and the review are made

| File | What |
|---|---|
| `findings_words.md` | The report's words. No figure is typed in it: each is a place that names its path in a result file |
| `findings.py` | Fills the places and makes the tables. `python -m research.workstreams.ws_18.findings` |
| `tests/research/ws_18/test_findings.py` | 120 tests. Holds the report to the script, and its tables and sentences to the result files by paths of its own |
| `power.py`, `results/power.json` | What each test could see, by WS-02's method |
| `left_possible.py`, `results/left_possible.json` | What each result leaves possible, by the method of WS-02's review |
| `research/reviews/ws_18_review.md` | The red team's review |
| `research/reviews/ws_18/numbers_again.py`, `process_order.py`, with their results | The review's two checks, and 24 tests in `tests/research/ws_18/test_review_numbers_again.py` and `test_review_process_order.py` |

To change the report, change the words and run `findings.py` again: a change made by hand in the report fails its tests. The line numbers the review gives are those of the report at `e4b758e`.

## What comes next, in order

1. What the review found is settled, in a session of its own, by the prompt below.
2. The lead's check, its last commit, the push and the pull request (`RULES.md`, "Who pushes").

## For the lead

- **Ruling L5's words, before the closing report reads any entry by them.** It asks for a mean IC on the predicted side "in discovery, in validation, in the incremental row and in the S&P 400". Whether "in the S&P 400" is that index's headline alone, as in Section 6.4, or its other rows too, is not said. The review does not apply the rule.
- **At the merge** (F21): `research/HANDOFF.md` still says 62 tests, and it is 65; `PROGRAM.md` Section 7 has no WS-18.
- **When the report is on `main`**, WS-18 can join `CLOSED` in `research/lab/hook_set.py`. Its tests and scripts read files of WS-02's, WS-06's, `ws-00`'s and `phase_2`'s, so it needs a line in `READS_TOO`.
- **The runs took longer than the "about six and a half minutes" on file**: 7 min 24 s, 8 min 32 s and 8 min 44 s in the S&P 500, 5 min 32 s, 6 min 48 s and 6 min 15 s in the S&P 400 (`LOG.md`).
- **The files of the review before the runs** are in `research/reviews/ws_18/`, with 78 tests in `tests/research/ws_18/test_review_*.py`; the red team's 24 are beside them. The second version's values are in the data folder's `scratch/ws_18_review/`, two files that git does not hold, each held to a hash in its committed result.
- **The date of Salesforce's report.** The lab's table of filed figures was made on 24 Dec 2026 and the older filing lists were fetched on 25 Dec. They give Salesforce's report filed on 1 June 2020 (0001108524-22-000007) an acceptance day of 24 February 2022, so a table made again today would date its figures 20 months later. The days check shows that the table in use carries no such date for any figure behind a value of these entries.
- **FFIN's fault** (ruling F19): a later split already in a report's count and put in again by the lab. A known limit of the filed share counts. Neither entry here reads one.
- **The filed-figures helper stops with a KeyError in one odd month** (`research/lab/features/filed.py`, in `_with_the_year_before`): one where no name has a figure a year before and some figure had been filed again. No month of either index is like that.
- The branch started from `lead/next-workstream`, so it carries that branch's files: `research/plans/next-workstream*.md`, `next_workstream_*` in `research/workstreams/phase_2/` with their results, one test file, and its lines in `research/LOG.md` and `CHANGELOG.md`. The pull's manifest under `research/data/raw/` is here by ruling F14.

## Starter prompt for the session that settles what the review found

> This session settles what the red team found for WS-18. It did not write the review. Follow research/RULES.md. Work in the existing worktree of branch research/ws-18-final-three. Its last commit should be the hand-over of the red-team session, with a clean working copy, and main should be at c975192. If not, stop and say so. Set RESEARCH_DATA_ROOT to the main folder's research/data.
> Read RULES.md, research/HANDOFF.md, WS-18's HANDOFF.md, the last entry of its LOG.md, research/reviews/ws_18_review.md whole, and the lines of research/findings/ws_18.md that the review names (its line numbers are the report's at e4b758e).
> Bring the owner the nine issues one at a time, the medium one first: what was found, the review's words that would settle it, and what else could be done, with the choice of leaving it as it is. Write each ruling in LOG.md word for word before any file is changed under it.
> Change the report only through findings_words.md and findings.py, test first, each test seen to fail: a change made by hand in the report fails its tests, and no figure is typed in the words. Run findings.py again and commit the words, the script, the tests and the report together.
> Run no entry again and call the harness for none. Register nothing. Change no definition, feature, run script, result file or registered word. The review and its files in research/reviews/ are not edited: where the review is wrong, say so in the log. Apply neither the false-discovery step nor ruling L5: both wait for the closing report. Suggest no new idea, variant or second look.
> What the review could not check stays open unless the owner asks for it: Hou, Xue and Zhang's table above all. Make no call to SEC, Alpaca or Finnhub.
> Write neutrally, with no names. If a test fails, stop and show it. Push nothing. Commit each step, read the hook's pass line and log its time. Bring WS-18's LOG.md and HANDOFF.md up to date, with what is left for the lead in place of a prompt. Then stop.
