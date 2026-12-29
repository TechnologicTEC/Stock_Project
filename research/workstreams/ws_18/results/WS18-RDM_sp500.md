# WS18-RDM on sp500

Workstream ws-18. Inputs: research_and_development, market_caps, sic_codes. Lag rule: filed figures by the day each became public, and the market cap and SIC code of the as-of day, the prior month's last trading day; no period ended over 200 days before it. Expected sign: 1. Reference: Chan, Lakonishok and Sougiannis (2001), Journal of Finance 56(6).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit 671aa0994c07bc3d0e9c58b27ac5c00f168fc71b, the working copy clean (checked before the run); engine tree 403f7325f99b, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp500.parquet, SHA-256 ce1b48fe9a4d7c7bc93e998e4996bdfa8938cb9227f1fa1b97a30e949a549e49; the run is on 50953 member months in 101 months.
The lab's table sic_codes was handed to the feature: universe_sp500.parquet, SHA-256 7c14a143569fce316b1cfe377898f90b785df8072ab1958471846e4b72bb0652. A known limit: the SIC code is today's, applied to the past (registry WS00-L1): no free dated source of codes was found, so how many names changed industry in the window is not known.
The lab's table filed_figures was handed to the feature: filed_figures_sp500.parquet, SHA-256 5c3629cb977b4cab6318ce9aeaeb88ebded3e3bb77c3c42cceb1a70c513961ff. A known limit: the score's four controls still skip the fourth quarter on about 84% of name-dates, and these figures do not. So a value or quality entry can look new only because it repairs that flaw, and its findings report says so beside the incremental row.
The lab's table filed_for was handed to the feature: filed_for_sp500.parquet, SHA-256 e87b3578edbbca731f42a70ef87319b59bd28579b109f261973a96fce635d68f. A known limit: a name with no company number that month has no row, and nor has one ruled blank there because the lab's lists gave it another company (JCI, CB, KNX and AVGO: filed_for_rulings.csv).
The lab's table market_caps was handed to the feature: universe_sp500.parquet, SHA-256 7c14a143569fce316b1cfe377898f90b785df8072ab1958471846e4b72bb0652. A known limit: it needs a close on the day, so January 2016, scored before the first bar, has none. Its share count is the newer of two filed ones, at most 200 days old; for names with more than one class of share it is a quarter's average, at most 280 days old. It is blank while a new count waits for a second filing, and on a count from before a deal completed within 24 months of an S-4. JCI's is blank through 31 Oct 2016. In 81 member months it goes by a ruling (market_cap_count_rulings.csv): the balance sheet's count for CPAY, GXO, JBHT, PCG, GNW and DLTR, and none for RGA, PR and AA. Known and left: GRMN's count is 4% to 10% too large to January 2020, CZR's is older than a sale of shares on 30 Oct 2020, and GME's and RGEN's of autumn 2026 are not settled.

## Registered, and the verdict at the registered tier

Registry entry WS18-RDM (ws_18.yaml, at commit 671aa09): tier A, predicted sign +1, noise seed 18000002.

**The verdict at the registered tier (Tier A, both bars at 5%): NOT SHOWN.** The headline rank IC at 21 trading days, on every month, held to both bars at 5%: t 2.19; Student's bar 1.98; noise bar 2.40, from 4000 sticky noise features.

The headline is judged in the S&P 500 (PROGRAM.md Section 6.4): this is the figure the tier's bar is asked of. Promotion is that section's: this verdict is one of the things it asks.

The FDR step's input (no verdict is taken from it): p = 0.0738, the larger of the Student's p (0.0309) and the share of the 20000 noise features at or beyond its |t| (0.0738). PROGRAM.md Section 6.4.

