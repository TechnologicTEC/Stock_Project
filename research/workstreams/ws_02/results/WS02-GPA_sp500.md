# WS02-GPA on sp500

Workstream ws-02. Inputs: gross_profit, assets, sic_codes. Lag rule: filed figures by the day each became public, up to the as-of day, the prior month's last trading day; no period ended over 200 days before it. Expected sign: 1. Reference: Novy-Marx (2013), Journal of Financial Economics 108(1).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit 3ba38e517bdc2cf6509858be9554dc2046dfcfd0, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp500.parquet, SHA-256 ce1b48fe9a4d7c7bc93e998e4996bdfa8938cb9227f1fa1b97a30e949a549e49; the run is on 50953 member months in 101 months.
The lab's table sic_codes was handed to the feature: universe_sp500.parquet, SHA-256 a67ab613721e33b4379c8a2830ebf30a1b9720bfc96c8c11fe126bddce9867eb. A known limit: the SIC code is today's, applied to the past (registry WS00-L1): no free dated source of codes was found, so how many names changed industry in the window is not known.
The lab's table filed_figures was handed to the feature: filed_figures_sp500.parquet, SHA-256 5c3629cb977b4cab6318ce9aeaeb88ebded3e3bb77c3c42cceb1a70c513961ff. A known limit: the score's four controls still skip the fourth quarter on about 84% of name-dates, and these figures do not. So a value or quality entry can look new only because it repairs that flaw, and its findings report says so beside the incremental row.
The lab's table filed_for was handed to the feature: filed_for_sp500.parquet, SHA-256 e87b3578edbbca731f42a70ef87319b59bd28579b109f261973a96fce635d68f. A known limit: a name with no company number that month has no row, and nor has one ruled blank there because the lab's lists gave it another company (JCI, CB, KNX and AVGO: filed_for_rulings.csv).
The lab's table market_caps was handed to the feature: universe_sp500.parquet, SHA-256 a67ab613721e33b4379c8a2830ebf30a1b9720bfc96c8c11fe126bddce9867eb. A known limit: it needs a close on the day, so January 2016, scored before the first bar, has none. Its share count is the newer of two filed ones, at most 200 days old. JCI's is blank to August 2016, where the universe table has another company's share count.

## Registered, and the verdict at the registered tier

Registry entry WS02-GPA (ws_02.yaml, at commit 3ba38e5): tier A, predicted sign +1, noise seed 2000001.

**The verdict at the registered tier (Tier A, both bars at 5%): NOT SHOWN.** The headline rank IC at 21 trading days, on every month, held to both bars at 5%: t -0.14; Student's bar 1.98; noise bar 2.31, from 4000 sticky noise features.

The headline is judged in the S&P 500 (PROGRAM.md Section 6.4): this is the figure the tier's bar is asked of. Promotion is that section's: this verdict is one of the things it asks.

The FDR step's input (no verdict is taken from it): p = 0.9079, the larger of the Student's p (0.8873) and the share of the 20000 noise features at or beyond its |t| (0.9079). PROGRAM.md Section 6.4.

Run 1 of WS02-GPA in the sp500.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | -0.0020 | -0.14 | -0.14 | 101 | 101.0 | 1.98 | 2.31 | 0.51 | -0.05 | no |
| 63 trading days | +0.0061 | left out | left out | 97 | 32.3 | left out | left out | 0.58 | 0.14 | no verdict |
| 126 trading days | +0.0166 | left out | left out | 90 | 15.0 | left out | left out | 0.59 | 0.38 | no verdict |
| 252 trading days | +0.0399 | left out | left out | 78 | 6.5 | left out | left out | 0.64 | 0.92 | no verdict |

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0009 at 21 trading days, t 0.06, 101 dates. The price-only door refused 6 name(s): ACE: no price file; DISCK: no price file; FOX: no price file; GOOG: no price file; NWS: no price file; UA: no price file.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 2000001. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | -0.14 | 1.98 | 2.31 (2.23 to 2.38) | 91.05% | 9.07% | 4000 | no |
| 21 | by split: discovery | 0.37 | 1.99 | 2.35 (2.32 to 2.42) | 77.28% | 9.90% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | -0.90 | 2.04 | 2.23 (2.18 to 2.28) | 41.70% | 7.32% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | -1.34 | 1.98 | 2.33 (2.27 to 2.40) | 25.87% | 9.47% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (32 dates) | 0.32 | 2.04 | 2.41 (2.35 to 2.49) | 79.72% | 9.60% | 4000 | no |
| 126 | the fixed offset (15 dates) | 0.49 | 2.14 | 2.34 (2.26 to 2.42) | 66.25% | 6.80% | 4000 | no |

