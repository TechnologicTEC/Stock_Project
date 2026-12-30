# WS18-RDM on sp400

Workstream ws-18. Inputs: research_and_development, market_caps, sic_codes. Lag rule: filed figures by the day each became public, and the market cap and SIC code of the as-of day, the prior month's last trading day; no period ended over 200 days before it. Expected sign: 1. Reference: Chan, Lakonishok and Sougiannis (2001), Journal of Finance 56(6).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit 87ba7b7c86113bc3a4e7c7b1736c0396f854c281, the working copy clean (checked before the run); engine tree 403f7325f99b, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp400.parquet, SHA-256 1f62bbc887dbadd11e951d5b0f9fb68ad55b3369c8eeb78a1796f3994ac319b2; the run is on 40400 member months in 101 months.
The lab's table sic_codes was handed to the feature: universe_sp400.parquet, SHA-256 e385cdf0d0a5b8c0344dda41c816129fcdf7180d7ec05f843dfe2247aa63ea17. A known limit: the SIC code is today's, applied to the past (registry WS00-L1): no free dated source of codes was found, so how many names changed industry in the window is not known.
The lab's table filed_figures was handed to the feature: filed_figures_sp400.parquet, SHA-256 0c6cffe53e74e2d0d07bc436d273c1cd47be4b5294bb3ef89868c3ced5c27e7a. A known limit: the score's four controls still skip the fourth quarter on about 84% of name-dates, and these figures do not. So a value or quality entry can look new only because it repairs that flaw, and its findings report says so beside the incremental row.
The lab's table filed_for was handed to the feature: filed_for_sp400.parquet, SHA-256 ad1c1de4d881c8096330808431cb100f857b48347768566489561b0fad1993ea. A known limit: a name with no company number that month has no row, and nor has one ruled blank there because the lab's lists gave it another company (JCI, CB, KNX and AVGO: filed_for_rulings.csv).
The lab's table market_caps was handed to the feature: universe_sp400.parquet, SHA-256 e385cdf0d0a5b8c0344dda41c816129fcdf7180d7ec05f843dfe2247aa63ea17. A known limit: it needs a close on the day, so January 2016, scored before the first bar, has none. Its share count is the newer of two filed ones, at most 200 days old; for names with more than one class of share it is a quarter's average, at most 280 days old. It is blank while a new count waits for a second filing, and on a count from before a deal completed within 24 months of an S-4. JCI's is blank through 31 Oct 2016. In 81 member months it goes by a ruling (market_cap_count_rulings.csv): the balance sheet's count for CPAY, GXO, JBHT, PCG, GNW and DLTR, and none for RGA, PR and AA. Known and left: GRMN's count is 4% to 10% too large to January 2020, CZR's is older than a sale of shares on 30 Oct 2020, and GME's and RGEN's of autumn 2026 are not settled.

## Registered, and the S&P 400's clause

Registry entry WS18-RDM (ws_18.yaml, at commit 87ba7b7): tier A, predicted sign +1, noise seed 18000002.

**The S&P 400's clause (PROGRAM.md Section 6.4). On the predicted side: YES.** The headline mean rank IC at 21 trading days in this index is +0.0042; the feature's predicted sign is +1. For promotion PROGRAM.md Section 6.4 asks of the S&P 400 that the feature does not reverse: its headline mean IC is on the predicted side, judged by its sign; its bars are shown, and no verdict for promotion is taken from them.

The verdict at the registered tier is the S&P 500's alone: it is in the S&P 500's report, and none is given here. Promotion is that section's.

The FDR step's input is not given here: the FDR step's test is the entry's S&P 500 headline (PROGRAM.md Section 6.4): its input is in the S&P 500's report.

Run 1 of WS18-RDM in the sp400.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0042 | 0.28 | 0.28 | 100 | 100.0 | 1.98 | 1.96 | 0.49 | 0.10 | no verdict |
| 63 trading days | +0.0086 | left out | left out | 96 | 32.0 | left out | left out | 0.49 | 0.19 | a verdict, below |
| 126 trading days | +0.0088 | left out | left out | 89 | 14.8 | left out | left out | 0.48 | 0.22 | a verdict, below |
| 252 trading days | +0.0020 | left out | left out | 77 | 6.4 | left out | left out | 0.48 | 0.06 | no verdict |

