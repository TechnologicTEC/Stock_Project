# WS06-HIGH52 on sp400

Workstream ws-06. Inputs: prices. Lag rule: the closes up to the as-of day, the prior month's last trading day; nothing later is handed over. Expected sign: 1. Reference: George and Hwang (2004), Journal of Finance 59(5).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit c4407ca0eb0e2ae8a1c8368789c8f2c58cba1514, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp400.parquet, SHA-256 1f62bbc887dbadd11e951d5b0f9fb68ad55b3369c8eeb78a1796f3994ac319b2; the run is on 40400 member months in 101 months.

## Registered, and the S&P 400's clause

Registry entry WS06-HIGH52 (ws_06.yaml, at commit c4407ca): tier A, predicted sign +1, noise seed 6000104.

**The S&P 400's clause (PROGRAM.md Section 6.4). On the predicted side: YES.** The headline mean rank IC at 21 trading days in this index is +0.0086; the feature's predicted sign is +1. For promotion PROGRAM.md Section 6.4 asks of the S&P 400 that the feature does not reverse: its headline mean IC is on the predicted side, judged by its sign; its bars are shown, and no verdict for promotion is taken from them.

The verdict at the registered tier is the S&P 500's alone: it is in the S&P 500's report, and none is given here. Promotion is that section's.

The FDR step's input is not given here: the FDR step's test is the entry's S&P 500 headline (PROGRAM.md Section 6.4): its input is in the S&P 500's report.

Run 1 of WS06-HIGH52 in the sp400.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0086 | 0.38 | 0.38 | 88 | 88.0 | 1.99 | 2.20 | 0.58 | 0.14 | no verdict |
| 63 trading days | +0.0048 | left out | left out | 84 | 28.0 | left out | left out | 0.60 | 0.09 | no verdict |
| 126 trading days | +0.0106 | left out | left out | 77 | 12.8 | left out | left out | 0.58 | 0.21 | no verdict |
| 252 trading days | +0.0112 | left out | left out | 65 | 5.4 | left out | left out | 0.63 | 0.19 | no verdict |

