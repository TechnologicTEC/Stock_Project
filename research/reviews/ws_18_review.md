# WS-18: The final three — red-team review

Written 30 Dec 2026, the last check finishing at 8:21am NZ (from the clock). By a red-team session that did not write
the findings report, build the features or make the runs (the starter prompt in the workstream's hand-over of 30 Dec
2026, with seven points the owner added). Reviewed: `research/findings/ws_18.md`, `research/registry/ws_18.yaml`,
`research/workstreams/ws_18/` and the check before the runs (`research/reviews/ws_18/before_the_runs.md`), on branch
`research/ws-18-final-three` at `d231db9`.

No entry was run and the harness was not called. No return was computed or read: every check is made on the figures
the six committed reports saved, on the noise t values saved beside them, on git, or on the papers' public records.
Nothing of the workstream's was changed and nothing was registered. Neither the false-discovery step nor ruling L5 was
applied. No idea, variant or second look is proposed. No call was made to SEC, Alpaca or Finnhub.

**Nothing found changes a verdict: all three entries stay "not shown".**

**The branch can go to `main` once the one medium issue is settled. There is no high issue.**

## Bottom line

- **The three verdicts stand.** Every headline mean, t, Student's bar, noise bar, split sign, clause and longer-hold
  row comes back from the saved months and the saved noise values, with code that shares nothing with the report's.
  Of 676 figures held, 675 come back, and the one that does not is a rounding of saved values (part 1).
- **WS18-RDM's "not shown" rests on the noise bar alone, and that bar is solid.** It comes back as 2.40. Each of the
  five sets of 4,000 noise features that the run saved gives a bar between 2.34 and 2.42, all above its t of 2.19.
  Another draw of the noise could not have changed the verdict, short of a chance under 1 in 1,000 (part 2).
- **The process is clean in git.** Registered, then built, then checked, then run once each in order, on the pinned
  engine, from a clean working copy, with nothing changed after a result. No day from June 2024 on is in any report
  (part 3).
- **Two figures with no verdict stand where they read as evidence against WS18-RDM** (issue 1, medium): the size of
  its S&P 400 figure ("near zero"), and a table of its sector-neutral row with a t, given for this entry alone.
- **The five papers exist and are the ones named.** The two with no record beside them have one. One thing could not
  be checked: Hou, Xue and Zhang's table, which five sentences of the report and the registry quote (part 6).

Issues: 0 high, 1 medium, 8 low.

## How severity is used here

As WS-02's review uses the words, with the owner's fourth point.

- **High**: could change a verdict or the recommendation for production.
- **Medium**: a figure or a sentence says more or less than its evidence, and a reader could conclude something else
  because of it.
- **Low**: nothing a reader concludes changes. All of them are in one table.

Each issue says what it touches: a verdict, a figure, the meaning of a sentence, or the wording alone.

## The issues

### 1. Medium: two figures with no verdict stand where they read as evidence against WS18-RDM

**Touches**: the meaning of a sentence. No verdict and no figure: every figure quoted is right.

**The rule.** `PROGRAM.md` Section 6.4: the S&P 400's headline "is judged by its sign. Its bars are shown, and no
verdict is taken from them", and of every sector-neutral row, "A figure with no verdict is not cited as evidence for
or against a feature, in a findings report or anywhere else." The report says the same of itself, line 25: the
sector-neutral figures and "the S&P 400's mean IC beyond its sign are figures with no verdict. No conclusion here
rests on them."

**(a) The size of the S&P 400's figure.** Findings, line 9 (the bottom line) and line 165, and the workstream's
hand-over as it stood at `d231db9`, line 31: "It was near zero in the S&P 400 (+0.0042)." The figure is right, and so is its t of 0.28. But
"near zero" is its size, and it is put straight after the one bar WS18-RDM passed, where it reads as a second reason
against the entry. The bottom line gives that and leaves out the three rows that are judged and went its way
(discovery, validation and the incremental row, all as predicted). Had the S&P 400 come out large, "it was also
strong in the S&P 400" would have broken the same rule. What these months leave possible in the S&P 400 is already in
its right place, the table of intervals.