The noise features' t values are in research/workstreams/ws_02/results/WS02-GPA_sp500_noise1.json: every noise bar here can be made from them again.

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | -0.14 | 2.87 | 3.35 (3.28 to 3.43) | 90.79% | 1.67% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-01 | 32 | +0.0076 | 0.32 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | +0.0097 | 0.37 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | +0.0007 | 0.02 | - | no verdict |
| 126 | 0 (fixed) | 2016-01 | 15 | +0.0156 | 0.49 | 2.14 | no |
| 126 | 1 | 2016-02 | 15 | +0.0186 | 0.46 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | +0.0371 | 0.74 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | +0.0152 | 0.38 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | +0.0158 | 0.40 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | -0.0038 | -0.10 | - | no verdict |
| 252 | 0 (fixed) | 2016-01 | 7 | +0.0342 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | +0.0391 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | +0.0352 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | +0.0257 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | +0.0382 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | +0.0160 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | +0.0498 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | +0.0407 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | +0.0607 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | +0.0385 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | +0.0489 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | +0.0606 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.03 | +0.03 | -0.06 | +0.09 | -0.03 | +0.00 | no |
| 63 | -0.26 | +0.02 | -0.09 | +0.37 | -0.04 | +0.22 | no |
| 126 | -0.75 | -0.10 | -0.33 | +1.05 | +0.11 | +0.86 | no |
| 252 | -2.82 | +0.24 | -1.01 | +3.09 | +0.45 | +3.27 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 101 (the top fifth's edge: 0); at 63 trading days 0 of 97 (the top fifth's edge: 0); at 126 trading days 0 of 90 (the top fifth's edge: 0); at 252 trading days 0 of 78 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | -0.03 | -0.14 | 101 | 101 |
| 63 | -0.04 | -0.31 | 97 | 97 |
| 126 | +0.11 | -0.27 | 90 | 90 |
| 252 | +0.45 | -0.23 | 78 | 78 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | -0.0020 |
| 63 | +0.0061 |
| 126 | +0.0166 |
| 252 | +0.0399 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.051. Cost drag at 10 basis points a side: 0.12% a year.

Months in which equal values cross the edge of the top fifth: 1 of 101.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0148 (t -1.34, Newey-West t -1.34, bar 1.98, 99 dates). In the predicted direction: no (the feature's predicted sign: positive). Its own noise bar, 2.33, is shown beside it: no verdict is taken from it.
Measured on 99 months and 18217 name-months (184 names a month on average); the headline on 101 months and 24901 name-months (247 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0050 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 17362 name-months (183 names a month on average); the headline on 97 months and 23785 name-months (245 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0055 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 15900 name-months (181 names a month on average); the headline on 90 months and 21885 name-months (243 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0166 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 13395 name-months (176 names a month on average); the headline on 78 months and 18583 name-months (238 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0063 | 0.37 | 0.37 | 70 | 70.0 | 1.99 | 0.54 | 0.15 | the predicted sign: yes |
| split: validation | -0.0207 | -0.90 | -0.90 | 31 | 31.0 | 2.04 | 0.45 | -0.56 | the predicted sign: no |
| block: 2016-2018 | -0.0032 | -0.15 | -0.15 | 36 | 36.0 | 2.03 | 0.50 | -0.09 | no verdict: no noise bar |
| block: 2019-2021 | +0.0227 | 0.83 | 0.83 | 36 | 36.0 | 2.03 | 0.58 | 0.48 | no verdict: no noise bar |
| block: 2022-2024 | -0.0310 | -1.40 | -1.40 | 29 | 29.0 | 2.05 | 0.45 | -0.90 | no verdict: no noise bar |
| market: down | +0.0105 | 0.40 | 0.40 | 36 | 36.0 | 2.03 | 0.56 | 0.23 | no verdict: no noise bar |
| market: up | -0.0089 | -0.56 | -0.56 | 65 | 65.0 | 2.00 | 0.49 | -0.24 | no verdict: no noise bar |
| sector: Banks / Financials | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Biotech / Pharma | +0.0331 | 1.07 | 1.07 | 55 | 55.0 | 2.00 | 0.55 | 0.50 | no verdict: no noise bar |
| sector: Energy | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: General | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Healthcare Services | -0.0026 | -0.07 | -0.07 | 70 | 70.0 | 1.99 | 0.46 | -0.03 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0017 | 0.08 | 0.08 | 101 | 101.0 | 1.98 | 0.51 | 0.03 | no verdict: no noise bar |
| sector: Real Estate / REITs | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0249 | 1.33 | 1.33 | 101 | 101.0 | 1.98 | 0.46 | 0.46 | no verdict: no noise bar |
| sector: Technology / Software | +0.0081 | 0.60 | 0.60 | 101 | 101.0 | 1.98 | 0.51 | 0.21 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector-neutral | +0.0112 | 0.95 | 0.95 | 101 | 101.0 | 1.98 | 0.50 | 0.33 | no verdict: no noise bar |
| size-neutral | -0.0042 | -0.32 | -0.32 | 100 | 100.0 | 1.98 | 0.51 | -0.11 | no verdict: no noise bar |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Energy: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 13). sector: General: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 17). sector: Real Estate / REITs: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 8). sector: Utilities: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 10).

Names left out of the sector-neutral figure: 311; of the size-neutral: 648.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0219 | left out | left out | 68 | 22.7 | left out | 0.60 | 0.48 | no verdict |
| split: validation | -0.0310 | left out | left out | 29 | 9.7 | left out | 0.52 | -0.87 | no verdict |
| block: 2016-2018 | +0.0089 | left out | left out | 36 | 12.0 | left out | 0.61 | 0.23 | no verdict |
| block: 2019-2021 | +0.0234 | left out | left out | 34 | 11.3 | left out | 0.56 | 0.45 | no verdict |
| block: 2022-2024 | -0.0195 | left out | left out | 27 | 9.0 | left out | 0.56 | -0.57 | no verdict |
| market: down | +0.0189 | left out | left out | 28 | 9.3 | left out | 0.68 | 0.45 | no verdict |
| market: up | +0.0009 | left out | left out | 69 | 23.0 | left out | 0.54 | 0.02 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | +0.0584 | left out | left out | 51 | 17.0 | left out | 0.61 | 1.10 | no verdict |
| sector: Energy | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | +0.0046 | left out | left out | 66 | 22.0 | left out | 0.55 | 0.05 | no verdict |
| sector: Industrials / Materials | +0.0044 | left out | left out | 97 | 32.3 | left out | 0.51 | 0.07 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0514 | left out | left out | 97 | 32.3 | left out | 0.62 | 0.88 | no verdict |
| sector: Technology / Software | +0.0201 | left out | left out | 97 | 32.3 | left out | 0.52 | 0.46 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0265 | left out | left out | 97 | 32.3 | left out | 0.58 | 0.70 | no verdict |
| size-neutral | +0.0009 | left out | left out | 96 | 32.0 | left out | 0.54 | 0.02 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Energy: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 13). sector: General: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 17). sector: Real Estate / REITs: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 8). sector: Utilities: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 10).

