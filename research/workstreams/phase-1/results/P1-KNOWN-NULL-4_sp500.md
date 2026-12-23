# P1-KNOWN-NULL-4 on sp500

Workstream phase-1. Inputs: the month's names. Lag rule: none: it reads the month's names and nothing dated. Expected sign: 1. Reference: none: noise, a check of the harness (registry phase-1.yaml).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit 24e8dc3529ab6ca24a611d58a3c3f093e6a3518e, the working copy clean (checked before the run); engine tree a438fc0a9aac, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp500.parquet, SHA-256 ce1b48fe9a4d7c7bc93e998e4996bdfa8938cb9227f1fa1b97a30e949a549e49; the run is on 50953 member months in 101 months.

## Registered, and the verdict at the registered tier

Registry entry P1-KNOWN-NULL-4 (phase-1.yaml, at commit 24e8dc3): tier A, predicted sign +1, noise seed 222121801. It is registered as A HARNESS CHECK: a check of the tool, not a test of a signal, outside the FDR family and the count of tests.

**The verdict at the registered tier (Tier A, both bars at 5%): NOT SHOWN.** The headline rank IC at 21 trading days, on every month, held to both bars at 5%: t -0.79; Student's bar 1.98; noise bar 2.27, from 4000 sticky noise features.

The headline is judged in the S&P 500 (PROGRAM.md Section 6.4): this is the figure the tier's bar is asked of. Promotion is that section's: this verdict is one of the things it asks.

The FDR step's input (no verdict is taken from it): p = 0.4949, the larger of the Student's p (0.4288) and the share of the 20000 noise features at or beyond its |t| (0.4949). PROGRAM.md Section 6.4. This entry is a harness check: it is outside the FDR family, and its p goes to no FDR step.

