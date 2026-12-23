# WS06-GOLDEN on sp500

Workstream ws-06. Inputs: prices. Lag rule: the closes up to the as-of day, the prior month's last trading day; nothing later is handed over. Expected sign: 1. Reference: none: a popular rule. Nearest: Avramov, Kaplanski and Subrahmanyam (2021), Review of Financial Economics 39(2).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit 2a3eba9608cefdc0039416f47eddf59e24cf573a, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp500.parquet, SHA-256 ce1b48fe9a4d7c7bc93e998e4996bdfa8938cb9227f1fa1b97a30e949a549e49; the run is on 50953 member months in 101 months.

## Registered, and the verdict at the registered tier

Registry entry WS06-GOLDEN (ws_06.yaml, at commit 2a3eba9): tier B, predicted sign +1, noise seed 6000107.

**The verdict at the registered tier (Tier B, both bars at 0.5%): NOT SHOWN.** The headline rank IC at 21 trading days, on every month, held to both bars at 0.5%: t 0.16; Student's bar 2.88; noise bar 3.16, from 20000 sticky noise features.

The headline is judged in the S&P 500 (PROGRAM.md Section 6.4): this is the figure the tier's bar is asked of. Promotion is that section's: this verdict is one of the things it asks.

The FDR step's input (no verdict is taken from it): p = 0.8857, the larger of the Student's p (0.8697) and the share of the 20000 noise features at or beyond its |t| (0.8857). PROGRAM.md Section 6.4.

