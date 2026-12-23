# WS06-GOLDEN on sp400

Workstream ws-06. Inputs: prices. Lag rule: the closes up to the as-of day, the prior month's last trading day; nothing later is handed over. Expected sign: 1. Reference: none: a popular rule. Nearest: Avramov, Kaplanski and Subrahmanyam (2021), Review of Financial Economics 39(2).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit 92a8a8279842776bd63165495ad84165c599f5d8, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp400.parquet, SHA-256 1f62bbc887dbadd11e951d5b0f9fb68ad55b3369c8eeb78a1796f3994ac319b2; the run is on 40400 member months in 101 months.

## Registered, and the S&P 400's clause

Registry entry WS06-GOLDEN (ws_06.yaml, at commit 92a8a82): tier B, predicted sign +1, noise seed 6000107.

**The S&P 400's clause (PROGRAM.md Section 6.4). On the predicted side: NO. Clears both bars at 5%: NO.** The headline mean rank IC at 21 trading days in this index is -0.0020; the feature's predicted sign is +1. For promotion PROGRAM.md Section 6.4 asks of the S&P 400 that its headline clears both bars at 5%; or, with a reason registered before its run, that it does not reverse there (its headline mean IC is on the predicted side).

The verdict at the registered tier is the S&P 500's alone: it is in the S&P 500's report, and none is given here. Promotion is that section's.

The FDR step's input is not given here: the FDR step's test is the entry's S&P 500 headline (PROGRAM.md Section 6.4): its input is in the S&P 500's report.

Run 1 of WS06-GOLDEN in the sp400.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | -0.0020 | -0.10 | -0.10 | 91 | 91.0 | 1.99 | 2.15 | 0.54 | -0.04 | no verdict |
| 63 trading days | -0.0034 | left out | left out | 87 | 29.0 | left out | left out | 0.49 | -0.07 | no verdict |
| 126 trading days | +0.0004 | left out | left out | 80 | 13.3 | left out | left out | 0.53 | 0.01 | no verdict |
| 252 trading days | -0.0069 | left out | left out | 68 | 5.7 | left out | left out | 0.57 | -0.12 | no verdict |

