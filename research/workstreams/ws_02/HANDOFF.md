# WS-02 hand-over: quality and profitability

Written 25 Dec 2026, from 5:16pm NZ (from the clock), at the end of part 6, the corrections the review asked for. It replaces part 5's.

## Where it stands

- **The workstream's own work is done.** The findings report, `research/findings/ws_02.md`, is written, reviewed and corrected.
- **All eight entries are run and recorded, once each in both indexes, and all eight read "not shown".** None was run again, changed or added, and none is
  proposed because of a result. The program's count of tests is still 62.
- **The red team's review is in** (`research/reviews/ws_02_review.md`): the eight verdicts stand, and the process is clean. Of its ten issues eight are resolved here, one
  is the lead's (9) and one stands as a limit (10). `LOG.md`, part 6, lists each with where it was resolved.
- Nothing is pushed.

## What the report says

Two questions are kept apart.

- **What the tests could see.** With a true rank IC of 0.05, WS02-NOA, WS02-INVCH, WS02-PACC, WS02-ACCR and WS02-ALL would almost surely have been seen: each clears its bars 95% or more of the time. With a
  true rank IC of 0.03 that is so of none, and with 0.01 an entry clears its bars 0.9% to 17.4% of the time.
- **What the results leave possible**, in the S&P 500. "Outside" and "inside" are of the review's three intervals. Each entry by itself at 95% is the main reading.

| True rank IC | Each entry by itself, at 95% | All eight read at once |
|---|---|---|
| 0.05 | Outside for all 8 | Outside for 7; inside for WS02-CFOA |
| 0.03 | Outside for 6; at the edge for WS02-NOA; inside for WS02-CFOA | Outside for WS02-ACCR, WS02-DGPA and WS02-ALL; at the edge for WS02-PACC; inside for 4 |
| The size expected (0.01; 0.02 for WS02-ALL) | Inside for 5; at the edge for WS02-ACCR, WS02-DGPA and WS02-ALL | Inside for all 8 |

- **WS02-NOA** is "not shown": t +1.83, bars 1.98 and 2.25, an input to the FDR step of 0.1009. It meets every rule judged by a sign and fails the bars. Its mean, +0.0142, is at or above the size expected.
  Its validation sign in the S&P 400 is not as predicted.
- **Nothing is put on the watchlist now**, WS02-NOA included. That is settled once, at the end of the program, by one written rule put to every entry. The report gives what speaks for and against it.
- **WS02-DGPA's clause in the S&P 400 clears both bars at 5% on the side that was not predicted** (t -2.32). The report says so wherever its "yes" stands, and a dated note beside the entry in the registry now does too.
- WS02-GPA and WS02-DGPA have a value for about a third or fewer of the energy, telecom and media, and utility companies. Size is not what separates who has a value, but for a little in the S&P 400.
- Nothing changes in the screener or the bots. The site's own profitability factor is not one of these entries, and nothing here speaks for or against it.

## How the report is made

| File | What |
|---|---|
| `findings_words.md` | The words. No figure is typed in it: each is a place that names its path in a result file |
| `findings.py` | Fills the places and makes the tables. `python -m research.workstreams.ws_02.findings` |
| `tests/research/ws_02/test_findings.py` | Holds the report to the script, and each table to the result files by paths of its own |
| `results/power.json` | What each test could see. Its word "ruled out" is printed as "almost surely seen" |
| `research/reviews/ws_02/results/left_possible.json` | What each result leaves possible: the review's |
| `research/reviews/ws_02/results/values_again_*.json`, `compare_*.json` | Who has no value, and the second version's differences: the review's |
| `literature/ws-02-papers-reopened.md` | What each paper opened for a reason says |

To change the report, change the words or a note and run `findings.py` again: a change made by hand in the report fails its tests.

## For the lead

1. **The review's issue 9.** `features_match_*.json` and `enough_values_*.json` name their commit and not the tables they were made on, and the tables are not in git. A script that reads the lab's tables
   could write their hashes into its result.
2. **`clears_both_at_5_percent` in the S&P 400's clause is true for WS02-DGPA on the side that was not predicted.** The field is the size of the t alone. Whatever reads the reports for
   Phase 3 has to read `on_the_predicted_side` with it.
3. **The watchlist's one written rule** is not written yet. It is due before the end of the program, for every entry.
4. **The registry's words on WS02-CFOA are loose.** They call it "a part of quality minus junk". Asness, Frazzini and Pedersen's cash flow over assets has capital spending taken
   off, and this entry's has not. The report says so. The registry is not changed. The tier, B, does not rest on it.
5. **When the two notes in `literature/` move to `research/literature/`**, these change with them, and the report is made again: two paths in `TEXTS` (`findings.py`), one in `findings_words.md`, and `NOTES` in
   `tests/research/ws_02/test_findings.py`.
6. The hook took 408.80 s at `6b5dc20`, over its line of five minutes, with nothing of this session's beside it.
7. Still open from part 4: a result file in `research/reviews/ws_XX/results/` makes the hook run everything.
8. When the report is on `main`, WS-02 can join `CLOSED` in `research/lab/hook_set.py`.

## What comes next

1. The lead's check that the branch touches only its own paths, its line in `research/LOG.md` and the notes' move, then the pull request.
2. The FDR step is the lead's, across the program.

**Known limit.** The reasons for WS02-ACCR's decay and WS02-DGPA's source rest on abstracts and summaries: Green, Hand and Soliman (2011) and Akbas, Jiang and Koch (2017) were not opened. Of Lim and others (2024) the authors' draft was
read, and Oyeniyi's report (2018) as a search service gives it.

## Starter prompt for the next session

> You are the lead session that closes WS-02: quality and profitability. Follow research/RULES.md. Work in .claude/worktrees/ws-02-quality, on its branch, with RESEARCH_DATA_ROOT set to the main folder's
> research/data. Read RULES.md, research/HANDOFF.md with the last entry of research/LOG.md, and research/workstreams/ws_02/HANDOFF.md with the last entry of its LOG.md. Check that the branch touches only the paths
> PROGRAM.md Section 9 allows, and that each of the review's issues is resolved where its log says. Then do what "For the lead" lists that belongs to this branch: the notes' move and the line in research/LOG.md. Run no
> entry and register none. Write neutrally, with no names. Commit, give the push command with the pull request's title and description, and stop. No push.
