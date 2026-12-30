# The closing report: what the research program asked, what it tested, and the answer

Written on 30 Dec 2026, by rulings F3, F20 and L5 to L9 (word for word in `research/LOG.md` and `research/workstreams/ws_18/LOG.md`). It runs nothing and reads no return: every figure is from a result file or a report already on file, and `tests/research/test_report_03.py` holds them to it. The tables of Sections 2 to 4 are made from the result files by `research/workstreams/phase_3/closing_report.py`. Its words were changed on 31 Dec 2026, by rulings L10 and L12, to settle its check (`research/reviews/closing_report_review.md`). No result and no verdict changed.

## 1. In plain words

**What was asked.** The site gives each stock a score from 0 to 100. Do stocks with a high score go on to do better than stocks with a low one? And is there any other signal, in free data, that sorts stocks well enough to build a better score on?

**What was tested.** First the score itself, on the companies that were really in the S&P 500 and the S&P 400 at each date, the ones that later failed or were bought included. Then 24 new signals, two of them averages of the others: 13 from prices, 8 from the quality of a company's accounts, and 3 from research spending and cash flow against market value. Each rule was written down before its result was seen, and each signal was run once in each index. With the earlier checks the program made 65 tests.

**The answer.**

- **The site's score is not shown to predict returns**, in either of the two periods it was tested on: 2016 to 2021, or 2021 to 2026.
- **None of the 24 new signals is shown to predict returns.**
- **So nothing is added to the score, and nothing is changed in it on this evidence.** No signal is ready for a bot.

**How a signal was judged.** Each month the stocks are put in the signal's order and compared with what they did over the next month. A perfect order scores 1 and a random one 0. In large companies 0.02 to 0.05 that holds up on new data is good. A signal had to do better than luck by two measures. One is the usual statistical test. The other is thousands of made-up signals with nothing in them, on the same stocks and months.

**What "not shown" means.** It means the test could not tell the signal from luck. It is not proof that a signal is worthless. A small real effect would mostly have been missed: there are only about 100 months, and stock returns are noisy. That does not turn a "not shown" into a "maybe". A signal that cannot be told from luck is no reason to buy or sell anything.

**The nearest two.** Two signals came closest: companies that own few operating assets for their size, and companies that spend much on research for their price. They are written down as the first to look at if the search is ever opened again. That is all it means. Which reading of the rule to use was settled after every result was known, and that choice decides the whole list: by the other reading, which asks for three more signs in the S&P 400, neither would be on it.

**What happens now.** The search is closed. It opens again only for a new source of data or a longer history. The months from June 2024 on were set aside for a final exam. No new signal reached it, so they stay unread for these signals and can still be used by a later search.

**What was gained.** A testing tool that is hard to fool, a corrected history of prices and accounts, and a plain answer about the score.

## 2. The false-discovery step

**Nothing passes.** With many tests, a few look good by luck. This step asks more of each result the more tests were made. It was made once, over 65 tests, at 10% (`research/workstreams/phase_3/results/false_discovery.json`). Its rule was committed before it was run.

- **As recorded**: 0 of the 65 pass. The smallest p is WS18-RDM's, 0.0738, where a result that stands alone needs 0.0015 or less.
- **With all 41 of WS-00's tests at a p of 0**, the most they could do for the others: none of the 24 entries passes. The nearest is again WS18-RDM, 0.0738 against a line of 0.0646. The 41 pass there because they were set to 0, which says nothing about them.
- **The two readings give the same answer for every one of the 24.** So no other way of reading WS-00's 41 could change it, and the work did not stop (ruling L8).

p is the chance that luck alone gives a result as large, on either side. The line is what a p of that rank must be at or under. An entry passes if it is at or under its line, or if a larger p is at or under its own.

