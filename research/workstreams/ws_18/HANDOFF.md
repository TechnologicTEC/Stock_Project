# WS-18 hand-over: the final three

Written 28 Dec 2026, from 9:50pm NZ (from the clock). It replaces the one of 27 Dec.

## Where it stands: stopped before registration, by ruling F11

- **The check of the share counts was made and does not count.** It needs at least fifteen of the twenty values in each index held to a filing on disk. **One can be in the S&P 500 and three in the S&P 400.** All four are right; none is wrong.
- **69 reports are missing**: 38 for the S&P 500, 31 for the S&P 400, none for both. They are asked for by name in `research/requests/ws_18_share_count_reports.md`. Nothing is registered until they are read or a ruling is given.
- **Nothing is registered, built or run.** `registry/ws_18.yaml` does not exist and the program's count of tests is still 62. The measures from values (coverage, likeness) were not started. No return was read, no IC worked out, no call made.
- `main` at `c975192` is merged in (`3bbb1fe`), so the seventh build of the market caps, the new control table and the split list with stock dividends are here. Nothing is pushed.
- No definition, line or size rule was changed. The rulings F1 to F11 are in `LOG.md`, the design in `design.md`.

## The check

| | S&P 500 | S&P 400 |
|---|---|---|
| Held to a filing, right | 1 (LIN) | 3 (PR, and MDR twice) |
| Held, wrong | 0 | 0 |
| Not checked | 19 | 17 |
| Companies in the twenty | 8 | 6 |
| The values drawn | -0.88 to -0.99 | -0.89 to -0.99 |

- **All forty are companies whose share count nearly doubled in a year**, just inside the size rule. No company that bought shares back is among them, so the check says nothing of that side, whatever the reports show.
- The rule is the text of `share_counts.py`, committed at `95c93f0` before the draw. The draws: `results/share_counts_draw_<index>.json`. What each filing says: `share_counts_said.csv`. The outcome: `results/share_counts_check.json`.
- **Three things the rulings leave open were settled in that text, before the draw**, and can be struck:
  - a filing on disk is a document or its own data file. SEC's facts files are not: the counts are made from them. That is how the lab's earlier checks use the words;
  - a filing's count holds a value's end if it is of a day within 75 days of it;
  - a value is right where the filings' change is within a quarter of the value's own size.

## What comes next, in order

1. **The 69 reports, or a ruling.** The lead pulls; a workstream does not. If they come by `main`'s records, merge `main` here first.
2. **Judge the same forty.** Do not draw again. Fill in `share_counts_said.csv` from the reports (the two counts on one basis, the document, its words) and commit it. Rename `results/share_counts_check.json` to `_run1` and commit that. Then
   `python -m research.workstreams.ws_18.share_counts outcome`.
   - Under fifteen held in either index: stop again. More than five wrong in either: stop and show them (F9). Otherwise each error is a known limit, and the work goes on.
3. **The measures from values alone** (design, Section 8, item 3), by a rule committed first, on the tables now on `main`, named by their hashes. The pattern is `ws_02/candidate_values.py`.

   | Entry | The line | At or over it, with any row already seen, in either index |
   |---|---|---|
   | WS18-NSI, WS18-RDM | 0.50 (F10) | Stop before registration and show it |
   | WS18-OCFP | 0.80 (F6) | Dropped, not replaced, and WS18-ALL changed as Section 6 says. Under it with every row: goes ahead |

4. **Registration** in one commit, from the drafts of Section 6. The count of tests becomes 62 plus the entries registered.
5. **Then a session of its own builds the features, test first, and runs nothing.** After it: `enough_values` in both indexes, and the runs one at a time, the combination last.
6. A clear result for WS18-OCFP is always reported with its three rows beside it, and with the words that two of them already leaned the same way (F7). After these entries the search closes, whatever they show (F3).

## For the lead

- The request, above.
- `PROGRAM.md` Section 7 has no WS-18.
- The rulings on wrong cover counts reach the market caps and not the filed counts: a known limit of WS18-NSI.

## Starter prompt for the next session

> You are a workstream session: WS-18, the final three. Follow research/RULES.md. Work in the worktree of branch research/ws-18-final-three; its working copy should be clean. Start only when the 69 reports of research/requests/ws_18_share_count_reports.md are on disk, or a ruling stands in their place; if neither is so, stop and say so. Set RESEARCH_DATA_ROOT to the main folder's research/data.
> Merge main if it has moved. Read research/HANDOFF.md, then this workstream's HANDOFF.md, LOG.md and design.md whole. Then do steps 2 to 4 of "What comes next" in this hand-over, in their order, with their stops: judge the same forty share counts, make the measures from values alone, and register. Change no definition, no line and no size rule. Read no return and work out no IC.
> Then bring the records up to date, with a starter prompt for the session after, which builds the features test first and runs nothing. Stop there and push nothing.
