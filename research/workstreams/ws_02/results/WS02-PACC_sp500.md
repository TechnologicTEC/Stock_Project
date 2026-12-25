# WS02-PACC on sp500

Workstream ws-02. Inputs: net_income, operating_cash_flow, assets, sic_codes. Lag rule: filed figures by the day each became public, up to the as-of day, the prior month's last trading day; no period ended over 200 days before it. Expected sign: 1. Reference: Hafzalla, Lundholm and Van Winkle (2011), The Accounting Review 86(1).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit b7b6cc0f4f5b0f9e1e1efda9bd7eaa40fb19cd3c, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp500.parquet, SHA-256 ce1b48fe9a4d7c7bc93e998e4996bdfa8938cb9227f1fa1b97a30e949a549e49; the run is on 50953 member months in 101 months.
The lab's table sic_codes was handed to the feature: universe_sp500.parquet, SHA-256 a67ab613721e33b4379c8a2830ebf30a1b9720bfc96c8c11fe126bddce9867eb. A known limit: the SIC code is today's, applied to the past (registry WS00-L1): no free dated source of codes was found, so how many names changed industry in the window is not known.
The lab's table filed_figures was handed to the feature: filed_figures_sp500.parquet, SHA-256 5c3629cb977b4cab6318ce9aeaeb88ebded3e3bb77c3c42cceb1a70c513961ff. A known limit: the score's four controls still skip the fourth quarter on about 84% of name-dates, and these figures do not. So a value or quality entry can look new only because it repairs that flaw, and its findings report says so beside the incremental row.
The lab's table filed_for was handed to the feature: filed_for_sp500.parquet, SHA-256 e87b3578edbbca731f42a70ef87319b59bd28579b109f261973a96fce635d68f. A known limit: a name with no company number that month has no row, and nor has one ruled blank there because the lab's lists gave it another company (JCI, CB, KNX and AVGO: filed_for_rulings.csv).
The lab's table market_caps was handed to the feature: universe_sp500.parquet, SHA-256 a67ab613721e33b4379c8a2830ebf30a1b9720bfc96c8c11fe126bddce9867eb. A known limit: it needs a close on the day, so January 2016, scored before the first bar, has none. Its share count is the newer of two filed ones, at most 200 days old. JCI's is blank to August 2016, where the universe table has another company's share count.

## Registered, and the verdict at the registered tier

Registry entry WS02-PACC (ws_02.yaml, at commit b7b6cc0): tier A, predicted sign +1, noise seed 2000004.

**The verdict at the registered tier (Tier A, both bars at 5%): NOT SHOWN.** The headline rank IC at 21 trading days, on every month, held to both bars at 5%: t -0.42; Student's bar 1.98; noise bar 2.24, from 4000 sticky noise features.

The headline is judged in the S&P 500 (PROGRAM.md Section 6.4): this is the figure the tier's bar is asked of. Promotion is that section's: this verdict is one of the things it asks.

The FDR step's input (no verdict is taken from it): p = 0.7251, the larger of the Student's p (0.6784) and the share of the 20000 noise features at or beyond its |t| (0.7251). PROGRAM.md Section 6.4.

Run 1 of WS02-PACC in the sp500.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | -0.0045 | -0.42 | -0.42 | 101 | 101.0 | 1.98 | 2.24 | 0.50 | -0.14 | no |
| 63 trading days | -0.0031 | left out | left out | 97 | 32.3 | left out | left out | 0.43 | -0.09 | no verdict |
| 126 trading days | -0.0140 | left out | left out | 90 | 15.0 | left out | left out | 0.40 | -0.37 | no verdict |
| 252 trading days | -0.0468 | left out | left out | 78 | 6.5 | left out | left out | 0.33 | -1.46 | no verdict |

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC -0.0070 at 21 trading days, t -0.65, 101 dates. The price-only door refused 6 name(s): ACE: no price file; DISCK: no price file; FOX: no price file; GOOG: no price file; NWS: no price file; UA: no price file.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 2000004. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | -0.42 | 1.98 | 2.24 (2.18 to 2.32) | 73.25% | 8.65% | 4000 | no |
| 21 | by split: discovery | -0.54 | 1.99 | 2.23 (2.17 to 2.32) | 63.25% | 8.43% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 0.10 | 2.04 | 2.16 (2.10 to 2.23) | 93.17% | 6.48% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | -0.82 | 1.98 | 2.37 (2.30 to 2.44) | 49.58% | 9.95% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (32 dates) | 0.10 | 2.04 | 2.25 (2.19 to 2.33) | 93.27% | 7.80% | 4000 | no |
| 126 | the fixed offset (15 dates) | -0.10 | 2.14 | 2.22 (2.14 to 2.28) | 92.38% | 5.65% | 4000 | no |

