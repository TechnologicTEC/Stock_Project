# WS18-ALL on sp500

Workstream ws-18. Inputs: WS18-RDM, WS18-OCFP. Lag rule: each member's own: all of them read the one view, cut off at the as-of day. Expected sign: 1. Reference: none: the equal-weight average of this workstream's own entries.
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit c9a27a28c009cbf6b0948a18cb57ad68a35f197f, the working copy clean (checked before the run); engine tree 403f7325f99b, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp500.parquet, SHA-256 ce1b48fe9a4d7c7bc93e998e4996bdfa8938cb9227f1fa1b97a30e949a549e49; the run is on 50953 member months in 101 months.
The lab's table sic_codes was handed to the feature: universe_sp500.parquet, SHA-256 7c14a143569fce316b1cfe377898f90b785df8072ab1958471846e4b72bb0652. A known limit: the SIC code is today's, applied to the past (registry WS00-L1): no free dated source of codes was found, so how many names changed industry in the window is not known.
The lab's table filed_figures was handed to the feature: filed_figures_sp500.parquet, SHA-256 5c3629cb977b4cab6318ce9aeaeb88ebded3e3bb77c3c42cceb1a70c513961ff. A known limit: the score's four controls still skip the fourth quarter on about 84% of name-dates, and these figures do not. So a value or quality entry can look new only because it repairs that flaw, and its findings report says so beside the incremental row.
The lab's table filed_for was handed to the feature: filed_for_sp500.parquet, SHA-256 e87b3578edbbca731f42a70ef87319b59bd28579b109f261973a96fce635d68f. A known limit: a name with no company number that month has no row, and nor has one ruled blank there because the lab's lists gave it another company (JCI, CB, KNX and AVGO: filed_for_rulings.csv).
The lab's table market_caps was handed to the feature: universe_sp500.parquet, SHA-256 7c14a143569fce316b1cfe377898f90b785df8072ab1958471846e4b72bb0652. A known limit: it needs a close on the day, so January 2016, scored before the first bar, has none. Its share count is the newer of two filed ones, at most 200 days old; for names with more than one class of share it is a quarter's average, at most 280 days old. It is blank while a new count waits for a second filing, and on a count from before a deal completed within 24 months of an S-4. JCI's is blank through 31 Oct 2016. In 81 member months it goes by a ruling (market_cap_count_rulings.csv): the balance sheet's count for CPAY, GXO, JBHT, PCG, GNW and DLTR, and none for RGA, PR and AA. Known and left: GRMN's count is 4% to 10% too large to January 2020, CZR's is older than a sale of shares on 30 Oct 2020, and GME's and RGEN's of autumn 2026 are not settled.

## Registered, and the verdict at the registered tier

Registry entry WS18-ALL (ws_18.yaml, at commit c9a27a2): tier B, predicted sign +1, noise seed 18000004.

**The verdict at the registered tier (Tier B, both bars at 0.5%): NOT SHOWN.** The headline rank IC at 21 trading days, on every month, held to both bars at 0.5%: t 0.51; Student's bar 2.87; noise bar 3.24, from 20000 sticky noise features.

The headline is judged in the S&P 500 (PROGRAM.md Section 6.4): this is the figure the tier's bar is asked of. Promotion is that section's: this verdict is one of the things it asks.

The FDR step's input (no verdict is taken from it): p = 0.6643, the larger of the Student's p (0.6125) and the share of the 20000 noise features at or beyond its |t| (0.6643). PROGRAM.md Section 6.4.

Run 1 of WS18-ALL in the sp500.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0083 | 0.51 | 0.51 | 100 | 100.0 | 1.98 | 2.27 | 0.51 | 0.18 | no |
| 63 trading days | +0.0006 | left out | left out | 96 | 32.0 | left out | left out | 0.46 | 0.01 | no verdict |
| 126 trading days | -0.0101 | left out | left out | 89 | 14.8 | left out | left out | 0.42 | -0.19 | no verdict |
| 252 trading days | -0.0441 | left out | left out | 77 | 6.4 | left out | left out | 0.32 | -0.82 | no verdict |

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0004 at 21 trading days, t 0.02, 100 dates. The price-only door refused 6 name(s): ACE: no price file; DISCK: no price file; FOX: no price file; GOOG: no price file; NWS: no price file; UA: no price file.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 18000004. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.51 | 1.98 | 2.27 (2.23 to 2.34) | 66.67% | 9.25% | 4000 | no |
| 21 | by split: discovery | -0.19 | 2.00 | 2.30 (2.23 to 2.37) | 87.00% | 8.97% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 1.12 | 2.04 | 2.18 (2.14 to 2.25) | 31.00% | 6.88% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | -0.36 | 1.98 | 2.40 (2.32 to 2.48) | 76.48% | 10.05% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (31 dates) | 0.17 | 2.04 | 2.37 (2.31 to 2.47) | 88.90% | 9.90% | 4000 | no |
| 126 | the fixed offset (14 dates) | 0.14 | 2.16 | 2.33 (2.25 to 2.41) | 89.88% | 6.65% | 4000 | no |

