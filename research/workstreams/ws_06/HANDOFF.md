# WS-06 hand-over: price-based signals

Written 23 Dec 2026, from 11:37pm NZ (from the clock), after the red team's
issues were put right (`6f596ec`). It replaces the one before it.

## Where it stands

- **All 13 entries are done, each once in both indexes, and every one is "not
  shown".** None of the 26 reports is stamped. None is run again.
- **The red team's review found nothing that changes a verdict**
  (`research/reviews/ws_06_review.md`; 0 high, 4 medium, 8 low). Its issues 1 to
  10 are put right, or stated, in this workstream's own files. Issues 11 and 12
  ask nothing of this workstream.
- **The findings report, `research/findings/ws_06.md`, now says how little these
  tests could see**: at a true rank IC of 0.03 an entry clears its own bars 4% to
  36% of the time. So "not shown" is weak evidence against an idea.
- None is put forward for promotion or for the watchlist, and the report supports
  no change to the screener or the bots.
- GitHub's `main` was merged into the branch (`9e130bf`), with no conflict.
- No entry was run, no return was read, and no feature, result file or part of the
  review was changed. Nothing is pushed.

## What was put right, issue by issue

| Issue | Where |
|---|---|
| 1, power | "Risks" has the entries' own figures from the review's `power_check.json`; the bottom line and the production table say it too |
| 2, WS06-STEADY's rounding | A known limit, with its ceiling and what it touches; the alphabet is said of WS06-INDMOM alone; the counts of months with ties are given by the definition and as run |
| 3, WS06-MACD | The reason is gone: no paper read tests this rule |
| 4, four sentences | The papers opened, then each sentence reworded. No claim had to be taken out for want of a paper |
| 5, 8 and 9 | Dated comments in the registry, beside the entries. The file reads the same as before to the program |
| 6 | The missing differences from the papers, and the day between the signal and the hold, in "Risks" |
| 7 | WS06-REV1M's 0 of 99 months with ties, named as the review's count |
| 10 | One line under WS06-SEASON, marked as having no verdict |

`CANDIDATES.md` has a dated section of corrections too. No definition changed.

**One row of the review does not match its paper.** Issue 4 says that Da, Liu and
Schaumburg show, among the largest and most liquid stocks, only what is left after
news about cash flows. Table 3 of the 2011 staff report has the reversal inside
an industry there as well: 0.46% a month (t 3.40) among the largest 30%. The
findings report gives both figures. The review is not edited.

## How the report is made

- `python -m research.workstreams.ws_06.findings` writes it. It reads committed
  files only and runs nothing again.
- **To change a word, change `findings_words.md` and run the script.** The report
  itself is not edited by hand: a test compares the two to the letter.
- The words hold no figure. Each place names the exact path of its figure in its
  file. The script writes nothing if a figure is typed by hand, or if a sentence
  points to a row that has no verdict. A row with no verdict may stand in a line
  that says so ("unjudged" places; WS06-SEASON has the one).
- It reads the review's result files too, and
  `literature/ws-06-papers-reopened.md` for the papers opened after the review.
- `tests/research/ws_06/test_findings.py`, 126 tests, reads the report's tables
  back and holds each cell to its result file by paths of its own.
- **A commit of the words and the report alone gets the hook's short set, which
  does not hold these tests.** After such an edit they are run by hand.

## For the lead: things outside this workstream's paths

1. `research/literature/ws-06-additions.md`, line 48: the draft's MACD is the
   signal line, not divided by price (its Appendix A). The note reads as if it
   were the rule tested here.
2. `research/literature/ws-06-price.md`, line 189: -1.99% (t -12.55) is
   Jegadeesh's (1990) own figure as Hou, Xue and Zhang quote it. Their own run of
   that design gives -2.57% (t -9.22). Line 163: Novy-Marx and Velikov's industry
   momentum ranks on one month. Section 4 lacks Hou, Xue and Zhang's six-month
   hold of the 52-week high, 0.56% a month (t 2.01).
3. **The new note, `literature/ws-06-papers-reopened.md`, is the lead's to move to
   `research/literature/`.** Its path is in `findings.py` (`TEXTS`), once in
   `findings_words.md` and once in `CANDIDATES.md`. Change those, then run the
   script and its tests: until then the tests fail.
   **Done on 24 Dec 2026**: the note is `research/literature/ws-06-papers-reopened.md`,
   here and wherever this file and `LOG.md` name its old place.
4. The review's issue 11: three cells of report 02a are one off in the last digit
   (valuation 16% and 34%, growth 0.143), and "23%" is safer as "23% to 26%".
5. The `evaluate-factor` skill could say that a feature built from counts takes
   the difference of the counts first, and divides after (issue 2).
6. The review's files are in `research/reviews/`, which is on no workstream's list
   of paths. The branch holds them.
7. The review left one check undone, a sample of the data against a second source:
   ten industry codes against EDGAR is ten calls, and needs the owner's go.

The ten unclear places of the last hand-over are settled on `main`.

## What is in the folders

| File | What |
|---|---|
| `research/findings/ws_06.md` | The findings report |
| `findings.py`, `findings_words.md` | What writes it, and its words |
| `literature/ws-06-papers-reopened.md` | What the papers opened after the review say |
| `CANDIDATES.md` | The list, its definitions, the decisions on it, the tier check and the corrections |
| `candidate_shapes.py`, `results/candidate_shapes_*.json` | History, overlap and turnover of the ideas. No return |
| `features_match.py`, `results/features_match_*.json` | The 12 features beside the list's own script. No return |
| `rev1m_run.py`, `run_entry.py` | The run scripts. Not run again |
| `results/WS06-*` | Six files an entry |
| `research/lab/features/ws_06/` | One file a feature; `parts.py` is what several share |
| `tests/research/ws_06/` | The tests; `made_up.py` makes their closes |
| `research/registry/ws_06.yaml` | The 13 entries, with their results and the dated corrections |
| `research/reviews/ws_06_review.md`, `research/reviews/ws_06/` | The red team's, not this workstream's |

## What comes next

- The lead's check of the branch, its line in `research/LOG.md`, the note's move,
  and the pull request.
- The FDR step across the program. Each S&P 500 report holds its input,
  `fdr_input/p`: the smallest of the 13 is 0.2807 (SEASON, on the wrong side).
- No further WS-06 entry is registered or proposed. Any new one, or a changed
  definition, is a new idea and a decision of its own.
