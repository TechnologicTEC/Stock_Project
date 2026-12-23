# WS06-RSI on sp400

Workstream ws-06. Inputs: prices. Lag rule: the closes up to the as-of day, the prior month's last trading day; nothing later is handed over. Expected sign: 1. Reference: none: a popular rule.
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit 8d55cfebfe4dab8897af3b823c9f1f0a2d246d88, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp400.parquet, SHA-256 1f62bbc887dbadd11e951d5b0f9fb68ad55b3369c8eeb78a1796f3994ac319b2; the run is on 40400 member months in 101 months.

## Registered, and the S&P 400's clause

Registry entry WS06-RSI (ws_06.yaml, at commit 8d55cfe): tier B, predicted sign +1, noise seed 6000108.

**The S&P 400's clause (PROGRAM.md Section 6.4). On the predicted side: YES. Clears both bars at 5%: NO.** The headline mean rank IC at 21 trading days in this index is +0.0020; the feature's predicted sign is +1. For promotion PROGRAM.md Section 6.4 asks of the S&P 400 that its headline clears both bars at 5%; or, with a reason registered before its run, that it does not reverse there (its headline mean IC is on the predicted side).

The verdict at the registered tier is the S&P 500's alone: it is in the S&P 500's report, and none is given here. Promotion is that section's.

The FDR step's input is not given here: the FDR step's test is the entry's S&P 500 headline (PROGRAM.md Section 6.4): its input is in the S&P 500's report.

Run 1 of WS06-RSI in the sp400.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0020 | 0.15 | 0.15 | 96 | 96.0 | 1.99 | 2.07 | 0.50 | 0.05 | no verdict |
| 63 trading days | -0.0017 | left out | left out | 92 | 30.7 | left out | left out | 0.43 | -0.05 | no verdict |
| 126 trading days | -0.0076 | left out | left out | 85 | 14.2 | left out | left out | 0.44 | -0.23 | no verdict |
| 252 trading days | -0.0099 | left out | left out | 73 | 6.1 | left out | left out | 0.41 | -0.27 | no verdict |

