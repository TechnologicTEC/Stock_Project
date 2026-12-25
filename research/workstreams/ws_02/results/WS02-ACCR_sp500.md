# WS02-ACCR on sp500

Workstream ws-02. Inputs: current_assets, cash, short_term_investments, current_liabilities, current_debt_all, debt_due_in_a_year, short_term_borrowings, depreciation, assets, operating_cash_flow, sic_codes. Lag rule: filed figures by the day each became public, up to the as-of day, the prior month's last trading day; no period ended over 200 days before it. Expected sign: 1. Reference: Sloan (1996), The Accounting Review 71(3).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit 224ab6d5014acaa236cea5e56a81cccff915f750, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp500.parquet, SHA-256 ce1b48fe9a4d7c7bc93e998e4996bdfa8938cb9227f1fa1b97a30e949a549e49; the run is on 50953 member months in 101 months.
The lab's table sic_codes was handed to the feature: universe_sp500.parquet, SHA-256 a67ab613721e33b4379c8a2830ebf30a1b9720bfc96c8c11fe126bddce9867eb. A known limit: the SIC code is today's, applied to the past (registry WS00-L1): no free dated source of codes was found, so how many names changed industry in the window is not known.
The lab's table filed_figures was handed to the feature: filed_figures_sp500.parquet, SHA-256 5c3629cb977b4cab6318ce9aeaeb88ebded3e3bb77c3c42cceb1a70c513961ff. A known limit: the score's four controls still skip the fourth quarter on about 84% of name-dates, and these figures do not. So a value or quality entry can look new only because it repairs that flaw, and its findings report says so beside the incremental row.
The lab's table filed_for was handed to the feature: filed_for_sp500.parquet, SHA-256 e87b3578edbbca731f42a70ef87319b59bd28579b109f261973a96fce635d68f. A known limit: a name with no company number that month has no row, and nor has one ruled blank there because the lab's lists gave it another company (JCI, CB, KNX and AVGO: filed_for_rulings.csv).
The lab's table market_caps was handed to the feature: universe_sp500.parquet, SHA-256 a67ab613721e33b4379c8a2830ebf30a1b9720bfc96c8c11fe126bddce9867eb. A known limit: it needs a close on the day, so January 2016, scored before the first bar, has none. Its share count is the newer of two filed ones, at most 200 days old. JCI's is blank to August 2016, where the universe table has another company's share count.

## Registered, and the verdict at the registered tier

Registry entry WS02-ACCR (ws_02.yaml, at commit 224ab6d): tier A, predicted sign +1, noise seed 2000005.

**The verdict at the registered tier (Tier A, both bars at 5%): NOT SHOWN.** The headline rank IC at 21 trading days, on every month, held to both bars at 5%: t -1.43; Student's bar 1.98; noise bar 2.04, from 4000 sticky noise features.

The headline is judged in the S&P 500 (PROGRAM.md Section 6.4): this is the figure the tier's bar is asked of. Promotion is that section's: this verdict is one of the things it asks.

The FDR step's input (no verdict is taken from it): p = 0.1781, the larger of the Student's p (0.1570) and the share of the 20000 noise features at or beyond its |t| (0.1781). PROGRAM.md Section 6.4.

Run 1 of WS02-ACCR in the sp500.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | -0.0150 | -1.43 | -1.43 | 101 | 101.0 | 1.98 | 2.04 | 0.41 | -0.49 | no |
| 63 trading days | -0.0161 | left out | left out | 97 | 32.3 | left out | left out | 0.39 | -0.50 | no verdict |
| 126 trading days | -0.0136 | left out | left out | 90 | 15.0 | left out | left out | 0.43 | -0.40 | no verdict |
| 252 trading days | -0.0264 | left out | left out | 78 | 6.5 | left out | left out | 0.36 | -0.90 | no verdict |

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC -0.0143 at 21 trading days, t -1.36, 101 dates. The price-only door refused 6 name(s): ACE: no price file; DISCK: no price file; FOX: no price file; GOOG: no price file; NWS: no price file; UA: no price file.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 2000005. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | -1.43 | 1.98 | 2.04 (1.98 to 2.11) | 17.45% | 5.70% | 4000 | no |
| 21 | by split: discovery | -1.58 | 1.99 | 1.97 (1.90 to 2.03) | 11.55% | 4.70% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | -0.13 | 2.04 | 2.26 (2.19 to 2.33) | 90.92% | 7.47% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | -1.62 | 1.98 | 2.04 (1.98 to 2.09) | 11.77% | 5.60% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (32 dates) | -0.28 | 2.04 | 2.07 (2.01 to 2.15) | 78.85% | 5.27% | 4000 | no |
| 126 | the fixed offset (15 dates) | -0.22 | 2.14 | 2.04 (1.97 to 2.12) | 82.23% | 4.17% | 4000 | no |

