# P1-KNOWN-NULL on sp400

Workstream phase-1. Inputs: random numbers. Lag rule: none: pure noise, one number a name, drawn before any return is read. Expected sign: 1. Reference: none: a check of the harness (registry phase-1.yaml, P1-KNOWN-NULL).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.

## Registered, and the verdict at the registered tier

Registry entry P1-KNOWN-NULL (phase-1.yaml, at commit 509bd92): tier A, predicted sign +1, noise seed 26121231. It is registered as A HARNESS CHECK: a check of the tool, not a test of a signal, outside the FDR family and the count of tests.

**The verdict at the registered tier (Tier A, both bars at 5%): NOT SHOWN.** The headline rank ic at 21 trading days, on every month, held to both bars at 5%: t -0.27; Student's bar 1.98; noise bar 2.04, from 4000 sticky noise features.

This is the headline in this index. For promotion program.md section 6.4 asks of the s&p 400 that the feature does not reverse: its headline mean ic is on the predicted side, judged by its sign; its bars are shown, and no verdict for promotion is taken from them. On the predicted side: no. Clears both bars at 5%: no. Promotion is that section's.

The FDR step's input is not given here: the FDR step's test is the entry's S&P 500 headline (PROGRAM.md Section 6.4): its input is in the S&P 500's report.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | -0.0012 | -0.27 | -0.27 | 101 | 101.0 | 1.98 | 0.54 | -0.09 | no |
| 63 trading days | -0.0063 | left out | left out | 97 | 32.3 | left out | 0.43 | -0.52 | no verdict |
| 126 trading days | -0.0081 | left out | left out | 90 | 15.0 | left out | 0.41 | -0.76 | no verdict |
| 252 trading days | -0.0066 | left out | left out | 78 | 6.5 | left out | 0.38 | -0.77 | no verdict |

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact student's bar and above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate p1-g8; on the 2021-24 history 7.25% of sticky noise clears the student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 26121231. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | -0.27 | 1.98 | 2.04 (1.99 to 2.12) | 80.05% | 5.83% | 4000 | no |
| 21 | by split: discovery | -0.15 | 1.99 | 2.02 (1.97 to 2.08) | 88.20% | 5.35% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | -0.24 | 2.04 | 2.24 (2.19 to 2.30) | 82.62% | 7.15% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (32 dates) | -0.77 | 2.04 | 2.01 (1.94 to 2.08) | 45.10% | 4.62% | 4000 | no |
| 126 | the fixed offset (15 dates) | -0.67 | 2.14 | 2.17 (2.08 to 2.24) | 50.15% | 5.12% | 4000 | no |

The rows program.md section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental ic) are each judged by its sign; the row's student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate p1-g9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | -0.27 | 2.87 | 2.93 (2.89 to 2.99) | 79.55% | 0.64% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | Its first month | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-01 | 32 | -0.0060 | -0.77 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | -0.0038 | -0.48 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | -0.0094 | -1.36 | - | no verdict |
| 126 | 0 (fixed) | 2016-01 | 15 | -0.0076 | -0.67 | 2.14 | no |
| 126 | 1 | 2016-02 | 15 | -0.0093 | -0.91 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | -0.0092 | -0.97 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | -0.0052 | -0.56 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | -0.0043 | -0.49 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | -0.0133 | -1.43 | - | no verdict |
| 252 | 0 (fixed) | 2016-01 | 7 | +0.0022 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | -0.0016 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | -0.0193 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | -0.0047 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | +0.0012 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | -0.0006 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | -0.0068 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | -0.0163 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | -0.0097 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | -0.0115 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | -0.0072 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | -0.0083 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.02 | -0.02 | +0.09 | -0.00 | -0.04 | -0.02 | no |
| 63 | +0.08 | -0.15 | +0.30 | -0.01 | -0.22 | -0.31 | no |
| 126 | +0.18 | +0.01 | +0.55 | -0.09 | -0.65 | -0.83 | no |
| 252 | -0.37 | +0.54 | +1.08 | -0.06 | -1.20 | -0.83 | no |

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | -0.04 | - | 101 | 0 |
| 63 | -0.22 | - | 97 | 0 |
| 126 | -0.65 | - | 90 | 0 |
| 252 | -1.20 | - | 78 | 0 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | -0.0012 |
| 63 | -0.0063 |
| 126 | -0.0081 |
| 252 | -0.0066 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.015. Cost drag at 20 basis points a side: 0.07% a year (at 10 basis points a side: 0.04% a year).

