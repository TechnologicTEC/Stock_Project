# WS06-REV1M on sp400

Workstream ws-06. Inputs: prices. Lag rule: the closes up to the as-of day, the prior month's last trading day; nothing later is handed over. Expected sign: 1. Reference: Jegadeesh (1990), Evidence of Predictable Behavior of Security Returns, Journal of Finance 45(3).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit 2a5f91ffc104e5482f34f873d79f97e6f38198b9, the working copy clean (checked before the run); engine tree a438fc0a9aac, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp400.parquet, SHA-256 1f62bbc887dbadd11e951d5b0f9fb68ad55b3369c8eeb78a1796f3994ac319b2; the run is on 40400 member months in 101 months.

## Registered, and the S&P 400's clause

Registry entry WS06-REV1M (ws_06.yaml, at commit 2a5f91f): tier A, predicted sign +1, noise seed 6000101.

**The S&P 400's clause (PROGRAM.md Section 6.4). On the predicted side: YES.** The headline mean rank IC at 21 trading days in this index is +0.0052; the feature's predicted sign is +1. For promotion PROGRAM.md Section 6.4 asks of the S&P 400 that the feature does not reverse: its headline mean IC is on the predicted side, judged by its sign; its bars are shown, and no verdict for promotion is taken from them.

The verdict at the registered tier is the S&P 500's alone: it is in the S&P 500's report, and none is given here. Promotion is that section's.

The FDR step's input is not given here: the FDR step's test is the entry's S&P 500 headline (PROGRAM.md Section 6.4): its input is in the S&P 500's report.

Run 1 of WS06-REV1M in the sp400.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0052 | 0.35 | 0.35 | 99 | 99.0 | 1.98 | 2.13 | 0.52 | 0.12 | no verdict |
| 63 trading days | +0.0082 | left out | left out | 95 | 31.7 | left out | left out | 0.49 | 0.21 | no verdict |
| 126 trading days | -0.0028 | left out | left out | 88 | 14.7 | left out | left out | 0.49 | -0.08 | no verdict |
| 252 trading days | +0.0008 | left out | left out | 76 | 6.3 | left out | left out | 0.42 | 0.02 | no verdict |

