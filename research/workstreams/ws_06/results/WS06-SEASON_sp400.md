# WS06-SEASON on sp400

Workstream ws-06. Inputs: prices. Lag rule: the closes up to the as-of day, the prior month's last trading day; nothing later is handed over. Expected sign: 1. Reference: Heston and Sadka (2008), Journal of Financial Economics 87(2).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit d23b6f6dcebe28839342428cbda5cdf784c6617d, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp400.parquet, SHA-256 1f62bbc887dbadd11e951d5b0f9fb68ad55b3369c8eeb78a1796f3994ac319b2; the run is on 40400 member months in 101 months.

## Registered, and the S&P 400's clause

Registry entry WS06-SEASON (ws_06.yaml, at commit d23b6f6): tier A, predicted sign +1, noise seed 6000103.

**The S&P 400's clause (PROGRAM.md Section 6.4). On the predicted side: NO.** The headline mean rank IC at 21 trading days in this index is -0.0275; the feature's predicted sign is +1. For promotion PROGRAM.md Section 6.4 asks of the S&P 400 that the feature does not reverse: its headline mean IC is on the predicted side, judged by its sign; its bars are shown, and no verdict for promotion is taken from them.

The verdict at the registered tier is the S&P 500's alone: it is in the S&P 500's report, and none is given here. Promotion is that section's.

The FDR step's input is not given here: the FDR step's test is the entry's S&P 500 headline (PROGRAM.md Section 6.4): its input is in the S&P 500's report.

Run 1 of WS06-SEASON in the sp400.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | -0.0275 | -2.09 | -2.09 | 88 | 88.0 | 1.99 | 2.18 | 0.44 | -0.77 | no verdict |
| 63 trading days | -0.0075 | left out | left out | 84 | 28.0 | left out | left out | 0.49 | -0.22 | no verdict |
| 126 trading days | +0.0036 | left out | left out | 77 | 12.8 | left out | left out | 0.52 | 0.10 | no verdict |
| 252 trading days | +0.0041 | left out | left out | 65 | 5.4 | left out | left out | 0.52 | 0.11 | no verdict |

In the S&P 400's report this table gives no verdict: the verdict at the registered tier is the S&P 500's alone (PROGRAM.md Section 6.4), and the S&P 400's clause is above.

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC -0.0246 at 21 trading days, t -1.87, 88 dates.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 6000103. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | -2.09 | 1.99 | 2.18 (2.11 to 2.23) | 6.02% | 7.17% | 4000 | no |
| 21 | by split: discovery | -2.94 | 2.00 | 2.12 (2.05 to 2.21) | 0.85% | 6.28% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 0.35 | 2.04 | 2.22 (2.15 to 2.30) | 75.50% | 7.10% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | -3.18 | 1.99 | 2.19 (2.15 to 2.25) | 0.33% | 7.47% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (27 dates) | -2.73 | 2.06 | 2.02 (1.96 to 2.10) | 1.05% | 4.70% | 4000 | yes |
| 126 | the fixed offset (12 dates) | -1.61 | 2.20 | 2.11 (2.02 to 2.20) | 11.97% | 4.23% | 4000 | no |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | -2.09 | 2.88 | 3.06 (3.01 to 3.15) | 5.75% | 0.92% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2017-04 | 27 | -0.0516 | -2.73 | 2.06 | yes |
| 63 | 1 | 2017-02 | 29 | +0.0254 | 1.30 | - | no verdict |
| 63 | 2 | 2017-03 | 28 | +0.0011 | 0.04 | - | no verdict |
| 126 | 0 (fixed) | 2017-07 | 12 | -0.0501 | -1.61 | 2.20 | no |
| 126 | 1 | 2017-02 | 13 | -0.0052 | -0.15 | - | no verdict |
| 126 | 2 | 2017-03 | 13 | -0.0149 | -0.35 | - | no verdict |
| 126 | 3 | 2017-04 | 13 | +0.0421 | 1.64 | - | no verdict |
| 126 | 4 | 2017-05 | 14 | +0.0474 | 2.28 | - | no verdict |
| 126 | 5 | 2017-06 | 12 | -0.0058 | -0.14 | - | no verdict |
| 252 | 0 (fixed) | 2018-01 | 5 | -0.0117 | - | - | figures only |
| 252 | 1 | 2017-02 | 6 | +0.0372 | - | - | figures only |
| 252 | 2 | 2017-03 | 6 | -0.0300 | - | - | figures only |
| 252 | 3 | 2017-04 | 6 | +0.0190 | - | - | figures only |
| 252 | 4 | 2017-05 | 6 | +0.0248 | - | - | figures only |
| 252 | 5 | 2017-06 | 6 | -0.0201 | - | - | figures only |
| 252 | 6 | 2017-07 | 5 | +0.0553 | - | - | figures only |
| 252 | 7 | 2017-08 | 5 | +0.0472 | - | - | figures only |
| 252 | 8 | 2017-09 | 5 | -0.0385 | - | - | figures only |
| 252 | 9 | 2017-10 | 5 | +0.0207 | - | - | figures only |
| 252 | 10 | 2017-11 | 5 | -0.0670 | - | - | figures only |
| 252 | 11 | 2017-12 | 5 | +0.0098 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | +0.37 | +0.02 | +0.07 | +0.01 | -0.46 | -0.83 | no |
| 63 | +0.06 | +0.11 | +0.15 | +0.14 | -0.46 | -0.52 | no |
| 126 | -0.24 | -0.15 | +0.08 | +0.51 | -0.21 | +0.04 | no |
| 252 | -0.17 | +0.28 | -0.10 | +0.71 | -0.71 | -0.53 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 1 of 88 (the top fifth's edge: 0); at 63 trading days 1 of 84 (the top fifth's edge: 0); at 126 trading days 0 of 77 (the top fifth's edge: 0); at 252 trading days 0 of 65 (the top fifth's edge: 0). In those months the names of one value are put in order by ticker, so the ticker decides which of them are in which fifth: read the fifths and the top fifth's rows with that in mind. The rank IC gives equal values one rank and is not touched.

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | -0.46 | -0.74 | 88 | 88 |
| 63 | -0.46 | -1.21 | 84 | 84 |
| 126 | -0.21 | -1.58 | 77 | 77 |
| 252 | -0.71 | -3.86 | 65 | 65 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | -0.0275 |
| 63 | -0.0075 |
| 126 | +0.0036 |
| 252 | +0.0041 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.792. Cost drag at 20 basis points a side: 3.80% a year (at 10 basis points a side: 1.90% a year).