| Test | p as recorded | Rank | Line | Passes | p, WS-00's at 0 | Rank | Line | Passes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| WS18-RDM | 0.0738 | 1 | 0.0015 | no | 0.0738 | 42 | 0.0646 | no |
| WS00-F1 | 0.0763 | 2 | 0.0031 | no | 0.0000 | 41 | 0.0631 | yes, set to 0 |
| WS02-NOA | 0.1009 | 3 | 0.0046 | no | 0.1009 | 43 | 0.0662 | no |
| WS02-ACCR | 0.1781 | 4 | 0.0062 | no | 0.1781 | 44 | 0.0677 | no |
| WS02-CFOA | 0.2167 | 5 | 0.0077 | no | 0.2167 | 45 | 0.0692 | no |
| WS06-SEASON | 0.2807 | 6 | 0.0092 | no | 0.2807 | 46 | 0.0708 | no |
| WS02-DGPA | 0.3064 | 7 | 0.0108 | no | 0.3064 | 47 | 0.0723 | no |
| WS06-BOLL | 0.4022 | 8 | 0.0123 | no | 0.4022 | 48 | 0.0738 | no |
| WS06-INDMOM | 0.4132 | 9 | 0.0138 | no | 0.4132 | 49 | 0.0754 | no |
| WS06-REVIND | 0.4301 | 10 | 0.0154 | no | 0.4301 | 50 | 0.0769 | no |
| WS06-REV1M | 0.4652 | 11 | 0.0169 | no | 0.4652 | 51 | 0.0785 | no |
| WS06-RSI | 0.5132 | 12 | 0.0185 | no | 0.5132 | 52 | 0.0800 | no |
| WS06-LOWIVOL | 0.5415 | 13 | 0.0200 | no | 0.5415 | 53 | 0.0815 | no |
| WS02-ALL | 0.6640 | 14 | 0.0215 | no | 0.6640 | 54 | 0.0831 | no |
| WS18-ALL | 0.6643 | 15 | 0.0231 | no | 0.6643 | 55 | 0.0846 | no |
| WS06-LOWVOL | 0.6808 | 16 | 0.0246 | no | 0.6808 | 56 | 0.0862 | no |
| WS00-H2016 (the finished run) | 0.7053 | 17 | 0.0262 | no | 0.0000 | 41 | 0.0631 | yes, set to 0 |
| WS02-PACC | 0.7251 | 18 | 0.0277 | no | 0.7251 | 57 | 0.0877 | no |
| WS06-RESMOM | 0.7506 | 19 | 0.0292 | no | 0.7506 | 58 | 0.0892 | no |
| WS06-HIGH52 | 0.7561 | 20 | 0.0308 | no | 0.7561 | 59 | 0.0908 | no |
| WS06-STEADY | 0.8151 | 21 | 0.0323 | no | 0.8151 | 60 | 0.0923 | no |
| WS06-MACD | 0.8470 | 22 | 0.0338 | no | 0.8470 | 61 | 0.0938 | no |
| WS06-GOLDEN | 0.8857 | 23 | 0.0354 | no | 0.8857 | 62 | 0.0954 | no |
| WS02-INVCH | 0.9021 | 24 | 0.0369 | no | 0.9021 | 63 | 0.0969 | no |
| WS02-GPA | 0.9079 | 25 | 0.0385 | no | 0.9079 | 64 | 0.0985 | no |
| WS18-OCFP | 0.9887 | 26 | 0.0400 | no | 0.9887 | 65 | 0.1000 | no |

**The other 39 are WS-00's, each at a p of 1**: rank 65 and a line of 0.1000 as recorded, rank 41 and a line of 0.0631 at a p of 0. None has a headline rank IC at one month of its own, and none is left out:

| Entry | Tests | What it measured | Why it has no headline |
| --- | --- | --- | --- |
| WS00-S1 | 2 | The split error in the historical market cap, the share count dated by its period end | Its result is a difference between two rank ICs, paired date by date, and not a rank IC |
| WS00-S2 | 1 | Earnings growth measured across a split | Its result is a count and a paired difference between two rank ICs |
| WS00-S3 | 1 | Twelve-month sums that skip a quarter | Its result is a count and a paired difference between two rank ICs |
| WS00-U1 | 4 | Survivorship, today's list against its members of the date, as first rebuilt | Its result is a paired difference between two sets of companies, at 91 days |
| WS00-F2 | 1 | What each factor adds beyond the other three | Its result is what is left of a rank IC after the other factors. Section 6.4 keeps that row apart from the headline. Its largest one-month t in the S&P 500 is valuation's, 2.01 |
| WS00-F3 | 1 | The score against valuation alone | Its result is a paired difference between two rank ICs |
| WS00-M1 | 1 | Why mid caps did not replicate | Its result is the gap between the two indexes. The S&P 500's side of it is WS00-F1's figure again on 58 of the 60 months (t 1.60) |
| WS00-T1 | 1 | Whether the thresholds set by sector help | Its result is a paired difference between two rank ICs |
| WS00-C1 | 1 | Whether the labels from Strong Buy to Strong Sell are in order | Its result is the mean return of each label |
| WS00-B1 | 1 | Blank sectors in the rebuilt history | Its result is a count and a paired difference between two rank ICs |
| WS00-L1 | 1 | Today's sector labels and the hour of a filing | A measurement of dates. No return was read |
| WS00-R1 | 1 | Returns with dividends against returns without | Its result is a paired difference between two rank ICs |
| WS00-H1 | 1 | Why the signs of the factors flipped on a small set of holdings | Its result is how often a random set of ten names flips a sign |
| WS00-X1 | 1 | How far back usable filings go | A measurement of coverage. No return was read |
| WS00-P1 | 1 | The four-factor score against the live six-factor score | Its result is how alike two scores rank the same stocks. No return was read |
| WS00-A1 | 1 | The audit of which features are used | An audit. No return was read |
| WS00-BT | 18 | A backtest of a bot that buys on the score | Its result is the return of a portfolio, not a rank IC. The sixteen were held to a Sharpe ratio deflated for sixteen tries |
| WS00-H2016 | 1 | The one-time test of the existing score on 2016 to 2021, the run that stopped with an error | It stopped before it wrote any figure, so it has no headline |

