# P1-KNOWN-NULL on sp500

Workstream phase-1. Inputs: random numbers. Lag rule: none: pure noise, one number a name, drawn before any return is read. Expected sign: 1. Reference: none: a check of the harness (registry phase-1.yaml, P1-KNOWN-NULL).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.

## Registered, and the verdict at the registered tier

Registry entry P1-KNOWN-NULL (phase-1.yaml, at commit 509bd92): tier A, predicted sign +1, noise seed 26121231. It is registered as A HARNESS CHECK: a check of the tool, not a test of a signal, outside the FDR family and the count of tests.

**The verdict at the registered tier (Tier A, both bars at 5%): NOT SHOWN.** The headline rank ic at 21 trading days, on every month, held to both bars at 5%: t 0.45; Student's bar 1.98; noise bar 2.24, from 4000 sticky noise features.

The headline is judged in the s&p 500 (program.md section 6.4): this is the figure the tier's bar is asked of. Promotion is that section's: this verdict is one of the things it asks.

The FDR step's input (no verdict is taken from it): p = 0.6948, the larger of the Student's p (0.6565) and the share of the 20000 noise features at or beyond its |t| (0.6948). PROGRAM.md Section 6.4. This entry is a harness check: it is outside the FDR family, and its p goes to no FDR step.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0021 | 0.45 | 0.45 | 101 | 101.0 | 1.98 | 0.51 | 0.15 | no |
| 63 trading days | +0.0081 | left out | left out | 97 | 32.3 | left out | 0.59 | 0.60 | no verdict |
| 126 trading days | +0.0163 | left out | left out | 90 | 15.0 | left out | 0.61 | 1.31 | no verdict |
| 252 trading days | +0.0277 | left out | left out | 78 | 6.5 | left out | 0.71 | 2.32 | no verdict |

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact student's bar and above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate p1-g8; on the 2021-24 history 7.25% of sticky noise clears the student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 26121231. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.45 | 1.98 | 2.24 (2.17 to 2.31) | 69.90% | 8.45% | 4000 | no |
| 21 | by split: discovery | 1.53 | 1.99 | 2.18 (2.13 to 2.25) | 17.40% | 7.78% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | -1.32 | 2.04 | 2.15 (2.11 to 2.20) | 23.40% | 6.75% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (32 dates) | 1.18 | 2.04 | 2.24 (2.17 to 2.31) | 29.30% | 7.50% | 4000 | no |
| 126 | the fixed offset (15 dates) | 1.39 | 2.14 | 2.11 (2.04 to 2.22) | 20.42% | 4.75% | 4000 | no |

The rows program.md section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental ic) are each judged by its sign; the row's student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate p1-g9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.45 | 2.87 | 3.17 (3.11 to 3.24) | 69.48% | 1.19% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | Its first month | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-01 | 32 | +0.0092 | 1.18 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | +0.0088 | 1.09 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | +0.0064 | 0.70 | - | no verdict |
| 126 | 0 (fixed) | 2016-01 | 15 | +0.0148 | 1.39 | 2.14 | no |
| 126 | 1 | 2016-02 | 15 | +0.0150 | 1.43 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | +0.0135 | 1.10 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | +0.0157 | 1.82 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | +0.0154 | 1.25 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | +0.0237 | 1.77 | - | no verdict |
| 252 | 0 (fixed) | 2016-01 | 7 | +0.0269 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | +0.0288 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | +0.0286 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | +0.0263 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | +0.0295 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | +0.0326 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | +0.0296 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | +0.0243 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | +0.0327 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | +0.0232 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | +0.0223 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | +0.0259 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | +0.01 | -0.00 | -0.02 | -0.02 | +0.03 | +0.02 | no |
| 63 | -0.09 | +0.08 | -0.03 | -0.09 | +0.12 | +0.21 | no |
| 126 | -0.17 | +0.02 | -0.09 | -0.17 | +0.41 | +0.58 | no |
| 252 | -0.63 | -0.37 | -0.25 | -0.36 | +1.61 | +2.24 | no |

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.03 | - | 101 | 0 |
| 63 | +0.12 | - | 97 | 0 |
| 126 | +0.41 | - | 90 | 0 |
| 252 | +1.61 | - | 78 | 0 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0021 |
| 63 | +0.0081 |
| 126 | +0.0163 |
| 252 | +0.0277 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.005. Cost drag at 10 basis points a side: 0.01% a year.

## 7. Incremental value

