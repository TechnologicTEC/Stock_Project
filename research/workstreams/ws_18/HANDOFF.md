# WS-18 hand-over: the findings report is written, and all three entries are "not shown"; the red team is next

Written 30 Dec 2026, from 7:29am NZ (from the clock), by the session that wrote the report. It replaces the one of 29 Dec 2026, 9:36pm.

## Where it stands

- **The findings report is written**: `research/findings/ws_18.md`, at `e4b758e`. No red team has read it.
- **WS18-RDM, WS18-OCFP and WS18-ALL each ran once in each index, and all three read "not shown".** Each result is in `research/registry/ws_18.yaml` in its two reports' own words. No report is stamped.
- **No entry is run again, varied or added.** By ruling F3 the search closes with these three, whatever they show.
- The rulings F1 to F21 are in `LOG.md`, word for word.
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

## What the report says

- **What the months could and could not have seen.** With a true rank IC of 0.01, 0.02 or 0.03 each entry would mostly have been missed: at 0.03 the chance of clearing the bars is 34.8% (WS18-RDM), 27.2% (WS18-OCFP) and 8.8% (WS18-ALL). At 0.05 none would almost surely have been seen (`results/power.json`).
- **What the results leave possible.** 0.01, 0.02 and 0.03 are inside for all three, in both indexes (`results/left_possible.json`). So "not shown" is a weak word here, and is not proof that a signal is worth nothing.
- **WS18-RDM passed Student's bar and not the noise bar in the S&P 500, and was near zero in the S&P 400.** By Section 7 of the design, written before any run, it is treated as any other "not shown": no second look, no other window, no other universe, no sector version. Its sector-neutral row is given as a figure with no verdict.
- **Nothing changes in the screener or the bots.** Nothing in it speaks for or against the site's own valuation factor.

## What waits for the closing report

Neither is applied in the report, and it does not say how either would come out for an entry.

1. The false-discovery step, over 65 tests (ruling F20). Each entry's input is in its S&P 500 report and copied into the report's table of rules.
2. Ruling L5, the watchlist's one rule, applied once to the entries of WS-06, WS-02 and WS-18 together (`research/LOG.md`, 28 Dec 2026).

## How the report is made

| File | What |
|---|---|
| `findings_words.md` | The words. No figure is typed in it: each is a place that names its path in a result file |
| `findings.py` | Fills the places and makes the tables. `python -m research.workstreams.ws_18.findings` |
| `tests/research/ws_18/test_findings.py` | 120 tests. Holds the report to the script, and its tables and sentences to the result files by paths of its own |
| `power.py`, `results/power.json` | What each test could see, by WS-02's method |
| `left_possible.py`, `results/left_possible.json` | What each result leaves possible, by the method of WS-02's review |

To change the report, change the words and run `findings.py` again: a change made by hand in the report fails its tests.

## What comes next, in order

1. The red team, in a session of its own, by the prompt below: `research/reviews/ws_18_review.md`.
2. What it finds is settled, in another session.
3. The lead's check, its last commit, the push and the pull request (`RULES.md`, "Who pushes").

## For the lead

