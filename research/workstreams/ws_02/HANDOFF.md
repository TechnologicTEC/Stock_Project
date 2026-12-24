# WS-02 hand-over: quality and profitability

Written 25 Dec 2026, from 12:28pm NZ (from the clock), at the end of part 5, the findings report. It replaces part 4's.

## Where it stands

- **The findings report is written**: `research/findings/ws_02.md`, in the template of `PROGRAM.md` Section 8. It has everything that `FINDINGS_OWES.md` lists.
- **All eight entries are run and recorded, once each in both indexes, and all eight read "not shown".** None was run again, changed or added, and none is
  proposed because of a result. The program's count of tests is still 62.
- **No red team has read the report.** That is the next step.
- Nothing is pushed.

## What the report says

- **Ruled out**, by a line set before the figures were made (a chance of 95% or more, worked out two ways): a true rank IC of 0.05 for WS02-NOA, WS02-INVCH, WS02-PACC, WS02-ACCR and
  WS02-ALL, in these months and by these definitions.
- **Not ruled out**: 0.05 for WS02-GPA, WS02-CFOA and WS02-DGPA, and 0.03 for any of the eight. At a true rank IC of 0.01, the size expected of the seven, an entry clears its bars 0.9% to 17.4% of the time.
- WS02-NOA is "not shown": t +1.83, bars 1.98 and 2.25, an input to the FDR step of 0.1009. At a true rank IC of 0.02 it would have cleared 63.3% of the time.
- WS02-DGPA's clause in the S&P 400 clears both bars at 5% on the side that was **not** predicted (t -2.32). The report says so wherever its "yes" stands.
- Of 32 longer-hold rows 3 clear both bars, 1 on the predicted side; about 1.6 would by chance.
- WS02-ALL: three of its seven members are on the predicted side in each index, the same three. None is shown.
- Nothing changes in the screener or the bots. The site's own profitability factor is not one of these entries, and nothing here speaks for or against it.

## How the report is made

| File | What |
|---|---|
| `findings_words.md` | The words. No figure is typed in it: each is a place that names its path in a result file |
| `findings.py` | Fills the places and makes the tables. `python -m research.workstreams.ws_02.findings` |
| `tests/research/ws_02/test_findings.py` | Holds the report to the script, and each table to the result files by paths of its own |
| `power.py`, `results/power.json` | Each entry's own power, by WS-06's review's own code. Committed (`37d267c`) before it was run |
| `tag_share.py`, `results/tag_share_*.json` | Which tags WS02-NOA's short-term investments came from. Committed (`f1d72e4`) before it was run |
| `literature/ws-02-papers-reopened.md` | What each paper opened for a reason says |

To change the report, change the words or a note and run `findings.py` again: a change made by hand in the report fails its tests.

## For the lead

1. **The registry's words on WS02-CFOA are loose.** They call it "a part of quality minus junk". Opened for the report, Asness, Frazzini and Pedersen's cash flow over assets has capital spending taken
   off, and this entry's has not. The report says so. The registry is not changed. The tier, B, does not rest on it.
2. **`clears_both_at_5_percent` in the S&P 400's clause is true for WS02-DGPA on the side that was not predicted.** The field is the size of the t alone. Whatever reads the reports for
   Phase 3 has to read `on_the_predicted_side` with it.
3. **When the two notes in `literature/` move to `research/literature/`**, two paths in `TEXTS` (`findings.py`) and one in `findings_words.md` change with them, and the report is made again.
4. The hook took 682 s at `f1d72e4`, over its line, with another session at work on the PC. The other full run before this hand-over's took 283 s.
5. Still open from part 4: a result file in `research/reviews/ws_XX/results/` makes the hook run everything.
6. When the report is on `main`, WS-02 can join `CLOSED` in `research/lab/hook_set.py`.

## What comes next

1. The red team's review, by another session (`PROGRAM.md` Section 11.3): `research/reviews/ws_02_review.md`, and `research/reviews/ws_02/` for its scripts.
2. What it asks to be put right, in this branch.
3. The lead's check, its line in `research/LOG.md` and the notes' move, then the pull request.
4. The FDR step is the lead's, across the program.

**What a reviewer should look at hard**
- The word "ruled out", and the 95% it stands on (`power.py`, "THE WORDS").
- The reasons given for WS02-GPA, WS02-PACC, WS02-ACCR and WS02-DGPA. Of Green, Hand and Soliman (2011) and Akbas, Jiang and Koch (2017) only the abstract was read, of Lim and others (2024) the abstract and
  introduction, and Oyeniyi's tables (2018) were read as a search service gives them.
- Whether WS02-NOA is told as plainly as it should be.

## Starter prompt for the next session

> You are the red team for WS-02: quality and profitability. Follow research/RULES.md and PROGRAM.md Section 11.3. You did not produce the work. Work in .claude/worktrees/ws-02-quality, on its branch, with
> RESEARCH_DATA_ROOT set to the main folder's research/data. Read RULES.md, WS-02's section of research/HANDOFF.md, research/workstreams/ws_02/HANDOFF.md with the last entry of LOG.md, then
> research/findings/ws_02.md with the code and registry behind it. Run no entry again and register none. Reproduce the key figures from the reports and the committed code. Write
> research/reviews/ws_02_review.md, each issue with its severity and what would resolve it. Fix nothing. Write neutrally, with no names. Commit and stop. No push.