Run 1 of WS18-RDM in the sp500.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0329 | 2.19 | 2.19 | 100 | 100.0 | 1.98 | 2.40 | 0.60 | 0.76 | no |
| 63 trading days | +0.0526 | left out | left out | 96 | 32.0 | left out | left out | 0.61 | 1.29 | no verdict |
| 126 trading days | +0.0617 | left out | left out | 89 | 14.8 | left out | left out | 0.65 | 1.56 | no verdict |
| 252 trading days | +0.0855 | left out | left out | 77 | 6.4 | left out | left out | 0.69 | 2.15 | no verdict |

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0306 at 21 trading days, t 2.05, 100 dates. The price-only door refused 6 name(s): ACE: no price file; DISCK: no price file; FOX: no price file; GOOG: no price file; NWS: no price file; UA: no price file.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 18000002. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 2.19 | 1.98 | 2.40 (2.34 to 2.45) | 7.52% | 10.65% | 4000 | no |
| 21 | by split: discovery | 2.10 | 2.00 | 2.40 (2.33 to 2.47) | 9.18% | 11.18% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 0.73 | 2.04 | 2.16 (2.10 to 2.23) | 51.68% | 6.45% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 1.32 | 1.98 | 2.37 (2.32 to 2.45) | 28.30% | 10.53% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (31 dates) | 2.28 | 2.04 | 2.39 (2.33 to 2.45) | 6.28% | 9.28% | 4000 | no |
| 126 | the fixed offset (14 dates) | 2.18 | 2.16 | 2.29 (2.23 to 2.35) | 6.17% | 6.28% | 4000 | no |

