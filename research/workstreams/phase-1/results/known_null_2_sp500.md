# P1-KNOWN-NULL-2 on sp500

Workstream phase-1. Inputs: random numbers. Lag rule: none: pure noise, one number a name, drawn before any return is read. Expected sign: 1. Reference: none: a check of the harness (registry phase-1.yaml, P1-KNOWN-NULL-2).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.

## Registered, and the verdict at the registered tier

Registry entry P1-KNOWN-NULL-2 (phase-1.yaml, at commit 59f5d05): tier A, predicted sign +1, noise seed 26121233. It is registered as A HARNESS CHECK: a check of the tool, not a test of a signal, outside the FDR family and the count of tests.

**The verdict at the registered tier (Tier A, both bars at 5%): NOT SHOWN.** The headline rank IC at 21 trading days, on every month, held to both bars at 5%: t 1.03; Student's bar 1.98; noise bar 2.21, from 4000 sticky noise features.

The headline is judged in the S&P 500 (PROGRAM.md Section 6.4): this is the figure the tier's bar is asked of. Promotion is that section's: this verdict is one of the things it asks.

The FDR step's input (no verdict is taken from it): p = 0.3746, the larger of the Student's p (0.3045) and the share of the 20000 noise features at or beyond its |t| (0.3746). PROGRAM.md Section 6.4. This entry is a harness check: it is outside the FDR family, and its p goes to no FDR step.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0053 | 1.03 | 1.03 | 101 | 101.0 | 1.98 | 0.56 | 0.36 | no |
| 63 trading days | +0.0143 | left out | left out | 97 | 32.3 | left out | 0.60 | 1.07 | no verdict |
| 126 trading days | +0.0220 | left out | left out | 90 | 15.0 | left out | 0.69 | 1.76 | no verdict |
| 252 trading days | +0.0400 | left out | left out | 78 | 6.5 | left out | 0.86 | 3.48 | no verdict |

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; on the 2021-24 history 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 26121233. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 1.03 | 1.98 | 2.21 (2.16 to 2.26) | 37.45% | 7.70% | 4000 | no |
| 21 | by split: discovery | 0.86 | 1.99 | 2.19 (2.15 to 2.25) | 45.15% | 7.55% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 0.56 | 2.04 | 2.22 (2.14 to 2.27) | 61.52% | 7.22% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 0.61 | 1.98 | 2.36 (2.32 to 2.45) | 60.27% | 10.17% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (32 dates) | 1.87 | 2.04 | 2.26 (2.17 to 2.33) | 9.83% | 7.30% | 4000 | no |
| 126 | the fixed offset (15 dates) | 2.28 | 2.14 | 2.15 (2.10 to 2.23) | 3.98% | 5.10% | 4000 | yes |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 1.03 | 2.87 | 3.22 (3.11 to 3.31) | 37.46% | 1.18% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | Its first month | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-01 | 32 | +0.0146 | 1.87 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | +0.0141 | 1.65 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | +0.0143 | 1.69 | - | no verdict |
| 126 | 0 (fixed) | 2016-01 | 15 | +0.0284 | 2.28 | 2.14 | yes |
| 126 | 1 | 2016-02 | 15 | +0.0209 | 1.97 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | +0.0191 | 2.27 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | +0.0183 | 1.90 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | +0.0210 | 1.71 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | +0.0245 | 1.67 | - | no verdict |
| 252 | 0 (fixed) | 2016-01 | 7 | +0.0318 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | +0.0411 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | +0.0372 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | +0.0315 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | +0.0388 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | +0.0440 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | +0.0436 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | +0.0378 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | +0.0448 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | +0.0377 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | +0.0486 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | +0.0456 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.00 | -0.18 | +0.07 | +0.09 | +0.03 | +0.03 | no |
| 63 | -0.09 | -0.56 | +0.21 | +0.22 | +0.22 | +0.32 | no |
| 126 | -0.26 | -1.06 | +0.48 | +0.35 | +0.50 | +0.76 | no |
| 252 | -0.85 | -2.08 | +0.86 | +0.67 | +1.40 | +2.25 | no |

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.03 | -0.07 | 101 | 101 |
| 63 | +0.22 | -0.15 | 97 | 97 |
| 126 | +0.50 | -0.33 | 90 | 90 |
| 252 | +1.40 | -1.03 | 78 | 78 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0053 |
| 63 | +0.0143 |
| 126 | +0.0220 |
| 252 | +0.0400 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.006. Cost drag at 10 basis points a side: 0.01% a year.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0030 (t 0.61, Newey-West t 0.61, bar 1.98, 99 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.36, is shown beside it: no verdict is taken from it.
Measured on 99 months and 36230 name-months (366 names a month on average); the headline on 101 months and 50493 name-months (500 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0075 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 34694 name-months (365 names a month on average); the headline on 97 months and 48483 name-months (500 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0142 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 32000 name-months (364 names a month on average); the headline on 90 months and 44973 name-months (500 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0316 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 27462 name-months (361 names a month on average); the headline on 78 months and 38960 name-months (499 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0056 | 0.86 | 0.86 | 70 | 70.0 | 1.99 | 0.56 | 0.36 | the predicted sign: yes |
| split: validation | +0.0047 | 0.56 | 0.56 | 31 | 31.0 | 2.04 | 0.58 | 0.35 | the predicted sign: yes |
| block: 2016-2018 | +0.0045 | 0.46 | 0.46 | 36 | 36.0 | 2.03 | 0.61 | 0.27 | no verdict: no noise bar |
| block: 2019-2021 | +0.0063 | 0.76 | 0.76 | 36 | 36.0 | 2.03 | 0.50 | 0.44 | no verdict: no noise bar |
| block: 2022-2024 | +0.0052 | 0.58 | 0.58 | 29 | 29.0 | 2.05 | 0.59 | 0.38 | no verdict: no noise bar |
| market: down | +0.0126 | 1.46 | 1.46 | 36 | 36.0 | 2.03 | 0.64 | 0.84 | no verdict: no noise bar |
| market: up | +0.0013 | 0.20 | 0.20 | 65 | 65.0 | 2.00 | 0.52 | 0.08 | no verdict: no noise bar |
| sector: Banks / Financials | +0.0054 | 0.44 | 0.44 | 101 | 101.0 | 1.98 | 0.52 | 0.15 | no verdict: no noise bar |
| sector: Biotech / Pharma | -0.0020 | -0.09 | -0.09 | 101 | 101.0 | 1.98 | 0.48 | -0.03 | no verdict: no noise bar |
| sector: Energy | +0.0026 | 0.11 | 0.11 | 101 | 101.0 | 1.98 | 0.53 | 0.04 | no verdict: no noise bar |
| sector: General | -0.0140 | -0.67 | -0.67 | 101 | 101.0 | 1.98 | 0.49 | -0.23 | no verdict: no noise bar |
| sector: Healthcare Services | +0.0159 | 1.02 | 1.02 | 101 | 101.0 | 1.98 | 0.57 | 0.35 | no verdict: no noise bar |
| sector: Industrials / Materials | -0.0014 | -0.14 | -0.14 | 101 | 101.0 | 1.98 | 0.47 | -0.05 | no verdict: no noise bar |
| sector: Real Estate / REITs | -0.0106 | -0.56 | -0.56 | 101 | 101.0 | 1.98 | 0.45 | -0.19 | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0140 | 1.19 | 1.19 | 101 | 101.0 | 1.98 | 0.53 | 0.41 | no verdict: no noise bar |
| sector: Technology / Software | -0.0017 | -0.14 | -0.14 | 101 | 101.0 | 1.98 | 0.49 | -0.05 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | +0.0023 | 0.10 | 0.10 | 101 | 101.0 | 1.98 | 0.48 | 0.03 | no verdict: no noise bar |
| sector-neutral | +0.0069 | 1.41 | 1.41 | 101 | 101.0 | 1.98 | 0.58 | 0.49 | no verdict: no noise bar |
| size-neutral | +0.0039 | 0.74 | 0.74 | 100 | 100.0 | 1.98 | 0.56 | 0.26 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 70; of the size-neutral: 1454.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0165 | left out | left out | 68 | 22.7 | left out | 0.60 | 1.14 | no verdict |
| split: validation | +0.0093 | left out | left out | 29 | 9.7 | left out | 0.59 | 0.86 | no verdict |
| block: 2016-2018 | +0.0132 | left out | left out | 36 | 12.0 | left out | 0.56 | 0.81 | no verdict |
| block: 2019-2021 | +0.0172 | left out | left out | 34 | 11.3 | left out | 0.62 | 1.43 | no verdict |
| block: 2022-2024 | +0.0121 | left out | left out | 27 | 9.0 | left out | 0.63 | 1.13 | no verdict |
| market: down | +0.0149 | left out | left out | 28 | 9.3 | left out | 0.61 | 1.09 | no verdict |
| market: up | +0.0141 | left out | left out | 69 | 23.0 | left out | 0.59 | 1.05 | no verdict |
| sector: Banks / Financials | +0.0050 | left out | left out | 97 | 32.3 | left out | 0.56 | 0.14 | no verdict |
| sector: Biotech / Pharma | +0.0255 | left out | left out | 97 | 32.3 | left out | 0.44 | 0.36 | no verdict |
| sector: Energy | +0.0237 | left out | left out | 97 | 32.3 | left out | 0.48 | 0.36 | no verdict |
| sector: General | -0.0114 | left out | left out | 97 | 32.3 | left out | 0.48 | -0.21 | no verdict |
| sector: Healthcare Services | +0.0351 | left out | left out | 97 | 32.3 | left out | 0.66 | 0.88 | no verdict |
| sector: Industrials / Materials | +0.0116 | left out | left out | 97 | 32.3 | left out | 0.60 | 0.46 | no verdict |
| sector: Real Estate / REITs | +0.0089 | left out | left out | 97 | 32.3 | left out | 0.55 | 0.17 | no verdict |
| sector: Retail / Consumer | +0.0232 | left out | left out | 97 | 32.3 | left out | 0.62 | 0.70 | no verdict |
| sector: Technology / Software | -0.0064 | left out | left out | 97 | 32.3 | left out | 0.42 | -0.18 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0142 | left out | left out | 97 | 32.3 | left out | 0.45 | 0.22 | no verdict |
| sector-neutral | +0.0164 | left out | left out | 97 | 32.3 | left out | 0.66 | 1.38 | no verdict |
| size-neutral | +0.0121 | left out | left out | 96 | 32.0 | left out | 0.56 | 0.89 | no verdict |

Names left out of the sector-neutral figure: 68; of the size-neutral: 1423.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0251 | left out | left out | 65 | 10.8 | left out | 0.69 | 1.81 | no verdict |
| split: validation | +0.0140 | left out | left out | 25 | 4.2 | left out | 0.68 | 1.77 | no verdict |
| block: 2016-2018 | +0.0187 | left out | left out | 36 | 6.0 | left out | 0.61 | 1.25 | no verdict |
| block: 2019-2021 | +0.0308 | left out | left out | 31 | 5.2 | left out | 0.77 | 2.56 | no verdict |
| block: 2022-2024 | +0.0153 | left out | left out | 23 | 3.8 | left out | 0.70 | 1.91 | no verdict |
| market: down | +0.0389 | left out | left out | 19 | 3.2 | left out | 0.89 | 4.20 | no verdict |
| market: up | +0.0175 | left out | left out | 71 | 11.8 | left out | 0.63 | 1.35 | no verdict |
| sector: Banks / Financials | +0.0144 | left out | left out | 90 | 15.0 | left out | 0.62 | 0.48 | no verdict |
| sector: Biotech / Pharma | +0.0238 | left out | left out | 90 | 15.0 | left out | 0.44 | 0.38 | no verdict |
| sector: Energy | +0.0124 | left out | left out | 90 | 15.0 | left out | 0.44 | 0.19 | no verdict |
| sector: General | -0.0003 | left out | left out | 90 | 15.0 | left out | 0.46 | -0.01 | no verdict |
| sector: Healthcare Services | +0.0327 | left out | left out | 90 | 15.0 | left out | 0.62 | 0.81 | no verdict |
| sector: Industrials / Materials | +0.0174 | left out | left out | 90 | 15.0 | left out | 0.58 | 0.69 | no verdict |
| sector: Real Estate / REITs | +0.0040 | left out | left out | 90 | 15.0 | left out | 0.49 | 0.09 | no verdict |
| sector: Retail / Consumer | +0.0404 | left out | left out | 90 | 15.0 | left out | 0.68 | 1.26 | no verdict |
| sector: Technology / Software | +0.0014 | left out | left out | 90 | 15.0 | left out | 0.49 | 0.05 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0202 | left out | left out | 90 | 15.0 | left out | 0.60 | 0.33 | no verdict |
| sector-neutral | +0.0231 | left out | left out | 90 | 15.0 | left out | 0.73 | 2.30 | no verdict |
| size-neutral | +0.0205 | left out | left out | 89 | 14.8 | left out | 0.70 | 1.65 | no verdict |

Names left out of the sector-neutral figure: 65; of the size-neutral: 1371.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0468 | left out | left out | 58 | 4.8 | left out | 0.83 | 3.75 | no verdict |
| split: validation | +0.0203 | left out | left out | 20 | 1.7 | left out | 0.95 | 4.38 | no verdict |
| block: 2016-2018 | +0.0362 | left out | left out | 36 | 3.0 | left out | 0.78 | 2.90 | no verdict |
| block: 2019-2021 | +0.0582 | left out | left out | 24 | 2.0 | left out | 0.88 | 4.84 | no verdict |
| block: 2022-2024 | +0.0233 | left out | left out | 18 | 1.5 | left out | 1.00 | 6.06 | no verdict |
| market: down | +0.0431 | left out | left out | 13 | 1.1 | left out | 1.00 | 3.67 | no verdict |
| market: up | +0.0394 | left out | left out | 65 | 5.4 | left out | 0.83 | 3.42 | no verdict |
| sector: Banks / Financials | +0.0299 | left out | left out | 78 | 6.5 | left out | 0.71 | 1.33 | no verdict |
| sector: Biotech / Pharma | +0.0488 | left out | left out | 78 | 6.5 | left out | 0.59 | 0.76 | no verdict |
| sector: Energy | -0.0056 | left out | left out | 78 | 6.5 | left out | 0.46 | -0.09 | no verdict |
| sector: General | +0.0343 | left out | left out | 78 | 6.5 | left out | 0.58 | 0.72 | no verdict |
| sector: Healthcare Services | +0.0392 | left out | left out | 78 | 6.5 | left out | 0.56 | 0.96 | no verdict |
| sector: Industrials / Materials | +0.0142 | left out | left out | 78 | 6.5 | left out | 0.63 | 0.60 | no verdict |
| sector: Real Estate / REITs | +0.0184 | left out | left out | 78 | 6.5 | left out | 0.55 | 0.37 | no verdict |
| sector: Retail / Consumer | +0.0627 | left out | left out | 78 | 6.5 | left out | 0.65 | 2.02 | no verdict |
| sector: Technology / Software | +0.0063 | left out | left out | 78 | 6.5 | left out | 0.46 | 0.25 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0450 | left out | left out | 78 | 6.5 | left out | 0.59 | 1.06 | no verdict |
| sector-neutral | +0.0371 | left out | left out | 78 | 6.5 | left out | 0.86 | 4.25 | no verdict |
| size-neutral | +0.0413 | left out | left out | 77 | 6.4 | left out | 0.84 | 3.80 | no verdict |

Names left out of the sector-neutral figure: 58; of the size-neutral: 1274.

## 9. Coverage

All: 50953 of 50953 name-months have a value (100.0%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6327 | 6327 | 100.0 |
| Biotech / Pharma | 2683 | 2683 | 100.0 |
| Energy | 2698 | 2698 | 100.0 |
| General | 2309 | 2309 | 100.0 |
| Healthcare Services | 3307 | 3307 | 100.0 |
| Industrials / Materials | 10102 | 10102 | 100.0 |
| Real Estate / REITs | 3074 | 3074 | 100.0 |
| Retail / Consumer | 8684 | 8684 | 100.0 |
| Technology / Software | 6925 | 6925 | 100.0 |
| Telecom / Media | 1695 | 1695 | 100.0 |
| Utilities | 3002 | 3002 | 100.0 |

Lowest months: 2016-01-04: 100.0%; 2016-02-01: 100.0%; 2016-03-01: 100.0%.

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.045% a hold; CMA +0.051; HML -0.057; Mkt-RF -0.009; Mom +0.030; RMW +0.013; SMB +0.030. R squared 0.126, 101 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

