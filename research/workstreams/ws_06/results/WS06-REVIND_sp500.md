# WS06-REVIND on sp500

Workstream ws-06. Inputs: prices, sic_codes. Lag rule: the closes up to the as-of day, the prior month's last trading day; nothing later is handed over. Expected sign: 1. Reference: Hameed and Mian (2015), JFQA 50(1-2); Da, Liu and Schaumburg (2014), Management Science 60(3).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit 665ccfe186d3702cc06c84f842625da4868656a7, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp500.parquet, SHA-256 ce1b48fe9a4d7c7bc93e998e4996bdfa8938cb9227f1fa1b97a30e949a549e49; the run is on 50953 member months in 101 months.
The lab's table sic_codes was handed to the feature: universe_sp500.parquet, SHA-256 a67ab613721e33b4379c8a2830ebf30a1b9720bfc96c8c11fe126bddce9867eb. A known limit: the SIC code is today's, applied to the past (registry WS00-L1): no free dated source of codes was found, so how many names changed industry in the window is not known.

## Registered, and the verdict at the registered tier

Registry entry WS06-REVIND (ws_06.yaml, at commit 665ccfe): tier B, predicted sign +1, noise seed 6000105.

**The verdict at the registered tier (Tier B, both bars at 0.5%): NOT SHOWN.** The headline rank IC at 21 trading days, on every month, held to both bars at 0.5%: t 0.92; Student's bar 2.87; noise bar 3.28, from 20000 sticky noise features.

The headline is judged in the S&P 500 (PROGRAM.md Section 6.4): this is the figure the tier's bar is asked of. Promotion is that section's: this verdict is one of the things it asks.

The FDR step's input (no verdict is taken from it): p = 0.4301, the larger of the Student's p (0.3596) and the share of the 20000 noise features at or beyond its |t| (0.4301). PROGRAM.md Section 6.4.