Names left out of the sector-neutral figure: 297; of the size-neutral: 636.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0343 | left out | left out | 65 | 10.8 | left out | 0.63 | 0.72 | no verdict |
| split: validation | -0.0293 | left out | left out | 25 | 4.2 | left out | 0.48 | -0.93 | no verdict |
| block: 2016-2018 | +0.0247 | left out | left out | 36 | 6.0 | left out | 0.64 | 0.58 | no verdict |
| block: 2019-2021 | +0.0258 | left out | left out | 31 | 5.2 | left out | 0.58 | 0.46 | no verdict |
| block: 2022-2024 | -0.0084 | left out | left out | 23 | 3.8 | left out | 0.52 | -0.35 | no verdict |
| market: down | +0.0387 | left out | left out | 19 | 3.2 | left out | 0.58 | 0.81 | no verdict |
| market: up | +0.0107 | left out | left out | 71 | 11.8 | left out | 0.59 | 0.25 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | +0.1425 | left out | left out | 45 | 7.5 | left out | 0.84 | 3.41 | no verdict |
| sector: Energy | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | -0.0082 | left out | left out | 59 | 9.8 | left out | 0.42 | -0.09 | no verdict |
| sector: Industrials / Materials | +0.0129 | left out | left out | 90 | 15.0 | left out | 0.56 | 0.21 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0752 | left out | left out | 90 | 15.0 | left out | 0.72 | 1.19 | no verdict |
| sector: Technology / Software | +0.0169 | left out | left out | 90 | 15.0 | left out | 0.50 | 0.38 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0367 | left out | left out | 90 | 15.0 | left out | 0.60 | 0.99 | no verdict |
| size-neutral | +0.0095 | left out | left out | 89 | 14.8 | left out | 0.53 | 0.23 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Energy: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 13). sector: General: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 17). sector: Real Estate / REITs: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 8). sector: Utilities: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 10).