The noise features' t values are in research/workstreams/ws_02/results/WS02-ACCR_sp500_noise1.json: every noise bar here can be made from them again.

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | -1.43 | 2.87 | 3.02 (2.96 to 3.08) | 17.81% | 0.76% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-01 | 32 | -0.0056 | -0.28 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | -0.0222 | -1.21 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | -0.0204 | -0.97 | - | no verdict |
| 126 | 0 (fixed) | 2016-01 | 15 | -0.0063 | -0.22 | 2.14 | no |
| 126 | 1 | 2016-02 | 15 | -0.0042 | -0.17 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | -0.0137 | -0.41 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | -0.0078 | -0.23 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | -0.0241 | -0.81 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | -0.0257 | -0.71 | - | no verdict |
| 252 | 0 (fixed) | 2016-01 | 7 | -0.0170 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | -0.0318 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | -0.0352 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | -0.0332 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | -0.0416 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | -0.0010 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | +0.0285 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | +0.0171 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | -0.0419 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | -0.0579 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | -0.0523 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | -0.0501 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | +0.21 | -0.12 | -0.17 | -0.09 | +0.18 | -0.03 | no |
| 63 | +0.37 | +0.11 | -0.95 | +0.04 | +0.43 | +0.05 | no |
| 126 | +0.36 | +0.26 | -1.93 | +0.01 | +1.29 | +0.93 | no |
| 252 | +1.22 | +0.43 | -2.52 | -0.29 | +1.16 | -0.05 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 101 (the top fifth's edge: 0); at 63 trading days 0 of 97 (the top fifth's edge: 0); at 126 trading days 0 of 90 (the top fifth's edge: 0); at 252 trading days 0 of 78 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.18 | +0.03 | 101 | 101 |
| 63 | +0.43 | -0.04 | 97 | 97 |
| 126 | +1.29 | +0.40 | 90 | 90 |
| 252 | +1.16 | -1.28 | 78 | 78 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | -0.0150 |
| 63 | -0.0161 |
| 126 | -0.0136 |
| 252 | -0.0264 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.169. Cost drag at 10 basis points a side: 0.40% a year.

Months in which equal values cross the edge of the top fifth: 0 of 101.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0181 (t -1.62, Newey-West t -1.62, bar 1.98, 99 dates). In the predicted direction: no (the feature's predicted sign: positive). Its own noise bar, 2.04, is shown beside it: no verdict is taken from it.
Measured on 99 months and 11938 name-months (121 names a month on average); the headline on 101 months and 17101 name-months (169 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0195 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 11332 name-months (119 names a month on average); the headline on 97 months and 16296 name-months (168 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0237 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 10313 name-months (117 names a month on average); the headline on 90 months and 14960 name-months (166 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0448 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 8710 name-months (115 names a month on average); the headline on 78 months and 12747 name-months (163 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0206 | -1.58 | -1.58 | 70 | 70.0 | 1.99 | 0.37 | -0.65 | the predicted sign: no |
| split: validation | -0.0024 | -0.13 | -0.13 | 31 | 31.0 | 2.04 | 0.48 | -0.08 | the predicted sign: no |
| block: 2016-2018 | -0.0202 | -1.00 | -1.00 | 36 | 36.0 | 2.03 | 0.33 | -0.58 | no verdict: no noise bar |
| block: 2019-2021 | -0.0254 | -1.59 | -1.59 | 36 | 36.0 | 2.03 | 0.39 | -0.92 | no verdict: no noise bar |
| block: 2022-2024 | +0.0041 | 0.23 | 0.23 | 29 | 29.0 | 2.05 | 0.52 | 0.15 | no verdict: no noise bar |
| market: down | -0.0223 | -1.44 | -1.44 | 36 | 36.0 | 2.03 | 0.44 | -0.83 | no verdict: no noise bar |
| market: up | -0.0110 | -0.79 | -0.79 | 65 | 65.0 | 2.00 | 0.38 | -0.34 | no verdict: no noise bar |
| sector: Banks / Financials | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Biotech / Pharma | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Energy | -0.0263 | -0.31 | -0.31 | 6 | 6.0 | 2.57 | 0.50 | -0.44 | no verdict: no noise bar |
| sector: General | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Healthcare Services | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0061 | 0.34 | 0.34 | 101 | 101.0 | 1.98 | 0.54 | 0.12 | no verdict: no noise bar |
| sector: Real Estate / REITs | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0069 | 0.36 | 0.36 | 101 | 101.0 | 1.98 | 0.56 | 0.12 | no verdict: no noise bar |
| sector: Technology / Software | -0.0585 | -2.75 | -2.75 | 73 | 73.0 | 1.99 | 0.42 | -1.12 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector-neutral | -0.0092 | -1.08 | -1.08 | 101 | 101.0 | 1.98 | 0.43 | -0.37 | no verdict: no noise bar |
| size-neutral | -0.0200 | -1.85 | -1.85 | 100 | 100.0 | 1.98 | 0.40 | -0.64 | no verdict: no noise bar |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Biotech / Pharma: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 13). sector: General: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 16). sector: Healthcare Services: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 17). sector: Real Estate / REITs: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 11). sector: Utilities: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 18).

Names left out of the sector-neutral figure: 56; of the size-neutral: 582.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0232 | left out | left out | 68 | 22.7 | left out | 0.35 | -0.68 | no verdict |
| split: validation | +0.0003 | left out | left out | 29 | 9.7 | left out | 0.48 | 0.01 | no verdict |
| block: 2016-2018 | -0.0158 | left out | left out | 36 | 12.0 | left out | 0.39 | -0.40 | no verdict |
| block: 2019-2021 | -0.0271 | left out | left out | 34 | 11.3 | left out | 0.35 | -1.05 | no verdict |
| block: 2022-2024 | -0.0028 | left out | left out | 27 | 9.0 | left out | 0.44 | -0.10 | no verdict |
| market: down | -0.0345 | left out | left out | 28 | 9.3 | left out | 0.32 | -1.25 | no verdict |
| market: up | -0.0087 | left out | left out | 69 | 23.0 | left out | 0.42 | -0.26 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.0103 | left out | left out | 6 | 2.0 | left out | 0.50 | 0.28 | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Industrials / Materials | -0.0043 | left out | left out | 97 | 32.3 | left out | 0.48 | -0.09 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0302 | left out | left out | 97 | 32.3 | left out | 0.55 | 0.58 | no verdict |
| sector: Technology / Software | -0.0680 | left out | left out | 69 | 23.0 | left out | 0.33 | -1.22 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | -0.0092 | left out | left out | 97 | 32.3 | left out | 0.46 | -0.34 | no verdict |
| size-neutral | -0.0256 | left out | left out | 96 | 32.0 | left out | 0.40 | -0.77 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Biotech / Pharma: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 13). sector: General: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 16). sector: Healthcare Services: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 17). sector: Real Estate / REITs: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 11). sector: Utilities: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 18).

