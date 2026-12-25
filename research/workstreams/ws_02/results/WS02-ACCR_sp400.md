# WS02-ACCR on sp400

Workstream ws-02. Inputs: current_assets, cash, short_term_investments, current_liabilities, current_debt_all, debt_due_in_a_year, short_term_borrowings, depreciation, assets, operating_cash_flow, sic_codes. Lag rule: filed figures by the day each became public, up to the as-of day, the prior month's last trading day; no period ended over 200 days before it. Expected sign: 1. Reference: Sloan (1996), The Accounting Review 71(3).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit 64bd0c70c510a80408ed5a59b7e99401526cbcc2, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp400.parquet, SHA-256 1f62bbc887dbadd11e951d5b0f9fb68ad55b3369c8eeb78a1796f3994ac319b2; the run is on 40400 member months in 101 months.
The lab's table sic_codes was handed to the feature: universe_sp400.parquet, SHA-256 7b325239236baf2b846866965ba8a4c188e8641016ac762832440342f0853b34. A known limit: the SIC code is today's, applied to the past (registry WS00-L1): no free dated source of codes was found, so how many names changed industry in the window is not known.
The lab's table filed_figures was handed to the feature: filed_figures_sp400.parquet, SHA-256 0c6cffe53e74e2d0d07bc436d273c1cd47be4b5294bb3ef89868c3ced5c27e7a. A known limit: the score's four controls still skip the fourth quarter on about 84% of name-dates, and these figures do not. So a value or quality entry can look new only because it repairs that flaw, and its findings report says so beside the incremental row.
The lab's table filed_for was handed to the feature: filed_for_sp400.parquet, SHA-256 ad1c1de4d881c8096330808431cb100f857b48347768566489561b0fad1993ea. A known limit: a name with no company number that month has no row, and nor has one ruled blank there because the lab's lists gave it another company (JCI, CB, KNX and AVGO: filed_for_rulings.csv).
The lab's table market_caps was handed to the feature: universe_sp400.parquet, SHA-256 7b325239236baf2b846866965ba8a4c188e8641016ac762832440342f0853b34. A known limit: it needs a close on the day, so January 2016, scored before the first bar, has none. Its share count is the newer of two filed ones, at most 200 days old. JCI's is blank to August 2016, where the universe table has another company's share count.

## Registered, and the S&P 400's clause

Registry entry WS02-ACCR (ws_02.yaml, at commit 64bd0c7): tier A, predicted sign +1, noise seed 2000005.

**The S&P 400's clause (PROGRAM.md Section 6.4). On the predicted side: NO.** The headline mean rank IC at 21 trading days in this index is -0.0053; the feature's predicted sign is +1. For promotion PROGRAM.md Section 6.4 asks of the S&P 400 that the feature does not reverse: its headline mean IC is on the predicted side, judged by its sign; its bars are shown, and no verdict for promotion is taken from them.

The verdict at the registered tier is the S&P 500's alone: it is in the S&P 500's report, and none is given here. Promotion is that section's.

The FDR step's input is not given here: the FDR step's test is the entry's S&P 500 headline (PROGRAM.md Section 6.4): its input is in the S&P 500's report.

Run 1 of WS02-ACCR in the sp400.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | -0.0053 | -0.46 | -0.46 | 101 | 101.0 | 1.98 | 2.15 | 0.49 | -0.16 | no verdict |
| 63 trading days | -0.0213 | left out | left out | 97 | 32.3 | left out | left out | 0.42 | -0.59 | a verdict, below |
| 126 trading days | -0.0295 | left out | left out | 90 | 15.0 | left out | left out | 0.46 | -0.80 | a verdict, below |
| 252 trading days | -0.0554 | left out | left out | 78 | 6.5 | left out | left out | 0.37 | -1.63 | no verdict |

