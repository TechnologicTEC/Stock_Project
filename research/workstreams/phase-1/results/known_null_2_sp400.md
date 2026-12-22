# P1-KNOWN-NULL-2 on sp400

Workstream phase-1. Inputs: random numbers. Lag rule: none: pure noise, one number a name, drawn before any return is read. Expected sign: 1. Reference: none: a check of the harness (registry phase-1.yaml, P1-KNOWN-NULL-2).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.

## Registered, and the S&P 400's clause

Registry entry P1-KNOWN-NULL-2 (phase-1.yaml, at commit 59f5d05): tier A, predicted sign +1, noise seed 26121233. It is registered as A HARNESS CHECK: a check of the tool, not a test of a signal, outside the FDR family and the count of tests.

**The S&P 400's clause (PROGRAM.md Section 6.4). On the predicted side: NO.** The headline mean rank IC at 21 trading days in this index is -0.0012; the feature's predicted sign is +1. For promotion PROGRAM.md Section 6.4 asks of the S&P 400 that the feature does not reverse: its headline mean IC is on the predicted side, judged by its sign; its bars are shown, and no verdict for promotion is taken from them.

The verdict at the registered tier is the S&P 500's alone: it is in the S&P 500's report, and none is given here. Promotion is that section's.

The FDR step's input is not given here: the FDR step's test is the entry's S&P 500 headline (PROGRAM.md Section 6.4): its input is in the S&P 500's report.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | -0.0012 | -0.24 | -0.24 | 101 | 101.0 | 1.98 | 0.50 | -0.08 | no |
| 63 trading days | -0.0017 | left out | left out | 97 | 32.3 | left out | 0.52 | -0.15 | no verdict |
| 126 trading days | -0.0011 | left out | left out | 90 | 15.0 | left out | 0.50 | -0.09 | no verdict |
| 252 trading days | -0.0096 | left out | left out | 78 | 6.5 | left out | 0.40 | -0.71 | no verdict |

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; on the 2021-24 history 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 26121233. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | -0.24 | 1.98 | 2.08 (2.03 to 2.16) | 81.70% | 6.15% | 4000 | no |
| 21 | by split: discovery | 0.31 | 1.99 | 2.05 (1.99 to 2.08) | 76.10% | 5.62% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | -0.94 | 2.04 | 2.30 (2.22 to 2.41) | 41.17% | 7.70% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | -0.78 | 1.98 | 2.21 (2.14 to 2.29) | 49.60% | 7.70% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (32 dates) | -0.20 | 2.04 | 2.03 (1.96 to 2.12) | 83.95% | 4.95% | 4000 | no |
| 126 | the fixed offset (15 dates) | -0.07 | 2.14 | 2.13 (2.07 to 2.18) | 94.73% | 4.85% | 4000 | no |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | -0.24 | 2.87 | 2.92 (2.86 to 3.00) | 82.17% | 0.58% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | Its first month | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-01 | 32 | -0.0015 | -0.20 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | -0.0019 | -0.27 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | -0.0018 | -0.25 | - | no verdict |
| 126 | 0 (fixed) | 2016-01 | 15 | -0.0006 | -0.07 | 2.14 | no |
| 126 | 1 | 2016-02 | 15 | -0.0087 | -0.76 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | -0.0001 | -0.01 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | +0.0025 | 0.20 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | +0.0017 | 0.16 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | -0.0015 | -0.14 | - | no verdict |
| 252 | 0 (fixed) | 2016-01 | 7 | -0.0144 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | -0.0173 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | -0.0174 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | +0.0000 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | -0.0073 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | -0.0066 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | -0.0002 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | -0.0056 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | -0.0007 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | -0.0046 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | -0.0234 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | -0.0169 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.01 | +0.02 | -0.05 | -0.04 | +0.09 | +0.10 | no |
| 63 | +0.04 | -0.07 | -0.02 | -0.24 | +0.30 | +0.25 | no |
| 126 | +0.13 | -0.30 | -0.02 | -0.33 | +0.52 | +0.39 | no |
| 252 | +0.32 | +0.08 | -0.15 | -1.08 | +0.84 | +0.52 | no |

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.09 | -0.05 | 101 | 101 |
| 63 | +0.30 | -0.08 | 97 | 97 |
| 126 | +0.52 | -0.33 | 90 | 90 |
| 252 | +0.84 | -1.54 | 78 | 78 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | -0.0012 |
| 63 | -0.0017 |
| 126 | -0.0011 |
| 252 | -0.0096 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.015. Cost drag at 20 basis points a side: 0.07% a year (at 10 basis points a side: 0.04% a year).

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0042 (t -0.78, Newey-West t -0.78, bar 1.98, 99 dates). In the predicted direction: no (the feature's predicted sign: positive). Its own noise bar, 2.21, is shown beside it: no verdict is taken from it.
Measured on 99 months and 30321 name-months (306 names a month on average); the headline on 101 months and 40396 name-months (400 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0058 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 29042 name-months (306 names a month on average); the headline on 97 months and 38787 name-months (400 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0067 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 26805 name-months (305 names a month on average); the headline on 90 months and 35976 name-months (400 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0202 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 22953 name-months (302 names a month on average); the headline on 78 months and 31157 name-months (399 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0019 | 0.31 | 0.31 | 70 | 70.0 | 1.99 | 0.56 | 0.13 | the predicted sign: yes |
| split: validation | -0.0080 | -0.94 | -0.94 | 31 | 31.0 | 2.04 | 0.39 | -0.58 | the predicted sign: no |
| block: 2016-2018 | +0.0062 | 0.89 | 0.89 | 36 | 36.0 | 2.03 | 0.56 | 0.51 | no verdict: no noise bar |
| block: 2019-2021 | -0.0057 | -0.58 | -0.58 | 36 | 36.0 | 2.03 | 0.53 | -0.34 | no verdict: no noise bar |
| block: 2022-2024 | -0.0047 | -0.56 | -0.56 | 29 | 29.0 | 2.05 | 0.41 | -0.36 | no verdict: no noise bar |
| market: down | -0.0163 | -2.19 | -2.19 | 42 | 42.0 | 2.02 | 0.36 | -1.17 | no verdict: no noise bar |
| market: up | +0.0096 | 1.55 | 1.55 | 59 | 59.0 | 2.00 | 0.61 | 0.70 | no verdict: no noise bar |
| sector: Banks / Financials | +0.0062 | 0.43 | 0.43 | 101 | 101.0 | 1.98 | 0.49 | 0.15 | no verdict: no noise bar |
| sector: Biotech / Pharma | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Energy | +0.0174 | 0.71 | 0.71 | 51 | 51.0 | 2.01 | 0.55 | 0.34 | no verdict: no noise bar |
| sector: General | +0.0148 | 0.41 | 0.41 | 46 | 46.0 | 2.01 | 0.50 | 0.21 | no verdict: no noise bar |
| sector: Healthcare Services | +0.0351 | 1.71 | 1.71 | 85 | 85.0 | 1.99 | 0.58 | 0.64 | no verdict: no noise bar |
| sector: Industrials / Materials | -0.0005 | -0.05 | -0.05 | 101 | 101.0 | 1.98 | 0.49 | -0.02 | no verdict: no noise bar |
| sector: Real Estate / REITs | -0.0252 | -1.42 | -1.42 | 101 | 101.0 | 1.98 | 0.39 | -0.49 | no verdict: no noise bar |
| sector: Retail / Consumer | -0.0267 | -1.87 | -1.87 | 101 | 101.0 | 1.98 | 0.42 | -0.65 | no verdict: no noise bar |
| sector: Technology / Software | +0.0057 | 0.32 | 0.32 | 101 | 101.0 | 1.98 | 0.52 | 0.11 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | -0.1684 | - | - | 1 | 0.0 | - | 0.00 | - | no verdict: no noise bar |
| sector-neutral | -0.0029 | -0.56 | -0.56 | 101 | 101.0 | 1.98 | 0.52 | -0.19 | no verdict: no noise bar |
| size-neutral | -0.0018 | -0.35 | -0.35 | 100 | 100.0 | 1.98 | 0.53 | -0.12 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 202; of the size-neutral: 1391.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0018 | left out | left out | 68 | 22.7 | left out | 0.59 | 0.15 | no verdict |
| split: validation | -0.0101 | left out | left out | 29 | 9.7 | left out | 0.34 | -1.10 | no verdict |
| block: 2016-2018 | +0.0091 | left out | left out | 36 | 12.0 | left out | 0.61 | 0.90 | no verdict |
| block: 2019-2021 | -0.0050 | left out | left out | 34 | 11.3 | left out | 0.59 | -0.36 | no verdict |
| block: 2022-2024 | -0.0122 | left out | left out | 27 | 9.0 | left out | 0.30 | -1.33 | no verdict |
| market: down | -0.0232 | left out | left out | 34 | 11.3 | left out | 0.35 | -1.90 | no verdict |
| market: up | +0.0099 | left out | left out | 63 | 21.0 | left out | 0.60 | 1.02 | no verdict |
| sector: Banks / Financials | +0.0079 | left out | left out | 97 | 32.3 | left out | 0.49 | 0.18 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.0304 | left out | left out | 49 | 16.3 | left out | 0.55 | 0.76 | no verdict |
| sector: General | +0.0633 | left out | left out | 41 | 13.7 | left out | 0.56 | 0.85 | no verdict |
| sector: Healthcare Services | +0.0636 | left out | left out | 83 | 27.7 | left out | 0.61 | 1.17 | no verdict |
| sector: Industrials / Materials | -0.0048 | left out | left out | 97 | 32.3 | left out | 0.47 | -0.22 | no verdict |
| sector: Real Estate / REITs | -0.0382 | left out | left out | 97 | 32.3 | left out | 0.43 | -0.77 | no verdict |
| sector: Retail / Consumer | -0.0375 | left out | left out | 97 | 32.3 | left out | 0.44 | -0.85 | no verdict |
| sector: Technology / Software | +0.0251 | left out | left out | 97 | 32.3 | left out | 0.57 | 0.51 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0301 | left out | left out | 1 | 0.0 | left out | 0.00 | - | no verdict |
| sector-neutral | -0.0034 | left out | left out | 97 | 32.3 | left out | 0.45 | -0.27 | no verdict |
| size-neutral | -0.0034 | left out | left out | 96 | 32.0 | left out | 0.47 | -0.26 | no verdict |

Names left out of the sector-neutral figure: 194; of the size-neutral: 1355.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0062 | left out | left out | 65 | 10.8 | left out | 0.63 | 0.51 | no verdict |
| split: validation | -0.0199 | left out | left out | 25 | 4.2 | left out | 0.16 | -2.46 | no verdict |
| block: 2016-2018 | +0.0194 | left out | left out | 36 | 6.0 | left out | 0.72 | 1.99 | no verdict |
| block: 2019-2021 | -0.0099 | left out | left out | 31 | 5.2 | left out | 0.52 | -0.78 | no verdict |
| block: 2022-2024 | -0.0213 | left out | left out | 23 | 3.8 | left out | 0.13 | -2.57 | no verdict |
| market: down | -0.0244 | left out | left out | 26 | 4.3 | left out | 0.27 | -2.03 | no verdict |
| market: up | +0.0084 | left out | left out | 64 | 10.7 | left out | 0.59 | 0.82 | no verdict |
| sector: Banks / Financials | +0.0021 | left out | left out | 90 | 15.0 | left out | 0.49 | 0.04 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.0359 | left out | left out | 45 | 7.5 | left out | 0.60 | 0.91 | no verdict |
| sector: General | +0.0752 | left out | left out | 32 | 5.3 | left out | 0.62 | 1.28 | no verdict |
| sector: Healthcare Services | +0.0951 | left out | left out | 78 | 13.0 | left out | 0.79 | 2.17 | no verdict |
| sector: Industrials / Materials | -0.0115 | left out | left out | 90 | 15.0 | left out | 0.41 | -0.47 | no verdict |
| sector: Real Estate / REITs | -0.0545 | left out | left out | 90 | 15.0 | left out | 0.42 | -1.13 | no verdict |
| sector: Retail / Consumer | -0.0394 | left out | left out | 90 | 15.0 | left out | 0.33 | -0.92 | no verdict |
| sector: Technology / Software | +0.0361 | left out | left out | 90 | 15.0 | left out | 0.58 | 0.71 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0707 | left out | left out | 1 | 0.0 | left out | 0.00 | - | no verdict |
| sector-neutral | -0.0056 | left out | left out | 90 | 15.0 | left out | 0.41 | -0.43 | no verdict |
| size-neutral | -0.0036 | left out | left out | 89 | 14.8 | left out | 0.47 | -0.28 | no verdict |

Names left out of the sector-neutral figure: 180; of the size-neutral: 1286.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0016 | left out | left out | 58 | 4.8 | left out | 0.53 | 0.11 | no verdict |
| split: validation | -0.0421 | left out | left out | 20 | 1.7 | left out | 0.00 | -9.48 | no verdict |
| block: 2016-2018 | +0.0217 | left out | left out | 36 | 3.0 | left out | 0.67 | 2.00 | no verdict |
| block: 2019-2021 | -0.0314 | left out | left out | 24 | 2.0 | left out | 0.29 | -2.33 | no verdict |
| block: 2022-2024 | -0.0432 | left out | left out | 18 | 1.5 | left out | 0.00 | -9.44 | no verdict |
| market: down | -0.0412 | left out | left out | 18 | 1.5 | left out | 0.22 | -4.13 | no verdict |
| market: up | -0.0001 | left out | left out | 60 | 5.0 | left out | 0.45 | -0.01 | no verdict |
| sector: Banks / Financials | -0.0110 | left out | left out | 78 | 6.5 | left out | 0.38 | -0.26 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.0552 | left out | left out | 43 | 3.6 | left out | 0.70 | 1.50 | no verdict |
| sector: General | +0.1523 | left out | left out | 22 | 1.8 | left out | 0.77 | 2.55 | no verdict |
| sector: Healthcare Services | +0.1026 | left out | left out | 66 | 5.5 | left out | 0.73 | 2.25 | no verdict |
| sector: Industrials / Materials | -0.0255 | left out | left out | 78 | 6.5 | left out | 0.38 | -1.00 | no verdict |
| sector: Real Estate / REITs | -0.1013 | left out | left out | 78 | 6.5 | left out | 0.23 | -2.64 | no verdict |
| sector: Retail / Consumer | -0.0447 | left out | left out | 78 | 6.5 | left out | 0.36 | -0.99 | no verdict |
| sector: Technology / Software | +0.0188 | left out | left out | 78 | 6.5 | left out | 0.59 | 0.38 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.3353 | left out | left out | 1 | 0.0 | left out | 1.00 | - | no verdict |
| sector-neutral | -0.0170 | left out | left out | 78 | 6.5 | left out | 0.33 | -1.18 | no verdict |
| size-neutral | -0.0168 | left out | left out | 77 | 6.4 | left out | 0.34 | -1.16 | no verdict |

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

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.110% a hold; CMA -0.077; HML +0.076; Mkt-RF +0.018; Mom -0.016; RMW -0.075; SMB +0.021. R squared 0.177, 101 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