In the S&P 400's report this table gives no verdict: the verdict at the registered tier is the S&P 500's alone (PROGRAM.md Section 6.4), and the S&P 400's clause is above.

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0044 at 21 trading days, t 0.30, 99 dates.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (Tane, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 6000101. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.35 | 1.98 | 2.13 (2.08 to 2.20) | 74.33% | 7.00% | 4000 | no |
| 21 | by split: discovery | 0.72 | 2.00 | 2.07 (2.00 to 2.17) | 49.40% | 5.75% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | -0.45 | 2.04 | 2.25 (2.18 to 2.33) | 69.23% | 7.22% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 0.18 | 1.98 | 2.24 (2.18 to 2.31) | 86.88% | 8.15% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (31 dates) | 1.54 | 2.04 | 2.06 (2.00 to 2.14) | 13.55% | 5.17% | 4000 | no |
| 126 | the fixed offset (14 dates) | 0.35 | 2.16 | 2.17 (2.09 to 2.25) | 74.88% | 5.10% | 4000 | no |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.35 | 2.87 | 3.05 (2.98 to 3.15) | 74.44% | 0.80% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | Its first month | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-01 | 31 | +0.0381 | 1.54 | 2.04 | no |
| 63 | 1 | 2016-02 | 32 | +0.0073 | 0.39 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | -0.0200 | -0.78 | - | no verdict |
| 126 | 0 (fixed) | 2016-01 | 14 | +0.0109 | 0.35 | 2.16 | no |
| 126 | 1 | 2016-02 | 14 | +0.0038 | 0.11 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | -0.0337 | -1.51 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | +0.0312 | 0.80 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | -0.0368 | -1.76 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | +0.0125 | 0.32 | - | no verdict |
| 252 | 0 (fixed) | 2016-01 | 6 | +0.0467 | - | - | figures only |
| 252 | 1 | 2016-02 | 6 | +0.0517 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | -0.0185 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | +0.0358 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | -0.0382 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | -0.0389 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | +0.0386 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | -0.0294 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | -0.0435 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | +0.0507 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | -0.0491 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | +0.0141 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.07 | -0.16 | +0.05 | +0.09 | +0.09 | +0.16 | no |
| 63 | -0.27 | -0.34 | -0.04 | +0.33 | +0.32 | +0.59 | no |
| 126 | +0.06 | -0.23 | -0.32 | +0.50 | -0.01 | -0.07 | no |
| 252 | +0.18 | -1.07 | -0.44 | +0.59 | +0.74 | +0.55 | no |

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.09 | -0.06 | 99 | 99 |
| 63 | +0.32 | -0.17 | 95 | 95 |
| 126 | -0.01 | -1.02 | 88 | 88 |
| 252 | +0.74 | -2.08 | 76 | 76 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0052 |
| 63 | +0.0082 |
| 126 | -0.0028 |
| 252 | +0.0008 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.785. Cost drag at 20 basis points a side: 3.77% a year (at 10 basis points a side: 1.89% a year).

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0023 (t 0.18, Newey-West t 0.18, bar 1.98, 99 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.24, is shown beside it: no verdict is taken from it.
Measured on 99 months and 30321 name-months (306 names a month on average); the headline on 99 months and 39568 name-months (400 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0050 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 29042 name-months (306 names a month on average); the headline on 95 months and 37961 name-months (400 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0063 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 26805 name-months (305 names a month on average); the headline on 88 months and 35152 name-months (399 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0092 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 22953 name-months (302 names a month on average); the headline on 76 months and 30337 name-months (399 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0129 | 0.72 | 0.72 | 68 | 68.0 | 2.00 | 0.57 | 0.30 | the predicted sign: yes |
| split: validation | -0.0118 | -0.45 | -0.45 | 31 | 31.0 | 2.04 | 0.39 | -0.28 | the predicted sign: no |
| block: 2016-2018 | +0.0041 | 0.21 | 0.21 | 34 | 34.0 | 2.03 | 0.56 | 0.13 | no verdict: no noise bar |
| block: 2019-2021 | +0.0216 | 0.75 | 0.75 | 36 | 36.0 | 2.03 | 0.58 | 0.43 | no verdict: no noise bar |
| block: 2022-2024 | -0.0139 | -0.50 | -0.50 | 29 | 29.0 | 2.05 | 0.38 | -0.32 | no verdict: no noise bar |
| market: down | -0.0340 | -1.57 | -1.57 | 41 | 41.0 | 2.02 | 0.41 | -0.85 | no verdict: no noise bar |
| market: up | +0.0329 | 1.72 | 1.72 | 58 | 58.0 | 2.00 | 0.59 | 0.78 | no verdict: no noise bar |
| sector: Banks / Financials | -0.0188 | -0.78 | -0.78 | 99 | 99.0 | 1.98 | 0.45 | -0.27 | no verdict: no noise bar |
| sector: Biotech / Pharma | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Energy | +0.0183 | 0.41 | 0.41 | 50 | 50.0 | 2.01 | 0.46 | 0.20 | no verdict: no noise bar |
| sector: General | -0.0672 | -1.89 | -1.89 | 45 | 45.0 | 2.02 | 0.42 | -0.98 | no verdict: no noise bar |
| sector: Healthcare Services | +0.0044 | 0.18 | 0.18 | 83 | 83.0 | 1.99 | 0.51 | 0.07 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0143 | 0.86 | 0.86 | 99 | 99.0 | 1.98 | 0.57 | 0.30 | no verdict: no noise bar |
| sector: Real Estate / REITs | +0.0042 | 0.17 | 0.17 | 99 | 99.0 | 1.98 | 0.51 | 0.06 | no verdict: no noise bar |
| sector: Retail / Consumer | -0.0011 | -0.06 | -0.06 | 99 | 99.0 | 1.98 | 0.46 | -0.02 | no verdict: no noise bar |
| sector: Technology / Software | +0.0208 | 1.08 | 1.08 | 99 | 99.0 | 1.98 | 0.59 | 0.38 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | -0.2722 | - | - | 1 | 0.0 | - | 0.00 | - | no verdict: no noise bar |
| sector-neutral | +0.0054 | 0.42 | 0.42 | 99 | 99.0 | 1.98 | 0.51 | 0.15 | no verdict: no noise bar |
| size-neutral | +0.0066 | 0.48 | 0.48 | 99 | 99.0 | 1.98 | 0.52 | 0.17 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 198; of the size-neutral: 956.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0017 | left out | left out | 66 | 22.0 | left out | 0.50 | -0.04 | no verdict |
| split: validation | +0.0306 | left out | left out | 29 | 9.7 | left out | 0.48 | 0.97 | no verdict |
| block: 2016-2018 | -0.0059 | left out | left out | 34 | 11.3 | left out | 0.47 | -0.18 | no verdict |
| block: 2019-2021 | +0.0149 | left out | left out | 34 | 11.3 | left out | 0.56 | 0.31 | no verdict |
| block: 2022-2024 | +0.0174 | left out | left out | 27 | 9.0 | left out | 0.44 | 0.60 | no verdict |
| market: down | +0.0033 | left out | left out | 34 | 11.3 | left out | 0.50 | 0.13 | no verdict |
| market: up | +0.0109 | left out | left out | 61 | 20.3 | left out | 0.49 | 0.25 | no verdict |
| sector: Banks / Financials | +0.0145 | left out | left out | 95 | 31.7 | left out | 0.45 | 0.24 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.0235 | left out | left out | 48 | 16.0 | left out | 0.52 | -0.29 | no verdict |
| sector: General | +0.0250 | left out | left out | 40 | 13.3 | left out | 0.57 | 0.34 | no verdict |
| sector: Healthcare Services | -0.0148 | left out | left out | 81 | 27.0 | left out | 0.37 | -0.21 | no verdict |
| sector: Industrials / Materials | +0.0288 | left out | left out | 95 | 31.7 | left out | 0.58 | 0.63 | no verdict |
| sector: Real Estate / REITs | -0.0294 | left out | left out | 95 | 31.7 | left out | 0.48 | -0.43 | no verdict |
| sector: Retail / Consumer | +0.0120 | left out | left out | 95 | 31.7 | left out | 0.53 | 0.22 | no verdict |
| sector: Technology / Software | +0.0129 | left out | left out | 95 | 31.7 | left out | 0.56 | 0.24 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.1008 | left out | left out | 1 | 0.0 | left out | 0.00 | - | no verdict |
| sector-neutral | +0.0102 | left out | left out | 95 | 31.7 | left out | 0.46 | 0.31 | no verdict |
| size-neutral | +0.0106 | left out | left out | 95 | 31.7 | left out | 0.53 | 0.30 | no verdict |

Names left out of the sector-neutral figure: 190; of the size-neutral: 921.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0077 | left out | left out | 63 | 10.5 | left out | 0.48 | -0.20 | no verdict |
| split: validation | +0.0096 | left out | left out | 25 | 4.2 | left out | 0.52 | 0.51 | no verdict |
| block: 2016-2018 | -0.0060 | left out | left out | 34 | 5.7 | left out | 0.53 | -0.17 | no verdict |
| block: 2019-2021 | -0.0015 | left out | left out | 31 | 5.2 | left out | 0.45 | -0.03 | no verdict |
| block: 2022-2024 | +0.0002 | left out | left out | 23 | 3.8 | left out | 0.48 | 0.01 | no verdict |
| market: down | -0.0110 | left out | left out | 26 | 4.3 | left out | 0.50 | -0.41 | no verdict |
| market: up | +0.0006 | left out | left out | 62 | 10.3 | left out | 0.48 | 0.02 | no verdict |
| sector: Banks / Financials | +0.0041 | left out | left out | 88 | 14.7 | left out | 0.48 | 0.07 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.0555 | left out | left out | 44 | 7.3 | left out | 0.50 | -0.73 | no verdict |
| sector: General | -0.0336 | left out | left out | 31 | 5.2 | left out | 0.42 | -0.44 | no verdict |
| sector: Healthcare Services | +0.0152 | left out | left out | 76 | 12.7 | left out | 0.49 | 0.20 | no verdict |
| sector: Industrials / Materials | +0.0173 | left out | left out | 88 | 14.7 | left out | 0.52 | 0.35 | no verdict |
| sector: Real Estate / REITs | -0.0081 | left out | left out | 88 | 14.7 | left out | 0.51 | -0.12 | no verdict |
| sector: Retail / Consumer | +0.0140 | left out | left out | 88 | 14.7 | left out | 0.53 | 0.32 | no verdict |
| sector: Technology / Software | -0.0165 | left out | left out | 88 | 14.7 | left out | 0.44 | -0.30 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.3068 | left out | left out | 1 | 0.0 | left out | 0.00 | - | no verdict |
| sector-neutral | +0.0036 | left out | left out | 88 | 14.7 | left out | 0.52 | 0.12 | no verdict |
| size-neutral | -0.0011 | left out | left out | 88 | 14.7 | left out | 0.51 | -0.03 | no verdict |

Names left out of the sector-neutral figure: 176; of the size-neutral: 854.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0019 | left out | left out | 56 | 4.7 | left out | 0.39 | -0.04 | no verdict |
| split: validation | +0.0082 | left out | left out | 20 | 1.7 | left out | 0.50 | 0.35 | no verdict |
| block: 2016-2018 | -0.0036 | left out | left out | 34 | 2.8 | left out | 0.41 | -0.11 | no verdict |
| block: 2019-2021 | +0.0079 | left out | left out | 24 | 2.0 | left out | 0.42 | 0.15 | no verdict |
| block: 2022-2024 | -0.0003 | left out | left out | 18 | 1.5 | left out | 0.44 | -0.01 | no verdict |
| market: down | -0.0247 | left out | left out | 18 | 1.5 | left out | 0.39 | -0.76 | no verdict |
| market: up | +0.0087 | left out | left out | 58 | 4.8 | left out | 0.43 | 0.22 | no verdict |
| sector: Banks / Financials | +0.0240 | left out | left out | 76 | 6.3 | left out | 0.51 | 0.41 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.0423 | left out | left out | 42 | 3.5 | left out | 0.45 | -0.55 | no verdict |
| sector: General | +0.0204 | left out | left out | 22 | 1.8 | left out | 0.41 | 0.31 | no verdict |
| sector: Healthcare Services | -0.0275 | left out | left out | 64 | 5.3 | left out | 0.45 | -0.39 | no verdict |
| sector: Industrials / Materials | +0.0144 | left out | left out | 76 | 6.3 | left out | 0.57 | 0.31 | no verdict |
| sector: Real Estate / REITs | -0.0319 | left out | left out | 76 | 6.3 | left out | 0.46 | -0.46 | no verdict |
| sector: Retail / Consumer | -0.0021 | left out | left out | 76 | 6.3 | left out | 0.45 | -0.04 | no verdict |
| sector: Technology / Software | -0.0150 | left out | left out | 76 | 6.3 | left out | 0.45 | -0.28 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.1579 | left out | left out | 1 | 0.0 | left out | 0.00 | - | no verdict |
| sector-neutral | +0.0033 | left out | left out | 76 | 6.3 | left out | 0.50 | 0.10 | no verdict |
| size-neutral | +0.0053 | left out | left out | 76 | 6.3 | left out | 0.43 | 0.16 | no verdict |

Names left out of the sector-neutral figure: 152; of the size-neutral: 738.

## 9. Coverage

All: 39572 of 40400 name-months have a value (98.0%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6002 | 5889 | 98.1 |
| Biotech / Pharma | 1318 | 1298 | 98.5 |
| Energy | 1798 | 1757 | 97.7 |
| General | 1883 | 1844 | 97.9 |
| Healthcare Services | 2288 | 2246 | 98.2 |
| Industrials / Materials | 9806 | 9603 | 97.9 |
| Real Estate / REITs | 3693 | 3617 | 97.9 |
| Retail / Consumer | 6012 | 5899 | 98.1 |
| Technology / Software | 4630 | 4517 | 97.6 |
| Telecom / Media | 1093 | 1067 | 97.6 |
| Utilities | 1675 | 1637 | 97.7 |

Lowest months: 2016-01-04: 0.0%; 2016-02-01: 0.0%; 2016-12-01: 99.5%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 2 (2016-01, 2016-02).

Names the price door refused: 0 (no price file: 0; any other reason: 0).

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha -0.250% a hold; CMA -0.046; HML -0.005; Mkt-RF +0.298; Mom -0.088; RMW +0.064; SMB +0.080. R squared 0.396, 99 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

