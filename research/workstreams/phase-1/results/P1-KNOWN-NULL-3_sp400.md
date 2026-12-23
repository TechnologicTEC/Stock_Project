# P1-KNOWN-NULL-3 on sp400

Workstream phase-1. Inputs: random numbers. Lag rule: none: pure noise, one number a name, drawn before any return is read. Expected sign: 1. Reference: none: a check of the harness (registry phase-1.yaml, P1-KNOWN-NULL-3).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit 5efce093767d917449a91d9844c8d1878b7a547b, the working copy clean (checked before the run); engine tree 0a0be4787d8b, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.

## Registered, and the S&P 400's clause

Registry entry P1-KNOWN-NULL-3 (phase-1.yaml, at commit 5efce09): tier A, predicted sign +1, noise seed 214121501. It is registered as A HARNESS CHECK: a check of the tool, not a test of a signal, outside the FDR family and the count of tests.

**The S&P 400's clause (PROGRAM.md Section 6.4). On the predicted side: YES.** The headline mean rank IC at 21 trading days in this index is +0.0043; the feature's predicted sign is +1. For promotion PROGRAM.md Section 6.4 asks of the S&P 400 that the feature does not reverse: its headline mean IC is on the predicted side, judged by its sign; its bars are shown, and no verdict for promotion is taken from them.

The verdict at the registered tier is the S&P 500's alone: it is in the S&P 500's report, and none is given here. Promotion is that section's.

The FDR step's input is not given here: the FDR step's test is the entry's S&P 500 headline (PROGRAM.md Section 6.4): its input is in the S&P 500's report.

Run 1 of P1-KNOWN-NULL-3 in the sp400.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0043 | 0.86 | 0.86 | 101 | 101.0 | 1.98 | 2.08 | 0.51 | 0.30 | no verdict |
| 63 trading days | +0.0052 | left out | left out | 97 | 32.3 | left out | left out | 0.53 | 0.34 | no verdict |
| 126 trading days | +0.0045 | left out | left out | 90 | 15.0 | left out | left out | 0.51 | 0.40 | no verdict |
| 252 trading days | +0.0071 | left out | left out | 78 | 6.5 | left out | left out | 0.56 | 0.71 | no verdict |