- **How WS-00's were read.** A test has a headline if what it was registered to measure is itself a rank IC. A difference between two is not one, and nor is what is left after other factors. The reason for each is in `research/workstreams/phase_3/ws00_tests.csv`. Two could be argued: WS00-F2, whose largest one-month t is 2.01, and WS00-M1, 1.60. The second reading covers both. Some of the 39 have a large t of their own as a paired difference (WS00-R1: -5.64). Each measures an error in the data and not a signal, and the second reading covers them too.
- **WS00-F1's p is its Student's p alone**, since no noise share was recorded for it.
- **The count is 65**, by ruling F20, and the registry gives the same: 41 of WS-00's, 13 of WS-06's, 8 of WS-02's and 3 of WS-18's. Where ruling L6 says 66, it was written before WS18-NSI was dropped. The harness checks, the four known nulls among them, are outside the family.
- **The step reads the figures as recorded** (ruling L6), though the returns and the market caps were put right after WS-06 and WS-02 had run. Section 5 says what that could have changed.

**What follows (ruling L9).** Nothing passes the step and nothing is promoted, so Phase 3 ends with this report. No shortlist, no comparison of models (WS-14) and no freeze is made. The lockbox stays closed and unread for a later search. The site's score is not changed on this evidence.

## 3. The watchlist

**Two entries meet every condition of ruling L5: WS02-NOA (low net operating assets) and WS18-RDM (research spending over market value). In the other reading of the same ruling, neither does** (`research/workstreams/phase_3/results/watchlist.json`; the rule was committed before it was run, and it was run once).

**Being on the list gives nothing but a place in the queue.** Ruling L5: "Being on it gives no second run, no place in the score, the site or a bot, and no claim. It names what to look at first if the search opens again." It does not say that either signal works. Neither cleared its bars, and neither passes the step above.

**When the rule was written, and what was known.**

- Ruling L5 was written on 28 Dec 2026, with the results of WS-06 and WS-02 known and those of WS-18 not. So for WS02-NOA it was written by people who had seen the result it lets in.
- What "in the S&P 400" means in it was settled by ruling L7 on 30 Dec 2026, **when every result was known**. It means that index's headline alone, which is what `PROGRAM.md` Section 6.4 judges there.
- **The choice decides the whole list.** The other reading asks for discovery, validation and the incremental row of the S&P 400 on the predicted side as well. It changes two entries, and they are the only two there are: WS02-NOA, whose validation months there are at -0.0151, and WS18-RDM, whose incremental row there is at -0.0003.

Each cell says whether the condition holds, with the mean rank IC or the t it was read from. "Line" is the one-sided 5% value of Student's t at the entry's own months. Every entry meets the first condition, that it was not promoted. The last two columns are the S&P 400 rows the other reading adds, and the entry's place in each reading.

