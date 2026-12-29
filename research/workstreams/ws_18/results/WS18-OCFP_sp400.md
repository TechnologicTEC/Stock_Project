# WS18-OCFP on sp400

Workstream ws-18. Inputs: operating_cash_flow, market_caps, sic_codes. Lag rule: filed figures by the day each became public, and the market cap and SIC code of the as-of day, the prior month's last trading day; no period ended over 200 days before it. Expected sign: 1. Reference: Desai, Rajgopal and Venkatachalam (2004), The Accounting Review 79(2).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit b954a8d4c8db603095e4e93ac8d9e86cb7dc8fe3, the working copy clean (checked before the run); engine tree 403f7325f99b, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp400.parquet, SHA-256 1f62bbc887dbadd11e951d5b0f9fb68ad55b3369c8eeb78a1796f3994ac319b2; the run is on 40400 member months in 101 months.
The lab's table sic_codes was handed to the feature: universe_sp400.parquet, SHA-256 e385cdf0d0a5b8c0344dda41c816129fcdf7180d7ec05f843dfe2247aa63ea17. A known limit: the SIC code is today's, applied to the past (registry WS00-L1): no free dated source of codes was found, so how many names changed industry in the window is not known.
The lab's table filed_figures was handed to the feature: filed_figures_sp400.parquet, SHA-256 0c6cffe53e74e2d0d07bc436d273c1cd47be4b5294bb3ef89868c3ced5c27e7a. A known limit: the score's four controls still skip the fourth quarter on about 84% of name-dates, and these figures do not. So a value or quality entry can look new only because it repairs that flaw, and its findings report says so beside the incremental row.
The lab's table filed_for was handed to the feature: filed_for_sp400.parquet, SHA-256 ad1c1de4d881c8096330808431cb100f857b48347768566489561b0fad1993ea. A known limit: a name with no company number that month has no row, and nor has one ruled blank there because the lab's lists gave it another company (JCI, CB, KNX and AVGO: filed_for_rulings.csv).
The lab's table market_caps was handed to the feature: universe_sp400.parquet, SHA-256 e385cdf0d0a5b8c0344dda41c816129fcdf7180d7ec05f843dfe2247aa63ea17. A known limit: it needs a close on the day, so January 2016, scored before the first bar, has none. Its share count is the newer of two filed ones, at most 200 days old; for names with more than one class of share it is a quarter's average, at most 280 days old. It is blank while a new count waits for a second filing, and on a count from before a deal completed within 24 months of an S-4. JCI's is blank through 31 Oct 2016. In 81 member months it goes by a ruling (market_cap_count_rulings.csv): the balance sheet's count for CPAY, GXO, JBHT, PCG, GNW and DLTR, and none for RGA, PR and AA. Known and left: GRMN's count is 4% to 10% too large to January 2020, CZR's is older than a sale of shares on 30 Oct 2020, and GME's and RGEN's of autumn 2026 are not settled.

## Registered, and the S&P 400's clause

Registry entry WS18-OCFP (ws_18.yaml, at commit b954a8d): tier A, predicted sign +1, noise seed 18000003.

**The S&P 400's clause (PROGRAM.md Section 6.4). On the predicted side: YES.** The headline mean rank IC at 21 trading days in this index is +0.0036; the feature's predicted sign is +1. For promotion PROGRAM.md Section 6.4 asks of the S&P 400 that the feature does not reverse: its headline mean IC is on the predicted side, judged by its sign; its bars are shown, and no verdict for promotion is taken from them.

The verdict at the registered tier is the S&P 500's alone: it is in the S&P 500's report, and none is given here. Promotion is that section's.

The FDR step's input is not given here: the FDR step's test is the entry's S&P 500 headline (PROGRAM.md Section 6.4): its input is in the S&P 500's report.

Run 1 of WS18-OCFP in the sp400.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0036 | 0.21 | 0.21 | 100 | 100.0 | 1.98 | 2.07 | 0.49 | 0.07 | no verdict |
| 63 trading days | -0.0091 | left out | left out | 96 | 32.0 | left out | left out | 0.47 | -0.18 | a verdict, below |
| 126 trading days | -0.0253 | left out | left out | 89 | 14.8 | left out | left out | 0.44 | -0.46 | a verdict, below |
| 252 trading days | -0.0622 | left out | left out | 77 | 6.4 | left out | left out | 0.36 | -1.07 | no verdict |