The noise features' t values are in research/workstreams/ws_18/results/WS18-ALL_sp500_noise1.json: every noise bar here can be made from them again.

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.51 | 2.87 | 3.24 (3.17 to 3.36) | 66.43% | 1.38% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-04 | 31 | +0.0049 | 0.17 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | -0.0055 | -0.17 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | +0.0027 | 0.08 | - | no verdict |
| 126 | 0 (fixed) | 2016-07 | 14 | +0.0081 | 0.14 | 2.16 | no |
| 126 | 1 | 2016-02 | 15 | -0.0205 | -0.48 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | -0.0222 | -0.51 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | -0.0087 | -0.24 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | -0.0218 | -0.44 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | +0.0077 | 0.12 | - | no verdict |
| 252 | 0 (fixed) | 2017-01 | 6 | -0.0798 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | -0.0404 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | -0.0282 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | +0.0110 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | -0.0386 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | -0.0285 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | -0.0284 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | -0.0666 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | -0.0593 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | -0.0484 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | -0.0561 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | -0.0824 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.18 | -0.02 | -0.08 | -0.05 | +0.33 | +0.51 | no |
| 63 | -0.27 | -0.00 | -0.12 | -0.30 | +0.69 | +0.96 | no |
| 126 | -0.09 | -0.02 | +0.04 | -1.03 | +1.12 | +1.21 | no |
| 252 | +1.21 | +0.18 | -0.20 | -2.42 | +1.25 | +0.03 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 2 of 100 (the top fifth's edge: 0); at 63 trading days 2 of 96 (the top fifth's edge: 0); at 126 trading days 2 of 89 (the top fifth's edge: 0); at 252 trading days 2 of 77 (the top fifth's edge: 0). In those months the names of one value are put in order by ticker, so the ticker decides which of them are in which fifth: read the fifths and the top fifth's rows with that in mind. The rank IC gives equal values one rank and is not touched.

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.33 | +0.29 | 100 | 100 |
| 63 | +0.69 | +0.43 | 96 | 96 |
| 126 | +1.12 | +0.53 | 89 | 89 |
| 252 | +1.25 | -0.41 | 77 | 77 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0083 |
| 63 | +0.0006 |
| 126 | -0.0101 |
| 252 | -0.0441 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.104. Cost drag at 10 basis points a side: 0.25% a year.

