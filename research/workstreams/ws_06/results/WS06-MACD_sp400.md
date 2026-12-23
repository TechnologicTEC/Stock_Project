# WS06-MACD on sp400

Workstream ws-06. Inputs: prices. Lag rule: the closes up to the as-of day, the prior month's last trading day; nothing later is handed over. Expected sign: 1. Reference: none: a popular rule.
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit 3ad232c0ec00731b7aa2916c50a5c284fd62df68, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp400.parquet, SHA-256 1f62bbc887dbadd11e951d5b0f9fb68ad55b3369c8eeb78a1796f3994ac319b2; the run is on 40400 member months in 101 months.

## Registered, and the S&P 400's clause

Registry entry WS06-MACD (ws_06.yaml, at commit 3ad232c): tier B, predicted sign +1, noise seed 6000109.

**The S&P 400's clause (PROGRAM.md Section 6.4). On the predicted side: YES. Clears both bars at 5%: NO.** The headline mean rank IC at 21 trading days in this index is +0.0043; the feature's predicted sign is +1. For promotion PROGRAM.md Section 6.4 asks of the S&P 400 that its headline clears both bars at 5%; or, with a reason registered before its run, that it does not reverse there (its headline mean IC is on the predicted side).

The verdict at the registered tier is the S&P 500's alone: it is in the S&P 500's report, and none is given here. Promotion is that section's.

The FDR step's input is not given here: the FDR step's test is the entry's S&P 500 headline (PROGRAM.md Section 6.4): its input is in the S&P 500's report.

Run 1 of WS06-MACD in the sp400.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0043 | 0.34 | 0.34 | 96 | 96.0 | 1.99 | 2.15 | 0.50 | 0.12 | no verdict |
| 63 trading days | +0.0014 | left out | left out | 92 | 30.7 | left out | left out | 0.52 | 0.04 | no verdict |
| 126 trading days | +0.0020 | left out | left out | 85 | 14.2 | left out | left out | 0.55 | 0.06 | no verdict |
| 252 trading days | +0.0030 | left out | left out | 73 | 6.1 | left out | left out | 0.49 | 0.07 | no verdict |