In the S&P 400's report this table gives no verdict at 21 trading days: the verdict at the registered tier is the S&P 500's alone (PROGRAM.md Section 6.4), and the S&P 400's clause is above. 63 and 126 trading days have a verdict, by both bars on the fixed offset: it is in the table "Both bars", below, and is not part of a tier's rule.

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC -0.0004 at 21 trading days, t -0.03, 100 dates.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 18000003. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.21 | 1.98 | 2.07 (2.02 to 2.11) | 82.97% | 6.20% | 4000 | no |
| 21 | by split: discovery | -0.81 | 2.00 | 2.06 (2.00 to 2.14) | 43.03% | 5.73% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 1.98 | 2.04 | 2.29 (2.22 to 2.36) | 8.60% | 7.83% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | -0.81 | 1.98 | 2.13 (2.07 to 2.20) | 45.73% | 6.83% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (31 dates) | -0.23 | 2.04 | 2.09 (2.03 to 2.16) | 82.10% | 5.58% | 4000 | no |
| 126 | the fixed offset (14 dates) | -0.40 | 2.16 | 2.31 (2.24 to 2.41) | 70.95% | 6.50% | 4000 | no |

The noise features' t values are in research/workstreams/ws_18/results/WS18-OCFP_sp400_noise1.json: every noise bar here can be made from them again.

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.21 | 2.87 | 2.96 (2.89 to 3.03) | 83.75% | 0.64% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-04 | 31 | -0.0065 | -0.23 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | -0.0133 | -0.43 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | -0.0074 | -0.21 | - | no verdict |
| 126 | 0 (fixed) | 2016-07 | 14 | -0.0222 | -0.40 | 2.16 | no |
| 126 | 1 | 2016-02 | 15 | -0.0163 | -0.32 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | -0.0247 | -0.60 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | -0.0282 | -0.64 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | -0.0482 | -1.01 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | -0.0096 | -0.15 | - | no verdict |
| 252 | 0 (fixed) | 2017-01 | 6 | -0.0832 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | -0.0433 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | -0.0275 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | -0.0209 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | -0.0576 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | -0.0309 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | -0.0685 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | -0.0649 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | -0.0877 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | -0.0892 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | -0.1020 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | -0.0919 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.04 | -0.09 | -0.24 | -0.10 | +0.47 | +0.51 | no |
| 63 | +0.03 | +0.03 | -0.59 | -0.13 | +0.66 | +0.63 | no |
| 126 | +0.51 | +0.48 | -1.42 | -0.11 | +0.54 | +0.03 | no |
| 252 | +2.04 | +1.55 | -2.59 | -1.71 | +0.74 | -1.30 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 100 (the top fifth's edge: 0); at 63 trading days 0 of 96 (the top fifth's edge: 0); at 126 trading days 0 of 89 (the top fifth's edge: 0); at 252 trading days 0 of 77 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.47 | +0.42 | 100 | 100 |
| 63 | +0.66 | +0.44 | 96 | 96 |
| 126 | +0.54 | +0.01 | 89 | 89 |
| 252 | +0.74 | -0.62 | 77 | 77 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0036 |
| 63 | -0.0091 |
| 126 | -0.0253 |
| 252 | -0.0622 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.123. Cost drag at 20 basis points a side: 0.59% a year (at 10 basis points a side: 0.29% a year).

Months in which equal values cross the edge of the top fifth: 0 of 100.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0115 (t -0.81, Newey-West t -0.81, bar 1.98, 99 dates). In the predicted direction: no (the feature's predicted sign: positive). Its own noise bar, 2.13, is shown beside it: no verdict is taken from it.
Measured on 99 months and 21664 name-months (219 names a month on average); the headline on 100 months and 27786 name-months (278 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0357 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 20718 name-months (218 names a month on average); the headline on 96 months and 26618 name-months (277 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0547 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 19069 name-months (217 names a month on average); the headline on 89 months and 24584 name-months (276 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.1002 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 16218 name-months (213 names a month on average); the headline on 77 months and 21087 name-months (274 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0172 | -0.81 | -0.81 | 69 | 69.0 | 2.00 | 0.45 | -0.34 | the predicted sign: no |
| split: validation | +0.0498 | 1.98 | 1.98 | 31 | 31.0 | 2.04 | 0.58 | 1.23 | the predicted sign: yes |
| block: 2016-2018 | -0.0199 | -0.81 | -0.81 | 35 | 35.0 | 2.03 | 0.40 | -0.48 | no verdict: no noise bar |
| block: 2019-2021 | -0.0083 | -0.25 | -0.25 | 36 | 36.0 | 2.03 | 0.53 | -0.14 | no verdict: no noise bar |
| block: 2022-2024 | +0.0467 | 1.75 | 1.75 | 29 | 29.0 | 2.05 | 0.55 | 1.13 | no verdict: no noise bar |
| market: down | -0.0373 | -1.46 | -1.46 | 41 | 41.0 | 2.02 | 0.41 | -0.79 | no verdict: no noise bar |
| market: up | +0.0320 | 1.47 | 1.47 | 59 | 59.0 | 2.00 | 0.54 | 0.66 | no verdict: no noise bar |
| sector: Banks / Financials | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Biotech / Pharma | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Energy | +0.0067 | 0.11 | 0.11 | 29 | 29.0 | 2.05 | 0.55 | 0.07 | no verdict: no noise bar |
| sector: General | -0.0157 | -0.28 | -0.28 | 25 | 25.0 | 2.06 | 0.48 | -0.19 | no verdict: no noise bar |
| sector: Healthcare Services | +0.0599 | 1.81 | 1.81 | 65 | 65.0 | 2.00 | 0.60 | 0.78 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0071 | 0.40 | 0.40 | 100 | 100.0 | 1.98 | 0.49 | 0.14 | no verdict: no noise bar |
| sector: Real Estate / REITs | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Retail / Consumer | -0.0008 | -0.04 | -0.04 | 100 | 100.0 | 1.98 | 0.45 | -0.01 | no verdict: no noise bar |
| sector: Technology / Software | +0.0056 | 0.28 | 0.28 | 100 | 100.0 | 1.98 | 0.46 | 0.10 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | +0.1594 | - | - | 1 | 0.0 | - | 1.00 | - | no verdict: no noise bar |
| sector-neutral | +0.0055 | 0.40 | 0.40 | 100 | 100.0 | 1.98 | 0.53 | 0.14 | no verdict: no noise bar |
| size-neutral | +0.0042 | 0.28 | 0.28 | 100 | 100.0 | 1.98 | 0.50 | 0.10 | no verdict: no noise bar |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Biotech / Pharma: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 18). sector: Real Estate / REITs: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 12).

Names left out of the sector-neutral figure: 0; of the size-neutral: 0.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0419 | left out | left out | 67 | 22.3 | left out | 0.37 | -0.78 | no verdict |
| split: validation | +0.0666 | left out | left out | 29 | 9.7 | left out | 0.69 | 1.91 | no verdict |
| block: 2016-2018 | -0.0470 | left out | left out | 35 | 11.7 | left out | 0.29 | -1.20 | no verdict |
| block: 2019-2021 | -0.0156 | left out | left out | 34 | 11.3 | left out | 0.50 | -0.23 | no verdict |
| block: 2022-2024 | +0.0480 | left out | left out | 27 | 9.0 | left out | 0.67 | 1.63 | no verdict |
| market: down | -0.0529 | left out | left out | 34 | 11.3 | left out | 0.35 | -1.01 | no verdict |
| market: up | +0.0149 | left out | left out | 62 | 20.7 | left out | 0.53 | 0.31 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.0410 | left out | left out | 29 | 9.7 | left out | 0.41 | -0.39 | no verdict |
| sector: General | +0.0246 | left out | left out | 22 | 7.3 | left out | 0.59 | 0.32 | no verdict |
| sector: Healthcare Services | +0.1014 | left out | left out | 63 | 21.0 | left out | 0.73 | 1.42 | no verdict |
| sector: Industrials / Materials | -0.0052 | left out | left out | 96 | 32.0 | left out | 0.45 | -0.11 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0034 | left out | left out | 96 | 32.0 | left out | 0.56 | 0.06 | no verdict |
| sector: Technology / Software | +0.0042 | left out | left out | 96 | 32.0 | left out | 0.48 | 0.07 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.3308 | left out | left out | 1 | 0.0 | left out | 1.00 | - | no verdict |
| sector-neutral | -0.0020 | left out | left out | 96 | 32.0 | left out | 0.49 | -0.05 | no verdict |
| size-neutral | -0.0078 | left out | left out | 96 | 32.0 | left out | 0.47 | -0.18 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Biotech / Pharma: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 18). sector: Real Estate / REITs: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 12).

Names left out of the sector-neutral figure: 0; of the size-neutral: 0.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0678 | left out | left out | 64 | 10.7 | left out | 0.30 | -1.17 | no verdict |
| split: validation | +0.0834 | left out | left out | 25 | 4.2 | left out | 0.80 | 2.92 | no verdict |
| block: 2016-2018 | -0.0953 | left out | left out | 35 | 5.8 | left out | 0.17 | -2.90 | no verdict |
| block: 2019-2021 | -0.0137 | left out | left out | 31 | 5.2 | left out | 0.48 | -0.17 | no verdict |
| block: 2022-2024 | +0.0656 | left out | left out | 23 | 3.8 | left out | 0.78 | 2.81 | no verdict |
| market: down | -0.0961 | left out | left out | 25 | 4.2 | left out | 0.28 | -1.56 | no verdict |
| market: up | +0.0023 | left out | left out | 64 | 10.7 | left out | 0.50 | 0.05 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.0469 | left out | left out | 29 | 4.8 | left out | 0.45 | -0.54 | no verdict |
| sector: General | -0.0403 | left out | left out | 16 | 2.7 | left out | 0.44 | -0.55 | no verdict |
| sector: Healthcare Services | +0.1220 | left out | left out | 58 | 9.7 | left out | 0.74 | 1.96 | no verdict |
| sector: Industrials / Materials | -0.0182 | left out | left out | 89 | 14.8 | left out | 0.46 | -0.35 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | -0.0134 | left out | left out | 89 | 14.8 | left out | 0.55 | -0.22 | no verdict |
| sector: Technology / Software | +0.0098 | left out | left out | 89 | 14.8 | left out | 0.49 | 0.15 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.3383 | left out | left out | 1 | 0.0 | left out | 1.00 | - | no verdict |
| sector-neutral | -0.0121 | left out | left out | 89 | 14.8 | left out | 0.45 | -0.28 | no verdict |
| size-neutral | -0.0208 | left out | left out | 89 | 14.8 | left out | 0.45 | -0.45 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Biotech / Pharma: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 18). sector: Real Estate / REITs: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 12).

