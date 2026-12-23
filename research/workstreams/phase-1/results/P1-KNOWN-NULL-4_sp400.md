# P1-KNOWN-NULL-4 on sp400

Workstream phase-1. Inputs: the month's names. Lag rule: none: it reads the month's names and nothing dated. Expected sign: 1. Reference: none: noise, a check of the harness (registry phase-1.yaml).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit a0f0278f885a2248029ff9dff83135346fa3bb7e, the working copy clean (checked before the run); engine tree a438fc0a9aac, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp400.parquet, SHA-256 1f62bbc887dbadd11e951d5b0f9fb68ad55b3369c8eeb78a1796f3994ac319b2; the run is on 40400 member months in 101 months.

## Registered, and the S&P 400's clause

Registry entry P1-KNOWN-NULL-4 (phase-1.yaml, at commit a0f0278): tier A, predicted sign +1, noise seed 222121801. It is registered as A HARNESS CHECK: a check of the tool, not a test of a signal, outside the FDR family and the count of tests.

**The S&P 400's clause (PROGRAM.md Section 6.4). On the predicted side: YES.** The headline mean rank IC at 21 trading days in this index is +0.0056; the feature's predicted sign is +1. For promotion PROGRAM.md Section 6.4 asks of the S&P 400 that the feature does not reverse: its headline mean IC is on the predicted side, judged by its sign; its bars are shown, and no verdict for promotion is taken from them.

The verdict at the registered tier is the S&P 500's alone: it is in the S&P 500's report, and none is given here. Promotion is that section's.

The FDR step's input is not given here: the FDR step's test is the entry's S&P 500 headline (PROGRAM.md Section 6.4): its input is in the S&P 500's report.

Run 1 of P1-KNOWN-NULL-4 in the sp400.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0056 | 1.15 | 1.15 | 101 | 101.0 | 1.98 | 2.05 | 0.50 | 0.40 | no verdict |
| 63 trading days | +0.0095 | left out | left out | 97 | 32.3 | left out | left out | 0.61 | 0.73 | no verdict |
| 126 trading days | +0.0138 | left out | left out | 90 | 15.0 | left out | left out | 0.62 | 1.12 | no verdict |
| 252 trading days | +0.0232 | left out | left out | 78 | 6.5 | left out | left out | 0.74 | 2.17 | no verdict |