| Entry | Discovery | Validation | Incremental row | S&P 400 headline | S&P 500 t at or over its line | S&P 400: discovery / validation / incremental row | By L5 as L7 reads it; by the other reading |
| --- | --- | --- | --- | --- | --- | --- | --- |
| WS06-REV1M | yes (+0.0222) | no (-0.0001) | yes (+0.0077) | yes (+0.0052) | no (+0.85; line 1.66) | +0.0129 / -0.0118 / +0.0023 | not on; not on |
| WS06-LOWVOL | no (-0.0052) | yes (+0.0455) | yes (+0.0066) | yes (+0.0132) | no (+0.45; line 1.66) | -0.0003 / +0.0381 / +0.0157 | not on; not on |
| WS06-SEASON | no (-0.0390) | yes (+0.0164) | no (-0.0192) | no (-0.0275) | no (-1.21; line 1.66) | -0.0467 / +0.0077 / -0.0371 | not on; not on |
| WS06-HIGH52 | yes (+0.0020) | yes (+0.0217) | yes (+0.0139) | yes (+0.0086) | no (+0.35; line 1.66) | +0.0032 / +0.0185 / +0.0100 | not on; not on |
| WS06-REVIND | yes (+0.0191) | no (-0.0030) | yes (+0.0068) | yes (+0.0000) | no (+0.92; line 1.66) | +0.0022 / -0.0047 / +0.0011 | not on; not on |
| WS06-INDMOM | yes (+0.0176) | yes (+0.0139) | yes (+0.0167) | yes (+0.0036) | no (+0.95; line 1.66) | +0.0022 / +0.0065 / +0.0065 | not on; not on |
| WS06-GOLDEN | yes (+0.0051) | yes (+0.0013) | yes (+0.0112) | no (-0.0020) | no (+0.16; line 1.66) | +0.0047 / -0.0149 / +0.0093 | not on; not on |
| WS06-RSI | yes (+0.0204) | no (-0.0047) | yes (+0.0086) | yes (+0.0020) | no (+0.74; line 1.66) | +0.0086 / -0.0119 / -0.0003 | not on; not on |
| WS06-MACD | yes (+0.0054) | yes (+0.0002) | no (-0.0047) | yes (+0.0043) | no (+0.22; line 1.66) | +0.0123 / -0.0126 / -0.0013 | not on; not on |
| WS06-BOLL | yes (+0.0248) | no (-0.0084) | yes (+0.0111) | yes (+0.0046) | no (+0.98; line 1.66) | +0.0110 / -0.0096 / +0.0015 | not on; not on |
| WS06-LOWIVOL | no (-0.0004) | yes (+0.0403) | yes (+0.0187) | yes (+0.0168) | no (+0.71; line 1.66) | +0.0083 / +0.0358 / +0.0218 | not on; not on |
| WS06-STEADY | yes (+0.0025) | yes (+0.0107) | yes (+0.0060) | yes (+0.0063) | no (+0.27; line 1.66) | -0.0033 / +0.0239 / +0.0152 | not on; not on |
| WS06-RESMOM | no (-0.0346) | yes (+0.0197) | no (-0.0056) | yes (+0.0096) | no (-0.32; line 1.67) | +0.0085 / +0.0106 / +0.0043 | not on; not on |
| WS02-GPA | yes (+0.0063) | no (-0.0207) | no (-0.0148) | no (-0.0083) | no (-0.14; line 1.66) | -0.0129 / +0.0021 / -0.0058 | not on; not on |
| WS02-NOA | yes (+0.0195) | yes (+0.0023) | yes (+0.0040) | yes (+0.0040) | yes (+1.83; line 1.66) | +0.0124 / -0.0151 / +0.0043 | **on**; not on |
| WS02-INVCH | no (-0.0046) | yes (+0.0158) | no (-0.0018) | yes (+0.0049) | no (+0.15; line 1.66) | +0.0034 / +0.0083 / +0.0068 | not on; not on |
| WS02-PACC | no (-0.0073) | yes (+0.0018) | no (-0.0070) | no (-0.0031) | no (-0.42; line 1.66) | +0.0066 / -0.0251 / -0.0051 | not on; not on |
| WS02-ACCR | no (-0.0206) | no (-0.0024) | no (-0.0181) | no (-0.0053) | no (-1.43; line 1.66) | -0.0079 / +0.0007 / -0.0174 | not on; not on |
| WS02-CFOA | yes (+0.0217) | yes (+0.0091) | yes (+0.0127) | yes (+0.0087) | no (+1.44; line 1.66) | +0.0033 / +0.0208 / +0.0124 | not on; not on |
| WS02-DGPA | no (-0.0179) | no (-0.0040) | no (-0.0212) | no (-0.0230) | no (-1.23; line 1.66) | -0.0309 / -0.0053 / -0.0210 | not on; not on |
| WS02-ALL | yes (+0.0047) | yes (+0.0028) | no (-0.0096) | no (-0.0064) | no (+0.51; line 1.66) | -0.0081 / -0.0027 / -0.0097 | not on; not on |
| WS18-RDM | yes (+0.0397) | yes (+0.0179) | yes (+0.0190) | yes (+0.0042) | yes (+2.19; line 1.66) | +0.0010 / +0.0114 / -0.0003 | **on**; not on |
| WS18-OCFP | no (-0.0177) | yes (+0.0402) | no (-0.0134) | yes (+0.0036) | no (+0.02; line 1.66) | -0.0172 / +0.0498 / -0.0115 | not on; not on |
| WS18-ALL | no (-0.0036) | yes (+0.0346) | no (-0.0041) | yes (+0.0025) | no (+0.51; line 1.66) | -0.0147 / +0.0407 / -0.0128 | not on; not on |

- **WS02-DGPA's "yes" is read with its side.** Its report for the S&P 400 says that it clears both bars at 5%. It does so on the side that was not predicted (-0.0230, t -2.32). That counts against it.
- **Conditions judged by a sign are weak.** A signal worth nothing passes each about half the time.

