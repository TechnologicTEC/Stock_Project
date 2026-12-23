# WS-06 log

## 2026-12-23 · Part 1: the list of proposed tests (10:51am to 11:09am NZ, from the clock)

**Checked first**
- The worktree was made from `main` at `6ca46dd`, the same commit as GitHub's,
  and was clean.
- `python -m pytest tests/research -q -n 4`: 2,426 passed, 3 skipped, in 5
  minutes 56 seconds.
- The lab reads its data: 50,953 member months in the S&P 500 and 40,400 in
  the S&P 400, over 101 months. Six S&P 500 names have no price file, the six
  the lead's hand-over names.

**Done**
- `c2ce773` the script that measures what each idea needs and how alike the
  ideas are, with its rule for leaving one off, before it was run. The hook:
  2,439 passed, 3 skipped, 3 minutes 24 seconds.
- Its run on both indexes, the list, the notes on papers, the hand-over: the
  commit that holds this line.

**Found**
- The golden cross and the 21/200-day distance rank the stocks 0.95 alike in
  the S&P 500: the second is left off, by the rule. RSI and the Bollinger band
  are 0.88 alike, under the rule's 0.90: both stay.

**No return was read, no data source was called, and nothing is registered.**

**Waiting on the owner**
- His word on the list, and on WS06-REV1M as the first entry.

## 2026-12-23 · Part 2: WS06-REV1M, one-month reversal, on both indexes: not shown (11:20am to 11:52am NZ, from the clock)

**Decided by the owner**
- The 13 as `CANDIDATES.md` defines them, all run whatever the first ones show;
  WS06-REV1M first, tier A. His other rulings are at the top of that file.

**Done**, by the `evaluate-factor` skill, each committed before the next
- `ba74e11` the entry, before any result. The hook: 2,439 passed, 3 skipped.
- `be77f46` the feature, its 11 tests (his three cases among them: a split
  inside the month, a newest close that is too old, a name that joined the
  index that month) and its run script. The tests failed on an empty stub
  first. 2,450 passed, 3 skipped.
- `2a5f91f` the S&P 500's run, from `be77f46`: about 6 and a half minutes.
- `f551a0c` the S&P 400's run, from `2a5f91f`: about 5 and a half minutes.
- The commit that holds this line: the result in the entry, the hand-over.

**The result, in the reports' words**
- S&P 500: "not shown". Mean rank IC +0.0152, t 0.85, 99 months; bars 1.98 and
  2.26. The predicted sign: discovery yes, validation no. The incremental IC in
  the predicted direction: yes.
- S&P 400: "on the predicted side: yes". Mean rank IC +0.0052.
- Neither is stamped. Both ran on the pinned engine, from a clean copy.
- It does not meet Section 6.4's rules for promotion.

**Checked before the run, on closes only**: on four S&P 500 months the feature
gives exactly what the definition the list was committed with gives (500 values
in March 2016 and in September 2020; none in January and February 2016), and
Apple's split of 31 August 2020 is not read as a fall.

**Went wrong**
- One new test first failed on its own made-up data: a ruling with no event in
  the price file. The lab refused it, rightly. The made-up file was mended.

**Waiting on the owner**
- His reading of both reports, and the lead's rulings on the 18 places in
  `HANDOFF.md`.

## 2026-12-23 · Part 3: the tiers checked against Chen and Zimmermann's list (written 5:52pm NZ, from the clock)

**Done**
- `main` merged into the branch, a fast-forward to `0c3a9e2`: the rulings on the
  18 places are in it.
- The paths to the notes on papers put right in `CANDIDATES.md` and
  `HANDOFF.md`: `research/literature/ws-06-additions.md`.
- The six entries still called tier A checked against the list's own table,
  release v2.1.0: `CANDIDATES.md`, "The tier check". The table was read from its
  public page and not saved.

**Found**
- LOWVOL, SEASON, HIGH52 and INDMOM are on it as clear or likely. REVIND is not
  on it. LOWIVOL is on it under its own name, IdioVolCAPM, rated "indirect".
- The first look was wrong on LOWVOL: the 2021 paper has not got the name
  RealizedVol, the table has.

**Nothing is registered, built or run. No return was read.**

**Waiting on the owner**
- His ruling on the tiers of REVIND and LOWIVOL, and which entries are
  registered as a batch.

## 2026-12-23 · Part 4: the other 12 entries, all run in both indexes: none is shown (6:02pm to 8:51pm NZ, from git and the clock)

**Project decisions**
- All 12 registered together, definitions unchanged. Tier A: LOWVOL, SEASON,
  HIGH52, INDMOM. Tier B: REVIND, LOWIVOL, GOLDEN, RSI, MACD, BOLL, STEADY,
  RESMOM. No paper read gives a reason for one index, so each tier B entry says
  "none".