In the S&P 400's report this table gives no verdict: the verdict at the registered tier is the S&P 500's alone (PROGRAM.md Section 6.4), and the S&P 400's clause is above.

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0035 at 21 trading days, t 0.27, 96 dates.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 6000109. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.34 | 1.99 | 2.15 (2.07 to 2.24) | 74.65% | 6.85% | 4000 | no |
| 21 | by split: discovery | 0.75 | 2.00 | 2.06 (2.02 to 2.14) | 48.30% | 5.85% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | -0.65 | 2.04 | 2.20 (2.13 to 2.26) | 56.17% | 6.90% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | -0.11 | 1.99 | 2.23 (2.16 to 2.30) | 92.27% | 7.92% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (30 dates) | -2.11 | 2.05 | 2.07 (2.01 to 2.15) | 4.70% | 5.42% | 4000 | yes |
| 126 | the fixed offset (14 dates) | -1.93 | 2.16 | 2.18 (2.12 to 2.24) | 8.00% | 5.30% | 4000 | no |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.34 | 2.87 | 3.03 (2.94 to 3.10) | 75.22% | 0.76% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-07 | 30 | -0.0540 | -2.11 | 2.05 | yes |
| 63 | 1 | 2016-08 | 31 | +0.0154 | 0.74 | - | no verdict |
| 63 | 2 | 2016-06 | 31 | +0.0410 | 2.39 | - | no verdict |
| 126 | 0 (fixed) | 2016-07 | 14 | -0.0837 | -1.93 | 2.16 | no |
| 126 | 1 | 2016-08 | 14 | +0.0156 | 0.73 | - | no verdict |
| 126 | 2 | 2016-09 | 14 | -0.0056 | -0.25 | - | no verdict |
| 126 | 3 | 2016-10 | 14 | -0.0242 | -0.69 | - | no verdict |
| 126 | 4 | 2016-11 | 15 | +0.0450 | 1.78 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | +0.0617 | 1.90 | - | no verdict |
| 252 | 0 (fixed) | 2017-01 | 6 | -0.0757 | - | - | figures only |
| 252 | 1 | 2017-02 | 6 | +0.0626 | - | - | figures only |
| 252 | 2 | 2017-03 | 6 | -0.0115 | - | - | figures only |
| 252 | 3 | 2017-04 | 6 | +0.0321 | - | - | figures only |
| 252 | 4 | 2017-05 | 6 | +0.1302 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | +0.1106 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | -0.1511 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | +0.0055 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | -0.0288 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | -0.0886 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | +0.0300 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | +0.0030 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.18 | -0.06 | +0.01 | +0.17 | +0.06 | +0.25 | no |
| 63 | -0.12 | -0.10 | -0.09 | +0.15 | +0.16 | +0.28 | rising |
| 126 | -0.39 | +0.21 | +0.02 | +0.00 | +0.17 | +0.56 | no |
| 252 | -0.55 | -0.04 | -0.70 | +0.02 | +1.27 | +1.82 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 96 (the top fifth's edge: 0); at 63 trading days 0 of 92 (the top fifth's edge: 0); at 126 trading days 0 of 85 (the top fifth's edge: 0); at 252 trading days 0 of 73 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.06 | -0.15 | 96 | 96 |
| 63 | +0.16 | -0.43 | 92 | 92 |
| 126 | +0.17 | -1.00 | 85 | 85 |
| 252 | +1.27 | -1.88 | 73 | 73 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0043 |
| 63 | +0.0014 |
| 126 | +0.0020 |
| 252 | +0.0030 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.831. Cost drag at 20 basis points a side: 3.99% a year (at 10 basis points a side: 2.00% a year).

Months in which equal values cross the edge of the top fifth: 0 of 96.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0013 (t -0.11, Newey-West t -0.11, bar 1.99, 96 dates). In the predicted direction: no (the feature's predicted sign: positive). Its own noise bar, 2.23, is shown beside it: no verdict is taken from it.
Measured on 96 months and 29458 name-months (307 names a month on average); the headline on 96 months and 38273 name-months (399 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0008 (92 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 92 months and 28181 name-months (306 names a month on average); the headline on 92 months and 36672 name-months (399 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0064 (85 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 85 months and 25944 name-months (305 names a month on average); the headline on 85 months and 33865 name-months (398 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0106 (73 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 73 months and 22096 name-months (303 names a month on average); the headline on 73 months and 29068 name-months (398 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0123 | 0.75 | 0.75 | 65 | 65.0 | 2.00 | 0.51 | 0.32 | the predicted sign: yes |
| split: validation | -0.0126 | -0.65 | -0.65 | 31 | 31.0 | 2.04 | 0.48 | -0.40 | the predicted sign: no |
| block: 2016-2018 | -0.0176 | -0.86 | -0.86 | 31 | 31.0 | 2.04 | 0.45 | -0.54 | no verdict: no noise bar |
| block: 2019-2021 | +0.0405 | 1.75 | 1.75 | 36 | 36.0 | 2.03 | 0.58 | 1.01 | no verdict: no noise bar |
| block: 2022-2024 | -0.0174 | -0.86 | -0.86 | 29 | 29.0 | 2.05 | 0.45 | -0.55 | no verdict: no noise bar |
| market: down | +0.0072 | 0.38 | 0.38 | 41 | 41.0 | 2.02 | 0.49 | 0.20 | no verdict: no noise bar |
| market: up | +0.0021 | 0.12 | 0.12 | 55 | 55.0 | 2.00 | 0.51 | 0.06 | no verdict: no noise bar |
| sector: Banks / Financials | +0.0157 | 0.72 | 0.72 | 96 | 96.0 | 1.99 | 0.56 | 0.25 | no verdict: no noise bar |
| sector: Biotech / Pharma | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Energy | -0.0137 | -0.41 | -0.41 | 48 | 48.0 | 2.01 | 0.48 | -0.20 | no verdict: no noise bar |
| sector: General | +0.1292 | 3.04 | 3.04 | 42 | 42.0 | 2.02 | 0.64 | 1.62 | no verdict: no noise bar |
| sector: Healthcare Services | -0.0051 | -0.19 | -0.19 | 82 | 82.0 | 1.99 | 0.45 | -0.07 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0133 | 0.86 | 0.86 | 96 | 96.0 | 1.99 | 0.51 | 0.30 | no verdict: no noise bar |
| sector: Real Estate / REITs | +0.0007 | 0.03 | 0.03 | 96 | 96.0 | 1.99 | 0.49 | 0.01 | no verdict: no noise bar |
| sector: Retail / Consumer | -0.0034 | -0.18 | -0.18 | 96 | 96.0 | 1.99 | 0.52 | -0.06 | no verdict: no noise bar |
| sector: Technology / Software | -0.0153 | -0.88 | -0.88 | 96 | 96.0 | 1.99 | 0.49 | -0.31 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector-neutral | +0.0059 | 0.56 | 0.56 | 96 | 96.0 | 1.99 | 0.50 | 0.20 | no verdict: no noise bar |
| size-neutral | -0.0003 | -0.02 | -0.02 | 96 | 96.0 | 1.99 | 0.53 | -0.01 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 192; of the size-neutral: 894.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0087 | left out | left out | 63 | 21.0 | left out | 0.54 | 0.23 | no verdict |
| split: validation | -0.0145 | left out | left out | 29 | 9.7 | left out | 0.48 | -0.45 | no verdict |
| block: 2016-2018 | -0.0008 | left out | left out | 31 | 10.3 | left out | 0.55 | -0.02 | no verdict |
| block: 2019-2021 | +0.0080 | left out | left out | 34 | 11.3 | left out | 0.50 | 0.20 | no verdict |
| block: 2022-2024 | -0.0044 | left out | left out | 27 | 9.0 | left out | 0.52 | -0.14 | no verdict |
| market: down | -0.0117 | left out | left out | 34 | 11.3 | left out | 0.53 | -0.34 | no verdict |
| market: up | +0.0091 | left out | left out | 58 | 19.3 | left out | 0.52 | 0.25 | no verdict |
| sector: Banks / Financials | +0.0280 | left out | left out | 92 | 30.7 | left out | 0.55 | 0.51 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.0098 | left out | left out | 46 | 15.3 | left out | 0.50 | 0.15 | no verdict |
| sector: General | +0.0478 | left out | left out | 37 | 12.3 | left out | 0.49 | 0.64 | no verdict |
| sector: Healthcare Services | +0.0282 | left out | left out | 80 | 26.7 | left out | 0.56 | 0.48 | no verdict |
| sector: Industrials / Materials | -0.0004 | left out | left out | 92 | 30.7 | left out | 0.49 | -0.01 | no verdict |
| sector: Real Estate / REITs | -0.0107 | left out | left out | 92 | 30.7 | left out | 0.42 | -0.16 | no verdict |
| sector: Retail / Consumer | -0.0168 | left out | left out | 92 | 30.7 | left out | 0.42 | -0.32 | no verdict |
| sector: Technology / Software | -0.0241 | left out | left out | 92 | 30.7 | left out | 0.46 | -0.47 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0015 | left out | left out | 92 | 30.7 | left out | 0.53 | 0.06 | no verdict |
| size-neutral | +0.0008 | left out | left out | 92 | 30.7 | left out | 0.52 | 0.02 | no verdict |

Names left out of the sector-neutral figure: 184; of the size-neutral: 859.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0089 | left out | left out | 60 | 10.0 | left out | 0.57 | 0.23 | no verdict |
| split: validation | -0.0145 | left out | left out | 25 | 4.2 | left out | 0.52 | -0.60 | no verdict |
| block: 2016-2018 | +0.0111 | left out | left out | 31 | 5.2 | left out | 0.55 | 0.28 | no verdict |
| block: 2019-2021 | +0.0034 | left out | left out | 31 | 5.2 | left out | 0.58 | 0.09 | no verdict |
| block: 2022-2024 | -0.0122 | left out | left out | 23 | 3.8 | left out | 0.52 | -0.54 | no verdict |
| market: down | -0.0002 | left out | left out | 26 | 4.3 | left out | 0.58 | -0.01 | no verdict |
| market: up | +0.0030 | left out | left out | 59 | 9.8 | left out | 0.54 | 0.08 | no verdict |
| sector: Banks / Financials | +0.0221 | left out | left out | 85 | 14.2 | left out | 0.55 | 0.35 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.0275 | left out | left out | 42 | 7.0 | left out | 0.40 | -0.37 | no verdict |
| sector: General | +0.0668 | left out | left out | 28 | 4.7 | left out | 0.54 | 0.77 | no verdict |
| sector: Healthcare Services | +0.0391 | left out | left out | 75 | 12.5 | left out | 0.56 | 0.56 | no verdict |
| sector: Industrials / Materials | -0.0143 | left out | left out | 85 | 14.2 | left out | 0.45 | -0.33 | no verdict |
| sector: Real Estate / REITs | -0.0200 | left out | left out | 85 | 14.2 | left out | 0.48 | -0.34 | no verdict |
| sector: Retail / Consumer | -0.0076 | left out | left out | 85 | 14.2 | left out | 0.49 | -0.14 | no verdict |
| sector: Technology / Software | -0.0038 | left out | left out | 85 | 14.2 | left out | 0.51 | -0.08 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | -0.0003 | left out | left out | 85 | 14.2 | left out | 0.55 | -0.01 | no verdict |
| size-neutral | +0.0038 | left out | left out | 85 | 14.2 | left out | 0.55 | 0.12 | no verdict |

Names left out of the sector-neutral figure: 170; of the size-neutral: 793.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0081 | left out | left out | 53 | 4.4 | left out | 0.51 | 0.17 | no verdict |
| split: validation | -0.0104 | left out | left out | 20 | 1.7 | left out | 0.45 | -0.46 | no verdict |
| block: 2016-2018 | +0.0042 | left out | left out | 31 | 2.6 | left out | 0.55 | 0.11 | no verdict |
| block: 2019-2021 | +0.0109 | left out | left out | 24 | 2.0 | left out | 0.46 | 0.19 | no verdict |
| block: 2022-2024 | -0.0096 | left out | left out | 18 | 1.5 | left out | 0.44 | -0.44 | no verdict |
| market: down | -0.0099 | left out | left out | 18 | 1.5 | left out | 0.39 | -0.30 | no verdict |
| market: up | +0.0072 | left out | left out | 55 | 4.6 | left out | 0.53 | 0.16 | no verdict |
| sector: Banks / Financials | +0.0277 | left out | left out | 73 | 6.1 | left out | 0.56 | 0.44 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.0072 | left out | left out | 40 | 3.3 | left out | 0.47 | 0.08 | no verdict |
| sector: General | +0.0755 | left out | left out | 22 | 1.8 | left out | 0.68 | 0.96 | no verdict |
| sector: Healthcare Services | +0.0251 | left out | left out | 63 | 5.2 | left out | 0.59 | 0.36 | no verdict |
| sector: Industrials / Materials | +0.0010 | left out | left out | 73 | 6.1 | left out | 0.51 | 0.02 | no verdict |
| sector: Real Estate / REITs | +0.0037 | left out | left out | 73 | 6.1 | left out | 0.49 | 0.05 | no verdict |
| sector: Retail / Consumer | -0.0087 | left out | left out | 73 | 6.1 | left out | 0.48 | -0.14 | no verdict |
| sector: Technology / Software | +0.0041 | left out | left out | 73 | 6.1 | left out | 0.52 | 0.07 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0073 | left out | left out | 73 | 6.1 | left out | 0.51 | 0.22 | no verdict |
| size-neutral | +0.0025 | left out | left out | 73 | 6.1 | left out | 0.47 | 0.07 | no verdict |

Names left out of the sector-neutral figure: 146; of the size-neutral: 684.

## 9. Coverage

All: 38277 of 40400 name-months have a value (94.7%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6002 | 5714 | 95.2 |
| Biotech / Pharma | 1318 | 1263 | 95.8 |
| Energy | 1798 | 1692 | 94.1 |
| General | 1883 | 1780 | 94.5 |
| Healthcare Services | 2288 | 2188 | 95.6 |
| Industrials / Materials | 9806 | 9280 | 94.6 |
| Real Estate / REITs | 3693 | 3498 | 94.7 |
| Retail / Consumer | 6012 | 5717 | 95.1 |
| Technology / Software | 4630 | 4346 | 93.9 |
| Telecom / Media | 1093 | 1028 | 94.1 |
| Utilities | 1675 | 1579 | 94.3 |

Lowest months: 2016-01-04: 0.0%; 2016-02-01: 0.0%; 2016-03-01: 0.0%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 5 (2016-01, 2016-02, 2016-03, 2016-04, 2016-05).

Names the price door refused: 0 (no price file: 0; any other reason: 0).

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha -0.030% a hold; CMA +0.448; HML -0.290; Mkt-RF +0.110; Mom -0.087; RMW -0.020; SMB +0.056. R squared 0.201, 96 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