**(b) The table of its sector-neutral row.** Findings, lines 170 to 175. The row's mean is already in the two tables
where every entry has one. This table adds its t (+0.84 and +0.07) for WS18-RDM alone, chosen after its result was
seen, under a sentence that says why the row matters for this entry. "Nothing is concluded from it" is written there,
and a reader will still conclude that the result is mostly a difference between sectors. Section 7 of the design,
written before any run, gives a close result "no sector version". The workstream's log put this table forward "to be
struck if wrong".

**What would settle it, in exact words.**

- Line 9, in place of "It was near zero in the S&P 400 (+0.0042).": "In the S&P 400 its headline is on the predicted
  side (+0.0042), which is all its clause asks."
- Line 165, in place of the whole bullet: "**In the S&P 400 its headline is on the predicted side**: +0.0042. That is
  all its clause asks, and the size of that figure has no verdict."
- The hand-over: the one written by this session says "and is on the predicted side in the S&P 400 (+0.0042)" in
  place of "and was near zero in the S&P 400". Nothing more is needed there.
- Lines 170 to 175: strike the paragraph and the table. Keep its one count, as a last sentence of the bullet "It
  speaks only for companies that file research spending" (line 168): "The lab's sectors for technology, health care
  and industry hold 83.4% of its values in the S&P 500 and 85.8% in the S&P 400."

### The low issues

None changes what a reader concludes.

| # | Where | What was found | Touches | Exact words that would settle it |
|---|---|---|---|---|
| 2 | Findings, line 51 | "WS18-RDM has all three signs as predicted in the S&P 500, and 3 of the 3 are on the predicted side in the S&P 400." The second half is of the three entries' headlines. Read after the first half it says that WS18-RDM's three signs hold in the S&P 400, and its incremental row there is -0.0003 (line 136) | The meaning of a sentence | "WS18-RDM has all three signs as predicted in the S&P 500. In the S&P 400 the headline of each of the 3 entries is on the predicted side, which is all Section 6.4 asks of that index." |
| 3 | Findings, line 68 | "as each entry's test plan said before any run". The test plans of WS18-RDM and WS18-OCFP say it. WS18-ALL's says nothing of its chances | The meaning of a sentence | "as the test plans of WS18-RDM and WS18-OCFP said before any run. Of WS18-ALL the design said, in its Section 6, that at 0.015 it clears its bars 1% to 3.5% of the time." |
| 4 | Findings, line 14 | "registered in one commit before any of them was built or run". True of the feature files (`5186965`, then `a5efc8a`). The values of the two had been made before that by `values_only.py` (`6b0fa5a`), with no return read, as rulings F6, F10 and F17 ask. The sentence does not say so | Wording alone | Add: "The values of the two had been made once before registration, with no return read, to measure how alike they are to rows already seen and whether they give enough values (rulings F6, F10 and F17)." |
| 5 | Findings, line 8 | "With a true rank IC of 0.01, the size expected for each of the two signals, an entry clears its bars 0.5% to 4.8% of the time". The 0.5% is the combination's, whose expected size was 0.015 | Wording alone | "With a true rank IC of 0.01, the size expected for each of the two signals, they clear their bars 4.4% and 4.8% of the time, and the combination 0.5%." |
| 6 | Findings, line 164 | "Of those, 7.5% have a t as large as this entry's". "Those" can be read as the 5% of the sentence before. It is 7.5% of the 4,000. The p of 0.0738 in the rules table is the same share among all 20,000, and nothing says why the two differ | Wording alone | "Of the 4,000, 7.5% have a t as large as this entry's, on either side (7.4% of all 20,000 that the run made, which is the last column of the rules table)." |
| 7 | Findings, line 353, the second known limit | The check before the runs gives three counts for the other reading: 36 and 6 values of WS18-OCFP, none of WS18-RDM, "and through the ranks 1,050 and 2 of WS18-ALL". The report leaves the last out | A figure left out | Add after "and none of WS18-RDM": "Through the ranks it would change 1,050 values of WS18-ALL in the S&P 500 and 2 in the S&P 400." |
| 8 | Findings, lines 177 and 225 | The reasons quote Hou, Xue and Zhang's size-weighted figures. The row the design quotes for research spending holds more on both sides: 1.56 (t 6.43) with every company counted equally, and a size-weighted slope of 0.11 (t 0.69) in the first paper's years. The list's own evidence for both signals is an equal-weighted sort (read at the list, part 6). Neither side is favoured by what is left out | The meaning of a sentence | Add to line 177: "The same row has more on both sides: 1.56 (t 6.43) with every company counted equally, and in the first paper's years a size-weighted slope of 0.11 (t 0.69). The list's own evidence for both signals is an equal-weighted sort." |
| 9 | Findings, line 419 | "No red team has read this report yet." Out of date once this review is settled | Wording alone | "A red team has read this report: `research/reviews/ws_18_review.md`. What it found is settled where the workstream's log says." |