**Whose place the later corrections could have moved.** The bound of 28 Dec 2026 says how far each t could move at the very worst, now that the returns and the market caps are put right (Section 5). For nine entries that range has the line inside it. For each, the condition on t could have come out the other way in the worst case. None is shown to have. WS-18 ran on the corrected tables, so it is not in the bound.

| Entry | Its t in the S&P 500 | Its line | Its t could be, in the worst case |
| --- | --- | --- | --- |
| WS06-LOWVOL | +0.45 | 1.66 | -0.78 to +1.84 |
| WS06-HIGH52 | +0.35 | 1.66 | -1.02 to +1.85 |
| WS06-REVIND | +0.92 | 1.66 | any |
| WS06-INDMOM | +0.95 | 1.66 | any |
| WS06-RSI | +0.74 | 1.66 | -0.25 to +1.99 |
| WS06-STEADY | +0.27 | 1.66 | -1.60 to +2.27 |
| WS06-RESMOM | -0.32 | 1.67 | -5.85 to +4.75 |
| WS02-NOA | +1.83 | 1.66 | +1.30 to +2.49 |
| WS02-CFOA | +1.44 | 1.66 | +1.21 to +1.68 |

## 4. What these months could have missed

**The answer stands as it is: not shown.** This section is about how much that answer can carry. It is not a second opinion on any signal.

The table gives the chance that an entry clears both of its bars in the S&P 500, if its true rank IC were the size at the head of the column. Each pair is the lowest and the highest entry of the group. It is worked out from the entries' own months, as if one month told nothing of the next (`research/reviews/ws_06/results/power_check.json`, `research/workstreams/ws_02/results/power.json`, `research/workstreams/ws_18/results/power.json`).

| Workstream | Tier | Entries | True rank IC 0.01 | True rank IC 0.02 | True rank IC 0.03 | True rank IC 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| WS-06 | A | 5 | 3.6% to 5.8% | 7.4% to 16.8% | 13.8% to 36.4% | 35.0% to 81.1% |
| WS-06 | B | 8 | 0.4% to 0.8% | 1.3% to 4.3% | 3.6% to 16.3% | 17.2% to 68.7% |
| WS-02 | A | 5 | 6.0% to 17.4% | 19.9% to 63.3% | 44.7% to 94.7% | 90.2% to over 99.9% |
| WS-02 | B | 3 | 0.9% to 2.5% | 5.5% to 22.4% | 21.0% to 67.1% | 77.8% to 99.8% |
| WS-18 | A | 2 | 4.4% to 4.8% | 12.8% to 14.8% | 27.2% to 34.8% | 67.4% to 82.1% |
| WS-18 | B | 1 | 0.5% | 2.5% | 8.8% | 43.7% |

- **The sizes expected before the runs were 0.005 to 0.02.** An effect of that size would mostly have been missed.
- **At 0.05 it differs by group.** Five of WS-02's eight entries would almost surely have been seen (95% or more). No entry of WS-06 or WS-18 has a chance that high.
- **What the months leave possible** was worked out for WS-02 and WS-18, each entry read by itself at 95% in the S&P 500. A true rank IC of 0.05 is outside for all eight of WS-02's, and for two of WS-18's three. For WS18-RDM it is inside. A true rank IC of 0.01 is inside or at the edge for all eleven. No such intervals were made for WS-06.
- **Passing everything is harder than clearing the bars.** The chances above leave out the signs, the S&P 400 and the false-discovery step.
- **Every test shares the same stretch of time**, January 2016 to May 2024, so the results share whatever was unusual about it. The entries also overlap: several rank the stocks much alike. They are not 24 separate answers.
- **It is an answer about these definitions**, on large and middle-sized US companies, held for one month. At 63 and 126 trading days each report also gives a verdict, on dates whose holds do not overlap, which is no part of a tier's rule. Of those 96 verdicts 7 clear both bars, where luck alone gives about 5: 2 on the predicted side (WS02-NOA in the S&P 500 and WS06-REVIND in the S&P 400, both at 126 trading days) and 5 on the other. Small companies and other definitions were not judged.
- **It is no answer about the ideas of the workstreams that never opened**: valuation, debt, earnings surprises, analysts, investment and issuance, insiders, filing text, news, short interest, macro and events. WS-18 took three ideas from two of them.

## 5. The nine verdicts that could have changed in the worst case

The 21 entries of WS-06 and WS-02, the known nulls and the 2016 to 2021 test ran before 57 days of returns and the last market caps were put right. They stand as recorded, and none is run again (ruling L6). A bound was made of how far each could move if every unknown went as far as it could, all the same way (`research/workstreams/phase_2/results/returns_d_bound.json`; report 02d, D.4). Nine verdicts could have changed in the worst case:

