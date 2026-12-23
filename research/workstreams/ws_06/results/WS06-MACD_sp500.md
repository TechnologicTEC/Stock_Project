# WS06-MACD on sp500

Workstream ws-06. Inputs: prices. Lag rule: the closes up to the as-of day, the prior month's last trading day; nothing later is handed over. Expected sign: 1. Reference: none: a popular rule.
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit b6ef4eb9d9b6ae8c7fd8946c86729ac807f854ce, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp500.parquet, SHA-256 ce1b48fe9a4d7c7bc93e998e4996bdfa8938cb9227f1fa1b97a30e949a549e49; the run is on 50953 member months in 101 months.

## Registered, and the verdict at the registered tier

Registry entry WS06-MACD (ws_06.yaml, at commit b6ef4eb): tier B, predicted sign +1, noise seed 6000109.

**The verdict at the registered tier (Tier B, both bars at 0.5%): NOT SHOWN.** The headline rank IC at 21 trading days, on every month, held to both bars at 0.5%: t 0.22; Student's bar 2.87; noise bar 3.23, from 20000 sticky noise features.

The headline is judged in the S&P 500 (PROGRAM.md Section 6.4): this is the figure the tier's bar is asked of. Promotion is that section's: this verdict is one of the things it asks.

The FDR step's input (no verdict is taken from it): p = 0.8470, the larger of the Student's p (0.8259) and the share of the 20000 noise features at or beyond its |t| (0.8470). PROGRAM.md Section 6.4.