In the S&P 400's report this table gives no verdict at 21 trading days: the verdict at the registered tier is the S&P 500's alone (PROGRAM.md Section 6.4), and the S&P 400's clause is above. 63 and 126 trading days have a verdict, by both bars on the fixed offset: it is in the table "Both bars", below, and is not part of a tier's rule.

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC -0.0048 at 21 trading days, t -0.42, 101 dates.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 2000005. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | -0.46 | 1.98 | 2.15 (2.07 to 2.23) | 68.58% | 6.58% | 4000 | no |
| 21 | by split: discovery | -0.57 | 1.99 | 2.14 (2.07 to 2.20) | 61.15% | 6.93% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 0.03 | 2.04 | 2.15 (2.08 to 2.23) | 97.85% | 6.15% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | -1.44 | 1.98 | 2.20 (2.14 to 2.26) | 19.65% | 7.58% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (32 dates) | -1.09 | 2.04 | 2.02 (1.96 to 2.10) | 27.52% | 4.85% | 4000 | no |
| 126 | the fixed offset (15 dates) | -0.48 | 2.14 | 2.22 (2.16 to 2.29) | 63.95% | 5.85% | 4000 | no |

The noise features' t values are in research/workstreams/ws_02/results/WS02-ACCR_sp400_noise1.json: every noise bar here can be made from them again.

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | -0.46 | 2.87 | 3.09 (3.00 to 3.16) | 67.09% | 0.81% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-01 | 32 | -0.0254 | -1.09 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | -0.0231 | -1.12 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | -0.0155 | -0.69 | - | no verdict |
| 126 | 0 (fixed) | 2016-01 | 15 | -0.0160 | -0.48 | 2.14 | no |
| 126 | 1 | 2016-02 | 15 | -0.0376 | -1.21 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | -0.0246 | -0.75 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | -0.0430 | -1.36 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | -0.0281 | -0.87 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | -0.0274 | -0.66 | - | no verdict |
| 252 | 0 (fixed) | 2016-01 | 7 | -0.0828 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | -0.0559 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | +0.0099 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | +0.0200 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | +0.0068 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | -0.0356 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | -0.0544 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | -0.1081 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | -0.0846 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | -0.0972 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | -0.1165 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | -0.0988 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | +0.21 | -0.31 | +0.06 | +0.18 | -0.14 | -0.36 | no |
| 63 | +1.03 | -1.01 | -0.31 | +0.63 | -0.34 | -1.37 | no |
| 126 | +2.13 | -2.05 | -0.77 | +0.71 | -0.02 | -2.15 | no |
| 252 | +3.94 | -2.68 | -0.98 | +0.02 | -0.30 | -4.25 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 101 (the top fifth's edge: 0); at 63 trading days 0 of 97 (the top fifth's edge: 0); at 126 trading days 0 of 90 (the top fifth's edge: 0); at 252 trading days 0 of 78 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | -0.14 | -0.17 | 101 | 101 |
| 63 | -0.34 | -0.36 | 97 | 97 |
| 126 | -0.02 | -0.13 | 90 | 90 |
| 252 | -0.30 | -1.40 | 78 | 78 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | -0.0053 |
| 63 | -0.0213 |
| 126 | -0.0295 |
| 252 | -0.0554 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.187. Cost drag at 20 basis points a side: 0.90% a year (at 10 basis points a side: 0.45% a year).

Months in which equal values cross the edge of the top fifth: 0 of 101.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0174 (t -1.44, Newey-West t -1.44, bar 1.98, 99 dates). In the predicted direction: no (the feature's predicted sign: positive). Its own noise bar, 2.20, is shown beside it: no verdict is taken from it.
Measured on 99 months and 10208 name-months (103 names a month on average); the headline on 101 months and 13200 name-months (131 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0388 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 9729 name-months (102 names a month on average); the headline on 97 months and 12603 name-months (130 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0396 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 8950 name-months (102 names a month on average); the headline on 90 months and 11647 name-months (129 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0531 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 7613 name-months (100 names a month on average); the headline on 78 months and 10010 name-months (128 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0079 | -0.57 | -0.57 | 70 | 70.0 | 1.99 | 0.47 | -0.24 | the predicted sign: no |
| split: validation | +0.0007 | 0.03 | 0.03 | 31 | 31.0 | 2.04 | 0.52 | 0.02 | the predicted sign: yes |
| block: 2016-2018 | +0.0072 | 0.43 | 0.43 | 36 | 36.0 | 2.03 | 0.53 | 0.25 | no verdict: no noise bar |
| block: 2019-2021 | -0.0263 | -1.24 | -1.24 | 36 | 36.0 | 2.03 | 0.39 | -0.72 | no verdict: no noise bar |
| block: 2022-2024 | +0.0054 | 0.24 | 0.24 | 29 | 29.0 | 2.05 | 0.55 | 0.16 | no verdict: no noise bar |
| market: down | -0.0030 | -0.23 | -0.23 | 42 | 42.0 | 2.02 | 0.52 | -0.13 | no verdict: no noise bar |
| market: up | -0.0069 | -0.39 | -0.39 | 59 | 59.0 | 2.00 | 0.46 | -0.18 | no verdict: no noise bar |
| sector: Banks / Financials | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Biotech / Pharma | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Energy | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: General | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Healthcare Services | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0049 | 0.32 | 0.32 | 101 | 101.0 | 1.98 | 0.53 | 0.11 | no verdict: no noise bar |
| sector: Real Estate / REITs | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0158 | 0.70 | 0.70 | 101 | 101.0 | 1.98 | 0.55 | 0.24 | no verdict: no noise bar |
| sector: Technology / Software | -0.0316 | -0.46 | -0.46 | 18 | 18.0 | 2.11 | 0.50 | -0.37 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector-neutral | -0.0102 | -0.99 | -0.99 | 101 | 101.0 | 1.98 | 0.46 | -0.34 | no verdict: no noise bar |
| size-neutral | -0.0086 | -0.78 | -0.78 | 100 | 100.0 | 1.98 | 0.52 | -0.27 | no verdict: no noise bar |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Biotech / Pharma: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 9). sector: Energy: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 13). sector: General: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 12). sector: Healthcare Services: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 16). sector: Real Estate / REITs: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 7). sector: Utilities: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 10).

