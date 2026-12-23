# WS06-RESMOM on sp500

Workstream ws-06. Inputs: prices, spy_closes. Lag rule: the closes up to the as-of day, the prior month's last trading day; nothing later is handed over. Expected sign: 1. Reference: Blitz, Huij and Martens (2011), Journal of Empirical Finance 18(3).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit 2a63c6b69fd31a30e3f4e6696e27d6c783c24b75, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp500.parquet, SHA-256 ce1b48fe9a4d7c7bc93e998e4996bdfa8938cb9227f1fa1b97a30e949a549e49; the run is on 50953 member months in 101 months.
The lab's table spy_closes was handed to the feature: SPY.json, SHA-256 96a28b28a910bc9f68962448dcf25808dea15db68727387cd32ed33291336ddc. A known limit: SPY's closes are total-return closes: its dividends are in it, and a feature's own closes (split-adjusted) have none in them. An adjusted close is moved by every later dividend, so a feature reads the changes of this series and never its level.

## Registered, and the verdict at the registered tier

Registry entry WS06-RESMOM (ws_06.yaml, at commit 2a63c6b): tier B, predicted sign +1, noise seed 6000113.

**The verdict at the registered tier (Tier B, both bars at 0.5%): NOT SHOWN.** The headline rank IC at 21 trading days, on every month, held to both bars at 0.5%: t -0.32; Student's bar 2.91; noise bar 2.89, from 20000 sticky noise features.

The headline is judged in the S&P 500 (PROGRAM.md Section 6.4): this is the figure the tier's bar is asked of. Promotion is that section's: this verdict is one of the things it asks.

The FDR step's input (no verdict is taken from it): p = 0.7506, the larger of the Student's p (0.7471) and the share of the 20000 noise features at or beyond its |t| (0.7506). PROGRAM.md Section 6.4.