Run 1 of WS06-MACD in the sp500.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0037 | 0.22 | 0.22 | 96 | 96.0 | 1.99 | 2.22 | 0.49 | 0.08 | no |
| 63 trading days | -0.0045 | left out | left out | 92 | 30.7 | left out | left out | 0.50 | -0.10 | no verdict |
| 126 trading days | -0.0080 | left out | left out | 85 | 14.2 | left out | left out | 0.45 | -0.18 | no verdict |
| 252 trading days | +0.0037 | left out | left out | 73 | 6.1 | left out | left out | 0.51 | 0.07 | no verdict |

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0031 at 21 trading days, t 0.19, 96 dates. The price-only door refused 6 name(s): ACE: no price file; DISCK: no price file; FOX: no price file; GOOG: no price file; NWS: no price file; UA: no price file.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 6000109. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.22 | 1.99 | 2.22 (2.17 to 2.28) | 83.95% | 8.05% | 4000 | no |
| 21 | by split: discovery | 0.25 | 2.00 | 2.26 (2.18 to 2.33) | 83.00% | 8.08% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 0.01 | 2.04 | 2.24 (2.19 to 2.29) | 99.60% | 7.22% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | -0.33 | 1.99 | 2.33 (2.28 to 2.42) | 76.88% | 9.85% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (30 dates) | -2.06 | 2.05 | 2.29 (2.22 to 2.37) | 8.10% | 8.25% | 4000 | no |
| 126 | the fixed offset (14 dates) | -2.13 | 2.16 | 2.24 (2.17 to 2.30) | 6.00% | 5.78% | 4000 | no |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.22 | 2.87 | 3.23 (3.14 to 3.30) | 84.70% | 1.29% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-07 | 30 | -0.0668 | -2.06 | 2.05 | no |
| 63 | 1 | 2016-08 | 31 | -0.0092 | -0.38 | - | no verdict |
| 63 | 2 | 2016-06 | 31 | +0.0605 | 2.51 | - | no verdict |
| 126 | 0 (fixed) | 2016-07 | 14 | -0.1024 | -2.13 | 2.16 | no |
| 126 | 1 | 2016-08 | 14 | +0.0107 | 0.30 | - | no verdict |
| 126 | 2 | 2016-09 | 14 | +0.0055 | 0.16 | - | no verdict |
| 126 | 3 | 2016-10 | 14 | -0.0377 | -1.03 | - | no verdict |
| 126 | 4 | 2016-11 | 15 | +0.0021 | 0.07 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | +0.0735 | 1.68 | - | no verdict |
| 252 | 0 (fixed) | 2017-01 | 6 | -0.0877 | - | - | figures only |
| 252 | 1 | 2017-02 | 6 | +0.0839 | - | - | figures only |
| 252 | 2 | 2017-03 | 6 | -0.0143 | - | - | figures only |
| 252 | 3 | 2017-04 | 6 | +0.0910 | - | - | figures only |
| 252 | 4 | 2017-05 | 6 | +0.1303 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | +0.1433 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | -0.1909 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | +0.0060 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | -0.0035 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | -0.1183 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | -0.0196 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | +0.0012 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.03 | +0.08 | -0.12 | -0.16 | +0.23 | +0.26 | no |
| 63 | +0.10 | -0.04 | -0.12 | -0.11 | +0.17 | +0.06 | no |
| 126 | +0.32 | +0.16 | -0.17 | -0.32 | +0.02 | -0.30 | no |
| 252 | +0.02 | -0.45 | -0.49 | -0.27 | +1.18 | +1.16 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 96 (the top fifth's edge: 0); at 63 trading days 0 of 92 (the top fifth's edge: 0); at 126 trading days 0 of 85 (the top fifth's edge: 0); at 252 trading days 0 of 73 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.23 | +0.10 | 96 | 96 |
| 63 | +0.17 | -0.30 | 92 | 92 |
| 126 | +0.02 | -0.94 | 85 | 85 |
| 252 | +1.18 | -1.49 | 73 | 73 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0037 |
| 63 | -0.0045 |
| 126 | -0.0080 |
| 252 | +0.0037 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.835. Cost drag at 10 basis points a side: 2.00% a year.

Months in which equal values cross the edge of the top fifth: 0 of 96.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0047 (t -0.33, Newey-West t -0.33, bar 1.99, 96 dates). In the predicted direction: no (the feature's predicted sign: positive). Its own noise bar, 2.33, is shown beside it: no verdict is taken from it.
Measured on 96 months and 35146 name-months (366 names a month on average); the headline on 96 months and 47891 name-months (499 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0017 (92 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 92 months and 33612 name-months (365 names a month on average); the headline on 92 months and 45889 name-months (499 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0005 (85 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 85 months and 30923 name-months (364 names a month on average); the headline on 85 months and 42387 name-months (499 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0094 (73 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 73 months and 26394 name-months (362 names a month on average); the headline on 73 months and 36389 name-months (498 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0054 | 0.25 | 0.25 | 65 | 65.0 | 2.00 | 0.48 | 0.11 | the predicted sign: yes |
| split: validation | +0.0002 | 0.01 | 0.01 | 31 | 31.0 | 2.04 | 0.52 | 0.00 | the predicted sign: yes |
| block: 2016-2018 | -0.0411 | -1.53 | -1.53 | 31 | 31.0 | 2.04 | 0.39 | -0.95 | no verdict: no noise bar |
| block: 2019-2021 | +0.0538 | 1.69 | 1.69 | 36 | 36.0 | 2.03 | 0.56 | 0.98 | no verdict: no noise bar |
| block: 2022-2024 | -0.0106 | -0.44 | -0.44 | 29 | 29.0 | 2.05 | 0.52 | -0.28 | no verdict: no noise bar |
| market: down | +0.0292 | 0.98 | 0.98 | 35 | 35.0 | 2.03 | 0.54 | 0.57 | no verdict: no noise bar |
| market: up | -0.0109 | -0.54 | -0.54 | 61 | 61.0 | 2.00 | 0.46 | -0.24 | no verdict: no noise bar |
| sector: Banks / Financials | +0.0195 | 0.72 | 0.72 | 96 | 96.0 | 1.99 | 0.57 | 0.25 | no verdict: no noise bar |
| sector: Biotech / Pharma | +0.0213 | 0.82 | 0.82 | 96 | 96.0 | 1.99 | 0.53 | 0.29 | no verdict: no noise bar |
| sector: Energy | -0.0017 | -0.06 | -0.06 | 96 | 96.0 | 1.99 | 0.45 | -0.02 | no verdict: no noise bar |
| sector: General | -0.0043 | -0.18 | -0.18 | 96 | 96.0 | 1.99 | 0.52 | -0.06 | no verdict: no noise bar |
| sector: Healthcare Services | +0.0052 | 0.19 | 0.19 | 96 | 96.0 | 1.99 | 0.46 | 0.07 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0147 | 0.78 | 0.78 | 96 | 96.0 | 1.99 | 0.54 | 0.28 | no verdict: no noise bar |
| sector: Real Estate / REITs | -0.0070 | -0.26 | -0.26 | 96 | 96.0 | 1.99 | 0.53 | -0.09 | no verdict: no noise bar |
| sector: Retail / Consumer | -0.0067 | -0.37 | -0.37 | 96 | 96.0 | 1.99 | 0.44 | -0.13 | no verdict: no noise bar |
| sector: Technology / Software | -0.0229 | -1.37 | -1.37 | 96 | 96.0 | 1.99 | 0.47 | -0.48 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | +0.0391 | 1.66 | 1.66 | 96 | 96.0 | 1.99 | 0.58 | 0.59 | no verdict: no noise bar |
| sector-neutral | +0.0045 | 0.36 | 0.36 | 96 | 96.0 | 1.99 | 0.52 | 0.13 | no verdict: no noise bar |
| size-neutral | +0.0031 | 0.19 | 0.19 | 96 | 96.0 | 1.99 | 0.49 | 0.07 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 65; of the size-neutral: 878.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0070 | left out | left out | 63 | 21.0 | left out | 0.54 | 0.14 | no verdict |
| split: validation | -0.0294 | left out | left out | 29 | 9.7 | left out | 0.41 | -0.79 | no verdict |
| block: 2016-2018 | -0.0055 | left out | left out | 31 | 10.3 | left out | 0.52 | -0.13 | no verdict |
| block: 2019-2021 | +0.0052 | left out | left out | 34 | 11.3 | left out | 0.53 | 0.09 | no verdict |
| block: 2022-2024 | -0.0155 | left out | left out | 27 | 9.0 | left out | 0.44 | -0.45 | no verdict |
| market: down | -0.0001 | left out | left out | 28 | 9.3 | left out | 0.50 | -0.00 | no verdict |
| market: up | -0.0064 | left out | left out | 64 | 21.3 | left out | 0.50 | -0.14 | no verdict |
| sector: Banks / Financials | +0.0244 | left out | left out | 92 | 30.7 | left out | 0.57 | 0.34 | no verdict |
| sector: Biotech / Pharma | -0.0341 | left out | left out | 92 | 30.7 | left out | 0.49 | -0.46 | no verdict |
| sector: Energy | +0.0224 | left out | left out | 92 | 30.7 | left out | 0.55 | 0.29 | no verdict |
| sector: General | +0.0047 | left out | left out | 92 | 30.7 | left out | 0.54 | 0.07 | no verdict |
| sector: Healthcare Services | -0.0185 | left out | left out | 92 | 30.7 | left out | 0.47 | -0.28 | no verdict |
| sector: Industrials / Materials | -0.0009 | left out | left out | 92 | 30.7 | left out | 0.51 | -0.02 | no verdict |
| sector: Real Estate / REITs | +0.0071 | left out | left out | 92 | 30.7 | left out | 0.55 | 0.09 | no verdict |
| sector: Retail / Consumer | -0.0191 | left out | left out | 92 | 30.7 | left out | 0.46 | -0.40 | no verdict |
| sector: Technology / Software | -0.0144 | left out | left out | 92 | 30.7 | left out | 0.50 | -0.34 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0149 | left out | left out | 92 | 30.7 | left out | 0.50 | 0.20 | no verdict |
| sector-neutral | -0.0015 | left out | left out | 92 | 30.7 | left out | 0.54 | -0.05 | no verdict |
| size-neutral | -0.0042 | left out | left out | 92 | 30.7 | left out | 0.51 | -0.10 | no verdict |

Names left out of the sector-neutral figure: 63; of the size-neutral: 848.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0058 | left out | left out | 60 | 10.0 | left out | 0.52 | 0.13 | no verdict |
| split: validation | -0.0410 | left out | left out | 25 | 4.2 | left out | 0.28 | -1.16 | no verdict |
| block: 2016-2018 | +0.0189 | left out | left out | 31 | 5.2 | left out | 0.55 | 0.46 | no verdict |
| block: 2019-2021 | -0.0175 | left out | left out | 31 | 5.2 | left out | 0.45 | -0.34 | no verdict |
| block: 2022-2024 | -0.0314 | left out | left out | 23 | 3.8 | left out | 0.30 | -0.94 | no verdict |
| market: down | -0.0259 | left out | left out | 19 | 3.2 | left out | 0.37 | -0.66 | no verdict |
| market: up | -0.0028 | left out | left out | 66 | 11.0 | left out | 0.47 | -0.06 | no verdict |
| sector: Banks / Financials | +0.0036 | left out | left out | 85 | 14.2 | left out | 0.56 | 0.05 | no verdict |
| sector: Biotech / Pharma | -0.0464 | left out | left out | 85 | 14.2 | left out | 0.42 | -0.67 | no verdict |
| sector: Energy | +0.0145 | left out | left out | 85 | 14.2 | left out | 0.55 | 0.18 | no verdict |
| sector: General | -0.0150 | left out | left out | 85 | 14.2 | left out | 0.48 | -0.21 | no verdict |
| sector: Healthcare Services | -0.0349 | left out | left out | 85 | 14.2 | left out | 0.45 | -0.52 | no verdict |
| sector: Industrials / Materials | -0.0093 | left out | left out | 85 | 14.2 | left out | 0.49 | -0.18 | no verdict |
| sector: Real Estate / REITs | +0.0040 | left out | left out | 85 | 14.2 | left out | 0.46 | 0.05 | no verdict |
| sector: Retail / Consumer | +0.0011 | left out | left out | 85 | 14.2 | left out | 0.47 | 0.02 | no verdict |
| sector: Technology / Software | -0.0172 | left out | left out | 85 | 14.2 | left out | 0.46 | -0.41 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0398 | left out | left out | 85 | 14.2 | left out | 0.55 | 0.55 | no verdict |
| sector-neutral | -0.0054 | left out | left out | 85 | 14.2 | left out | 0.49 | -0.16 | no verdict |
| size-neutral | -0.0052 | left out | left out | 85 | 14.2 | left out | 0.48 | -0.12 | no verdict |

Names left out of the sector-neutral figure: 60; of the size-neutral: 797.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0096 | left out | left out | 53 | 4.4 | left out | 0.55 | 0.17 | no verdict |
| split: validation | -0.0120 | left out | left out | 20 | 1.7 | left out | 0.40 | -0.35 | no verdict |
| block: 2016-2018 | +0.0011 | left out | left out | 31 | 2.6 | left out | 0.55 | 0.02 | no verdict |
| block: 2019-2021 | +0.0085 | left out | left out | 24 | 2.0 | left out | 0.50 | 0.12 | no verdict |
| block: 2022-2024 | +0.0018 | left out | left out | 18 | 1.5 | left out | 0.44 | 0.06 | no verdict |
| market: down | -0.0135 | left out | left out | 13 | 1.1 | left out | 0.54 | -0.33 | no verdict |
| market: up | +0.0075 | left out | left out | 60 | 5.0 | left out | 0.50 | 0.14 | no verdict |
| sector: Banks / Financials | +0.0085 | left out | left out | 73 | 6.1 | left out | 0.45 | 0.12 | no verdict |
| sector: Biotech / Pharma | -0.0228 | left out | left out | 73 | 6.1 | left out | 0.51 | -0.31 | no verdict |
| sector: Energy | +0.0014 | left out | left out | 73 | 6.1 | left out | 0.51 | 0.02 | no verdict |
| sector: General | -0.0090 | left out | left out | 73 | 6.1 | left out | 0.48 | -0.13 | no verdict |
| sector: Healthcare Services | -0.0014 | left out | left out | 73 | 6.1 | left out | 0.51 | -0.02 | no verdict |
| sector: Industrials / Materials | +0.0058 | left out | left out | 73 | 6.1 | left out | 0.51 | 0.12 | no verdict |
| sector: Real Estate / REITs | +0.0339 | left out | left out | 73 | 6.1 | left out | 0.51 | 0.40 | no verdict |
| sector: Retail / Consumer | +0.0085 | left out | left out | 73 | 6.1 | left out | 0.55 | 0.13 | no verdict |
| sector: Technology / Software | +0.0082 | left out | left out | 73 | 6.1 | left out | 0.53 | 0.19 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0347 | left out | left out | 73 | 6.1 | left out | 0.47 | 0.44 | no verdict |
| sector-neutral | +0.0086 | left out | left out | 73 | 6.1 | left out | 0.59 | 0.23 | no verdict |
| size-neutral | +0.0051 | left out | left out | 73 | 6.1 | left out | 0.53 | 0.11 | no verdict |

Names left out of the sector-neutral figure: 53; of the size-neutral: 702.

## 9. Coverage

All: 47896 of 50953 name-months have a value (94.0%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6327 | 6016 | 95.1 |
| Biotech / Pharma | 2683 | 2554 | 95.2 |
| Energy | 2698 | 2506 | 92.9 |
| General | 2309 | 2202 | 95.4 |
| Healthcare Services | 3307 | 3150 | 95.3 |
| Industrials / Materials | 10102 | 9597 | 95.0 |
| Real Estate / REITs | 3074 | 2943 | 95.7 |
| Retail / Consumer | 8684 | 8130 | 93.6 |
| Technology / Software | 6925 | 6505 | 93.9 |
| Telecom / Media | 1695 | 1389 | 81.9 |
| Utilities | 3002 | 2839 | 94.6 |

Lowest months: 2016-01-04: 0.0%; 2016-02-01: 0.0%; 2016-03-01: 0.0%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 5 (2016-01, 2016-02, 2016-03, 2016-04, 2016-05).

Names the price door refused: 6 (no price file: 6; any other reason: 0). ACE: no price file. DISCK: no price file. FOX: no price file. GOOG: no price file. NWS: no price file. UA: no price file.

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.280% a hold; CMA +0.366; HML -0.243; Mkt-RF -0.018; Mom -0.143; RMW -0.070; SMB +0.004. R squared 0.159, 96 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