Names left out of the sector-neutral figure: 56; of the size-neutral: 565.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0190 | left out | left out | 65 | 10.8 | left out | 0.46 | -0.53 | no verdict |
| split: validation | +0.0005 | left out | left out | 25 | 4.2 | left out | 0.36 | 0.02 | no verdict |
| block: 2016-2018 | -0.0167 | left out | left out | 36 | 6.0 | left out | 0.47 | -0.44 | no verdict |
| block: 2019-2021 | -0.0197 | left out | left out | 31 | 5.2 | left out | 0.48 | -0.59 | no verdict |
| block: 2022-2024 | -0.0005 | left out | left out | 23 | 3.8 | left out | 0.30 | -0.02 | no verdict |
| market: down | -0.0517 | left out | left out | 19 | 3.2 | left out | 0.16 | -1.87 | no verdict |
| market: up | -0.0034 | left out | left out | 71 | 11.8 | left out | 0.51 | -0.10 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.2044 | left out | left out | 6 | 1.0 | left out | 0.00 | -5.72 | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Industrials / Materials | +0.0251 | left out | left out | 90 | 15.0 | left out | 0.60 | 0.49 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0392 | left out | left out | 90 | 15.0 | left out | 0.62 | 0.66 | no verdict |
| sector: Technology / Software | -0.0749 | left out | left out | 62 | 10.3 | left out | 0.39 | -1.28 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | -0.0060 | left out | left out | 90 | 15.0 | left out | 0.40 | -0.22 | no verdict |
| size-neutral | -0.0306 | left out | left out | 89 | 14.8 | left out | 0.42 | -0.88 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Biotech / Pharma: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 13). sector: General: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 16). sector: Healthcare Services: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 14). sector: Real Estate / REITs: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 11). sector: Utilities: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 18).