In the S&P 400's report this table gives no verdict at 21 trading days: the verdict at the registered tier is the S&P 500's alone (PROGRAM.md Section 6.4), and the S&P 400's clause is above. 63 and 126 trading days have a verdict, by both bars on the fixed offset: it is in the table "Both bars", below, and is not part of a tier's rule.

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0058 at 21 trading days, t 0.38, 100 dates.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 18000002. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.28 | 1.98 | 1.96 (1.92 to 2.02) | 77.42% | 4.78% | 4000 | no |
| 21 | by split: discovery | 0.06 | 2.00 | 2.01 (1.94 to 2.07) | 95.88% | 5.25% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 0.44 | 2.04 | 2.08 (2.03 to 2.13) | 68.33% | 5.53% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | -0.02 | 1.98 | 2.04 (1.96 to 2.10) | 98.22% | 5.47% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (31 dates) | 0.29 | 2.04 | 2.12 (2.06 to 2.19) | 78.10% | 5.83% | 4000 | no |
| 126 | the fixed offset (14 dates) | 0.56 | 2.16 | 2.23 (2.16 to 2.29) | 59.70% | 5.60% | 4000 | no |

The noise features' t values are in research/workstreams/ws_18/results/WS18-RDM_sp400_noise1.json: every noise bar here can be made from them again.

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.28 | 2.87 | 2.76 (2.71 to 2.84) | 77.61% | 0.36% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-04 | 31 | +0.0081 | 0.29 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | +0.0149 | 0.52 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | +0.0026 | 0.09 | - | no verdict |
| 126 | 0 (fixed) | 2016-07 | 14 | +0.0206 | 0.56 | 2.16 | no |
| 126 | 1 | 2016-02 | 15 | -0.0152 | -0.45 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | -0.0168 | -0.50 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | +0.0011 | 0.03 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | +0.0192 | 0.50 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | +0.0464 | 1.20 | - | no verdict |
| 252 | 0 (fixed) | 2017-01 | 6 | +0.0011 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | +0.0072 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | -0.0249 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | +0.0002 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | -0.0113 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | -0.0081 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | +0.0417 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | -0.0293 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | +0.0037 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | +0.0299 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | +0.0137 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | +0.0083 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.26 | -0.07 | +0.06 | -0.00 | +0.26 | +0.52 | no |
| 63 | -0.90 | -0.14 | +0.44 | -0.07 | +0.65 | +1.54 | no |
| 126 | -1.23 | -0.48 | +0.57 | -0.44 | +1.53 | +2.76 | no |
| 252 | -2.02 | +0.70 | +0.48 | -3.15 | +3.95 | +5.97 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 100 (the top fifth's edge: 0); at 63 trading days 0 of 96 (the top fifth's edge: 0); at 126 trading days 0 of 89 (the top fifth's edge: 0); at 252 trading days 0 of 77 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.26 | +0.21 | 100 | 100 |
| 63 | +0.65 | +0.59 | 96 | 96 |
| 126 | +1.53 | +1.77 | 89 | 89 |
| 252 | +3.95 | +4.60 | 77 | 77 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0042 |
| 63 | +0.0086 |
| 126 | +0.0088 |
| 252 | +0.0020 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.097. Cost drag at 20 basis points a side: 0.46% a year (at 10 basis points a side: 0.23% a year).

Months in which equal values cross the edge of the top fifth: 0 of 100.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0003 (t -0.02, Newey-West t -0.02, bar 1.98, 99 dates). In the predicted direction: no (the feature's predicted sign: positive). Its own noise bar, 2.04, is shown beside it: no verdict is taken from it.
Measured on 99 months and 8779 name-months (89 names a month on average); the headline on 100 months and 10571 name-months (106 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0011 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 8394 name-months (88 names a month on average); the headline on 96 months and 10119 name-months (105 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0133 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 7730 name-months (88 names a month on average); the headline on 89 months and 9348 name-months (105 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0354 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 6585 name-months (87 names a month on average); the headline on 77 months and 8037 name-months (104 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0010 | 0.06 | 0.06 | 69 | 69.0 | 2.00 | 0.52 | 0.02 | the predicted sign: yes |
| split: validation | +0.0114 | 0.44 | 0.44 | 31 | 31.0 | 2.04 | 0.42 | 0.27 | the predicted sign: yes |
| block: 2016-2018 | +0.0151 | 0.60 | 0.60 | 35 | 35.0 | 2.03 | 0.51 | 0.35 | no verdict: no noise bar |
| block: 2019-2021 | -0.0053 | -0.20 | -0.20 | 36 | 36.0 | 2.03 | 0.56 | -0.12 | no verdict: no noise bar |
| block: 2022-2024 | +0.0029 | 0.11 | 0.11 | 29 | 29.0 | 2.05 | 0.38 | 0.07 | no verdict: no noise bar |
| market: down | -0.0222 | -0.79 | -0.79 | 41 | 41.0 | 2.02 | 0.39 | -0.43 | no verdict: no noise bar |
| market: up | +0.0226 | 1.41 | 1.41 | 59 | 59.0 | 2.00 | 0.56 | 0.63 | no verdict: no noise bar |
| sector: Banks / Financials | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Biotech / Pharma | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Energy | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: General | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Healthcare Services | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0066 | 0.30 | 0.30 | 100 | 100.0 | 1.98 | 0.55 | 0.11 | no verdict: no noise bar |
| sector: Real Estate / REITs | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Retail / Consumer | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Technology / Software | -0.0090 | -0.43 | -0.43 | 100 | 100.0 | 1.98 | 0.50 | -0.15 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector-neutral | +0.0012 | 0.07 | 0.07 | 100 | 100.0 | 1.98 | 0.50 | 0.03 | no verdict: no noise bar |
| size-neutral | +0.0069 | 0.52 | 0.52 | 100 | 100.0 | 1.98 | 0.54 | 0.18 | no verdict: no noise bar |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 3). sector: Biotech / Pharma: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 14). sector: Energy: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 2). sector: General: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 3). sector: Healthcare Services: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 15). sector: Real Estate / REITs: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Retail / Consumer: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 14). sector: Telecom / Media: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 5). sector: Utilities: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 1).