In the S&P 400's report this table gives no verdict: the verdict at the registered tier is the S&P 500's alone (PROGRAM.md Section 6.4), and the S&P 400's clause is above.

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0016 at 21 trading days, t 0.08, 91 dates.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 6000107. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | -0.10 | 1.99 | 2.15 (2.08 to 2.22) | 92.47% | 7.07% | 4000 | no |
| 21 | by split: discovery | 0.20 | 2.00 | 2.11 (2.06 to 2.18) | 84.47% | 6.28% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | -0.45 | 2.04 | 2.24 (2.18 to 2.30) | 69.70% | 7.30% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 0.74 | 1.99 | 2.22 (2.15 to 2.30) | 51.78% | 7.98% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (28 dates) | 0.04 | 2.05 | 2.09 (2.03 to 2.17) | 96.65% | 5.50% | 4000 | no |
| 126 | the fixed offset (13 dates) | -0.67 | 2.18 | 2.24 (2.16 to 2.29) | 52.58% | 5.58% | 4000 | no |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | -0.10 | 2.88 | 3.00 (2.93 to 3.10) | 92.22% | 0.76% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2017-01 | 28 | +0.0012 | 0.04 | 2.05 | no |
| 63 | 1 | 2016-11 | 30 | +0.0058 | 0.19 | - | no verdict |
| 63 | 2 | 2016-12 | 29 | -0.0174 | -0.55 | - | no verdict |
| 126 | 0 (fixed) | 2017-01 | 13 | -0.0232 | -0.67 | 2.18 | no |
| 126 | 1 | 2017-02 | 13 | +0.0242 | 0.53 | - | no verdict |
| 126 | 2 | 2017-03 | 13 | -0.0013 | -0.02 | - | no verdict |
| 126 | 3 | 2017-04 | 13 | +0.0278 | 0.57 | - | no verdict |
| 126 | 4 | 2016-11 | 15 | +0.0104 | 0.32 | - | no verdict |
| 126 | 5 | 2016-12 | 13 | -0.0371 | -0.79 | - | no verdict |
| 252 | 0 (fixed) | 2017-01 | 6 | +0.0021 | - | - | figures only |
| 252 | 1 | 2017-02 | 6 | +0.0590 | - | - | figures only |
| 252 | 2 | 2017-03 | 6 | +0.0806 | - | - | figures only |
| 252 | 3 | 2017-04 | 6 | +0.0096 | - | - | figures only |
| 252 | 4 | 2017-05 | 6 | -0.0395 | - | - | figures only |
| 252 | 5 | 2017-06 | 6 | -0.0826 | - | - | figures only |
| 252 | 6 | 2017-07 | 5 | -0.0540 | - | - | figures only |
| 252 | 7 | 2017-08 | 5 | -0.0279 | - | - | figures only |
| 252 | 8 | 2017-09 | 5 | -0.0421 | - | - | figures only |
| 252 | 9 | 2017-10 | 5 | -0.0176 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | +0.0177 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | -0.0068 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | +0.26 | -0.12 | +0.05 | -0.08 | -0.11 | -0.37 | no |
| 63 | +0.51 | -0.26 | +0.20 | -0.28 | -0.16 | -0.68 | no |
| 126 | +1.17 | -0.61 | +0.21 | -0.77 | +0.01 | -1.16 | no |
| 252 | +2.17 | +0.01 | +0.70 | -2.06 | -0.77 | -2.94 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 91 (the top fifth's edge: 0); at 63 trading days 0 of 87 (the top fifth's edge: 0); at 126 trading days 0 of 80 (the top fifth's edge: 0); at 252 trading days 0 of 68 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | -0.11 | -0.32 | 91 | 91 |
| 63 | -0.16 | -0.90 | 87 | 87 |
| 126 | +0.01 | -1.42 | 80 | 80 |
| 252 | -0.77 | -4.03 | 68 | 68 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | -0.0020 |
| 63 | -0.0034 |
| 126 | +0.0004 |
| 252 | -0.0069 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.233. Cost drag at 20 basis points a side: 1.12% a year (at 10 basis points a side: 0.56% a year).

Months in which equal values cross the edge of the top fifth: 0 of 91.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0093 (t 0.74, Newey-West t 0.74, bar 1.99, 91 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.22, is shown beside it: no verdict is taken from it.
Measured on 91 months and 27995 name-months (308 names a month on average); the headline on 91 months and 36137 name-months (397 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0124 (87 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 87 months and 26719 name-months (307 names a month on average); the headline on 87 months and 34539 name-months (397 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0228 (80 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 80 months and 24489 name-months (306 names a month on average); the headline on 80 months and 31751 name-months (397 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0028 (68 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 68 months and 20655 name-months (304 names a month on average); the headline on 68 months and 26970 name-months (397 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0047 | 0.20 | 0.20 | 60 | 60.0 | 2.00 | 0.52 | 0.09 | the predicted sign: yes |
| split: validation | -0.0149 | -0.45 | -0.45 | 31 | 31.0 | 2.04 | 0.58 | -0.28 | the predicted sign: no |
| block: 2016-2018 | +0.0091 | 0.35 | 0.35 | 26 | 26.0 | 2.06 | 0.46 | 0.24 | no verdict: no noise bar |
| block: 2019-2021 | -0.0004 | -0.01 | -0.01 | 36 | 36.0 | 2.03 | 0.56 | -0.01 | no verdict: no noise bar |
| block: 2022-2024 | -0.0139 | -0.40 | -0.40 | 29 | 29.0 | 2.05 | 0.59 | -0.26 | no verdict: no noise bar |
| market: down | +0.0582 | 2.29 | 2.29 | 38 | 38.0 | 2.03 | 0.71 | 1.29 | no verdict: no noise bar |
| market: up | -0.0451 | -1.78 | -1.78 | 53 | 53.0 | 2.01 | 0.42 | -0.85 | no verdict: no noise bar |
| sector: Banks / Financials | -0.0220 | -0.78 | -0.78 | 91 | 91.0 | 1.99 | 0.43 | -0.28 | no verdict: no noise bar |
| sector: Biotech / Pharma | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Energy | +0.0112 | 0.27 | 0.27 | 43 | 43.0 | 2.02 | 0.42 | 0.14 | no verdict: no noise bar |
| sector: General | -0.0989 | -2.34 | -2.34 | 38 | 38.0 | 2.03 | 0.39 | -1.31 | no verdict: no noise bar |
| sector: Healthcare Services | -0.0235 | -0.75 | -0.75 | 82 | 82.0 | 1.99 | 0.43 | -0.29 | no verdict: no noise bar |
| sector: Industrials / Materials | -0.0042 | -0.20 | -0.20 | 91 | 91.0 | 1.99 | 0.53 | -0.07 | no verdict: no noise bar |
| sector: Real Estate / REITs | +0.0147 | 0.46 | 0.46 | 91 | 91.0 | 1.99 | 0.55 | 0.17 | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0127 | 0.58 | 0.58 | 91 | 91.0 | 1.99 | 0.53 | 0.21 | no verdict: no noise bar |
| sector: Technology / Software | -0.0048 | -0.19 | -0.19 | 91 | 91.0 | 1.99 | 0.47 | -0.07 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector-neutral | -0.0046 | -0.27 | -0.27 | 91 | 91.0 | 1.99 | 0.55 | -0.10 | no verdict: no noise bar |
| size-neutral | -0.0056 | -0.34 | -0.34 | 91 | 91.0 | 1.99 | 0.53 | -0.12 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 182; of the size-neutral: 834.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0116 | left out | left out | 58 | 19.3 | left out | 0.55 | 0.25 | no verdict |
| split: validation | -0.0335 | left out | left out | 29 | 9.7 | left out | 0.38 | -0.70 | no verdict |
| block: 2016-2018 | -0.0025 | left out | left out | 26 | 8.7 | left out | 0.54 | -0.10 | no verdict |
| block: 2019-2021 | +0.0102 | left out | left out | 34 | 11.3 | left out | 0.53 | 0.18 | no verdict |
| block: 2022-2024 | -0.0214 | left out | left out | 27 | 9.0 | left out | 0.41 | -0.45 | no verdict |
| market: down | +0.0298 | left out | left out | 33 | 11.0 | left out | 0.55 | 0.70 | no verdict |
| market: up | -0.0237 | left out | left out | 54 | 18.0 | left out | 0.46 | -0.49 | no verdict |
| sector: Banks / Financials | -0.0401 | left out | left out | 87 | 29.0 | left out | 0.46 | -0.55 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.0847 | left out | left out | 41 | 13.7 | left out | 0.63 | 1.28 | no verdict |
| sector: General | -0.0739 | left out | left out | 34 | 11.3 | left out | 0.41 | -0.96 | no verdict |
| sector: Healthcare Services | -0.0237 | left out | left out | 80 | 26.7 | left out | 0.46 | -0.33 | no verdict |
| sector: Industrials / Materials | -0.0047 | left out | left out | 87 | 29.0 | left out | 0.49 | -0.09 | no verdict |
| sector: Real Estate / REITs | +0.0051 | left out | left out | 87 | 29.0 | left out | 0.56 | 0.06 | no verdict |
| sector: Retail / Consumer | -0.0008 | left out | left out | 87 | 29.0 | left out | 0.51 | -0.01 | no verdict |
| sector: Technology / Software | -0.0075 | left out | left out | 87 | 29.0 | left out | 0.51 | -0.14 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | -0.0118 | left out | left out | 87 | 29.0 | left out | 0.49 | -0.27 | no verdict |
| size-neutral | -0.0091 | left out | left out | 87 | 29.0 | left out | 0.46 | -0.23 | no verdict |

Names left out of the sector-neutral figure: 174; of the size-neutral: 799.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0101 | left out | left out | 55 | 9.2 | left out | 0.56 | 0.20 | no verdict |
| split: validation | -0.0210 | left out | left out | 25 | 4.2 | left out | 0.44 | -0.74 | no verdict |
| block: 2016-2018 | -0.0153 | left out | left out | 26 | 4.3 | left out | 0.50 | -0.49 | no verdict |
| block: 2019-2021 | +0.0210 | left out | left out | 31 | 5.2 | left out | 0.58 | 0.33 | no verdict |
| block: 2022-2024 | -0.0096 | left out | left out | 23 | 3.8 | left out | 0.48 | -0.36 | no verdict |
| market: down | +0.0300 | left out | left out | 26 | 4.3 | left out | 0.58 | 0.69 | no verdict |
| market: up | -0.0138 | left out | left out | 54 | 9.0 | left out | 0.50 | -0.30 | no verdict |
| sector: Banks / Financials | -0.0546 | left out | left out | 80 | 13.3 | left out | 0.45 | -0.70 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.1159 | left out | left out | 37 | 6.2 | left out | 0.73 | 2.00 | no verdict |
| sector: General | -0.0485 | left out | left out | 26 | 4.3 | left out | 0.50 | -0.69 | no verdict |
| sector: Healthcare Services | -0.0145 | left out | left out | 75 | 12.5 | left out | 0.51 | -0.18 | no verdict |
| sector: Industrials / Materials | +0.0153 | left out | left out | 80 | 13.3 | left out | 0.59 | 0.27 | no verdict |
| sector: Real Estate / REITs | +0.0081 | left out | left out | 80 | 13.3 | left out | 0.59 | 0.10 | no verdict |
| sector: Retail / Consumer | -0.0065 | left out | left out | 80 | 13.3 | left out | 0.54 | -0.12 | no verdict |
| sector: Technology / Software | -0.0035 | left out | left out | 80 | 13.3 | left out | 0.47 | -0.08 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | -0.0140 | left out | left out | 80 | 13.3 | left out | 0.55 | -0.34 | no verdict |
| size-neutral | -0.0076 | left out | left out | 80 | 13.3 | left out | 0.49 | -0.22 | no verdict |

Names left out of the sector-neutral figure: 160; of the size-neutral: 733.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0152 | left out | left out | 48 | 4.0 | left out | 0.56 | -0.24 | no verdict |
| split: validation | +0.0131 | left out | left out | 20 | 1.7 | left out | 0.60 | 0.46 | no verdict |
| block: 2016-2018 | -0.0210 | left out | left out | 26 | 2.2 | left out | 0.50 | -0.64 | no verdict |
| block: 2019-2021 | -0.0156 | left out | left out | 24 | 2.0 | left out | 0.58 | -0.19 | no verdict |
| block: 2022-2024 | +0.0252 | left out | left out | 18 | 1.5 | left out | 0.67 | 0.91 | no verdict |
| market: down | +0.0681 | left out | left out | 18 | 1.5 | left out | 0.56 | 1.26 | no verdict |
| market: up | -0.0338 | left out | left out | 50 | 4.2 | left out | 0.58 | -0.63 | no verdict |
| sector: Banks / Financials | -0.0980 | left out | left out | 68 | 5.7 | left out | 0.31 | -1.39 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.1438 | left out | left out | 35 | 2.9 | left out | 0.77 | 2.17 | no verdict |
| sector: General | +0.0187 | left out | left out | 21 | 1.8 | left out | 0.62 | 0.26 | no verdict |
| sector: Healthcare Services | +0.0116 | left out | left out | 63 | 5.2 | left out | 0.56 | 0.12 | no verdict |
| sector: Industrials / Materials | -0.0557 | left out | left out | 68 | 5.7 | left out | 0.49 | -0.90 | no verdict |
| sector: Real Estate / REITs | +0.0316 | left out | left out | 68 | 5.7 | left out | 0.60 | 0.35 | no verdict |
| sector: Retail / Consumer | +0.0303 | left out | left out | 68 | 5.7 | left out | 0.62 | 0.57 | no verdict |
| sector: Technology / Software | -0.0058 | left out | left out | 68 | 5.7 | left out | 0.47 | -0.12 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | -0.0239 | left out | left out | 68 | 5.7 | left out | 0.53 | -0.49 | no verdict |
| size-neutral | -0.0222 | left out | left out | 68 | 5.7 | left out | 0.47 | -0.51 | no verdict |

Names left out of the sector-neutral figure: 136; of the size-neutral: 624.

## 9. Coverage

All: 36141 of 40400 name-months have a value (89.5%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6002 | 5430 | 90.5 |
| Biotech / Pharma | 1318 | 1206 | 91.5 |
| Energy | 1798 | 1580 | 87.9 |
| General | 1883 | 1674 | 88.9 |
| Healthcare Services | 2288 | 2093 | 91.5 |
| Industrials / Materials | 9806 | 8775 | 89.5 |
| Real Estate / REITs | 3693 | 3289 | 89.1 |
| Retail / Consumer | 6012 | 5405 | 89.9 |
| Technology / Software | 4630 | 4062 | 87.7 |
| Telecom / Media | 1093 | 961 | 87.9 |
| Utilities | 1675 | 1484 | 88.6 |

Lowest months: 2016-01-04: 0.0%; 2016-02-01: 0.0%; 2016-03-01: 0.0%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 10 (2016-01, 2016-02, 2016-03, 2016-04, 2016-05, 2016-06, 2016-07, 2016-08, 2016-09, 2016-10).

Names the price door refused: 0 (no price file: 0; any other reason: 0).

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha -0.107% a hold; CMA -0.352; HML +0.169; Mkt-RF -0.006; Mom +0.364; RMW +0.040; SMB +0.024. R squared 0.464, 91 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

