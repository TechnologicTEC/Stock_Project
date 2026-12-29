# WS-18 hand-over: closed; none of the three entries is shown, and the review's nine issues are settled

Written 30 Dec 2026, from 9:10am NZ (from the clock), by the lead. It replaces the one of 8:24am that day.

## Where it stands

- **WS-18 is closed.** WS18-RDM, WS18-OCFP and WS18-ALL each ran once in each index, and all three read "not shown". Each result is in `research/registry/ws_18.yaml` in its two reports' own words. No report is stamped.
- **The review's nine issues are settled**, one medium and eight low. `LOG.md`, 30 Dec 2026, has where each one is. No verdict and no figure changed.
- **No entry is run again, varied or added.** By ruling F3 the search closed with these three.
- The rulings F1 to F23 are in `LOG.md`, word for word.
- The program's count of tests is 65: 41 of WS-00's, 13 of WS-06's, 8 of WS-02's and these 3.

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

- **WS18-RDM's verdict turns on the noise bar alone, and the bar is solid.** Another draw of the noise could not have changed it, short of a chance under 1 in 1,000 (the review, part 2). By Section 7 of the design, written before any run, it is treated as any other "not shown": no second look, no other window, no other universe, no sector version.
- **What the months could and could not have seen.** With a true rank IC of 0.01, 0.02 or 0.03 each entry would mostly have been missed: at 0.03 the chance of clearing the bars is 34.8% (WS18-RDM), 27.2% (WS18-OCFP) and 8.8% (WS18-ALL). At 0.05 none would almost surely have been seen (`results/power.json`).
- **What the results leave possible.** 0.01, 0.02 and 0.03 are inside for all three, in both indexes (`results/left_possible.json`). So "not shown" is a weak word here, and is not proof that a signal is worth nothing.
- **Nothing changes in the screener or the bots.** Nothing in it speaks for or against the site's own valuation factor.

## What the review could not check, and what is closed since

- **Closed**: Hou, Xue and Zhang's table. Both rows were read in the published pages, and every figure quoted anywhere is right (`paper_rows.csv`, `LOG.md`).
- **Still not checked**: the two source papers beyond what the design read; WS18-ALL's top and bottom fifths, which the report says were not counted; and what the review lists under "What could not be checked" besides.

## How the report and the review are made

| File | What |
|---|---|
| `findings_words.md` | The report's words. No figure is typed in it: each is a place that names its path in a result file |
| `findings.py` | Fills the places and makes the tables. `python -m research.workstreams.ws_18.findings` |
| `paper_rows.csv` | Hou, Xue and Zhang's two rows, as read on 30 Dec 2026. `tests/research/ws_18/test_paper_rows.py` holds every place that quotes them |
| `tests/research/ws_18/test_findings.py` | 129 tests. Holds the report to the script, and its tables and sentences to the result files by paths of its own |
| `power.py`, `results/power.json` | What each test could see, by WS-02's method |
| `left_possible.py`, `results/left_possible.json` | What each result leaves possible, by the method of WS-02's review |
| `research/reviews/ws_18_review.md` | The red team's review. Not edited: its words for issue 2 were right for the two tier A entries and not for WS18-ALL, and `LOG.md` has the ones that took their place |
| `research/reviews/ws_18/` | The scripts and results of the check before the runs and of the red team |

- To change the report, change the words and run `findings.py` again: a change made by hand in the report fails its tests. The line numbers the review gives are those of the report at `e4b758e`.
- **The red team's `numbers_again.py` reads the report as it stood at `d231db9`.** It looks for the sector-neutral table, since struck, and for sentences since reworded, so it would stop on the report as it is now. It is a record of its day.
- The second version's values are in the data folder's `scratch/ws_18_review/`, two files that git does not hold, each held to a hash in its committed result.
- **How long a run took**: 7 min 24 s, 8 min 32 s and 8 min 44 s in the S&P 500, 5 min 32 s, 6 min 48 s and 6 min 15 s in the S&P 400 (`LOG.md`).

## What comes next

Nothing in this workstream. The closing report applies the false-discovery step, over 65 tests, and ruling L5 with ruling L7, once each. What it has to do, and the three points this workstream left for the lead (Salesforce's date, FFIN's fault, the helper's KeyError), are in `research/HANDOFF.md`.
