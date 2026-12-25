# WS02-INVCH on sp500

Workstream ws-02. Inputs: inventory, assets, sic_codes. Lag rule: filed figures by the day each became public, up to the as-of day, the prior month's last trading day; no period ended over 200 days before it. Expected sign: 1. Reference: Thomas and Zhang (2002), Review of Accounting Studies 7.
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit 2545366afa2898f3860f9250f02ef60af31b3f03, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp500.parquet, SHA-256 ce1b48fe9a4d7c7bc93e998e4996bdfa8938cb9227f1fa1b97a30e949a549e49; the run is on 50953 member months in 101 months.
The lab's table sic_codes was handed to the feature: universe_sp500.parquet, SHA-256 a67ab613721e33b4379c8a2830ebf30a1b9720bfc96c8c11fe126bddce9867eb. A known limit: the SIC code is today's, applied to the past (registry WS00-L1): no free dated source of codes was found, so how many names changed industry in the window is not known.
The lab's table filed_figures was handed to the feature: filed_figures_sp500.parquet, SHA-256 5c3629cb977b4cab6318ce9aeaeb88ebded3e3bb77c3c42cceb1a70c513961ff. A known limit: the score's four controls still skip the fourth quarter on about 84% of name-dates, and these figures do not. So a value or quality entry can look new only because it repairs that flaw, and its findings report says so beside the incremental row.
The lab's table filed_for was handed to the feature: filed_for_sp500.parquet, SHA-256 e87b3578edbbca731f42a70ef87319b59bd28579b109f261973a96fce635d68f. A known limit: a name with no company number that month has no row, and nor has one ruled blank there because the lab's lists gave it another company (JCI, CB, KNX and AVGO: filed_for_rulings.csv).
The lab's table market_caps was handed to the feature: universe_sp500.parquet, SHA-256 a67ab613721e33b4379c8a2830ebf30a1b9720bfc96c8c11fe126bddce9867eb. A known limit: it needs a close on the day, so January 2016, scored before the first bar, has none. Its share count is the newer of two filed ones, at most 200 days old. JCI's is blank to August 2016, where the universe table has another company's share count.

## Registered, and the verdict at the registered tier

Registry entry WS02-INVCH (ws_02.yaml, at commit 2545366): tier A, predicted sign +1, noise seed 2000003.

**The verdict at the registered tier (Tier A, both bars at 5%): NOT SHOWN.** The headline rank IC at 21 trading days, on every month, held to both bars at 5%: t 0.15; Student's bar 1.98; noise bar 2.34, from 4000 sticky noise features.

The headline is judged in the S&P 500 (PROGRAM.md Section 6.4): this is the figure the tier's bar is asked of. Promotion is that section's: this verdict is one of the things it asks.

The FDR step's input (no verdict is taken from it): p = 0.9021, the larger of the Student's p (0.8824) and the share of the 20000 noise features at or beyond its |t| (0.9021). PROGRAM.md Section 6.4.

Run 1 of WS02-INVCH in the sp500.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0017 | 0.15 | 0.15 | 101 | 101.0 | 1.98 | 2.34 | 0.50 | 0.05 | no |
| 63 trading days | +0.0134 | left out | left out | 97 | 32.3 | left out | left out | 0.54 | 0.40 | no verdict |
| 126 trading days | +0.0250 | left out | left out | 90 | 15.0 | left out | left out | 0.58 | 0.78 | no verdict |
| 252 trading days | +0.0115 | left out | left out | 78 | 6.5 | left out | left out | 0.55 | 0.41 | no verdict |

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC -0.0013 at 21 trading days, t -0.12, 101 dates. The price-only door refused 6 name(s): ACE: no price file; DISCK: no price file; FOX: no price file; GOOG: no price file; NWS: no price file; UA: no price file.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 2000003. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.15 | 1.98 | 2.34 (2.27 to 2.43) | 90.58% | 9.20% | 4000 | no |
| 21 | by split: discovery | -0.34 | 1.99 | 2.24 (2.18 to 2.33) | 76.85% | 8.60% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 0.72 | 2.04 | 2.18 (2.12 to 2.25) | 51.95% | 6.75% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | -0.19 | 1.98 | 2.41 (2.34 to 2.47) | 87.88% | 10.67% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (32 dates) | 0.96 | 2.04 | 2.36 (2.29 to 2.45) | 40.27% | 8.82% | 4000 | no |
| 126 | the fixed offset (15 dates) | 1.11 | 2.14 | 2.24 (2.15 to 2.30) | 30.12% | 5.78% | 4000 | no |

