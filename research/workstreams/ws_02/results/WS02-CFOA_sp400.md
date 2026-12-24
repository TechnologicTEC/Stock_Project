# WS02-CFOA on sp400

Workstream ws-02. Inputs: operating_cash_flow, assets, sic_codes. Lag rule: filed figures by the day each became public, up to the as-of day, the prior month's last trading day; no period ended over 200 days before it. Expected sign: 1. Reference: none on the list: a part of Asness, Frazzini and Pedersen (2019), Review of Accounting Studies 24.
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit cf90a18c764189934e9dc6927e44a12666087949, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp400.parquet, SHA-256 1f62bbc887dbadd11e951d5b0f9fb68ad55b3369c8eeb78a1796f3994ac319b2; the run is on 40400 member months in 101 months.
The lab's table sic_codes was handed to the feature: universe_sp400.parquet, SHA-256 7b325239236baf2b846866965ba8a4c188e8641016ac762832440342f0853b34. A known limit: the SIC code is today's, applied to the past (registry WS00-L1): no free dated source of codes was found, so how many names changed industry in the window is not known.
The lab's table filed_figures was handed to the feature: filed_figures_sp400.parquet, SHA-256 0c6cffe53e74e2d0d07bc436d273c1cd47be4b5294bb3ef89868c3ced5c27e7a. A known limit: the score's four controls still skip the fourth quarter on about 84% of name-dates, and these figures do not. So a value or quality entry can look new only because it repairs that flaw, and its findings report says so beside the incremental row.
The lab's table filed_for was handed to the feature: filed_for_sp400.parquet, SHA-256 ad1c1de4d881c8096330808431cb100f857b48347768566489561b0fad1993ea. A known limit: a name with no company number that month has no row, and nor has one ruled blank there because the lab's lists gave it another company (JCI, CB, KNX and AVGO: filed_for_rulings.csv).
The lab's table market_caps was handed to the feature: universe_sp400.parquet, SHA-256 7b325239236baf2b846866965ba8a4c188e8641016ac762832440342f0853b34. A known limit: it needs a close on the day, so January 2016, scored before the first bar, has none. Its share count is the newer of two filed ones, at most 200 days old. JCI's is blank to August 2016, where the universe table has another company's share count.

## Registered, and the S&P 400's clause

Registry entry WS02-CFOA (ws_02.yaml, at commit cf90a18): tier B, predicted sign +1, noise seed 2000006.

**The S&P 400's clause (PROGRAM.md Section 6.4). On the predicted side: YES. Clears both bars at 5%: NO.** The headline mean rank IC at 21 trading days in this index is +0.0087; the feature's predicted sign is +1. For promotion PROGRAM.md Section 6.4 asks of the S&P 400 that its headline clears both bars at 5%; or, with a reason registered before its run, that it does not reverse there (its headline mean IC is on the predicted side).

The verdict at the registered tier is the S&P 500's alone: it is in the S&P 500's report, and none is given here. Promotion is that section's.

The FDR step's input is not given here: the FDR step's test is the entry's S&P 500 headline (PROGRAM.md Section 6.4): its input is in the S&P 500's report.

Run 1 of WS02-CFOA in the sp400.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0087 | 0.84 | 0.84 | 101 | 101.0 | 1.98 | 2.07 | 0.54 | 0.29 | no verdict |
| 63 trading days | +0.0139 | left out | left out | 97 | 32.3 | left out | left out | 0.49 | 0.43 | a verdict, below |
| 126 trading days | +0.0269 | left out | left out | 90 | 15.0 | left out | left out | 0.63 | 0.80 | a verdict, below |
| 252 trading days | +0.0543 | left out | left out | 78 | 6.5 | left out | left out | 0.69 | 1.91 | no verdict |

In the S&P 400's report this table gives no verdict at 21 trading days: the verdict at the registered tier is the S&P 500's alone (PROGRAM.md Section 6.4), and the S&P 400's clause is above. 63 and 126 trading days have a verdict, by both bars on the fixed offset: it is in the table "Both bars", below, and is not part of a tier's rule.

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0090 at 21 trading days, t 0.87, 101 dates.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 2000006. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.84 | 1.98 | 2.07 (2.03 to 2.15) | 42.70% | 6.38% | 4000 | no |
| 21 | by split: discovery | 0.28 | 1.99 | 2.07 (2.01 to 2.13) | 78.20% | 5.85% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 1.00 | 2.04 | 2.26 (2.19 to 2.32) | 37.95% | 7.38% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 1.41 | 1.98 | 2.18 (2.12 to 2.24) | 19.85% | 7.62% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (32 dates) | 0.63 | 2.04 | 2.09 (2.01 to 2.16) | 54.27% | 5.30% | 4000 | no |
| 126 | the fixed offset (15 dates) | 0.95 | 2.14 | 2.23 (2.15 to 2.31) | 37.10% | 5.78% | 4000 | no |