## What was checked and found right

### Part 1. The numbers

Made again from the saved months and the saved noise t values (`research/reviews/ws_18/numbers_again.py`, its rules
committed at `ece7827` before it was run; result `results/numbers_again.json`). It imports nothing of the
workstream's, of WS-02's or of an earlier review's. **676 figures were held to the report files, the two files on size
and the findings report as printed. 675 come back.**

| What | Held to | Result |
|---|---|---|
| Each headline's months, mean, spread and t, 6 reports | the report file, to 1e-9 | all come back |
| Student's bar at 5% (1.98422) and at 0.5% (2.87131), on 99 | the report file, to 1e-9 | all come back |
| 42 noise bars, 7 a report: the headline at 5% and at 0.5%, the two splits, the incremental row, 63 and 126 trading days | the report file, to 0.0001 | all come back |
| The digest of each file of noise t values, and its seed | the report file and the registry | all 6 equal; the seeds are the registered ones |
| The split signs and means, cut here by each month's date; the incremental row | the report file | all come back |
| 12 longer-hold rows: t, both bars, whether it clears both | the report file, and the printed rows by eye | all come back; 0 of 12 clear both |
| The three verdicts, from the registry's tier, sign and seed | the report file and the registry's words | all "not shown"; each recorded result is written again word for word |
| The S&P 400's clauses | the report file | on the predicted side for all three; WS18-ALL does not clear both bars at 5% |
| The false-discovery step's input, made again and not applied | the report file and the printed table | 0.0738, 0.9887 and 0.6643 come back |
| The chances, 16 cells two ways, with the mean that reaches the bar and the true IC for 80% | `power.json` and the printed tables | below |
| The intervals, 12 rows three ways, and 60 words | `left_possible.json` and the printed tables | below |
| WS18-ALL's name-months that rest on both entries | the printed table; the six reports' coverage; the blind second version | 14,850 of 37,703 (39.4%) and 10,065 of 28,296 (35.6%) come back |
| WS18-RDM's share in the four sectors | the printed sentence | 83.4% and 85.8% come back |
| Six sentences that carry a figure | the findings report | all six are in it as these figures give them |

- **The chances come back.** By the noncentral t, which is not the workstream's function: the largest gap from
  `power.json` in any cell is 0.00001. By blocks, with this review's own draws and seed: within 0.7 points, where the
  rule allowed 1.5. "Mostly missed" and "almost surely seen" fall on the same entries and sizes.
- **The intervals come back.** Student's and the noise bar's width to the last printed digit. By blocks, with other
  draws: every end within 0.10 of a standard error, where the rule allowed 0.25. All 60 words ("inside", "outside",
  "at the edge") are the same, zero "at the edge" for WS18-RDM in the S&P 500 among them.
- **WS18-ALL's count is sound.** Both + one alone adds up only if each of the two has 20 names or more in every month.
  The fewest are 112 and 317 in the S&P 500 and 83 and 232 in the S&P 400.