| Verdict | Index | What the bound turns on |
|---|---|---|
| WS06-INDMOM | S&P 500 | How far the signal itself moved is not known. The bound settles nothing |
| WS06-RESMOM | S&P 500 | The same |
| WS06-REVIND | S&P 500 | The same |
| WS06-SEASON | S&P 500 | The same, but that its t reaches +0.98 at most, so it could change only on the side that was not predicted |
| WS02-ACCR | S&P 500 | The returns alone, on the side that was not predicted |
| WS02-NOA | S&P 500 | The returns alone. Its t could reach +2.49, over both of its bars (1.98 and 2.25) |
| P1-KNOWN-NULL-3 | S&P 500 | The returns alone. It is noise that cleared its bar, and could only go back to "not shown" |
| WS00-H2016, the 2016 to 2021 test | S&P 500 | How far the score's own momentum moved is not known |
| WS00-H2016, the 2016 to 2021 test | S&P 400 | The same |

**None is shown to have changed**, and the bound is no sign that any of them works. The same corrections left the 2021 to 2026 figure of the site's score at +0.0275 in the S&P 500, and moved it from +0.0203 to +0.0205 in the S&P 400.

## 6. What the site may and may not say about its score

The site is not changed here. This is a list of claims with the evidence for each. A change of its words is production work, on the Phase 4 list (`research/registry/ws-00.yaml`, `the_site_calls_the_score_validated`).

| Claim | Does the evidence carry it? | The evidence |
|---|---|---|
| "The score is not shown to predict returns" | Yes | 2016 to 2021: S&P 500 -0.0066 (t -0.44), S&P 400 -0.0192 (t -1.34). 2021 to 2026: +0.0275 (t 1.81) and +0.0205 (t 1.51), where the bar is 2.00. (Phase 0 measured the first as +0.0274, t 1.80, which is what Section 2 reads.) |
| "In 2016 to 2021 the score pointed the wrong way and since 2021 the right way, each time by no more than luck alone could give" | Yes, with both periods given together | The same two figures. In 2016 to 2021 it pointed the wrong way in both indexes, also by no more than luck could give |
| "The score is a summary of a company's figures, with the reason for each part" | Yes | That is how it is made. It is a description and not a forecast |
| "Two of its six parts, news sentiment and analysts, are left out of the index validation and were not tested by the research program" | Yes | They carry 25% of its weight, and the monthly validation switches them off (report 00, Section 1). The site's own test of one stock uses analysts, and news sentiment only if its box is ticked, on what the page itself calls a small sample. |
| "24 further signals were tested by rules fixed beforehand, and none was shown" | Yes | Sections 2 and 3; the findings reports of WS-06, WS-02 and WS-18 |
| "The score is validated", "the score works", "a real but faint edge" | No | It is not shown in either period |
| "It has a rank IC of about +0.05" (t 2.15, or 2.05) | Not as a finding | The monthly job applies today's list of companies to every past date, and its market cap let later splits leak in. With both put right the score reads +0.0275 (t 1.81) at one month |
| "Valuation alone clears its bar" (t 3.08, or 3.12) | No | With both errors put right its t is 1.05 on the job's own dates and 1.17 at one month. In 2016 to 2021 it is 0.55 |
| "It works in large companies and not in middle-sized ones" | No | The gap was +0.023 by the site's method at one month (today's lists, its market cap, prices alone), and +0.001 on the true members. The score is not shown in either |
| "About two-thirds of it is genuine stock selection" | No | It divides up an effect that is not itself shown |
| "Stocks marked Strong Buy do better" | No | On corrected data the labels are in the right order in the S&P 500, and no label is beyond its bar (registry WS00-C1) |
| "A point of score has been worth about +0.28% a year" (the projection's lean) | No | The rate was measured on the monthly job's figures, with both errors in. The lean is switched off in the code, and the words still stand |
| "The score has shown predictive power for this stock" | No | One stock's own dates cannot say, as the page itself says, and the program did not test it |
| "The score has been proved worthless" | No | "Not shown" is not that. Section 4 says what could have been missed |
| "The bots show whether the score works" | No | Three months of returns cannot say (Section 7) |
| Any claim that leans on WS02-NOA or WS18-RDM | No | Ruling L5: "no claim" |

**Where today's words go further than the evidence**, read in the files on `main` on 30 Dec 2026 and not changed:

- `README.md`, "What it found", says "Real, but faint", "About two-thirds is genuine stock selection" and "The composite works".
- `app/pages/2_screener.py`, in the note on the S&P 400 rows, says that "the S&P 500 shows a faint but real tilt".
- `app/pages/6_validation.py`, in its audit note, says rightly that the result was overstated and is not significant, though its "the edge is smaller" still speaks of an edge. It also says "A corrected test is being built." That test has been built and run.

These three are examples, not the whole list. The check of this report found 37 places: `research/reviews/closing_report/site_words.csv`. Phase 4 lists the pages and the words from the site itself.

The site's warnings that the score is not a prediction, and its "not statistically significant" labels, are carried by the evidence.

## 7. The five bots

**What is known** (report 00, Section 6). From 31 Aug to 1 Dec 2026, 65 sessions, SPY returned -3.41% with dividends.

| Bot | Return | Against SPY, points | Largest fall |
|---|---|---|---|
| Golden cross | -3.00% | +0.41 | -11.5% |
| Strong Buy | -5.98% | -2.57 | -14.7% |
| Top decile | -6.52% | -3.11 | -13.7% |
| Top 15 | -13.43% | -10.02 | -24.5% |
| Creator | -14.46% | -11.05 | -28.6% |

- **Four trail SPY. Golden cross has never placed an order of its own**: its account holds SPY from a test on launch day, so its result is SPY's. Its -3.00% is before a SPY dividend of 0.25 points that the account was owed and not paid. (Report 00's first page says that all five trail. Its own table, above, says four.)
- **Over 58 months to 31 Jul 2026, backtests on the corrected scores are 8.6 points a year lower, on average, than on the site's scores**: 5.9% to 18.9% a year against 17.2% to 25.7%, where SPY gave 13.4%. The best Deflated Sharpe Ratio on corrected scores is 0.18 (0.88 on the site's), and the bar is 0.95. They are backtests of the four-factor score, and the bots trade the six-factor one: a stand-in, as report 00 says.
- **Golden cross, 1993 to 2026**: 9.21% a year against SPY's 10.68%, with a largest fall of -32.3% against -55.2%. It has fallen less and earned less.
- **The bots do what their rules say.** The simulator gives back 130 of golden cross's 131 decisions, 42 of 42 of creator's, and 6 of 6 for each of the three bots that buy on the score. Six runs each is a thin check.
- **Orders queued for the open cost 17.9 basis points on average** against the official open (224 fills): 7.2 when filled in the first minute and 32.0 later. The middle one cost 2.0.
- **Top 15 is outside its backtest's range**, at its 1% point. Six possible reasons are written down and none is tested.
- **Nobody can tell the bots from SPY soon.** At a skill that would be very good, an information ratio of 0.5, it takes about 16 years to reach a t of 2, and at 0.3 about 44 (`research/literature/ws-15-portfolio.md`, Section 10). Those are the waits for an even chance. The note calls 16 years optimistic.