The noise features' t values are in research/workstreams/ws_02/results/WS02-CFOA_sp400_noise1.json: every noise bar here can be made from them again.

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.84 | 2.87 | 3.00 (2.91 to 3.08) | 43.09% | 0.66% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-01 | 32 | +0.0129 | 0.63 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | +0.0085 | 0.46 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | +0.0205 | 1.03 | - | no verdict |
| 126 | 0 (fixed) | 2016-01 | 15 | +0.0237 | 0.95 | 2.14 | no |
| 126 | 1 | 2016-02 | 15 | +0.0217 | 0.68 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | +0.0335 | 0.91 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | +0.0424 | 1.30 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | +0.0170 | 0.60 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | +0.0232 | 0.80 | - | no verdict |
| 252 | 0 (fixed) | 2016-01 | 7 | +0.0422 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | +0.0537 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | +0.0755 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | +0.0659 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | +0.0824 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | +0.0735 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | +0.0627 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | +0.0471 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | +0.0427 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | +0.0240 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | +0.0303 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | +0.0401 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | +0.06 | +0.07 | -0.26 | -0.03 | +0.15 | +0.10 | no |
| 63 | +0.14 | +0.20 | -0.85 | -0.25 | +0.75 | +0.61 | no |
| 126 | +0.45 | -0.18 | -1.30 | -0.83 | +1.85 | +1.40 | no |
| 252 | -0.00 | -1.69 | -1.84 | -1.54 | +5.03 | +5.03 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 101 (the top fifth's edge: 0); at 63 trading days 0 of 97 (the top fifth's edge: 0); at 126 trading days 0 of 90 (the top fifth's edge: 0); at 252 trading days 0 of 78 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.15 | +0.07 | 101 | 101 |
| 63 | +0.75 | +0.53 | 97 | 97 |
| 126 | +1.85 | +1.31 | 90 | 90 |
| 252 | +5.03 | +3.67 | 78 | 78 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0087 |
| 63 | +0.0139 |
| 126 | +0.0269 |
| 252 | +0.0543 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.093. Cost drag at 20 basis points a side: 0.45% a year (at 10 basis points a side: 0.22% a year).

Months in which equal values cross the edge of the top fifth: 0 of 101.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0124 (t 1.41, Newey-West t 1.41, bar 1.98, 99 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.18, is shown beside it: no verdict is taken from it.
Measured on 99 months and 21473 name-months (217 names a month on average); the headline on 101 months and 28237 name-months (280 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0185 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 20529 name-months (216 names a month on average); the headline on 97 months and 27059 name-months (279 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0351 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 18879 name-months (215 names a month on average); the headline on 90 months and 25006 name-months (278 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0485 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 16027 name-months (211 names a month on average); the headline on 78 months and 21453 name-months (275 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0033 | 0.28 | 0.28 | 70 | 70.0 | 1.99 | 0.50 | 0.12 | the predicted sign: yes |
| split: validation | +0.0208 | 1.00 | 1.00 | 31 | 31.0 | 2.04 | 0.65 | 0.62 | the predicted sign: yes |
| block: 2016-2018 | +0.0120 | 0.74 | 0.74 | 36 | 36.0 | 2.03 | 0.53 | 0.42 | no verdict: no noise bar |
| block: 2019-2021 | -0.0074 | -0.43 | -0.43 | 36 | 36.0 | 2.03 | 0.47 | -0.25 | no verdict: no noise bar |
| block: 2022-2024 | +0.0245 | 1.17 | 1.17 | 29 | 29.0 | 2.05 | 0.66 | 0.75 | no verdict: no noise bar |
| market: down | +0.0360 | 2.32 | 2.32 | 42 | 42.0 | 2.02 | 0.60 | 1.24 | no verdict: no noise bar |
| market: up | -0.0108 | -0.81 | -0.81 | 59 | 59.0 | 2.00 | 0.51 | -0.36 | no verdict: no noise bar |
| sector: Banks / Financials | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Biotech / Pharma | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Energy | -0.0297 | -0.77 | -0.77 | 38 | 38.0 | 2.03 | 0.47 | -0.43 | no verdict: no noise bar |
| sector: General | +0.0487 | 1.08 | 1.08 | 25 | 25.0 | 2.06 | 0.52 | 0.75 | no verdict: no noise bar |
| sector: Healthcare Services | -0.0018 | -0.06 | -0.06 | 66 | 66.0 | 2.00 | 0.47 | -0.03 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0058 | 0.36 | 0.36 | 101 | 101.0 | 1.98 | 0.53 | 0.13 | no verdict: no noise bar |
| sector: Real Estate / REITs | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0095 | 0.48 | 0.48 | 101 | 101.0 | 1.98 | 0.55 | 0.16 | no verdict: no noise bar |
| sector: Technology / Software | +0.0234 | 1.42 | 1.42 | 101 | 101.0 | 1.98 | 0.54 | 0.49 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector-neutral | +0.0085 | 0.81 | 0.81 | 101 | 101.0 | 1.98 | 0.55 | 0.28 | no verdict: no noise bar |
| size-neutral | +0.0061 | 0.65 | 0.65 | 100 | 100.0 | 1.98 | 0.54 | 0.23 | no verdict: no noise bar |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Biotech / Pharma: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 18). sector: Real Estate / REITs: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 14). sector: Utilities: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 19).

Names left out of the sector-neutral figure: 0; of the size-neutral: 736.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0056 | left out | left out | 68 | 22.7 | left out | 0.44 | 0.19 | no verdict |
| split: validation | +0.0333 | left out | left out | 29 | 9.7 | left out | 0.62 | 0.88 | no verdict |
| block: 2016-2018 | +0.0159 | left out | left out | 36 | 12.0 | left out | 0.42 | 0.64 | no verdict |
| block: 2019-2021 | -0.0142 | left out | left out | 34 | 11.3 | left out | 0.44 | -0.42 | no verdict |
| block: 2022-2024 | +0.0466 | left out | left out | 27 | 9.0 | left out | 0.67 | 1.29 | no verdict |
| market: down | +0.0383 | left out | left out | 34 | 11.3 | left out | 0.59 | 1.12 | no verdict |
| market: up | +0.0007 | left out | left out | 63 | 21.0 | left out | 0.44 | 0.02 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.0277 | left out | left out | 36 | 12.0 | left out | 0.33 | -0.65 | no verdict |
| sector: General | -0.0158 | left out | left out | 22 | 7.3 | left out | 0.59 | -0.30 | no verdict |
| sector: Healthcare Services | +0.0011 | left out | left out | 64 | 21.3 | left out | 0.52 | 0.01 | no verdict |
| sector: Industrials / Materials | +0.0119 | left out | left out | 97 | 32.3 | left out | 0.49 | 0.27 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0173 | left out | left out | 97 | 32.3 | left out | 0.55 | 0.29 | no verdict |
| sector: Technology / Software | +0.0393 | left out | left out | 97 | 32.3 | left out | 0.57 | 0.75 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0141 | left out | left out | 97 | 32.3 | left out | 0.57 | 0.46 | no verdict |
| size-neutral | +0.0126 | left out | left out | 96 | 32.0 | left out | 0.52 | 0.42 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Biotech / Pharma: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 18). sector: Real Estate / REITs: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 14). sector: Utilities: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 19).