- **The one that does not come back, by the rule as written.** WS18-ALL, S&P 400: the share of all 20,000 noise
  features at or beyond its t is 0.8728 in the report and 0.8727 here. Four noise values are saved as 0.1676 and the t
  is 0.16763, so two of them fall on the other side once rounded. The rule allowed one feature. It is not a fault of
  the report, and the figure is used nowhere in the findings.
- **Read by eye and found right**, outside the script: the sector table, the tag shares (88.8% and 96.3%), the
  likeness of the two entries (0.26 and 0.20), the names in the middle month (149 and 101), the names the price door
  refused (6 and 0), and both records of the valuation factor's rows.

### Part 2. WS18-RDM, whose verdict turns on the noise bar

The rule and the word were fixed in the script's text before the noise values were read.

| | |
|---|---|
| Its t | 2.19 |
| Student's bar | 1.98: passed |
| The noise bar, made again from the first 4,000 saved values | 2.40: not passed |
| The report's own interval for that bar | 2.34 to 2.45 |
| The bar of each 4,000 of the 20,000 saved, in the order drawn | 2.40, 2.41, 2.42, 2.34, 2.36 |
| The 5% bar of all 20,000 | 2.39 |
| Noise features at or beyond the t | 1,477 of 20,000: 7.4% |
| Chance that a new draw of 4,000 gives a bar at or below the t | about 2 in a million, with that share at the low end of its own range |
| **The word** | **another draw could not have changed the verdict, short of a chance under 1 in 1,000** |

- The seed (18000002) was registered before the run and is the one in the noise file and the report, so which draw
  was used was not chosen with a result in hand.
- **Student's bar alone is too easy on these names.** 10.65% of the 4,000 noise features, which have nothing in them,
  are beyond it, where 5% is honest. That is what the noise bar is for, and the report's "Why there are two" says so.
- To clear, the mean rank IC would have had to be 0.036. It is 0.0329.
- WS18-OCFP and WS18-ALL do not reach Student's bar, so nothing in their verdicts turns on the noise.

### Part 3. The order of the commits, the days, the lockbox and the pin

Read from git and the 24 run files (`research/reviews/ws_18/process_order.py`, its rules committed at `ece7827`
before it was run; result `results/process_order.json`). **All ten rules hold.** Times are NZ, 29 Dec 2026.

| Rule | Holds | What was found |
|---|---|---|
| 1. Registered before built | yes | All three in one commit, `5186965`, 9:42am. The only commit of the features' folder is `a5efc8a`, 9:51am. Five scripts came before the registration, `values_only.py` among them (issue 4) |
| 2. Nothing registered changes | yes | In all 4 versions of the registry file each entry is its first version but for `status`, `result` and `report_path` |
| 3. Built before a run | yes | The lab, the features and the engine are the same trees at the check before the runs (`81d2a01`) and at each of the six commits a run was made from |
| 4. One run each, clean, on the pin | yes | Each record and report name one commit. Clean working copy, lab and engine. The engine's tree is the pinned `403f7325`, and it is the tree git holds for each run's commit. Run 1, no earlier report, no run again, no stamp, no alarm |
| 5. Run in order | yes | WS18-RDM, WS18-OCFP, WS18-ALL, the S&P 500 first. The records are timed 8:48pm to 9:31pm, each between its own commit and its files' commit. Each result was in the registry before the next entry ran |
| 6. Run files never change | yes | Each of the 24 has one commit |
| 7. The months | yes | Every report is on 2016-01 to 2024-05, 101 months. No day from 1 June 2024 on is written under any hold, coverage or turnover. At 63, 126 and 252 trading days the months that cross into the lockbox are dropped: 2, 6 and 11, as Section 6.3 counts them |
| 8. The tables | yes | The three reports of an index name the same six tables by hash. The lab's four were written down by the blind second version before the runs |
| 9. After the results | yes | `power.py` and `left_possible.py` at `cdc146a`, after the last result (`cd041eb`); their two files at `67d9e83`; the report at `e4b758e` |
| 10. Nothing else changes | yes | Since the first run, only run files, the registry's three fields, the workstream's own folder, its report and its tests |