In the S&P 400's report this table gives no verdict: the verdict at the registered tier is the S&P 500's alone (PROGRAM.md Section 6.4), and the S&P 400's clause is above.

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0097 at 21 trading days, t 0.43, 88 dates.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 6000104. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.38 | 1.99 | 2.20 (2.13 to 2.27) | 71.75% | 7.35% | 4000 | no |
| 21 | by split: discovery | 0.12 | 2.00 | 2.17 (2.11 to 2.22) | 91.25% | 7.20% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 0.47 | 2.04 | 2.17 (2.11 to 2.25) | 68.27% | 6.42% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 0.61 | 1.99 | 2.27 (2.21 to 2.34) | 58.40% | 8.80% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (27 dates) | -0.34 | 2.06 | 2.08 (2.02 to 2.14) | 74.08% | 5.33% | 4000 | no |
| 126 | the fixed offset (12 dates) | -0.31 | 2.20 | 2.17 (2.12 to 2.25) | 74.72% | 4.85% | 4000 | no |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.38 | 2.88 | 3.11 (3.03 to 3.19) | 72.11% | 0.91% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2017-04 | 27 | -0.0128 | -0.34 | 2.06 | no |
| 63 | 1 | 2017-02 | 29 | +0.0117 | 0.32 | - | no verdict |
| 63 | 2 | 2017-03 | 28 | +0.0148 | 0.41 | - | no verdict |
| 126 | 0 (fixed) | 2017-07 | 12 | -0.0116 | -0.31 | 2.20 | no |
| 126 | 1 | 2017-02 | 13 | +0.0466 | 0.95 | - | no verdict |
| 126 | 2 | 2017-03 | 13 | +0.0355 | 0.60 | - | no verdict |
| 126 | 3 | 2017-04 | 13 | +0.0071 | 0.11 | - | no verdict |
| 126 | 4 | 2017-05 | 14 | +0.0090 | 0.20 | - | no verdict |
| 126 | 5 | 2017-06 | 12 | -0.0272 | -0.60 | - | no verdict |
| 252 | 0 (fixed) | 2018-01 | 5 | +0.0283 | - | - | figures only |
| 252 | 1 | 2017-02 | 6 | +0.0764 | - | - | figures only |
| 252 | 2 | 2017-03 | 6 | +0.0815 | - | - | figures only |
| 252 | 3 | 2017-04 | 6 | +0.0084 | - | - | figures only |
| 252 | 4 | 2017-05 | 6 | -0.0018 | - | - | figures only |
| 252 | 5 | 2017-06 | 6 | -0.0345 | - | - | figures only |
| 252 | 6 | 2017-07 | 5 | -0.0200 | - | - | figures only |
| 252 | 7 | 2017-08 | 5 | -0.0027 | - | - | figures only |
| 252 | 8 | 2017-09 | 5 | -0.0375 | - | - | figures only |
| 252 | 9 | 2017-10 | 5 | -0.0545 | - | - | figures only |
| 252 | 10 | 2017-11 | 5 | +0.0318 | - | - | figures only |
| 252 | 11 | 2017-12 | 5 | +0.0434 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | +0.34 | -0.07 | -0.11 | -0.02 | -0.14 | -0.48 | no |
| 63 | +0.86 | +0.03 | -0.32 | -0.20 | -0.36 | -1.22 | no |
| 126 | +1.57 | -0.13 | -0.50 | -0.05 | -0.89 | -2.46 | no |
| 252 | +2.54 | +0.91 | +0.24 | -1.39 | -2.25 | -4.79 | falling |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 88 (the top fifth's edge: 0); at 63 trading days 0 of 84 (the top fifth's edge: 0); at 126 trading days 0 of 77 (the top fifth's edge: 0); at 252 trading days 0 of 65 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | -0.14 | -0.42 | 88 | 88 |
| 63 | -0.36 | -1.11 | 84 | 84 |
| 126 | -0.89 | -2.26 | 77 | 77 |
| 252 | -2.25 | -5.40 | 65 | 65 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0086 |
| 63 | +0.0048 |
| 126 | +0.0106 |
| 252 | +0.0112 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.436. Cost drag at 20 basis points a side: 2.09% a year (at 10 basis points a side: 1.05% a year).

Months in which equal values cross the edge of the top fifth: 0 of 88.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0100 (t 0.61, Newey-West t 0.61, bar 1.99, 88 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.27, is shown beside it: no verdict is taken from it.
Measured on 88 months and 27113 name-months (308 names a month on average); the headline on 88 months and 34867 name-months (396 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0062 (84 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 84 months and 25839 name-months (308 names a month on average); the headline on 84 months and 33278 name-months (396 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0190 (77 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 77 months and 23613 name-months (307 names a month on average); the headline on 77 months and 30497 name-months (396 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0099 (65 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 65 months and 19780 name-months (304 names a month on average); the headline on 65 months and 25717 name-months (396 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0032 | 0.12 | 0.12 | 57 | 57.0 | 2.00 | 0.53 | 0.05 | the predicted sign: yes |
| split: validation | +0.0185 | 0.47 | 0.47 | 31 | 31.0 | 2.04 | 0.68 | 0.29 | the predicted sign: yes |
| block: 2017-2019 | +0.0316 | 0.98 | 0.98 | 35 | 35.0 | 2.03 | 0.54 | 0.57 | no verdict: no noise bar |
| block: 2020-2022 | -0.0181 | -0.49 | -0.49 | 36 | 36.0 | 2.03 | 0.56 | -0.28 | no verdict: no noise bar |
| block: 2023-2025 | +0.0178 | 0.30 | 0.30 | 17 | 17.0 | 2.12 | 0.71 | 0.25 | no verdict: no noise bar |
| market: down | +0.1358 | 6.02 | 6.02 | 38 | 38.0 | 2.03 | 0.87 | 3.38 | no verdict: no noise bar |
| market: up | -0.0880 | -2.98 | -2.98 | 50 | 50.0 | 2.01 | 0.36 | -1.46 | no verdict: no noise bar |
| sector: Banks / Financials | -0.0065 | -0.22 | -0.22 | 88 | 88.0 | 1.99 | 0.51 | -0.08 | no verdict: no noise bar |
| sector: Biotech / Pharma | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Energy | +0.0221 | 0.45 | 0.45 | 40 | 40.0 | 2.02 | 0.53 | 0.24 | no verdict: no noise bar |
| sector: General | -0.0425 | -0.85 | -0.85 | 32 | 32.0 | 2.04 | 0.38 | -0.52 | no verdict: no noise bar |
| sector: Healthcare Services | -0.0103 | -0.32 | -0.32 | 82 | 82.0 | 1.99 | 0.48 | -0.12 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0133 | 0.55 | 0.55 | 88 | 88.0 | 1.99 | 0.55 | 0.20 | no verdict: no noise bar |
| sector: Real Estate / REITs | +0.0246 | 0.69 | 0.69 | 88 | 88.0 | 1.99 | 0.57 | 0.26 | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0061 | 0.23 | 0.23 | 88 | 88.0 | 1.99 | 0.55 | 0.09 | no verdict: no noise bar |
| sector: Technology / Software | +0.0014 | 0.05 | 0.05 | 88 | 88.0 | 1.99 | 0.53 | 0.02 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector-neutral | +0.0024 | 0.11 | 0.11 | 88 | 88.0 | 1.99 | 0.57 | 0.04 | no verdict: no noise bar |
| size-neutral | +0.0019 | 0.10 | 0.10 | 88 | 88.0 | 1.99 | 0.58 | 0.04 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 176; of the size-neutral: 798.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0116 | left out | left out | 55 | 18.3 | left out | 0.64 | 0.20 | no verdict |
| split: validation | -0.0081 | left out | left out | 29 | 9.7 | left out | 0.52 | -0.15 | no verdict |
| block: 2017-2019 | +0.0752 | left out | left out | 35 | 11.7 | left out | 0.74 | 1.65 | no verdict |
| block: 2020-2022 | -0.0721 | left out | left out | 34 | 11.3 | left out | 0.47 | -1.19 | no verdict |
| block: 2023-2025 | +0.0150 | left out | left out | 15 | 5.0 | left out | 0.53 | 0.31 | no verdict |
| market: down | +0.1069 | left out | left out | 33 | 11.0 | left out | 0.82 | 3.05 | no verdict |
| market: up | -0.0612 | left out | left out | 51 | 17.0 | left out | 0.45 | -1.05 | no verdict |
| sector: Banks / Financials | -0.0336 | left out | left out | 84 | 28.0 | left out | 0.51 | -0.44 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.0870 | left out | left out | 38 | 12.7 | left out | 0.61 | 1.15 | no verdict |
| sector: General | -0.0259 | left out | left out | 29 | 9.7 | left out | 0.48 | -0.30 | no verdict |
| sector: Healthcare Services | +0.0152 | left out | left out | 80 | 26.7 | left out | 0.54 | 0.18 | no verdict |
| sector: Industrials / Materials | -0.0007 | left out | left out | 84 | 28.0 | left out | 0.49 | -0.01 | no verdict |
| sector: Real Estate / REITs | +0.0380 | left out | left out | 84 | 28.0 | left out | 0.60 | 0.39 | no verdict |
| sector: Retail / Consumer | +0.0109 | left out | left out | 84 | 28.0 | left out | 0.56 | 0.17 | no verdict |
| sector: Technology / Software | +0.0146 | left out | left out | 84 | 28.0 | left out | 0.58 | 0.25 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | -0.0001 | left out | left out | 84 | 28.0 | left out | 0.62 | -0.00 | no verdict |
| size-neutral | -0.0058 | left out | left out | 84 | 28.0 | left out | 0.52 | -0.13 | no verdict |

Names left out of the sector-neutral figure: 168; of the size-neutral: 763.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0094 | left out | left out | 52 | 8.7 | left out | 0.62 | 0.15 | no verdict |
| split: validation | +0.0133 | left out | left out | 25 | 4.2 | left out | 0.52 | 0.50 | no verdict |
| block: 2017-2019 | +0.0999 | left out | left out | 35 | 5.8 | left out | 0.74 | 2.63 | no verdict |
| block: 2020-2022 | -0.0965 | left out | left out | 31 | 5.2 | left out | 0.39 | -1.72 | no verdict |
| block: 2023-2025 | +0.0289 | left out | left out | 11 | 1.8 | left out | 0.64 | 1.07 | no verdict |
| market: down | +0.1000 | left out | left out | 26 | 4.3 | left out | 0.81 | 2.84 | no verdict |
| market: up | -0.0349 | left out | left out | 51 | 8.5 | left out | 0.47 | -0.64 | no verdict |
| sector: Banks / Financials | -0.0676 | left out | left out | 77 | 12.8 | left out | 0.38 | -0.89 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.1231 | left out | left out | 34 | 5.7 | left out | 0.65 | 1.56 | no verdict |
| sector: General | +0.0715 | left out | left out | 21 | 3.5 | left out | 0.57 | 1.08 | no verdict |
| sector: Healthcare Services | +0.0388 | left out | left out | 75 | 12.5 | left out | 0.61 | 0.44 | no verdict |
| sector: Industrials / Materials | +0.0042 | left out | left out | 77 | 12.8 | left out | 0.58 | 0.07 | no verdict |
| sector: Real Estate / REITs | +0.0465 | left out | left out | 77 | 12.8 | left out | 0.62 | 0.50 | no verdict |
| sector: Retail / Consumer | +0.0153 | left out | left out | 77 | 12.8 | left out | 0.61 | 0.27 | no verdict |
| sector: Technology / Software | +0.0445 | left out | left out | 77 | 12.8 | left out | 0.66 | 0.76 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0018 | left out | left out | 77 | 12.8 | left out | 0.64 | 0.04 | no verdict |
| size-neutral | -0.0016 | left out | left out | 77 | 12.8 | left out | 0.48 | -0.04 | no verdict |

Names left out of the sector-neutral figure: 154; of the size-neutral: 697.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0003 | left out | left out | 45 | 3.8 | left out | 0.64 | 0.00 | no verdict |
| split: validation | +0.0355 | left out | left out | 20 | 1.7 | left out | 0.60 | 1.69 | no verdict |
| block: 2017-2019 | +0.1036 | left out | left out | 35 | 2.9 | left out | 0.80 | 2.92 | no verdict |
| block: 2020-2022 | -0.1460 | left out | left out | 24 | 2.0 | left out | 0.33 | -2.16 | no verdict |
| block: 2023-2025 | +0.1009 | left out | left out | 6 | 1.0 | left out | 0.83 | 4.30 | no verdict |
| market: down | +0.1323 | left out | left out | 18 | 1.5 | left out | 0.83 | 3.22 | no verdict |
| market: up | -0.0352 | left out | left out | 47 | 3.9 | left out | 0.55 | -0.58 | no verdict |
| sector: Banks / Financials | -0.1103 | left out | left out | 65 | 5.4 | left out | 0.31 | -1.49 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.2296 | left out | left out | 32 | 2.7 | left out | 0.81 | 2.92 | no verdict |
| sector: General | +0.1574 | left out | left out | 16 | 1.3 | left out | 0.69 | 2.32 | no verdict |
| sector: Healthcare Services | +0.1119 | left out | left out | 63 | 5.2 | left out | 0.68 | 1.16 | no verdict |
| sector: Industrials / Materials | -0.0290 | left out | left out | 65 | 5.4 | left out | 0.51 | -0.43 | no verdict |
| sector: Real Estate / REITs | +0.0566 | left out | left out | 65 | 5.4 | left out | 0.63 | 0.64 | no verdict |
| sector: Retail / Consumer | +0.0610 | left out | left out | 65 | 5.4 | left out | 0.77 | 0.97 | no verdict |
| sector: Technology / Software | +0.0475 | left out | left out | 65 | 5.4 | left out | 0.60 | 0.65 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0099 | left out | left out | 65 | 5.4 | left out | 0.71 | 0.17 | no verdict |
| size-neutral | -0.0126 | left out | left out | 65 | 5.4 | left out | 0.51 | -0.29 | no verdict |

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

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha -0.063% a hold; CMA -0.086; HML -0.020; Mkt-RF -0.193; Mom +0.340; RMW +0.064; SMB -0.182. R squared 0.726, 88 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

