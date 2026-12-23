# WS06-LOWVOL on sp400

Workstream ws-06. Inputs: prices. Lag rule: the closes up to the as-of day, the prior month's last trading day; nothing later is handed over. Expected sign: 1. Reference: Baker, Bradley and Wurgler (2011), Financial Analysts Journal 67(1).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit 1fce829db35eb28654229bdc4bfc427af9dcb048, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp400.parquet, SHA-256 1f62bbc887dbadd11e951d5b0f9fb68ad55b3369c8eeb78a1796f3994ac319b2; the run is on 40400 member months in 101 months.

## Registered, and the S&P 400's clause

Registry entry WS06-LOWVOL (ws_06.yaml, at commit 1fce829): tier A, predicted sign +1, noise seed 6000102.

**The S&P 400's clause (PROGRAM.md Section 6.4). On the predicted side: YES.** The headline mean rank IC at 21 trading days in this index is +0.0132; the feature's predicted sign is +1. For promotion PROGRAM.md Section 6.4 asks of the S&P 400 that the feature does not reverse: its headline mean IC is on the predicted side, judged by its sign; its bars are shown, and no verdict for promotion is taken from them.

The verdict at the registered tier is the S&P 500's alone: it is in the S&P 500's report, and none is given here. Promotion is that section's.

The FDR step's input is not given here: the FDR step's test is the entry's S&P 500 headline (PROGRAM.md Section 6.4): its input is in the S&P 500's report.

Run 1 of WS06-LOWVOL in the sp400.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0132 | 0.56 | 0.56 | 88 | 88.0 | 1.99 | 2.22 | 0.51 | 0.21 | no verdict |
| 63 trading days | +0.0073 | left out | left out | 84 | 28.0 | left out | left out | 0.58 | 0.12 | no verdict |
| 126 trading days | +0.0082 | left out | left out | 77 | 12.8 | left out | left out | 0.53 | 0.13 | no verdict |
| 252 trading days | +0.0172 | left out | left out | 65 | 5.4 | left out | left out | 0.57 | 0.24 | no verdict |