In the S&P 400's report this table gives no verdict: the verdict at the registered tier is the S&P 500's alone (PROGRAM.md Section 6.4), and the S&P 400's clause is above.

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0059 at 21 trading days, t 1.20, 101 dates.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 222121801. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 1.15 | 1.98 | 2.05 (2.02 to 2.09) | 27.82% | 6.08% | 4000 | no |
| 21 | by split: discovery | 1.43 | 1.99 | 2.05 (2.00 to 2.10) | 16.05% | 5.73% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | -0.09 | 2.04 | 2.19 (2.14 to 2.24) | 93.62% | 6.98% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 1.37 | 1.98 | 2.21 (2.13 to 2.28) | 22.35% | 7.62% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (32 dates) | 0.81 | 2.04 | 2.01 (1.97 to 2.06) | 43.20% | 4.55% | 4000 | no |
| 126 | the fixed offset (15 dates) | 1.27 | 2.14 | 2.11 (2.04 to 2.20) | 22.43% | 4.60% | 4000 | no |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 1.15 | 2.87 | 2.91 (2.83 to 2.99) | 27.99% | 0.56% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | Its first month | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-01 | 32 | +0.0061 | 0.81 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | +0.0141 | 1.71 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | +0.0080 | 1.01 | - | no verdict |
| 126 | 0 (fixed) | 2016-01 | 15 | +0.0101 | 1.27 | 2.14 | no |
| 126 | 1 | 2016-02 | 15 | +0.0160 | 1.31 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | +0.0172 | 1.19 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | +0.0150 | 1.28 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | +0.0146 | 1.44 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | +0.0095 | 0.94 | - | no verdict |
| 252 | 0 (fixed) | 2016-01 | 7 | +0.0132 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | +0.0235 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | +0.0243 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | +0.0237 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | +0.0273 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | +0.0141 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | +0.0209 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | +0.0232 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | +0.0342 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | +0.0302 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | +0.0267 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | +0.0196 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.02 | -0.06 | +0.06 | +0.00 | +0.02 | +0.05 | no |
| 63 | -0.08 | -0.15 | +0.21 | -0.10 | +0.11 | +0.19 | no |
| 126 | -0.05 | -0.62 | +0.43 | -0.11 | +0.34 | +0.39 | no |
| 252 | -0.24 | -2.10 | +0.62 | +0.82 | +0.91 | +1.14 | no |

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.02 | -0.11 | 101 | 101 |
| 63 | +0.11 | -0.27 | 97 | 97 |
| 126 | +0.34 | -0.51 | 90 | 90 |
| 252 | +0.91 | -1.48 | 78 | 78 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0056 |
| 63 | +0.0095 |
| 126 | +0.0138 |
| 252 | +0.0232 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.014. Cost drag at 20 basis points a side: 0.07% a year (at 10 basis points a side: 0.03% a year).

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0073 (t 1.37, Newey-West t 1.37, bar 1.98, 99 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.21, is shown beside it: no verdict is taken from it.
Measured on 99 months and 30321 name-months (306 names a month on average); the headline on 101 months and 40396 name-months (400 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0152 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 29042 name-months (306 names a month on average); the headline on 97 months and 38787 name-months (400 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0205 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 26805 name-months (305 names a month on average); the headline on 90 months and 35976 name-months (400 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0345 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 22953 name-months (302 names a month on average); the headline on 78 months and 31157 name-months (399 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0084 | 1.43 | 1.43 | 70 | 70.0 | 1.99 | 0.51 | 0.59 | the predicted sign: yes |
| split: validation | -0.0008 | -0.09 | -0.09 | 31 | 31.0 | 2.04 | 0.48 | -0.06 | the predicted sign: no |
| block: 2016-2018 | +0.0052 | 0.63 | 0.63 | 36 | 36.0 | 2.03 | 0.53 | 0.37 | no verdict: no noise bar |
| block: 2019-2021 | +0.0107 | 1.29 | 1.29 | 36 | 36.0 | 2.03 | 0.50 | 0.74 | no verdict: no noise bar |
| block: 2022-2024 | -0.0002 | -0.03 | -0.03 | 29 | 29.0 | 2.05 | 0.48 | -0.02 | no verdict: no noise bar |
| market: down | +0.0205 | 2.80 | 2.80 | 42 | 42.0 | 2.02 | 0.69 | 1.50 | no verdict: no noise bar |
| market: up | -0.0051 | -0.82 | -0.82 | 59 | 59.0 | 2.00 | 0.37 | -0.37 | no verdict: no noise bar |
| sector: Banks / Financials | -0.0023 | -0.17 | -0.17 | 101 | 101.0 | 1.98 | 0.51 | -0.06 | no verdict: no noise bar |
| sector: Biotech / Pharma | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Energy | +0.0238 | 1.04 | 1.04 | 51 | 51.0 | 2.01 | 0.55 | 0.50 | no verdict: no noise bar |
| sector: General | +0.0372 | 1.23 | 1.23 | 46 | 46.0 | 2.01 | 0.57 | 0.63 | no verdict: no noise bar |
| sector: Healthcare Services | +0.0072 | 0.29 | 0.29 | 85 | 85.0 | 1.99 | 0.58 | 0.11 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0121 | 0.99 | 0.99 | 101 | 101.0 | 1.98 | 0.53 | 0.34 | no verdict: no noise bar |
| sector: Real Estate / REITs | +0.0070 | 0.42 | 0.42 | 101 | 101.0 | 1.98 | 0.50 | 0.14 | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0234 | 1.98 | 1.98 | 101 | 101.0 | 1.98 | 0.58 | 0.68 | no verdict: no noise bar |
| sector: Technology / Software | +0.0151 | 1.02 | 1.02 | 101 | 101.0 | 1.98 | 0.51 | 0.35 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | -0.2632 | - | - | 1 | 0.0 | - | 0.00 | - | no verdict: no noise bar |
| sector-neutral | +0.0095 | 1.96 | 1.96 | 101 | 101.0 | 1.98 | 0.57 | 0.68 | no verdict: no noise bar |
| size-neutral | +0.0073 | 1.46 | 1.46 | 100 | 100.0 | 1.98 | 0.52 | 0.50 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 202; of the size-neutral: 1391.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0121 | left out | left out | 68 | 22.7 | left out | 0.63 | 0.90 | no verdict |
| split: validation | +0.0034 | left out | left out | 29 | 9.7 | left out | 0.55 | 0.29 | no verdict |
| block: 2016-2018 | +0.0072 | left out | left out | 36 | 12.0 | left out | 0.58 | 0.51 | no verdict |
| block: 2019-2021 | +0.0144 | left out | left out | 34 | 11.3 | left out | 0.65 | 1.11 | no verdict |
| block: 2022-2024 | +0.0063 | left out | left out | 27 | 9.0 | left out | 0.59 | 0.54 | no verdict |
| market: down | +0.0175 | left out | left out | 34 | 11.3 | left out | 0.65 | 1.27 | no verdict |
| market: up | +0.0051 | left out | left out | 63 | 21.0 | left out | 0.59 | 0.42 | no verdict |
| sector: Banks / Financials | +0.0058 | left out | left out | 97 | 32.3 | left out | 0.52 | 0.15 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.0222 | left out | left out | 49 | 16.3 | left out | 0.55 | 0.46 | no verdict |
| sector: General | +0.0587 | left out | left out | 41 | 13.7 | left out | 0.63 | 0.93 | no verdict |
| sector: Healthcare Services | +0.0302 | left out | left out | 83 | 27.7 | left out | 0.53 | 0.49 | no verdict |
| sector: Industrials / Materials | +0.0253 | left out | left out | 97 | 32.3 | left out | 0.59 | 0.69 | no verdict |
| sector: Real Estate / REITs | +0.0141 | left out | left out | 97 | 32.3 | left out | 0.54 | 0.33 | no verdict |
| sector: Retail / Consumer | +0.0445 | left out | left out | 97 | 32.3 | left out | 0.67 | 1.13 | no verdict |
| sector: Technology / Software | +0.0170 | left out | left out | 97 | 32.3 | left out | 0.54 | 0.39 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0391 | left out | left out | 1 | 0.0 | left out | 0.00 | - | no verdict |
| sector-neutral | +0.0190 | left out | left out | 97 | 32.3 | left out | 0.72 | 1.48 | no verdict |
| size-neutral | +0.0136 | left out | left out | 96 | 32.0 | left out | 0.61 | 1.05 | no verdict |

Names left out of the sector-neutral figure: 194; of the size-neutral: 1355.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0176 | left out | left out | 65 | 10.8 | left out | 0.68 | 1.41 | no verdict |
| split: validation | +0.0039 | left out | left out | 25 | 4.2 | left out | 0.48 | 0.34 | no verdict |
| block: 2016-2018 | +0.0114 | left out | left out | 36 | 6.0 | left out | 0.61 | 0.84 | no verdict |
| block: 2019-2021 | +0.0206 | left out | left out | 31 | 5.2 | left out | 0.71 | 1.73 | no verdict |
| block: 2022-2024 | +0.0084 | left out | left out | 23 | 3.8 | left out | 0.52 | 0.76 | no verdict |
| market: down | +0.0181 | left out | left out | 26 | 4.3 | left out | 0.69 | 1.52 | no verdict |
| market: up | +0.0121 | left out | left out | 64 | 10.7 | left out | 0.59 | 0.96 | no verdict |
| sector: Banks / Financials | +0.0124 | left out | left out | 90 | 15.0 | left out | 0.54 | 0.31 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.0019 | left out | left out | 45 | 7.5 | left out | 0.49 | -0.04 | no verdict |
| sector: General | +0.0413 | left out | left out | 32 | 5.3 | left out | 0.62 | 0.61 | no verdict |
| sector: Healthcare Services | +0.0356 | left out | left out | 78 | 13.0 | left out | 0.50 | 0.54 | no verdict |
| sector: Industrials / Materials | +0.0364 | left out | left out | 90 | 15.0 | left out | 0.63 | 1.03 | no verdict |
| sector: Real Estate / REITs | +0.0279 | left out | left out | 90 | 15.0 | left out | 0.50 | 0.68 | no verdict |
| sector: Retail / Consumer | +0.0844 | left out | left out | 90 | 15.0 | left out | 0.74 | 2.17 | no verdict |
| sector: Technology / Software | +0.0138 | left out | left out | 90 | 15.0 | left out | 0.51 | 0.30 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0301 | left out | left out | 1 | 0.0 | left out | 1.00 | - | no verdict |
| sector-neutral | +0.0279 | left out | left out | 90 | 15.0 | left out | 0.76 | 2.28 | no verdict |
| size-neutral | +0.0187 | left out | left out | 89 | 14.8 | left out | 0.69 | 1.52 | no verdict |

Names left out of the sector-neutral figure: 180; of the size-neutral: 1286.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0274 | left out | left out | 58 | 4.8 | left out | 0.76 | 2.80 | no verdict |
| split: validation | +0.0113 | left out | left out | 20 | 1.7 | left out | 0.70 | 0.89 | no verdict |
| block: 2016-2018 | +0.0218 | left out | left out | 36 | 3.0 | left out | 0.69 | 2.09 | no verdict |
| block: 2019-2021 | +0.0275 | left out | left out | 24 | 2.0 | left out | 0.79 | 2.36 | no verdict |
| block: 2022-2024 | +0.0203 | left out | left out | 18 | 1.5 | left out | 0.78 | 1.96 | no verdict |
| market: down | +0.0354 | left out | left out | 18 | 1.5 | left out | 0.89 | 3.08 | no verdict |
| market: up | +0.0196 | left out | left out | 60 | 5.0 | left out | 0.70 | 1.90 | no verdict |
| sector: Banks / Financials | +0.0325 | left out | left out | 78 | 6.5 | left out | 0.55 | 1.04 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.0675 | left out | left out | 43 | 3.6 | left out | 0.33 | -1.61 | no verdict |
| sector: General | -0.0007 | left out | left out | 22 | 1.8 | left out | 0.45 | -0.01 | no verdict |
| sector: Healthcare Services | +0.0734 | left out | left out | 66 | 5.5 | left out | 0.65 | 1.19 | no verdict |
| sector: Industrials / Materials | +0.0672 | left out | left out | 78 | 6.5 | left out | 0.69 | 2.18 | no verdict |
| sector: Real Estate / REITs | +0.0702 | left out | left out | 78 | 6.5 | left out | 0.68 | 1.81 | no verdict |
| sector: Retail / Consumer | +0.1147 | left out | left out | 78 | 6.5 | left out | 0.82 | 2.69 | no verdict |
| sector: Technology / Software | +0.0129 | left out | left out | 78 | 6.5 | left out | 0.55 | 0.28 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0421 | left out | left out | 1 | 0.0 | left out | 1.00 | - | no verdict |
| sector-neutral | +0.0418 | left out | left out | 78 | 6.5 | left out | 0.88 | 3.70 | no verdict |
| size-neutral | +0.0281 | left out | left out | 77 | 6.4 | left out | 0.75 | 2.69 | no verdict |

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

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.033% a hold; CMA +0.034; HML -0.035; Mkt-RF +0.008; Mom +0.038; RMW +0.010; SMB +0.068. R squared 0.060, 101 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