21 trading days: no controls were given.
63 trading days: no controls were given.
126 trading days: no controls were given.
252 trading days: no controls were given.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0082 | 1.53 | 1.53 | 70 | 70.0 | 1.99 | 0.59 | 0.63 | the predicted sign: yes |
| split: validation | -0.0118 | -1.32 | -1.32 | 31 | 31.0 | 2.04 | 0.35 | -0.82 | the predicted sign: no |
| block: 2016-2018 | +0.0055 | 0.77 | 0.77 | 36 | 36.0 | 2.03 | 0.56 | 0.44 | no verdict: no noise bar |
| block: 2019-2021 | +0.0099 | 1.23 | 1.23 | 36 | 36.0 | 2.03 | 0.61 | 0.71 | no verdict: no noise bar |
| block: 2022-2024 | -0.0118 | -1.29 | -1.29 | 29 | 29.0 | 2.05 | 0.34 | -0.83 | no verdict: no noise bar |
| market: down | -0.0162 | -2.13 | -2.13 | 36 | 36.0 | 2.03 | 0.36 | -1.23 | no verdict: no noise bar |
| market: up | +0.0123 | 2.18 | 2.18 | 65 | 65.0 | 2.00 | 0.60 | 0.94 | no verdict: no noise bar |
| sector: Banks / Financials | -0.0012 | -0.09 | -0.09 | 101 | 101.0 | 1.98 | 0.44 | -0.03 | no verdict: no noise bar |
| sector: Biotech / Pharma | -0.0253 | -1.26 | -1.26 | 101 | 101.0 | 1.98 | 0.45 | -0.44 | no verdict: no noise bar |
| sector: Energy | -0.0065 | -0.28 | -0.28 | 101 | 101.0 | 1.98 | 0.47 | -0.10 | no verdict: no noise bar |
| sector: General | +0.0275 | 1.31 | 1.31 | 101 | 101.0 | 1.98 | 0.51 | 0.45 | no verdict: no noise bar |
| sector: Healthcare Services | -0.0255 | -1.68 | -1.68 | 101 | 101.0 | 1.98 | 0.49 | -0.58 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0001 | 0.01 | 0.01 | 101 | 101.0 | 1.98 | 0.49 | 0.00 | no verdict: no noise bar |
| sector: Real Estate / REITs | -0.0081 | -0.56 | -0.56 | 101 | 101.0 | 1.98 | 0.48 | -0.19 | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0266 | 2.09 | 2.09 | 101 | 101.0 | 1.98 | 0.57 | 0.72 | no verdict: no noise bar |
| sector: Technology / Software | +0.0080 | 0.66 | 0.66 | 101 | 101.0 | 1.98 | 0.50 | 0.23 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | +0.0029 | 0.16 | 0.16 | 101 | 101.0 | 1.98 | 0.54 | 0.06 | no verdict: no noise bar |
| sector-neutral | +0.0028 | 0.54 | 0.54 | 101 | 101.0 | 1.98 | 0.49 | 0.18 | no verdict: no noise bar |
| size-neutral | +0.0027 | 0.55 | 0.55 | 100 | 100.0 | 1.98 | 0.49 | 0.19 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 70; of the size-neutral: 1454.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0132 | left out | left out | 68 | 22.7 | left out | 0.60 | 1.08 | no verdict |
| split: validation | -0.0038 | left out | left out | 29 | 9.7 | left out | 0.55 | -0.24 | no verdict |
| block: 2016-2018 | +0.0083 | left out | left out | 36 | 12.0 | left out | 0.56 | 0.62 | no verdict |
| block: 2019-2021 | +0.0133 | left out | left out | 34 | 11.3 | left out | 0.62 | 1.09 | no verdict |
| block: 2022-2024 | +0.0014 | left out | left out | 27 | 9.0 | left out | 0.59 | 0.09 | no verdict |
| market: down | -0.0071 | left out | left out | 28 | 9.3 | left out | 0.43 | -0.45 | no verdict |
| market: up | +0.0143 | left out | left out | 69 | 23.0 | left out | 0.65 | 1.17 | no verdict |
| sector: Banks / Financials | +0.0019 | left out | left out | 97 | 32.3 | left out | 0.58 | 0.05 | no verdict |
| sector: Biotech / Pharma | +0.0096 | left out | left out | 97 | 32.3 | left out | 0.51 | 0.20 | no verdict |
| sector: Energy | -0.0083 | left out | left out | 97 | 32.3 | left out | 0.49 | -0.11 | no verdict |
| sector: General | +0.0544 | left out | left out | 97 | 32.3 | left out | 0.52 | 0.86 | no verdict |
| sector: Healthcare Services | -0.0576 | left out | left out | 97 | 32.3 | left out | 0.38 | -1.32 | no verdict |
| sector: Industrials / Materials | +0.0092 | left out | left out | 97 | 32.3 | left out | 0.51 | 0.38 | no verdict |
| sector: Real Estate / REITs | -0.0321 | left out | left out | 97 | 32.3 | left out | 0.46 | -0.66 | no verdict |
| sector: Retail / Consumer | +0.0507 | left out | left out | 97 | 32.3 | left out | 0.68 | 1.57 | no verdict |
| sector: Technology / Software | +0.0091 | left out | left out | 97 | 32.3 | left out | 0.60 | 0.25 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0065 | left out | left out | 97 | 32.3 | left out | 0.49 | -0.13 | no verdict |
| sector-neutral | +0.0078 | left out | left out | 97 | 32.3 | left out | 0.61 | 0.57 | no verdict |
| size-neutral | +0.0081 | left out | left out | 96 | 32.0 | left out | 0.56 | 0.62 | no verdict |