**The locks.** No file of the workstream imports the lab's returns. The three run scripts reach a return only through
the harness. Three scripts of the dropped idea read share splits from the price module, and no price.

### Part 4. The wording

Each sentence of the report was read against its evidence. What was asked, and what was found:

- **Is each sentence held by its evidence?** Yes, but for issue 1 and the low issues 2 to 8. No figure in the report
  was found wrong.
- **Is WS18-RDM told plainly and even-handedly?** Plainly, yes: "It passed Student's bar and not the noise bar" is the
  first thing said of it, with both bars, and "Risks" says it was singled out after the results and gains no standing
  from that. Even-handedly, not quite: issue 1. Zero being "at the edge" for it is told as it is.
- **Is a row without a verdict used as evidence?** Twice, for WS18-RDM: issue 1. Everywhere else the fifths, the
  three-year blocks, up and down markets, the neutral rows and the known factors stand in tables headed "Figures, no
  verdict" and are used in no sentence. The valuation factor's rows are in one place, with both records named, and
  are said to be evidence for nothing.
- **Is what the months could see kept apart from what the results leave possible?** Yes. They have a part each, each
  says which question it answers, and the bottom line gives one sentence to each.
- **Does anything hint at how the closing report's two steps would come out?** No. The false-discovery step's input
  is copied and nothing is said of it. Of no entry is it said whether it meets ruling L5. The report cannot help giving
  the rows that L5 reads, since Section 6.4's table and Section 7's words are those rows.
- **Is anything the hand-over of 29 Dec 2026 listed as owed left out?** All nine points are there. One figure of the
  second known limit is missing (issue 7).
- **Are the reasons for a failure one-sided against the papers?** No. Each gives figures for and against, says "The
  papers read give no reason that points one way", and marks the one reason that is from the program's notes and not
  from a paper. What is left out is on both sides (issue 8).

### Part 5. The two files on size, committed after the runs

`power.py` and `left_possible.py` were committed by the session that wrote the report, when every report was known.
What rests on that:

- **No verdict.** Neither file can change one, and the report says so.
- **The method is not this session's.** Both import WS-02's functions, fixed on 24 and 25 Dec 2026, before any run of
  WS-18. Those files are unchanged on this branch.
- **Three things were chosen after the results**: to give both parts, as WS-02's report does; the level for "all three
  at once", 1 - 0.05 / 3; and the two seeds. This review's own draws give the same word in every cell, so nothing
  rests on the seeds. The level moves only the "at once" tables.
- **What git cannot show**: that no chance or interval was looked at before the method was committed. The commits are
  in the order that sentence needs.

### Part 6. The papers

Looked up in Crossref's index by this session, 30 Dec 2026. A helper session looked first, and each thing it handed
back was looked up again here before it was used.

| Paper | Record found | What was read here |
|---|---|---|
| Chan, Lakonishok and Sougiannis (2001), *Journal of Finance* 56(6), 2431-2456 | 10.1111/0022-1082.00411. **It had no record beside it** | The abstract. It says that companies with high research spending for their market value earn large excess returns, and tend to be past losers |
| Desai, Rajgopal and Venkatachalam (2004), *The Accounting Review* 79(2), 355-385 | 10.2308/accr.2004.79.2.355. **It had no record beside it** | The abstract. Its cash flow is earnings adjusted for depreciation and working capital accruals, over price, as the design says |
| Chen and Zimmermann (2022), *Critical Finance Review* 11(2), 207-264 | 10.1561/104.00000112 | The record. One index dates it 2021; the publisher's record says 2022, as the report does |
| Hou, Xue and Zhang (2020), *Review of Financial Studies* 33(5), 2019-2133 | 10.1093/rfs/hhy131; online 10 Dec 2018 | The record only. See "What could not be checked" |
| McLean and Pontiff (2016), *Journal of Finance* 71(1), 5-32 | 10.1111/jofi.12365 | The abstract: 97 predictors, returns 26% lower out of sample and 58% lower after publication, as the report says |