Months in which equal values cross the edge of the top fifth: 0 of 88.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0371 (t -3.18, Newey-West t -3.18, bar 1.99, 88 dates). In the predicted direction: no (the feature's predicted sign: positive). Its own noise bar, 2.19, is shown beside it: no verdict is taken from it.
Measured on 88 months and 27113 name-months (308 names a month on average); the headline on 88 months and 34867 name-months (396 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0153 (84 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 84 months and 25839 name-months (308 names a month on average); the headline on 84 months and 33278 name-months (396 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0042 (77 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 77 months and 23613 name-months (307 names a month on average); the headline on 77 months and 30497 name-months (396 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0031 (65 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 65 months and 19780 name-months (304 names a month on average); the headline on 65 months and 25717 name-months (396 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0467 | -2.94 | -2.94 | 57 | 57.0 | 2.00 | 0.37 | -1.35 | the predicted sign: no |
| split: validation | +0.0077 | 0.35 | 0.35 | 31 | 31.0 | 2.04 | 0.58 | 0.22 | the predicted sign: yes |
| block: 2017-2019 | -0.0612 | -3.25 | -3.25 | 35 | 35.0 | 2.03 | 0.31 | -1.90 | no verdict: no noise bar |
| block: 2020-2022 | -0.0081 | -0.39 | -0.39 | 36 | 36.0 | 2.03 | 0.50 | -0.23 | no verdict: no noise bar |
| block: 2023-2025 | +0.0006 | 0.02 | 0.02 | 17 | 17.0 | 2.12 | 0.59 | 0.02 | no verdict: no noise bar |
| market: down | +0.0122 | 0.60 | 0.60 | 38 | 38.0 | 2.03 | 0.58 | 0.34 | no verdict: no noise bar |
| market: up | -0.0577 | -3.54 | -3.54 | 50 | 50.0 | 2.01 | 0.34 | -1.73 | no verdict: no noise bar |
| sector: Banks / Financials | -0.0149 | -0.66 | -0.66 | 88 | 88.0 | 1.99 | 0.40 | -0.24 | no verdict: no noise bar |
| sector: Biotech / Pharma | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Energy | -0.0120 | -0.30 | -0.30 | 40 | 40.0 | 2.02 | 0.47 | -0.17 | no verdict: no noise bar |
| sector: General | +0.0201 | 0.49 | 0.49 | 32 | 32.0 | 2.04 | 0.41 | 0.30 | no verdict: no noise bar |
| sector: Healthcare Services | -0.0226 | -0.93 | -0.93 | 82 | 82.0 | 1.99 | 0.41 | -0.35 | no verdict: no noise bar |
| sector: Industrials / Materials | -0.0146 | -0.95 | -0.95 | 88 | 88.0 | 1.99 | 0.43 | -0.35 | no verdict: no noise bar |
| sector: Real Estate / REITs | -0.0159 | -0.58 | -0.58 | 88 | 88.0 | 1.99 | 0.49 | -0.21 | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0018 | 0.10 | 0.10 | 88 | 88.0 | 1.99 | 0.48 | 0.04 | no verdict: no noise bar |
| sector: Technology / Software | -0.0153 | -0.87 | -0.87 | 88 | 88.0 | 1.99 | 0.45 | -0.32 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector-neutral | -0.0149 | -1.35 | -1.35 | 88 | 88.0 | 1.99 | 0.47 | -0.50 | no verdict: no noise bar |
| size-neutral | -0.0284 | -2.33 | -2.33 | 88 | 88.0 | 1.99 | 0.45 | -0.86 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 176; of the size-neutral: 798.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0184 | left out | left out | 55 | 18.3 | left out | 0.47 | -0.51 | no verdict |
| split: validation | +0.0134 | left out | left out | 29 | 9.7 | left out | 0.52 | 0.42 | no verdict |
| block: 2017-2019 | -0.0170 | left out | left out | 35 | 11.7 | left out | 0.46 | -0.52 | no verdict |
| block: 2020-2022 | -0.0071 | left out | left out | 34 | 11.3 | left out | 0.50 | -0.20 | no verdict |
| block: 2023-2025 | +0.0138 | left out | left out | 15 | 5.0 | left out | 0.53 | 0.36 | no verdict |
| market: down | +0.0054 | left out | left out | 33 | 11.0 | left out | 0.55 | 0.16 | no verdict |
| market: up | -0.0158 | left out | left out | 51 | 17.0 | left out | 0.45 | -0.46 | no verdict |
| sector: Banks / Financials | -0.0161 | left out | left out | 84 | 28.0 | left out | 0.46 | -0.26 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.0567 | left out | left out | 38 | 12.7 | left out | 0.42 | -0.91 | no verdict |
| sector: General | -0.0098 | left out | left out | 29 | 9.7 | left out | 0.41 | -0.12 | no verdict |
| sector: Healthcare Services | +0.0193 | left out | left out | 80 | 26.7 | left out | 0.53 | 0.28 | no verdict |
| sector: Industrials / Materials | -0.0224 | left out | left out | 84 | 28.0 | left out | 0.45 | -0.51 | no verdict |
| sector: Real Estate / REITs | +0.0191 | left out | left out | 84 | 28.0 | left out | 0.60 | 0.28 | no verdict |
| sector: Retail / Consumer | +0.0257 | left out | left out | 84 | 28.0 | left out | 0.63 | 0.62 | no verdict |
| sector: Technology / Software | +0.0057 | left out | left out | 84 | 28.0 | left out | 0.51 | 0.13 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | -0.0025 | left out | left out | 84 | 28.0 | left out | 0.52 | -0.09 | no verdict |
| size-neutral | -0.0108 | left out | left out | 84 | 28.0 | left out | 0.48 | -0.33 | no verdict |

Names left out of the sector-neutral figure: 168; of the size-neutral: 763.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0024 | left out | left out | 52 | 8.7 | left out | 0.52 | 0.07 | no verdict |
| split: validation | +0.0061 | left out | left out | 25 | 4.2 | left out | 0.52 | 0.18 | no verdict |
| block: 2017-2019 | +0.0046 | left out | left out | 35 | 5.8 | left out | 0.51 | 0.14 | no verdict |
| block: 2020-2022 | -0.0071 | left out | left out | 31 | 5.2 | left out | 0.48 | -0.20 | no verdict |
| block: 2023-2025 | +0.0305 | left out | left out | 11 | 1.8 | left out | 0.64 | 0.79 | no verdict |
| market: down | +0.0028 | left out | left out | 26 | 4.3 | left out | 0.50 | 0.07 | no verdict |
| market: up | +0.0040 | left out | left out | 51 | 8.5 | left out | 0.53 | 0.12 | no verdict |
| sector: Banks / Financials | +0.0045 | left out | left out | 77 | 12.8 | left out | 0.49 | 0.07 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.0465 | left out | left out | 34 | 5.7 | left out | 0.41 | -0.64 | no verdict |
| sector: General | +0.0683 | left out | left out | 21 | 3.5 | left out | 0.62 | 0.82 | no verdict |
| sector: Healthcare Services | +0.0403 | left out | left out | 75 | 12.5 | left out | 0.61 | 0.63 | no verdict |
| sector: Industrials / Materials | -0.0120 | left out | left out | 77 | 12.8 | left out | 0.47 | -0.28 | no verdict |
| sector: Real Estate / REITs | +0.0155 | left out | left out | 77 | 12.8 | left out | 0.58 | 0.30 | no verdict |
| sector: Retail / Consumer | +0.0250 | left out | left out | 77 | 12.8 | left out | 0.64 | 0.58 | no verdict |
| sector: Technology / Software | +0.0015 | left out | left out | 77 | 12.8 | left out | 0.44 | 0.03 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0067 | left out | left out | 77 | 12.8 | left out | 0.52 | 0.25 | no verdict |
| size-neutral | -0.0004 | left out | left out | 77 | 12.8 | left out | 0.56 | -0.01 | no verdict |

Names left out of the sector-neutral figure: 154; of the size-neutral: 697.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0063 | left out | left out | 45 | 3.8 | left out | 0.56 | 0.16 | no verdict |
| split: validation | -0.0010 | left out | left out | 20 | 1.7 | left out | 0.45 | -0.03 | no verdict |
| block: 2017-2019 | +0.0149 | left out | left out | 35 | 2.9 | left out | 0.57 | 0.46 | no verdict |
| block: 2020-2022 | -0.0060 | left out | left out | 24 | 2.0 | left out | 0.50 | -0.15 | no verdict |
| block: 2023-2025 | -0.0190 | left out | left out | 6 | 1.0 | left out | 0.33 | -0.58 | no verdict |
| market: down | -0.0085 | left out | left out | 18 | 1.5 | left out | 0.56 | -0.25 | no verdict |
| market: up | +0.0089 | left out | left out | 47 | 3.9 | left out | 0.51 | 0.25 | no verdict |
| sector: Banks / Financials | -0.0125 | left out | left out | 65 | 5.4 | left out | 0.49 | -0.19 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.0286 | left out | left out | 32 | 2.7 | left out | 0.62 | 0.38 | no verdict |
| sector: General | +0.0138 | left out | left out | 16 | 1.3 | left out | 0.69 | 0.28 | no verdict |
| sector: Healthcare Services | +0.0418 | left out | left out | 63 | 5.2 | left out | 0.60 | 0.73 | no verdict |
| sector: Industrials / Materials | -0.0062 | left out | left out | 65 | 5.4 | left out | 0.48 | -0.17 | no verdict |
| sector: Real Estate / REITs | +0.0044 | left out | left out | 65 | 5.4 | left out | 0.52 | 0.08 | no verdict |
| sector: Retail / Consumer | +0.0143 | left out | left out | 65 | 5.4 | left out | 0.60 | 0.30 | no verdict |
| sector: Technology / Software | -0.0133 | left out | left out | 65 | 5.4 | left out | 0.45 | -0.25 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0053 | left out | left out | 65 | 5.4 | left out | 0.52 | 0.19 | no verdict |
| size-neutral | +0.0008 | left out | left out | 65 | 5.4 | left out | 0.54 | 0.02 | no verdict |

Names left out of the sector-neutral figure: 130; of the size-neutral: 588.

## 9. Coverage

All: 34871 of 40400 name-months have a value (86.3%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6002 | 5258 | 87.6 |
| Biotech / Pharma | 1318 | 1176 | 89.2 |
| Energy | 1798 | 1509 | 83.9 |
| General | 1883 | 1609 | 85.4 |
| Healthcare Services | 2288 | 2037 | 89.0 |
| Industrials / Materials | 9806 | 8469 | 86.4 |
| Real Estate / REITs | 3693 | 3163 | 85.6 |
| Retail / Consumer | 6012 | 5225 | 86.9 |
| Technology / Software | 4630 | 3896 | 84.1 |
| Telecom / Media | 1093 | 925 | 84.6 |
| Utilities | 1675 | 1428 | 85.3 |

Lowest months: 2016-01-04: 0.0%; 2016-02-01: 0.0%; 2016-03-01: 0.0%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 13 (2016-01, 2016-02, 2016-03, 2016-04, 2016-05, 2016-06, 2016-07, 2016-08, 2016-09, 2016-10, 2016-11, 2016-12, 2017-01).

Names the price door refused: 0 (no price file: 0; any other reason: 0).

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha -0.504% a hold; CMA +0.097; HML -0.086; Mkt-RF +0.096; Mom +0.080; RMW -0.170; SMB -0.094. R squared 0.188, 88 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

