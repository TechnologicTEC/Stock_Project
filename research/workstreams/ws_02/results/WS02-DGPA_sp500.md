# WS02-DGPA on sp500

Workstream ws-02. Inputs: gross_profit, assets, sic_codes. Lag rule: filed figures by the day each became public, up to the as-of day, the prior month's last trading day; no period ended over 200 days before it. Expected sign: 1. Reference: none on the list: our own reading of Akbas, Jiang and Koch (2017), The Accounting Review 92(5).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit 2bee084950d6a73f80c1413a2784aafbe1a1122e, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp500.parquet, SHA-256 ce1b48fe9a4d7c7bc93e998e4996bdfa8938cb9227f1fa1b97a30e949a549e49; the run is on 50953 member months in 101 months.
The lab's table sic_codes was handed to the feature: universe_sp500.parquet, SHA-256 a67ab613721e33b4379c8a2830ebf30a1b9720bfc96c8c11fe126bddce9867eb. A known limit: the SIC code is today's, applied to the past (registry WS00-L1): no free dated source of codes was found, so how many names changed industry in the window is not known.
The lab's table filed_figures was handed to the feature: filed_figures_sp500.parquet, SHA-256 5c3629cb977b4cab6318ce9aeaeb88ebded3e3bb77c3c42cceb1a70c513961ff. A known limit: the score's four controls still skip the fourth quarter on about 84% of name-dates, and these figures do not. So a value or quality entry can look new only because it repairs that flaw, and its findings report says so beside the incremental row.
The lab's table filed_for was handed to the feature: filed_for_sp500.parquet, SHA-256 e87b3578edbbca731f42a70ef87319b59bd28579b109f261973a96fce635d68f. A known limit: a name with no company number that month has no row, and nor has one ruled blank there because the lab's lists gave it another company (JCI, CB, KNX and AVGO: filed_for_rulings.csv).
The lab's table market_caps was handed to the feature: universe_sp500.parquet, SHA-256 a67ab613721e33b4379c8a2830ebf30a1b9720bfc96c8c11fe126bddce9867eb. A known limit: it needs a close on the day, so January 2016, scored before the first bar, has none. Its share count is the newer of two filed ones, at most 200 days old. JCI's is blank to August 2016, where the universe table has another company's share count.

## Registered, and the verdict at the registered tier

Registry entry WS02-DGPA (ws_02.yaml, at commit 2bee084): tier B, predicted sign +1, noise seed 2000007.

**The verdict at the registered tier (Tier B, both bars at 0.5%): NOT SHOWN.** The headline rank IC at 21 trading days, on every month, held to both bars at 0.5%: t -1.23; Student's bar 2.87; noise bar 3.28, from 20000 sticky noise features.

The headline is judged in the S&P 500 (PROGRAM.md Section 6.4): this is the figure the tier's bar is asked of. Promotion is that section's: this verdict is one of the things it asks.

The FDR step's input (no verdict is taken from it): p = 0.3064, the larger of the Student's p (0.2201) and the share of the 20000 noise features at or beyond its |t| (0.3064). PROGRAM.md Section 6.4.

Run 1 of WS02-DGPA in the sp500.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | -0.0136 | -1.23 | -1.23 | 101 | 101.0 | 1.98 | 2.33 | 0.46 | -0.43 | no |
| 63 trading days | -0.0314 | left out | left out | 97 | 32.3 | left out | left out | 0.33 | -0.95 | no verdict |
| 126 trading days | -0.0337 | left out | left out | 90 | 15.0 | left out | left out | 0.41 | -1.07 | no verdict |
| 252 trading days | -0.0269 | left out | left out | 78 | 6.5 | left out | left out | 0.32 | -1.04 | no verdict |

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC -0.0135 at 21 trading days, t -1.22, 101 dates. The price-only door refused 6 name(s): ACE: no price file; DISCK: no price file; FOX: no price file; GOOG: no price file; NWS: no price file; UA: no price file.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 2000007. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | -1.23 | 1.98 | 2.33 (2.26 to 2.41) | 31.30% | 9.38% | 4000 | no |
| 21 | by split: discovery | -1.33 | 1.99 | 2.34 (2.29 to 2.40) | 28.30% | 10.12% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | -0.20 | 2.04 | 2.18 (2.14 to 2.26) | 85.32% | 6.80% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | -2.06 | 1.98 | 2.30 (2.24 to 2.35) | 7.92% | 9.32% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (32 dates) | -1.23 | 2.04 | 2.42 (2.35 to 2.48) | 31.80% | 10.12% | 4000 | no |
| 126 | the fixed offset (15 dates) | -1.06 | 2.14 | 2.27 (2.19 to 2.34) | 35.98% | 6.10% | 4000 | no |