Names left out of the sector-neutral figure: 273; of the size-neutral: 614.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0599 | left out | left out | 58 | 4.8 | left out | 0.64 | 1.29 | no verdict |
| split: validation | -0.0180 | left out | left out | 20 | 1.7 | left out | 0.65 | -0.68 | no verdict |
| block: 2016-2018 | +0.0303 | left out | left out | 36 | 3.0 | left out | 0.61 | 0.62 | no verdict |
| block: 2019-2021 | +0.0847 | left out | left out | 24 | 2.0 | left out | 0.62 | 1.91 | no verdict |
| block: 2022-2024 | -0.0005 | left out | left out | 18 | 1.5 | left out | 0.72 | -0.02 | no verdict |
| market: down | +0.0491 | left out | left out | 13 | 1.1 | left out | 0.69 | 1.09 | no verdict |
| market: up | +0.0381 | left out | left out | 65 | 5.4 | left out | 0.63 | 0.88 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | +0.2203 | left out | left out | 33 | 2.8 | left out | 0.97 | 6.00 | no verdict |
| sector: Energy | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | +0.0208 | left out | left out | 47 | 3.9 | left out | 0.53 | 0.26 | no verdict |
| sector: Industrials / Materials | +0.0128 | left out | left out | 78 | 6.5 | left out | 0.45 | 0.21 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.1171 | left out | left out | 78 | 6.5 | left out | 0.74 | 2.22 | no verdict |
| sector: Technology / Software | +0.0241 | left out | left out | 78 | 6.5 | left out | 0.59 | 0.60 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0606 | left out | left out | 78 | 6.5 | left out | 0.73 | 1.92 | no verdict |
| size-neutral | +0.0367 | left out | left out | 77 | 6.4 | left out | 0.60 | 0.87 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Energy: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 13). sector: General: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 17). sector: Real Estate / REITs: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 8). sector: Utilities: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 10).

Names left out of the sector-neutral figure: 234; of the size-neutral: 577.

## 9. Coverage

All: 25062 of 50953 name-months have a value (49.2%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6327 | 0 | 0.0 |
| Biotech / Pharma | 2683 | 1711 | 63.8 |
| Energy | 2698 | 582 | 21.6 |
| General | 2309 | 1324 | 57.3 |
| Healthcare Services | 3307 | 2184 | 66.0 |
| Industrials / Materials | 10102 | 5809 | 57.5 |
| Real Estate / REITs | 3074 | 0 | 0.0 |
| Retail / Consumer | 8684 | 6806 | 78.4 |
| Technology / Software | 6925 | 5556 | 80.2 |
| Telecom / Media | 1695 | 497 | 29.3 |
| Utilities | 3002 | 593 | 19.8 |

Lowest months: 2018-11-01: 36.8%; 2019-01-02: 37.0%; 2018-12-03: 37.2%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 0.

Names the price door refused: 6 (no price file: 6; any other reason: 0). ACE: no price file. DISCK: no price file. FOX: no price file. GOOG: no price file. NWS: no price file. UA: no price file.

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha -0.117% a hold; CMA +0.163; HML -0.270; Mkt-RF +0.014; Mom +0.016; RMW +0.210; SMB +0.132. R squared 0.241, 101 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

