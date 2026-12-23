# WS06-INDMOM on sp500

Workstream ws-06. Inputs: prices, sic_codes. Lag rule: the closes up to the as-of day, the prior month's last trading day; nothing later is handed over. Expected sign: 1. Reference: Moskowitz and Grinblatt (1999), Journal of Finance 54(4).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit c4993728fb777c690e36912f9d042bd4787bbcd9, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp500.parquet, SHA-256 ce1b48fe9a4d7c7bc93e998e4996bdfa8938cb9227f1fa1b97a30e949a549e49; the run is on 50953 member months in 101 months.
The lab's table sic_codes was handed to the feature: universe_sp500.parquet, SHA-256 a67ab613721e33b4379c8a2830ebf30a1b9720bfc96c8c11fe126bddce9867eb. A known limit: the SIC code is today's, applied to the past (registry WS00-L1): no free dated source of codes was found, so how many names changed industry in the window is not known.

## Registered, and the verdict at the registered tier

Registry entry WS06-INDMOM (ws_06.yaml, at commit c499372): tier A, predicted sign +1, noise seed 6000106.

**The verdict at the registered tier (Tier A, both bars at 5%): NOT SHOWN.** The headline rank IC at 21 trading days, on every month, held to both bars at 5%: t 0.95; Student's bar 1.99; noise bar 2.25, from 4000 sticky noise features.

The headline is judged in the S&P 500 (PROGRAM.md Section 6.4): this is the figure the tier's bar is asked of. Promotion is that section's: this verdict is one of the things it asks.

The FDR step's input (no verdict is taken from it): p = 0.4132, the larger of the Student's p (0.3464) and the share of the 20000 noise features at or beyond its |t| (0.4132). PROGRAM.md Section 6.4.

Run 1 of WS06-INDMOM in the sp500.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0164 | 0.95 | 0.95 | 94 | 94.0 | 1.99 | 2.25 | 0.53 | 0.34 | no |
| 63 trading days | +0.0335 | left out | left out | 90 | 30.0 | left out | left out | 0.52 | 0.75 | no verdict |
| 126 trading days | +0.0574 | left out | left out | 83 | 13.8 | left out | left out | 0.65 | 1.30 | no verdict |
| 252 trading days | +0.0529 | left out | left out | 71 | 5.9 | left out | left out | 0.63 | 1.03 | no verdict |

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0199 at 21 trading days, t 1.16, 94 dates. The price-only door refused 6 name(s): ACE: no price file; DISCK: no price file; FOX: no price file; GOOG: no price file; NWS: no price file; UA: no price file.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 6000106. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.95 | 1.99 | 2.25 (2.18 to 2.32) | 41.73% | 8.03% | 4000 | no |
| 21 | by split: discovery | 0.82 | 2.00 | 2.33 (2.27 to 2.41) | 49.25% | 9.55% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 0.47 | 2.04 | 2.19 (2.13 to 2.24) | 68.12% | 6.48% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 1.20 | 1.99 | 2.34 (2.26 to 2.43) | 30.55% | 9.05% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (29 dates) | 1.90 | 2.05 | 2.23 (2.16 to 2.28) | 9.32% | 6.93% | 4000 | no |
| 126 | the fixed offset (13 dates) | 0.75 | 2.18 | 2.18 (2.11 to 2.27) | 48.30% | 4.92% | 4000 | no |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.95 | 2.88 | 3.25 (3.16 to 3.31) | 41.32% | 1.20% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-10 | 29 | +0.0426 | 1.90 | 2.05 | no |
| 63 | 1 | 2016-08 | 31 | +0.0430 | 1.51 | - | no verdict |
| 63 | 2 | 2016-09 | 30 | +0.0150 | 0.46 | - | no verdict |
| 126 | 0 (fixed) | 2017-01 | 13 | +0.0169 | 0.75 | 2.18 | no |
| 126 | 1 | 2016-08 | 14 | +0.0893 | 2.28 | - | no verdict |
| 126 | 2 | 2016-09 | 14 | +0.0705 | 1.22 | - | no verdict |
| 126 | 3 | 2016-10 | 14 | +0.1072 | 3.33 | - | no verdict |
| 126 | 4 | 2016-11 | 15 | +0.0651 | 1.60 | - | no verdict |
| 126 | 5 | 2016-12 | 13 | -0.0132 | -0.32 | - | no verdict |
| 252 | 0 (fixed) | 2017-01 | 6 | +0.0604 | - | - | figures only |
| 252 | 1 | 2017-02 | 6 | +0.1348 | - | - | figures only |
| 252 | 2 | 2017-03 | 6 | +0.1623 | - | - | figures only |
| 252 | 3 | 2017-04 | 6 | +0.0776 | - | - | figures only |
| 252 | 4 | 2017-05 | 6 | +0.0092 | - | - | figures only |
| 252 | 5 | 2017-06 | 6 | -0.0887 | - | - | figures only |
| 252 | 6 | 2017-07 | 5 | -0.0235 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | +0.0765 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | +0.0669 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | +0.0400 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | +0.0842 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | +0.0223 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.18 | +0.14 | -0.32 | +0.23 | +0.13 | +0.30 | no |
| 63 | -0.69 | -0.17 | +0.02 | +0.29 | +0.54 | +1.23 | rising |
| 126 | -1.22 | -0.75 | +0.46 | +0.35 | +1.13 | +2.35 | no |
| 252 | -1.19 | -1.03 | +0.35 | -0.22 | +2.05 | +3.24 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 94 of 94 (the top fifth's edge: 92); at 63 trading days 90 of 90 (the top fifth's edge: 88); at 126 trading days 83 of 83 (the top fifth's edge: 82); at 252 trading days 71 of 71 (the top fifth's edge: 70). In those months the names of one value are put in order by ticker, so the ticker decides which of them are in which fifth: read the fifths and the top fifth's rows with that in mind. The rank IC gives equal values one rank and is not touched.

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.13 | -0.02 | 94 | 94 |
| 63 | +0.54 | -0.00 | 90 | 90 |
| 126 | +1.13 | +0.02 | 83 | 83 |
| 252 | +2.05 | -0.95 | 71 | 71 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0164 |
| 63 | +0.0335 |
| 126 | +0.0574 |
| 252 | +0.0529 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.355. Cost drag at 10 basis points a side: 0.85% a year.