The noise features' t values are in research/workstreams/ws_02/results/WS02-DGPA_sp500_noise1.json: every noise bar here can be made from them again.

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | -1.23 | 2.87 | 3.28 (3.23 to 3.36) | 30.64% | 1.42% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-01 | 32 | -0.0279 | -1.23 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | -0.0311 | -1.54 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | -0.0351 | -1.93 | - | no verdict |
| 126 | 0 (fixed) | 2016-01 | 15 | -0.0324 | -1.06 | 2.14 | no |
| 126 | 1 | 2016-02 | 15 | -0.0402 | -1.41 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | -0.0347 | -1.41 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | -0.0282 | -0.98 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | -0.0237 | -0.86 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | -0.0442 | -1.35 | - | no verdict |
| 252 | 0 (fixed) | 2016-01 | 7 | -0.0004 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | -0.0140 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | -0.0395 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | -0.0446 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | -0.0321 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | -0.0690 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | -0.0139 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | -0.0113 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | -0.0091 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | -0.0214 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | -0.0204 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | -0.0406 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | +0.34 | -0.05 | -0.08 | -0.11 | -0.10 | -0.44 | no |
| 63 | +0.99 | -0.05 | -0.10 | -0.39 | -0.44 | -1.43 | falling |
| 126 | +1.57 | -0.09 | -0.04 | -0.20 | -1.21 | -2.78 | no |
| 252 | +2.84 | -0.32 | -0.63 | -0.64 | -1.22 | -4.06 | falling |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 101 (the top fifth's edge: 0); at 63 trading days 0 of 97 (the top fifth's edge: 0); at 126 trading days 0 of 90 (the top fifth's edge: 0); at 252 trading days 0 of 78 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | -0.10 | -0.20 | 101 | 101 |
| 63 | -0.44 | -0.69 | 97 | 97 |
| 126 | -1.21 | -1.51 | 90 | 90 |
| 252 | -1.22 | -1.68 | 78 | 78 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | -0.0136 |
| 63 | -0.0314 |
| 126 | -0.0337 |
| 252 | -0.0269 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.152. Cost drag at 10 basis points a side: 0.36% a year.

Months in which equal values cross the edge of the top fifth: 0 of 101.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0212 (t -2.06, Newey-West t -2.06, bar 1.98, 99 dates). In the predicted direction: no (the feature's predicted sign: positive). Its own noise bar, 2.30, is shown beside it: no verdict is taken from it.
Measured on 99 months and 17152 name-months (173 names a month on average); the headline on 101 months and 23445 name-months (232 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0367 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 16328 name-months (172 names a month on average); the headline on 97 months and 22368 name-months (231 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0385 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 14917 name-months (170 names a month on average); the headline on 90 months and 20536 name-months (228 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0273 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 12507 name-months (165 names a month on average); the headline on 78 months and 17377 name-months (223 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0179 | -1.33 | -1.33 | 70 | 70.0 | 1.99 | 0.44 | -0.55 | the predicted sign: no |
| split: validation | -0.0040 | -0.20 | -0.20 | 31 | 31.0 | 2.04 | 0.48 | -0.13 | the predicted sign: no |
| block: 2016-2018 | -0.0027 | -0.13 | -0.13 | 36 | 36.0 | 2.03 | 0.53 | -0.07 | no verdict: no noise bar |
| block: 2019-2021 | -0.0279 | -1.65 | -1.65 | 36 | 36.0 | 2.03 | 0.36 | -0.95 | no verdict: no noise bar |
| block: 2022-2024 | -0.0095 | -0.49 | -0.49 | 29 | 29.0 | 2.05 | 0.48 | -0.32 | no verdict: no noise bar |
| market: down | -0.0067 | -0.36 | -0.36 | 36 | 36.0 | 2.03 | 0.47 | -0.21 | no verdict: no noise bar |
| market: up | -0.0174 | -1.27 | -1.27 | 65 | 65.0 | 2.00 | 0.45 | -0.55 | no verdict: no noise bar |
| sector: Banks / Financials | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Biotech / Pharma | -0.0362 | -0.98 | -0.98 | 40 | 40.0 | 2.02 | 0.42 | -0.54 | no verdict: no noise bar |
| sector: Energy | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: General | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Healthcare Services | -0.0536 | -1.46 | -1.46 | 56 | 56.0 | 2.00 | 0.46 | -0.68 | no verdict: no noise bar |
| sector: Industrials / Materials | -0.0219 | -1.30 | -1.30 | 101 | 101.0 | 1.98 | 0.46 | -0.45 | no verdict: no noise bar |
| sector: Real Estate / REITs | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Retail / Consumer | -0.0125 | -0.75 | -0.75 | 101 | 101.0 | 1.98 | 0.48 | -0.26 | no verdict: no noise bar |
| sector: Technology / Software | -0.0305 | -1.59 | -1.59 | 101 | 101.0 | 1.98 | 0.48 | -0.55 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector-neutral | -0.0180 | -1.78 | -1.78 | 101 | 101.0 | 1.98 | 0.51 | -0.61 | no verdict: no noise bar |
| size-neutral | -0.0152 | -1.38 | -1.38 | 100 | 100.0 | 1.98 | 0.44 | -0.48 | no verdict: no noise bar |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Energy: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 11). sector: General: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 17). sector: Real Estate / REITs: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 8). sector: Utilities: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 9).

Names left out of the sector-neutral figure: 408; of the size-neutral: 610.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0292 | left out | left out | 68 | 22.7 | left out | 0.35 | -0.79 | no verdict |
| split: validation | -0.0365 | left out | left out | 29 | 9.7 | left out | 0.28 | -1.61 | no verdict |
| block: 2016-2018 | -0.0131 | left out | left out | 36 | 12.0 | left out | 0.44 | -0.33 | no verdict |
| block: 2019-2021 | -0.0473 | left out | left out | 34 | 11.3 | left out | 0.24 | -1.47 | no verdict |
| block: 2022-2024 | -0.0355 | left out | left out | 27 | 9.0 | left out | 0.30 | -1.53 | no verdict |
| market: down | -0.0528 | left out | left out | 28 | 9.3 | left out | 0.36 | -1.50 | no verdict |
| market: up | -0.0227 | left out | left out | 69 | 23.0 | left out | 0.32 | -0.70 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | -0.1233 | left out | left out | 38 | 12.7 | left out | 0.32 | -2.24 | no verdict |
| sector: Energy | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | -0.0367 | left out | left out | 52 | 17.3 | left out | 0.42 | -0.53 | no verdict |
| sector: Industrials / Materials | -0.0453 | left out | left out | 97 | 32.3 | left out | 0.44 | -0.98 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | -0.0234 | left out | left out | 97 | 32.3 | left out | 0.52 | -0.44 | no verdict |
| sector: Technology / Software | -0.0572 | left out | left out | 97 | 32.3 | left out | 0.31 | -1.08 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | -0.0327 | left out | left out | 97 | 32.3 | left out | 0.35 | -1.06 | no verdict |
| size-neutral | -0.0343 | left out | left out | 96 | 32.0 | left out | 0.35 | -1.04 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Energy: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 11). sector: General: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 17). sector: Real Estate / REITs: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 8). sector: Utilities: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 9).