Names left out of the sector-neutral figure: 500; of the size-neutral: 347.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0231 | left out | left out | 68 | 22.7 | left out | 0.41 | -0.65 | no verdict |
| split: validation | -0.0172 | left out | left out | 29 | 9.7 | left out | 0.45 | -0.46 | no verdict |
| block: 2016-2018 | -0.0013 | left out | left out | 36 | 12.0 | left out | 0.50 | -0.05 | no verdict |
| block: 2019-2021 | -0.0453 | left out | left out | 34 | 11.3 | left out | 0.29 | -1.10 | no verdict |
| block: 2022-2024 | -0.0179 | left out | left out | 27 | 9.0 | left out | 0.48 | -0.46 | no verdict |
| market: down | -0.0204 | left out | left out | 34 | 11.3 | left out | 0.38 | -0.70 | no verdict |
| market: up | -0.0219 | left out | left out | 63 | 21.0 | left out | 0.44 | -0.55 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Industrials / Materials | +0.0051 | left out | left out | 97 | 32.3 | left out | 0.52 | 0.10 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | -0.0081 | left out | left out | 97 | 32.3 | left out | 0.48 | -0.12 | no verdict |
| sector: Technology / Software | -0.0145 | left out | left out | 18 | 6.0 | left out | 0.61 | -0.22 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | -0.0173 | left out | left out | 97 | 32.3 | left out | 0.51 | -0.54 | no verdict |
| size-neutral | -0.0200 | left out | left out | 96 | 32.0 | left out | 0.47 | -0.59 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Biotech / Pharma: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 9). sector: Energy: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 13). sector: General: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 12). sector: Healthcare Services: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 16). sector: Real Estate / REITs: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 7). sector: Utilities: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 10).

