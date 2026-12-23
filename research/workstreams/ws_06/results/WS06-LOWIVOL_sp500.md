# WS06-LOWIVOL on sp500

Workstream ws-06. Inputs: prices, spy_closes. Lag rule: the closes up to the as-of day, the prior month's last trading day; nothing later is handed over. Expected sign: 1. Reference: Ang, Hodrick, Xing and Zhang (2006), Journal of Finance 61(1).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit 7f9fe1b6f509d9d568749dadb7eb47bf21cccf8a, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp500.parquet, SHA-256 ce1b48fe9a4d7c7bc93e998e4996bdfa8938cb9227f1fa1b97a30e949a549e49; the run is on 50953 member months in 101 months.
The lab's table spy_closes was handed to the feature: SPY.json, SHA-256 96a28b28a910bc9f68962448dcf25808dea15db68727387cd32ed33291336ddc. A known limit: SPY's closes are total-return closes: its dividends are in it, and a feature's own closes (split-adjusted) have none in them. An adjusted close is moved by every later dividend, so a feature reads the changes of this series and never its level.

## Registered, and the verdict at the registered tier

Registry entry WS06-LOWIVOL (ws_06.yaml, at commit 7f9fe1b): tier B, predicted sign +1, noise seed 6000111.

**The verdict at the registered tier (Tier B, both bars at 0.5%): NOT SHOWN.** The headline rank IC at 21 trading days, on every month, held to both bars at 0.5%: t 0.71; Student's bar 2.87; noise bar 3.28, from 20000 sticky noise features.

The headline is judged in the S&P 500 (PROGRAM.md Section 6.4): this is the figure the tier's bar is asked of. Promotion is that section's: this verdict is one of the things it asks.

The FDR step's input (no verdict is taken from it): p = 0.5415, the larger of the Student's p (0.4772) and the share of the 20000 noise features at or beyond its |t| (0.5415). PROGRAM.md Section 6.4.