Names left out of the sector-neutral figure: 394; of the size-neutral: 598.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0332 | left out | left out | 65 | 10.8 | left out | 0.45 | -1.00 | no verdict |
| split: validation | -0.0349 | left out | left out | 25 | 4.2 | left out | 0.32 | -1.28 | no verdict |
| block: 2016-2018 | -0.0110 | left out | left out | 36 | 6.0 | left out | 0.56 | -0.32 | no verdict |
| block: 2019-2021 | -0.0636 | left out | left out | 31 | 5.2 | left out | 0.29 | -2.23 | no verdict |
| block: 2022-2024 | -0.0288 | left out | left out | 23 | 3.8 | left out | 0.35 | -1.04 | no verdict |
| market: down | -0.0739 | left out | left out | 19 | 3.2 | left out | 0.26 | -2.41 | no verdict |
| market: up | -0.0229 | left out | left out | 71 | 11.8 | left out | 0.45 | -0.74 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | -0.1640 | left out | left out | 36 | 6.0 | left out | 0.17 | -3.50 | no verdict |
| sector: Energy | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | -0.0141 | left out | left out | 45 | 7.5 | left out | 0.44 | -0.20 | no verdict |
| sector: Industrials / Materials | -0.0586 | left out | left out | 90 | 15.0 | left out | 0.38 | -1.27 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | -0.0161 | left out | left out | 90 | 15.0 | left out | 0.52 | -0.31 | no verdict |
| sector: Technology / Software | -0.0529 | left out | left out | 90 | 15.0 | left out | 0.43 | -0.97 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | -0.0356 | left out | left out | 90 | 15.0 | left out | 0.40 | -1.17 | no verdict |
| size-neutral | -0.0391 | left out | left out | 89 | 14.8 | left out | 0.37 | -1.28 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Energy: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 11). sector: General: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 17). sector: Real Estate / REITs: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 8). sector: Utilities: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 9).