- **At the merge** (F21): `research/HANDOFF.md` still says 62 tests, and it is 65; `PROGRAM.md` Section 7 has no WS-18.
- **When the report is on `main`**, WS-18 can join `CLOSED` in `research/lab/hook_set.py`. Its tests and scripts read files of WS-02's, WS-06's, `ws-00`'s and `phase_2`'s, so it needs a line in `READS_TOO`.
- **The runs took longer than the "about six and a half minutes" on file**: 7 min 24 s, 8 min 32 s and 8 min 44 s in the S&P 500, 5 min 32 s, 6 min 48 s and 6 min 15 s in the S&P 400 (`LOG.md`).
- **The files of the review before the runs** are in `research/reviews/ws_18/`, with 78 tests in `tests/research/ws_18/test_review_*.py`. The second version's values are in the data folder's `scratch/ws_18_review/`, two files that git does not hold, each held to a hash in its committed result.
- **The date of Salesforce's report.** The lab's table of filed figures was made on 24 Dec 2026 and the older filing lists were fetched on 25 Dec. They give Salesforce's report filed on 1 June 2020 (0001108524-22-000007) an acceptance day of 24 February 2022, so a table made again today would date its figures 20 months later. The days check shows that the table in use carries no such date for any figure behind a value of these entries.
- **FFIN's fault** (ruling F19): a later split already in a report's count and put in again by the lab. A known limit of the filed share counts. Neither entry here reads one.
- **The filed-figures helper stops with a KeyError in one odd month** (`research/lab/features/filed.py`, in `_with_the_year_before`): one where no name has a figure a year before and some figure had been filed again. No month of either index is like that.
- The branch started from `lead/next-workstream`, so it carries that branch's files: `research/plans/next-workstream*.md`, `next_workstream_*` in `research/workstreams/phase_2/` with their results, one test file, and its lines in `research/LOG.md` and `CHANGELOG.md`. The pull's manifest under `research/data/raw/` is here by ruling F14.

## Starter prompt for the red team

> This session is the red team for WS-18. It did not write the findings report, build the features or make the runs. Its work is to try to break the results and the wording, and to report. It fixes nothing. Follow research/RULES.md. Work in the existing worktree of branch research/ws-18-final-three. Its last commit should be the hand-over of the session that wrote the report, with a clean working copy, and main should be at c975192. If not, stop and say so. Set RESEARCH_DATA_ROOT to the main folder's research/data.
> Read RULES.md, research/HANDOFF.md, WS-18's HANDOFF.md, the last two entries of its LOG.md, the three entries of research/registry/ws_18.yaml, Sections 5 to 7, 9 and 12 of its design, research/reviews/ws_18/before_the_runs.md, PROGRAM.md Sections 3, 4, 6 and 11.3, and research/findings/ws_18.md. WS-02's review, research/reviews/ws_02_review.md, is the worked example.
> Run no entry again and call the harness for none: the lab refuses a second run, and a run again needs the lead's recorded word. Register nothing. Apply neither the false-discovery step nor ruling L5: both wait for the closing report. Suggest no new idea, variant or second look.
> The results. Make the key numbers again from the committed reports and the saved noise values, with code of its own that does not import the report's: each mean, t, both bars and verdict; the rows judged by their sign; the S&P 400's clauses; the chances and the intervals; the count of WS18-ALL's name-months that rest on both entries; and WS18-RDM's share by sector. Look hardest at WS18-RDM, whose verdict turns on the noise bar alone: whether that bar comes back from the saved values, and whether another draw of the noise could have changed the verdict. Check the order of the commits: registration, features, runs, results. Check the days, the lockbox and the engine pin in each run's record.
> The wording. For each sentence of the report, is it held by its evidence, and does it say more or less than that? Is WS18-RDM told plainly and even-handedly, with no row without a verdict used as evidence? Is what the months could see kept apart from what the results leave possible? Does anything hint at how the closing report's two steps would come out? Is anything the hand-over of 29 Dec 2026 listed as owed left out (git show 57ae891:research/workstreams/ws_18/HANDOFF.md)? Are the reasons given for a failure one-sided against the papers? The method of the two files on size was committed after the runs, by the session that wrote the report: say what rests on that.
> The papers. Two of the five have no record beside them. Look the five up in public indexes only. Make no call to SEC, Alpaca or Finnhub: SEC's facts on disk are the second source for any figure.
> A rule or a sample is committed before what it judges is read, and code is written test first. Write research/reviews/ws_18_review.md, with each issue, its severity (high, medium or low, as WS-02's review uses them), where it is, and what would resolve it, and say what could not be checked. Scripts and results go in research/reviews/ws_18/, tests in tests/research/ws_18/. Change nothing else but WS-18's LOG.md and HANDOFF.md, which are brought up to date with a starter prompt for the session that settles what was found.
> Write neutrally, with no names. If a test fails, stop and show it. Push nothing. Commit each step, read the hook's pass line and log its time. Then stop.