## 7. Incremental value

21 trading days: no controls were given.
63 trading days: no controls were given.
126 trading days: no controls were given.
252 trading days: no controls were given.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0008 | -0.15 | -0.15 | 70 | 70.0 | 1.99 | 0.54 | -0.06 | the predicted sign: no |
| split: validation | -0.0022 | -0.24 | -0.24 | 31 | 31.0 | 2.04 | 0.55 | -0.15 | the predicted sign: no |
| block: 2016-2018 | +0.0047 | 0.58 | 0.58 | 36 | 36.0 | 2.03 | 0.64 | 0.34 | no verdict: no noise bar |
| block: 2019-2021 | -0.0050 | -0.84 | -0.84 | 36 | 36.0 | 2.03 | 0.47 | -0.48 | no verdict: no noise bar |
| block: 2022-2024 | -0.0038 | -0.39 | -0.39 | 29 | 29.0 | 2.05 | 0.52 | -0.25 | no verdict: no noise bar |
| market: down | -0.0009 | -0.13 | -0.13 | 42 | 42.0 | 2.02 | 0.60 | -0.07 | no verdict: no noise bar |
| market: up | -0.0014 | -0.25 | -0.25 | 59 | 59.0 | 2.00 | 0.51 | -0.11 | no verdict: no noise bar |
| sector: Banks / Financials | -0.0049 | -0.40 | -0.40 | 101 | 101.0 | 1.98 | 0.50 | -0.14 | no verdict: no noise bar |
| sector: Biotech / Pharma | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Energy | -0.0327 | -1.23 | -1.23 | 51 | 51.0 | 2.01 | 0.39 | -0.60 | no verdict: no noise bar |
| sector: General | +0.0170 | 0.53 | 0.53 | 46 | 46.0 | 2.01 | 0.50 | 0.27 | no verdict: no noise bar |
| sector: Healthcare Services | -0.0370 | -1.58 | -1.58 | 85 | 85.0 | 1.99 | 0.44 | -0.59 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0011 | 0.11 | 0.11 | 101 | 101.0 | 1.98 | 0.51 | 0.04 | no verdict: no noise bar |
| sector: Real Estate / REITs | +0.0159 | 0.88 | 0.88 | 101 | 101.0 | 1.98 | 0.53 | 0.30 | no verdict: no noise bar |
| sector: Retail / Consumer | -0.0042 | -0.33 | -0.33 | 101 | 101.0 | 1.98 | 0.48 | -0.11 | no verdict: no noise bar |
| sector: Technology / Software | -0.0024 | -0.15 | -0.15 | 101 | 101.0 | 1.98 | 0.49 | -0.05 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | +0.4677 | - | - | 1 | 0.0 | - | 1.00 | - | no verdict: no noise bar |
| sector-neutral | -0.0008 | -0.17 | -0.17 | 101 | 101.0 | 1.98 | 0.50 | -0.06 | no verdict: no noise bar |
| size-neutral | -0.0028 | -0.62 | -0.62 | 100 | 100.0 | 1.98 | 0.53 | -0.21 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 202; of the size-neutral: 1391.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0080 | left out | left out | 68 | 22.7 | left out | 0.43 | -0.66 | no verdict |
| split: validation | -0.0026 | left out | left out | 29 | 9.7 | left out | 0.45 | -0.20 | no verdict |
| block: 2016-2018 | -0.0004 | left out | left out | 36 | 12.0 | left out | 0.44 | -0.04 | no verdict |
| block: 2019-2021 | -0.0170 | left out | left out | 34 | 11.3 | left out | 0.38 | -1.48 | no verdict |
| block: 2022-2024 | -0.0008 | left out | left out | 27 | 9.0 | left out | 0.48 | -0.06 | no verdict |
| market: down | -0.0151 | left out | left out | 34 | 11.3 | left out | 0.47 | -1.26 | no verdict |
| market: up | -0.0016 | left out | left out | 63 | 21.0 | left out | 0.41 | -0.13 | no verdict |
| sector: Banks / Financials | -0.0134 | left out | left out | 97 | 32.3 | left out | 0.48 | -0.39 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.0829 | left out | left out | 49 | 16.3 | left out | 0.29 | -1.63 | no verdict |
| sector: General | +0.0289 | left out | left out | 41 | 13.7 | left out | 0.44 | 0.50 | no verdict |
| sector: Healthcare Services | -0.0425 | left out | left out | 83 | 27.7 | left out | 0.42 | -0.72 | no verdict |
| sector: Industrials / Materials | -0.0006 | left out | left out | 97 | 32.3 | left out | 0.46 | -0.02 | no verdict |
| sector: Real Estate / REITs | +0.0214 | left out | left out | 97 | 32.3 | left out | 0.55 | 0.38 | no verdict |
| sector: Retail / Consumer | -0.0210 | left out | left out | 97 | 32.3 | left out | 0.43 | -0.59 | no verdict |
| sector: Technology / Software | -0.0083 | left out | left out | 97 | 32.3 | left out | 0.46 | -0.19 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.3429 | left out | left out | 1 | 0.0 | left out | 1.00 | - | no verdict |
| sector-neutral | -0.0081 | left out | left out | 97 | 32.3 | left out | 0.49 | -0.69 | no verdict |
| size-neutral | -0.0063 | left out | left out | 96 | 32.0 | left out | 0.44 | -0.51 | no verdict |