Run 1 of WS06-REVIND in the sp500.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0122 | 0.92 | 0.92 | 99 | 99.0 | 1.98 | 2.30 | 0.55 | 0.32 | no |
| 63 trading days | +0.0051 | left out | left out | 95 | 31.7 | left out | left out | 0.52 | 0.16 | no verdict |
| 126 trading days | -0.0047 | left out | left out | 88 | 14.7 | left out | left out | 0.43 | -0.16 | no verdict |
| 252 trading days | +0.0005 | left out | left out | 76 | 6.3 | left out | left out | 0.47 | 0.02 | no verdict |

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0121 at 21 trading days, t 0.92, 99 dates. The price-only door refused 6 name(s): ACE: no price file; DISCK: no price file; FOX: no price file; GOOG: no price file; NWS: no price file; UA: no price file.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 6000105. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.92 | 1.98 | 2.30 (2.26 to 2.37) | 43.05% | 9.65% | 4000 | no |
| 21 | by split: discovery | 1.21 | 2.00 | 2.32 (2.27 to 2.41) | 31.80% | 9.40% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | -0.12 | 2.04 | 2.18 (2.12 to 2.27) | 91.57% | 6.70% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 0.62 | 1.98 | 2.38 (2.31 to 2.46) | 61.32% | 10.25% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (31 dates) | 1.32 | 2.04 | 2.28 (2.20 to 2.33) | 25.97% | 8.25% | 4000 | no |
| 126 | the fixed offset (14 dates) | 0.60 | 2.16 | 2.24 (2.16 to 2.30) | 59.58% | 5.67% | 4000 | no |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.92 | 2.87 | 3.28 (3.22 to 3.33) | 43.02% | 1.36% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-04 | 31 | +0.0272 | 1.32 | 2.04 | no |
| 63 | 1 | 2016-05 | 32 | +0.0019 | 0.11 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | -0.0131 | -0.59 | - | no verdict |
| 126 | 0 (fixed) | 2016-07 | 14 | +0.0135 | 0.60 | 2.16 | no |
| 126 | 1 | 2016-08 | 14 | +0.0137 | 0.57 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | -0.0490 | -1.80 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | +0.0128 | 0.40 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | -0.0166 | -0.69 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | +0.0013 | 0.04 | - | no verdict |
| 252 | 0 (fixed) | 2017-01 | 6 | +0.0180 | - | - | figures only |
| 252 | 1 | 2017-02 | 6 | -0.0111 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | -0.0195 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | +0.0129 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | -0.0454 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | -0.0131 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | +0.0330 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | +0.0089 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | -0.0548 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | +0.0598 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | +0.0081 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | +0.0207 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.20 | +0.01 | -0.04 | +0.12 | +0.11 | +0.31 | no |
| 63 | -0.28 | +0.07 | -0.14 | +0.31 | +0.03 | +0.31 | no |
| 126 | -0.06 | +0.19 | -0.18 | +0.07 | -0.03 | +0.02 | no |
| 252 | -0.14 | +0.01 | -0.37 | -0.17 | +0.67 | +0.82 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 99 (the top fifth's edge: 0); at 63 trading days 0 of 95 (the top fifth's edge: 0); at 126 trading days 0 of 88 (the top fifth's edge: 0); at 252 trading days 0 of 76 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.11 | -0.01 | 99 | 99 |
| 63 | +0.03 | -0.44 | 95 | 95 |
| 126 | -0.03 | -1.04 | 88 | 88 |
| 252 | +0.67 | -2.21 | 76 | 76 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0122 |
| 63 | +0.0051 |
| 126 | -0.0047 |
| 252 | +0.0005 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.778. Cost drag at 10 basis points a side: 1.87% a year.

Months in which equal values cross the edge of the top fifth: 0 of 99.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0068 (t 0.62, Newey-West t 0.62, bar 1.98, 99 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.38, is shown beside it: no verdict is taken from it.
Measured on 99 months and 32281 name-months (326 names a month on average); the headline on 99 months and 43419 name-months (439 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0006 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 30915 name-months (325 names a month on average); the headline on 95 months and 41640 name-months (438 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0112 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 28520 name-months (324 names a month on average); the headline on 88 months and 38533 name-months (438 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0060 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 24488 name-months (322 names a month on average); the headline on 76 months and 33232 name-months (437 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0191 | 1.21 | 1.21 | 68 | 68.0 | 2.00 | 0.57 | 0.51 | the predicted sign: yes |
| split: validation | -0.0030 | -0.12 | -0.12 | 31 | 31.0 | 2.04 | 0.48 | -0.08 | the predicted sign: no |
| block: 2016-2018 | +0.0317 | 1.91 | 1.91 | 34 | 34.0 | 2.03 | 0.74 | 1.14 | no verdict: no noise bar |
| block: 2019-2021 | +0.0031 | 0.12 | 0.12 | 36 | 36.0 | 2.03 | 0.42 | 0.07 | no verdict: no noise bar |
| block: 2022-2024 | +0.0006 | 0.02 | 0.02 | 29 | 29.0 | 2.05 | 0.48 | 0.02 | no verdict: no noise bar |
| market: down | -0.0511 | -2.83 | -2.83 | 35 | 35.0 | 2.03 | 0.34 | -1.65 | no verdict: no noise bar |
| market: up | +0.0468 | 2.84 | 2.84 | 64 | 64.0 | 2.00 | 0.66 | 1.23 | no verdict: no noise bar |
| sector: Banks / Financials | -0.0059 | -0.29 | -0.29 | 99 | 99.0 | 1.98 | 0.49 | -0.10 | no verdict: no noise bar |
| sector: Biotech / Pharma | +0.0151 | 0.56 | 0.56 | 99 | 99.0 | 1.98 | 0.51 | 0.20 | no verdict: no noise bar |
| sector: Energy | +0.0320 | 1.37 | 1.37 | 99 | 99.0 | 1.98 | 0.55 | 0.48 | no verdict: no noise bar |
| sector: General | -0.0077 | -0.28 | -0.28 | 72 | 72.0 | 1.99 | 0.46 | -0.11 | no verdict: no noise bar |
| sector: Healthcare Services | +0.0235 | 0.95 | 0.95 | 99 | 99.0 | 1.98 | 0.53 | 0.33 | no verdict: no noise bar |
| sector: Industrials / Materials | -0.0212 | -1.20 | -1.20 | 99 | 99.0 | 1.98 | 0.42 | -0.42 | no verdict: no noise bar |
| sector: Real Estate / REITs | +0.0293 | 1.00 | 1.00 | 99 | 99.0 | 1.98 | 0.59 | 0.35 | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0144 | 0.81 | 0.81 | 99 | 99.0 | 1.98 | 0.57 | 0.28 | no verdict: no noise bar |
| sector: Technology / Software | +0.0358 | 2.06 | 2.06 | 99 | 99.0 | 1.98 | 0.57 | 0.72 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | -0.0108 | -0.39 | -0.39 | 99 | 99.0 | 1.98 | 0.52 | -0.14 | no verdict: no noise bar |
| sector-neutral | +0.0073 | 0.56 | 0.56 | 99 | 99.0 | 1.98 | 0.53 | 0.19 | no verdict: no noise bar |
| size-neutral | +0.0141 | 1.18 | 1.18 | 99 | 99.0 | 1.98 | 0.53 | 0.41 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 0; of the size-neutral: 854.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0010 | left out | left out | 66 | 22.0 | left out | 0.50 | -0.03 | no verdict |
| split: validation | +0.0190 | left out | left out | 29 | 9.7 | left out | 0.55 | 0.62 | no verdict |
| block: 2016-2018 | +0.0056 | left out | left out | 34 | 11.3 | left out | 0.53 | 0.22 | no verdict |
| block: 2019-2021 | +0.0022 | left out | left out | 34 | 11.3 | left out | 0.50 | 0.05 | no verdict |
| block: 2022-2024 | +0.0081 | left out | left out | 27 | 9.0 | left out | 0.52 | 0.27 | no verdict |
| market: down | -0.0185 | left out | left out | 28 | 9.3 | left out | 0.50 | -0.64 | no verdict |
| market: up | +0.0150 | left out | left out | 67 | 22.3 | left out | 0.52 | 0.44 | no verdict |
| sector: Banks / Financials | -0.0045 | left out | left out | 95 | 31.7 | left out | 0.48 | -0.08 | no verdict |
| sector: Biotech / Pharma | +0.0104 | left out | left out | 95 | 31.7 | left out | 0.53 | 0.15 | no verdict |
| sector: Energy | +0.0001 | left out | left out | 95 | 31.7 | left out | 0.49 | 0.00 | no verdict |
| sector: General | +0.0288 | left out | left out | 68 | 22.7 | left out | 0.54 | 0.42 | no verdict |
| sector: Healthcare Services | +0.0401 | left out | left out | 95 | 31.7 | left out | 0.57 | 0.57 | no verdict |
| sector: Industrials / Materials | +0.0035 | left out | left out | 95 | 31.7 | left out | 0.47 | 0.07 | no verdict |
| sector: Real Estate / REITs | -0.0110 | left out | left out | 95 | 31.7 | left out | 0.52 | -0.13 | no verdict |
| sector: Retail / Consumer | +0.0037 | left out | left out | 95 | 31.7 | left out | 0.42 | 0.08 | no verdict |
| sector: Technology / Software | +0.0043 | left out | left out | 95 | 31.7 | left out | 0.47 | 0.10 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0155 | left out | left out | 95 | 31.7 | left out | 0.51 | 0.22 | no verdict |
| sector-neutral | +0.0025 | left out | left out | 95 | 31.7 | left out | 0.52 | 0.08 | no verdict |
| size-neutral | +0.0076 | left out | left out | 95 | 31.7 | left out | 0.54 | 0.25 | no verdict |

Names left out of the sector-neutral figure: 0; of the size-neutral: 826.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0044 | left out | left out | 63 | 10.5 | left out | 0.43 | -0.15 | no verdict |
| split: validation | -0.0053 | left out | left out | 25 | 4.2 | left out | 0.44 | -0.18 | no verdict |
| block: 2016-2018 | -0.0086 | left out | left out | 34 | 5.7 | left out | 0.41 | -0.37 | no verdict |
| block: 2019-2021 | +0.0099 | left out | left out | 31 | 5.2 | left out | 0.48 | 0.27 | no verdict |
| block: 2022-2024 | -0.0184 | left out | left out | 23 | 3.8 | left out | 0.39 | -0.65 | no verdict |
| market: down | -0.0043 | left out | left out | 19 | 3.2 | left out | 0.47 | -0.15 | no verdict |
| market: up | -0.0047 | left out | left out | 69 | 11.5 | left out | 0.42 | -0.16 | no verdict |
| sector: Banks / Financials | +0.0025 | left out | left out | 88 | 14.7 | left out | 0.49 | 0.05 | no verdict |
| sector: Biotech / Pharma | -0.0164 | left out | left out | 88 | 14.7 | left out | 0.47 | -0.24 | no verdict |
| sector: Energy | +0.0392 | left out | left out | 88 | 14.7 | left out | 0.57 | 0.60 | no verdict |
| sector: General | +0.0231 | left out | left out | 61 | 10.2 | left out | 0.51 | 0.34 | no verdict |
| sector: Healthcare Services | +0.0392 | left out | left out | 88 | 14.7 | left out | 0.60 | 0.59 | no verdict |
| sector: Industrials / Materials | -0.0226 | left out | left out | 88 | 14.7 | left out | 0.45 | -0.46 | no verdict |
| sector: Real Estate / REITs | -0.0069 | left out | left out | 88 | 14.7 | left out | 0.47 | -0.08 | no verdict |
| sector: Retail / Consumer | -0.0102 | left out | left out | 88 | 14.7 | left out | 0.44 | -0.25 | no verdict |
| sector: Technology / Software | -0.0155 | left out | left out | 88 | 14.7 | left out | 0.43 | -0.32 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0145 | left out | left out | 88 | 14.7 | left out | 0.48 | -0.21 | no verdict |
| sector-neutral | -0.0059 | left out | left out | 88 | 14.7 | left out | 0.44 | -0.20 | no verdict |
| size-neutral | -0.0007 | left out | left out | 88 | 14.7 | left out | 0.45 | -0.03 | no verdict |

Names left out of the sector-neutral figure: 0; of the size-neutral: 778.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0006 | left out | left out | 56 | 4.7 | left out | 0.46 | 0.02 | no verdict |
| split: validation | +0.0002 | left out | left out | 20 | 1.7 | left out | 0.50 | 0.01 | no verdict |
| block: 2016-2018 | -0.0069 | left out | left out | 34 | 2.8 | left out | 0.47 | -0.35 | no verdict |
| block: 2019-2021 | +0.0189 | left out | left out | 24 | 2.0 | left out | 0.50 | 0.42 | no verdict |
| block: 2022-2024 | -0.0100 | left out | left out | 18 | 1.5 | left out | 0.44 | -0.38 | no verdict |
| market: down | -0.0181 | left out | left out | 13 | 1.1 | left out | 0.38 | -0.66 | no verdict |
| market: up | +0.0044 | left out | left out | 63 | 5.2 | left out | 0.49 | 0.14 | no verdict |
| sector: Banks / Financials | +0.0038 | left out | left out | 76 | 6.3 | left out | 0.54 | 0.07 | no verdict |
| sector: Biotech / Pharma | -0.0113 | left out | left out | 76 | 6.3 | left out | 0.53 | -0.17 | no verdict |
| sector: Energy | +0.0343 | left out | left out | 76 | 6.3 | left out | 0.61 | 0.51 | no verdict |
| sector: General | -0.0035 | left out | left out | 49 | 4.1 | left out | 0.47 | -0.06 | no verdict |
| sector: Healthcare Services | +0.0330 | left out | left out | 76 | 6.3 | left out | 0.57 | 0.49 | no verdict |
| sector: Industrials / Materials | -0.0152 | left out | left out | 76 | 6.3 | left out | 0.47 | -0.33 | no verdict |
| sector: Real Estate / REITs | -0.0319 | left out | left out | 76 | 6.3 | left out | 0.46 | -0.37 | no verdict |
| sector: Retail / Consumer | -0.0028 | left out | left out | 76 | 6.3 | left out | 0.43 | -0.06 | no verdict |
| sector: Technology / Software | +0.0080 | left out | left out | 76 | 6.3 | left out | 0.51 | 0.15 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0126 | left out | left out | 76 | 6.3 | left out | 0.55 | 0.18 | no verdict |
| sector-neutral | -0.0019 | left out | left out | 76 | 6.3 | left out | 0.46 | -0.06 | no verdict |
| size-neutral | +0.0054 | left out | left out | 76 | 6.3 | left out | 0.50 | 0.19 | no verdict |

Names left out of the sector-neutral figure: 0; of the size-neutral: 690.

## 9. Coverage

All: 43422 of 50953 name-months have a value (85.2%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6327 | 5592 | 88.4 |
| Biotech / Pharma | 2683 | 2536 | 94.5 |
| Energy | 2698 | 2621 | 97.1 |
| General | 2309 | 2138 | 92.6 |
| Healthcare Services | 3307 | 3094 | 93.6 |
| Industrials / Materials | 10102 | 7030 | 69.6 |
| Real Estate / REITs | 3074 | 2904 | 94.5 |
| Retail / Consumer | 8684 | 6616 | 76.2 |
| Technology / Software | 6925 | 6698 | 96.7 |
| Telecom / Media | 1695 | 1255 | 74.0 |
| Utilities | 3002 | 2938 | 97.9 |

Lowest months: 2016-01-04: 0.0%; 2016-02-01: 0.0%; 2016-05-02: 84.4%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 2 (2016-01, 2016-02).

Names the price door refused: 6 (no price file: 6; any other reason: 0). ACE: no price file. DISCK: no price file. FOX: no price file. GOOG: no price file. NWS: no price file. UA: no price file.

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.024% a hold; CMA +0.026; HML -0.038; Mkt-RF +0.128; Mom -0.167; RMW -0.138; SMB +0.042. R squared 0.505, 99 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