Names left out of the sector-neutral figure: 485; of the size-neutral: 332.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0351 | left out | left out | 65 | 10.8 | left out | 0.40 | -0.96 | no verdict |
| split: validation | -0.0148 | left out | left out | 25 | 4.2 | left out | 0.60 | -0.39 | no verdict |
| block: 2016-2018 | -0.0160 | left out | left out | 36 | 6.0 | left out | 0.44 | -0.59 | no verdict |
| block: 2019-2021 | -0.0558 | left out | left out | 31 | 5.2 | left out | 0.35 | -1.26 | no verdict |
| block: 2022-2024 | -0.0151 | left out | left out | 23 | 3.8 | left out | 0.61 | -0.39 | no verdict |
| market: down | -0.0484 | left out | left out | 26 | 4.3 | left out | 0.38 | -1.31 | no verdict |
| market: up | -0.0218 | left out | left out | 64 | 10.7 | left out | 0.48 | -0.59 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Industrials / Materials | -0.0320 | left out | left out | 90 | 15.0 | left out | 0.36 | -0.65 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | -0.0364 | left out | left out | 90 | 15.0 | left out | 0.41 | -0.59 | no verdict |
| sector: Technology / Software | -0.0135 | left out | left out | 18 | 3.0 | left out | 0.50 | -0.23 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | -0.0239 | left out | left out | 90 | 15.0 | left out | 0.34 | -0.84 | no verdict |
| size-neutral | -0.0213 | left out | left out | 89 | 14.8 | left out | 0.45 | -0.61 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Biotech / Pharma: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 9). sector: Energy: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 11). sector: General: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 12). sector: Healthcare Services: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 16). sector: Real Estate / REITs: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 7). sector: Utilities: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 10).

Names left out of the sector-neutral figure: 458; of the size-neutral: 310.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0631 | left out | left out | 58 | 4.8 | left out | 0.34 | -1.68 | no verdict |
| split: validation | -0.0331 | left out | left out | 20 | 1.7 | left out | 0.45 | -1.68 | no verdict |
| block: 2016-2018 | -0.0462 | left out | left out | 36 | 3.0 | left out | 0.36 | -1.77 | no verdict |
| block: 2019-2021 | -0.0810 | left out | left out | 24 | 2.0 | left out | 0.38 | -1.63 | no verdict |
| block: 2022-2024 | -0.0397 | left out | left out | 18 | 1.5 | left out | 0.39 | -2.01 | no verdict |
| market: down | -0.0981 | left out | left out | 18 | 1.5 | left out | 0.22 | -2.63 | no verdict |
| market: up | -0.0426 | left out | left out | 60 | 5.0 | left out | 0.42 | -1.32 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Industrials / Materials | -0.0667 | left out | left out | 78 | 6.5 | left out | 0.26 | -1.59 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | -0.0450 | left out | left out | 78 | 6.5 | left out | 0.37 | -0.71 | no verdict |
| sector: Technology / Software | -0.0247 | left out | left out | 18 | 1.5 | left out | 0.61 | -0.32 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | -0.0338 | left out | left out | 78 | 6.5 | left out | 0.40 | -1.27 | no verdict |
| size-neutral | -0.0497 | left out | left out | 77 | 6.4 | left out | 0.39 | -1.76 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Biotech / Pharma: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 9). sector: Energy: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 11). sector: General: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 12). sector: Healthcare Services: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 16). sector: Real Estate / REITs: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 7). sector: Utilities: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 10).

Names left out of the sector-neutral figure: 404; of the size-neutral: 284.

## 9. Coverage

All: 13200 of 40400 name-months have a value (32.7%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6002 | 0 | 0.0 |
| Biotech / Pharma | 1318 | 431 | 32.7 |
| Energy | 1798 | 672 | 37.4 |
| General | 1883 | 792 | 42.1 |
| Healthcare Services | 2288 | 1018 | 44.5 |
| Industrials / Materials | 9806 | 4354 | 44.4 |
| Real Estate / REITs | 3693 | 0 | 0.0 |
| Retail / Consumer | 6012 | 2964 | 49.3 |
| Technology / Software | 4630 | 1764 | 38.1 |
| Telecom / Media | 1093 | 430 | 39.3 |
| Utilities | 1675 | 775 | 46.3 |

Lowest months: 2018-07-02: 25.2%; 2018-06-01: 25.8%; 2016-07-01: 26.0%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 0.

Names the price door refused: 0 (no price file: 0; any other reason: 0).

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha -0.160% a hold; CMA -0.217; HML +0.250; Mkt-RF +0.047; Mom +0.067; RMW +0.015; SMB +0.091. R squared 0.199, 101 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

