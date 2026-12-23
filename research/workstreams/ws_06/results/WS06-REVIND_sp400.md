# WS06-REVIND on sp400

Workstream ws-06. Inputs: prices, sic_codes. Lag rule: the closes up to the as-of day, the prior month's last trading day; nothing later is handed over. Expected sign: 1. Reference: Hameed and Mian (2015), JFQA 50(1-2); Da, Liu and Schaumburg (2014), Management Science 60(3).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit 9c9740f26703d9180e19a2ce124329e70578f353, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp400.parquet, SHA-256 1f62bbc887dbadd11e951d5b0f9fb68ad55b3369c8eeb78a1796f3994ac319b2; the run is on 40400 member months in 101 months.
The lab's table sic_codes was handed to the feature: universe_sp400.parquet, SHA-256 7b325239236baf2b846866965ba8a4c188e8641016ac762832440342f0853b34. A known limit: the SIC code is today's, applied to the past (registry WS00-L1): no free dated source of codes was found, so how many names changed industry in the window is not known.

## Registered, and the S&P 400's clause

Registry entry WS06-REVIND (ws_06.yaml, at commit 9c9740f): tier B, predicted sign +1, noise seed 6000105.

**The S&P 400's clause (PROGRAM.md Section 6.4). On the predicted side: YES. Clears both bars at 5%: NO.** The headline mean rank IC at 21 trading days in this index is +0.0000; the feature's predicted sign is +1. For promotion PROGRAM.md Section 6.4 asks of the S&P 400 that its headline clears both bars at 5%; or, with a reason registered before its run, that it does not reverse there (its headline mean IC is on the predicted side).

The verdict at the registered tier is the S&P 500's alone: it is in the S&P 500's report, and none is given here. Promotion is that section's.

The FDR step's input is not given here: the FDR step's test is the entry's S&P 500 headline (PROGRAM.md Section 6.4): its input is in the S&P 500's report.

Run 1 of WS06-REVIND in the sp400.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0000 | 0.00 | 0.00 | 99 | 99.0 | 1.98 | 2.02 | 0.47 | 0.00 | no verdict |
| 63 trading days | +0.0040 | left out | left out | 95 | 31.7 | left out | left out | 0.53 | 0.13 | no verdict |
| 126 trading days | +0.0019 | left out | left out | 88 | 14.7 | left out | left out | 0.49 | 0.07 | no verdict |
| 252 trading days | +0.0046 | left out | left out | 76 | 6.3 | left out | left out | 0.46 | 0.15 | no verdict |