Names left out of the sector-neutral figure: 56; of the size-neutral: 534.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0261 | left out | left out | 58 | 4.8 | left out | 0.36 | -0.80 | no verdict |
| split: validation | -0.0271 | left out | left out | 20 | 1.7 | left out | 0.35 | -1.64 | no verdict |
| block: 2016-2018 | -0.0320 | left out | left out | 36 | 3.0 | left out | 0.36 | -1.02 | no verdict |
| block: 2019-2021 | -0.0164 | left out | left out | 24 | 2.0 | left out | 0.33 | -0.49 | no verdict |
| block: 2022-2024 | -0.0284 | left out | left out | 18 | 1.5 | left out | 0.39 | -1.62 | no verdict |
| market: down | -0.0665 | left out | left out | 13 | 1.1 | left out | 0.08 | -4.14 | no verdict |
| market: up | -0.0184 | left out | left out | 65 | 5.4 | left out | 0.42 | -0.60 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.2264 | left out | left out | 6 | 1.0 | left out | 0.00 | -8.43 | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Industrials / Materials | +0.0389 | left out | left out | 78 | 6.5 | left out | 0.58 | 0.78 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0669 | left out | left out | 78 | 6.5 | left out | 0.65 | 1.14 | no verdict |
| sector: Technology / Software | -0.1530 | left out | left out | 50 | 4.2 | left out | 0.12 | -2.60 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | -0.0068 | left out | left out | 78 | 6.5 | left out | 0.47 | -0.27 | no verdict |
| size-neutral | -0.0454 | left out | left out | 77 | 6.4 | left out | 0.34 | -1.50 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Biotech / Pharma: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 13). sector: General: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 16). sector: Healthcare Services: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 14). sector: Real Estate / REITs: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 11). sector: Utilities: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 18).

Names left out of the sector-neutral figure: 56; of the size-neutral: 475.

## 9. Coverage

All: 17283 of 50953 name-months have a value (33.9%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6327 | 0 | 0.0 |
| Biotech / Pharma | 2683 | 764 | 28.5 |
| Energy | 2698 | 1458 | 54.0 |
| General | 2309 | 995 | 43.1 |
| Healthcare Services | 3307 | 922 | 27.9 |
| Industrials / Materials | 10102 | 4191 | 41.5 |
| Real Estate / REITs | 3074 | 0 | 0.0 |
| Retail / Consumer | 8684 | 4063 | 46.8 |
| Technology / Software | 6925 | 2447 | 35.3 |
| Telecom / Media | 1695 | 976 | 57.6 |
| Utilities | 3002 | 1467 | 48.9 |

Lowest months: 2016-07-01: 23.2%; 2016-06-01: 23.8%; 2017-06-01: 25.0%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 0.

Names the price door refused: 6 (no price file: 6; any other reason: 0). ACE: no price file. DISCK: no price file. FOX: no price file. GOOG: no price file. NWS: no price file. UA: no price file.

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.186% a hold; CMA +0.214; HML +0.043; Mkt-RF +0.104; Mom -0.093; RMW -0.241; SMB +0.061. R squared 0.348, 101 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