Names left out of the sector-neutral figure: 0; of the size-neutral: 0.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.1202 | left out | left out | 57 | 4.8 | left out | 0.18 | -2.08 | no verdict |
| split: validation | +0.1031 | left out | left out | 20 | 1.7 | left out | 0.90 | 4.51 | no verdict |
| block: 2016-2018 | -0.1599 | left out | left out | 35 | 2.9 | left out | 0.06 | -5.04 | no verdict |
| block: 2019-2021 | -0.0351 | left out | left out | 24 | 2.0 | left out | 0.42 | -0.43 | no verdict |
| block: 2022-2024 | +0.0918 | left out | left out | 18 | 1.5 | left out | 0.89 | 4.24 | no verdict |
| market: down | -0.1566 | left out | left out | 18 | 1.5 | left out | 0.17 | -3.23 | no verdict |
| market: up | -0.0334 | left out | left out | 59 | 4.9 | left out | 0.42 | -0.57 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.0451 | left out | left out | 27 | 2.2 | left out | 0.41 | -0.60 | no verdict |
| sector: General | +0.0026 | left out | left out | 11 | 1.0 | left out | 0.55 | 0.06 | no verdict |
| sector: Healthcare Services | +0.1179 | left out | left out | 46 | 3.8 | left out | 0.63 | 2.24 | no verdict |
| sector: Industrials / Materials | -0.0386 | left out | left out | 77 | 6.4 | left out | 0.45 | -0.72 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | -0.0578 | left out | left out | 77 | 6.4 | left out | 0.32 | -0.96 | no verdict |
| sector: Technology / Software | +0.0113 | left out | left out | 77 | 6.4 | left out | 0.52 | 0.18 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.6451 | left out | left out | 1 | 0.0 | left out | 1.00 | - | no verdict |
| sector-neutral | -0.0405 | left out | left out | 77 | 6.4 | left out | 0.38 | -0.90 | no verdict |
| size-neutral | -0.0532 | left out | left out | 77 | 6.4 | left out | 0.35 | -1.14 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Biotech / Pharma: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 15). sector: Real Estate / REITs: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 12).

Names left out of the sector-neutral figure: 0; of the size-neutral: 0.

## 9. Coverage

All: 27789 of 40400 name-months have a value (68.8%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6002 | 0 | 0.0 |
| Biotech / Pharma | 1318 | 1229 | 93.2 |
| Energy | 1798 | 1619 | 90.0 |
| General | 1883 | 1743 | 92.6 |
| Healthcare Services | 2288 | 2081 | 91.0 |
| Industrials / Materials | 9806 | 8962 | 91.4 |
| Real Estate / REITs | 3693 | 0 | 0.0 |
| Retail / Consumer | 6012 | 5377 | 89.4 |
| Technology / Software | 4630 | 4231 | 91.4 |
| Telecom / Media | 1093 | 943 | 86.3 |
| Utilities | 1675 | 1604 | 95.8 |

Lowest months: 2016-01-04: 0.0%; 2018-11-01: 58.0%; 2019-02-01: 58.5%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 1 (2016-01).

Names the price door refused: 0 (no price file: 0; any other reason: 0).

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.096% a hold; CMA +0.198; HML +0.234; Mkt-RF +0.248; Mom -0.178; RMW +0.235; SMB +0.241. R squared 0.562, 100 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