In the S&P 400's report this table gives no verdict: the verdict at the registered tier is the S&P 500's alone (PROGRAM.md Section 6.4), and the S&P 400's clause is above.

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0007 at 21 trading days, t 0.06, 99 dates.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 6000105. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.00 | 1.98 | 2.02 (1.97 to 2.09) | 99.75% | 5.40% | 4000 | no |
| 21 | by split: discovery | 0.17 | 2.00 | 2.07 (2.01 to 2.15) | 87.12% | 5.95% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | -0.21 | 2.04 | 2.13 (2.07 to 2.18) | 83.88% | 5.95% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 0.11 | 1.98 | 2.20 (2.13 to 2.28) | 91.80% | 7.30% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (31 dates) | 1.68 | 2.04 | 2.00 (1.94 to 2.05) | 9.83% | 4.47% | 4000 | no |
| 126 | the fixed offset (14 dates) | 2.59 | 2.16 | 2.20 (2.10 to 2.27) | 2.30% | 5.17% | 4000 | yes |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.00 | 2.87 | 2.90 (2.84 to 2.97) | 99.74% | 0.55% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-04 | 31 | +0.0345 | 1.68 | 2.04 | no |
| 63 | 1 | 2016-05 | 32 | -0.0061 | -0.37 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | -0.0153 | -0.83 | - | no verdict |
| 126 | 0 (fixed) | 2016-07 | 14 | +0.0340 | 2.59 | 2.16 | yes |
| 126 | 1 | 2016-08 | 14 | -0.0056 | -0.21 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | -0.0127 | -0.61 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | +0.0167 | 0.48 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | -0.0210 | -1.10 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | +0.0036 | 0.14 | - | no verdict |
| 252 | 0 (fixed) | 2017-01 | 6 | +0.0517 | - | - | figures only |
| 252 | 1 | 2017-02 | 6 | +0.0405 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | -0.0106 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | +0.0291 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | -0.0247 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | -0.0327 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | +0.0429 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | -0.0305 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | -0.0143 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | +0.0030 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | -0.0328 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | +0.0434 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.03 | -0.05 | -0.06 | +0.02 | +0.13 | +0.16 | no |
| 63 | -0.35 | -0.01 | -0.03 | +0.04 | +0.35 | +0.70 | no |
| 126 | -0.53 | +0.09 | +0.36 | -0.09 | +0.17 | +0.70 | no |
| 252 | -0.33 | -0.57 | +0.03 | -0.21 | +1.08 | +1.41 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 99 (the top fifth's edge: 0); at 63 trading days 0 of 95 (the top fifth's edge: 0); at 126 trading days 0 of 88 (the top fifth's edge: 0); at 252 trading days 0 of 76 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.13 | -0.06 | 99 | 99 |
| 63 | +0.35 | -0.25 | 95 | 95 |
| 126 | +0.17 | -1.08 | 88 | 88 |
| 252 | +1.08 | -2.22 | 76 | 76 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0000 |
| 63 | +0.0040 |
| 126 | +0.0019 |
| 252 | +0.0046 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.770. Cost drag at 20 basis points a side: 3.69% a year (at 10 basis points a side: 1.85% a year).

Months in which equal values cross the edge of the top fifth: 0 of 99.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0011 (t 0.11, Newey-West t 0.11, bar 1.98, 99 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.20, is shown beside it: no verdict is taken from it.
Measured on 99 months and 25136 name-months (254 names a month on average); the headline on 99 months and 32236 name-months (326 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0002 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 24092 name-months (254 names a month on average); the headline on 95 months and 30950 name-months (326 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0029 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 22286 name-months (253 names a month on average); the headline on 88 months and 28723 name-months (326 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0009 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 19153 name-months (252 names a month on average); the headline on 76 months and 24882 name-months (327 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0022 | 0.17 | 0.17 | 68 | 68.0 | 2.00 | 0.49 | 0.07 | the predicted sign: yes |
| split: validation | -0.0047 | -0.21 | -0.21 | 31 | 31.0 | 2.04 | 0.45 | -0.13 | the predicted sign: no |
| block: 2016-2018 | -0.0007 | -0.06 | -0.06 | 34 | 34.0 | 2.03 | 0.50 | -0.04 | no verdict: no noise bar |
| block: 2019-2021 | +0.0074 | 0.34 | 0.34 | 36 | 36.0 | 2.03 | 0.50 | 0.20 | no verdict: no noise bar |
| block: 2022-2024 | -0.0082 | -0.35 | -0.35 | 29 | 29.0 | 2.05 | 0.41 | -0.23 | no verdict: no noise bar |
| market: down | -0.0342 | -2.13 | -2.13 | 41 | 41.0 | 2.02 | 0.37 | -1.15 | no verdict: no noise bar |
| market: up | +0.0242 | 1.67 | 1.67 | 58 | 58.0 | 2.00 | 0.55 | 0.76 | no verdict: no noise bar |
| sector: Banks / Financials | -0.0221 | -1.22 | -1.22 | 99 | 99.0 | 1.98 | 0.42 | -0.43 | no verdict: no noise bar |
| sector: Biotech / Pharma | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Energy | +0.0965 | 1.49 | 1.49 | 21 | 21.0 | 2.09 | 0.57 | 1.13 | no verdict: no noise bar |
| sector: General | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Healthcare Services | -0.0159 | -0.65 | -0.65 | 81 | 81.0 | 1.99 | 0.44 | -0.25 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0005 | 0.03 | 0.03 | 99 | 99.0 | 1.98 | 0.49 | 0.01 | no verdict: no noise bar |
| sector: Real Estate / REITs | +0.0054 | 0.22 | 0.22 | 99 | 99.0 | 1.98 | 0.54 | 0.08 | no verdict: no noise bar |
| sector: Retail / Consumer | -0.0136 | -0.69 | -0.69 | 99 | 99.0 | 1.98 | 0.44 | -0.24 | no verdict: no noise bar |
| sector: Technology / Software | +0.0084 | 0.46 | 0.46 | 99 | 99.0 | 1.98 | 0.53 | 0.16 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | -0.2722 | - | - | 1 | 0.0 | - | 0.00 | - | no verdict: no noise bar |
| sector-neutral | -0.0007 | -0.06 | -0.06 | 99 | 99.0 | 1.98 | 0.51 | -0.02 | no verdict: no noise bar |
| size-neutral | +0.0000 | 0.00 | 0.00 | 99 | 99.0 | 1.98 | 0.54 | 0.00 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 20; of the size-neutral: 569.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0077 | left out | left out | 66 | 22.0 | left out | 0.48 | -0.25 | no verdict |
| split: validation | +0.0307 | left out | left out | 29 | 9.7 | left out | 0.62 | 1.04 | no verdict |
| block: 2016-2018 | -0.0112 | left out | left out | 34 | 11.3 | left out | 0.47 | -0.53 | no verdict |
| block: 2019-2021 | +0.0079 | left out | left out | 34 | 11.3 | left out | 0.53 | 0.20 | no verdict |
| block: 2022-2024 | +0.0183 | left out | left out | 27 | 9.0 | left out | 0.59 | 0.67 | no verdict |
| market: down | -0.0110 | left out | left out | 34 | 11.3 | left out | 0.44 | -0.41 | no verdict |
| market: up | +0.0124 | left out | left out | 61 | 20.3 | left out | 0.57 | 0.38 | no verdict |
| sector: Banks / Financials | +0.0184 | left out | left out | 95 | 31.7 | left out | 0.55 | 0.37 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.0643 | left out | left out | 21 | 7.0 | left out | 0.62 | 0.89 | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | -0.0267 | left out | left out | 79 | 26.3 | left out | 0.35 | -0.40 | no verdict |
| sector: Industrials / Materials | +0.0046 | left out | left out | 95 | 31.7 | left out | 0.51 | 0.11 | no verdict |
| sector: Real Estate / REITs | -0.0271 | left out | left out | 95 | 31.7 | left out | 0.44 | -0.39 | no verdict |
| sector: Retail / Consumer | +0.0012 | left out | left out | 95 | 31.7 | left out | 0.48 | 0.02 | no verdict |
| sector: Technology / Software | +0.0096 | left out | left out | 95 | 31.7 | left out | 0.53 | 0.18 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.1008 | left out | left out | 1 | 0.0 | left out | 0.00 | - | no verdict |
| sector-neutral | +0.0022 | left out | left out | 95 | 31.7 | left out | 0.48 | 0.07 | no verdict |
| size-neutral | +0.0042 | left out | left out | 95 | 31.7 | left out | 0.49 | 0.15 | no verdict |

Names left out of the sector-neutral figure: 16; of the size-neutral: 550.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0034 | left out | left out | 63 | 10.5 | left out | 0.44 | -0.12 | no verdict |
| split: validation | +0.0154 | left out | left out | 25 | 4.2 | left out | 0.60 | 0.74 | no verdict |
| block: 2016-2018 | -0.0018 | left out | left out | 34 | 5.7 | left out | 0.47 | -0.08 | no verdict |
| block: 2019-2021 | +0.0023 | left out | left out | 31 | 5.2 | left out | 0.45 | 0.07 | no verdict |
| block: 2022-2024 | +0.0070 | left out | left out | 23 | 3.8 | left out | 0.57 | 0.36 | no verdict |
| market: down | +0.0000 | left out | left out | 26 | 4.3 | left out | 0.46 | 0.00 | no verdict |
| market: up | +0.0027 | left out | left out | 62 | 10.3 | left out | 0.50 | 0.10 | no verdict |
| sector: Banks / Financials | +0.0081 | left out | left out | 88 | 14.7 | left out | 0.53 | 0.16 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.0807 | left out | left out | 21 | 3.5 | left out | 0.67 | 1.46 | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | +0.0151 | left out | left out | 74 | 12.3 | left out | 0.47 | 0.20 | no verdict |
| sector: Industrials / Materials | +0.0105 | left out | left out | 88 | 14.7 | left out | 0.53 | 0.27 | no verdict |
| sector: Real Estate / REITs | -0.0005 | left out | left out | 88 | 14.7 | left out | 0.51 | -0.01 | no verdict |
| sector: Retail / Consumer | +0.0015 | left out | left out | 88 | 14.7 | left out | 0.44 | 0.03 | no verdict |
| sector: Technology / Software | -0.0214 | left out | left out | 88 | 14.7 | left out | 0.47 | -0.40 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.3068 | left out | left out | 1 | 0.0 | left out | 0.00 | - | no verdict |
| sector-neutral | +0.0017 | left out | left out | 88 | 14.7 | left out | 0.58 | 0.06 | no verdict |
| size-neutral | +0.0024 | left out | left out | 88 | 14.7 | left out | 0.51 | 0.10 | no verdict |

Names left out of the sector-neutral figure: 8; of the size-neutral: 513.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0002 | left out | left out | 56 | 4.7 | left out | 0.46 | -0.01 | no verdict |
| split: validation | +0.0181 | left out | left out | 20 | 1.7 | left out | 0.45 | 0.80 | no verdict |
| block: 2016-2018 | -0.0072 | left out | left out | 34 | 2.8 | left out | 0.44 | -0.34 | no verdict |
| block: 2019-2021 | +0.0151 | left out | left out | 24 | 2.0 | left out | 0.50 | 0.35 | no verdict |
| block: 2022-2024 | +0.0129 | left out | left out | 18 | 1.5 | left out | 0.44 | 0.58 | no verdict |
| market: down | -0.0153 | left out | left out | 18 | 1.5 | left out | 0.39 | -0.59 | no verdict |
| market: up | +0.0108 | left out | left out | 58 | 4.8 | left out | 0.48 | 0.35 | no verdict |
| sector: Banks / Financials | +0.0141 | left out | left out | 76 | 6.3 | left out | 0.54 | 0.28 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.0076 | left out | left out | 21 | 1.8 | left out | 0.48 | 0.11 | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | -0.0179 | left out | left out | 62 | 5.2 | left out | 0.50 | -0.26 | no verdict |
| sector: Industrials / Materials | +0.0171 | left out | left out | 76 | 6.3 | left out | 0.61 | 0.40 | no verdict |
| sector: Real Estate / REITs | -0.0226 | left out | left out | 76 | 6.3 | left out | 0.45 | -0.33 | no verdict |
| sector: Retail / Consumer | -0.0061 | left out | left out | 76 | 6.3 | left out | 0.47 | -0.10 | no verdict |
| sector: Technology / Software | -0.0115 | left out | left out | 76 | 6.3 | left out | 0.46 | -0.22 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.1579 | left out | left out | 1 | 0.0 | left out | 0.00 | - | no verdict |
| sector-neutral | +0.0050 | left out | left out | 76 | 6.3 | left out | 0.49 | 0.17 | no verdict |
| size-neutral | +0.0060 | left out | left out | 76 | 6.3 | left out | 0.46 | 0.24 | no verdict |

Names left out of the sector-neutral figure: 0; of the size-neutral: 442.

## 9. Coverage

All: 32240 of 40400 name-months have a value (79.8%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6002 | 5622 | 93.7 |
| Biotech / Pharma | 1318 | 1233 | 93.6 |
| Energy | 1798 | 1445 | 80.4 |
| General | 1883 | 1400 | 74.3 |
| Healthcare Services | 2288 | 2169 | 94.8 |
| Industrials / Materials | 9806 | 6980 | 71.2 |
| Real Estate / REITs | 3693 | 3380 | 91.5 |
| Retail / Consumer | 6012 | 3152 | 52.4 |
| Technology / Software | 4630 | 4517 | 97.6 |
| Telecom / Media | 1093 | 705 | 64.5 |
| Utilities | 1675 | 1637 | 97.7 |

Lowest months: 2016-01-04: 0.0%; 2016-02-01: 0.0%; 2020-01-02: 78.5%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 2 (2016-01, 2016-02).

Names the price door refused: 0 (no price file: 0; any other reason: 0).

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha -0.130% a hold; CMA +0.083; HML -0.119; Mkt-RF +0.248; Mom -0.110; RMW -0.015; SMB +0.056. R squared 0.402, 99 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

