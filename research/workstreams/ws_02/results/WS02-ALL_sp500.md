# WS02-ALL on sp500

Workstream ws-02. Inputs: WS02-GPA, WS02-NOA, WS02-INVCH, WS02-PACC, WS02-ACCR, WS02-CFOA, WS02-DGPA. Lag rule: each member's own: all of them read the one view, cut off at the as-of day. Expected sign: 1. Reference: none: the equal-weight average of this workstream's own entries.
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit e59d8dadef3bf8b45dd50bd4f1a67d42a7ea0d3d, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp500.parquet, SHA-256 ce1b48fe9a4d7c7bc93e998e4996bdfa8938cb9227f1fa1b97a30e949a549e49; the run is on 50953 member months in 101 months.
The lab's table sic_codes was handed to the feature: universe_sp500.parquet, SHA-256 a67ab613721e33b4379c8a2830ebf30a1b9720bfc96c8c11fe126bddce9867eb. A known limit: the SIC code is today's, applied to the past (registry WS00-L1): no free dated source of codes was found, so how many names changed industry in the window is not known.
The lab's table filed_figures was handed to the feature: filed_figures_sp500.parquet, SHA-256 5c3629cb977b4cab6318ce9aeaeb88ebded3e3bb77c3c42cceb1a70c513961ff. A known limit: the score's four controls still skip the fourth quarter on about 84% of name-dates, and these figures do not. So a value or quality entry can look new only because it repairs that flaw, and its findings report says so beside the incremental row.
The lab's table filed_for was handed to the feature: filed_for_sp500.parquet, SHA-256 e87b3578edbbca731f42a70ef87319b59bd28579b109f261973a96fce635d68f. A known limit: a name with no company number that month has no row, and nor has one ruled blank there because the lab's lists gave it another company (JCI, CB, KNX and AVGO: filed_for_rulings.csv).
The lab's table market_caps was handed to the feature: universe_sp500.parquet, SHA-256 a67ab613721e33b4379c8a2830ebf30a1b9720bfc96c8c11fe126bddce9867eb. A known limit: it needs a close on the day, so January 2016, scored before the first bar, has none. Its share count is the newer of two filed ones, at most 200 days old. JCI's is blank to August 2016, where the universe table has another company's share count.

## Registered, and the verdict at the registered tier

Registry entry WS02-ALL (ws_02.yaml, at commit e59d8da): tier B, predicted sign +1, noise seed 2000008.

**The verdict at the registered tier (Tier B, both bars at 0.5%): NOT SHOWN.** The headline rank IC at 21 trading days, on every month, held to both bars at 0.5%: t 0.51; Student's bar 2.87; noise bar 3.25, from 20000 sticky noise features.

The headline is judged in the S&P 500 (PROGRAM.md Section 6.4): this is the figure the tier's bar is asked of. Promotion is that section's: this verdict is one of the things it asks.

The FDR step's input (no verdict is taken from it): p = 0.6640, the larger of the Student's p (0.6105) and the share of the 20000 noise features at or beyond its |t| (0.6640). PROGRAM.md Section 6.4.

Run 1 of WS02-ALL in the sp500.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0041 | 0.51 | 0.51 | 101 | 101.0 | 1.98 | 2.29 | 0.50 | 0.18 | no |
| 63 trading days | +0.0162 | left out | left out | 97 | 32.3 | left out | left out | 0.57 | 0.67 | no verdict |
| 126 trading days | +0.0307 | left out | left out | 90 | 15.0 | left out | left out | 0.59 | 1.20 | no verdict |
| 252 trading days | +0.0307 | left out | left out | 78 | 6.5 | left out | left out | 0.62 | 1.33 | no verdict |

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0042 at 21 trading days, t 0.52, 101 dates. The price-only door refused 6 name(s): ACE: no price file; DISCK: no price file; FOX: no price file; GOOG: no price file; NWS: no price file; UA: no price file.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 2000008. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.51 | 1.98 | 2.29 (2.24 to 2.36) | 66.90% | 9.40% | 4000 | no |
| 21 | by split: discovery | 0.49 | 1.99 | 2.27 (2.21 to 2.32) | 67.55% | 7.98% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 0.19 | 2.04 | 2.28 (2.20 to 2.37) | 86.65% | 7.88% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | -1.21 | 1.98 | 2.32 (2.28 to 2.39) | 31.97% | 9.70% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (32 dates) | 1.73 | 2.04 | 2.34 (2.28 to 2.42) | 14.10% | 9.00% | 4000 | no |
| 126 | the fixed offset (15 dates) | 1.61 | 2.14 | 2.22 (2.14 to 2.28) | 15.02% | 5.62% | 4000 | no |