Run 1 of WS06-GOLDEN in the sp500.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0038 | 0.16 | 0.16 | 91 | 91.0 | 1.99 | 2.25 | 0.54 | 0.06 | no |
| 63 trading days | +0.0111 | left out | left out | 87 | 29.0 | left out | left out | 0.57 | 0.21 | no verdict |
| 126 trading days | +0.0247 | left out | left out | 80 | 13.3 | left out | left out | 0.59 | 0.46 | no verdict |
| 252 trading days | +0.0150 | left out | left out | 68 | 5.7 | left out | left out | 0.59 | 0.25 | no verdict |

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0087 at 21 trading days, t 0.38, 91 dates. The price-only door refused 6 name(s): ACE: no price file; DISCK: no price file; FOX: no price file; GOOG: no price file; NWS: no price file; UA: no price file.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 6000107. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.16 | 1.99 | 2.25 (2.19 to 2.31) | 89.33% | 8.50% | 4000 | no |
| 21 | by split: discovery | 0.18 | 2.00 | 2.28 (2.21 to 2.38) | 88.67% | 8.50% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 0.03 | 2.04 | 2.18 (2.13 to 2.24) | 97.88% | 6.73% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 0.72 | 1.99 | 2.34 (2.27 to 2.42) | 55.17% | 9.18% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (28 dates) | 0.49 | 2.05 | 2.29 (2.23 to 2.36) | 68.03% | 8.28% | 4000 | no |
| 126 | the fixed offset (13 dates) | -0.46 | 2.18 | 2.25 (2.16 to 2.33) | 67.85% | 5.60% | 4000 | no |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.16 | 2.88 | 3.16 (3.12 to 3.23) | 88.56% | 1.04% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2017-01 | 28 | +0.0160 | 0.49 | 2.05 | no |
| 63 | 1 | 2016-11 | 30 | +0.0260 | 0.74 | - | no verdict |
| 63 | 2 | 2016-12 | 29 | -0.0090 | -0.24 | - | no verdict |
| 126 | 0 (fixed) | 2017-01 | 13 | -0.0171 | -0.46 | 2.18 | no |
| 126 | 1 | 2017-02 | 13 | +0.0653 | 1.38 | - | no verdict |
| 126 | 2 | 2017-03 | 13 | +0.0187 | 0.28 | - | no verdict |
| 126 | 3 | 2017-04 | 13 | +0.0613 | 1.11 | - | no verdict |
| 126 | 4 | 2016-11 | 15 | +0.0378 | 0.78 | - | no verdict |
| 126 | 5 | 2016-12 | 13 | -0.0199 | -0.39 | - | no verdict |
| 252 | 0 (fixed) | 2017-01 | 6 | +0.0191 | - | - | figures only |
| 252 | 1 | 2017-02 | 6 | +0.1120 | - | - | figures only |
| 252 | 2 | 2017-03 | 6 | +0.1126 | - | - | figures only |
| 252 | 3 | 2017-04 | 6 | +0.0414 | - | - | figures only |
| 252 | 4 | 2017-05 | 6 | +0.0021 | - | - | figures only |
| 252 | 5 | 2017-06 | 6 | -0.0723 | - | - | figures only |
| 252 | 6 | 2017-07 | 5 | -0.0820 | - | - | figures only |
| 252 | 7 | 2017-08 | 5 | -0.0113 | - | - | figures only |
| 252 | 8 | 2017-09 | 5 | -0.0460 | - | - | figures only |
| 252 | 9 | 2017-10 | 5 | -0.0153 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | +0.0579 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | +0.0261 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.07 | +0.08 | -0.10 | +0.11 | -0.02 | +0.05 | no |
| 63 | -0.15 | +0.04 | -0.09 | +0.13 | +0.06 | +0.21 | no |
| 126 | -0.13 | +0.04 | -0.22 | +0.22 | +0.08 | +0.21 | no |
| 252 | +0.69 | +0.63 | -0.60 | -0.38 | -0.34 | -1.03 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 91 (the top fifth's edge: 0); at 63 trading days 0 of 87 (the top fifth's edge: 0); at 126 trading days 0 of 80 (the top fifth's edge: 0); at 252 trading days 0 of 68 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | -0.02 | -0.16 | 91 | 91 |
| 63 | +0.06 | -0.46 | 87 | 87 |
| 126 | +0.08 | -0.93 | 80 | 80 |
| 252 | -0.34 | -3.06 | 68 | 68 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0038 |
| 63 | +0.0111 |
| 126 | +0.0247 |
| 252 | +0.0150 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.225. Cost drag at 10 basis points a side: 0.54% a year.

Months in which equal values cross the edge of the top fifth: 0 of 91.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0112 (t 0.72, Newey-West t 0.72, bar 1.99, 91 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.34, is shown beside it: no verdict is taken from it.
Measured on 91 months and 33348 name-months (366 names a month on average); the headline on 91 months and 45280 name-months (498 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0193 (87 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 87 months and 31818 name-months (366 names a month on average); the headline on 87 months and 43283 name-months (498 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0354 (80 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 80 months and 29134 name-months (364 names a month on average); the headline on 80 months and 39789 name-months (497 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0054 (68 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 68 months and 24611 name-months (362 names a month on average); the headline on 68 months and 33808 name-months (497 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0051 | 0.18 | 0.18 | 60 | 60.0 | 2.00 | 0.50 | 0.08 | the predicted sign: yes |
| split: validation | +0.0013 | 0.03 | 0.03 | 31 | 31.0 | 2.04 | 0.61 | 0.02 | the predicted sign: yes |
| block: 2016-2018 | +0.0363 | 1.10 | 1.10 | 26 | 26.0 | 2.06 | 0.54 | 0.75 | no verdict: no noise bar |
| block: 2019-2021 | -0.0205 | -0.50 | -0.50 | 36 | 36.0 | 2.03 | 0.47 | -0.29 | no verdict: no noise bar |
| block: 2022-2024 | +0.0048 | 0.11 | 0.11 | 29 | 29.0 | 2.05 | 0.62 | 0.07 | no verdict: no noise bar |
| market: down | +0.0702 | 2.12 | 2.12 | 32 | 32.0 | 2.04 | 0.75 | 1.30 | no verdict: no noise bar |
| market: up | -0.0322 | -1.09 | -1.09 | 59 | 59.0 | 2.00 | 0.42 | -0.49 | no verdict: no noise bar |
| sector: Banks / Financials | -0.0116 | -0.37 | -0.37 | 91 | 91.0 | 1.99 | 0.48 | -0.13 | no verdict: no noise bar |
| sector: Biotech / Pharma | +0.0324 | 1.06 | 1.06 | 91 | 91.0 | 1.99 | 0.55 | 0.39 | no verdict: no noise bar |
| sector: Energy | -0.0152 | -0.45 | -0.45 | 91 | 91.0 | 1.99 | 0.48 | -0.17 | no verdict: no noise bar |
| sector: General | +0.0020 | 0.07 | 0.07 | 91 | 91.0 | 1.99 | 0.47 | 0.02 | no verdict: no noise bar |
| sector: Healthcare Services | -0.0103 | -0.32 | -0.32 | 91 | 91.0 | 1.99 | 0.48 | -0.12 | no verdict: no noise bar |
| sector: Industrials / Materials | -0.0066 | -0.28 | -0.28 | 91 | 91.0 | 1.99 | 0.48 | -0.10 | no verdict: no noise bar |
| sector: Real Estate / REITs | +0.0122 | 0.33 | 0.33 | 91 | 91.0 | 1.99 | 0.48 | 0.12 | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0093 | 0.36 | 0.36 | 91 | 91.0 | 1.99 | 0.52 | 0.13 | no verdict: no noise bar |
| sector: Technology / Software | +0.0019 | 0.08 | 0.08 | 91 | 91.0 | 1.99 | 0.51 | 0.03 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | -0.0321 | -1.12 | -1.12 | 91 | 91.0 | 1.99 | 0.44 | -0.41 | no verdict: no noise bar |
| sector-neutral | +0.0006 | 0.03 | 0.03 | 91 | 91.0 | 1.99 | 0.54 | 0.01 | no verdict: no noise bar |
| size-neutral | +0.0014 | 0.07 | 0.07 | 91 | 91.0 | 1.99 | 0.53 | 0.02 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 60; of the size-neutral: 826.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0224 | left out | left out | 58 | 19.3 | left out | 0.59 | 0.41 | no verdict |
| split: validation | -0.0114 | left out | left out | 29 | 9.7 | left out | 0.55 | -0.21 | no verdict |
| block: 2016-2018 | +0.0473 | left out | left out | 26 | 8.7 | left out | 0.62 | 1.53 | no verdict |
| block: 2019-2021 | -0.0139 | left out | left out | 34 | 11.3 | left out | 0.53 | -0.20 | no verdict |
| block: 2022-2024 | +0.0078 | left out | left out | 27 | 9.0 | left out | 0.59 | 0.15 | no verdict |
| market: down | +0.0655 | left out | left out | 27 | 9.0 | left out | 0.74 | 1.49 | no verdict |
| market: up | -0.0134 | left out | left out | 60 | 20.0 | left out | 0.50 | -0.23 | no verdict |
| sector: Banks / Financials | -0.0298 | left out | left out | 87 | 29.0 | left out | 0.47 | -0.36 | no verdict |
| sector: Biotech / Pharma | +0.0687 | left out | left out | 87 | 29.0 | left out | 0.61 | 0.87 | no verdict |
| sector: Energy | -0.0096 | left out | left out | 87 | 29.0 | left out | 0.52 | -0.11 | no verdict |
| sector: General | -0.0102 | left out | left out | 87 | 29.0 | left out | 0.45 | -0.15 | no verdict |
| sector: Healthcare Services | -0.0045 | left out | left out | 87 | 29.0 | left out | 0.48 | -0.05 | no verdict |
| sector: Industrials / Materials | +0.0054 | left out | left out | 87 | 29.0 | left out | 0.56 | 0.10 | no verdict |
| sector: Real Estate / REITs | +0.0036 | left out | left out | 87 | 29.0 | left out | 0.49 | 0.03 | no verdict |
| sector: Retail / Consumer | +0.0113 | left out | left out | 87 | 29.0 | left out | 0.60 | 0.17 | no verdict |
| sector: Technology / Software | +0.0029 | left out | left out | 87 | 29.0 | left out | 0.49 | 0.05 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0197 | left out | left out | 87 | 29.0 | left out | 0.46 | -0.27 | no verdict |
| sector-neutral | +0.0038 | left out | left out | 87 | 29.0 | left out | 0.54 | 0.08 | no verdict |
| size-neutral | +0.0073 | left out | left out | 87 | 29.0 | left out | 0.54 | 0.15 | no verdict |

Names left out of the sector-neutral figure: 58; of the size-neutral: 796.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0232 | left out | left out | 55 | 9.2 | left out | 0.60 | 0.40 | no verdict |
| split: validation | +0.0280 | left out | left out | 25 | 4.2 | left out | 0.56 | 0.62 | no verdict |
| block: 2016-2018 | +0.0453 | left out | left out | 26 | 4.3 | left out | 0.62 | 1.38 | no verdict |
| block: 2019-2021 | -0.0138 | left out | left out | 31 | 5.2 | left out | 0.55 | -0.19 | no verdict |
| block: 2022-2024 | +0.0533 | left out | left out | 23 | 3.8 | left out | 0.61 | 1.35 | no verdict |
| market: down | +0.0887 | left out | left out | 19 | 3.2 | left out | 0.74 | 1.92 | no verdict |
| market: up | +0.0047 | left out | left out | 61 | 10.2 | left out | 0.54 | 0.09 | no verdict |
| sector: Banks / Financials | -0.0218 | left out | left out | 80 | 13.3 | left out | 0.57 | -0.27 | no verdict |
| sector: Biotech / Pharma | +0.0682 | left out | left out | 80 | 13.3 | left out | 0.69 | 0.91 | no verdict |
| sector: Energy | -0.0144 | left out | left out | 80 | 13.3 | left out | 0.46 | -0.21 | no verdict |
| sector: General | -0.0177 | left out | left out | 80 | 13.3 | left out | 0.53 | -0.27 | no verdict |
| sector: Healthcare Services | -0.0054 | left out | left out | 80 | 13.3 | left out | 0.50 | -0.06 | no verdict |
| sector: Industrials / Materials | +0.0468 | left out | left out | 80 | 13.3 | left out | 0.66 | 0.80 | no verdict |
| sector: Real Estate / REITs | +0.0171 | left out | left out | 80 | 13.3 | left out | 0.54 | 0.16 | no verdict |
| sector: Retail / Consumer | +0.0055 | left out | left out | 80 | 13.3 | left out | 0.50 | 0.08 | no verdict |
| sector: Technology / Software | -0.0117 | left out | left out | 80 | 13.3 | left out | 0.49 | -0.19 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0011 | left out | left out | 80 | 13.3 | left out | 0.47 | -0.01 | no verdict |
| sector-neutral | +0.0113 | left out | left out | 80 | 13.3 | left out | 0.57 | 0.23 | no verdict |
| size-neutral | +0.0186 | left out | left out | 80 | 13.3 | left out | 0.61 | 0.39 | no verdict |

Names left out of the sector-neutral figure: 55; of the size-neutral: 745.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0227 | left out | left out | 48 | 4.0 | left out | 0.65 | 0.33 | no verdict |
| split: validation | -0.0035 | left out | left out | 20 | 1.7 | left out | 0.45 | -0.10 | no verdict |
| block: 2016-2018 | +0.0496 | left out | left out | 26 | 2.2 | left out | 0.65 | 1.49 | no verdict |
| block: 2019-2021 | -0.0189 | left out | left out | 24 | 2.0 | left out | 0.58 | -0.20 | no verdict |
| block: 2022-2024 | +0.0102 | left out | left out | 18 | 1.5 | left out | 0.50 | 0.31 | no verdict |
| market: down | +0.0704 | left out | left out | 13 | 1.1 | left out | 0.62 | 1.47 | no verdict |
| market: up | +0.0019 | left out | left out | 55 | 4.6 | left out | 0.58 | 0.03 | no verdict |
| sector: Banks / Financials | +0.0056 | left out | left out | 68 | 5.7 | left out | 0.57 | 0.07 | no verdict |
| sector: Biotech / Pharma | +0.0727 | left out | left out | 68 | 5.7 | left out | 0.66 | 0.96 | no verdict |
| sector: Energy | +0.0021 | left out | left out | 68 | 5.7 | left out | 0.44 | 0.03 | no verdict |
| sector: General | +0.0725 | left out | left out | 68 | 5.7 | left out | 0.71 | 1.10 | no verdict |
| sector: Healthcare Services | -0.0115 | left out | left out | 68 | 5.7 | left out | 0.44 | -0.13 | no verdict |
| sector: Industrials / Materials | +0.0075 | left out | left out | 68 | 5.7 | left out | 0.51 | 0.12 | no verdict |
| sector: Real Estate / REITs | +0.0437 | left out | left out | 68 | 5.7 | left out | 0.59 | 0.40 | no verdict |
| sector: Retail / Consumer | -0.0355 | left out | left out | 68 | 5.7 | left out | 0.53 | -0.54 | no verdict |
| sector: Technology / Software | -0.0639 | left out | left out | 68 | 5.7 | left out | 0.35 | -1.16 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0002 | left out | left out | 68 | 5.7 | left out | 0.53 | 0.00 | no verdict |
| sector-neutral | -0.0019 | left out | left out | 68 | 5.7 | left out | 0.57 | -0.04 | no verdict |
| size-neutral | +0.0076 | left out | left out | 68 | 5.7 | left out | 0.54 | 0.14 | no verdict |

Names left out of the sector-neutral figure: 48; of the size-neutral: 650.

## 9. Coverage

All: 45283 of 50953 name-months have a value (88.9%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6327 | 5696 | 90.0 |
| Biotech / Pharma | 2683 | 2427 | 90.5 |
| Energy | 2698 | 2325 | 86.2 |
| General | 2309 | 2097 | 90.8 |
| Healthcare Services | 3307 | 2989 | 90.4 |
| Industrials / Materials | 10102 | 9068 | 89.8 |
| Real Estate / REITs | 3074 | 2803 | 91.2 |
| Retail / Consumer | 8684 | 7650 | 88.1 |
| Technology / Software | 6925 | 6198 | 89.5 |
| Telecom / Media | 1695 | 1293 | 76.3 |
| Utilities | 3002 | 2677 | 89.2 |

Lowest months: 2016-01-04: 0.0%; 2016-02-01: 0.0%; 2016-03-01: 0.0%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 10 (2016-01, 2016-02, 2016-03, 2016-04, 2016-05, 2016-06, 2016-07, 2016-08, 2016-09, 2016-10).

Names the price door refused: 6 (no price file: 6; any other reason: 0). ACE: no price file. DISCK: no price file. FOX: no price file. GOOG: no price file. NWS: no price file. UA: no price file.

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.093% a hold; CMA -0.296; HML +0.194; Mkt-RF -0.041; Mom +0.371; RMW -0.052; SMB +0.072. R squared 0.412, 91 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

