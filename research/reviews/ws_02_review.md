# WS-02: Quality and profitability — red-team review

Written 25 Dec 2026, the last check finishing at 1:41pm NZ (from the clock). By a
red-team session that did not produce the work (`research/PROGRAM.md`, Section
11.3, with the six questions it was given). Reviewed:
`research/findings/ws_02.md`, `research/registry/ws_02.yaml`,
`research/workstreams/ws_02/`, `research/lab/features/ws_02/` and the check
before the first run (`research/reviews/ws_02/pre_run_check.md`), on branch
`research/ws-02-quality` at `5e68159`.

The harness was not run. No return was computed or read: every check here is
made on the figures the 16 committed reports saved, on the features' values, on
git, or on the papers. No month from June 2024 on was asked for. Nothing in the
workstream's files was changed, and no entry is proposed.

## Bottom line

- **The eight verdicts stand.** Every headline mean, t, Student's bar, noise bar
  and split sign comes back from the saved months and the saved noise t values.
  No headline reaches even its Student's bar.
- **The reports were made on the checked features and on today's tables.** The
  features' values made again give, for all 16 reports, the same count of names
  in every month and the same top fifth in every month.
- **The process is clean in git.** Registered, then built, then the tables made
  again, then run: once each, in order, and nothing changed after a result.
- **"Ruled out" is judged by the wrong test, and the report says too little
  because of it** (issue 1). Power says what a test could see. What a result
  leaves possible is read from the months themselves. Read that way, a true rank
  IC of 0.05 is outside what the months are consistent with for all eight, where
  the report rules it out for five; and 0.03 is outside for six, where the
  report rules it out for none.
- **The reason given for WS02-GPA is one-sided** (issue 2). Every figure cited is
  in its paper. The paper's own result for this exact measure, which is
  significant, is left out. Three other reasons leave out less.
- **WS02-NOA is told accurately and not quite plainly** (issue 3). It is the one
  entry that fails on the bars alone, its mean is above the size registered as
  expected, and the reason given for keeping it off the watchlist is circular.
- **The companies with no value differ by industry, and hardly by size**
  (issue 4). WS02-GPA and WS02-DGPA say next to nothing about energy, telecom and
  utility companies.

None of this can change a verdict or the recommendation for production.

Issues: 0 high, 3 medium, 7 low.

## How severity is used here

- **High**: could change a verdict or the recommendation for production.
- **Medium**: a figure or a sentence in the findings report or the registry is
  wrong, or says more or less than its evidence.
- **Low**: a record to put right or a limit to state. Nothing a reader
  concludes changes.

## The issues

### 1. Medium: "ruled out" is read from the bars, where the months say more