In the S&P 400's report this table gives no verdict: the verdict at the registered tier is the S&P 500's alone (PROGRAM.md Section 6.4), and the S&P 400's clause is above.

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0038 at 21 trading days, t 0.77, 101 dates.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 214121501. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.86 | 1.98 | 2.08 (2.04 to 2.13) | 40.98% | 6.55% | 4000 | no |
| 21 | by split: discovery | 0.79 | 1.99 | 2.02 (1.99 to 2.07) | 44.12% | 5.53% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 0.32 | 2.04 | 2.20 (2.14 to 2.26) | 77.55% | 6.85% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 0.06 | 1.98 | 2.24 (2.16 to 2.35) | 95.60% | 7.78% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (32 dates) | 0.52 | 2.04 | 2.02 (1.96 to 2.10) | 61.48% | 4.88% | 4000 | no |
| 126 | the fixed offset (15 dates) | 0.91 | 2.14 | 2.11 (2.05 to 2.18) | 36.90% | 4.70% | 4000 | no |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.86 | 2.87 | 2.94 (2.88 to 3.01) | 41.80% | 0.61% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | Its first month | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-01 | 32 | +0.0053 | 0.52 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | +0.0059 | 0.64 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | +0.0044 | 0.49 | - | no verdict |
| 126 | 0 (fixed) | 2016-01 | 15 | +0.0093 | 0.91 | 2.14 | no |
| 126 | 1 | 2016-02 | 15 | +0.0067 | 0.63 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | +0.0112 | 0.91 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | +0.0026 | 0.26 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | +0.0001 | 0.02 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | -0.0032 | -0.35 | - | no verdict |
| 252 | 0 (fixed) | 2016-01 | 7 | +0.0250 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | +0.0173 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | +0.0107 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | -0.0022 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | +0.0010 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | -0.0030 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | +0.0026 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | +0.0042 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | +0.0082 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | +0.0017 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | +0.0024 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | +0.0170 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.10 | +0.04 | -0.12 | -0.02 | +0.20 | +0.30 | no |
| 63 | -0.22 | -0.01 | -0.24 | -0.02 | +0.48 | +0.70 | no |
| 126 | -0.22 | +0.04 | -0.72 | -0.26 | +1.15 | +1.38 | no |
| 252 | -0.67 | +0.03 | -1.44 | -0.38 | +2.45 | +3.12 | no |

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.20 | +0.06 | 101 | 101 |
| 63 | +0.48 | +0.10 | 97 | 97 |
| 126 | +1.15 | +0.30 | 90 | 90 |
| 252 | +2.45 | +0.07 | 78 | 78 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0043 |
| 63 | +0.0052 |
| 126 | +0.0045 |
| 252 | +0.0071 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.014. Cost drag at 20 basis points a side: 0.07% a year (at 10 basis points a side: 0.03% a year).

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0003 (t 0.06, Newey-West t 0.06, bar 1.98, 99 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.24, is shown beside it: no verdict is taken from it.
Measured on 99 months and 30321 name-months (306 names a month on average); the headline on 101 months and 40396 name-months (400 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0009 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 29042 name-months (306 names a month on average); the headline on 97 months and 38787 name-months (400 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0017 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 26805 name-months (305 names a month on average); the headline on 90 months and 35976 name-months (400 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0025 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 22953 name-months (302 names a month on average); the headline on 78 months and 31157 name-months (399 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0052 | 0.79 | 0.79 | 70 | 70.0 | 1.99 | 0.50 | 0.33 | the predicted sign: yes |
| split: validation | +0.0021 | 0.32 | 0.32 | 31 | 31.0 | 2.04 | 0.55 | 0.20 | the predicted sign: yes |
| block: 2016-2018 | +0.0116 | 1.13 | 1.13 | 36 | 36.0 | 2.03 | 0.58 | 0.65 | no verdict: no noise bar |
| block: 2019-2021 | -0.0013 | -0.17 | -0.17 | 36 | 36.0 | 2.03 | 0.42 | -0.10 | no verdict: no noise bar |
| block: 2022-2024 | +0.0022 | 0.31 | 0.31 | 29 | 29.0 | 2.05 | 0.55 | 0.20 | no verdict: no noise bar |
| market: down | +0.0125 | 1.62 | 1.62 | 42 | 42.0 | 2.02 | 0.52 | 0.87 | no verdict: no noise bar |
| market: up | -0.0016 | -0.24 | -0.24 | 59 | 59.0 | 2.00 | 0.51 | -0.11 | no verdict: no noise bar |
| sector: Banks / Financials | +0.0257 | 1.87 | 1.87 | 101 | 101.0 | 1.98 | 0.59 | 0.64 | no verdict: no noise bar |
| sector: Biotech / Pharma | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Energy | +0.0311 | 1.06 | 1.06 | 51 | 51.0 | 2.01 | 0.65 | 0.52 | no verdict: no noise bar |
| sector: General | +0.0476 | 1.39 | 1.39 | 46 | 46.0 | 2.01 | 0.63 | 0.71 | no verdict: no noise bar |
| sector: Healthcare Services | -0.0092 | -0.47 | -0.47 | 85 | 85.0 | 1.99 | 0.47 | -0.18 | no verdict: no noise bar |
| sector: Industrials / Materials | -0.0070 | -0.67 | -0.67 | 101 | 101.0 | 1.98 | 0.48 | -0.23 | no verdict: no noise bar |
| sector: Real Estate / REITs | -0.0144 | -0.84 | -0.84 | 101 | 101.0 | 1.98 | 0.43 | -0.29 | no verdict: no noise bar |
| sector: Retail / Consumer | -0.0082 | -0.68 | -0.68 | 101 | 101.0 | 1.98 | 0.49 | -0.23 | no verdict: no noise bar |
| sector: Technology / Software | +0.0023 | 0.14 | 0.14 | 101 | 101.0 | 1.98 | 0.51 | 0.05 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | +0.1985 | - | - | 1 | 0.0 | - | 1.00 | - | no verdict: no noise bar |
| sector-neutral | +0.0019 | 0.36 | 0.36 | 101 | 101.0 | 1.98 | 0.52 | 0.12 | no verdict: no noise bar |
| size-neutral | +0.0009 | 0.18 | 0.18 | 100 | 100.0 | 1.98 | 0.48 | 0.06 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 202; of the size-neutral: 1391.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0072 | left out | left out | 68 | 22.7 | left out | 0.53 | 0.41 | no verdict |
| split: validation | +0.0007 | left out | left out | 29 | 9.7 | left out | 0.52 | 0.08 | no verdict |
| block: 2016-2018 | +0.0147 | left out | left out | 36 | 12.0 | left out | 0.56 | 0.76 | no verdict |
| block: 2019-2021 | -0.0004 | left out | left out | 34 | 11.3 | left out | 0.53 | -0.03 | no verdict |
| block: 2022-2024 | -0.0003 | left out | left out | 27 | 9.0 | left out | 0.48 | -0.04 | no verdict |
| market: down | +0.0079 | left out | left out | 34 | 11.3 | left out | 0.56 | 0.53 | no verdict |
| market: up | +0.0038 | left out | left out | 63 | 21.0 | left out | 0.51 | 0.24 | no verdict |
| sector: Banks / Financials | +0.0289 | left out | left out | 97 | 32.3 | left out | 0.57 | 0.75 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.0747 | left out | left out | 49 | 16.3 | left out | 0.67 | 1.25 | no verdict |
| sector: General | +0.0621 | left out | left out | 41 | 13.7 | left out | 0.68 | 1.20 | no verdict |
| sector: Healthcare Services | -0.0115 | left out | left out | 83 | 27.7 | left out | 0.47 | -0.24 | no verdict |
| sector: Industrials / Materials | -0.0089 | left out | left out | 97 | 32.3 | left out | 0.47 | -0.28 | no verdict |
| sector: Real Estate / REITs | +0.0003 | left out | left out | 97 | 32.3 | left out | 0.54 | 0.01 | no verdict |
| sector: Retail / Consumer | -0.0148 | left out | left out | 97 | 32.3 | left out | 0.49 | -0.45 | no verdict |
| sector: Technology / Software | +0.0025 | left out | left out | 97 | 32.3 | left out | 0.49 | 0.05 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0827 | left out | left out | 1 | 0.0 | left out | 1.00 | - | no verdict |
| sector-neutral | +0.0035 | left out | left out | 97 | 32.3 | left out | 0.46 | 0.22 | no verdict |
| size-neutral | +0.0020 | left out | left out | 96 | 32.0 | left out | 0.51 | 0.14 | no verdict |

Names left out of the sector-neutral figure: 194; of the size-neutral: 1355.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0073 | left out | left out | 65 | 10.8 | left out | 0.54 | 0.58 | no verdict |
| split: validation | -0.0027 | left out | left out | 25 | 4.2 | left out | 0.44 | -0.44 | no verdict |
| block: 2016-2018 | +0.0069 | left out | left out | 36 | 6.0 | left out | 0.50 | 0.47 | no verdict |
| block: 2019-2021 | +0.0062 | left out | left out | 31 | 5.2 | left out | 0.55 | 0.65 | no verdict |
| block: 2022-2024 | -0.0016 | left out | left out | 23 | 3.8 | left out | 0.48 | -0.25 | no verdict |
| market: down | +0.0028 | left out | left out | 26 | 4.3 | left out | 0.46 | 0.26 | no verdict |
| market: up | +0.0052 | left out | left out | 64 | 10.7 | left out | 0.53 | 0.45 | no verdict |
| sector: Banks / Financials | +0.0372 | left out | left out | 90 | 15.0 | left out | 0.63 | 1.11 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.1307 | left out | left out | 45 | 7.5 | left out | 0.76 | 2.29 | no verdict |
| sector: General | +0.1143 | left out | left out | 32 | 5.3 | left out | 0.81 | 2.60 | no verdict |
| sector: Healthcare Services | -0.0018 | left out | left out | 78 | 13.0 | left out | 0.46 | -0.03 | no verdict |
| sector: Industrials / Materials | -0.0037 | left out | left out | 90 | 15.0 | left out | 0.50 | -0.15 | no verdict |
| sector: Real Estate / REITs | -0.0079 | left out | left out | 90 | 15.0 | left out | 0.52 | -0.21 | no verdict |
| sector: Retail / Consumer | -0.0230 | left out | left out | 90 | 15.0 | left out | 0.44 | -0.79 | no verdict |
| sector: Technology / Software | -0.0131 | left out | left out | 90 | 15.0 | left out | 0.47 | -0.32 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0030 | left out | left out | 1 | 0.0 | left out | 1.00 | - | no verdict |
| sector-neutral | +0.0035 | left out | left out | 90 | 15.0 | left out | 0.56 | 0.30 | no verdict |
| size-neutral | +0.0021 | left out | left out | 89 | 14.8 | left out | 0.53 | 0.21 | no verdict |

Names left out of the sector-neutral figure: 180; of the size-neutral: 1286.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0072 | left out | left out | 58 | 4.8 | left out | 0.53 | 0.63 | no verdict |
| split: validation | +0.0069 | left out | left out | 20 | 1.7 | left out | 0.65 | 1.53 | no verdict |
| block: 2016-2018 | -0.0002 | left out | left out | 36 | 3.0 | left out | 0.42 | -0.02 | no verdict |
| block: 2019-2021 | +0.0166 | left out | left out | 24 | 2.0 | left out | 0.67 | 1.92 | no verdict |
| block: 2022-2024 | +0.0093 | left out | left out | 18 | 1.5 | left out | 0.72 | 2.20 | no verdict |
| market: down | +0.0077 | left out | left out | 18 | 1.5 | left out | 0.56 | 0.89 | no verdict |
| market: up | +0.0070 | left out | left out | 60 | 5.0 | left out | 0.57 | 0.66 | no verdict |
| sector: Banks / Financials | +0.0455 | left out | left out | 78 | 6.5 | left out | 0.72 | 1.57 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.1398 | left out | left out | 43 | 3.6 | left out | 0.72 | 3.00 | no verdict |
| sector: General | +0.1468 | left out | left out | 22 | 1.8 | left out | 0.82 | 3.76 | no verdict |
| sector: Healthcare Services | +0.0136 | left out | left out | 66 | 5.5 | left out | 0.47 | 0.25 | no verdict |
| sector: Industrials / Materials | +0.0037 | left out | left out | 78 | 6.5 | left out | 0.53 | 0.16 | no verdict |
| sector: Real Estate / REITs | -0.0024 | left out | left out | 78 | 6.5 | left out | 0.45 | -0.08 | no verdict |
| sector: Retail / Consumer | -0.0223 | left out | left out | 78 | 6.5 | left out | 0.46 | -0.71 | no verdict |
| sector: Technology / Software | -0.0100 | left out | left out | 78 | 6.5 | left out | 0.44 | -0.21 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.2496 | left out | left out | 1 | 0.0 | left out | 0.00 | - | no verdict |
| sector-neutral | +0.0049 | left out | left out | 78 | 6.5 | left out | 0.56 | 0.39 | no verdict |
| size-neutral | +0.0028 | left out | left out | 77 | 6.4 | left out | 0.56 | 0.26 | no verdict |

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

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 0.

Names the price door refused: 0 (no price file: 0; any other reason: 0).

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.184% a hold; CMA -0.103; HML +0.017; Mkt-RF +0.006; Mom -0.014; RMW +0.021; SMB +0.020. R squared 0.080, 101 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