**What the program gives the bot project**

- Three of the bots buy on the score, and the score is not shown. So there is no measured reason to expect them to beat SPY. That is a finding, and it is the main one for the bots.
- A simulator that reproduces the live bots, true membership, corrected prices and returns with dividends in them.
- What the papers say of building such a portfolio: keep turnover down with a band between buying and selling, charge real costs, count every variant tried, and use live months to check that a bot runs as designed and not that it has skill.
- Rules already decided for that work (registry `ws-00.yaml`, `phase_5_conventions`): every account is measured on total return, golden cross's result does not count until its first own order, and what happens to a paused bot's holdings is settled first.

**What it does not give**

- A signal to trade. None of the 24 is one, and nor are the two on the watchlist.
- A test of golden cross's own rule. WS06-GOLDEN ranks stocks against each other, which is another question.
- A better set of rules. None is proposed here.

## 8. What would open the search again

Only one of these two, and only by a new ruling (F3). Neither is a proposal.

- **A new source of data**: one the program has not read, free or priced for the owner to decide, that gives each figure with the day it became public, for the companies that left the indexes as well as those that stayed, over enough months to be judged.
- **A longer history**: true membership, prices of the companies that are gone, and filings by the day they became public, for enough years before 2016 to bring the 101 months to somewhere between 155 and 370, which is what a true rank IC of 0.02 needs for an even chance at tier A (calm signals from filings at the low end, price signals at the high; `research/workstreams/phase_2/results/next_workstream_chances.json`).

What stands in the way of the second is known: the free prices start on 4 January 2016, and in 2012 the filings gave all three of the score's accounting parts for 37% of the companies that were in an index in 2021 to 2026.

## 9. What was built that stays useful

| What | What it is good for |
|---|---|
| The Factor Lab (`research/lab/`) | One call judges one signal, from its registry entry or not at all. It refuses the lockbox, a second run, and a signal that plainly sees the future (a small leak it would not see) |
| The noise bar | The usual test is too easy: 7.25% of made-up signals passed it where 5% is honest. Without the second bar WS18-RDM would have read as shown at its headline |
| True membership of both indexes, with the companies that left | It removes the error that most flattered the site's own figures |
| Prices and returns corrected from filings | 57 days alone where a holder had something other than what the free prices say, each traced to a filing or a ruling |
| 40 figures from company filings, by the day they became public, with six standing checks | Any later work on accounts starts from them |
| The bot simulator | A change to a bot can be tried on the past first |
| The snapshot job | It keeps the scores, headlines and targets that cannot be collected later. It is the start of a new source of data |
| The registry, the logs and the reviews | Every test, the failures included, can be checked by somebody who was not there |