The noise features' t values are in research/workstreams/ws_18/results/WS18-RDM_sp500_noise1.json: every noise bar here can be made from them again.

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 2.19 | 2.87 | 3.37 (3.30 to 3.43) | 7.38% | 1.83% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-04 | 31 | +0.0569 | 2.28 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | +0.0519 | 1.87 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | +0.0492 | 2.17 | - | no verdict |
| 126 | 0 (fixed) | 2016-07 | 14 | +0.0743 | 2.18 | 2.16 | no |
| 126 | 1 | 2016-02 | 15 | +0.0462 | 1.48 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | +0.0427 | 1.22 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | +0.0730 | 2.02 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | +0.0633 | 1.56 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | +0.0723 | 1.80 | - | no verdict |
| 252 | 0 (fixed) | 2017-01 | 6 | +0.0439 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | +0.0910 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | +0.1067 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | +0.1178 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | +0.0955 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | +0.1009 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | +0.1339 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | +0.0571 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | +0.0746 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | +0.0822 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | +0.0620 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | +0.0459 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.43 | -0.11 | -0.01 | +0.13 | +0.40 | +0.83 | rising |
| 63 | -1.38 | -0.27 | +0.16 | +0.36 | +1.09 | +2.47 | rising |
| 126 | -2.51 | -0.44 | +0.45 | +0.18 | +2.25 | +4.76 | no |
| 252 | -5.91 | -0.66 | +0.70 | +1.49 | +4.23 | +10.14 | rising |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 100 (the top fifth's edge: 0); at 63 trading days 0 of 96 (the top fifth's edge: 0); at 126 trading days 0 of 89 (the top fifth's edge: 0); at 252 trading days 0 of 77 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.40 | +0.46 | 100 | 100 |
| 63 | +1.09 | +1.26 | 96 | 96 |
| 126 | +2.25 | +2.89 | 89 | 89 |
| 252 | +4.23 | +5.92 | 77 | 77 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0329 |
| 63 | +0.0526 |
| 126 | +0.0617 |
| 252 | +0.0855 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.084. Cost drag at 10 basis points a side: 0.20% a year.

Months in which equal values cross the edge of the top fifth: 0 of 100.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0190 (t 1.32, Newey-West t 1.32, bar 1.98, 99 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.37, is shown beside it: no verdict is taken from it.
Measured on 99 months and 11535 name-months (117 names a month on average); the headline on 100 months and 15372 name-months (154 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0459 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 10995 name-months (116 names a month on average); the headline on 96 months and 14692 name-months (153 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0557 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 10061 name-months (114 names a month on average); the headline on 89 months and 13518 name-months (152 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0783 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 8567 name-months (113 names a month on average); the headline on 77 months and 11605 name-months (151 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0397 | 2.10 | 2.10 | 69 | 69.0 | 2.00 | 0.61 | 0.88 | the predicted sign: yes |
| split: validation | +0.0179 | 0.73 | 0.73 | 31 | 31.0 | 2.04 | 0.58 | 0.45 | the predicted sign: yes |
| block: 2016-2018 | +0.0527 | 2.20 | 2.20 | 35 | 35.0 | 2.03 | 0.69 | 1.29 | no verdict: no noise bar |
| block: 2019-2021 | +0.0306 | 1.09 | 1.09 | 36 | 36.0 | 2.03 | 0.56 | 0.63 | no verdict: no noise bar |
| block: 2022-2024 | +0.0119 | 0.47 | 0.47 | 29 | 29.0 | 2.05 | 0.55 | 0.30 | no verdict: no noise bar |
| market: down | -0.0211 | -0.88 | -0.88 | 35 | 35.0 | 2.03 | 0.57 | -0.51 | no verdict: no noise bar |
| market: up | +0.0620 | 3.40 | 3.40 | 65 | 65.0 | 2.00 | 0.62 | 1.46 | no verdict: no noise bar |
| sector: Banks / Financials | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Biotech / Pharma | -0.0441 | -1.37 | -1.37 | 100 | 100.0 | 1.98 | 0.45 | -0.48 | no verdict: no noise bar |
| sector: Energy | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: General | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Healthcare Services | +0.0162 | 0.21 | 0.21 | 5 | 5.0 | 2.78 | 0.40 | 0.32 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0216 | 1.03 | 1.03 | 100 | 100.0 | 1.98 | 0.51 | 0.36 | no verdict: no noise bar |
| sector: Real Estate / REITs | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Retail / Consumer | -0.0016 | -0.03 | -0.03 | 37 | 37.0 | 2.03 | 0.57 | -0.02 | no verdict: no noise bar |
| sector: Technology / Software | +0.0408 | 1.76 | 1.76 | 100 | 100.0 | 1.98 | 0.57 | 0.61 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector-neutral | +0.0127 | 0.84 | 0.84 | 100 | 100.0 | 1.98 | 0.52 | 0.29 | no verdict: no noise bar |
| size-neutral | +0.0281 | 1.86 | 1.86 | 100 | 100.0 | 1.98 | 0.55 | 0.64 | no verdict: no noise bar |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Energy: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 10). sector: General: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 9). sector: Real Estate / REITs: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 1). sector: Utilities: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 2).

Names left out of the sector-neutral figure: 485; of the size-neutral: 0.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0643 | left out | left out | 67 | 22.3 | left out | 0.63 | 1.44 | no verdict |
| split: validation | +0.0256 | left out | left out | 29 | 9.7 | left out | 0.59 | 0.85 | no verdict |
| block: 2016-2018 | +0.0747 | left out | left out | 35 | 11.7 | left out | 0.60 | 1.80 | no verdict |
| block: 2019-2021 | +0.0637 | left out | left out | 34 | 11.3 | left out | 0.68 | 1.31 | no verdict |
| block: 2022-2024 | +0.0099 | left out | left out | 27 | 9.0 | left out | 0.56 | 0.39 | no verdict |
| market: down | +0.0019 | left out | left out | 28 | 9.3 | left out | 0.50 | 0.05 | no verdict |
| market: up | +0.0735 | left out | left out | 68 | 22.7 | left out | 0.66 | 1.77 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | -0.0685 | left out | left out | 96 | 32.0 | left out | 0.36 | -0.75 | no verdict |
| sector: Energy | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | -0.0394 | left out | left out | 4 | 1.3 | left out | 0.50 | -0.61 | no verdict |
| sector: Industrials / Materials | +0.0545 | left out | left out | 96 | 32.0 | left out | 0.53 | 0.83 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0205 | left out | left out | 35 | 11.7 | left out | 0.49 | 0.36 | no verdict |
| sector: Technology / Software | +0.0367 | left out | left out | 96 | 32.0 | left out | 0.54 | 0.48 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0190 | left out | left out | 96 | 32.0 | left out | 0.52 | 0.43 | no verdict |
| size-neutral | +0.0490 | left out | left out | 96 | 32.0 | left out | 0.58 | 1.14 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Energy: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 10). sector: General: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 9). sector: Real Estate / REITs: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 1). sector: Utilities: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 2).