Run 1 of WS06-LOWIVOL in the sp500.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0122 | 0.71 | 0.71 | 100 | 100.0 | 1.98 | 2.27 | 0.51 | 0.25 | no |
| 63 trading days | +0.0094 | left out | left out | 96 | 32.0 | left out | left out | 0.58 | 0.19 | no verdict |
| 126 trading days | +0.0104 | left out | left out | 89 | 14.8 | left out | left out | 0.56 | 0.20 | no verdict |
| 252 trading days | +0.0217 | left out | left out | 77 | 6.4 | left out | left out | 0.68 | 0.43 | no verdict |

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0119 at 21 trading days, t 0.70, 100 dates. The price-only door refused 6 name(s): ACE: no price file; DISCK: no price file; FOX: no price file; GOOG: no price file; NWS: no price file; UA: no price file.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 6000111. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.71 | 1.98 | 2.27 (2.20 to 2.34) | 53.70% | 8.55% | 4000 | no |
| 21 | by split: discovery | -0.02 | 2.00 | 2.28 (2.23 to 2.35) | 98.92% | 9.12% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 1.45 | 2.04 | 2.15 (2.09 to 2.20) | 19.12% | 6.38% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 1.41 | 1.98 | 2.44 (2.36 to 2.53) | 25.05% | 11.12% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (31 dates) | 0.49 | 2.04 | 2.33 (2.25 to 2.40) | 68.62% | 8.72% | 4000 | no |
| 126 | the fixed offset (14 dates) | -0.31 | 2.16 | 2.26 (2.19 to 2.32) | 78.05% | 6.10% | 4000 | no |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.71 | 2.87 | 3.28 (3.20 to 3.37) | 54.15% | 1.39% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-04 | 31 | +0.0153 | 0.49 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | +0.0095 | 0.33 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | +0.0035 | 0.12 | - | no verdict |
| 126 | 0 (fixed) | 2016-07 | 14 | -0.0136 | -0.31 | 2.16 | no |
| 126 | 1 | 2016-02 | 15 | +0.0192 | 0.39 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | +0.0302 | 0.59 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | +0.0241 | 0.50 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | +0.0142 | 0.33 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | -0.0152 | -0.30 | - | no verdict |
| 252 | 0 (fixed) | 2017-01 | 6 | +0.0893 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | +0.0383 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | +0.0248 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | +0.0165 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | -0.0029 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | -0.0204 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | -0.0190 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | -0.0399 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | +0.0053 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | +0.0239 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | +0.0733 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | +0.0794 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | +0.18 | -0.01 | -0.01 | -0.14 | -0.01 | -0.19 | no |
| 63 | +0.31 | +0.18 | -0.17 | -0.12 | -0.19 | -0.50 | no |
| 126 | +0.75 | +0.29 | -0.30 | -0.29 | -0.46 | -1.21 | no |
| 252 | +1.19 | +0.90 | -0.51 | -0.81 | -0.76 | -1.95 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 100 (the top fifth's edge: 0); at 63 trading days 0 of 96 (the top fifth's edge: 0); at 126 trading days 0 of 89 (the top fifth's edge: 0); at 252 trading days 0 of 77 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | -0.01 | -0.10 | 100 | 100 |
| 63 | -0.19 | -0.58 | 96 | 96 |
| 126 | -0.46 | -1.31 | 89 | 89 |
| 252 | -0.76 | -3.24 | 77 | 77 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0122 |
| 63 | +0.0094 |
| 126 | +0.0104 |
| 252 | +0.0217 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.594. Cost drag at 10 basis points a side: 1.42% a year.

Months in which equal values cross the edge of the top fifth: 0 of 100.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0187 (t 1.41, Newey-West t 1.41, bar 1.98, 99 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.44, is shown beside it: no verdict is taken from it.
Measured on 99 months and 36230 name-months (366 names a month on average); the headline on 100 months and 49992 name-months (500 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0155 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 34694 name-months (365 names a month on average); the headline on 96 months and 47982 name-months (500 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0118 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 32000 name-months (364 names a month on average); the headline on 89 months and 44473 name-months (500 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0145 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 27462 name-months (361 names a month on average); the headline on 77 months and 38462 name-months (500 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0004 | -0.02 | -0.02 | 69 | 69.0 | 2.00 | 0.45 | -0.01 | the predicted sign: no |
| split: validation | +0.0403 | 1.45 | 1.45 | 31 | 31.0 | 2.04 | 0.65 | 0.90 | the predicted sign: yes |
| block: 2016-2018 | +0.0196 | 0.88 | 0.88 | 35 | 35.0 | 2.03 | 0.49 | 0.52 | no verdict: no noise bar |
| block: 2019-2021 | -0.0120 | -0.34 | -0.34 | 36 | 36.0 | 2.03 | 0.44 | -0.19 | no verdict: no noise bar |
| block: 2022-2024 | +0.0334 | 1.16 | 1.16 | 29 | 29.0 | 2.05 | 0.62 | 0.75 | no verdict: no noise bar |
| market: down | +0.1039 | 4.77 | 4.77 | 35 | 35.0 | 2.03 | 0.77 | 2.79 | no verdict: no noise bar |
| market: up | -0.0371 | -1.74 | -1.74 | 65 | 65.0 | 2.00 | 0.37 | -0.75 | no verdict: no noise bar |
| sector: Banks / Financials | -0.0073 | -0.26 | -0.26 | 100 | 100.0 | 1.98 | 0.49 | -0.09 | no verdict: no noise bar |
| sector: Biotech / Pharma | +0.0972 | 3.88 | 3.88 | 100 | 100.0 | 1.98 | 0.63 | 1.34 | no verdict: no noise bar |
| sector: Energy | -0.0047 | -0.14 | -0.14 | 100 | 100.0 | 1.98 | 0.52 | -0.05 | no verdict: no noise bar |
| sector: General | +0.0292 | 1.24 | 1.24 | 100 | 100.0 | 1.98 | 0.54 | 0.43 | no verdict: no noise bar |
| sector: Healthcare Services | +0.0122 | 0.50 | 0.50 | 100 | 100.0 | 1.98 | 0.46 | 0.17 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0132 | 0.65 | 0.65 | 100 | 100.0 | 1.98 | 0.59 | 0.23 | no verdict: no noise bar |
| sector: Real Estate / REITs | -0.0230 | -0.84 | -0.84 | 100 | 100.0 | 1.98 | 0.42 | -0.29 | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0261 | 1.16 | 1.16 | 100 | 100.0 | 1.98 | 0.57 | 0.40 | no verdict: no noise bar |
| sector: Technology / Software | +0.0021 | 0.10 | 0.10 | 100 | 100.0 | 1.98 | 0.48 | 0.03 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | -0.0404 | -1.57 | -1.57 | 100 | 100.0 | 1.98 | 0.46 | -0.54 | no verdict: no noise bar |
| sector-neutral | +0.0105 | 0.68 | 0.68 | 100 | 100.0 | 1.98 | 0.54 | 0.23 | no verdict: no noise bar |
| size-neutral | +0.0094 | 0.60 | 0.60 | 100 | 100.0 | 1.98 | 0.50 | 0.21 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 69; of the size-neutral: 953.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0014 | left out | left out | 67 | 22.3 | left out | 0.57 | -0.03 | no verdict |
| split: validation | +0.0344 | left out | left out | 29 | 9.7 | left out | 0.62 | 0.97 | no verdict |
| block: 2016-2018 | +0.0256 | left out | left out | 35 | 11.7 | left out | 0.57 | 0.70 | no verdict |
| block: 2019-2021 | -0.0294 | left out | left out | 34 | 11.3 | left out | 0.56 | -0.45 | no verdict |
| block: 2022-2024 | +0.0372 | left out | left out | 27 | 9.0 | left out | 0.63 | 1.02 | no verdict |
| market: down | +0.1135 | left out | left out | 28 | 9.3 | left out | 0.93 | 4.15 | no verdict |
| market: up | -0.0335 | left out | left out | 68 | 22.7 | left out | 0.44 | -0.66 | no verdict |
| sector: Banks / Financials | -0.0063 | left out | left out | 96 | 32.0 | left out | 0.57 | -0.08 | no verdict |
| sector: Biotech / Pharma | +0.1322 | left out | left out | 96 | 32.0 | left out | 0.70 | 1.93 | no verdict |
| sector: Energy | -0.0085 | left out | left out | 96 | 32.0 | left out | 0.55 | -0.09 | no verdict |
| sector: General | +0.0254 | left out | left out | 96 | 32.0 | left out | 0.53 | 0.35 | no verdict |
| sector: Healthcare Services | -0.0025 | left out | left out | 96 | 32.0 | left out | 0.46 | -0.04 | no verdict |
| sector: Industrials / Materials | +0.0043 | left out | left out | 96 | 32.0 | left out | 0.54 | 0.07 | no verdict |
| sector: Real Estate / REITs | -0.0620 | left out | left out | 96 | 32.0 | left out | 0.41 | -0.77 | no verdict |
| sector: Retail / Consumer | +0.0214 | left out | left out | 96 | 32.0 | left out | 0.57 | 0.30 | no verdict |
| sector: Technology / Software | +0.0078 | left out | left out | 96 | 32.0 | left out | 0.53 | 0.15 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0608 | left out | left out | 96 | 32.0 | left out | 0.39 | -0.89 | no verdict |
| sector-neutral | +0.0070 | left out | left out | 96 | 32.0 | left out | 0.56 | 0.16 | no verdict |
| size-neutral | +0.0043 | left out | left out | 96 | 32.0 | left out | 0.59 | 0.10 | no verdict |

Names left out of the sector-neutral figure: 67; of the size-neutral: 922.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0002 | left out | left out | 64 | 10.7 | left out | 0.58 | 0.00 | no verdict |
| split: validation | +0.0367 | left out | left out | 25 | 4.2 | left out | 0.52 | 1.34 | no verdict |
| block: 2016-2018 | +0.0387 | left out | left out | 35 | 5.8 | left out | 0.60 | 1.01 | no verdict |
| block: 2019-2021 | -0.0414 | left out | left out | 31 | 5.2 | left out | 0.58 | -0.57 | no verdict |
| block: 2022-2024 | +0.0372 | left out | left out | 23 | 3.8 | left out | 0.48 | 1.31 | no verdict |
| market: down | +0.1284 | left out | left out | 19 | 3.2 | left out | 0.89 | 5.04 | no verdict |
| market: up | -0.0216 | left out | left out | 70 | 11.7 | left out | 0.47 | -0.40 | no verdict |
| sector: Banks / Financials | -0.0048 | left out | left out | 89 | 14.8 | left out | 0.56 | -0.05 | no verdict |
| sector: Biotech / Pharma | +0.2047 | left out | left out | 89 | 14.8 | left out | 0.83 | 3.33 | no verdict |
| sector: Energy | +0.0463 | left out | left out | 89 | 14.8 | left out | 0.58 | 0.49 | no verdict |
| sector: General | +0.0185 | left out | left out | 89 | 14.8 | left out | 0.55 | 0.24 | no verdict |
| sector: Healthcare Services | -0.0131 | left out | left out | 89 | 14.8 | left out | 0.44 | -0.21 | no verdict |
| sector: Industrials / Materials | -0.0005 | left out | left out | 89 | 14.8 | left out | 0.57 | -0.01 | no verdict |
| sector: Real Estate / REITs | -0.1015 | left out | left out | 89 | 14.8 | left out | 0.36 | -1.32 | no verdict |
| sector: Retail / Consumer | +0.0236 | left out | left out | 89 | 14.8 | left out | 0.58 | 0.31 | no verdict |
| sector: Technology / Software | -0.0001 | left out | left out | 89 | 14.8 | left out | 0.56 | -0.00 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0940 | left out | left out | 89 | 14.8 | left out | 0.39 | -1.41 | no verdict |
| sector-neutral | +0.0068 | left out | left out | 89 | 14.8 | left out | 0.63 | 0.14 | no verdict |
| size-neutral | +0.0012 | left out | left out | 89 | 14.8 | left out | 0.55 | 0.03 | no verdict |

Names left out of the sector-neutral figure: 64; of the size-neutral: 871.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0148 | left out | left out | 57 | 4.8 | left out | 0.67 | 0.26 | no verdict |
| split: validation | +0.0412 | left out | left out | 20 | 1.7 | left out | 0.70 | 1.75 | no verdict |
| block: 2016-2018 | +0.0749 | left out | left out | 35 | 2.9 | left out | 0.71 | 2.04 | no verdict |
| block: 2019-2021 | -0.0674 | left out | left out | 24 | 2.0 | left out | 0.62 | -0.98 | no verdict |
| block: 2022-2024 | +0.0370 | left out | left out | 18 | 1.5 | left out | 0.67 | 1.51 | no verdict |
| market: down | +0.1095 | left out | left out | 13 | 1.1 | left out | 1.00 | 5.46 | no verdict |
| market: up | +0.0038 | left out | left out | 64 | 5.3 | left out | 0.61 | 0.07 | no verdict |
| sector: Banks / Financials | +0.0087 | left out | left out | 77 | 6.4 | left out | 0.58 | 0.10 | no verdict |
| sector: Biotech / Pharma | +0.2565 | left out | left out | 77 | 6.4 | left out | 0.90 | 4.28 | no verdict |
| sector: Energy | +0.1192 | left out | left out | 77 | 6.4 | left out | 0.75 | 1.40 | no verdict |
| sector: General | +0.0433 | left out | left out | 77 | 6.4 | left out | 0.60 | 0.57 | no verdict |
| sector: Healthcare Services | -0.0056 | left out | left out | 77 | 6.4 | left out | 0.48 | -0.10 | no verdict |
| sector: Industrials / Materials | +0.0026 | left out | left out | 77 | 6.4 | left out | 0.57 | 0.05 | no verdict |
| sector: Real Estate / REITs | -0.1213 | left out | left out | 77 | 6.4 | left out | 0.27 | -1.64 | no verdict |
| sector: Retail / Consumer | +0.0332 | left out | left out | 77 | 6.4 | left out | 0.60 | 0.46 | no verdict |
| sector: Technology / Software | -0.0318 | left out | left out | 77 | 6.4 | left out | 0.47 | -0.62 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.1168 | left out | left out | 77 | 6.4 | left out | 0.30 | -1.79 | no verdict |
| sector-neutral | +0.0127 | left out | left out | 77 | 6.4 | left out | 0.62 | 0.28 | no verdict |
| size-neutral | +0.0068 | left out | left out | 77 | 6.4 | left out | 0.51 | 0.16 | no verdict |

Names left out of the sector-neutral figure: 57; of the size-neutral: 776.

## 9. Coverage

All: 49998 of 50953 name-months have a value (98.1%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6327 | 6267 | 99.1 |
| Biotech / Pharma | 2683 | 2658 | 99.1 |
| Energy | 2698 | 2660 | 98.6 |
| General | 2309 | 2287 | 99.0 |
| Healthcare Services | 3307 | 3278 | 99.1 |
| Industrials / Materials | 10102 | 10007 | 99.1 |
| Real Estate / REITs | 3074 | 3049 | 99.2 |
| Retail / Consumer | 8684 | 8516 | 98.1 |
| Technology / Software | 6925 | 6763 | 97.7 |
| Telecom / Media | 1695 | 1473 | 86.9 |
| Utilities | 3002 | 2971 | 99.0 |

Lowest months: 2016-01-04: 0.0%; 2019-04-01: 98.8%; 2019-07-01: 98.8%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 1 (2016-01).

Names the price door refused: 6 (no price file: 6; any other reason: 0). ACE: no price file. DISCK: no price file. FOX: no price file. GOOG: no price file. NWS: no price file. UA: no price file.

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.003% a hold; CMA +0.024; HML -0.092; Mkt-RF -0.079; Mom +0.195; RMW +0.206; SMB -0.103. R squared 0.681, 100 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