The noise features' t values are in research/workstreams/ws_02/results/WS02-INVCH_sp500_noise1.json: every noise bar here can be made from them again.

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.15 | 2.87 | 3.35 (3.27 to 3.43) | 90.20% | 1.68% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-01 | 32 | +0.0176 | 0.96 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | +0.0153 | 0.72 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | +0.0073 | 0.33 | - | no verdict |
| 126 | 0 (fixed) | 2016-01 | 15 | +0.0303 | 1.11 | 2.14 | no |
| 126 | 1 | 2016-02 | 15 | +0.0330 | 1.46 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | +0.0111 | 0.37 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | +0.0239 | 0.80 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | +0.0288 | 0.95 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | +0.0223 | 0.61 | - | no verdict |
| 252 | 0 (fixed) | 2016-01 | 7 | +0.0217 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | +0.0268 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | +0.0293 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | +0.0504 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | +0.0436 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | +0.0165 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | -0.0102 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | +0.0079 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | -0.0267 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | -0.0104 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | -0.0054 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | -0.0255 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | +0.02 | -0.13 | +0.04 | -0.03 | +0.10 | +0.09 | no |
| 63 | -0.06 | -0.42 | -0.01 | -0.03 | +0.52 | +0.57 | no |
| 126 | -0.14 | -0.97 | +0.07 | -0.25 | +1.28 | +1.42 | no |
| 252 | +0.94 | -0.97 | -0.62 | -0.52 | +1.16 | +0.23 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 101 (the top fifth's edge: 0); at 63 trading days 0 of 97 (the top fifth's edge: 0); at 126 trading days 0 of 90 (the top fifth's edge: 0); at 252 trading days 0 of 78 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.10 | +0.04 | 101 | 101 |
| 63 | +0.52 | +0.24 | 97 | 97 |
| 126 | +1.28 | +0.59 | 90 | 90 |
| 252 | +1.16 | -0.73 | 78 | 78 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0017 |
| 63 | +0.0134 |
| 126 | +0.0250 |
| 252 | +0.0115 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.144. Cost drag at 10 basis points a side: 0.35% a year.

Months in which equal values cross the edge of the top fifth: 2 of 101.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0018 (t -0.19, Newey-West t -0.19, bar 1.98, 99 dates). In the predicted direction: no (the feature's predicted sign: positive). Its own noise bar, 2.41, is shown beside it: no verdict is taken from it.
Measured on 99 months and 20082 name-months (203 names a month on average); the headline on 101 months and 28330 name-months (280 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0056 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 19208 name-months (202 names a month on average); the headline on 97 months and 27182 name-months (280 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0180 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 17678 name-months (201 names a month on average); the headline on 90 months and 25187 name-months (280 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0039 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 15105 name-months (199 names a month on average); the headline on 78 months and 21758 name-months (279 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0046 | -0.34 | -0.34 | 70 | 70.0 | 1.99 | 0.49 | -0.14 | the predicted sign: no |
| split: validation | +0.0158 | 0.72 | 0.72 | 31 | 31.0 | 2.04 | 0.55 | 0.45 | the predicted sign: yes |
| block: 2016-2018 | +0.0071 | 0.46 | 0.46 | 36 | 36.0 | 2.03 | 0.58 | 0.27 | no verdict: no noise bar |
| block: 2019-2021 | -0.0204 | -0.94 | -0.94 | 36 | 36.0 | 2.03 | 0.39 | -0.54 | no verdict: no noise bar |
| block: 2022-2024 | +0.0223 | 1.04 | 1.04 | 29 | 29.0 | 2.05 | 0.55 | 0.67 | no verdict: no noise bar |
| market: down | +0.0310 | 1.59 | 1.59 | 36 | 36.0 | 2.03 | 0.67 | 0.92 | no verdict: no noise bar |
| market: up | -0.0146 | -1.07 | -1.07 | 65 | 65.0 | 2.00 | 0.42 | -0.46 | no verdict: no noise bar |
| sector: Banks / Financials | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Biotech / Pharma | -0.0077 | -0.33 | -0.33 | 101 | 101.0 | 1.98 | 0.45 | -0.11 | no verdict: no noise bar |
| sector: Energy | -0.0159 | -0.50 | -0.50 | 71 | 71.0 | 1.99 | 0.48 | -0.21 | no verdict: no noise bar |
| sector: General | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Healthcare Services | -0.0131 | -0.60 | -0.60 | 101 | 101.0 | 1.98 | 0.49 | -0.21 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0175 | 1.25 | 1.25 | 101 | 101.0 | 1.98 | 0.55 | 0.43 | no verdict: no noise bar |
| sector: Real Estate / REITs | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Retail / Consumer | -0.0037 | -0.25 | -0.25 | 101 | 101.0 | 1.98 | 0.50 | -0.09 | no verdict: no noise bar |
| sector: Technology / Software | -0.0245 | -1.22 | -1.22 | 101 | 101.0 | 1.98 | 0.45 | -0.42 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector-neutral | -0.0044 | -0.49 | -0.49 | 101 | 101.0 | 1.98 | 0.49 | -0.17 | no verdict: no noise bar |
| size-neutral | +0.0003 | 0.03 | 0.03 | 100 | 100.0 | 1.98 | 0.48 | 0.01 | no verdict: no noise bar |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: General: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 5). sector: Real Estate / REITs: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 8). sector: Utilities: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 15).

Names left out of the sector-neutral figure: 349; of the size-neutral: 865.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0019 | left out | left out | 68 | 22.7 | left out | 0.49 | 0.05 | no verdict |
| split: validation | +0.0404 | left out | left out | 29 | 9.7 | left out | 0.66 | 1.34 | no verdict |
| block: 2016-2018 | +0.0203 | left out | left out | 36 | 12.0 | left out | 0.58 | 0.74 | no verdict |
| block: 2019-2021 | -0.0092 | left out | left out | 34 | 11.3 | left out | 0.41 | -0.22 | no verdict |
| block: 2022-2024 | +0.0326 | left out | left out | 27 | 9.0 | left out | 0.63 | 1.15 | no verdict |
| market: down | +0.0312 | left out | left out | 28 | 9.3 | left out | 0.57 | 1.01 | no verdict |
| market: up | +0.0062 | left out | left out | 69 | 23.0 | left out | 0.52 | 0.18 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | -0.0106 | left out | left out | 97 | 32.3 | left out | 0.48 | -0.16 | no verdict |
| sector: Energy | -0.0152 | left out | left out | 69 | 23.0 | left out | 0.42 | -0.21 | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | +0.0146 | left out | left out | 97 | 32.3 | left out | 0.47 | 0.22 | no verdict |
| sector: Industrials / Materials | +0.0461 | left out | left out | 97 | 32.3 | left out | 0.64 | 1.17 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0183 | left out | left out | 97 | 32.3 | left out | 0.57 | 0.38 | no verdict |
| sector: Technology / Software | -0.0469 | left out | left out | 97 | 32.3 | left out | 0.35 | -0.90 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0061 | left out | left out | 97 | 32.3 | left out | 0.56 | 0.25 | no verdict |
| size-neutral | +0.0125 | left out | left out | 96 | 32.0 | left out | 0.54 | 0.39 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: General: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 5). sector: Real Estate / REITs: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 8). sector: Utilities: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 15).