The noise features' t values are in research/workstreams/ws_02/results/WS02-PACC_sp500_noise1.json: every noise bar here can be made from them again.

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | -0.42 | 2.87 | 3.20 (3.14 to 3.26) | 72.51% | 1.23% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-01 | 32 | +0.0022 | 0.10 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | -0.0017 | -0.08 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | -0.0100 | -0.42 | - | no verdict |
| 126 | 0 (fixed) | 2016-01 | 15 | -0.0031 | -0.10 | 2.14 | no |
| 126 | 1 | 2016-02 | 15 | -0.0173 | -0.55 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | -0.0259 | -0.63 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | -0.0097 | -0.29 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | -0.0153 | -0.45 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | -0.0125 | -0.34 | - | no verdict |
| 252 | 0 (fixed) | 2016-01 | 7 | -0.0373 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | -0.0489 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | -0.0324 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | -0.0208 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | -0.0448 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | -0.0474 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | -0.0382 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | -0.0525 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | -0.0696 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | -0.0638 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | -0.0599 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | -0.0544 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.05 | +0.02 | -0.15 | +0.04 | +0.15 | +0.19 | no |
| 63 | -0.16 | +0.04 | -0.09 | -0.22 | +0.43 | +0.59 | no |
| 126 | +0.02 | +0.25 | -0.30 | -0.68 | +0.71 | +0.69 | no |
| 252 | +1.35 | +0.66 | -0.03 | -2.21 | +0.24 | -1.10 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 101 (the top fifth's edge: 0); at 63 trading days 0 of 97 (the top fifth's edge: 0); at 126 trading days 0 of 90 (the top fifth's edge: 0); at 252 trading days 0 of 78 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.15 | +0.07 | 101 | 101 |
| 63 | +0.43 | +0.13 | 97 | 97 |
| 126 | +0.71 | +0.05 | 90 | 90 |
| 252 | +0.24 | -1.61 | 78 | 78 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | -0.0045 |
| 63 | -0.0031 |
| 126 | -0.0140 |
| 252 | -0.0468 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.103. Cost drag at 10 basis points a side: 0.25% a year.

Months in which equal values cross the edge of the top fifth: 0 of 101.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0070 (t -0.82, Newey-West t -0.82, bar 1.98, 99 dates). In the predicted direction: no (the feature's predicted sign: positive). Its own noise bar, 2.37, is shown beside it: no verdict is taken from it.
Measured on 99 months and 26342 name-months (266 names a month on average); the headline on 101 months and 37285 name-months (369 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0115 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 25168 name-months (265 names a month on average); the headline on 97 months and 35716 name-months (368 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0201 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 23109 name-months (263 names a month on average); the headline on 90 months and 32988 name-months (367 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0315 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 19626 name-months (258 names a month on average); the headline on 78 months and 28303 name-months (363 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0073 | -0.54 | -0.54 | 70 | 70.0 | 1.99 | 0.53 | -0.23 | the predicted sign: no |
| split: validation | +0.0018 | 0.10 | 0.10 | 31 | 31.0 | 2.04 | 0.45 | 0.06 | the predicted sign: yes |
| block: 2016-2018 | +0.0059 | 0.40 | 0.40 | 36 | 36.0 | 2.03 | 0.58 | 0.23 | no verdict: no noise bar |
| block: 2019-2021 | -0.0249 | -1.12 | -1.12 | 36 | 36.0 | 2.03 | 0.47 | -0.65 | no verdict: no noise bar |
| block: 2022-2024 | +0.0080 | 0.45 | 0.45 | 29 | 29.0 | 2.05 | 0.45 | 0.29 | no verdict: no noise bar |
| market: down | +0.0053 | 0.27 | 0.27 | 36 | 36.0 | 2.03 | 0.58 | 0.16 | no verdict: no noise bar |
| market: up | -0.0099 | -0.77 | -0.77 | 65 | 65.0 | 2.00 | 0.46 | -0.33 | no verdict: no noise bar |
| sector: Banks / Financials | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Biotech / Pharma | -0.0240 | -1.08 | -1.08 | 94 | 94.0 | 1.99 | 0.47 | -0.39 | no verdict: no noise bar |
| sector: Energy | +0.0162 | 0.62 | 0.62 | 90 | 90.0 | 1.99 | 0.52 | 0.23 | no verdict: no noise bar |
| sector: General | -0.0546 | -2.17 | -2.17 | 75 | 75.0 | 1.99 | 0.45 | -0.87 | no verdict: no noise bar |
| sector: Healthcare Services | +0.0005 | 0.02 | 0.02 | 99 | 99.0 | 1.98 | 0.47 | 0.01 | no verdict: no noise bar |
| sector: Industrials / Materials | -0.0030 | -0.21 | -0.21 | 101 | 101.0 | 1.98 | 0.47 | -0.07 | no verdict: no noise bar |
| sector: Real Estate / REITs | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0087 | 0.57 | 0.57 | 101 | 101.0 | 1.98 | 0.51 | 0.19 | no verdict: no noise bar |
| sector: Technology / Software | -0.0142 | -0.92 | -0.92 | 101 | 101.0 | 1.98 | 0.45 | -0.32 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | +0.0201 | 1.06 | 1.06 | 101 | 101.0 | 1.98 | 0.54 | 0.36 | no verdict: no noise bar |
| sector-neutral | -0.0051 | -0.63 | -0.63 | 101 | 101.0 | 1.98 | 0.49 | -0.22 | no verdict: no noise bar |
| size-neutral | -0.0067 | -0.65 | -0.65 | 100 | 100.0 | 1.98 | 0.46 | -0.22 | no verdict: no noise bar |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Real Estate / REITs: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 19).

Names left out of the sector-neutral figure: 18; of the size-neutral: 1042.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0089 | left out | left out | 68 | 22.7 | left out | 0.44 | -0.23 | no verdict |
| split: validation | +0.0104 | left out | left out | 29 | 9.7 | left out | 0.41 | 0.31 | no verdict |
| block: 2016-2018 | +0.0100 | left out | left out | 36 | 12.0 | left out | 0.47 | 0.34 | no verdict |
| block: 2019-2021 | -0.0161 | left out | left out | 34 | 11.3 | left out | 0.44 | -0.34 | no verdict |
| block: 2022-2024 | -0.0043 | left out | left out | 27 | 9.0 | left out | 0.37 | -0.14 | no verdict |
| market: down | -0.0036 | left out | left out | 28 | 9.3 | left out | 0.46 | -0.09 | no verdict |
| market: up | -0.0030 | left out | left out | 69 | 23.0 | left out | 0.42 | -0.08 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | -0.0327 | left out | left out | 90 | 30.0 | left out | 0.43 | -0.54 | no verdict |
| sector: Energy | +0.0099 | left out | left out | 87 | 29.0 | left out | 0.49 | 0.15 | no verdict |
| sector: General | -0.0851 | left out | left out | 71 | 23.7 | left out | 0.34 | -1.29 | no verdict |
| sector: Healthcare Services | +0.0026 | left out | left out | 95 | 31.7 | left out | 0.56 | 0.04 | no verdict |
| sector: Industrials / Materials | +0.0088 | left out | left out | 97 | 32.3 | left out | 0.56 | 0.21 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0302 | left out | left out | 97 | 32.3 | left out | 0.54 | 0.62 | no verdict |
| sector: Technology / Software | +0.0013 | left out | left out | 97 | 32.3 | left out | 0.57 | 0.03 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0209 | left out | left out | 97 | 32.3 | left out | 0.57 | 0.37 | no verdict |
| sector-neutral | +0.0013 | left out | left out | 97 | 32.3 | left out | 0.47 | 0.05 | no verdict |
| size-neutral | -0.0051 | left out | left out | 96 | 32.0 | left out | 0.40 | -0.15 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Real Estate / REITs: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 19).

Names left out of the sector-neutral figure: 18; of the size-neutral: 1020.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0208 | left out | left out | 65 | 10.8 | left out | 0.37 | -0.52 | no verdict |
| split: validation | +0.0036 | left out | left out | 25 | 4.2 | left out | 0.48 | 0.11 | no verdict |
| block: 2016-2018 | -0.0035 | left out | left out | 36 | 6.0 | left out | 0.44 | -0.11 | no verdict |
| block: 2019-2021 | -0.0249 | left out | left out | 31 | 5.2 | left out | 0.32 | -0.49 | no verdict |
| block: 2022-2024 | -0.0158 | left out | left out | 23 | 3.8 | left out | 0.43 | -0.58 | no verdict |
| market: down | -0.0165 | left out | left out | 19 | 3.2 | left out | 0.53 | -0.40 | no verdict |
| market: up | -0.0133 | left out | left out | 71 | 11.8 | left out | 0.37 | -0.36 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | -0.0374 | left out | left out | 83 | 13.8 | left out | 0.47 | -0.62 | no verdict |
| sector: Energy | -0.0092 | left out | left out | 80 | 13.3 | left out | 0.38 | -0.15 | no verdict |
| sector: General | -0.1268 | left out | left out | 64 | 10.7 | left out | 0.23 | -2.02 | no verdict |
| sector: Healthcare Services | -0.0058 | left out | left out | 88 | 14.7 | left out | 0.47 | -0.09 | no verdict |
| sector: Industrials / Materials | +0.0009 | left out | left out | 90 | 15.0 | left out | 0.50 | 0.02 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0239 | left out | left out | 90 | 15.0 | left out | 0.50 | 0.46 | no verdict |
| sector: Technology / Software | +0.0017 | left out | left out | 90 | 15.0 | left out | 0.50 | 0.05 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0483 | left out | left out | 90 | 15.0 | left out | 0.57 | 0.80 | no verdict |
| sector-neutral | -0.0029 | left out | left out | 90 | 15.0 | left out | 0.44 | -0.11 | no verdict |
| size-neutral | -0.0174 | left out | left out | 89 | 14.8 | left out | 0.40 | -0.51 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Real Estate / REITs: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 19).

Names left out of the sector-neutral figure: 18; of the size-neutral: 982.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0576 | left out | left out | 58 | 4.8 | left out | 0.36 | -1.74 | no verdict |
| split: validation | -0.0154 | left out | left out | 20 | 1.7 | left out | 0.25 | -0.57 | no verdict |
| block: 2016-2018 | -0.0479 | left out | left out | 36 | 3.0 | left out | 0.39 | -2.10 | no verdict |
| block: 2019-2021 | -0.0538 | left out | left out | 24 | 2.0 | left out | 0.38 | -1.13 | no verdict |
| block: 2022-2024 | -0.0353 | left out | left out | 18 | 1.5 | left out | 0.17 | -1.62 | no verdict |
| market: down | -0.0370 | left out | left out | 13 | 1.1 | left out | 0.38 | -1.02 | no verdict |
| market: up | -0.0488 | left out | left out | 65 | 5.4 | left out | 0.32 | -1.56 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | -0.1007 | left out | left out | 71 | 5.9 | left out | 0.37 | -1.53 | no verdict |
| sector: Energy | -0.0071 | left out | left out | 68 | 5.7 | left out | 0.50 | -0.12 | no verdict |
| sector: General | -0.1350 | left out | left out | 52 | 4.3 | left out | 0.19 | -2.96 | no verdict |
| sector: Healthcare Services | +0.0393 | left out | left out | 76 | 6.3 | left out | 0.67 | 0.66 | no verdict |
| sector: Industrials / Materials | -0.0345 | left out | left out | 78 | 6.5 | left out | 0.37 | -0.83 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | -0.0071 | left out | left out | 78 | 6.5 | left out | 0.46 | -0.15 | no verdict |
| sector: Technology / Software | +0.0055 | left out | left out | 78 | 6.5 | left out | 0.50 | 0.20 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0558 | left out | left out | 78 | 6.5 | left out | 0.56 | 0.88 | no verdict |
| sector-neutral | -0.0233 | left out | left out | 78 | 6.5 | left out | 0.40 | -0.99 | no verdict |
| size-neutral | -0.0486 | left out | left out | 77 | 6.4 | left out | 0.35 | -1.67 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Real Estate / REITs: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 19).

Names left out of the sector-neutral figure: 18; of the size-neutral: 916.

## 9. Coverage

All: 37640 of 50953 name-months have a value (73.9%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6327 | 0 | 0.0 |
| Biotech / Pharma | 2683 | 2354 | 87.7 |
| Energy | 2698 | 2449 | 90.8 |
| General | 2309 | 2175 | 94.2 |
| Healthcare Services | 3307 | 2558 | 77.4 |
| Industrials / Materials | 10102 | 9212 | 91.2 |
| Real Estate / REITs | 3074 | 0 | 0.0 |
| Retail / Consumer | 8684 | 8049 | 92.7 |
| Technology / Software | 6925 | 6455 | 93.2 |
| Telecom / Media | 1695 | 1574 | 92.9 |
| Utilities | 3002 | 2796 | 93.1 |

Lowest months: 2018-12-03: 62.6%; 2018-11-01: 63.4%; 2019-01-02: 63.6%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 0.

Names the price door refused: 6 (no price file: 6; any other reason: 0). ACE: no price file. DISCK: no price file. FOX: no price file. GOOG: no price file. NWS: no price file. UA: no price file.

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.155% a hold; CMA +0.106; HML +0.181; Mkt-RF +0.066; Mom -0.098; RMW -0.201; SMB -0.006. R squared 0.447, 101 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