Run 1 of WS06-RESMOM in the sp500.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | -0.0083 | -0.32 | -0.32 | 64 | 64.0 | 2.00 | 2.03 | 0.48 | -0.14 | no |
| 63 trading days | -0.0137 | left out | left out | 60 | 20.0 | left out | left out | 0.50 | -0.27 | no verdict |
| 126 trading days | -0.0111 | left out | left out | 53 | 8.8 | left out | left out | 0.53 | -0.26 | no verdict |
| 252 trading days | -0.0256 | left out | left out | 41 | 3.4 | left out | left out | 0.44 | -0.67 | no verdict |

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC -0.0067 at 21 trading days, t -0.26, 64 dates. The price-only door refused 6 name(s): ACE: no price file; DISCK: no price file; FOX: no price file; GOOG: no price file; NWS: no price file; UA: no price file.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 6000113. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | -0.32 | 2.00 | 2.03 (1.96 to 2.11) | 75.55% | 5.35% | 4000 | no |
| 21 | by split: discovery | -1.00 | 2.04 | 2.04 (1.98 to 2.10) | 33.40% | 5.10% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 0.52 | 2.04 | 2.17 (2.10 to 2.21) | 65.12% | 6.40% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | -0.33 | 2.00 | 2.26 (2.17 to 2.34) | 78.12% | 8.00% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (19 dates) | -0.71 | 2.10 | 2.05 (1.98 to 2.11) | 47.73% | 4.32% | 4000 | no |
| 126 | the fixed offset (8 dates) | -1.36 | 2.36 | 2.17 (2.10 to 2.28) | 17.60% | 3.52% | 4000 | no |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | -0.32 | 2.91 | 2.89 (2.83 to 2.95) | 75.06% | 0.45% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2019-04 | 19 | -0.0254 | -0.71 | 2.10 | no |
| 63 | 1 | 2019-02 | 21 | +0.0111 | 0.28 | - | no verdict |
| 63 | 2 | 2019-03 | 20 | -0.0287 | -0.69 | - | no verdict |
| 126 | 0 (fixed) | 2019-07 | 8 | -0.0596 | -1.36 | 2.36 | no |
| 126 | 1 | 2019-02 | 9 | +0.0469 | 1.27 | - | no verdict |
| 126 | 2 | 2019-03 | 9 | -0.0005 | -0.01 | - | no verdict |
| 126 | 3 | 2019-04 | 9 | -0.0132 | -0.27 | - | no verdict |
| 126 | 4 | 2019-05 | 10 | +0.0154 | 0.29 | - | no verdict |
| 126 | 5 | 2019-06 | 8 | -0.0709 | -1.44 | - | no verdict |
| 252 | 0 (fixed) | 2020-01 | 3 | -0.0247 | - | - | figures only |
| 252 | 1 | 2019-02 | 4 | +0.0180 | - | - | figures only |
| 252 | 2 | 2019-03 | 4 | -0.0214 | - | - | figures only |
| 252 | 3 | 2019-04 | 4 | +0.0401 | - | - | figures only |
| 252 | 4 | 2019-05 | 4 | +0.0022 | - | - | figures only |
| 252 | 5 | 2019-06 | 4 | -0.0913 | - | - | figures only |
| 252 | 6 | 2019-07 | 3 | -0.1242 | - | - | figures only |
| 252 | 7 | 2019-08 | 3 | -0.0357 | - | - | figures only |
| 252 | 8 | 2019-09 | 3 | -0.1153 | - | - | figures only |
| 252 | 9 | 2019-10 | 3 | -0.0940 | - | - | figures only |
| 252 | 10 | 2019-11 | 3 | +0.0781 | - | - | figures only |
| 252 | 11 | 2019-12 | 3 | +0.0357 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | +0.10 | -0.05 | -0.00 | +0.01 | -0.06 | -0.16 | no |
| 63 | +0.05 | +0.16 | -0.02 | +0.06 | -0.25 | -0.30 | no |
| 126 | +0.31 | +0.34 | -0.03 | -0.04 | -0.58 | -0.89 | no |
| 252 | +1.16 | +1.11 | +0.05 | -0.38 | -1.92 | -3.09 | falling |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 64 (the top fifth's edge: 0); at 63 trading days 0 of 60 (the top fifth's edge: 0); at 126 trading days 0 of 53 (the top fifth's edge: 0); at 252 trading days 0 of 41 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | -0.06 | -0.19 | 64 | 64 |
| 63 | -0.25 | -0.77 | 60 | 60 |
| 126 | -0.58 | -1.58 | 53 | 53 |
| 252 | -1.92 | -4.96 | 41 | 41 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | -0.0083 |
| 63 | -0.0137 |
| 126 | -0.0111 |
| 252 | -0.0256 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.313. Cost drag at 10 basis points a side: 0.75% a year.

Months in which equal values cross the edge of the top fifth: 0 of 64.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0056 (t -0.33, Newey-West t -0.33, bar 2.00, 64 dates). In the predicted direction: no (the feature's predicted sign: positive). Its own noise bar, 2.26, is shown beside it: no verdict is taken from it.
Measured on 64 months and 23566 name-months (368 names a month on average); the headline on 64 months and 31422 name-months (491 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0157 (60 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 60 months and 22058 name-months (368 names a month on average); the headline on 60 months and 29453 name-months (491 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0328 (53 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 53 months and 19408 name-months (366 names a month on average); the headline on 53 months and 26005 name-months (491 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0566 (41 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 41 months and 14943 name-months (364 names a month on average); the headline on 41 months and 20103 name-months (490 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0346 | -1.00 | -1.00 | 33 | 33.0 | 2.04 | 0.39 | -0.60 | the predicted sign: no |
| split: validation | +0.0197 | 0.52 | 0.52 | 31 | 31.0 | 2.04 | 0.58 | 0.32 | the predicted sign: yes |
| block: 2019-2021 | -0.0411 | -1.23 | -1.23 | 35 | 35.0 | 2.03 | 0.37 | -0.72 | no verdict: no noise bar |
| block: 2022-2024 | +0.0312 | 0.79 | 0.79 | 29 | 29.0 | 2.05 | 0.62 | 0.51 | no verdict: no noise bar |
| market: down | +0.0782 | 2.02 | 2.02 | 26 | 26.0 | 2.06 | 0.73 | 1.37 | no verdict: no noise bar |
| market: up | -0.0676 | -2.17 | -2.17 | 38 | 38.0 | 2.03 | 0.32 | -1.22 | no verdict: no noise bar |
| sector: Banks / Financials | +0.0044 | 0.13 | 0.13 | 64 | 64.0 | 2.00 | 0.47 | 0.06 | no verdict: no noise bar |
| sector: Biotech / Pharma | -0.0188 | -0.53 | -0.53 | 64 | 64.0 | 2.00 | 0.47 | -0.23 | no verdict: no noise bar |
| sector: Energy | +0.0224 | 0.74 | 0.74 | 64 | 64.0 | 2.00 | 0.55 | 0.32 | no verdict: no noise bar |
| sector: General | +0.0030 | 0.09 | 0.09 | 64 | 64.0 | 2.00 | 0.55 | 0.04 | no verdict: no noise bar |
| sector: Healthcare Services | -0.0623 | -1.93 | -1.93 | 64 | 64.0 | 2.00 | 0.41 | -0.83 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0009 | 0.04 | 0.04 | 64 | 64.0 | 2.00 | 0.47 | 0.02 | no verdict: no noise bar |
| sector: Real Estate / REITs | +0.0237 | 0.71 | 0.71 | 64 | 64.0 | 2.00 | 0.47 | 0.31 | no verdict: no noise bar |
| sector: Retail / Consumer | -0.0093 | -0.33 | -0.33 | 64 | 64.0 | 2.00 | 0.53 | -0.14 | no verdict: no noise bar |
| sector: Technology / Software | -0.0180 | -0.68 | -0.68 | 64 | 64.0 | 2.00 | 0.48 | -0.29 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | +0.0098 | 0.32 | 0.32 | 64 | 64.0 | 2.00 | 0.44 | 0.14 | no verdict: no noise bar |
| sector-neutral | -0.0068 | -0.35 | -0.35 | 64 | 64.0 | 2.00 | 0.42 | -0.15 | no verdict: no noise bar |
| size-neutral | -0.0084 | -0.34 | -0.34 | 64 | 64.0 | 2.00 | 0.47 | -0.15 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 52; of the size-neutral: 544.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0680 | left out | left out | 31 | 10.3 | left out | 0.35 | -1.39 | no verdict |
| split: validation | +0.0443 | left out | left out | 29 | 9.7 | left out | 0.66 | 0.96 | no verdict |
| block: 2019-2021 | -0.0544 | left out | left out | 33 | 11.0 | left out | 0.39 | -1.09 | no verdict |
| block: 2022-2024 | +0.0361 | left out | left out | 27 | 9.0 | left out | 0.63 | 0.77 | no verdict |
| market: down | +0.0804 | left out | left out | 20 | 6.7 | left out | 0.70 | 2.35 | no verdict |
| market: up | -0.0607 | left out | left out | 40 | 13.3 | left out | 0.40 | -1.19 | no verdict |
| sector: Banks / Financials | -0.0231 | left out | left out | 60 | 20.0 | left out | 0.43 | -0.32 | no verdict |
| sector: Biotech / Pharma | -0.0321 | left out | left out | 60 | 20.0 | left out | 0.47 | -0.41 | no verdict |
| sector: Energy | -0.0006 | left out | left out | 60 | 20.0 | left out | 0.52 | -0.01 | no verdict |
| sector: General | -0.0305 | left out | left out | 60 | 20.0 | left out | 0.42 | -0.50 | no verdict |
| sector: Healthcare Services | -0.0445 | left out | left out | 60 | 20.0 | left out | 0.42 | -0.65 | no verdict |
| sector: Industrials / Materials | +0.0301 | left out | left out | 60 | 20.0 | left out | 0.58 | 0.69 | no verdict |
| sector: Real Estate / REITs | +0.0101 | left out | left out | 60 | 20.0 | left out | 0.48 | 0.12 | no verdict |
| sector: Retail / Consumer | -0.0132 | left out | left out | 60 | 20.0 | left out | 0.53 | -0.19 | no verdict |
| sector: Technology / Software | -0.0427 | left out | left out | 60 | 20.0 | left out | 0.45 | -0.70 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0222 | left out | left out | 60 | 20.0 | left out | 0.55 | 0.35 | no verdict |
| sector-neutral | -0.0114 | left out | left out | 60 | 20.0 | left out | 0.53 | -0.30 | no verdict |
| size-neutral | -0.0143 | left out | left out | 60 | 20.0 | left out | 0.47 | -0.31 | no verdict |

Names left out of the sector-neutral figure: 50; of the size-neutral: 514.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0624 | left out | left out | 28 | 4.7 | left out | 0.36 | -1.46 | no verdict |
| split: validation | +0.0462 | left out | left out | 25 | 4.2 | left out | 0.72 | 1.29 | no verdict |
| block: 2019-2021 | -0.0492 | left out | left out | 30 | 5.0 | left out | 0.40 | -1.13 | no verdict |
| block: 2022-2024 | +0.0385 | left out | left out | 23 | 3.8 | left out | 0.70 | 1.06 | no verdict |
| market: down | +0.0891 | left out | left out | 14 | 2.3 | left out | 0.93 | 2.74 | no verdict |
| market: up | -0.0471 | left out | left out | 39 | 6.5 | left out | 0.38 | -1.16 | no verdict |
| sector: Banks / Financials | -0.0145 | left out | left out | 53 | 8.8 | left out | 0.49 | -0.21 | no verdict |
| sector: Biotech / Pharma | -0.0277 | left out | left out | 53 | 8.8 | left out | 0.43 | -0.37 | no verdict |
| sector: Energy | +0.0201 | left out | left out | 53 | 8.8 | left out | 0.58 | 0.35 | no verdict |
| sector: General | -0.0384 | left out | left out | 53 | 8.8 | left out | 0.47 | -0.56 | no verdict |
| sector: Healthcare Services | -0.0725 | left out | left out | 53 | 8.8 | left out | 0.42 | -1.01 | no verdict |
| sector: Industrials / Materials | +0.0517 | left out | left out | 53 | 8.8 | left out | 0.58 | 1.15 | no verdict |
| sector: Real Estate / REITs | +0.0101 | left out | left out | 53 | 8.8 | left out | 0.49 | 0.12 | no verdict |
| sector: Retail / Consumer | -0.0009 | left out | left out | 53 | 8.8 | left out | 0.57 | -0.02 | no verdict |
| sector: Technology / Software | -0.0685 | left out | left out | 53 | 8.8 | left out | 0.36 | -1.15 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0264 | left out | left out | 53 | 8.8 | left out | 0.47 | 0.36 | no verdict |
| sector-neutral | -0.0077 | left out | left out | 53 | 8.8 | left out | 0.53 | -0.22 | no verdict |
| size-neutral | -0.0150 | left out | left out | 53 | 8.8 | left out | 0.51 | -0.39 | no verdict |

Names left out of the sector-neutral figure: 47; of the size-neutral: 463.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0537 | left out | left out | 21 | 1.8 | left out | 0.38 | -1.15 | no verdict |
| split: validation | +0.0039 | left out | left out | 20 | 1.7 | left out | 0.50 | 0.16 | no verdict |
| block: 2019-2021 | -0.0378 | left out | left out | 23 | 1.9 | left out | 0.43 | -0.80 | no verdict |
| block: 2022-2024 | -0.0100 | left out | left out | 18 | 1.5 | left out | 0.44 | -0.44 | no verdict |
| market: down | +0.0692 | left out | left out | 11 | 1.0 | left out | 0.73 | 3.03 | no verdict |
| market: up | -0.0603 | left out | left out | 30 | 2.5 | left out | 0.33 | -1.59 | no verdict |
| sector: Banks / Financials | +0.0119 | left out | left out | 41 | 3.4 | left out | 0.44 | 0.19 | no verdict |
| sector: Biotech / Pharma | -0.0381 | left out | left out | 41 | 3.4 | left out | 0.49 | -0.47 | no verdict |
| sector: Energy | +0.0596 | left out | left out | 41 | 3.4 | left out | 0.68 | 1.05 | no verdict |
| sector: General | -0.0461 | left out | left out | 41 | 3.4 | left out | 0.46 | -0.56 | no verdict |
| sector: Healthcare Services | -0.1058 | left out | left out | 41 | 3.4 | left out | 0.39 | -1.61 | no verdict |
| sector: Industrials / Materials | +0.0058 | left out | left out | 41 | 3.4 | left out | 0.49 | 0.15 | no verdict |
| sector: Real Estate / REITs | -0.0157 | left out | left out | 41 | 3.4 | left out | 0.63 | -0.19 | no verdict |
| sector: Retail / Consumer | -0.0003 | left out | left out | 41 | 3.4 | left out | 0.61 | -0.01 | no verdict |
| sector: Technology / Software | -0.0551 | left out | left out | 41 | 3.4 | left out | 0.34 | -1.10 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0432 | left out | left out | 41 | 3.4 | left out | 0.54 | 0.63 | no verdict |
| sector-neutral | -0.0155 | left out | left out | 41 | 3.4 | left out | 0.46 | -0.52 | no verdict |
| size-neutral | -0.0343 | left out | left out | 41 | 3.4 | left out | 0.46 | -1.02 | no verdict |

Names left out of the sector-neutral figure: 40; of the size-neutral: 368.

## 9. Coverage

All: 31424 of 50953 name-months have a value (61.7%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6327 | 3947 | 62.4 |
| Biotech / Pharma | 2683 | 1694 | 63.1 |
| Energy | 2698 | 1469 | 54.4 |
| General | 2309 | 1520 | 65.8 |
| Healthcare Services | 3307 | 2130 | 64.4 |
| Industrials / Materials | 10102 | 6286 | 62.2 |
| Real Estate / REITs | 3074 | 1949 | 63.4 |
| Retail / Consumer | 8684 | 5187 | 59.7 |
| Technology / Software | 6925 | 4530 | 65.4 |
| Telecom / Media | 1695 | 815 | 48.1 |
| Utilities | 3002 | 1845 | 61.5 |

Lowest months: 2016-01-04: 0.0%; 2016-02-01: 0.0%; 2016-03-01: 0.0%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 37 (2016-01, 2016-02, 2016-03, 2016-04, 2016-05, 2016-06, 2016-07, 2016-08, 2016-09, 2016-10, 2016-11, 2016-12, 2017-01, 2017-02, 2017-03, 2017-04, 2017-05, 2017-06, 2017-07, 2017-08, 2017-09, 2017-10, 2017-11, 2017-12, 2018-01, 2018-02, 2018-03, 2018-04, 2018-05, 2018-06, 2018-07, 2018-08, 2018-09, 2018-10, 2018-11, 2018-12, 2019-01).

Names the price door refused: 6 (no price file: 6; any other reason: 0). ACE: no price file. DISCK: no price file. FOX: no price file. GOOG: no price file. NWS: no price file. UA: no price file.

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.161% a hold; CMA -0.048; HML +0.117; Mkt-RF -0.028; Mom +0.261; RMW -0.286; SMB -0.181. R squared 0.633, 64 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