- No findings report yet.

**Done**
- `77cfa86` the 12 entries. The hook: 2,559 passed, 3 skipped.
- `d266a4d` the features, their tests, the run script and the comparison with
  its rule. The hook: 2,691 passed, 3 skipped.
- `41fadc0` the comparison, on closes only: every feature gives the values of
  `candidate_shapes.py` for every member month of both indexes, to the last
  digit.
- The 24 runs, from 6:20pm to 8:48pm, one at a time in the list's order, each
  one's files committed before the next. Each took between 4 and 6 and a half
  minutes. The results are recorded up to `8d24883`.

**Found**
- All 12 read "not shown" in the S&P 500. In the S&P 400, SEASON and GOLDEN are
  not on the predicted side; the others are; no tier B entry clears both bars at
  5%. The table of all 13 is in `HANDOFF.md`.
- Nothing is stamped, and no run stopped.

**Went wrong**
- One command was typed as a shell here-document, by reflex, while papers were
  being looked up. The guard refused it and nothing ran.
- INDMOM's two runs printed a numpy warning. It comes from sectors that are one
  industry, where there is nothing to rank; those by-sector rows are blank and
  the headline is not touched.

**Open**
- When the findings report is written, and the seven new places in `HANDOFF.md`.

## 2026-12-23 · Part 5: the findings report (to 9:32pm NZ, from the clock)

**Done**
- `9c7581e` `research/findings/ws_06.md`, the script that writes it, its words and
  its tests. The hook: 2,797 passed, 3 skipped, in 4 minutes 32 seconds.
- The 17 papers it cites looked up: 16 verified by an index; Barroso and Wang
  (2021), a working paper in no index, opened itself.
- The hand-over and this entry: the commit that holds this line.

**Found**
- 4 of the 52 judged rows at 63 and 126 trading days clear both bars at 5%, 3 of
  them on the wrong side. The last hand-over did not say so. They are in the
  report, with nothing concluded from them. No entry was run again and none is
  proposed.
- No paper read supports a reason why SEASON, REVIND, INDMOM, GOLDEN, RSI, BOLL
  or RESMOM is not shown. The report says so for each and offers none.

**Went wrong**
- The first version printed blanks for the three-year blocks of the entries that
  start in 2017: the script asked for block names those reports do not have, and
  the test hid it the same way. Found on reading the report through. The blocks
  now carry each report's own names, a missing figure is an error in the script,
  and a test fails on any blank.
- One command was typed as a shell here-string, by reflex. The guard refused it
  and nothing ran.

**Open**
- The lead's check of the branch, the FDR step, and the three new places in
  `HANDOFF.md` (8 to 10).

## 2026-12-23 · Part 6: the red team's issues put right (11:23pm to 11:37pm NZ, from git and the clock)

**Done**
- `9e130bf` GitHub's `main` merged into the branch, with no conflict.
- `6f596ec` the review's issues 1 to 10, through the words file and the script:
  the entries' own power in place of the estimate made before the runs,
  WS06-STEADY's rounding as a known limit, the reason for WS06-MACD taken out,
  four sentences reworded to their papers, the missing differences, and one line
  of figures with no verdict under WS06-SEASON. Dated corrections beside the
  entries in the registry, as comments: read by the program, the file is the same
  as before. The hook: 2,846 passed, 3 skipped, in 4 minutes 7 seconds.
- The tests came first: 20 of the report's 126 failed before the words were
  changed.
- The hand-over and this entry: the commit that holds this line.

**Found**
- Six papers were opened and searched for the passages used, a seventh was read in
  abstract, and the passages of two more were read as a search service gives them. What each says is in `literature/ws-06-papers-reopened.md`.
- **One row of the review does not match its paper.** Da, Liu and Schaumburg's
  Table 3 has the reversal inside an industry among the largest 30% of their
  stocks, 0.46% a month (t 3.40), and not only what is left after news about cash
  flows. The report gives both. The review is not edited.
- A line of the literature report gives Jegadeesh's own figure as Hou, Xue and
  Zhang's. It is on the hand-over's list for the lead.

**No entry was run, no return was read, and no feature, result file or part of
the review was changed.**

**Went wrong**
- One command held a shell here-string, by reflex. The guard refused it and nothing
  ran.

**Open**
- The lead's check of the branch, the FDR step, and the hand-over's list for the
  lead.

**Added by the lead, 24 Dec 2026.** The check and the list are done. The FDR step
waits until the program's entries are all in. The note
`literature/ws-06-papers-reopened.md`, named above by its old place, is
`research/literature/ws-06-papers-reopened.md`.
