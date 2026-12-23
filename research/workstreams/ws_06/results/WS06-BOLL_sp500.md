# WS06-BOLL on sp500

Workstream ws-06. Inputs: prices. Lag rule: the closes up to the as-of day, the prior month's last trading day; nothing later is handed over. Expected sign: 1. Reference: none: a popular rule.
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit 3b0a134afebfc059cd9e783face0fe7a77a4c208, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp500.parquet, SHA-256 ce1b48fe9a4d7c7bc93e998e4996bdfa8938cb9227f1fa1b97a30e949a549e49; the run is on 50953 member months in 101 months.

## Registered, and the verdict at the registered tier

Registry entry WS06-BOLL (ws_06.yaml, at commit 3b0a134): tier B, predicted sign +1, noise seed 6000110.

**The verdict at the registered tier (Tier B, both bars at 0.5%): NOT SHOWN.** The headline rank IC at 21 trading days, on every month, held to both bars at 0.5%: t 0.98; Student's bar 2.87; noise bar 3.27, from 20000 sticky noise features.

The headline is judged in the S&P 500 (PROGRAM.md Section 6.4): this is the figure the tier's bar is asked of. Promotion is that section's: this verdict is one of the things it asks.

The FDR step's input (no verdict is taken from it): p = 0.4022, the larger of the Student's p (0.3305) and the share of the 20000 noise features at or beyond its |t| (0.4022). PROGRAM.md Section 6.4.