Names left out of the sector-neutral figure: 68; of the size-neutral: 1423.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0182 | left out | left out | 65 | 10.8 | left out | 0.62 | 1.58 | no verdict |
| split: validation | +0.0113 | left out | left out | 25 | 4.2 | left out | 0.60 | 0.77 | no verdict |
| block: 2016-2018 | +0.0134 | left out | left out | 36 | 6.0 | left out | 0.58 | 1.14 | no verdict |
| block: 2019-2021 | +0.0193 | left out | left out | 31 | 5.2 | left out | 0.61 | 1.60 | no verdict |
| block: 2022-2024 | +0.0167 | left out | left out | 23 | 3.8 | left out | 0.65 | 1.16 | no verdict |
| market: down | +0.0009 | left out | left out | 19 | 3.2 | left out | 0.42 | 0.05 | no verdict |
| market: up | +0.0204 | left out | left out | 71 | 11.8 | left out | 0.66 | 1.95 | no verdict |
| sector: Banks / Financials | +0.0017 | left out | left out | 90 | 15.0 | left out | 0.53 | 0.05 | no verdict |
| sector: Biotech / Pharma | -0.0014 | left out | left out | 90 | 15.0 | left out | 0.56 | -0.03 | no verdict |
| sector: Energy | -0.0176 | left out | left out | 90 | 15.0 | left out | 0.42 | -0.26 | no verdict |
| sector: General | +0.0485 | left out | left out | 90 | 15.0 | left out | 0.58 | 0.71 | no verdict |
| sector: Healthcare Services | -0.0675 | left out | left out | 90 | 15.0 | left out | 0.32 | -1.62 | no verdict |
| sector: Industrials / Materials | +0.0239 | left out | left out | 90 | 15.0 | left out | 0.68 | 1.24 | no verdict |
| sector: Real Estate / REITs | -0.0426 | left out | left out | 90 | 15.0 | left out | 0.46 | -0.75 | no verdict |
| sector: Retail / Consumer | +0.0776 | left out | left out | 90 | 15.0 | left out | 0.77 | 2.66 | no verdict |
| sector: Technology / Software | +0.0144 | left out | left out | 90 | 15.0 | left out | 0.57 | 0.43 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0114 | left out | left out | 90 | 15.0 | left out | 0.48 | -0.24 | no verdict |
| sector-neutral | +0.0126 | left out | left out | 90 | 15.0 | left out | 0.66 | 1.03 | no verdict |
| size-neutral | +0.0161 | left out | left out | 89 | 14.8 | left out | 0.63 | 1.38 | no verdict |

Names left out of the sector-neutral figure: 65; of the size-neutral: 1371.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0250 | left out | left out | 58 | 4.8 | left out | 0.67 | 2.19 | no verdict |
| split: validation | +0.0352 | left out | left out | 20 | 1.7 | left out | 0.80 | 2.66 | no verdict |
| block: 2016-2018 | +0.0191 | left out | left out | 36 | 3.0 | left out | 0.61 | 1.78 | no verdict |
| block: 2019-2021 | +0.0273 | left out | left out | 24 | 2.0 | left out | 0.71 | 1.97 | no verdict |
| block: 2022-2024 | +0.0453 | left out | left out | 18 | 1.5 | left out | 0.89 | 4.36 | no verdict |
| market: down | +0.0161 | left out | left out | 13 | 1.1 | left out | 0.62 | 1.30 | no verdict |
| market: up | +0.0300 | left out | left out | 65 | 5.4 | left out | 0.72 | 2.54 | no verdict |
| sector: Banks / Financials | +0.0165 | left out | left out | 78 | 6.5 | left out | 0.55 | 0.44 | no verdict |
| sector: Biotech / Pharma | +0.0007 | left out | left out | 78 | 6.5 | left out | 0.51 | 0.02 | no verdict |
| sector: Energy | -0.0144 | left out | left out | 78 | 6.5 | left out | 0.41 | -0.24 | no verdict |
| sector: General | +0.0861 | left out | left out | 78 | 6.5 | left out | 0.64 | 1.31 | no verdict |
| sector: Healthcare Services | -0.0963 | left out | left out | 78 | 6.5 | left out | 0.15 | -3.33 | no verdict |
| sector: Industrials / Materials | +0.0261 | left out | left out | 78 | 6.5 | left out | 0.64 | 1.32 | no verdict |
| sector: Real Estate / REITs | -0.0354 | left out | left out | 78 | 6.5 | left out | 0.51 | -0.62 | no verdict |
| sector: Retail / Consumer | +0.1062 | left out | left out | 78 | 6.5 | left out | 0.92 | 3.87 | no verdict |
| sector: Technology / Software | +0.0443 | left out | left out | 78 | 6.5 | left out | 0.74 | 1.41 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0079 | left out | left out | 78 | 6.5 | left out | 0.50 | -0.17 | no verdict |
| sector-neutral | +0.0230 | left out | left out | 78 | 6.5 | left out | 0.73 | 1.95 | no verdict |
| size-neutral | +0.0278 | left out | left out | 77 | 6.4 | left out | 0.74 | 2.45 | no verdict |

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

Not computed: no factor file.