Months in which equal values cross the edge of the top fifth: 92 of 94.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0167 (t 1.20, Newey-West t 1.20, bar 1.99, 94 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.34, is shown beside it: no verdict is taken from it.
Measured on 94 months and 30703 name-months (327 names a month on average); the headline on 94 months and 41158 name-months (438 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0393 (90 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 90 months and 29340 name-months (326 names a month on average); the headline on 90 months and 39385 name-months (438 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0624 (83 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 83 months and 26952 name-months (325 names a month on average); the headline on 83 months and 36286 name-months (437 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0519 (71 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 71 months and 22925 name-months (323 names a month on average); the headline on 71 months and 30993 name-months (437 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0176 | 0.82 | 0.82 | 63 | 63.0 | 2.00 | 0.52 | 0.36 | the predicted sign: yes |
| split: validation | +0.0139 | 0.47 | 0.47 | 31 | 31.0 | 2.04 | 0.55 | 0.29 | the predicted sign: yes |
| block: 2016-2018 | +0.0220 | 0.72 | 0.72 | 29 | 29.0 | 2.05 | 0.48 | 0.46 | no verdict: no noise bar |
| block: 2019-2021 | +0.0133 | 0.46 | 0.46 | 36 | 36.0 | 2.03 | 0.56 | 0.27 | no verdict: no noise bar |
| block: 2022-2024 | +0.0145 | 0.46 | 0.46 | 29 | 29.0 | 2.05 | 0.55 | 0.30 | no verdict: no noise bar |
| market: down | +0.0509 | 1.73 | 1.73 | 34 | 34.0 | 2.03 | 0.56 | 1.02 | no verdict: no noise bar |
| market: up | -0.0032 | -0.15 | -0.15 | 60 | 60.0 | 2.00 | 0.52 | -0.07 | no verdict: no noise bar |
| sector: Banks / Financials | +0.0091 | 0.27 | 0.27 | 94 | 94.0 | 1.99 | 0.56 | 0.10 | no verdict: no noise bar |
| sector: Biotech / Pharma | +0.0527 | 1.89 | 1.89 | 94 | 94.0 | 1.99 | 0.56 | 0.67 | no verdict: no noise bar |
| sector: Energy | +0.0585 | 1.87 | 1.87 | 94 | 94.0 | 1.99 | 0.62 | 0.67 | no verdict: no noise bar |
| sector: General | +0.0747 | 2.27 | 2.27 | 36 | 36.0 | 2.03 | 0.67 | 1.31 | no verdict: no noise bar |
| sector: Healthcare Services | +0.0054 | 0.17 | 0.17 | 94 | 94.0 | 1.99 | 0.48 | 0.06 | no verdict: no noise bar |
| sector: Industrials / Materials | -0.0042 | -0.22 | -0.22 | 94 | 94.0 | 1.99 | 0.47 | -0.08 | no verdict: no noise bar |
| sector: Real Estate / REITs | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0100 | 0.41 | 0.41 | 94 | 94.0 | 1.99 | 0.51 | 0.15 | no verdict: no noise bar |
| sector: Technology / Software | +0.0150 | 0.67 | 0.67 | 94 | 94.0 | 1.99 | 0.59 | 0.24 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector-neutral | +0.0147 | 1.24 | 1.24 | 94 | 94.0 | 1.99 | 0.60 | 0.44 | no verdict: no noise bar |
| size-neutral | +0.0164 | 0.97 | 0.97 | 94 | 94.0 | 1.99 | 0.55 | 0.35 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 0; of the size-neutral: 792.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0526 | left out | left out | 61 | 20.3 | left out | 0.59 | 1.20 | no verdict |
| split: validation | -0.0066 | left out | left out | 29 | 9.7 | left out | 0.38 | -0.15 | no verdict |
| block: 2016-2018 | +0.0584 | left out | left out | 29 | 9.7 | left out | 0.59 | 1.62 | no verdict |
| block: 2019-2021 | +0.0327 | left out | left out | 34 | 11.3 | left out | 0.56 | 0.63 | no verdict |
| block: 2022-2024 | +0.0079 | left out | left out | 27 | 9.0 | left out | 0.41 | 0.19 | no verdict |
| market: down | +0.0645 | left out | left out | 28 | 9.3 | left out | 0.54 | 1.39 | no verdict |
| market: up | +0.0196 | left out | left out | 62 | 20.7 | left out | 0.52 | 0.45 | no verdict |
| sector: Banks / Financials | +0.0111 | left out | left out | 90 | 30.0 | left out | 0.53 | 0.12 | no verdict |
| sector: Biotech / Pharma | +0.0586 | left out | left out | 90 | 30.0 | left out | 0.54 | 0.76 | no verdict |
| sector: Energy | +0.1017 | left out | left out | 90 | 30.0 | left out | 0.62 | 1.17 | no verdict |
| sector: General | +0.0491 | left out | left out | 32 | 10.7 | left out | 0.62 | 0.95 | no verdict |
| sector: Healthcare Services | -0.0158 | left out | left out | 90 | 30.0 | left out | 0.48 | -0.17 | no verdict |
| sector: Industrials / Materials | -0.0022 | left out | left out | 90 | 30.0 | left out | 0.47 | -0.05 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0095 | left out | left out | 90 | 30.0 | left out | 0.54 | 0.14 | no verdict |
| sector: Technology / Software | -0.0204 | left out | left out | 90 | 30.0 | left out | 0.44 | -0.38 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0117 | left out | left out | 90 | 30.0 | left out | 0.56 | 0.41 | no verdict |
| size-neutral | +0.0343 | left out | left out | 90 | 30.0 | left out | 0.53 | 0.79 | no verdict |

Names left out of the sector-neutral figure: 0; of the size-neutral: 764.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0784 | left out | left out | 58 | 9.7 | left out | 0.76 | 1.78 | no verdict |
| split: validation | +0.0085 | left out | left out | 25 | 4.2 | left out | 0.40 | 0.20 | no verdict |
| block: 2016-2018 | +0.0718 | left out | left out | 29 | 4.8 | left out | 0.76 | 1.80 | no verdict |
| block: 2019-2021 | +0.0666 | left out | left out | 31 | 5.2 | left out | 0.71 | 1.30 | no verdict |
| block: 2022-2024 | +0.0268 | left out | left out | 23 | 3.8 | left out | 0.43 | 0.68 | no verdict |
| market: down | +0.1010 | left out | left out | 19 | 3.2 | left out | 0.74 | 2.34 | no verdict |
| market: up | +0.0444 | left out | left out | 64 | 10.7 | left out | 0.62 | 1.01 | no verdict |
| sector: Banks / Financials | -0.0011 | left out | left out | 83 | 13.8 | left out | 0.55 | -0.01 | no verdict |
| sector: Biotech / Pharma | +0.0967 | left out | left out | 83 | 13.8 | left out | 0.60 | 1.11 | no verdict |
| sector: Energy | +0.1216 | left out | left out | 83 | 13.8 | left out | 0.65 | 1.36 | no verdict |
| sector: General | +0.0175 | left out | left out | 25 | 4.2 | left out | 0.52 | 0.32 | no verdict |
| sector: Healthcare Services | -0.0134 | left out | left out | 83 | 13.8 | left out | 0.51 | -0.15 | no verdict |
| sector: Industrials / Materials | -0.0012 | left out | left out | 83 | 13.8 | left out | 0.43 | -0.03 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0106 | left out | left out | 83 | 13.8 | left out | 0.54 | 0.17 | no verdict |
| sector: Technology / Software | -0.0034 | left out | left out | 83 | 13.8 | left out | 0.49 | -0.06 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0171 | left out | left out | 83 | 13.8 | left out | 0.55 | 0.54 | no verdict |
| size-neutral | +0.0584 | left out | left out | 83 | 13.8 | left out | 0.67 | 1.39 | no verdict |

Names left out of the sector-neutral figure: 0; of the size-neutral: 716.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0732 | left out | left out | 51 | 4.2 | left out | 0.67 | 1.33 | no verdict |
| split: validation | +0.0011 | left out | left out | 20 | 1.7 | left out | 0.55 | 0.03 | no verdict |
| block: 2016-2018 | +0.0521 | left out | left out | 29 | 2.4 | left out | 0.66 | 1.16 | no verdict |
| block: 2019-2021 | +0.0801 | left out | left out | 24 | 2.0 | left out | 0.62 | 1.20 | no verdict |
| block: 2022-2024 | +0.0179 | left out | left out | 18 | 1.5 | left out | 0.61 | 0.47 | no verdict |
| market: down | +0.0669 | left out | left out | 13 | 1.1 | left out | 0.62 | 1.20 | no verdict |
| market: up | +0.0498 | left out | left out | 58 | 4.8 | left out | 0.64 | 0.98 | no verdict |
| sector: Banks / Financials | +0.0190 | left out | left out | 71 | 5.9 | left out | 0.48 | 0.22 | no verdict |
| sector: Biotech / Pharma | +0.1371 | left out | left out | 71 | 5.9 | left out | 0.73 | 1.49 | no verdict |
| sector: Energy | +0.1179 | left out | left out | 71 | 5.9 | left out | 0.68 | 1.22 | no verdict |
| sector: General | +0.0801 | left out | left out | 20 | 1.7 | left out | 0.70 | 1.90 | no verdict |
| sector: Healthcare Services | +0.0673 | left out | left out | 71 | 5.9 | left out | 0.58 | 0.90 | no verdict |
| sector: Industrials / Materials | +0.0127 | left out | left out | 71 | 5.9 | left out | 0.54 | 0.29 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | -0.0561 | left out | left out | 71 | 5.9 | left out | 0.42 | -0.97 | no verdict |
| sector: Technology / Software | +0.0081 | left out | left out | 71 | 5.9 | left out | 0.54 | 0.17 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0193 | left out | left out | 71 | 5.9 | left out | 0.61 | 0.65 | no verdict |
| size-neutral | +0.0525 | left out | left out | 71 | 5.9 | left out | 0.62 | 1.07 | no verdict |

Names left out of the sector-neutral figure: 0; of the size-neutral: 628.

## 9. Coverage

All: 41160 of 50953 name-months have a value (80.8%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6327 | 5312 | 84.0 |
| Biotech / Pharma | 2683 | 2407 | 89.7 |
| Energy | 2698 | 2432 | 90.1 |
| General | 2309 | 2042 | 88.4 |
| Healthcare Services | 3307 | 2949 | 89.2 |
| Industrials / Materials | 10102 | 6685 | 66.2 |
| Real Estate / REITs | 3074 | 2773 | 90.2 |
| Retail / Consumer | 8684 | 6243 | 71.9 |
| Technology / Software | 6925 | 6381 | 92.1 |
| Telecom / Media | 1695 | 1163 | 68.6 |
| Utilities | 3002 | 2773 | 92.4 |

Lowest months: 2016-01-04: 0.0%; 2016-02-01: 0.0%; 2016-03-01: 0.0%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 7 (2016-01, 2016-02, 2016-03, 2016-04, 2016-05, 2016-06, 2016-07).

Names the price door refused: 6 (no price file: 6; any other reason: 0). ACE: no price file. DISCK: no price file. FOX: no price file. GOOG: no price file. NWS: no price file. UA: no price file.

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.226% a hold; CMA -0.025; HML +0.058; Mkt-RF -0.067; Mom +0.132; RMW +0.056; SMB +0.180. R squared 0.126, 94 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