**Where.** Findings, line 5 (the bottom line), lines 56 to 73 ("What each test
could see"), line 623 (the recommendation's "cannot be ruled out"). The same
words are in the workstream's hand-over and in `power.py`, under "THE WORDS".

**Two questions, which the report answers as one.**

| | What the test could see | What the result leaves possible |
|---|---|---|
| Asked | before a result is known | once it is known |
| The question | Had the true rank IC been 0.05, how often would the entry have cleared its bars? | Which true rank ICs are these 101 months consistent with? |
| The tool | Power | An interval round the mean that was measured |
| What it reads of the result | Only that the entry did not clear | Where its mean and its spread came out |

The report's power table is the right answer to the first question, and it
comes back (part 2 below). It is then used for the second: an entry is "ruled
out" at a size where power is 95% or more. That is a valid argument, and a
blunt one. Two things show it.

- **It does not look at the t.** WS02-GPA's t is -0.14. By power, a true IC of
  0.05 is "not ruled out" for it, because its chance of clearing was 90.2% and
  not 95%. But its months put the true IC between -0.034 and +0.030 at the
  widest. An entry with a t of -0.14 and one with a t just under its bar get
  the same word.
- **A stricter bar rules out less.** WS02-DGPA and WS02-CFOA are tier B, so their
  higher bar is 3.28 and 3.26 where a tier A entry's is 2.04 to 2.34. A higher
  bar means lower power, so fewer sizes reach 95%. The bar for claiming a
  discovery should not change what the same months leave possible.

**Evidence.** The method was committed before it was run (`14e3ea7`,
`research/reviews/ws_02/left_possible.py`). For each entry in each index it
gives the 95% interval of true rank ICs three ways:

- **by Student's t**: the mean, plus and minus 1.98 standard errors;
- **by the noise bar's width**: the same with the report's own noise bar at 5%
  (2.03 to 2.34 over the 16 reports) in place of 1.98, made again from the
  saved noise t values;
- **by blocks**: the months drawn again 20,000 times in circular blocks of 6,
  the wider of the plain and the studentised interval.

A size is "outside" when it is outside all three, "inside" when it is inside
all three, and "at the edge" otherwise. From
`research/reviews/ws_02/results/left_possible.json`, under `each`:

| S&P 500 | Mean IC | By Student's t | By the noise bar's width | By blocks | 0.01 | 0.02 | 0.03 | 0.05 |
|---|---|---|---|---|---|---|---|---|
| WS02-GPA | -0.0020 | -0.0294 to +0.0255 | -0.0339 to +0.0300 | -0.0325 to +0.0291 | inside | inside | outside | outside |
| WS02-NOA | +0.0142 | -0.0012 to +0.0296 | -0.0032 to +0.0316 | +0.0021 to +0.0260 | inside | inside | at the edge | outside |
| WS02-INVCH | +0.0017 | -0.0209 to +0.0242 | -0.0249 to +0.0283 | -0.0226 to +0.0274 | inside | inside | outside | outside |
| WS02-PACC | -0.0045 | -0.0259 to +0.0169 | -0.0287 to +0.0197 | -0.0319 to +0.0248 | inside | at the edge | outside | outside |
| WS02-ACCR | -0.0150 | -0.0360 to +0.0059 | -0.0366 to +0.0065 | -0.0400 to +0.0110 | at the edge | outside | outside | outside |
| WS02-CFOA | +0.0178 | -0.0068 to +0.0424 | -0.0099 to +0.0455 | -0.0107 to +0.0485 | inside | inside | inside | outside |
| WS02-DGPA | -0.0136 | -0.0355 to +0.0083 | -0.0393 to +0.0121 | -0.0397 to +0.0117 | at the edge | outside | outside | outside |
| WS02-ALL | +0.0041 | -0.0120 to +0.0203 | -0.0144 to +0.0227 | -0.0114 to +0.0196 | inside | at the edge | outside | outside |

| S&P 400 | Mean IC | By Student's t | By the noise bar's width | By blocks | 0.01 | 0.02 | 0.03 | 0.05 |
|---|---|---|---|---|---|---|---|---|
| WS02-GPA | -0.0083 | -0.0342 to +0.0176 | -0.0348 to +0.0183 | -0.0352 to +0.0191 | inside | outside | outside | outside |
| WS02-NOA | +0.0040 | -0.0143 to +0.0222 | -0.0151 to +0.0230 | -0.0159 to +0.0238 | inside | inside | outside | outside |
| WS02-INVCH | +0.0049 | -0.0182 to +0.0279 | -0.0189 to +0.0287 | -0.0190 to +0.0308 | inside | inside | at the edge | outside |
| WS02-PACC | -0.0031 | -0.0223 to +0.0161 | -0.0233 to +0.0170 | -0.0216 to +0.0161 | inside | outside | outside | outside |
| WS02-ACCR | -0.0053 | -0.0282 to +0.0177 | -0.0301 to +0.0196 | -0.0380 to +0.0265 | inside | at the edge | outside | outside |
| WS02-CFOA | +0.0087 | -0.0118 to +0.0292 | -0.0128 to +0.0301 | -0.0155 to +0.0319 | inside | inside | at the edge | outside |
| WS02-DGPA | -0.0230 | -0.0427 to -0.0034 | -0.0433 to -0.0027 | -0.0439 to -0.0018 | outside | outside | outside | outside |
| WS02-ALL | -0.0064 | -0.0257 to +0.0129 | -0.0262 to +0.0133 | -0.0285 to +0.0163 | inside | outside | outside | outside |

Set beside the report's words, in the S&P 500 where it uses them:

| True rank IC | The report | The months, each entry at 95% | The months, all eight read at once |
|---|---|---|---|
| 0.05 | ruled out for 5; not for WS02-GPA, WS02-CFOA, WS02-DGPA | outside for all 8 | outside for 7; inside for WS02-CFOA |
| 0.03 | ruled out for none | outside for 6; at the edge for WS02-NOA; inside for WS02-CFOA | outside for 3 (WS02-ACCR, WS02-DGPA, WS02-ALL); at the edge for WS02-PACC |
| 0.02 | ruled out for none | outside for 2 (WS02-ACCR, WS02-DGPA); at the edge for 2 | at the edge for those 2; inside for 6 |
| 0.01, the size expected of the seven | "still less" ruled out | at the edge for WS02-ACCR and WS02-DGPA; inside for 6 | inside for all 8 |

- The report nowhere says more than the months do. It says less in 11 places
  (`the_report_says_less_than_the_months`).
- **"All eight read at once"** is each interval at a level of 1 - 0.05 / 8, so
  that the chance of any one of the eight missing its true IC is 5% at most. It
  is the stricter reading, and which of the two the report uses is a choice. By
  either, the report's "does not rule out 0.05" for WS02-GPA and WS02-DGPA does
  not hold.
- **WS02-GPA at 0.03 is outside by a hair**: the upper end by the noise bar's
  width is +0.02997.
- **The report's line is 95% on one side.** At that level the months' upper
  limits are, the highest of the three ways: WS02-GPA +0.025, WS02-NOA +0.029,
  WS02-INVCH +0.024, WS02-PACC +0.020, WS02-ACCR +0.007, WS02-CFOA +0.043,
  WS02-DGPA +0.008, WS02-ALL +0.020 (`upper_limit_one_side_95`). So by the
  report's own level, 0.03 is above the limit for seven of the eight.
- **The S&P 400.** The report uses no such words there. WS02-DGPA's months are
  not consistent with zero by any of the three ways, on the side that was not
  predicted. With all eight read at once, zero is inside (-0.052 to +0.007).
- **Blocks of another length change little**: with one month at a time, blocks
  of 3, of 12 and of a random length, the largest move of an upper end in the
  S&P 500 is 0.007 (WS02-PACC, one month at a time), and 0.005 with the other
  three. A word changes only where the table already says "at the edge"
  (`other_blocks_at_95`).
- **What an interval is not.** It is no new test and changes no verdict: all
  eight stay "not shown". "Outside" is a statement at 95% about a rank IC that
  holds on average over these months, for this definition, over the names it
  covers. It says nothing of other years, or of the companies with no value.

**Which sentences should change.**

| Line | The sentence | Which question it answers | What the months say |
|---|---|---|---|
| 5 | "**It rules out** a large one for some: with a true rank IC of 0.05 ... would each have cleared its bars 95% or more of the time" | What the test could see. The figures are right | Of the result: 0.05 is outside for all eight |
| 5 | "**It does not rule out** that size for WS02-GPA, WS02-CFOA and WS02-DGPA, nor a true rank IC of 0.03 for any of the 8" | Written as what the result leaves possible. As that, it is wrong | 0.05 is outside for all three, and 0.03 for six of the eight. What is true is that the tests could not be relied on to see those sizes |
| 5 and 623 | "and still less the sizes expected before the runs"; "Effects of the size expected before the runs cannot be ruled out" | The result | True for six. For WS02-ACCR and WS02-DGPA 0.01 is at the edge, and 0.02 is outside |
| 69 | "**Ruled out**: 95% or more by both ways ... With a true rank IC of 0.03 it is 0 of the 8" | The test, under a word that reads as the result | By the months, 6 of the 8 |
| 72 | "'Ruled out' is of a rank IC that holds on average over these months" | The result | Right of an interval. It is said here of power |
| 610 | "Low power. This is the main one" | The test | Stands as written |

The hand-over's lines "Ruled out" and "Not ruled out" carry the same words.

**What would resolve it.** Keep the power table and its script as they are,
under a word that names the test ("would almost surely have been seen"), since
`power.py` was committed before its result. Add, for what the result leaves
possible, the intervals: these, or the workstream's own. Say which of the two
readings, each entry alone or all eight at once, the report's words stand on.
Rewrite the bottom line's two sentences so that each answers one question.

### 2. Medium: the reason given for WS02-GPA leaves out its own paper's result for this measure

**Where.** Findings, lines 142 (WS02-GPA), 271 (WS02-PACC), 314 (WS02-ACCR) and
394 (WS02-DGPA): the paragraphs headed "Why it may have failed".

**Evidence.** The papers were opened again for this review. **Every figure the
report cites is in the paper it is credited to.** What is left out:

| Entry | What the report says | What the same paper also says |
|---|---|---|
| WS02-GPA | Hou, Xue and Zhang (2020): 0.16% a month (t 1.04) over assets of a year earlier, and the measure over today's assets "is mixed with the investment effect" | For the entry's own measure, over today's assets: 0.37% a month (t 2.63) in their Table 3, and a slope of 0.12 (t 2.05) in the regression that weights companies by size. Both are significant at 5%. The registry has the first; the report has neither. The report cites that same regression against WS02-PACC and WS02-ACCR, where its slope is not significant |
| WS02-GPA | Novy-Marx, Quality Investing: "no significant plain return" among the Russell 1000, 1.95% a year (t 1.49), and "the harness ranks plain returns" | His returns are "net of estimated transaction costs", so they are not plain. He finds that among large companies no strategy, value included, earned a significant excess return: it is not special to gross profit. His abstract calls gross profitability "particularly powerful" among the quality measures, among large companies above all |
| WS02-PACC | "A rank IC reads the whole ranking, as that regression does" | The regression weights each company by its market value, on values cut at the 1st and 99th percentiles and standardised. A rank IC counts each name once. The table's other regression, which weights every company equally, gives a significant slope: -0.11 (t 5.02). That one leans on very small companies, which neither index holds. Neither is a clean match |
| WS02-ACCR | Hou, Xue and Zhang: a size-weighted slope of -0.10 (t 1.66), not significant | The same row has a significant spread between the extreme tenths, -0.27% a month (t 2.19). The WS02-PACC paragraph gives both figures of its row; this one gives the weaker. Novy-Marx's 1.27% (t 1.18) is net of costs, and is 2.02% (t 2.45) among the Russell 2000 |
| WS02-DGPA | Lim and others (2024): the effect "falls steadily as companies get larger" | Their measure is the change in a quarter's operating profit over book equity, not gross profit over assets. Among their largest companies the effect is still positive and significant: 0.31% a month (t 2.14), against 2.10% among the smallest |
| WS02-DGPA | Oyeniyi (2018) "tests a year's change in one quarter's gross profit over assets": 0.011 in the Russell 1000 | His Table 5 also tests the entry's own definition, a year's change in twelve months' gross profit over assets: an information coefficient of 0.011 in the Russell 3000, weaker than the quarterly one's 0.016. His ranking is inside sectors, and both 0.011s are marked significant at 1% |

- **WS02-ACCR's is the best supported of the four**: three sources agree that the
  effect is weak, either in recent years or among large companies.
- **WS02-DGPA's holds as "expect little"**, and the twelve-month row makes it
  stronger. Its sentence that no paper read explains the side that was not
  predicted is right: everything read points to the predicted side.
- **WS02-GPA's is one-sided.** That plain spreads among large companies are weak
  is fair. That the measure "may have failed" because the papers find little is
  not what the two papers find.
- The report writes "high less low -0.39 (t 2.89)": a minus on the spread and
  none on the t. The paper prints its t values as sizes. Elsewhere the report's
  t values carry their sign.

**How much of each paper could be read.**

| Paper | Read for this review |
|---|---|
| Hou, Xue and Zhang (2020) | The published paper: the rows of Table 3 for these five ideas, the passage on gross profit, the definitions. Not end to end |
| Novy-Marx, Quality Investing | The author's working paper, with no date: Table 4 and the passages on the sample and on large companies |
| Green, Hand and Soliman (2011) | **The abstract only**, on the publisher's page. No free copy of the paper was found |
| Lim and others (2024) | **The authors' draft of September 2023**: abstract, introduction, the section and table by size. The printed paper was not opened |
| Oyeniyi (2018) | The whole text, **as a fetch service gives it**. The file itself refused a direct download, so the pages were not seen as printed |
| Akbas, Jiang and Koch (2017) | **The abstract and two summaries.** The paper is behind a paywall |
| McLean and Pontiff (2016) | The abstract, in the published paper |
| Asness, Frazzini and Pedersen (2019) | The definitions, in the published paper |

**What would resolve it.** In WS02-GPA's paragraph, give Hou, Xue and Zhang's
result for the measure over today's assets beside the one over last year's, and
say that Novy-Marx's returns are after costs. In WS02-ACCR's, give the spread
beside the slope. In WS02-PACC's, say how the regression weights. In WS02-DGPA's,
say what Lim's measure is, that it holds among the largest, and give Oyeniyi's
twelve-month row.

### 3. Medium: WS02-NOA is told accurately and not quite plainly

**Where.** Findings, line 31 ("What worked") and lines 183 to 187 ("In plain
words").

**What is right.** Every figure of the paragraph comes back: t +1.83 against
bars of 1.98 and 2.25, an input to the FDR step of 0.1009, discovery +0.0195,
validation +0.0023, incremental +0.0040, the S&P 400 +0.0040. "The result does
not settle whether there is a small effect or none" is what the months say:
they are consistent with a true rank IC from -0.003 to +0.032 at the widest,
and from -0.016 to +0.024 in the S&P 400.

**What is not said.**

- **It is the one entry that fails on the bars alone.** Section 6.4 asks five
  things of a tier A entry before the FDR step. WS02-NOA meets the four that are
  judged by a sign: discovery, validation, the incremental IC and the S&P 400.
  No other entry does: WS02-CFOA has the same four signs, and as tier B it must
  also clear both bars at 5% in the S&P 400, which it does not. The table at
  line 39 shows this. No sentence says it.
- **Its mean is above the size registered as expected.** The registry expected
  0.01, and the mean is +0.0142. With a true rank IC of 0.01 the entry clears
  its bars 17.4% of the time. So "not shown" is what the registration itself
  predicted, about five times in six. The report says this of all eight in
  general, and not that this result is the size expected or more.
- **The reason for keeping it off the watchlist is circular.** Line 31: the
  watchlist "is for a result that is promising, and 'not shown' is not one".
  Section 6.4's watchlist is "promising, not proven". Every result on a
  watchlist is one that is not shown, so by this reason the list would always
  be empty. Whether WS02-NOA is promising in Section 6.4's sense is a ruling
  and not a definition. It is the owner's, and the report gives it as settled.

**One thing found here, which changes nothing.** By blocks, WS02-NOA's interval
in the S&P 500 is +0.002 to +0.026: zero is just outside. By Student's t and by
the noise bar's width zero is inside. The months lean against the month before
(-0.14), which narrows the interval by blocks. It is one of 16 intervals, by
one of three ways, and with all eight read at once zero is inside by all
three. No test was registered on it. It is given because a review that left it
out would not be complete.

**What would resolve it.** Say in "In plain words" that WS02-NOA meets every
rule judged by a sign and fails the bars, and that its mean is at the size
expected. Give the watchlist as a question for the owner, with what speaks for
and against, in place of a reason that rules it out by definition.

### 4. Low: the companies with no value differ by industry, and hardly by size

**Where.** Findings, line 614: "A company with no value files its figures
differently, and that can go with its industry or its size. How much it moves a
result was not measured."

**Evidence.** Counted over the member months that are not financial companies,
with the words settled before the count
(`research/reviews/ws_02/results/values_again_sp500.json` and `_sp400.json`,
under `who_has_no_value`). Size is the lab's own market cap, in fifths within a
month.

| Share with a value, % | All | Smallest fifth | Largest fifth | Energy | Telecom and media | Utilities | "General" |
|---|---|---|---|---|---|---|---|
| WS02-GPA, S&P 500 | 61.2 | 65.7 | 60.9 | 21.6 | 29.3 | 19.8 | 57.3 |
| WS02-DGPA, S&P 500 | 57.6 | 61.4 | 57.7 | 18.6 | 27.4 | 17.2 | 53.5 |
| WS02-INVCH, S&P 500 | 70.0 | 72.9 | 71.1 | 77.4 | 47.3 | 37.8 | 13.4 |
| WS02-ACCR, S&P 500 | 42.2 | 43.4 | 36.7 | 54.0 | 57.6 | 48.9 | 43.1 |
| WS02-GPA, S&P 400 | 66.7 | 64.4 | 74.4 | 28.4 | 33.9 | 26.4 | 57.1 |
| WS02-DGPA, S&P 400 | 63.3 | 60.1 | 71.7 | 26.1 | 30.9 | 25.8 | 53.7 |
| WS02-INVCH, S&P 400 | 68.8 | 70.3 | 72.0 | 53.8 | 53.3 | 48.2 | 9.9 |
| WS02-NOA, S&P 400 | 71.0 | 68.0 | 72.4 | 68.4 | 84.9 | 77.7 | 77.3 |

- **By industry: yes, for three entries.** WS02-GPA and WS02-DGPA have a value for
  about a fifth to a third of the energy, telecom and utility companies, in
  both indexes. Those three sectors hold 18.0% of the S&P 500's member months
  that are not financial, and 14.9% of the S&P 400's. WS02-INVCH has a value for
  about one in ten of the lab's sector "General", and for under half of the
  utilities. In the S&P 400, WS02-NOA has a value for half of the biotech and
  pharma companies (49.8%, against 71.0%).
- **By size: no in the S&P 500.** For every entry the largest and the smallest
  fifth are within 7 points of each other. The widest gap is WS02-ACCR's, whose
  largest fifth has the fewest values (36.7% against 43.4%). The median market
  cap of the two groups is 22 to 23 billion dollars with a value and 24 to 28
  without.
- **By size: a little in the S&P 400**, for WS02-GPA (10.0 points, at the line
  set) and WS02-DGPA (11.6): the larger companies there more often have a value.
- **WS02-PACC, WS02-ACCR, WS02-CFOA and WS02-ALL** are neither, in either index.
- **How much of a ranking is the industry's.** The share of the spread of an
  entry's ranks that lies between the lab's nine sectors, in the median month:
  WS02-GPA 0.212 and WS02-CFOA 0.205 in the S&P 500, the other six 0.063 to
  0.121. In the S&P 400, WS02-GPA 0.211 and the other seven 0.057 to 0.114. So
  about a fifth of what WS02-GPA ranks is which sector a company is in.
- No financial company has a value in any entry: 0 of 9,981 and 0 of 9,809
  member months.

This says who is left out. It does not say what a result would have been with
them in: that needs returns, and none was read.

**What would resolve it.** Under "Coverage", name the sectors that WS02-GPA,
WS02-DGPA and WS02-INVCH mostly leave out, and say that size is not what
separates the two groups. In "Risks", replace "can go with its industry or its
size" by what was counted.

### 5. Low: WS02-DGPA's "yes" stands bare outside the findings report

**Where.** The registry's `result` for WS02-DGPA ("clears both bars at 5%: yes");
the workstream's log, the table of part 4; the harness's own Markdown report
for the S&P 400 ("Clears both bars at 5%: YES").

**Evidence.** In the findings report the "yes" is explained in every place it
stands: lines 19, 24, 47 and 365, and in "In plain words" (line 392). Outside
it, three places give the "yes" with no side. The registry's line is the one
that Phase 3 and the FDR step read. The workstream's hand-over tells the lead
so.

**What would resolve it.** The lead's, as the hand-over says: whatever reads
the reports reads `on_the_predicted_side` with `clears_both_at_5_percent`. A
dated note under the entry in the registry would say it where it is read.

### 6. Low: the line for "ruled out" was set with every report in hand

**Where.** Findings, line 56: "The method, and what may be called 'ruled out',
were committed before the figures were made."

**Evidence.** True of the chances: `power.py` was committed at 11:57am
(`37d267c`) and its result at 12:04pm (`c6c3bc2`). But the last run file was
committed at 11:31am: the script was written with all 16 reports known. The
months, their spreads and the bars are what the chances are made from, and the
method was WS-06's. So the line of 95% was not set blind to what it would give
(`research/reviews/ws_02/results/process_order.json`, rule 9).

**What would resolve it.** One clause: the line was set after the runs and
before the chances were worked out.

### 7. Low: three figures of prior evidence in the registry

**Where.** `research/registry/ws_02.yaml`, `prior_evidence` of WS02-GPA,
WS02-ACCR and WS02-DGPA.

| Entry | The registry | What was found |
|---|---|---|
| WS02-GPA | "the plain spread there is 1.95% a year, t 1.49, and plain returns are what the harness ranks" | The figure is the paper's. Its returns are after estimated trading costs |
| WS02-ACCR | Hou, Xue and Zhang's 0.27% a month is "on the version from the cash flow statement" | Their measure is the balance sheet's before 1988 and the cash flow statement's after. "Mostly", as the findings report has it |
| WS02-DGPA | Akbas and others: "0.83% a month between the extreme tenths, 1977 to 2012", and "stronger among small stocks" | The registry says the paper was not opened. The 0.83% is in two summaries of a 2014 draft; one says it is equal-weighted. "Stronger among small stocks" was found in nothing that could be opened |

**What would resolve it.** A registered entry is not reworded. The findings
report can say, where it cites the registry's prior evidence, which of these
were read and which were not.

### 8. Low: "every value both versions have is equal" leaves out who has a value

**Where.** Findings, line 617.

**Evidence.** The sentence is true on the tables as run: no value is apart
(`compare_sp500.json`, `compare_sp400.json`). But on those tables a name has a
value in one version only in 3,010 name-months of the seven in the S&P 500 and
2,977 in the S&P 400. The check before the first run, on the earlier tables,
counted 550 and 487, with 3 values apart among them.
Each has a cause on record, written before the first run
(`what_is_read_*.json`, `not_explained`: 0). Nearly all are the lab's newer
rules for a zero and for a year before, which the second version does not
follow. So the second version checks the features' arithmetic on today's
tables. It does not check today's rule for who has a value.

**What would resolve it.** Say it in the sentence, with the two counts.

### 9. Low: the workstream's own files from before the runs name no table

**Where.** `features_match_sp500.json`, `features_match_sp400.json`,
`enough_values_sp500.json`, `enough_values_sp400.json`.

**Evidence.** Each names its commit. The tables are not in git, so a commit
does not say which tables a result was made on. What ties the tables to the
time before the first run is the check's `compare_sp500.json` and
`compare_sp400.json`, which hold the hashes of the three files and were
committed at 10:25pm and 10:38pm on 24 Dec. This review's rule 4 expected the
hashes in `features_match` too, and so does not hold as written (part 4 below).

**What would resolve it.** Nothing in WS-02. For the lead: a script that reads
the lab's tables could write their hashes into its result.

### 10. Low: three of the papers behind the reasons were read in part

The table under issue 2 says which. The report says so itself for Green, Hand
and Soliman, for Akbas, Jiang and Koch and for Lim and others, and its hand-over
lists them. It is a limit, and it stands: the reasons for WS02-ACCR's decay and
for WS02-DGPA's source rest on abstracts.

## What was checked and found right

### Part 1. What the result leaves possible

Under issue 1. The script checked itself on made-up months before it read
anything: Student's interval by hand, and one month at a time giving back
Student's interval on normal months. Every noise bar it made again is the
report's to 0.0002.

### Part 2. The numbers

Made again from the saved months and the saved noise t values, with none of the
lab's or the workstream's code (`research/reviews/ws_02/numbers_again.py`,
committed before it was run; result `numbers_again.json`). **1,007 figures were
held to the reports and the findings report's tables. 1,005 come back.**

| What | Held to | Result |
|---|---|---|
| Each headline's months, mean, spread and t, 16 reports | the report file, to 1e-9 | all come back |
| Student's bar at 5% (1.98397) and at 0.5% (2.87065), found by halving | the report file, to 1e-9 | all come back |
| The split signs and means, discovery and validation | the report file | all come back |
| The incremental row's mean, t and side | the report file | all come back |
| The S&P 400's clause: the side, and for tier B both bars at 5% | the report file | all come back |
| 112 noise bars, 7 a report: the headline at 5% and at 0.5%, the two splits, the incremental row, 63 and 126 trading days | the report file, to 0.0001 | all come back |
| The digest of each file of noise t values | the report file | all 16 equal |
| The verdict and the FDR step's input, 8 entries | the report file | all come back; WS02-NOA's 0.1009 is the share of the noise, above Student's p of 0.0696 |
| The 32 longer-hold rows: t, bars, side | the report file and the printed table | the same 3 clear both; "about 1.6 by chance" is 1.57 |
| The power table, 44 cells, three ways | `power.json` and the printed table | below |
| The table of hypotheses as printed | this script's figures at the cell's rounding | all come back |

**The power table comes back.** By the noncentral t, which is not the integral
the workstream's script uses: the largest gap from `power.json` in any of 44
cells is 0.00002. By drawing normal months 400,000 times: within 0.0023. By
blocks of the recorded months, with other places and another seed: within 0.9
points, where the rule allowed 1.5. "Ruled out" and "mostly missed" fall on the
same entries and sizes when the report's rule is put to these chances.

**The two that do not come back, by the rule as written.** Neither is a fault
of the report.

- WS02-DGPA, S&P 400, 63 trading days: the printed noise bar is 2.02 and this
  script's is 2.01. The report's bar is 2.015015 and this one, from values saved
  to four decimals, is 2.014970: inside the rule for a bar, and on the edge of a
  rounding.
- WS02-INVCH, S&P 400, 63 trading days: the share of the noise beyond the t is
  0.4455 in the report and 0.44525 here. One noise value is saved as 0.8006 and
  the t is 0.80060. The rule's 0.0002 was set for 20,000 features; one feature
  of this row's 4,000 is 0.00025.

### Part 3. Were the reports made on the checked features?

Yes, for all 16.

- **The features' code is as checked.** `research/lab/features/ws_02/` has one
  commit, `045564b` of 3:19pm on 24 Dec. The check before the first run read it
  there, and every run was made from a commit that holds it unchanged.
- **The tables and the lab's helper changed after that check and before any
  run**: the merge of `main` at 9:44pm on 24 Dec (`d46821f`). The comparison was
  run again on the new tables that night, with every shared value equal and
  every other difference given a cause (issue 8).
- **The values made again give the reports' own figures**
  (`research/reviews/ws_02/values_again.py`, committed before it was run). A
  report saves no value, but it saves two things that only the values decide.
  Made again from the features on today's tables:

| | S&P 500 | S&P 400 |
|---|---|---|
| Reports held | 8 | 8 |
| Months whose count of names, or of names with a value, is not the report's | 0 of 808 | 0 of 808 |
| Sectors whose two counts are not the report's | 0 of 88 | 0 of 88 |
| Months whose top fifth is not as new as the report says, to 1e-12 | 0 of 800 | 0 of 800 |
| Largest difference in any month's top fifth | 0.0 | 0.0 |
| Months with equal values at the top fifth's edge | the report's, for all 8 | the report's, for all 8 |
| Tables whose hash today is not the one the report names | none | none |

  The top fifth was worked out here and not by the lab's function. Its mean, the
  report's "top fifth replaced a month", comes back for all 16.

### Part 4. The process

Read from git and the run files (`research/reviews/ws_02/process_order.py`,
committed before it was run; result `process_order.json`). Times are NZ.

| Rule | Holds | What was found |
|---|---|---|
| 1. Registered before built | yes | All eight in one commit, `8d8262a`, 3:09pm on 24 Dec. The first feature file ten minutes later |
| 2. Nothing registered changes | yes | In all 9 versions of the registry file an entry differs from its first only in `status`, `result` and `report_path`. The words above the entries are the same |
| 3. Built before a run | yes | The last change to the features, the lab or the engine is the merge of 9:44pm on 24 Dec. The first record is of 8:37am on 25 Dec |
| 4. The tables, before a result | **not as written** | Below |
| 5. One run each | yes | 16 records and 16 reports, each run 1, no earlier report, no run again, a clean working copy, the pinned engine, no stamp |
| 6. Run in order | yes | The registry's order, the S&P 500 before the S&P 400, WS02-ALL last. Each run's files were committed before the next began, and each result was in the registry before the next entry ran |
| 7. Nothing changes after a result | yes | Each of the 64 run files was added once and never changed. Since the first run only run files, the registry's three fields, the workstream's own folder, its report and its tests have changed |
| 8. The months | yes | Every report is on 101 months, 2016-01 to 2024-05, and holds no date after May 2024 at any hold |
| 9. What was fixed after the results were known | yes | `power.py` and `tag_share.py` were each committed before its result, and after all 16 reports (issue 6) |

**Rule 4, and what does hold.** The tables were made again after registration.
That this came before any result:

- Every report of an index names the same tables, by hash. They are today's
  (part 3).
- The check's comparison wrote those hashes down at 10:25pm and 10:38pm on 24
  Dec, in files committed before the first run.
- The merge that brought the tables is between the registration and the first
  record, and holds no run file. The first run file was committed at 8:39am on
  25 Dec.
- No run file of WS-02 is in any other branch, nor on disk in the main folder
  or another working copy.
- The registry's words were not changed for the new tables (rule 2). The
  decision to keep WS02-ACCR at under half coverage is dated before the first
  run (`3ba38e5`, 11:31pm on 24 Dec).

The rule as written also asked that `features_match_sp500.json` and
`features_match_sp400.json` hold the hashes. They hold none (issue 9). That is
this review's mistake about what those files hold, and the rule is left as it
was committed.

**The locks.** No script of the workstream reads a return but the run script,
through the harness. `candidate_values.py` reads share splits from the price
module, and no price.

### Part 5. The words

A ledger of 26 claims, each with its line, its evidence and its status
(`research/reviews/ws_02/claim_ledger.json`): 13 supported, 2 unsupported
(issue 1), 10 uncertain, 1 not a matter of fact (the watchlist, issue 3).

- **Does any sentence rest on a row with no verdict?** None found. The fifths,
  the three-year blocks, up and down markets, the sector-neutral and
  size-neutral rows and the known factors stand in tables headed "Figures, no
  verdict" and are used in no sentence. The longer holds are told as verdicts
  that are no part of a tier's rule, with nothing concluded.
- **Is WS02-DGPA's "yes" always explained?** In the findings report, yes, in all
  five places. Outside it, no (issue 5).
- **Does any sentence say more than its evidence?** The watchlist's reason
  (issue 3) and four of the reasons from papers (issue 2). The sentences on
  "ruled out" say less (issue 1).
- **The references.** The 13 with a DOI were looked up again in a public index:
  all 13 are the papers named. The one difference is the year of Hou, Xue and
  Zhang, online in 2018 and printed in 2020, which the report's table says.
- **Section 6.4's rules, entry by entry** (line 39): every cell comes back.

### Part 6. What could hide a real signal

- **Low power**, which the report gives as its main risk, and rightly.
- **Who has no value**: issue 4. By industry for three entries, hardly by size.
- **A ranking that is partly the industry's**: about a fifth of WS02-GPA's in
  both indexes, and of WS02-CFOA's in the S&P 500. The report's sector-neutral
  rows have no verdict and are not evidence. The count here is of the values
  alone.
- **The papers' companies are not these.** Hou, Xue and Zhang's spreads are
  between the extreme tenths, weighted by value; a rank IC reads every name of
  a large-company index once. The report says so under "Risks".
- **Nothing found in the features, the tables' use or the process** that would
  hide one: parts 2 to 4.

## What was not done

- **No return was read, so nothing here says what a result would have been**
  with the missing companies in, with a ranking inside sectors, or at another
  hold.
- **The features' code was not read again line by line, and no value was
  checked against SEC by hand.** The check before the first run did both. This
  review held the reports to the features' values instead.
- **No test files were written for the review's four scripts.** Each checks
  itself on a made-up case with a known answer before it reads anything, and
  stops if that fails.
- **Three papers were read in part** (issue 10), and Akbas, Jiang and Koch's
  figures in the registry could not be confirmed at the source.
- **The lab's tables of filed figures were not checked.** That was the review
  of the filed figures.
- **Two of this review's own rules did not hold as written**, for reasons that
  are its own: two roundings in part 2, and what `features_match` holds in
  part 4. Each result file is kept as it was written.

## How this was made, and how to make it again

Four scripts, each with its method and its rule in its own text, committed
together at `14e3ea7` before any was run. From the working copy's top, with
`RESEARCH_DATA_ROOT` set to the data folder:

| Script | Result | What |
|---|---|---|
| `python -m research.reviews.ws_02.left_possible` | `results/left_possible.json` | Part 1 |
| `python -m research.reviews.ws_02.numbers_again` | `results/numbers_again.json` | Part 2 |
| `python -m research.reviews.ws_02.values_again sp500`, then `sp400` | `results/values_again_sp500.json`, `_sp400.json` | Parts 3 and 6. About 12 and 11 minutes |
| `python -m research.reviews.ws_02.process_order` | `results/process_order.json` | Part 4 |

- A result file is never written over: to run one again, rename the earlier
  result first.
- The papers were opened by a helper session, and its findings were checked
  before they were used: the rows of Hou, Xue and Zhang's Table 3, Novy-Marx's
  Table 4 and his sentence on costs, Lim's measure and its table by size,
  Oyeniyi's Tables 2 and 5, and McLean and Pontiff's abstract were each read
  again for this review in the papers' own text.
- The hook took 368 s at `14e3ea7` (3,907 passed, 3 skipped), over its line of
  five minutes. No other step of this review was running; what else was busy
  on the PC was not looked at.