Names left out of the sector-neutral figure: 0; of the size-neutral: 717.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0094 | left out | left out | 65 | 10.8 | left out | 0.58 | 0.34 | no verdict |
| split: validation | +0.0722 | left out | left out | 25 | 4.2 | left out | 0.76 | 1.67 | no verdict |
| block: 2016-2018 | +0.0098 | left out | left out | 36 | 6.0 | left out | 0.58 | 0.50 | no verdict |
| block: 2019-2021 | -0.0040 | left out | left out | 31 | 5.2 | left out | 0.55 | -0.11 | no verdict |
| block: 2022-2024 | +0.0952 | left out | left out | 23 | 3.8 | left out | 0.83 | 2.50 | no verdict |
| market: down | +0.0199 | left out | left out | 26 | 4.3 | left out | 0.62 | 0.56 | no verdict |
| market: up | +0.0297 | left out | left out | 64 | 10.7 | left out | 0.64 | 0.90 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.0254 | left out | left out | 32 | 5.3 | left out | 0.38 | -0.63 | no verdict |
| sector: General | +0.0065 | left out | left out | 16 | 2.7 | left out | 0.44 | 0.12 | no verdict |
| sector: Healthcare Services | +0.0531 | left out | left out | 61 | 10.2 | left out | 0.62 | 0.67 | no verdict |
| sector: Industrials / Materials | +0.0207 | left out | left out | 90 | 15.0 | left out | 0.57 | 0.49 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0268 | left out | left out | 90 | 15.0 | left out | 0.59 | 0.45 | no verdict |
| sector: Technology / Software | +0.0603 | left out | left out | 90 | 15.0 | left out | 0.58 | 1.15 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0228 | left out | left out | 90 | 15.0 | left out | 0.64 | 0.70 | no verdict |
| size-neutral | +0.0240 | left out | left out | 89 | 14.8 | left out | 0.58 | 0.76 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Biotech / Pharma: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 18). sector: Real Estate / REITs: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 14). sector: Utilities: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 19).