**The tier, which neither review had opened again.** The list's table was read at its own repository, where it is
published, at the head of its main branch on 30 Dec 2026: 331 rows. `RD` is "R&D over market cap", a predictor rated
`1_clear`. `cfp` is "Operating Cash flows to price", a predictor rated `1_clear`, with the "2E R1", 1.275 and t 2.77
that the design questions. So tier A is right for both by the rule of 23 Dec 2026. Release v2.1.0 was published on
27 Oct 2026, the day of commit `9f05339`. That repository is not an index or a journal's page: if it is outside what
was allowed, this paragraph is struck and the tier goes under "What could not be checked".

## What could not be checked

- **Hou, Xue and Zhang's table.** The publisher's page shows the abstract alone without a subscription, and no other
  copy was opened. So these were not checked at the source: 0.70 (t 2.75), 0.47 (t 1.38) and 0.37 (t 2.32) for
  research spending; 0.70 (t 3.14), 0.57 (t 2.11) and 0.27 (t 2.63) for the cash flow; that the columns marked "-SS"
  are the first paper's own years; and that their measures leave out companies with no research spending and negative
  cash flows. They are in the findings (lines 177 and 225), the registry's prior evidence and the design's Section 1,
  which quotes the row as its own session read it. **What would settle it**: the two rows and the table's note, read
  in the published pages.
- **The two source papers beyond their abstracts**: Chan and others' Tables III and IV, and whether the list quotes
  Panel E or Panel F of Desai and others' Table 2.
- **The values were not made again.** The reports were held to the checked features by git (rule 3) and by the count
  of values, which is the blind second version's for all six. The features' code was not read again line by line, and
  no value was followed to SEC's facts by hand. The check before the runs did both.
- **WS18-ALL's top and bottom fifths.** The report says that companies which file research spending are
  over-represented there, and that it "was not counted". It was not counted here either.
- **The tables of "Figures, no verdict"** were not held by this review's script. The report's own 120 tests hold them
  to the report files. Those named in part 1 were read by eye.
- **The lab's tables, the market caps and whose filings a name is handed** are the earlier reviews' ground.
- **The skills that `PROGRAM.md` Section 11.3 names** were not run as skills. Their questions were answered by hand,
  as the starter prompt set them out.

## For the lead

- **Ruling L5's words, before the closing report reads any entry by them.** It asks for a mean IC on the predicted
  side "in discovery, in validation, in the incremental row and in the S&P 400". Whether "in the S&P 400" is that
  index's headline alone, as in Section 6.4, or its other rows too, is not said. This review does not apply the rule
  and says nothing of how either reading comes out.
- The points the hand-over already lists for the lead stand.

## How this was made, and how to make it again

Two scripts, each with its method and its rule in its own text, tested first (24 tests in
`tests/research/ws_18/test_review_numbers_again.py` and `test_review_process_order.py`, each seen to fail on an empty
stub) and committed together at `ece7827` before either was run. From the working copy's top, with
`RESEARCH_DATA_ROOT` set to the data folder:

| Script | Result | What |
|---|---|---|
| `python -m research.reviews.ws_18.numbers_again` | `results/numbers_again.json` | Parts 1 and 2 |
| `python -m research.reviews.ws_18.process_order` | `results/process_order.json` | Part 3 |

- A result file is never written over: to run one again, rename the earlier result first.
- What the scripts' rules were written knowing: the reports, the findings report and the two files on size had been
  read, as a red team must. Of the noise files only the layout and the first few values had been seen.
- The hook: 230.67 s at `ece7827` (4,575 passed, 3 skipped), and 48.83 s at `1b58a12` (461 passed, the short set).
  Both are under the five-minute line, with one session working.