In the S&P 400's report this table gives no verdict: the verdict at the registered tier is the S&P 500's alone (PROGRAM.md Section 6.4), and the S&P 400's clause is above.

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0079 at 21 trading days, t 0.34, 88 dates.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 6000102. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.56 | 1.99 | 2.22 (2.16 to 2.28) | 60.48% | 7.35% | 4000 | no |
| 21 | by split: discovery | -0.01 | 2.00 | 2.05 (1.99 to 2.12) | 99.10% | 5.45% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 0.96 | 2.04 | 2.25 (2.19 to 2.32) | 39.95% | 7.60% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 0.79 | 1.99 | 2.25 (2.17 to 2.31) | 48.23% | 8.18% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (27 dates) | -0.26 | 2.06 | 2.07 (2.01 to 2.14) | 80.05% | 5.08% | 4000 | no |
| 126 | the fixed offset (12 dates) | -0.15 | 2.20 | 2.11 (2.02 to 2.19) | 87.62% | 4.23% | 4000 | no |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.56 | 2.88 | 3.08 (3.00 to 3.15) | 60.78% | 0.84% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2017-04 | 27 | -0.0114 | -0.26 | 2.06 | no |
| 63 | 1 | 2017-02 | 29 | +0.0153 | 0.39 | - | no verdict |
| 63 | 2 | 2017-03 | 28 | +0.0169 | 0.44 | - | no verdict |
| 126 | 0 (fixed) | 2017-07 | 12 | -0.0099 | -0.15 | 2.20 | no |
| 126 | 1 | 2017-02 | 13 | +0.0280 | 0.46 | - | no verdict |
| 126 | 2 | 2017-03 | 13 | +0.0214 | 0.33 | - | no verdict |
| 126 | 3 | 2017-04 | 13 | +0.0071 | 0.10 | - | no verdict |
| 126 | 4 | 2017-05 | 14 | +0.0221 | 0.39 | - | no verdict |
| 126 | 5 | 2017-06 | 12 | -0.0247 | -0.38 | - | no verdict |
| 252 | 0 (fixed) | 2018-01 | 5 | +0.0595 | - | - | figures only |
| 252 | 1 | 2017-02 | 6 | +0.0507 | - | - | figures only |
| 252 | 2 | 2017-03 | 6 | +0.0422 | - | - | figures only |
| 252 | 3 | 2017-04 | 6 | +0.0228 | - | - | figures only |
| 252 | 4 | 2017-05 | 6 | +0.0218 | - | - | figures only |
| 252 | 5 | 2017-06 | 6 | -0.0178 | - | - | figures only |
| 252 | 6 | 2017-07 | 5 | -0.0341 | - | - | figures only |
| 252 | 7 | 2017-08 | 5 | -0.0175 | - | - | figures only |
| 252 | 8 | 2017-09 | 5 | -0.0472 | - | - | figures only |
| 252 | 9 | 2017-10 | 5 | -0.0335 | - | - | figures only |
| 252 | 10 | 2017-11 | 5 | +0.0885 | - | - | figures only |
| 252 | 11 | 2017-12 | 5 | +0.0643 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | +0.25 | +0.20 | -0.01 | -0.24 | -0.21 | -0.45 | no |
| 63 | +0.67 | +0.64 | +0.27 | -0.67 | -0.90 | -1.58 | falling |
| 126 | +1.32 | +1.07 | +0.80 | -1.24 | -1.94 | -3.26 | falling |
| 252 | +2.68 | +2.81 | +0.55 | -1.51 | -4.44 | -7.12 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 88 (the top fifth's edge: 0); at 63 trading days 0 of 84 (the top fifth's edge: 0); at 126 trading days 0 of 77 (the top fifth's edge: 0); at 252 trading days 0 of 65 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | -0.21 | -0.49 | 88 | 88 |
| 63 | -0.90 | -1.66 | 84 | 84 |
| 126 | -1.94 | -3.31 | 77 | 77 |
| 252 | -4.44 | -7.60 | 65 | 65 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0132 |
| 63 | +0.0073 |
| 126 | +0.0082 |
| 252 | +0.0172 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.072. Cost drag at 20 basis points a side: 0.35% a year (at 10 basis points a side: 0.17% a year).

Months in which equal values cross the edge of the top fifth: 0 of 88.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0157 (t 0.79, Newey-West t 0.79, bar 1.99, 88 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.25, is shown beside it: no verdict is taken from it.
Measured on 88 months and 27113 name-months (308 names a month on average); the headline on 88 months and 34867 name-months (396 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0047 (84 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 84 months and 25839 name-months (308 names a month on average); the headline on 84 months and 33278 name-months (396 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0049 (77 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 77 months and 23613 name-months (307 names a month on average); the headline on 77 months and 30497 name-months (396 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0094 (65 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 65 months and 19780 name-months (304 names a month on average); the headline on 65 months and 25717 name-months (396 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0003 | -0.01 | -0.01 | 57 | 57.0 | 2.00 | 0.47 | -0.01 | the predicted sign: no |
| split: validation | +0.0381 | 0.96 | 0.96 | 31 | 31.0 | 2.04 | 0.58 | 0.60 | the predicted sign: yes |
| block: 2017-2019 | +0.0498 | 1.48 | 1.48 | 35 | 35.0 | 2.03 | 0.57 | 0.87 | no verdict: no noise bar |
| block: 2020-2022 | -0.0200 | -0.51 | -0.51 | 36 | 36.0 | 2.03 | 0.44 | -0.29 | no verdict: no noise bar |
| block: 2023-2025 | +0.0083 | 0.14 | 0.14 | 17 | 17.0 | 2.12 | 0.53 | 0.12 | no verdict: no noise bar |
| market: down | +0.1696 | 7.08 | 7.08 | 38 | 38.0 | 2.03 | 0.82 | 3.98 | no verdict: no noise bar |
| market: up | -0.1056 | -3.86 | -3.86 | 50 | 50.0 | 2.01 | 0.28 | -1.89 | no verdict: no noise bar |
| sector: Banks / Financials | -0.0015 | -0.05 | -0.05 | 88 | 88.0 | 1.99 | 0.57 | -0.02 | no verdict: no noise bar |
| sector: Biotech / Pharma | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Energy | +0.0906 | 1.74 | 1.74 | 40 | 40.0 | 2.02 | 0.57 | 0.95 | no verdict: no noise bar |
| sector: General | +0.0628 | 1.28 | 1.28 | 32 | 32.0 | 2.04 | 0.62 | 0.78 | no verdict: no noise bar |
| sector: Healthcare Services | -0.0153 | -0.47 | -0.47 | 82 | 82.0 | 1.99 | 0.48 | -0.18 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0187 | 0.68 | 0.68 | 88 | 88.0 | 1.99 | 0.50 | 0.25 | no verdict: no noise bar |
| sector: Real Estate / REITs | +0.0215 | 0.64 | 0.64 | 88 | 88.0 | 1.99 | 0.56 | 0.24 | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0042 | 0.14 | 0.14 | 88 | 88.0 | 1.99 | 0.57 | 0.05 | no verdict: no noise bar |
| sector: Technology / Software | +0.0379 | 1.40 | 1.40 | 88 | 88.0 | 1.99 | 0.56 | 0.52 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector-neutral | +0.0150 | 0.69 | 0.69 | 88 | 88.0 | 1.99 | 0.53 | 0.26 | no verdict: no noise bar |
| size-neutral | +0.0070 | 0.31 | 0.31 | 88 | 88.0 | 1.99 | 0.51 | 0.12 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 176; of the size-neutral: 798.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0023 | left out | left out | 55 | 18.3 | left out | 0.56 | 0.03 | no verdict |
| split: validation | +0.0167 | left out | left out | 29 | 9.7 | left out | 0.62 | 0.34 | no verdict |
| block: 2017-2019 | +0.0954 | left out | left out | 35 | 11.7 | left out | 0.74 | 1.94 | no verdict |
| block: 2020-2022 | -0.0709 | left out | left out | 34 | 11.3 | left out | 0.44 | -1.04 | no verdict |
| block: 2023-2025 | -0.0213 | left out | left out | 15 | 5.0 | left out | 0.53 | -0.42 | no verdict |
| market: down | +0.1686 | left out | left out | 33 | 11.0 | left out | 0.94 | 4.48 | no verdict |
| market: up | -0.0972 | left out | left out | 51 | 17.0 | left out | 0.35 | -1.78 | no verdict |
| sector: Banks / Financials | -0.0313 | left out | left out | 84 | 28.0 | left out | 0.44 | -0.41 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.1571 | left out | left out | 38 | 12.7 | left out | 0.66 | 1.47 | no verdict |
| sector: General | +0.0102 | left out | left out | 29 | 9.7 | left out | 0.62 | 0.12 | no verdict |
| sector: Healthcare Services | +0.0127 | left out | left out | 80 | 26.7 | left out | 0.55 | 0.15 | no verdict |
| sector: Industrials / Materials | +0.0214 | left out | left out | 84 | 28.0 | left out | 0.56 | 0.31 | no verdict |
| sector: Real Estate / REITs | -0.0039 | left out | left out | 84 | 28.0 | left out | 0.57 | -0.04 | no verdict |
| sector: Retail / Consumer | -0.0107 | left out | left out | 84 | 28.0 | left out | 0.55 | -0.13 | no verdict |
| sector: Technology / Software | +0.0601 | left out | left out | 84 | 28.0 | left out | 0.65 | 0.92 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0161 | left out | left out | 84 | 28.0 | left out | 0.60 | 0.29 | no verdict |
| size-neutral | -0.0029 | left out | left out | 84 | 28.0 | left out | 0.55 | -0.05 | no verdict |

Names left out of the sector-neutral figure: 168; of the size-neutral: 763.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0048 | left out | left out | 52 | 8.7 | left out | 0.58 | 0.06 | no verdict |
| split: validation | +0.0153 | left out | left out | 25 | 4.2 | left out | 0.44 | 0.39 | no verdict |
| block: 2017-2019 | +0.1355 | left out | left out | 35 | 5.8 | left out | 0.77 | 3.08 | no verdict |
| block: 2020-2022 | -0.1123 | left out | left out | 31 | 5.2 | left out | 0.39 | -1.59 | no verdict |
| block: 2023-2025 | -0.0574 | left out | left out | 11 | 1.8 | left out | 0.18 | -2.16 | no verdict |
| market: down | +0.1616 | left out | left out | 26 | 4.3 | left out | 0.77 | 3.48 | no verdict |
| market: up | -0.0701 | left out | left out | 51 | 8.5 | left out | 0.41 | -1.16 | no verdict |
| sector: Banks / Financials | -0.0728 | left out | left out | 77 | 12.8 | left out | 0.38 | -1.04 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.2395 | left out | left out | 34 | 5.7 | left out | 0.74 | 2.35 | no verdict |
| sector: General | +0.0498 | left out | left out | 21 | 3.5 | left out | 0.52 | 0.59 | no verdict |
| sector: Healthcare Services | +0.0414 | left out | left out | 75 | 12.5 | left out | 0.55 | 0.49 | no verdict |
| sector: Industrials / Materials | +0.0408 | left out | left out | 77 | 12.8 | left out | 0.60 | 0.59 | no verdict |
| sector: Real Estate / REITs | +0.0011 | left out | left out | 77 | 12.8 | left out | 0.57 | 0.01 | no verdict |
| sector: Retail / Consumer | -0.0201 | left out | left out | 77 | 12.8 | left out | 0.55 | -0.25 | no verdict |
| sector: Technology / Software | +0.0988 | left out | left out | 77 | 12.8 | left out | 0.75 | 1.44 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0259 | left out | left out | 77 | 12.8 | left out | 0.69 | 0.47 | no verdict |
| size-neutral | -0.0053 | left out | left out | 77 | 12.8 | left out | 0.49 | -0.09 | no verdict |

Names left out of the sector-neutral figure: 154; of the size-neutral: 697.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0155 | left out | left out | 45 | 3.8 | left out | 0.62 | 0.18 | no verdict |
| split: validation | +0.0211 | left out | left out | 20 | 1.7 | left out | 0.45 | 0.62 | no verdict |
| block: 2017-2019 | +0.1440 | left out | left out | 35 | 2.9 | left out | 0.80 | 2.77 | no verdict |
| block: 2020-2022 | -0.1526 | left out | left out | 24 | 2.0 | left out | 0.33 | -1.95 | no verdict |
| block: 2023-2025 | -0.0430 | left out | left out | 6 | 1.0 | left out | 0.17 | -2.79 | no verdict |
| market: down | +0.1945 | left out | left out | 18 | 1.5 | left out | 0.83 | 3.67 | no verdict |
| market: up | -0.0507 | left out | left out | 47 | 3.9 | left out | 0.47 | -0.72 | no verdict |
| sector: Banks / Financials | -0.0545 | left out | left out | 65 | 5.4 | left out | 0.43 | -0.70 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.3223 | left out | left out | 32 | 2.7 | left out | 0.78 | 3.17 | no verdict |
| sector: General | +0.0339 | left out | left out | 16 | 1.3 | left out | 0.56 | 0.52 | no verdict |
| sector: Healthcare Services | +0.0553 | left out | left out | 63 | 5.2 | left out | 0.70 | 0.61 | no verdict |
| sector: Industrials / Materials | +0.0681 | left out | left out | 65 | 5.4 | left out | 0.69 | 0.93 | no verdict |
| sector: Real Estate / REITs | +0.0101 | left out | left out | 65 | 5.4 | left out | 0.52 | 0.13 | no verdict |
| sector: Retail / Consumer | -0.0013 | left out | left out | 65 | 5.4 | left out | 0.51 | -0.02 | no verdict |
| sector: Technology / Software | +0.1137 | left out | left out | 65 | 5.4 | left out | 0.74 | 1.39 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0501 | left out | left out | 65 | 5.4 | left out | 0.74 | 0.80 | no verdict |
| size-neutral | -0.0050 | left out | left out | 65 | 5.4 | left out | 0.52 | -0.08 | no verdict |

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

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha -0.094% a hold; CMA +0.004; HML -0.047; Mkt-RF -0.296; Mom +0.184; RMW +0.102; SMB -0.310. R squared 0.751, 88 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

