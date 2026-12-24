# WS02-NOA on sp500

Workstream ws-02. Inputs: long_term_debt, long_term_debt_total, minority_interest, equity, cash, short_term_investments, assets, operating_cash_flow, sic_codes. Lag rule: filed figures by the day each became public, up to the as-of day, the prior month's last trading day; no period ended over 200 days before it. Expected sign: 1. Reference: Hirshleifer, Hou, Teoh and Zhang (2004), Journal of Accounting and Economics 38.
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit fb4960267c76e141e69651946df0848027e3470d, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp500.parquet, SHA-256 ce1b48fe9a4d7c7bc93e998e4996bdfa8938cb9227f1fa1b97a30e949a549e49; the run is on 50953 member months in 101 months.
The lab's table sic_codes was handed to the feature: universe_sp500.parquet, SHA-256 a67ab613721e33b4379c8a2830ebf30a1b9720bfc96c8c11fe126bddce9867eb. A known limit: the SIC code is today's, applied to the past (registry WS00-L1): no free dated source of codes was found, so how many names changed industry in the window is not known.
The lab's table filed_figures was handed to the feature: filed_figures_sp500.parquet, SHA-256 5c3629cb977b4cab6318ce9aeaeb88ebded3e3bb77c3c42cceb1a70c513961ff. A known limit: the score's four controls still skip the fourth quarter on about 84% of name-dates, and these figures do not. So a value or quality entry can look new only because it repairs that flaw, and its findings report says so beside the incremental row.
The lab's table filed_for was handed to the feature: filed_for_sp500.parquet, SHA-256 e87b3578edbbca731f42a70ef87319b59bd28579b109f261973a96fce635d68f. A known limit: a name with no company number that month has no row, and nor has one ruled blank there because the lab's lists gave it another company (JCI, CB, KNX and AVGO: filed_for_rulings.csv).
The lab's table market_caps was handed to the feature: universe_sp500.parquet, SHA-256 a67ab613721e33b4379c8a2830ebf30a1b9720bfc96c8c11fe126bddce9867eb. A known limit: it needs a close on the day, so January 2016, scored before the first bar, has none. Its share count is the newer of two filed ones, at most 200 days old. JCI's is blank to August 2016, where the universe table has another company's share count.

## Registered, and the verdict at the registered tier

Registry entry WS02-NOA (ws_02.yaml, at commit fb49602): tier A, predicted sign +1, noise seed 2000002.

**The verdict at the registered tier (Tier A, both bars at 5%): NOT SHOWN.** The headline rank IC at 21 trading days, on every month, held to both bars at 5%: t 1.83; Student's bar 1.98; noise bar 2.25, from 4000 sticky noise features.

The headline is judged in the S&P 500 (PROGRAM.md Section 6.4): this is the figure the tier's bar is asked of. Promotion is that section's: this verdict is one of the things it asks.

The FDR step's input (no verdict is taken from it): p = 0.1009, the larger of the Student's p (0.0696) and the share of the 20000 noise features at or beyond its |t| (0.1009). PROGRAM.md Section 6.4.

Run 1 of WS02-NOA in the sp500.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0142 | 1.83 | 1.83 | 101 | 101.0 | 1.98 | 2.25 | 0.55 | 0.63 | no |
| 63 trading days | +0.0289 | left out | left out | 97 | 32.3 | left out | left out | 0.69 | 1.59 | no verdict |
| 126 trading days | +0.0420 | left out | left out | 90 | 15.0 | left out | left out | 0.72 | 2.14 | no verdict |
| 252 trading days | +0.0644 | left out | left out | 78 | 6.5 | left out | left out | 0.79 | 3.21 | no verdict |

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0140 at 21 trading days, t 1.82, 101 dates. The price-only door refused 6 name(s): ACE: no price file; DISCK: no price file; FOX: no price file; GOOG: no price file; NWS: no price file; UA: no price file.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 2000002. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 1.83 | 1.98 | 2.25 (2.17 to 2.31) | 10.93% | 8.43% | 4000 | no |
| 21 | by split: discovery | 2.22 | 1.99 | 2.20 (2.13 to 2.26) | 4.70% | 7.45% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 0.15 | 2.04 | 2.26 (2.18 to 2.34) | 90.10% | 7.58% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 0.45 | 1.98 | 2.29 (2.21 to 2.38) | 69.20% | 8.85% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (32 dates) | 2.18 | 2.04 | 2.32 (2.26 to 2.37) | 6.30% | 8.10% | 4000 | no |
| 126 | the fixed offset (15 dates) | 2.34 | 2.14 | 2.17 (2.10 to 2.26) | 3.67% | 5.30% | 4000 | yes |