Run 1 of P1-KNOWN-NULL-4 in the sp500.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | -0.0035 | -0.79 | -0.79 | 101 | 101.0 | 1.98 | 2.27 | 0.46 | -0.27 | no |
| 63 trading days | -0.0010 | left out | left out | 97 | 32.3 | left out | left out | 0.49 | -0.07 | no verdict |
| 126 trading days | -0.0011 | left out | left out | 90 | 15.0 | left out | left out | 0.48 | -0.07 | no verdict |
| 252 trading days | -0.0027 | left out | left out | 78 | 6.5 | left out | left out | 0.50 | -0.18 | no verdict |

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC -0.0043 at 21 trading days, t -0.97, 101 dates. The price-only door refused 6 name(s): ACE: no price file; DISCK: no price file; FOX: no price file; GOOG: no price file; NWS: no price file; UA: no price file.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 222121801. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | -0.79 | 1.98 | 2.27 (2.22 to 2.34) | 48.60% | 8.90% | 4000 | no |
| 21 | by split: discovery | -0.61 | 1.99 | 2.26 (2.17 to 2.31) | 59.45% | 8.03% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | -0.51 | 2.04 | 2.18 (2.13 to 2.24) | 65.18% | 6.73% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | -1.03 | 1.98 | 2.41 (2.36 to 2.52) | 40.60% | 11.00% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (32 dates) | 0.44 | 2.04 | 2.26 (2.20 to 2.33) | 69.95% | 7.70% | 4000 | no |
| 126 | the fixed offset (15 dates) | -0.03 | 2.14 | 2.22 (2.14 to 2.29) | 98.02% | 5.65% | 4000 | no |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | -0.79 | 2.87 | 3.29 (3.23 to 3.39) | 49.48% | 1.40% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | Its first month | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-01 | 32 | +0.0037 | 0.44 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | -0.0039 | -0.47 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | -0.0028 | -0.32 | - | no verdict |
| 126 | 0 (fixed) | 2016-01 | 15 | -0.0004 | -0.03 | 2.14 | no |
| 126 | 1 | 2016-02 | 15 | +0.0004 | 0.03 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | -0.0045 | -0.33 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | +0.0025 | 0.19 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | -0.0039 | -0.34 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | -0.0004 | -0.03 | - | no verdict |
| 252 | 0 (fixed) | 2016-01 | 7 | -0.0106 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | -0.0087 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | -0.0003 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | +0.0092 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | -0.0055 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | -0.0004 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | +0.0017 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | +0.0008 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | +0.0028 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | +0.0003 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | -0.0168 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | -0.0049 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.04 | +0.08 | -0.14 | +0.09 | +0.00 | +0.04 | no |
| 63 | -0.12 | +0.23 | -0.35 | +0.23 | +0.01 | +0.12 | no |
| 126 | -0.11 | +0.49 | -0.75 | +0.41 | -0.03 | +0.09 | no |
| 252 | +0.03 | +0.98 | -1.77 | +1.05 | -0.29 | -0.31 | no |

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.00 | -0.09 | 101 | 101 |
| 63 | +0.01 | -0.37 | 97 | 97 |
| 126 | -0.03 | -0.85 | 90 | 90 |
| 252 | -0.29 | -2.72 | 78 | 78 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | -0.0035 |
| 63 | -0.0010 |
| 126 | -0.0011 |
| 252 | -0.0027 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.005. Cost drag at 10 basis points a side: 0.01% a year.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0048 (t -1.03, Newey-West t -1.03, bar 1.98, 99 dates). In the predicted direction: no (the feature's predicted sign: positive). Its own noise bar, 2.41, is shown beside it: no verdict is taken from it.
Measured on 99 months and 36230 name-months (366 names a month on average); the headline on 101 months and 50493 name-months (500 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0058 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 34694 name-months (365 names a month on average); the headline on 97 months and 48483 name-months (500 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0080 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 32000 name-months (364 names a month on average); the headline on 90 months and 44973 name-months (500 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0143 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 27462 name-months (361 names a month on average); the headline on 78 months and 38960 name-months (499 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0033 | -0.61 | -0.61 | 70 | 70.0 | 1.99 | 0.44 | -0.25 | the predicted sign: no |
| split: validation | -0.0040 | -0.51 | -0.51 | 31 | 31.0 | 2.04 | 0.48 | -0.32 | the predicted sign: no |
| block: 2016-2018 | -0.0050 | -0.71 | -0.71 | 36 | 36.0 | 2.03 | 0.47 | -0.41 | no verdict: no noise bar |
| block: 2019-2021 | -0.0030 | -0.37 | -0.37 | 36 | 36.0 | 2.03 | 0.42 | -0.22 | no verdict: no noise bar |
| block: 2022-2024 | -0.0024 | -0.29 | -0.29 | 29 | 29.0 | 2.05 | 0.48 | -0.19 | no verdict: no noise bar |
| market: down | -0.0191 | -2.68 | -2.68 | 36 | 36.0 | 2.03 | 0.36 | -1.55 | no verdict: no noise bar |
| market: up | +0.0051 | 0.93 | 0.93 | 65 | 65.0 | 2.00 | 0.51 | 0.40 | no verdict: no noise bar |
| sector: Banks / Financials | +0.0021 | 0.20 | 0.20 | 101 | 101.0 | 1.98 | 0.49 | 0.07 | no verdict: no noise bar |
| sector: Biotech / Pharma | +0.0098 | 0.45 | 0.45 | 101 | 101.0 | 1.98 | 0.52 | 0.16 | no verdict: no noise bar |
| sector: Energy | +0.0429 | 1.60 | 1.60 | 101 | 101.0 | 1.98 | 0.51 | 0.55 | no verdict: no noise bar |
| sector: General | -0.0058 | -0.31 | -0.31 | 101 | 101.0 | 1.98 | 0.50 | -0.11 | no verdict: no noise bar |
| sector: Healthcare Services | +0.0007 | 0.04 | 0.04 | 101 | 101.0 | 1.98 | 0.50 | 0.01 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0057 | 0.69 | 0.69 | 101 | 101.0 | 1.98 | 0.58 | 0.24 | no verdict: no noise bar |
| sector: Real Estate / REITs | +0.0008 | 0.05 | 0.05 | 101 | 101.0 | 1.98 | 0.46 | 0.02 | no verdict: no noise bar |
| sector: Retail / Consumer | -0.0095 | -0.92 | -0.92 | 101 | 101.0 | 1.98 | 0.48 | -0.32 | no verdict: no noise bar |
| sector: Technology / Software | -0.0017 | -0.14 | -0.14 | 101 | 101.0 | 1.98 | 0.53 | -0.05 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | -0.0001 | -0.01 | -0.01 | 101 | 101.0 | 1.98 | 0.50 | -0.00 | no verdict: no noise bar |
| sector-neutral | +0.0027 | 0.63 | 0.63 | 101 | 101.0 | 1.98 | 0.49 | 0.22 | no verdict: no noise bar |
| size-neutral | -0.0014 | -0.31 | -0.31 | 100 | 100.0 | 1.98 | 0.47 | -0.11 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 70; of the size-neutral: 1454.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0025 | left out | left out | 68 | 22.7 | left out | 0.46 | -0.18 | no verdict |
| split: validation | +0.0023 | left out | left out | 29 | 9.7 | left out | 0.59 | 0.16 | no verdict |
| block: 2016-2018 | -0.0023 | left out | left out | 36 | 12.0 | left out | 0.42 | -0.28 | no verdict |
| block: 2019-2021 | -0.0019 | left out | left out | 34 | 11.3 | left out | 0.50 | -0.11 | no verdict |
| block: 2022-2024 | +0.0018 | left out | left out | 27 | 9.0 | left out | 0.59 | 0.12 | no verdict |
| market: down | -0.0225 | left out | left out | 28 | 9.3 | left out | 0.32 | -1.38 | no verdict |
| market: up | +0.0077 | left out | left out | 69 | 23.0 | left out | 0.57 | 0.65 | no verdict |
| sector: Banks / Financials | -0.0011 | left out | left out | 97 | 32.3 | left out | 0.51 | -0.04 | no verdict |
| sector: Biotech / Pharma | +0.0332 | left out | left out | 97 | 32.3 | left out | 0.59 | 0.61 | no verdict |
| sector: Energy | +0.0883 | left out | left out | 97 | 32.3 | left out | 0.59 | 1.15 | no verdict |
| sector: General | -0.0063 | left out | left out | 97 | 32.3 | left out | 0.45 | -0.11 | no verdict |
| sector: Healthcare Services | +0.0035 | left out | left out | 97 | 32.3 | left out | 0.53 | 0.07 | no verdict |
| sector: Industrials / Materials | +0.0176 | left out | left out | 97 | 32.3 | left out | 0.56 | 0.62 | no verdict |
| sector: Real Estate / REITs | +0.0027 | left out | left out | 97 | 32.3 | left out | 0.46 | 0.06 | no verdict |
| sector: Retail / Consumer | -0.0020 | left out | left out | 97 | 32.3 | left out | 0.46 | -0.06 | no verdict |
| sector: Technology / Software | -0.0082 | left out | left out | 97 | 32.3 | left out | 0.44 | -0.25 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0195 | left out | left out | 97 | 32.3 | left out | 0.47 | -0.40 | no verdict |
| sector-neutral | +0.0090 | left out | left out | 97 | 32.3 | left out | 0.65 | 0.68 | no verdict |
| size-neutral | -0.0013 | left out | left out | 96 | 32.0 | left out | 0.53 | -0.10 | no verdict |

Names left out of the sector-neutral figure: 68; of the size-neutral: 1423.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0048 | left out | left out | 65 | 10.8 | left out | 0.46 | -0.33 | no verdict |
| split: validation | +0.0085 | left out | left out | 25 | 4.2 | left out | 0.52 | 0.56 | no verdict |
| block: 2016-2018 | +0.0015 | left out | left out | 36 | 6.0 | left out | 0.47 | 0.26 | no verdict |
| block: 2019-2021 | -0.0122 | left out | left out | 31 | 5.2 | left out | 0.42 | -0.60 | no verdict |
| block: 2022-2024 | +0.0098 | left out | left out | 23 | 3.8 | left out | 0.57 | 0.63 | no verdict |
| market: down | -0.0384 | left out | left out | 19 | 3.2 | left out | 0.32 | -2.31 | no verdict |
| market: up | +0.0089 | left out | left out | 71 | 11.8 | left out | 0.52 | 0.69 | no verdict |
| sector: Banks / Financials | +0.0030 | left out | left out | 90 | 15.0 | left out | 0.57 | 0.12 | no verdict |
| sector: Biotech / Pharma | +0.0556 | left out | left out | 90 | 15.0 | left out | 0.63 | 1.02 | no verdict |
| sector: Energy | +0.0945 | left out | left out | 90 | 15.0 | left out | 0.63 | 1.24 | no verdict |
| sector: General | +0.0006 | left out | left out | 90 | 15.0 | left out | 0.47 | 0.01 | no verdict |
| sector: Healthcare Services | -0.0035 | left out | left out | 90 | 15.0 | left out | 0.49 | -0.07 | no verdict |
| sector: Industrials / Materials | +0.0181 | left out | left out | 90 | 15.0 | left out | 0.50 | 0.68 | no verdict |
| sector: Real Estate / REITs | -0.0152 | left out | left out | 90 | 15.0 | left out | 0.40 | -0.35 | no verdict |
| sector: Retail / Consumer | -0.0044 | left out | left out | 90 | 15.0 | left out | 0.47 | -0.11 | no verdict |
| sector: Technology / Software | -0.0161 | left out | left out | 90 | 15.0 | left out | 0.47 | -0.52 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0081 | left out | left out | 90 | 15.0 | left out | 0.51 | -0.16 | no verdict |
| sector-neutral | +0.0100 | left out | left out | 90 | 15.0 | left out | 0.63 | 0.75 | no verdict |
| size-neutral | -0.0010 | left out | left out | 89 | 14.8 | left out | 0.51 | -0.07 | no verdict |

Names left out of the sector-neutral figure: 65; of the size-neutral: 1371.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0112 | left out | left out | 58 | 4.8 | left out | 0.47 | -0.74 | no verdict |
| split: validation | +0.0220 | left out | left out | 20 | 1.7 | left out | 0.60 | 1.85 | no verdict |
| block: 2016-2018 | -0.0010 | left out | left out | 36 | 3.0 | left out | 0.53 | -0.16 | no verdict |
| block: 2019-2021 | -0.0275 | left out | left out | 24 | 2.0 | left out | 0.33 | -1.27 | no verdict |
| block: 2022-2024 | +0.0269 | left out | left out | 18 | 1.5 | left out | 0.67 | 2.30 | no verdict |
| market: down | -0.0428 | left out | left out | 13 | 1.1 | left out | 0.15 | -3.37 | no verdict |
| market: up | +0.0053 | left out | left out | 65 | 5.4 | left out | 0.57 | 0.37 | no verdict |
| sector: Banks / Financials | +0.0034 | left out | left out | 78 | 6.5 | left out | 0.49 | 0.14 | no verdict |
| sector: Biotech / Pharma | +0.0901 | left out | left out | 78 | 6.5 | left out | 0.71 | 1.77 | no verdict |
| sector: Energy | +0.1167 | left out | left out | 78 | 6.5 | left out | 0.59 | 1.65 | no verdict |
| sector: General | -0.0269 | left out | left out | 78 | 6.5 | left out | 0.42 | -0.58 | no verdict |
| sector: Healthcare Services | -0.0185 | left out | left out | 78 | 6.5 | left out | 0.42 | -0.43 | no verdict |
| sector: Industrials / Materials | +0.0248 | left out | left out | 78 | 6.5 | left out | 0.54 | 0.84 | no verdict |
| sector: Real Estate / REITs | -0.0308 | left out | left out | 78 | 6.5 | left out | 0.38 | -0.74 | no verdict |
| sector: Retail / Consumer | -0.0009 | left out | left out | 78 | 6.5 | left out | 0.47 | -0.03 | no verdict |
| sector: Technology / Software | -0.0292 | left out | left out | 78 | 6.5 | left out | 0.41 | -0.97 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0336 | left out | left out | 78 | 6.5 | left out | 0.45 | -0.91 | no verdict |
| sector-neutral | +0.0121 | left out | left out | 78 | 6.5 | left out | 0.63 | 0.87 | no verdict |
| size-neutral | -0.0044 | left out | left out | 77 | 6.4 | left out | 0.48 | -0.28 | no verdict |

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

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 0.

Names the price door refused: 6 (no price file: 6; any other reason: 0). ACE: no price file. DISCK: no price file. FOX: no price file. GOOG: no price file. NWS: no price file. UA: no price file.

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha -0.029% a hold; CMA +0.035; HML +0.016; Mkt-RF +0.027; Mom -0.025; RMW +0.002; SMB +0.003. R squared 0.130, 101 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

