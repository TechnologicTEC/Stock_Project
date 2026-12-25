# WS02-CFOA on sp500

Workstream ws-02. Inputs: operating_cash_flow, assets, sic_codes. Lag rule: filed figures by the day each became public, up to the as-of day, the prior month's last trading day; no period ended over 200 days before it. Expected sign: 1. Reference: none on the list: a part of Asness, Frazzini and Pedersen (2019), Review of Accounting Studies 24.
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit 83d9d09153caa7ae9ae95ad7c55334e5720e0baa, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp500.parquet, SHA-256 ce1b48fe9a4d7c7bc93e998e4996bdfa8938cb9227f1fa1b97a30e949a549e49; the run is on 50953 member months in 101 months.
The lab's table sic_codes was handed to the feature: universe_sp500.parquet, SHA-256 a67ab613721e33b4379c8a2830ebf30a1b9720bfc96c8c11fe126bddce9867eb. A known limit: the SIC code is today's, applied to the past (registry WS00-L1): no free dated source of codes was found, so how many names changed industry in the window is not known.
The lab's table filed_figures was handed to the feature: filed_figures_sp500.parquet, SHA-256 5c3629cb977b4cab6318ce9aeaeb88ebded3e3bb77c3c42cceb1a70c513961ff. A known limit: the score's four controls still skip the fourth quarter on about 84% of name-dates, and these figures do not. So a value or quality entry can look new only because it repairs that flaw, and its findings report says so beside the incremental row.
The lab's table filed_for was handed to the feature: filed_for_sp500.parquet, SHA-256 e87b3578edbbca731f42a70ef87319b59bd28579b109f261973a96fce635d68f. A known limit: a name with no company number that month has no row, and nor has one ruled blank there because the lab's lists gave it another company (JCI, CB, KNX and AVGO: filed_for_rulings.csv).
The lab's table market_caps was handed to the feature: universe_sp500.parquet, SHA-256 a67ab613721e33b4379c8a2830ebf30a1b9720bfc96c8c11fe126bddce9867eb. A known limit: it needs a close on the day, so January 2016, scored before the first bar, has none. Its share count is the newer of two filed ones, at most 200 days old. JCI's is blank to August 2016, where the universe table has another company's share count.

## Registered, and the verdict at the registered tier

Registry entry WS02-CFOA (ws_02.yaml, at commit 83d9d09): tier B, predicted sign +1, noise seed 2000006.

**The verdict at the registered tier (Tier B, both bars at 0.5%): NOT SHOWN.** The headline rank IC at 21 trading days, on every month, held to both bars at 0.5%: t 1.44; Student's bar 2.87; noise bar 3.26, from 20000 sticky noise features.

The headline is judged in the S&P 500 (PROGRAM.md Section 6.4): this is the figure the tier's bar is asked of. Promotion is that section's: this verdict is one of the things it asks.

The FDR step's input (no verdict is taken from it): p = 0.2167, the larger of the Student's p (0.1538) and the share of the 20000 noise features at or beyond its |t| (0.2167). PROGRAM.md Section 6.4.

Run 1 of WS02-CFOA in the sp500.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0178 | 1.44 | 1.44 | 101 | 101.0 | 1.98 | 2.23 | 0.57 | 0.50 | no |
| 63 trading days | +0.0355 | left out | left out | 97 | 32.3 | left out | left out | 0.65 | 0.87 | no verdict |
| 126 trading days | +0.0656 | left out | left out | 90 | 15.0 | left out | left out | 0.71 | 1.64 | no verdict |
| 252 trading days | +0.0952 | left out | left out | 78 | 6.5 | left out | left out | 0.74 | 2.75 | no verdict |

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0210 at 21 trading days, t 1.70, 101 dates. The price-only door refused 6 name(s): ACE: no price file; DISCK: no price file; FOX: no price file; GOOG: no price file; NWS: no price file; UA: no price file.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 2000006. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 1.44 | 1.98 | 2.23 (2.18 to 2.32) | 22.80% | 8.72% | 4000 | no |
| 21 | by split: discovery | 1.47 | 1.99 | 2.22 (2.17 to 2.29) | 20.70% | 7.95% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 0.39 | 2.04 | 2.27 (2.19 to 2.35) | 73.15% | 7.42% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 1.31 | 1.98 | 2.38 (2.31 to 2.46) | 26.97% | 9.93% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (32 dates) | 1.82 | 2.04 | 2.24 (2.18 to 2.30) | 11.60% | 7.62% | 4000 | no |
| 126 | the fixed offset (15 dates) | 1.91 | 2.14 | 2.18 (2.10 to 2.25) | 8.38% | 5.22% | 4000 | no |