The noise features' t values are in research/workstreams/ws_02/results/WS02-ALL_sp500_noise1.json: every noise bar here can be made from them again.

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.51 | 2.87 | 3.25 (3.18 to 3.33) | 66.40% | 1.20% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-01 | 32 | +0.0226 | 1.73 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | +0.0215 | 1.42 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | +0.0043 | 0.27 | - | no verdict |
| 126 | 0 (fixed) | 2016-01 | 15 | +0.0360 | 1.61 | 2.14 | no |
| 126 | 1 | 2016-02 | 15 | +0.0332 | 1.43 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | +0.0235 | 1.15 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | +0.0369 | 1.77 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | +0.0338 | 1.33 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | +0.0196 | 0.71 | - | no verdict |
| 252 | 0 (fixed) | 2016-01 | 7 | +0.0293 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | +0.0280 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | +0.0289 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | +0.0422 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | +0.0429 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | +0.0207 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | +0.0550 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | +0.0469 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | +0.0312 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | +0.0237 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | +0.0174 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | +0.0007 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.09 | -0.08 | +0.08 | -0.07 | +0.17 | +0.26 | no |
| 63 | -0.36 | -0.33 | +0.21 | +0.04 | +0.43 | +0.79 | no |
| 126 | -1.19 | -0.55 | +0.23 | +0.81 | +0.69 | +1.88 | no |
| 252 | -1.73 | -0.81 | +0.08 | +1.32 | +1.10 | +2.83 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 101 (the top fifth's edge: 0); at 63 trading days 0 of 97 (the top fifth's edge: 0); at 126 trading days 0 of 90 (the top fifth's edge: 0); at 252 trading days 0 of 78 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.17 | +0.08 | 101 | 101 |
| 63 | +0.43 | +0.13 | 97 | 97 |
| 126 | +0.69 | +0.08 | 90 | 90 |
| 252 | +1.10 | -0.57 | 78 | 78 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0041 |
| 63 | +0.0162 |
| 126 | +0.0307 |
| 252 | +0.0307 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.127. Cost drag at 10 basis points a side: 0.30% a year.

Months in which equal values cross the edge of the top fifth: 2 of 101.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0096 (t -1.21, Newey-West t -1.21, bar 1.98, 99 dates). In the predicted direction: no (the feature's predicted sign: positive). Its own noise bar, 2.32, is shown beside it: no verdict is taken from it.
Measured on 99 months and 23437 name-months (237 names a month on average); the headline on 101 months and 32998 name-months (327 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0026 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 22356 name-months (235 names a month on average); the headline on 97 months and 31565 name-months (325 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0103 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 20477 name-months (233 names a month on average); the headline on 90 months and 29102 name-months (323 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0040 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 17298 name-months (228 names a month on average); the headline on 78 months and 24847 name-months (319 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0047 | 0.49 | 0.49 | 70 | 70.0 | 1.99 | 0.51 | 0.20 | the predicted sign: yes |
| split: validation | +0.0028 | 0.19 | 0.19 | 31 | 31.0 | 2.04 | 0.48 | 0.12 | the predicted sign: yes |
| block: 2016-2018 | +0.0153 | 1.03 | 1.03 | 36 | 36.0 | 2.03 | 0.61 | 0.59 | no verdict: no noise bar |
| block: 2019-2021 | -0.0025 | -0.21 | -0.21 | 36 | 36.0 | 2.03 | 0.42 | -0.12 | no verdict: no noise bar |
| block: 2022-2024 | -0.0015 | -0.09 | -0.09 | 29 | 29.0 | 2.05 | 0.48 | -0.06 | no verdict: no noise bar |
| market: down | +0.0173 | 1.21 | 1.21 | 36 | 36.0 | 2.03 | 0.58 | 0.70 | no verdict: no noise bar |
| market: up | -0.0032 | -0.32 | -0.32 | 65 | 65.0 | 2.00 | 0.46 | -0.14 | no verdict: no noise bar |
| sector: Banks / Financials | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Biotech / Pharma | +0.0485 | 1.49 | 1.49 | 71 | 71.0 | 1.99 | 0.56 | 0.61 | no verdict: no noise bar |
| sector: Energy | -0.0366 | -1.07 | -1.07 | 61 | 61.0 | 2.00 | 0.41 | -0.47 | no verdict: no noise bar |
| sector: General | -0.0305 | -0.42 | -0.42 | 20 | 20.0 | 2.09 | 0.50 | -0.33 | no verdict: no noise bar |
| sector: Healthcare Services | +0.0086 | 0.32 | 0.32 | 96 | 96.0 | 1.99 | 0.51 | 0.11 | no verdict: no noise bar |
| sector: Industrials / Materials | -0.0014 | -0.10 | -0.10 | 101 | 101.0 | 1.98 | 0.53 | -0.03 | no verdict: no noise bar |
| sector: Real Estate / REITs | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0215 | 1.35 | 1.35 | 101 | 101.0 | 1.98 | 0.57 | 0.47 | no verdict: no noise bar |
| sector: Technology / Software | -0.0104 | -0.72 | -0.72 | 101 | 101.0 | 1.98 | 0.48 | -0.25 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | +0.0002 | 0.01 | 0.01 | 58 | 58.0 | 2.00 | 0.53 | 0.00 | no verdict: no noise bar |
| sector-neutral | +0.0077 | 1.01 | 1.01 | 101 | 101.0 | 1.98 | 0.58 | 0.35 | no verdict: no noise bar |
| size-neutral | +0.0009 | 0.11 | 0.11 | 100 | 100.0 | 1.98 | 0.50 | 0.04 | no verdict: no noise bar |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Real Estate / REITs: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 17).

Names left out of the sector-neutral figure: 0; of the size-neutral: 951.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0212 | left out | left out | 68 | 22.7 | left out | 0.59 | 0.85 | no verdict |
| split: validation | +0.0045 | left out | left out | 29 | 9.7 | left out | 0.52 | 0.20 | no verdict |
| block: 2016-2018 | +0.0379 | left out | left out | 36 | 12.0 | left out | 0.61 | 1.42 | no verdict |
| block: 2019-2021 | +0.0020 | left out | left out | 34 | 11.3 | left out | 0.56 | 0.09 | no verdict |
| block: 2022-2024 | +0.0051 | left out | left out | 27 | 9.0 | left out | 0.52 | 0.23 | no verdict |
| market: down | +0.0202 | left out | left out | 28 | 9.3 | left out | 0.54 | 0.80 | no verdict |
| market: up | +0.0145 | left out | left out | 69 | 23.0 | left out | 0.58 | 0.61 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | +0.0548 | left out | left out | 67 | 22.3 | left out | 0.55 | 0.71 | no verdict |
| sector: Energy | -0.0187 | left out | left out | 59 | 19.7 | left out | 0.46 | -0.28 | no verdict |
| sector: General | -0.0519 | left out | left out | 18 | 6.0 | left out | 0.39 | -0.63 | no verdict |
| sector: Healthcare Services | +0.0426 | left out | left out | 92 | 30.7 | left out | 0.53 | 0.56 | no verdict |
| sector: Industrials / Materials | +0.0136 | left out | left out | 97 | 32.3 | left out | 0.52 | 0.38 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0509 | left out | left out | 97 | 32.3 | left out | 0.63 | 1.11 | no verdict |
| sector: Technology / Software | -0.0062 | left out | left out | 97 | 32.3 | left out | 0.46 | -0.15 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0094 | left out | left out | 54 | 18.0 | left out | 0.50 | 0.15 | no verdict |
| sector-neutral | +0.0217 | left out | left out | 97 | 32.3 | left out | 0.51 | 1.04 | no verdict |
| size-neutral | +0.0095 | left out | left out | 96 | 32.0 | left out | 0.55 | 0.39 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Real Estate / REITs: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 17).

Names left out of the sector-neutral figure: 0; of the size-neutral: 931.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0369 | left out | left out | 65 | 10.8 | left out | 0.60 | 1.34 | no verdict |
| split: validation | +0.0143 | left out | left out | 25 | 4.2 | left out | 0.56 | 0.74 | no verdict |
| block: 2016-2018 | +0.0585 | left out | left out | 36 | 6.0 | left out | 0.67 | 2.04 | no verdict |
| block: 2019-2021 | +0.0051 | left out | left out | 31 | 5.2 | left out | 0.48 | 0.21 | no verdict |
| block: 2022-2024 | +0.0216 | left out | left out | 23 | 3.8 | left out | 0.61 | 1.17 | no verdict |
| market: down | +0.0196 | left out | left out | 19 | 3.2 | left out | 0.53 | 0.90 | no verdict |
| market: up | +0.0336 | left out | left out | 71 | 11.8 | left out | 0.61 | 1.27 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | +0.0792 | left out | left out | 60 | 10.0 | left out | 0.65 | 1.09 | no verdict |
| sector: Energy | -0.0460 | left out | left out | 58 | 9.7 | left out | 0.36 | -0.73 | no verdict |
| sector: General | +0.0490 | left out | left out | 14 | 2.3 | left out | 0.50 | 0.64 | no verdict |
| sector: Healthcare Services | +0.0570 | left out | left out | 85 | 14.2 | left out | 0.58 | 0.86 | no verdict |
| sector: Industrials / Materials | +0.0281 | left out | left out | 90 | 15.0 | left out | 0.57 | 0.79 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0714 | left out | left out | 90 | 15.0 | left out | 0.61 | 1.42 | no verdict |
| sector: Technology / Software | -0.0297 | left out | left out | 90 | 15.0 | left out | 0.38 | -0.79 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0159 | left out | left out | 49 | 8.2 | left out | 0.49 | 0.35 | no verdict |
| sector-neutral | +0.0291 | left out | left out | 90 | 15.0 | left out | 0.63 | 1.34 | no verdict |
| size-neutral | +0.0200 | left out | left out | 89 | 14.8 | left out | 0.57 | 0.73 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Real Estate / REITs: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 17).

Names left out of the sector-neutral figure: 0; of the size-neutral: 897.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0358 | left out | left out | 58 | 4.8 | left out | 0.62 | 1.38 | no verdict |
| split: validation | +0.0159 | left out | left out | 20 | 1.7 | left out | 0.60 | 1.40 | no verdict |
| block: 2016-2018 | +0.0429 | left out | left out | 36 | 3.0 | left out | 0.53 | 1.37 | no verdict |
| block: 2019-2021 | +0.0183 | left out | left out | 24 | 2.0 | left out | 0.71 | 1.33 | no verdict |
| block: 2022-2024 | +0.0227 | left out | left out | 18 | 1.5 | left out | 0.67 | 2.22 | no verdict |
| market: down | +0.0124 | left out | left out | 13 | 1.1 | left out | 0.62 | 1.14 | no verdict |
| market: up | +0.0343 | left out | left out | 65 | 5.4 | left out | 0.62 | 1.39 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | +0.0747 | left out | left out | 48 | 4.0 | left out | 0.56 | 0.92 | no verdict |
| sector: Energy | -0.1261 | left out | left out | 51 | 4.2 | left out | 0.24 | -2.30 | no verdict |
| sector: General | -0.0393 | left out | left out | 6 | 1.0 | left out | 0.33 | -0.55 | no verdict |
| sector: Healthcare Services | +0.1502 | left out | left out | 73 | 6.1 | left out | 0.79 | 2.57 | no verdict |
| sector: Industrials / Materials | -0.0024 | left out | left out | 78 | 6.5 | left out | 0.49 | -0.09 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0687 | left out | left out | 78 | 6.5 | left out | 0.63 | 1.37 | no verdict |
| sector: Technology / Software | -0.0463 | left out | left out | 78 | 6.5 | left out | 0.35 | -1.15 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0061 | left out | left out | 38 | 3.2 | left out | 0.47 | 0.11 | no verdict |
| sector-neutral | +0.0206 | left out | left out | 78 | 6.5 | left out | 0.55 | 0.98 | no verdict |
| size-neutral | +0.0187 | left out | left out | 77 | 6.4 | left out | 0.55 | 0.75 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Real Estate / REITs: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 17).

Names left out of the sector-neutral figure: 0; of the size-neutral: 834.

## 9. Coverage

All: 33328 of 50953 name-months have a value (65.4%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6327 | 0 | 0.0 |
| Biotech / Pharma | 2683 | 2265 | 84.4 |
| Energy | 2698 | 2063 | 76.5 |
| General | 2309 | 1631 | 70.6 |
| Healthcare Services | 3307 | 2446 | 74.0 |
| Industrials / Materials | 10102 | 7749 | 76.7 |
| Real Estate / REITs | 3074 | 0 | 0.0 |
| Retail / Consumer | 8684 | 7779 | 89.6 |
| Technology / Software | 6925 | 5964 | 86.1 |
| Telecom / Media | 1695 | 1459 | 86.1 |
| Utilities | 3002 | 1972 | 65.7 |

Lowest months: 2017-06-01: 52.9%; 2017-07-03: 52.9%; 2018-12-03: 54.5%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 0.

Names the price door refused: 6 (no price file: 6; any other reason: 0). ACE: no price file. DISCK: no price file. FOX: no price file. GOOG: no price file. NWS: no price file. UA: no price file.

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.144% a hold; CMA +0.091; HML -0.050; Mkt-RF +0.031; Mom -0.001; RMW -0.009; SMB +0.011. R squared 0.034, 101 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