## 10. What went wrong on the way, and what it cost

| What went wrong | What it cost |
|---|---|
| The first gate on made-up signals failed (P1-G7) | A study, a second bar and three more gates. It stays failed on the record |
| The one-time test of the score stopped with an error before it wrote a figure, because its rehearsal had run both halves together | One of the 65 tests is that stopped run |
| The tables of filed figures had wrong figures that their first checks could not see | They were made four times by 24 Dec 2026, and a sixth check was added |
| Market caps were wrong around deals and for companies with two classes of share | Seven builds of the universe table, from 5 to 28 Dec 2026: five by 11 Dec, a sixth on 25 and 26 Dec, mostly for the deals, and a seventh on 28 Dec for ruled share counts and the returns |
| **The free prices missed hand-outs of shares, and it was found after 21 entries had run** | The largest cost. Nine verdicts carry the words "could have changed in the worst case", and for six of them the bound turns on a move that is not known, and for four of those it settles nothing. It also took 140 calls to SEC and 29 to Alpaca |
| WS18-NSI's share counts failed their check | The entry was dropped before registration, so one of the last three ideas was never tested |
| WS06-STEADY gave companies with equal values unequal ones | Its small signs cannot be vouched for. The unequal values alone cannot change its verdict (its review, issue 2) |
| A report's "clears both bars" gave no side | WS02-DGPA's "yes" has to carry a note wherever it is read |
| The watchlist's rule had words that could be read two ways, and this was settled after every result was known | The list's whole content turns on that choice (Section 3) |
| How little about 100 months can see was measured from the entries themselves only after WS-06 had run. The estimate before it was too hopeful | Most of the 24 tests had a poor chance from the start, at the sizes expected |

In time, the program ran from 2 to 30 December 2026.

## 11. What is still open

- **In the lab**, none of which touches a recorded result: the acceptance day of one Salesforce report, FFIN's split counted twice in its share count, a helper that stops in one odd month that neither index has, and result files that do not name the tables they were made on. The hand-over has each.
- **In production**, for its owner to decide: the 20 items of the Phase 4 list, one of them already built. One of the rest is the site's words (Section 6). Whether the site's prices miss the same hand-outs as the lab's did has not been looked at.
- **For the bots**: why Top 15 is outside its range, and the dividends owed against those paid.
- **If the lockbox is ever opened**: 13 spin-offs to settle first, a check of every ruled table on the new prices, and a change of code (`phase_3_list`).
- **Known limits that stand**: today's industry labels are used for the past, and the score's four controls skip a quarter on about 84% of name-dates.

## 12. The program's own definition of done

`PROGRAM.md` Section 12, point by point.

| Point | Status | Why |
|---|---|---|
| A Factor Lab that any future idea can be tested in within a day, with the protocol enforced in code | **Met**, for ideas whose data the lab holds | WS-18's three entries were registered at 9:42am on 29 Dec 2026 and the last result was recorded at 9:35pm. An idea that needs new data takes longer |
| A findings report for every workstream, each reviewed by the red team | **Met for the three that ran, and no longer asked for the rest** | WS-06, WS-02 and WS-18 each have a report and a review. WS-00's is report 00. WS-01, WS-03 to WS-05 and WS-07 to WS-13 never opened, and by ruling F3 none does |
| A score calibrated to measured returns in both universes, which explains itself and warns when evidence is weak | **Not met** | There is no measured return to calibrate it to. It still explains itself and still warns, and nothing here changes that |
| Bots that are simple, backtested rules on that score, held against SPY, with honest live tracking | **Not met** | It asks for a score that is shown. The live record against SPY exists. Phase 5 has not started |
| A smaller codebase, one shared factor package, faster pages, tests green, free tiers | **Not met** | Phase 6 has not started. The owner approved labels for 38 features on 3 Dec 2026, and none has been removed. It does not wait on this evidence |
| A write-up that tells users plainly what the platform can and cannot do | **Not met on the site** | Sections 1 and 6 hold what such a page could say. The site is not changed here |

## 13. What was not done here

No entry and no gate was run, nothing was registered, and no recorded result, registry entry, findings report or review was changed. No return was read, and nothing from June 2024 on that was not already in a report. No call was made to SEC, Alpaca or Finnhub. No second look at any signal is proposed.