Names left out of the sector-neutral figure: 473; of the size-neutral: 0.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0776 | left out | left out | 64 | 10.7 | left out | 0.64 | 1.82 | no verdict |
| split: validation | +0.0211 | left out | left out | 25 | 4.2 | left out | 0.68 | 0.76 | no verdict |
| block: 2016-2018 | +0.0767 | left out | left out | 35 | 5.8 | left out | 0.66 | 1.72 | no verdict |
| block: 2019-2021 | +0.0894 | left out | left out | 31 | 5.2 | left out | 0.65 | 2.15 | no verdict |
| block: 2022-2024 | +0.0016 | left out | left out | 23 | 3.8 | left out | 0.65 | 0.08 | no verdict |
| market: down | +0.0120 | left out | left out | 19 | 3.2 | left out | 0.58 | 0.44 | no verdict |
| market: up | +0.0752 | left out | left out | 70 | 11.7 | left out | 0.67 | 1.81 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | -0.0971 | left out | left out | 89 | 14.8 | left out | 0.36 | -1.01 | no verdict |
| sector: Energy | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | +0.0011 | left out | left out | 3 | 1.0 | left out | 0.67 | 0.02 | no verdict |
| sector: Industrials / Materials | +0.0656 | left out | left out | 89 | 14.8 | left out | 0.54 | 1.00 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | -0.0703 | left out | left out | 32 | 5.3 | left out | 0.34 | -0.86 | no verdict |
| sector: Technology / Software | +0.0366 | left out | left out | 89 | 14.8 | left out | 0.49 | 0.44 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0088 | left out | left out | 89 | 14.8 | left out | 0.43 | 0.20 | no verdict |
| size-neutral | +0.0614 | left out | left out | 89 | 14.8 | left out | 0.64 | 1.48 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Energy: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 10). sector: General: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 7). sector: Real Estate / REITs: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 1). sector: Utilities: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 2).

Names left out of the sector-neutral figure: 447; of the size-neutral: 0.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0900 | left out | left out | 57 | 4.8 | left out | 0.65 | 2.05 | no verdict |
| split: validation | +0.0726 | left out | left out | 20 | 1.7 | left out | 0.80 | 2.94 | no verdict |
| block: 2016-2018 | +0.0945 | left out | left out | 35 | 2.9 | left out | 0.63 | 1.98 | no verdict |
| block: 2019-2021 | +0.0905 | left out | left out | 24 | 2.0 | left out | 0.71 | 2.44 | no verdict |
| block: 2022-2024 | +0.0612 | left out | left out | 18 | 1.5 | left out | 0.78 | 2.59 | no verdict |
| market: down | +0.0108 | left out | left out | 13 | 1.1 | left out | 0.46 | 0.35 | no verdict |
| market: up | +0.1006 | left out | left out | 64 | 5.3 | left out | 0.73 | 2.51 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | -0.1280 | left out | left out | 77 | 6.4 | left out | 0.25 | -1.36 | no verdict |
| sector: Energy | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | -0.0188 | left out | left out | 2 | 1.0 | left out | 0.50 | -0.88 | no verdict |
| sector: Industrials / Materials | +0.0915 | left out | left out | 77 | 6.4 | left out | 0.56 | 1.26 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | -0.1138 | left out | left out | 28 | 2.3 | left out | 0.29 | -1.44 | no verdict |
| sector: Technology / Software | +0.0457 | left out | left out | 77 | 6.4 | left out | 0.52 | 0.69 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0073 | left out | left out | 77 | 6.4 | left out | 0.48 | 0.17 | no verdict |
| size-neutral | +0.0798 | left out | left out | 77 | 6.4 | left out | 0.66 | 1.87 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Energy: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 10). sector: General: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 7). sector: Real Estate / REITs: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 1). sector: Utilities: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 2).

Names left out of the sector-neutral figure: 392; of the size-neutral: 0.

## 9. Coverage

All: 15375 of 50953 name-months have a value (30.2%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6327 | 0 | 0.0 |
| Biotech / Pharma | 2683 | 2386 | 88.9 |
| Energy | 2698 | 439 | 16.3 |
| General | 2309 | 466 | 20.2 |
| Healthcare Services | 3307 | 1621 | 49.0 |
| Industrials / Materials | 10102 | 3729 | 36.9 |
| Real Estate / REITs | 3074 | 0 | 0.0 |
| Retail / Consumer | 8684 | 1447 | 16.7 |
| Technology / Software | 6925 | 5086 | 73.4 |
| Telecom / Media | 1695 | 91 | 5.4 |
| Utilities | 3002 | 93 | 3.1 |

Lowest months: 2016-01-04: 0.0%; 2016-08-01: 22.2%; 2017-08-01: 22.6%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 1 (2016-01).

Names the price door refused: 6 (no price file: 6; any other reason: 0). ACE: no price file. DISCK: no price file. FOX: no price file. GOOG: no price file. NWS: no price file. UA: no price file.

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.369% a hold; CMA +0.201; HML -0.024; Mkt-RF +0.015; Mom -0.153; RMW -0.006; SMB +0.072. R squared 0.191, 100 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