The noise features' t values are in research/workstreams/ws_02/results/WS02-CFOA_sp500_noise1.json: every noise bar here can be made from them again.

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 1.44 | 2.87 | 3.26 (3.20 to 3.34) | 21.68% | 1.27% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-01 | 32 | +0.0423 | 1.82 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | +0.0376 | 1.59 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | +0.0265 | 0.95 | - | no verdict |
| 126 | 0 (fixed) | 2016-01 | 15 | +0.0597 | 1.91 | 2.14 | no |
| 126 | 1 | 2016-02 | 15 | +0.0621 | 1.72 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | +0.0692 | 1.62 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | +0.0823 | 2.39 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | +0.0678 | 1.92 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | +0.0516 | 1.29 | - | no verdict |
| 252 | 0 (fixed) | 2016-01 | 7 | +0.0849 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | +0.1045 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | +0.0889 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | +0.0862 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | +0.1011 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | +0.0948 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | +0.1107 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | +0.0942 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | +0.1111 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | +0.0998 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | +0.0805 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | +0.0881 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.13 | -0.13 | -0.02 | +0.05 | +0.23 | +0.36 | no |
| 63 | -0.55 | -0.42 | -0.01 | +0.21 | +0.76 | +1.32 | rising |
| 126 | -1.55 | -0.68 | -0.23 | +0.65 | +1.79 | +3.33 | rising |
| 252 | -3.39 | -1.52 | -0.83 | +1.19 | +4.51 | +7.90 | rising |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 101 (the top fifth's edge: 0); at 63 trading days 0 of 97 (the top fifth's edge: 0); at 126 trading days 0 of 90 (the top fifth's edge: 0); at 252 trading days 0 of 78 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.23 | +0.16 | 101 | 101 |
| 63 | +0.76 | +0.47 | 97 | 97 |
| 126 | +1.79 | +1.12 | 90 | 90 |
| 252 | +4.51 | +2.63 | 78 | 78 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0178 |
| 63 | +0.0355 |
| 126 | +0.0656 |
| 252 | +0.0952 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.059. Cost drag at 10 basis points a side: 0.14% a year.

Months in which equal values cross the edge of the top fifth: 0 of 101.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0127 (t 1.31, Newey-West t 1.31, bar 1.98, 99 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.38, is shown beside it: no verdict is taken from it.
Measured on 99 months and 26838 name-months (271 names a month on average); the headline on 101 months and 38003 name-months (376 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0292 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 25650 name-months (270 names a month on average); the headline on 97 months and 36418 name-months (375 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0539 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 23564 name-months (268 names a month on average); the headline on 90 months and 33653 name-months (374 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0739 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 20049 name-months (264 names a month on average); the headline on 78 months and 28920 name-months (371 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0217 | 1.47 | 1.47 | 70 | 70.0 | 1.99 | 0.59 | 0.61 | the predicted sign: yes |
| split: validation | +0.0091 | 0.39 | 0.39 | 31 | 31.0 | 2.04 | 0.55 | 0.24 | the predicted sign: yes |
| block: 2016-2018 | +0.0173 | 1.05 | 1.05 | 36 | 36.0 | 2.03 | 0.61 | 0.60 | no verdict: no noise bar |
| block: 2019-2021 | +0.0305 | 1.19 | 1.19 | 36 | 36.0 | 2.03 | 0.56 | 0.69 | no verdict: no noise bar |
| block: 2022-2024 | +0.0027 | 0.13 | 0.13 | 29 | 29.0 | 2.05 | 0.55 | 0.08 | no verdict: no noise bar |
| market: down | +0.0169 | 0.66 | 0.66 | 36 | 36.0 | 2.03 | 0.53 | 0.38 | no verdict: no noise bar |
| market: up | +0.0183 | 1.38 | 1.38 | 65 | 65.0 | 2.00 | 0.60 | 0.59 | no verdict: no noise bar |
| sector: Banks / Financials | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Biotech / Pharma | +0.0617 | 2.75 | 2.75 | 98 | 98.0 | 1.98 | 0.63 | 0.96 | no verdict: no noise bar |
| sector: Energy | -0.0218 | -0.86 | -0.86 | 96 | 96.0 | 1.99 | 0.49 | -0.30 | no verdict: no noise bar |
| sector: General | +0.0545 | 2.09 | 2.09 | 75 | 75.0 | 1.99 | 0.51 | 0.84 | no verdict: no noise bar |
| sector: Healthcare Services | +0.0350 | 1.15 | 1.15 | 99 | 99.0 | 1.98 | 0.54 | 0.40 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0006 | 0.04 | 0.04 | 101 | 101.0 | 1.98 | 0.51 | 0.01 | no verdict: no noise bar |
| sector: Real Estate / REITs | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0410 | 2.14 | 2.14 | 101 | 101.0 | 1.98 | 0.61 | 0.74 | no verdict: no noise bar |
| sector: Technology / Software | +0.0096 | 0.56 | 0.56 | 101 | 101.0 | 1.98 | 0.48 | 0.19 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | -0.0281 | -1.39 | -1.39 | 101 | 101.0 | 1.98 | 0.41 | -0.48 | no verdict: no noise bar |
| sector-neutral | +0.0175 | 1.76 | 1.76 | 101 | 101.0 | 1.98 | 0.57 | 0.61 | no verdict: no noise bar |
| size-neutral | +0.0157 | 1.35 | 1.35 | 100 | 100.0 | 1.98 | 0.55 | 0.47 | no verdict: no noise bar |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Real Estate / REITs: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 19).

Names left out of the sector-neutral figure: 18; of the size-neutral: 1050.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0442 | left out | left out | 68 | 22.7 | left out | 0.69 | 1.05 | no verdict |
| split: validation | +0.0151 | left out | left out | 29 | 9.7 | left out | 0.55 | 0.40 | no verdict |
| block: 2016-2018 | +0.0452 | left out | left out | 36 | 12.0 | left out | 0.75 | 1.44 | no verdict |
| block: 2019-2021 | +0.0302 | left out | left out | 34 | 11.3 | left out | 0.59 | 0.57 | no verdict |
| block: 2022-2024 | +0.0292 | left out | left out | 27 | 9.0 | left out | 0.59 | 0.83 | no verdict |
| market: down | +0.0447 | left out | left out | 28 | 9.3 | left out | 0.61 | 1.09 | no verdict |
| market: up | +0.0318 | left out | left out | 69 | 23.0 | left out | 0.67 | 0.78 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | +0.1055 | left out | left out | 94 | 31.3 | left out | 0.72 | 1.85 | no verdict |
| sector: Energy | -0.0271 | left out | left out | 92 | 30.7 | left out | 0.50 | -0.42 | no verdict |
| sector: General | +0.0505 | left out | left out | 71 | 23.7 | left out | 0.56 | 0.73 | no verdict |
| sector: Healthcare Services | +0.0879 | left out | left out | 95 | 31.7 | left out | 0.67 | 1.02 | no verdict |
| sector: Industrials / Materials | -0.0047 | left out | left out | 97 | 32.3 | left out | 0.51 | -0.09 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0645 | left out | left out | 97 | 32.3 | left out | 0.71 | 1.07 | no verdict |
| sector: Technology / Software | +0.0162 | left out | left out | 97 | 32.3 | left out | 0.58 | 0.30 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0076 | left out | left out | 97 | 32.3 | left out | 0.45 | -0.12 | no verdict |
| sector-neutral | +0.0295 | left out | left out | 97 | 32.3 | left out | 0.65 | 0.93 | no verdict |
| size-neutral | +0.0314 | left out | left out | 96 | 32.0 | left out | 0.60 | 0.81 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Real Estate / REITs: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 19).

Names left out of the sector-neutral figure: 18; of the size-neutral: 1028.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0681 | left out | left out | 65 | 10.8 | left out | 0.68 | 1.66 | no verdict |
| split: validation | +0.0592 | left out | left out | 25 | 4.2 | left out | 0.80 | 1.55 | no verdict |
| block: 2016-2018 | +0.0701 | left out | left out | 36 | 6.0 | left out | 0.78 | 2.17 | no verdict |
| block: 2019-2021 | +0.0463 | left out | left out | 31 | 5.2 | left out | 0.52 | 0.87 | no verdict |
| block: 2022-2024 | +0.0846 | left out | left out | 23 | 3.8 | left out | 0.87 | 2.86 | no verdict |
| market: down | +0.0726 | left out | left out | 19 | 3.2 | left out | 0.68 | 1.60 | no verdict |
| market: up | +0.0638 | left out | left out | 71 | 11.8 | left out | 0.72 | 1.65 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | +0.1630 | left out | left out | 87 | 14.5 | left out | 0.83 | 2.96 | no verdict |
| sector: Energy | -0.0556 | left out | left out | 85 | 14.2 | left out | 0.39 | -0.80 | no verdict |
| sector: General | +0.0707 | left out | left out | 64 | 10.7 | left out | 0.53 | 1.06 | no verdict |
| sector: Healthcare Services | +0.1276 | left out | left out | 88 | 14.7 | left out | 0.64 | 1.56 | no verdict |
| sector: Industrials / Materials | +0.0122 | left out | left out | 90 | 15.0 | left out | 0.59 | 0.25 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.1037 | left out | left out | 90 | 15.0 | left out | 0.80 | 1.73 | no verdict |
| sector: Technology / Software | +0.0158 | left out | left out | 90 | 15.0 | left out | 0.52 | 0.28 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0219 | left out | left out | 90 | 15.0 | left out | 0.49 | -0.35 | no verdict |
| sector-neutral | +0.0442 | left out | left out | 90 | 15.0 | left out | 0.71 | 1.37 | no verdict |
| size-neutral | +0.0591 | left out | left out | 89 | 14.8 | left out | 0.71 | 1.56 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Real Estate / REITs: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 19).

Names left out of the sector-neutral figure: 18; of the size-neutral: 990.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0998 | left out | left out | 58 | 4.8 | left out | 0.74 | 2.81 | no verdict |
| split: validation | +0.0822 | left out | left out | 20 | 1.7 | left out | 0.75 | 2.55 | no verdict |
| block: 2016-2018 | +0.0826 | left out | left out | 36 | 3.0 | left out | 0.69 | 2.43 | no verdict |
| block: 2019-2021 | +0.1055 | left out | left out | 24 | 2.0 | left out | 0.75 | 2.52 | no verdict |
| block: 2022-2024 | +0.1068 | left out | left out | 18 | 1.5 | left out | 0.83 | 4.28 | no verdict |
| market: down | +0.0643 | left out | left out | 13 | 1.1 | left out | 0.69 | 1.95 | no verdict |
| market: up | +0.1014 | left out | left out | 65 | 5.4 | left out | 0.75 | 2.91 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | +0.1633 | left out | left out | 75 | 6.2 | left out | 0.80 | 3.07 | no verdict |
| sector: Energy | -0.1127 | left out | left out | 73 | 6.1 | left out | 0.34 | -2.01 | no verdict |
| sector: General | +0.1308 | left out | left out | 52 | 4.3 | left out | 0.71 | 2.32 | no verdict |
| sector: Healthcare Services | +0.1579 | left out | left out | 76 | 6.3 | left out | 0.66 | 1.82 | no verdict |
| sector: Industrials / Materials | -0.0000 | left out | left out | 78 | 6.5 | left out | 0.51 | -0.00 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.1253 | left out | left out | 78 | 6.5 | left out | 0.77 | 2.37 | no verdict |
| sector: Technology / Software | +0.0489 | left out | left out | 78 | 6.5 | left out | 0.63 | 0.89 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0079 | left out | left out | 78 | 6.5 | left out | 0.54 | 0.11 | no verdict |
| sector-neutral | +0.0527 | left out | left out | 78 | 6.5 | left out | 0.65 | 2.06 | no verdict |
| size-neutral | +0.0872 | left out | left out | 77 | 6.4 | left out | 0.78 | 2.57 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Real Estate / REITs: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 19).

Names left out of the sector-neutral figure: 18; of the size-neutral: 924.

## 9. Coverage

All: 38361 of 50953 name-months have a value (75.3%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6327 | 0 | 0.0 |
| Biotech / Pharma | 2683 | 2495 | 93.0 |
| Energy | 2698 | 2534 | 93.9 |
| General | 2309 | 2208 | 95.6 |
| Healthcare Services | 3307 | 2593 | 78.4 |
| Industrials / Materials | 10102 | 9355 | 92.6 |
| Real Estate / REITs | 3074 | 0 | 0.0 |
| Retail / Consumer | 8684 | 8175 | 94.1 |
| Technology / Software | 6925 | 6521 | 94.2 |
| Telecom / Media | 1695 | 1600 | 94.4 |
| Utilities | 3002 | 2862 | 95.3 |

Lowest months: 2018-11-01: 65.7%; 2018-12-03: 65.7%; 2018-02-01: 65.9%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 0.

Names the price door refused: 6 (no price file: 6; any other reason: 0). ACE: no price file. DISCK: no price file. FOX: no price file. GOOG: no price file. NWS: no price file. UA: no price file.

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.199% a hold; CMA +0.005; HML -0.246; Mkt-RF -0.009; Mom +0.045; RMW +0.085; SMB -0.030. R squared 0.423, 101 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