Names left out of the sector-neutral figure: 327; of the size-neutral: 847.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0174 | left out | left out | 65 | 10.8 | left out | 0.54 | 0.50 | no verdict |
| split: validation | +0.0445 | left out | left out | 25 | 4.2 | left out | 0.68 | 1.96 | no verdict |
| block: 2016-2018 | +0.0428 | left out | left out | 36 | 6.0 | left out | 0.67 | 1.49 | no verdict |
| block: 2019-2021 | -0.0050 | left out | left out | 31 | 5.2 | left out | 0.42 | -0.12 | no verdict |
| block: 2022-2024 | +0.0373 | left out | left out | 23 | 3.8 | left out | 0.65 | 1.72 | no verdict |
| market: down | +0.0284 | left out | left out | 19 | 3.2 | left out | 0.58 | 1.02 | no verdict |
| market: up | +0.0240 | left out | left out | 71 | 11.8 | left out | 0.58 | 0.72 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | -0.0224 | left out | left out | 90 | 15.0 | left out | 0.47 | -0.35 | no verdict |
| sector: Energy | -0.0027 | left out | left out | 67 | 11.2 | left out | 0.45 | -0.04 | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | +0.0086 | left out | left out | 90 | 15.0 | left out | 0.48 | 0.14 | no verdict |
| sector: Industrials / Materials | +0.0740 | left out | left out | 90 | 15.0 | left out | 0.71 | 2.01 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0308 | left out | left out | 90 | 15.0 | left out | 0.61 | 0.63 | no verdict |
| sector: Technology / Software | -0.0677 | left out | left out | 90 | 15.0 | left out | 0.33 | -1.18 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0133 | left out | left out | 90 | 15.0 | left out | 0.64 | 0.56 | no verdict |
| size-neutral | +0.0207 | left out | left out | 89 | 14.8 | left out | 0.55 | 0.67 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: General: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 5). sector: Real Estate / REITs: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 8). sector: Utilities: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 15).