In the S&P 400's report this table gives no verdict: the verdict at the registered tier is the S&P 500's alone (PROGRAM.md Section 6.4), and the S&P 400's clause is above.

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0013 at 21 trading days, t 0.10, 96 dates.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 6000108. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.15 | 1.99 | 2.07 (2.02 to 2.12) | 88.62% | 6.08% | 4000 | no |
| 21 | by split: discovery | 0.55 | 2.00 | 2.03 (1.96 to 2.10) | 59.30% | 5.45% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | -0.53 | 2.04 | 2.20 (2.14 to 2.27) | 63.62% | 6.93% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | -0.03 | 1.99 | 2.18 (2.12 to 2.24) | 98.05% | 7.80% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (30 dates) | 1.53 | 2.05 | 2.07 (2.01 to 2.13) | 14.42% | 5.25% | 4000 | no |
| 126 | the fixed offset (14 dates) | 0.69 | 2.16 | 2.17 (2.10 to 2.24) | 52.20% | 5.15% | 4000 | no |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.15 | 2.87 | 2.98 (2.89 to 3.06) | 88.76% | 0.64% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-07 | 30 | +0.0354 | 1.53 | 2.05 | no |
| 63 | 1 | 2016-08 | 31 | -0.0029 | -0.14 | - | no verdict |
| 63 | 2 | 2016-06 | 31 | -0.0365 | -1.74 | - | no verdict |
| 126 | 0 (fixed) | 2016-07 | 14 | +0.0242 | 0.69 | 2.16 | no |
| 126 | 1 | 2016-08 | 14 | -0.0056 | -0.17 | - | no verdict |
| 126 | 2 | 2016-09 | 14 | -0.0475 | -1.81 | - | no verdict |
| 126 | 3 | 2016-10 | 14 | +0.0222 | 0.66 | - | no verdict |
| 126 | 4 | 2016-11 | 15 | -0.0346 | -1.43 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | -0.0021 | -0.06 | - | no verdict |
| 252 | 0 (fixed) | 2017-01 | 6 | +0.0513 | - | - | figures only |
| 252 | 1 | 2017-02 | 6 | -0.0241 | - | - | figures only |
| 252 | 2 | 2017-03 | 6 | -0.0778 | - | - | figures only |
| 252 | 3 | 2017-04 | 6 | +0.0393 | - | - | figures only |
| 252 | 4 | 2017-05 | 6 | -0.0446 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | -0.0398 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | +0.0307 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | +0.0069 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | -0.0403 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | +0.0315 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | -0.0290 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | -0.0180 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.14 | -0.09 | +0.07 | +0.09 | +0.07 | +0.21 | no |
| 63 | -0.24 | -0.22 | +0.26 | +0.05 | +0.14 | +0.38 | no |
| 126 | -0.49 | +0.12 | +0.53 | +0.20 | -0.37 | +0.12 | no |
| 252 | -0.66 | -0.02 | +0.17 | +0.26 | +0.26 | +0.92 | rising |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 96 (the top fifth's edge: 0); at 63 trading days 0 of 92 (the top fifth's edge: 0); at 126 trading days 0 of 85 (the top fifth's edge: 0); at 252 trading days 0 of 73 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.07 | -0.14 | 96 | 96 |
| 63 | +0.14 | -0.45 | 92 | 92 |
| 126 | -0.37 | -1.54 | 85 | 85 |
| 252 | +0.26 | -2.89 | 73 | 73 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0020 |
| 63 | -0.0017 |
| 126 | -0.0076 |
| 252 | -0.0099 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.710. Cost drag at 20 basis points a side: 3.41% a year (at 10 basis points a side: 1.70% a year).

Months in which equal values cross the edge of the top fifth: 0 of 96.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0003 (t -0.03, Newey-West t -0.03, bar 1.99, 96 dates). In the predicted direction: no (the feature's predicted sign: positive). Its own noise bar, 2.18, is shown beside it: no verdict is taken from it.
Measured on 96 months and 29458 name-months (307 names a month on average); the headline on 96 months and 38273 name-months (399 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0071 (92 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 92 months and 28181 name-months (306 names a month on average); the headline on 92 months and 36672 name-months (399 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0147 (85 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 85 months and 25944 name-months (305 names a month on average); the headline on 85 months and 33865 name-months (398 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0224 (73 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 73 months and 22096 name-months (303 names a month on average); the headline on 73 months and 29068 name-months (398 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0086 | 0.55 | 0.55 | 65 | 65.0 | 2.00 | 0.54 | 0.23 | the predicted sign: yes |
| split: validation | -0.0119 | -0.53 | -0.53 | 31 | 31.0 | 2.04 | 0.42 | -0.33 | the predicted sign: no |
| block: 2016-2018 | -0.0010 | -0.05 | -0.05 | 31 | 31.0 | 2.04 | 0.52 | -0.03 | no verdict: no noise bar |
| block: 2019-2021 | +0.0184 | 0.77 | 0.77 | 36 | 36.0 | 2.03 | 0.56 | 0.44 | no verdict: no noise bar |
| block: 2022-2024 | -0.0153 | -0.66 | -0.66 | 29 | 29.0 | 2.05 | 0.41 | -0.42 | no verdict: no noise bar |
| market: down | -0.0512 | -3.07 | -3.07 | 41 | 41.0 | 2.02 | 0.39 | -1.66 | no verdict: no noise bar |
| market: up | +0.0416 | 2.46 | 2.46 | 55 | 55.0 | 2.00 | 0.58 | 1.15 | no verdict: no noise bar |
| sector: Banks / Financials | -0.0149 | -0.66 | -0.66 | 96 | 96.0 | 1.99 | 0.47 | -0.23 | no verdict: no noise bar |
| sector: Biotech / Pharma | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Energy | +0.0062 | 0.16 | 0.16 | 48 | 48.0 | 2.01 | 0.44 | 0.08 | no verdict: no noise bar |
| sector: General | -0.0788 | -2.17 | -2.17 | 42 | 42.0 | 2.02 | 0.31 | -1.16 | no verdict: no noise bar |
| sector: Healthcare Services | +0.0044 | 0.17 | 0.17 | 82 | 82.0 | 1.99 | 0.50 | 0.07 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0023 | 0.14 | 0.14 | 96 | 96.0 | 1.99 | 0.48 | 0.05 | no verdict: no noise bar |
| sector: Real Estate / REITs | +0.0129 | 0.55 | 0.55 | 96 | 96.0 | 1.99 | 0.54 | 0.20 | no verdict: no noise bar |
| sector: Retail / Consumer | -0.0073 | -0.42 | -0.42 | 96 | 96.0 | 1.99 | 0.41 | -0.15 | no verdict: no noise bar |
| sector: Technology / Software | +0.0214 | 1.23 | 1.23 | 96 | 96.0 | 1.99 | 0.55 | 0.43 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector-neutral | +0.0019 | 0.17 | 0.17 | 96 | 96.0 | 1.99 | 0.47 | 0.06 | no verdict: no noise bar |
| size-neutral | +0.0035 | 0.30 | 0.30 | 96 | 96.0 | 1.99 | 0.49 | 0.11 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 192; of the size-neutral: 894.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0187 | left out | left out | 63 | 21.0 | left out | 0.37 | -0.52 | no verdict |
| split: validation | +0.0351 | left out | left out | 29 | 9.7 | left out | 0.59 | 1.07 | no verdict |
| block: 2016-2018 | -0.0274 | left out | left out | 31 | 10.3 | left out | 0.32 | -0.88 | no verdict |
| block: 2019-2021 | +0.0065 | left out | left out | 34 | 11.3 | left out | 0.44 | 0.15 | no verdict |
| block: 2022-2024 | +0.0174 | left out | left out | 27 | 9.0 | left out | 0.56 | 0.63 | no verdict |
| market: down | -0.0228 | left out | left out | 34 | 11.3 | left out | 0.41 | -0.82 | no verdict |
| market: up | +0.0106 | left out | left out | 58 | 19.3 | left out | 0.45 | 0.27 | no verdict |
| sector: Banks / Financials | -0.0042 | left out | left out | 92 | 30.7 | left out | 0.46 | -0.08 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.0261 | left out | left out | 46 | 15.3 | left out | 0.46 | -0.36 | no verdict |
| sector: General | +0.0102 | left out | left out | 37 | 12.3 | left out | 0.51 | 0.14 | no verdict |
| sector: Healthcare Services | -0.0281 | left out | left out | 80 | 26.7 | left out | 0.41 | -0.41 | no verdict |
| sector: Industrials / Materials | +0.0293 | left out | left out | 92 | 30.7 | left out | 0.49 | 0.65 | no verdict |
| sector: Real Estate / REITs | -0.0185 | left out | left out | 92 | 30.7 | left out | 0.47 | -0.28 | no verdict |
| sector: Retail / Consumer | +0.0054 | left out | left out | 92 | 30.7 | left out | 0.54 | 0.12 | no verdict |
| sector: Technology / Software | +0.0153 | left out | left out | 92 | 30.7 | left out | 0.57 | 0.30 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0048 | left out | left out | 92 | 30.7 | left out | 0.41 | 0.16 | no verdict |
| size-neutral | +0.0010 | left out | left out | 92 | 30.7 | left out | 0.43 | 0.03 | no verdict |

Names left out of the sector-neutral figure: 184; of the size-neutral: 859.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0166 | left out | left out | 60 | 10.0 | left out | 0.40 | -0.44 | no verdict |
| split: validation | +0.0142 | left out | left out | 25 | 4.2 | left out | 0.52 | 0.73 | no verdict |
| block: 2016-2018 | -0.0178 | left out | left out | 31 | 5.2 | left out | 0.39 | -0.47 | no verdict |
| block: 2019-2021 | -0.0044 | left out | left out | 31 | 5.2 | left out | 0.45 | -0.11 | no verdict |
| block: 2022-2024 | +0.0020 | left out | left out | 23 | 3.8 | left out | 0.48 | 0.13 | no verdict |
| market: down | -0.0366 | left out | left out | 26 | 4.3 | left out | 0.38 | -1.32 | no verdict |
| market: up | +0.0052 | left out | left out | 59 | 9.8 | left out | 0.46 | 0.15 | no verdict |
| sector: Banks / Financials | -0.0017 | left out | left out | 85 | 14.2 | left out | 0.52 | -0.03 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.0325 | left out | left out | 42 | 7.0 | left out | 0.40 | -0.46 | no verdict |
| sector: General | -0.0254 | left out | left out | 28 | 4.7 | left out | 0.54 | -0.32 | no verdict |
| sector: Healthcare Services | -0.0220 | left out | left out | 75 | 12.5 | left out | 0.47 | -0.29 | no verdict |
| sector: Industrials / Materials | +0.0293 | left out | left out | 85 | 14.2 | left out | 0.58 | 0.64 | no verdict |
| sector: Real Estate / REITs | -0.0161 | left out | left out | 85 | 14.2 | left out | 0.51 | -0.26 | no verdict |
| sector: Retail / Consumer | +0.0054 | left out | left out | 85 | 14.2 | left out | 0.52 | 0.14 | no verdict |
| sector: Technology / Software | -0.0037 | left out | left out | 85 | 14.2 | left out | 0.46 | -0.08 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0028 | left out | left out | 85 | 14.2 | left out | 0.52 | 0.10 | no verdict |
| size-neutral | -0.0075 | left out | left out | 85 | 14.2 | left out | 0.44 | -0.26 | no verdict |

Names left out of the sector-neutral figure: 170; of the size-neutral: 793.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0126 | left out | left out | 53 | 4.4 | left out | 0.40 | -0.31 | no verdict |
| split: validation | -0.0027 | left out | left out | 20 | 1.7 | left out | 0.45 | -0.13 | no verdict |
| block: 2016-2018 | -0.0157 | left out | left out | 31 | 2.6 | left out | 0.39 | -0.50 | no verdict |
| block: 2019-2021 | +0.0003 | left out | left out | 24 | 2.0 | left out | 0.46 | 0.01 | no verdict |
| block: 2022-2024 | -0.0135 | left out | left out | 18 | 1.5 | left out | 0.39 | -0.66 | no verdict |
| market: down | -0.0489 | left out | left out | 18 | 1.5 | left out | 0.33 | -1.40 | no verdict |
| market: up | +0.0028 | left out | left out | 55 | 4.6 | left out | 0.44 | 0.08 | no verdict |
| sector: Banks / Financials | +0.0112 | left out | left out | 73 | 6.1 | left out | 0.48 | 0.20 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.0679 | left out | left out | 40 | 3.3 | left out | 0.40 | -0.92 | no verdict |
| sector: General | +0.0019 | left out | left out | 22 | 1.8 | left out | 0.41 | 0.03 | no verdict |
| sector: Healthcare Services | -0.0614 | left out | left out | 63 | 5.2 | left out | 0.41 | -0.87 | no verdict |
| sector: Industrials / Materials | +0.0227 | left out | left out | 73 | 6.1 | left out | 0.58 | 0.50 | no verdict |
| sector: Real Estate / REITs | -0.0318 | left out | left out | 73 | 6.1 | left out | 0.40 | -0.52 | no verdict |
| sector: Retail / Consumer | -0.0150 | left out | left out | 73 | 6.1 | left out | 0.48 | -0.31 | no verdict |
| sector: Technology / Software | -0.0027 | left out | left out | 73 | 6.1 | left out | 0.49 | -0.05 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | -0.0019 | left out | left out | 73 | 6.1 | left out | 0.42 | -0.06 | no verdict |
| size-neutral | -0.0021 | left out | left out | 73 | 6.1 | left out | 0.42 | -0.07 | no verdict |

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

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha -0.167% a hold; CMA +0.084; HML -0.067; Mkt-RF +0.195; Mom -0.082; RMW +0.044; SMB -0.036. R squared 0.220, 96 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