The noise features' t values are in research/workstreams/ws_02/results/WS02-NOA_sp500_noise1.json: every noise bar here can be made from them again.

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 1.83 | 2.87 | 3.12 (3.04 to 3.20) | 10.09% | 0.95% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-01 | 32 | +0.0217 | 2.18 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | +0.0385 | 3.29 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | +0.0263 | 2.27 | - | no verdict |
| 126 | 0 (fixed) | 2016-01 | 15 | +0.0426 | 2.34 | 2.14 | yes |
| 126 | 1 | 2016-02 | 15 | +0.0518 | 2.97 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | +0.0332 | 2.05 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | +0.0265 | 1.43 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | +0.0441 | 2.73 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | +0.0544 | 2.60 | - | no verdict |
| 252 | 0 (fixed) | 2016-01 | 7 | +0.0524 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | +0.0597 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | +0.0671 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | +0.0715 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | +0.0679 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | +0.0662 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | +0.0886 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | +0.0849 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | +0.0655 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | +0.0567 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | +0.0526 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | +0.0399 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.16 | -0.08 | +0.05 | -0.11 | +0.29 | +0.46 | no |
| 63 | -0.56 | -0.31 | +0.25 | -0.39 | +1.00 | +1.56 | no |
| 126 | -1.26 | -0.95 | +0.58 | -0.53 | +2.14 | +3.40 | no |
| 252 | -2.92 | -1.63 | +0.35 | -0.59 | +4.73 | +7.65 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 101 (the top fifth's edge: 0); at 63 trading days 0 of 97 (the top fifth's edge: 0); at 126 trading days 0 of 90 (the top fifth's edge: 0); at 252 trading days 0 of 78 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.29 | +0.21 | 101 | 101 |
| 63 | +1.00 | +0.67 | 97 | 97 |
| 126 | +2.14 | +1.31 | 90 | 90 |
| 252 | +4.73 | +2.43 | 78 | 78 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0142 |
| 63 | +0.0289 |
| 126 | +0.0420 |
| 252 | +0.0644 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.076. Cost drag at 10 basis points a side: 0.18% a year.

Months in which equal values cross the edge of the top fifth: 0 of 101.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0040 (t 0.45, Newey-West t 0.45, bar 1.98, 99 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.29, is shown beside it: no verdict is taken from it.
Measured on 99 months and 21202 name-months (214 names a month on average); the headline on 101 months and 30197 name-months (299 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0151 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 20233 name-months (213 names a month on average); the headline on 97 months and 28895 name-months (298 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0259 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 18546 name-months (211 names a month on average); the headline on 90 months and 26650 name-months (296 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0385 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 15661 name-months (206 names a month on average); the headline on 78 months and 22748 name-months (292 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0195 | 2.22 | 2.22 | 70 | 70.0 | 1.99 | 0.59 | 0.92 | the predicted sign: yes |
| split: validation | +0.0023 | 0.15 | 0.15 | 31 | 31.0 | 2.04 | 0.48 | 0.09 | the predicted sign: yes |
| block: 2016-2018 | +0.0280 | 2.59 | 2.59 | 36 | 36.0 | 2.03 | 0.58 | 1.50 | no verdict: no noise bar |
| block: 2019-2021 | +0.0155 | 1.14 | 1.14 | 36 | 36.0 | 2.03 | 0.61 | 0.66 | no verdict: no noise bar |
| block: 2022-2024 | -0.0045 | -0.28 | -0.28 | 29 | 29.0 | 2.05 | 0.45 | -0.18 | no verdict: no noise bar |
| market: down | +0.0029 | 0.22 | 0.22 | 36 | 36.0 | 2.03 | 0.53 | 0.13 | no verdict: no noise bar |
| market: up | +0.0205 | 2.11 | 2.11 | 65 | 65.0 | 2.00 | 0.57 | 0.90 | no verdict: no noise bar |
| sector: Banks / Financials | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Biotech / Pharma | +0.0680 | 1.76 | 1.76 | 54 | 54.0 | 2.01 | 0.57 | 0.83 | no verdict: no noise bar |
| sector: Energy | +0.0428 | 1.24 | 1.24 | 45 | 45.0 | 2.02 | 0.56 | 0.64 | no verdict: no noise bar |
| sector: General | -0.0871 | -0.74 | -0.74 | 9 | 9.0 | 2.31 | 0.44 | -0.85 | no verdict: no noise bar |
| sector: Healthcare Services | +0.0493 | 1.44 | 1.44 | 47 | 47.0 | 2.01 | 0.55 | 0.73 | no verdict: no noise bar |
| sector: Industrials / Materials | -0.0308 | -2.17 | -2.17 | 101 | 101.0 | 1.98 | 0.42 | -0.75 | no verdict: no noise bar |
| sector: Real Estate / REITs | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0238 | 1.52 | 1.52 | 101 | 101.0 | 1.98 | 0.56 | 0.52 | no verdict: no noise bar |
| sector: Technology / Software | +0.0255 | 1.55 | 1.55 | 101 | 101.0 | 1.98 | 0.57 | 0.54 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | +0.0097 | 0.47 | 0.47 | 101 | 101.0 | 1.98 | 0.50 | 0.16 | no verdict: no noise bar |
| sector-neutral | +0.0128 | 1.77 | 1.77 | 101 | 101.0 | 1.98 | 0.57 | 0.61 | no verdict: no noise bar |
| size-neutral | +0.0128 | 1.66 | 1.66 | 100 | 100.0 | 1.98 | 0.53 | 0.58 | no verdict: no noise bar |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Real Estate / REITs: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 17).

Names left out of the sector-neutral figure: 0; of the size-neutral: 787.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0368 | left out | left out | 68 | 22.7 | left out | 0.76 | 2.19 | no verdict |
| split: validation | +0.0104 | left out | left out | 29 | 9.7 | left out | 0.52 | 0.51 | no verdict |
| block: 2016-2018 | +0.0473 | left out | left out | 36 | 12.0 | left out | 0.81 | 2.94 | no verdict |
| block: 2019-2021 | +0.0243 | left out | left out | 34 | 11.3 | left out | 0.71 | 1.42 | no verdict |
| block: 2022-2024 | +0.0103 | left out | left out | 27 | 9.0 | left out | 0.52 | 0.50 | no verdict |
| market: down | +0.0240 | left out | left out | 28 | 9.3 | left out | 0.68 | 1.23 | no verdict |
| market: up | +0.0309 | left out | left out | 69 | 23.0 | left out | 0.70 | 1.75 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | +0.0772 | left out | left out | 50 | 16.7 | left out | 0.64 | 0.91 | no verdict |
| sector: Energy | +0.0932 | left out | left out | 45 | 15.0 | left out | 0.60 | 1.34 | no verdict |
| sector: General | -0.2538 | left out | left out | 8 | 2.7 | left out | 0.12 | -3.12 | no verdict |
| sector: Healthcare Services | +0.0808 | left out | left out | 43 | 14.3 | left out | 0.65 | 1.33 | no verdict |
| sector: Industrials / Materials | -0.0329 | left out | left out | 97 | 32.3 | left out | 0.43 | -0.84 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0490 | left out | left out | 97 | 32.3 | left out | 0.66 | 1.08 | no verdict |
| sector: Technology / Software | +0.0306 | left out | left out | 97 | 32.3 | left out | 0.56 | 0.67 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0241 | left out | left out | 97 | 32.3 | left out | 0.55 | 0.34 | no verdict |
| sector-neutral | +0.0251 | left out | left out | 97 | 32.3 | left out | 0.70 | 1.31 | no verdict |
| size-neutral | +0.0250 | left out | left out | 96 | 32.0 | left out | 0.60 | 1.37 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Real Estate / REITs: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 17).

Names left out of the sector-neutral figure: 0; of the size-neutral: 772.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0546 | left out | left out | 65 | 10.8 | left out | 0.80 | 2.72 | no verdict |
| split: validation | +0.0092 | left out | left out | 25 | 4.2 | left out | 0.52 | 0.62 | no verdict |
| block: 2016-2018 | +0.0630 | left out | left out | 36 | 6.0 | left out | 0.83 | 3.13 | no verdict |
| block: 2019-2021 | +0.0405 | left out | left out | 31 | 5.2 | left out | 0.74 | 2.05 | no verdict |
| block: 2022-2024 | +0.0112 | left out | left out | 23 | 3.8 | left out | 0.52 | 0.73 | no verdict |
| market: down | +0.0286 | left out | left out | 19 | 3.2 | left out | 0.63 | 1.73 | no verdict |
| market: up | +0.0456 | left out | left out | 71 | 11.8 | left out | 0.75 | 2.24 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | +0.1744 | left out | left out | 44 | 7.3 | left out | 0.75 | 2.43 | no verdict |
| sector: Energy | +0.1047 | left out | left out | 45 | 7.5 | left out | 0.67 | 1.45 | no verdict |
| sector: General | -0.2959 | left out | left out | 4 | 1.0 | left out | 0.00 | -5.81 | no verdict |
| sector: Healthcare Services | +0.1253 | left out | left out | 38 | 6.3 | left out | 0.79 | 2.02 | no verdict |
| sector: Industrials / Materials | -0.0421 | left out | left out | 90 | 15.0 | left out | 0.34 | -1.14 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0600 | left out | left out | 90 | 15.0 | left out | 0.68 | 1.23 | no verdict |
| sector: Technology / Software | +0.0229 | left out | left out | 90 | 15.0 | left out | 0.54 | 0.47 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0176 | left out | left out | 90 | 15.0 | left out | 0.51 | 0.26 | no verdict |
| sector-neutral | +0.0307 | left out | left out | 90 | 15.0 | left out | 0.73 | 1.42 | no verdict |
| size-neutral | +0.0389 | left out | left out | 89 | 14.8 | left out | 0.69 | 1.83 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Real Estate / REITs: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 17).

Names left out of the sector-neutral figure: 0; of the size-neutral: 745.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0780 | left out | left out | 58 | 4.8 | left out | 0.86 | 3.95 | no verdict |
| split: validation | +0.0249 | left out | left out | 20 | 1.7 | left out | 0.60 | 1.50 | no verdict |
| block: 2016-2018 | +0.0749 | left out | left out | 36 | 3.0 | left out | 0.83 | 3.37 | no verdict |
| block: 2019-2021 | +0.0791 | left out | left out | 24 | 2.0 | left out | 0.92 | 5.21 | no verdict |
| block: 2022-2024 | +0.0238 | left out | left out | 18 | 1.5 | left out | 0.56 | 1.37 | no verdict |
| market: down | +0.0732 | left out | left out | 13 | 1.1 | left out | 1.00 | 7.11 | no verdict |
| market: up | +0.0626 | left out | left out | 65 | 5.4 | left out | 0.75 | 2.91 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | +0.2485 | left out | left out | 32 | 2.7 | left out | 0.84 | 3.89 | no verdict |
| sector: Energy | +0.1382 | left out | left out | 45 | 3.8 | left out | 0.73 | 1.98 | no verdict |
| sector: General | -0.4091 | left out | left out | 2 | 1.0 | left out | 0.00 | -29317.94 | no verdict |
| sector: Healthcare Services | +0.1687 | left out | left out | 26 | 2.2 | left out | 0.81 | 2.84 | no verdict |
| sector: Industrials / Materials | -0.0477 | left out | left out | 78 | 6.5 | left out | 0.33 | -1.58 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0773 | left out | left out | 78 | 6.5 | left out | 0.68 | 1.67 | no verdict |
| sector: Technology / Software | +0.0423 | left out | left out | 78 | 6.5 | left out | 0.50 | 0.81 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0019 | left out | left out | 78 | 6.5 | left out | 0.56 | -0.03 | no verdict |
| sector-neutral | +0.0410 | left out | left out | 78 | 6.5 | left out | 0.68 | 1.86 | no verdict |
| size-neutral | +0.0569 | left out | left out | 77 | 6.4 | left out | 0.77 | 2.47 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Real Estate / REITs: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 17).

Names left out of the sector-neutral figure: 0; of the size-neutral: 696.

## 9. Coverage

All: 30472 of 50953 name-months have a value (59.8%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6327 | 0 | 0.0 |
| Biotech / Pharma | 2683 | 1985 | 74.0 |
| Energy | 2698 | 2064 | 76.5 |
| General | 2309 | 1571 | 68.0 |
| Healthcare Services | 3307 | 1923 | 58.1 |
| Industrials / Materials | 10102 | 7588 | 75.1 |
| Real Estate / REITs | 3074 | 0 | 0.0 |
| Retail / Consumer | 8684 | 6967 | 80.2 |
| Technology / Software | 6925 | 4687 | 67.7 |
| Telecom / Media | 1695 | 1402 | 82.7 |
| Utilities | 3002 | 2285 | 76.1 |

Lowest months: 2017-07-03: 49.7%; 2017-06-01: 50.5%; 2017-11-01: 51.3%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 0.

Names the price door refused: 6 (no price file: 6; any other reason: 0). ACE: no price file. DISCK: no price file. FOX: no price file. GOOG: no price file. NWS: no price file. UA: no price file.

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.306% a hold; CMA -0.061; HML -0.091; Mkt-RF +0.036; Mom -0.013; RMW -0.073; SMB +0.052. R squared 0.268, 101 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