Names left out of the sector-neutral figure: 194; of the size-neutral: 1355.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0094 | left out | left out | 65 | 10.8 | left out | 0.40 | -0.91 | no verdict |
| split: validation | -0.0045 | left out | left out | 25 | 4.2 | left out | 0.44 | -0.39 | no verdict |
| block: 2016-2018 | -0.0013 | left out | left out | 36 | 6.0 | left out | 0.44 | -0.13 | no verdict |
| block: 2019-2021 | -0.0199 | left out | left out | 31 | 5.2 | left out | 0.32 | -2.00 | no verdict |
| block: 2022-2024 | -0.0027 | left out | left out | 23 | 3.8 | left out | 0.48 | -0.23 | no verdict |
| market: down | -0.0069 | left out | left out | 26 | 4.3 | left out | 0.38 | -0.63 | no verdict |
| market: up | -0.0085 | left out | left out | 64 | 10.7 | left out | 0.42 | -0.80 | no verdict |
| sector: Banks / Financials | -0.0124 | left out | left out | 90 | 15.0 | left out | 0.47 | -0.40 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.1572 | left out | left out | 45 | 7.5 | left out | 0.18 | -3.09 | no verdict |
| sector: General | -0.0534 | left out | left out | 32 | 5.3 | left out | 0.41 | -1.00 | no verdict |
| sector: Healthcare Services | -0.0660 | left out | left out | 78 | 13.0 | left out | 0.42 | -1.10 | no verdict |
| sector: Industrials / Materials | +0.0089 | left out | left out | 90 | 15.0 | left out | 0.53 | 0.31 | no verdict |
| sector: Real Estate / REITs | +0.0194 | left out | left out | 90 | 15.0 | left out | 0.57 | 0.37 | no verdict |
| sector: Retail / Consumer | -0.0131 | left out | left out | 90 | 15.0 | left out | 0.48 | -0.38 | no verdict |
| sector: Technology / Software | -0.0157 | left out | left out | 90 | 15.0 | left out | 0.50 | -0.41 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.4496 | left out | left out | 1 | 0.0 | left out | 1.00 | - | no verdict |
| sector-neutral | -0.0123 | left out | left out | 90 | 15.0 | left out | 0.40 | -1.17 | no verdict |
| size-neutral | -0.0083 | left out | left out | 89 | 14.8 | left out | 0.45 | -0.72 | no verdict |