Names left out of the sector-neutral figure: 0; of the size-neutral: 685.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0340 | left out | left out | 58 | 4.8 | left out | 0.66 | 1.50 | no verdict |
| split: validation | +0.1130 | left out | left out | 20 | 1.7 | left out | 0.80 | 3.11 | no verdict |
| block: 2016-2018 | +0.0264 | left out | left out | 36 | 3.0 | left out | 0.67 | 1.74 | no verdict |
| block: 2019-2021 | +0.0344 | left out | left out | 24 | 2.0 | left out | 0.58 | 1.06 | no verdict |
| block: 2022-2024 | +0.1364 | left out | left out | 18 | 1.5 | left out | 0.89 | 4.34 | no verdict |
| market: down | +0.0689 | left out | left out | 18 | 1.5 | left out | 0.83 | 2.62 | no verdict |
| market: up | +0.0499 | left out | left out | 60 | 5.0 | left out | 0.65 | 1.71 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.0428 | left out | left out | 30 | 2.5 | left out | 0.33 | -1.45 | no verdict |
| sector: General | +0.0644 | left out | left out | 11 | 1.0 | left out | 0.64 | 1.03 | no verdict |
| sector: Healthcare Services | +0.0748 | left out | left out | 49 | 4.1 | left out | 0.53 | 0.79 | no verdict |
| sector: Industrials / Materials | +0.0324 | left out | left out | 78 | 6.5 | left out | 0.56 | 0.88 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0536 | left out | left out | 78 | 6.5 | left out | 0.53 | 1.03 | no verdict |
| sector: Technology / Software | +0.1272 | left out | left out | 78 | 6.5 | left out | 0.69 | 2.46 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0487 | left out | left out | 78 | 6.5 | left out | 0.71 | 1.71 | no verdict |
| size-neutral | +0.0396 | left out | left out | 77 | 6.4 | left out | 0.68 | 1.53 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Biotech / Pharma: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 15). sector: Real Estate / REITs: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 14). sector: Utilities: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 19).

Names left out of the sector-neutral figure: 0; of the size-neutral: 626.

## 9. Coverage

All: 28240 of 40400 name-months have a value (69.9%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6002 | 0 | 0.0 |
| Biotech / Pharma | 1318 | 1201 | 91.1 |
| Energy | 1798 | 1648 | 91.7 |
| General | 1883 | 1740 | 92.4 |
| Healthcare Services | 2288 | 2109 | 92.2 |
| Industrials / Materials | 9806 | 9200 | 93.8 |
| Real Estate / REITs | 3693 | 0 | 0.0 |
| Retail / Consumer | 6012 | 5457 | 90.8 |
| Technology / Software | 4630 | 4244 | 91.7 |
| Telecom / Media | 1093 | 1021 | 93.4 |
| Utilities | 1675 | 1620 | 96.7 |

Lowest months: 2018-11-01: 59.2%; 2018-10-01: 59.5%; 2018-09-04: 59.8%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 0.

Names the price door refused: 0 (no price file: 0; any other reason: 0).

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.183% a hold; CMA -0.149; HML -0.080; Mkt-RF -0.056; Mom +0.096; RMW +0.060; SMB -0.089. R squared 0.309, 101 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