Run 1 of WS06-BOLL in the sp500.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0144 | 0.98 | 0.98 | 99 | 99.0 | 1.98 | 2.26 | 0.52 | 0.34 | no |
| 63 trading days | +0.0105 | left out | left out | 95 | 31.7 | left out | left out | 0.51 | 0.25 | no verdict |
| 126 trading days | -0.0025 | left out | left out | 88 | 14.7 | left out | left out | 0.41 | -0.06 | no verdict |
| 252 trading days | +0.0015 | left out | left out | 76 | 6.3 | left out | left out | 0.45 | 0.03 | no verdict |

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0141 at 21 trading days, t 0.95, 99 dates. The price-only door refused 6 name(s): ACE: no price file; DISCK: no price file; FOX: no price file; GOOG: no price file; NWS: no price file; UA: no price file.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 6000110. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.98 | 1.98 | 2.26 (2.21 to 2.33) | 39.92% | 8.75% | 4000 | no |
| 21 | by split: discovery | 1.38 | 2.00 | 2.24 (2.18 to 2.33) | 23.62% | 7.85% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | -0.33 | 2.04 | 2.21 (2.16 to 2.27) | 77.98% | 7.40% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 0.85 | 1.98 | 2.42 (2.36 to 2.47) | 48.62% | 11.03% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (31 dates) | 1.38 | 2.04 | 2.31 (2.22 to 2.38) | 23.70% | 7.90% | 4000 | no |
| 126 | the fixed offset (14 dates) | 1.01 | 2.16 | 2.25 (2.17 to 2.31) | 35.88% | 5.83% | 4000 | no |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.98 | 2.87 | 3.27 (3.19 to 3.35) | 40.22% | 1.31% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-04 | 31 | +0.0381 | 1.38 | 2.04 | no |
| 63 | 1 | 2016-05 | 32 | +0.0149 | 0.62 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | -0.0207 | -0.83 | - | no verdict |
| 126 | 0 (fixed) | 2016-07 | 14 | +0.0410 | 1.01 | 2.16 | no |
| 126 | 1 | 2016-08 | 14 | +0.0064 | 0.18 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | -0.0392 | -0.99 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | +0.0138 | 0.38 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | -0.0457 | -1.58 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | +0.0165 | 0.38 | - | no verdict |
| 252 | 0 (fixed) | 2017-01 | 6 | +0.0416 | - | - | figures only |
| 252 | 1 | 2017-02 | 6 | -0.0773 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | -0.0946 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | +0.0313 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | -0.1076 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | -0.0153 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | +0.1379 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | +0.0679 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | -0.0293 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | +0.0636 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | +0.0119 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | +0.0201 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.22 | -0.11 | +0.01 | +0.12 | +0.19 | +0.41 | rising |
| 63 | -0.38 | +0.01 | -0.05 | +0.07 | +0.36 | +0.73 | no |
| 126 | -0.40 | -0.05 | +0.38 | -0.10 | +0.18 | +0.57 | no |
| 252 | -1.15 | -0.16 | +1.04 | +0.08 | +0.18 | +1.34 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 99 (the top fifth's edge: 0); at 63 trading days 0 of 95 (the top fifth's edge: 0); at 126 trading days 0 of 88 (the top fifth's edge: 0); at 252 trading days 0 of 76 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.19 | +0.09 | 99 | 99 |
| 63 | +0.36 | -0.08 | 95 | 95 |
| 126 | +0.18 | -0.72 | 88 | 88 |
| 252 | +0.18 | -2.39 | 76 | 76 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0144 |
| 63 | +0.0105 |
| 126 | -0.0025 |
| 252 | +0.0015 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.808. Cost drag at 10 basis points a side: 1.94% a year.

Months in which equal values cross the edge of the top fifth: 0 of 99.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0111 (t 0.85, Newey-West t 0.85, bar 1.98, 99 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.42, is shown beside it: no verdict is taken from it.
Measured on 99 months and 36230 name-months (366 names a month on average); the headline on 99 months and 49481 name-months (500 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0029 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 34694 name-months (365 names a month on average); the headline on 95 months and 47472 name-months (500 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0162 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 32000 name-months (364 names a month on average); the headline on 88 months and 43963 name-months (500 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0099 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 27462 name-months (361 names a month on average); the headline on 76 months and 37955 name-months (499 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0248 | 1.38 | 1.38 | 68 | 68.0 | 2.00 | 0.53 | 0.58 | the predicted sign: yes |
| split: validation | -0.0084 | -0.33 | -0.33 | 31 | 31.0 | 2.04 | 0.48 | -0.20 | the predicted sign: no |
| block: 2016-2018 | +0.0515 | 2.12 | 2.12 | 34 | 34.0 | 2.03 | 0.59 | 1.26 | no verdict: no noise bar |
| block: 2019-2021 | -0.0077 | -0.29 | -0.29 | 36 | 36.0 | 2.03 | 0.47 | -0.17 | no verdict: no noise bar |
| block: 2022-2024 | -0.0016 | -0.06 | -0.06 | 29 | 29.0 | 2.05 | 0.48 | -0.04 | no verdict: no noise bar |
| market: down | -0.0443 | -1.89 | -1.89 | 35 | 35.0 | 2.03 | 0.34 | -1.11 | no verdict: no noise bar |
| market: up | +0.0465 | 2.63 | 2.63 | 64 | 64.0 | 2.00 | 0.61 | 1.14 | no verdict: no noise bar |
| sector: Banks / Financials | +0.0052 | 0.23 | 0.23 | 99 | 99.0 | 1.98 | 0.51 | 0.08 | no verdict: no noise bar |
| sector: Biotech / Pharma | +0.0031 | 0.13 | 0.13 | 99 | 99.0 | 1.98 | 0.53 | 0.05 | no verdict: no noise bar |
| sector: Energy | +0.0152 | 0.64 | 0.64 | 99 | 99.0 | 1.98 | 0.52 | 0.22 | no verdict: no noise bar |
| sector: General | +0.0257 | 1.03 | 1.03 | 99 | 99.0 | 1.98 | 0.57 | 0.36 | no verdict: no noise bar |
| sector: Healthcare Services | +0.0043 | 0.18 | 0.18 | 99 | 99.0 | 1.98 | 0.48 | 0.06 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0055 | 0.33 | 0.33 | 99 | 99.0 | 1.98 | 0.53 | 0.12 | no verdict: no noise bar |
| sector: Real Estate / REITs | +0.0117 | 0.48 | 0.48 | 99 | 99.0 | 1.98 | 0.53 | 0.17 | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0198 | 1.14 | 1.14 | 99 | 99.0 | 1.98 | 0.62 | 0.40 | no verdict: no noise bar |
| sector: Technology / Software | +0.0254 | 1.53 | 1.53 | 99 | 99.0 | 1.98 | 0.57 | 0.53 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | -0.0085 | -0.35 | -0.35 | 99 | 99.0 | 1.98 | 0.48 | -0.12 | no verdict: no noise bar |
| sector-neutral | +0.0105 | 0.90 | 0.90 | 99 | 99.0 | 1.98 | 0.57 | 0.31 | no verdict: no noise bar |
| size-neutral | +0.0140 | 1.00 | 1.00 | 99 | 99.0 | 1.98 | 0.54 | 0.35 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 68; of the size-neutral: 932.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0020 | left out | left out | 66 | 22.0 | left out | 0.47 | -0.05 | no verdict |
| split: validation | +0.0389 | left out | left out | 29 | 9.7 | left out | 0.59 | 1.06 | no verdict |
| block: 2016-2018 | -0.0017 | left out | left out | 34 | 11.3 | left out | 0.53 | -0.04 | no verdict |
| block: 2019-2021 | +0.0142 | left out | left out | 34 | 11.3 | left out | 0.44 | 0.29 | no verdict |
| block: 2022-2024 | +0.0210 | left out | left out | 27 | 9.0 | left out | 0.56 | 0.65 | no verdict |
| market: down | -0.0314 | left out | left out | 28 | 9.3 | left out | 0.43 | -0.85 | no verdict |
| market: up | +0.0279 | left out | left out | 67 | 22.3 | left out | 0.54 | 0.65 | no verdict |
| sector: Banks / Financials | -0.0143 | left out | left out | 95 | 31.7 | left out | 0.45 | -0.23 | no verdict |
| sector: Biotech / Pharma | +0.0158 | left out | left out | 95 | 31.7 | left out | 0.51 | 0.23 | no verdict |
| sector: Energy | +0.0025 | left out | left out | 95 | 31.7 | left out | 0.55 | 0.04 | no verdict |
| sector: General | +0.0187 | left out | left out | 95 | 31.7 | left out | 0.57 | 0.24 | no verdict |
| sector: Healthcare Services | +0.0370 | left out | left out | 95 | 31.7 | left out | 0.57 | 0.56 | no verdict |
| sector: Industrials / Materials | +0.0235 | left out | left out | 95 | 31.7 | left out | 0.55 | 0.50 | no verdict |
| sector: Real Estate / REITs | -0.0161 | left out | left out | 95 | 31.7 | left out | 0.48 | -0.20 | no verdict |
| sector: Retail / Consumer | +0.0079 | left out | left out | 95 | 31.7 | left out | 0.45 | 0.18 | no verdict |
| sector: Technology / Software | +0.0115 | left out | left out | 95 | 31.7 | left out | 0.49 | 0.24 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0063 | left out | left out | 95 | 31.7 | left out | 0.52 | 0.09 | no verdict |
| sector-neutral | +0.0069 | left out | left out | 95 | 31.7 | left out | 0.46 | 0.22 | no verdict |
| size-neutral | +0.0110 | left out | left out | 95 | 31.7 | left out | 0.53 | 0.28 | no verdict |

Names left out of the sector-neutral figure: 66; of the size-neutral: 901.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0089 | left out | left out | 63 | 10.5 | left out | 0.40 | -0.20 | no verdict |
| split: validation | +0.0137 | left out | left out | 25 | 4.2 | left out | 0.44 | 0.42 | no verdict |
| block: 2016-2018 | -0.0296 | left out | left out | 34 | 5.7 | left out | 0.35 | -0.70 | no verdict |
| block: 2019-2021 | +0.0312 | left out | left out | 31 | 5.2 | left out | 0.48 | 0.65 | no verdict |
| block: 2022-2024 | -0.0077 | left out | left out | 23 | 3.8 | left out | 0.39 | -0.30 | no verdict |
| market: down | -0.0392 | left out | left out | 19 | 3.2 | left out | 0.32 | -1.17 | no verdict |
| market: up | +0.0076 | left out | left out | 69 | 11.5 | left out | 0.43 | 0.18 | no verdict |
| sector: Banks / Financials | -0.0172 | left out | left out | 88 | 14.7 | left out | 0.44 | -0.26 | no verdict |
| sector: Biotech / Pharma | +0.0121 | left out | left out | 88 | 14.7 | left out | 0.56 | 0.20 | no verdict |
| sector: Energy | -0.0004 | left out | left out | 88 | 14.7 | left out | 0.56 | -0.01 | no verdict |
| sector: General | +0.0176 | left out | left out | 88 | 14.7 | left out | 0.51 | 0.24 | no verdict |
| sector: Healthcare Services | +0.0424 | left out | left out | 88 | 14.7 | left out | 0.58 | 0.68 | no verdict |
| sector: Industrials / Materials | +0.0107 | left out | left out | 88 | 14.7 | left out | 0.51 | 0.23 | no verdict |
| sector: Real Estate / REITs | -0.0275 | left out | left out | 88 | 14.7 | left out | 0.45 | -0.34 | no verdict |
| sector: Retail / Consumer | -0.0057 | left out | left out | 88 | 14.7 | left out | 0.42 | -0.12 | no verdict |
| sector: Technology / Software | +0.0119 | left out | left out | 88 | 14.7 | left out | 0.52 | 0.26 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0239 | left out | left out | 88 | 14.7 | left out | 0.43 | -0.35 | no verdict |
| sector-neutral | +0.0015 | left out | left out | 88 | 14.7 | left out | 0.41 | 0.05 | no verdict |
| size-neutral | -0.0031 | left out | left out | 88 | 14.7 | left out | 0.42 | -0.08 | no verdict |

Names left out of the sector-neutral figure: 63; of the size-neutral: 850.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0041 | left out | left out | 56 | 4.7 | left out | 0.41 | -0.09 | no verdict |
| split: validation | +0.0173 | left out | left out | 20 | 1.7 | left out | 0.55 | 0.54 | no verdict |
| block: 2016-2018 | -0.0060 | left out | left out | 34 | 2.8 | left out | 0.35 | -0.17 | no verdict |
| block: 2019-2021 | +0.0144 | left out | left out | 24 | 2.0 | left out | 0.54 | 0.24 | no verdict |
| block: 2022-2024 | -0.0014 | left out | left out | 18 | 1.5 | left out | 0.50 | -0.05 | no verdict |
| market: down | -0.0286 | left out | left out | 13 | 1.1 | left out | 0.38 | -0.75 | no verdict |
| market: up | +0.0077 | left out | left out | 63 | 5.2 | left out | 0.46 | 0.17 | no verdict |
| sector: Banks / Financials | -0.0061 | left out | left out | 76 | 6.3 | left out | 0.55 | -0.09 | no verdict |
| sector: Biotech / Pharma | +0.0112 | left out | left out | 76 | 6.3 | left out | 0.51 | 0.18 | no verdict |
| sector: Energy | -0.0052 | left out | left out | 76 | 6.3 | left out | 0.50 | -0.07 | no verdict |
| sector: General | -0.0094 | left out | left out | 76 | 6.3 | left out | 0.46 | -0.12 | no verdict |
| sector: Healthcare Services | +0.0128 | left out | left out | 76 | 6.3 | left out | 0.53 | 0.23 | no verdict |
| sector: Industrials / Materials | +0.0095 | left out | left out | 76 | 6.3 | left out | 0.49 | 0.22 | no verdict |
| sector: Real Estate / REITs | -0.0231 | left out | left out | 76 | 6.3 | left out | 0.47 | -0.28 | no verdict |
| sector: Retail / Consumer | -0.0032 | left out | left out | 76 | 6.3 | left out | 0.49 | -0.06 | no verdict |
| sector: Technology / Software | +0.0205 | left out | left out | 76 | 6.3 | left out | 0.51 | 0.44 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0078 | left out | left out | 76 | 6.3 | left out | 0.50 | -0.11 | no verdict |
| sector-neutral | +0.0002 | left out | left out | 76 | 6.3 | left out | 0.49 | 0.00 | no verdict |
| size-neutral | +0.0031 | left out | left out | 76 | 6.3 | left out | 0.45 | 0.08 | no verdict |

Names left out of the sector-neutral figure: 56; of the size-neutral: 755.

## 9. Coverage

All: 49487 of 50953 name-months have a value (97.1%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6327 | 6206 | 98.1 |
| Biotech / Pharma | 2683 | 2633 | 98.1 |
| Energy | 2698 | 2621 | 97.1 |
| General | 2309 | 2266 | 98.1 |
| Healthcare Services | 3307 | 3249 | 98.2 |
| Industrials / Materials | 10102 | 9909 | 98.1 |
| Real Estate / REITs | 3074 | 3023 | 98.3 |
| Retail / Consumer | 8684 | 8422 | 97.0 |
| Technology / Software | 6925 | 6699 | 96.7 |
| Telecom / Media | 1695 | 1453 | 85.7 |
| Utilities | 3002 | 2938 | 97.9 |

Lowest months: 2016-01-04: 0.0%; 2016-02-01: 0.0%; 2020-05-01: 98.6%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 2 (2016-01, 2016-02).

Names the price door refused: 6 (no price file: 6; any other reason: 0). ACE: no price file. DISCK: no price file. FOX: no price file. GOOG: no price file. NWS: no price file. UA: no price file.

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.159% a hold; CMA -0.107; HML +0.063; Mkt-RF +0.025; Mom -0.074; RMW -0.043; SMB -0.061. R squared 0.091, 99 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