Names left out of the sector-neutral figure: 728; of the size-neutral: 0.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0140 | left out | left out | 67 | 22.3 | left out | 0.52 | 0.31 | no verdict |
| split: validation | -0.0041 | left out | left out | 29 | 9.7 | left out | 0.41 | -0.09 | no verdict |
| block: 2016-2018 | +0.0306 | left out | left out | 35 | 11.7 | left out | 0.57 | 0.67 | no verdict |
| block: 2019-2021 | +0.0178 | left out | left out | 34 | 11.3 | left out | 0.50 | 0.35 | no verdict |
| block: 2022-2024 | -0.0315 | left out | left out | 27 | 9.0 | left out | 0.37 | -0.90 | no verdict |
| market: down | -0.0089 | left out | left out | 34 | 11.3 | left out | 0.41 | -0.21 | no verdict |
| market: up | +0.0182 | left out | left out | 62 | 20.7 | left out | 0.53 | 0.39 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Industrials / Materials | +0.0446 | left out | left out | 96 | 32.0 | left out | 0.54 | 0.72 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Technology / Software | -0.0268 | left out | left out | 96 | 32.0 | left out | 0.44 | -0.43 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0019 | left out | left out | 96 | 32.0 | left out | 0.44 | 0.04 | no verdict |
| size-neutral | +0.0190 | left out | left out | 96 | 32.0 | left out | 0.51 | 0.51 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 3). sector: Biotech / Pharma: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 13). sector: Energy: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 2). sector: General: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 3). sector: Healthcare Services: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 15). sector: Real Estate / REITs: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Retail / Consumer: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 14). sector: Telecom / Media: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 5). sector: Utilities: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 1).