Names left out of the sector-neutral figure: 290; of the size-neutral: 816.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0023 | left out | left out | 58 | 4.8 | left out | 0.48 | 0.08 | no verdict |
| split: validation | +0.0381 | left out | left out | 20 | 1.7 | left out | 0.75 | 2.08 | no verdict |
| block: 2016-2018 | +0.0307 | left out | left out | 36 | 3.0 | left out | 0.56 | 1.35 | no verdict |
| block: 2019-2021 | -0.0316 | left out | left out | 24 | 2.0 | left out | 0.42 | -0.85 | no verdict |
| block: 2022-2024 | +0.0305 | left out | left out | 18 | 1.5 | left out | 0.72 | 1.73 | no verdict |
| market: down | +0.0073 | left out | left out | 13 | 1.1 | left out | 0.62 | 0.24 | no verdict |
| market: up | +0.0123 | left out | left out | 65 | 5.4 | left out | 0.54 | 0.44 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | -0.0415 | left out | left out | 78 | 6.5 | left out | 0.45 | -0.61 | no verdict |
| sector: Energy | +0.0016 | left out | left out | 60 | 5.0 | left out | 0.45 | 0.03 | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | +0.0373 | left out | left out | 78 | 6.5 | left out | 0.47 | 0.50 | no verdict |
| sector: Industrials / Materials | +0.0803 | left out | left out | 78 | 6.5 | left out | 0.71 | 2.27 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0062 | left out | left out | 78 | 6.5 | left out | 0.64 | 0.14 | no verdict |
| sector: Technology / Software | -0.0979 | left out | left out | 78 | 6.5 | left out | 0.29 | -2.32 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0056 | left out | left out | 78 | 6.5 | left out | 0.55 | 0.23 | no verdict |
| size-neutral | +0.0035 | left out | left out | 77 | 6.4 | left out | 0.55 | 0.12 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: General: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 5). sector: Real Estate / REITs: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 8). sector: Utilities: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 15).

Names left out of the sector-neutral figure: 231; of the size-neutral: 758.

## 9. Coverage

All: 28681 of 50953 name-months have a value (56.3%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6327 | 0 | 0.0 |
| Biotech / Pharma | 2683 | 2529 | 94.3 |
| Energy | 2698 | 2087 | 77.4 |
| General | 2309 | 310 | 13.4 |
| Healthcare Services | 3307 | 2567 | 77.6 |
| Industrials / Materials | 10102 | 7161 | 70.9 |
| Real Estate / REITs | 3074 | 0 | 0.0 |
| Retail / Consumer | 8684 | 7357 | 84.7 |
| Technology / Software | 6925 | 4733 | 68.3 |
| Telecom / Media | 1695 | 801 | 47.3 |
| Utilities | 3002 | 1136 | 37.8 |

Lowest months: 2017-10-02: 54.5%; 2018-08-01: 54.7%; 2017-09-01: 54.9%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 0.

Names the price door refused: 6 (no price file: 6; any other reason: 0). ACE: no price file. DISCK: no price file. FOX: no price file. GOOG: no price file. NWS: no price file. UA: no price file.

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.210% a hold; CMA +0.034; HML +0.143; Mkt-RF -0.058; Mom -0.005; RMW -0.078; SMB +0.056. R squared 0.354, 101 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