Names left out of the sector-neutral figure: 370; of the size-neutral: 576.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0372 | left out | left out | 58 | 4.8 | left out | 0.26 | -1.45 | no verdict |
| split: validation | +0.0029 | left out | left out | 20 | 1.7 | left out | 0.50 | 0.12 | no verdict |
| block: 2016-2018 | -0.0176 | left out | left out | 36 | 3.0 | left out | 0.33 | -0.80 | no verdict |
| block: 2019-2021 | -0.0752 | left out | left out | 24 | 2.0 | left out | 0.12 | -2.65 | no verdict |
| block: 2022-2024 | +0.0189 | left out | left out | 18 | 1.5 | left out | 0.56 | 0.90 | no verdict |
| market: down | -0.0385 | left out | left out | 13 | 1.1 | left out | 0.15 | -2.64 | no verdict |
| market: up | -0.0246 | left out | left out | 65 | 5.4 | left out | 0.35 | -0.89 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | -0.1614 | left out | left out | 25 | 2.1 | left out | 0.32 | -2.79 | no verdict |
| sector: Energy | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | +0.0685 | left out | left out | 33 | 2.8 | left out | 0.64 | 1.10 | no verdict |
| sector: Industrials / Materials | -0.0599 | left out | left out | 78 | 6.5 | left out | 0.37 | -1.53 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | -0.0271 | left out | left out | 78 | 6.5 | left out | 0.51 | -0.66 | no verdict |
| sector: Technology / Software | -0.0494 | left out | left out | 78 | 6.5 | left out | 0.36 | -1.05 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | -0.0325 | left out | left out | 78 | 6.5 | left out | 0.33 | -1.21 | no verdict |
| size-neutral | -0.0387 | left out | left out | 77 | 6.4 | left out | 0.29 | -1.51 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Energy: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 11). sector: General: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 16). sector: Real Estate / REITs: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 8). sector: Utilities: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 9).

Names left out of the sector-neutral figure: 331; of the size-neutral: 539.

## 9. Coverage

All: 23597 of 50953 name-months have a value (46.3%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6327 | 0 | 0.0 |
| Biotech / Pharma | 2683 | 1536 | 57.2 |
| Energy | 2698 | 501 | 18.6 |
| General | 2309 | 1236 | 53.5 |
| Healthcare Services | 3307 | 2081 | 62.9 |
| Industrials / Materials | 10102 | 5362 | 53.1 |
| Real Estate / REITs | 3074 | 0 | 0.0 |
| Retail / Consumer | 8684 | 6612 | 76.1 |
| Technology / Software | 6925 | 5288 | 76.4 |
| Telecom / Media | 1695 | 465 | 27.4 |
| Utilities | 3002 | 516 | 17.2 |

Lowest months: 2018-11-01: 34.7%; 2018-10-01: 35.4%; 2018-09-04: 35.8%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 0.

Names the price door refused: 6 (no price file: 6; any other reason: 0). ACE: no price file. DISCK: no price file. FOX: no price file. GOOG: no price file. NWS: no price file. UA: no price file.

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha -0.158% a hold; CMA -0.041; HML -0.036; Mkt-RF +0.049; Mom +0.029; RMW -0.000; SMB -0.072. R squared 0.065, 101 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