Months in which equal values cross the edge of the top fifth: 0 of 100.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0041 (t -0.36, Newey-West t -0.36, bar 1.98, 99 dates). In the predicted direction: no (the feature's predicted sign: positive). Its own noise bar, 2.40, is shown beside it: no verdict is taken from it.
Measured on 99 months and 27185 name-months (275 names a month on average); the headline on 100 months and 37698 name-months (377 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0111 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 25998 name-months (274 names a month on average); the headline on 96 months and 36127 name-months (376 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0170 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 23906 name-months (272 names a month on average); the headline on 89 months and 33379 name-months (375 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0477 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 20380 name-months (268 names a month on average); the headline on 77 months and 28679 name-months (372 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0036 | -0.19 | -0.19 | 69 | 69.0 | 2.00 | 0.49 | -0.08 | the predicted sign: no |
| split: validation | +0.0346 | 1.12 | 1.12 | 31 | 31.0 | 2.04 | 0.55 | 0.70 | the predicted sign: yes |
| block: 2016-2018 | +0.0220 | 1.10 | 1.10 | 35 | 35.0 | 2.03 | 0.54 | 0.65 | no verdict: no noise bar |
| block: 2019-2021 | -0.0260 | -0.85 | -0.85 | 36 | 36.0 | 2.03 | 0.47 | -0.49 | no verdict: no noise bar |
| block: 2022-2024 | +0.0343 | 1.03 | 1.03 | 29 | 29.0 | 2.05 | 0.52 | 0.66 | no verdict: no noise bar |
| market: down | -0.0128 | -0.42 | -0.42 | 35 | 35.0 | 2.03 | 0.43 | -0.25 | no verdict: no noise bar |
| market: up | +0.0196 | 1.03 | 1.03 | 65 | 65.0 | 2.00 | 0.55 | 0.44 | no verdict: no noise bar |
| sector: Banks / Financials | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Biotech / Pharma | -0.0516 | -1.69 | -1.69 | 100 | 100.0 | 1.98 | 0.41 | -0.59 | no verdict: no noise bar |
| sector: Energy | +0.0421 | 1.49 | 1.49 | 86 | 86.0 | 1.99 | 0.57 | 0.56 | no verdict: no noise bar |
| sector: General | -0.0395 | -1.15 | -1.15 | 76 | 76.0 | 1.99 | 0.50 | -0.46 | no verdict: no noise bar |
| sector: Healthcare Services | +0.0043 | 0.15 | 0.15 | 100 | 100.0 | 1.98 | 0.46 | 0.05 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0148 | 0.71 | 0.71 | 100 | 100.0 | 1.98 | 0.59 | 0.25 | no verdict: no noise bar |
| sector: Real Estate / REITs | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Retail / Consumer | -0.0068 | -0.32 | -0.32 | 100 | 100.0 | 1.98 | 0.47 | -0.11 | no verdict: no noise bar |
| sector: Technology / Software | +0.0268 | 1.13 | 1.13 | 100 | 100.0 | 1.98 | 0.53 | 0.39 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | +0.0187 | 0.81 | 0.81 | 100 | 100.0 | 1.98 | 0.51 | 0.28 | no verdict: no noise bar |
| sector-neutral | +0.0027 | 0.18 | 0.18 | 100 | 100.0 | 1.98 | 0.53 | 0.06 | no verdict: no noise bar |
| size-neutral | +0.0080 | 0.54 | 0.54 | 100 | 100.0 | 1.98 | 0.49 | 0.19 | no verdict: no noise bar |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Real Estate / REITs: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 14).

Names left out of the sector-neutral figure: 17; of the size-neutral: 0.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0136 | left out | left out | 67 | 22.3 | left out | 0.45 | -0.26 | no verdict |
| split: validation | +0.0334 | left out | left out | 29 | 9.7 | left out | 0.48 | 0.63 | no verdict |
| block: 2016-2018 | +0.0213 | left out | left out | 35 | 11.7 | left out | 0.51 | 0.56 | no verdict |
| block: 2019-2021 | -0.0234 | left out | left out | 34 | 11.3 | left out | 0.41 | -0.34 | no verdict |
| block: 2022-2024 | +0.0040 | left out | left out | 27 | 9.0 | left out | 0.44 | 0.09 | no verdict |
| market: down | -0.0369 | left out | left out | 28 | 9.3 | left out | 0.46 | -0.58 | no verdict |
| market: up | +0.0161 | left out | left out | 68 | 22.7 | left out | 0.46 | 0.35 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | -0.0823 | left out | left out | 96 | 32.0 | left out | 0.32 | -0.97 | no verdict |
| sector: Energy | +0.0720 | left out | left out | 83 | 27.7 | left out | 0.61 | 0.95 | no verdict |
| sector: General | -0.0796 | left out | left out | 72 | 24.0 | left out | 0.40 | -1.02 | no verdict |
| sector: Healthcare Services | -0.0021 | left out | left out | 96 | 32.0 | left out | 0.48 | -0.03 | no verdict |
| sector: Industrials / Materials | +0.0179 | left out | left out | 96 | 32.0 | left out | 0.52 | 0.30 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | -0.0050 | left out | left out | 96 | 32.0 | left out | 0.49 | -0.08 | no verdict |
| sector: Technology / Software | +0.0124 | left out | left out | 96 | 32.0 | left out | 0.49 | 0.16 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0276 | left out | left out | 96 | 32.0 | left out | 0.53 | 0.41 | no verdict |
| sector-neutral | -0.0022 | left out | left out | 96 | 32.0 | left out | 0.48 | -0.05 | no verdict |
| size-neutral | +0.0023 | left out | left out | 96 | 32.0 | left out | 0.48 | 0.05 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Real Estate / REITs: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 14).

Names left out of the sector-neutral figure: 17; of the size-neutral: 0.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0201 | left out | left out | 64 | 10.7 | left out | 0.42 | -0.36 | no verdict |
| split: validation | +0.0155 | left out | left out | 25 | 4.2 | left out | 0.40 | 0.33 | no verdict |
| block: 2016-2018 | +0.0012 | left out | left out | 35 | 5.8 | left out | 0.43 | 0.03 | no verdict |
| block: 2019-2021 | -0.0155 | left out | left out | 31 | 5.2 | left out | 0.45 | -0.20 | no verdict |
| block: 2022-2024 | -0.0200 | left out | left out | 23 | 3.8 | left out | 0.35 | -0.60 | no verdict |
| market: down | -0.0551 | left out | left out | 19 | 3.2 | left out | 0.37 | -0.85 | no verdict |
| market: up | +0.0021 | left out | left out | 70 | 11.7 | left out | 0.43 | 0.04 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | -0.1159 | left out | left out | 89 | 14.8 | left out | 0.30 | -1.25 | no verdict |
| sector: Energy | +0.0886 | left out | left out | 76 | 12.7 | left out | 0.63 | 1.31 | no verdict |
| sector: General | -0.1072 | left out | left out | 65 | 10.8 | left out | 0.32 | -1.37 | no verdict |
| sector: Healthcare Services | -0.0012 | left out | left out | 89 | 14.8 | left out | 0.46 | -0.01 | no verdict |
| sector: Industrials / Materials | +0.0215 | left out | left out | 89 | 14.8 | left out | 0.45 | 0.34 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | -0.0093 | left out | left out | 89 | 14.8 | left out | 0.49 | -0.16 | no verdict |
| sector: Technology / Software | -0.0104 | left out | left out | 89 | 14.8 | left out | 0.48 | -0.13 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0373 | left out | left out | 89 | 14.8 | left out | 0.56 | 0.57 | no verdict |
| sector-neutral | -0.0105 | left out | left out | 89 | 14.8 | left out | 0.47 | -0.22 | no verdict |
| size-neutral | -0.0078 | left out | left out | 89 | 14.8 | left out | 0.44 | -0.16 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Real Estate / REITs: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 14).

Names left out of the sector-neutral figure: 17; of the size-neutral: 0.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0613 | left out | left out | 57 | 4.8 | left out | 0.30 | -1.10 | no verdict |
| split: validation | +0.0046 | left out | left out | 20 | 1.7 | left out | 0.40 | 0.10 | no verdict |
| block: 2016-2018 | -0.0452 | left out | left out | 35 | 2.9 | left out | 0.26 | -1.30 | no verdict |
| block: 2019-2021 | -0.0546 | left out | left out | 24 | 2.0 | left out | 0.42 | -0.67 | no verdict |
| block: 2022-2024 | -0.0281 | left out | left out | 18 | 1.5 | left out | 0.33 | -0.76 | no verdict |
| market: down | -0.0812 | left out | left out | 13 | 1.1 | left out | 0.31 | -1.28 | no verdict |
| market: up | -0.0366 | left out | left out | 64 | 5.3 | left out | 0.33 | -0.71 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | -0.1788 | left out | left out | 77 | 6.4 | left out | 0.27 | -2.00 | no verdict |
| sector: Energy | +0.0727 | left out | left out | 65 | 5.4 | left out | 0.54 | 1.15 | no verdict |
| sector: General | -0.1582 | left out | left out | 53 | 4.4 | left out | 0.25 | -2.02 | no verdict |
| sector: Healthcare Services | -0.0504 | left out | left out | 77 | 6.4 | left out | 0.34 | -0.76 | no verdict |
| sector: Industrials / Materials | +0.0223 | left out | left out | 77 | 6.4 | left out | 0.47 | 0.32 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | -0.0624 | left out | left out | 77 | 6.4 | left out | 0.43 | -0.86 | no verdict |
| sector: Technology / Software | -0.0187 | left out | left out | 77 | 6.4 | left out | 0.42 | -0.28 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0759 | left out | left out | 77 | 6.4 | left out | 0.60 | 1.05 | no verdict |
| sector-neutral | -0.0404 | left out | left out | 77 | 6.4 | left out | 0.39 | -0.84 | no verdict |
| size-neutral | -0.0402 | left out | left out | 77 | 6.4 | left out | 0.32 | -0.85 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Real Estate / REITs: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 14).

Names left out of the sector-neutral figure: 17; of the size-neutral: 0.

## 9. Coverage

All: 37703 of 50953 name-months have a value (74.0%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6327 | 0 | 0.0 |
| Biotech / Pharma | 2683 | 2590 | 96.5 |
| Energy | 2698 | 2434 | 90.2 |
| General | 2309 | 2185 | 94.6 |
| Healthcare Services | 3307 | 2620 | 79.2 |
| Industrials / Materials | 10102 | 9497 | 94.0 |
| Real Estate / REITs | 3074 | 0 | 0.0 |
| Retail / Consumer | 8684 | 7868 | 90.6 |
| Technology / Software | 6925 | 6544 | 94.5 |
| Telecom / Media | 1695 | 1097 | 64.7 |
| Utilities | 3002 | 2851 | 95.0 |

Lowest months: 2016-01-04: 0.0%; 2018-11-01: 65.7%; 2018-02-01: 66.3%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 1 (2016-01).

Names the price door refused: 6 (no price file: 6; any other reason: 0). ACE: no price file. DISCK: no price file. FOX: no price file. GOOG: no price file. NWS: no price file. UA: no price file.

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.149% a hold; CMA +0.133; HML +0.263; Mkt-RF +0.145; Mom -0.163; RMW +0.042; SMB +0.139. R squared 0.719, 100 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