Names left out of the sector-neutral figure: 180; of the size-neutral: 1286.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0051 | left out | left out | 58 | 4.8 | left out | 0.41 | -0.57 | no verdict |
| split: validation | -0.0111 | left out | left out | 20 | 1.7 | left out | 0.30 | -1.44 | no verdict |
| block: 2016-2018 | -0.0075 | left out | left out | 36 | 3.0 | left out | 0.33 | -0.92 | no verdict |
| block: 2019-2021 | -0.0033 | left out | left out | 24 | 2.0 | left out | 0.50 | -0.33 | no verdict |
| block: 2022-2024 | -0.0094 | left out | left out | 18 | 1.5 | left out | 0.33 | -1.18 | no verdict |
| market: down | -0.0047 | left out | left out | 18 | 1.5 | left out | 0.44 | -0.68 | no verdict |
| market: up | -0.0072 | left out | left out | 60 | 5.0 | left out | 0.37 | -0.79 | no verdict |
| sector: Banks / Financials | -0.0160 | left out | left out | 78 | 6.5 | left out | 0.44 | -0.56 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.1927 | left out | left out | 43 | 3.6 | left out | 0.14 | -4.32 | no verdict |
| sector: General | -0.1392 | left out | left out | 22 | 1.8 | left out | 0.09 | -4.91 | no verdict |
| sector: Healthcare Services | -0.1222 | left out | left out | 66 | 5.5 | left out | 0.36 | -2.14 | no verdict |
| sector: Industrials / Materials | +0.0428 | left out | left out | 78 | 6.5 | left out | 0.69 | 1.94 | no verdict |
| sector: Real Estate / REITs | +0.0129 | left out | left out | 78 | 6.5 | left out | 0.54 | 0.25 | no verdict |
| sector: Retail / Consumer | -0.0034 | left out | left out | 78 | 6.5 | left out | 0.55 | -0.12 | no verdict |
| sector: Technology / Software | -0.0165 | left out | left out | 78 | 6.5 | left out | 0.53 | -0.37 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.5278 | left out | left out | 1 | 0.0 | left out | 1.00 | - | no verdict |
| sector-neutral | -0.0096 | left out | left out | 78 | 6.5 | left out | 0.31 | -1.01 | no verdict |
| size-neutral | -0.0048 | left out | left out | 77 | 6.4 | left out | 0.39 | -0.48 | no verdict |

Names left out of the sector-neutral figure: 156; of the size-neutral: 1167.

## 9. Coverage

All: 40400 of 40400 name-months have a value (100.0%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6002 | 6002 | 100.0 |
| Biotech / Pharma | 1318 | 1318 | 100.0 |
| Energy | 1798 | 1798 | 100.0 |
| General | 1883 | 1883 | 100.0 |
| Healthcare Services | 2288 | 2288 | 100.0 |
| Industrials / Materials | 9806 | 9806 | 100.0 |
| Real Estate / REITs | 3693 | 3693 | 100.0 |
| Retail / Consumer | 6012 | 6012 | 100.0 |
| Technology / Software | 4630 | 4630 | 100.0 |
| Telecom / Media | 1093 | 1093 | 100.0 |
| Utilities | 1675 | 1675 | 100.0 |

Lowest months: 2016-01-04: 100.0%; 2016-02-01: 100.0%; 2016-03-01: 100.0%.

## 10. Known factors

Not computed: no factor file.