Names left out of the sector-neutral figure: 697; of the size-neutral: 0.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0282 | left out | left out | 64 | 10.7 | left out | 0.53 | 0.72 | no verdict |
| split: validation | -0.0408 | left out | left out | 25 | 4.2 | left out | 0.36 | -0.99 | no verdict |
| block: 2016-2018 | +0.0421 | left out | left out | 35 | 5.8 | left out | 0.60 | 1.19 | no verdict |
| block: 2019-2021 | +0.0275 | left out | left out | 31 | 5.2 | left out | 0.48 | 0.60 | no verdict |
| block: 2022-2024 | -0.0672 | left out | left out | 23 | 3.8 | left out | 0.30 | -2.03 | no verdict |
| market: down | +0.0012 | left out | left out | 25 | 4.2 | left out | 0.40 | 0.03 | no verdict |
| market: up | +0.0118 | left out | left out | 64 | 10.7 | left out | 0.52 | 0.28 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Industrials / Materials | +0.0817 | left out | left out | 89 | 14.8 | left out | 0.65 | 1.31 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Technology / Software | -0.0508 | left out | left out | 89 | 14.8 | left out | 0.43 | -0.82 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0050 | left out | left out | 89 | 14.8 | left out | 0.45 | 0.10 | no verdict |
| size-neutral | +0.0263 | left out | left out | 89 | 14.8 | left out | 0.63 | 0.77 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 3). sector: Biotech / Pharma: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 13). sector: Energy: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 2). sector: General: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 3). sector: Healthcare Services: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 15). sector: Real Estate / REITs: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Retail / Consumer: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 14). sector: Telecom / Media: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 5). sector: Utilities: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 1).

Names left out of the sector-neutral figure: 637; of the size-neutral: 0.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0208 | left out | left out | 57 | 4.8 | left out | 0.51 | 0.64 | no verdict |
| split: validation | -0.0514 | left out | left out | 20 | 1.7 | left out | 0.40 | -2.17 | no verdict |
| block: 2016-2018 | +0.0202 | left out | left out | 35 | 2.9 | left out | 0.51 | 0.66 | no verdict |
| block: 2019-2021 | +0.0226 | left out | left out | 24 | 2.0 | left out | 0.54 | 0.66 | no verdict |
| block: 2022-2024 | -0.0607 | left out | left out | 18 | 1.5 | left out | 0.33 | -2.60 | no verdict |
| market: down | -0.0431 | left out | left out | 18 | 1.5 | left out | 0.28 | -1.75 | no verdict |
| market: up | +0.0158 | left out | left out | 59 | 4.9 | left out | 0.54 | 0.49 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Industrials / Materials | +0.1200 | left out | left out | 77 | 6.4 | left out | 0.77 | 2.09 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Technology / Software | -0.0513 | left out | left out | 77 | 6.4 | left out | 0.39 | -1.16 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | -0.0055 | left out | left out | 77 | 6.4 | left out | 0.44 | -0.14 | no verdict |
| size-neutral | +0.0476 | left out | left out | 77 | 6.4 | left out | 0.70 | 1.85 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 3). sector: Biotech / Pharma: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 12). sector: Energy: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 2). sector: General: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 3). sector: Healthcare Services: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 14). sector: Real Estate / REITs: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Retail / Consumer: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 14). sector: Telecom / Media: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 5). sector: Utilities: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 1).

Names left out of the sector-neutral figure: 542; of the size-neutral: 0.

## 9. Coverage

All: 10572 of 40400 name-months have a value (26.2%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6002 | 167 | 2.8 |
| Biotech / Pharma | 1318 | 866 | 65.7 |
| Energy | 1798 | 67 | 3.7 |
| General | 1883 | 192 | 10.2 |
| Healthcare Services | 2288 | 1196 | 52.3 |
| Industrials / Materials | 9806 | 3548 | 36.2 |
| Real Estate / REITs | 3693 | 0 | 0.0 |
| Retail / Consumer | 6012 | 766 | 12.7 |
| Technology / Software | 4630 | 3463 | 74.8 |
| Telecom / Media | 1093 | 285 | 26.1 |
| Utilities | 1675 | 22 | 1.3 |

Lowest months: 2016-01-04: 0.0%; 2016-11-01: 20.8%; 2016-08-01: 21.2%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 1 (2016-01).

Names the price door refused: 0 (no price file: 0; any other reason: 0).

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.288% a hold; CMA -0.038; HML +0.073; Mkt-RF -0.004; Mom -0.107; RMW -0.083; SMB +0.038. R squared 0.081, 100 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

