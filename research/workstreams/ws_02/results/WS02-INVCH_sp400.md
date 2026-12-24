# WS02-INVCH on sp400

Workstream ws-02. Inputs: inventory, assets, sic_codes. Lag rule: filed figures by the day each became public, up to the as-of day, the prior month's last trading day; no period ended over 200 days before it. Expected sign: 1. Reference: Thomas and Zhang (2002), Review of Accounting Studies 7.
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit b114b087abd2db066fb87d1986175dee47bb50af, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp400.parquet, SHA-256 1f62bbc887dbadd11e951d5b0f9fb68ad55b3369c8eeb78a1796f3994ac319b2; the run is on 40400 member months in 101 months.
The lab's table sic_codes was handed to the feature: universe_sp400.parquet, SHA-256 7b325239236baf2b846866965ba8a4c188e8641016ac762832440342f0853b34. A known limit: the SIC code is today's, applied to the past (registry WS00-L1): no free dated source of codes was found, so how many names changed industry in the window is not known.
The lab's table filed_figures was handed to the feature: filed_figures_sp400.parquet, SHA-256 0c6cffe53e74e2d0d07bc436d273c1cd47be4b5294bb3ef89868c3ced5c27e7a. A known limit: the score's four controls still skip the fourth quarter on about 84% of name-dates, and these figures do not. So a value or quality entry can look new only because it repairs that flaw, and its findings report says so beside the incremental row.
The lab's table filed_for was handed to the feature: filed_for_sp400.parquet, SHA-256 ad1c1de4d881c8096330808431cb100f857b48347768566489561b0fad1993ea. A known limit: a name with no company number that month has no row, and nor has one ruled blank there because the lab's lists gave it another company (JCI, CB, KNX and AVGO: filed_for_rulings.csv).
The lab's table market_caps was handed to the feature: universe_sp400.parquet, SHA-256 7b325239236baf2b846866965ba8a4c188e8641016ac762832440342f0853b34. A known limit: it needs a close on the day, so January 2016, scored before the first bar, has none. Its share count is the newer of two filed ones, at most 200 days old. JCI's is blank to August 2016, where the universe table has another company's share count.

## Registered, and the S&P 400's clause

Registry entry WS02-INVCH (ws_02.yaml, at commit b114b08): tier A, predicted sign +1, noise seed 2000003.

**The S&P 400's clause (PROGRAM.md Section 6.4). On the predicted side: YES.** The headline mean rank IC at 21 trading days in this index is +0.0049; the feature's predicted sign is +1. For promotion PROGRAM.md Section 6.4 asks of the S&P 400 that the feature does not reverse: its headline mean IC is on the predicted side, judged by its sign; its bars are shown, and no verdict for promotion is taken from them.

The verdict at the registered tier is the S&P 500's alone: it is in the S&P 500's report, and none is given here. Promotion is that section's.

The FDR step's input is not given here: the FDR step's test is the entry's S&P 500 headline (PROGRAM.md Section 6.4): its input is in the S&P 500's report.

Run 1 of WS02-INVCH in the sp400.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0049 | 0.42 | 0.42 | 101 | 101.0 | 1.98 | 2.05 | 0.50 | 0.14 | no verdict |
| 63 trading days | +0.0107 | left out | left out | 97 | 32.3 | left out | left out | 0.51 | 0.32 | a verdict, below |
| 126 trading days | +0.0102 | left out | left out | 90 | 15.0 | left out | left out | 0.51 | 0.30 | a verdict, below |
| 252 trading days | -0.0226 | left out | left out | 78 | 6.5 | left out | left out | 0.51 | -0.80 | no verdict |

In the S&P 400's report this table gives no verdict at 21 trading days: the verdict at the registered tier is the S&P 500's alone (PROGRAM.md Section 6.4), and the S&P 400's clause is above. 63 and 126 trading days have a verdict, by both bars on the fixed offset: it is in the table "Both bars", below, and is not part of a tier's rule.

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0044 at 21 trading days, t 0.38, 101 dates.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 2000003. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.42 | 1.98 | 2.05 (2.01 to 2.10) | 69.65% | 6.15% | 4000 | no |
| 21 | by split: discovery | 0.23 | 1.99 | 2.03 (1.97 to 2.09) | 82.30% | 5.45% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 0.42 | 2.04 | 2.26 (2.18 to 2.33) | 71.15% | 7.70% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 0.64 | 1.98 | 2.16 (2.11 to 2.23) | 55.77% | 7.27% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (32 dates) | 0.80 | 2.04 | 2.07 (2.01 to 2.14) | 44.55% | 5.35% | 4000 | no |
| 126 | the fixed offset (15 dates) | 0.19 | 2.14 | 2.19 (2.12 to 2.26) | 86.05% | 5.45% | 4000 | no |

The noise features' t values are in research/workstreams/ws_02/results/WS02-INVCH_sp400_noise1.json: every noise bar here can be made from them again.

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.42 | 2.87 | 2.89 (2.82 to 2.98) | 69.24% | 0.53% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-01 | 32 | +0.0164 | 0.80 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | +0.0085 | 0.45 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | +0.0073 | 0.32 | - | no verdict |
| 126 | 0 (fixed) | 2016-01 | 15 | +0.0068 | 0.19 | 2.14 | no |
| 126 | 1 | 2016-02 | 15 | +0.0042 | 0.13 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | +0.0113 | 0.36 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | +0.0206 | 0.82 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | +0.0112 | 0.37 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | +0.0065 | 0.19 | - | no verdict |
| 252 | 0 (fixed) | 2016-01 | 7 | -0.0329 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | -0.0337 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | -0.0099 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | +0.0039 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | -0.0091 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | +0.0040 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | -0.0305 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | -0.0181 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | -0.0244 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | -0.0274 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | -0.0523 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | -0.0500 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.08 | -0.01 | -0.21 | +0.09 | +0.21 | +0.29 | no |
| 63 | +0.06 | -0.14 | -0.98 | +0.30 | +0.75 | +0.69 | no |
| 126 | -0.10 | -0.06 | -1.43 | +0.24 | +1.34 | +1.44 | no |
| 252 | +2.12 | +0.00 | -1.97 | -0.12 | -0.01 | -2.13 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 101 (the top fifth's edge: 0); at 63 trading days 0 of 97 (the top fifth's edge: 0); at 126 trading days 0 of 90 (the top fifth's edge: 0); at 252 trading days 0 of 78 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.21 | +0.18 | 101 | 101 |
| 63 | +0.75 | +0.72 | 97 | 97 |
| 126 | +1.34 | +1.13 | 90 | 90 |
| 252 | -0.01 | -0.95 | 78 | 78 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0049 |
| 63 | +0.0107 |
| 126 | +0.0102 |
| 252 | -0.0226 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.150. Cost drag at 20 basis points a side: 0.72% a year (at 10 basis points a side: 0.36% a year).

Months in which equal values cross the edge of the top fifth: 0 of 101.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0068 (t 0.64, Newey-West t 0.64, bar 1.98, 99 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.16, is shown beside it: no verdict is taken from it.
Measured on 99 months and 16119 name-months (163 names a month on average); the headline on 101 months and 21051 name-months (208 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0149 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 15453 name-months (163 names a month on average); the headline on 97 months and 20224 name-months (208 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0151 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 14276 name-months (162 names a month on average); the headline on 90 months and 18767 name-months (209 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0193 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 12245 name-months (161 names a month on average); the headline on 78 months and 16262 name-months (208 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0034 | 0.23 | 0.23 | 70 | 70.0 | 1.99 | 0.49 | 0.10 | the predicted sign: yes |
| split: validation | +0.0083 | 0.42 | 0.42 | 31 | 31.0 | 2.04 | 0.55 | 0.26 | the predicted sign: yes |
| block: 2016-2018 | +0.0237 | 1.23 | 1.23 | 36 | 36.0 | 2.03 | 0.61 | 0.71 | no verdict: no noise bar |
| block: 2019-2021 | -0.0165 | -0.81 | -0.81 | 36 | 36.0 | 2.03 | 0.36 | -0.47 | no verdict: no noise bar |
| block: 2022-2024 | +0.0080 | 0.39 | 0.39 | 29 | 29.0 | 2.05 | 0.55 | 0.25 | no verdict: no noise bar |
| market: down | +0.0110 | 0.69 | 0.69 | 42 | 42.0 | 2.02 | 0.52 | 0.37 | no verdict: no noise bar |
| market: up | +0.0005 | 0.03 | 0.03 | 59 | 59.0 | 2.00 | 0.49 | 0.01 | no verdict: no noise bar |
| sector: Banks / Financials | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Biotech / Pharma | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Energy | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: General | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Healthcare Services | -0.0348 | -0.62 | -0.62 | 22 | 22.0 | 2.08 | 0.50 | -0.46 | no verdict: no noise bar |
| sector: Industrials / Materials | -0.0017 | -0.13 | -0.13 | 101 | 101.0 | 1.98 | 0.51 | -0.05 | no verdict: no noise bar |
| sector: Real Estate / REITs | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0157 | 0.93 | 0.93 | 101 | 101.0 | 1.98 | 0.60 | 0.32 | no verdict: no noise bar |
| sector: Technology / Software | -0.0121 | -0.57 | -0.57 | 101 | 101.0 | 1.98 | 0.48 | -0.20 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector-neutral | -0.0004 | -0.04 | -0.04 | 101 | 101.0 | 1.98 | 0.51 | -0.02 | no verdict: no noise bar |
| size-neutral | +0.0020 | 0.18 | 0.18 | 100 | 100.0 | 1.98 | 0.48 | 0.06 | no verdict: no noise bar |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Biotech / Pharma: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 14). sector: Energy: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 16). sector: General: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 4). sector: Real Estate / REITs: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 9). sector: Utilities: in each of its 101 months fewer than 20 of its names have both a value and a return (the most is 10).

Names left out of the sector-neutral figure: 263; of the size-neutral: 541.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0106 | left out | left out | 68 | 22.7 | left out | 0.49 | 0.31 | no verdict |
| split: validation | +0.0110 | left out | left out | 29 | 9.7 | left out | 0.55 | 0.34 | no verdict |
| block: 2016-2018 | +0.0377 | left out | left out | 36 | 12.0 | left out | 0.64 | 1.37 | no verdict |
| block: 2019-2021 | -0.0111 | left out | left out | 34 | 11.3 | left out | 0.35 | -0.28 | no verdict |
| block: 2022-2024 | +0.0022 | left out | left out | 27 | 9.0 | left out | 0.52 | 0.07 | no verdict |
| market: down | +0.0052 | left out | left out | 34 | 11.3 | left out | 0.56 | 0.17 | no verdict |
| market: up | +0.0137 | left out | left out | 63 | 21.0 | left out | 0.48 | 0.39 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | +0.0292 | left out | left out | 22 | 7.3 | left out | 0.50 | 0.48 | no verdict |
| sector: Industrials / Materials | +0.0008 | left out | left out | 97 | 32.3 | left out | 0.49 | 0.02 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0299 | left out | left out | 97 | 32.3 | left out | 0.59 | 0.65 | no verdict |
| sector: Technology / Software | +0.0001 | left out | left out | 97 | 32.3 | left out | 0.49 | 0.00 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0051 | left out | left out | 97 | 32.3 | left out | 0.53 | 0.17 | no verdict |
| size-neutral | +0.0075 | left out | left out | 96 | 32.0 | left out | 0.48 | 0.23 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Biotech / Pharma: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 14). sector: Energy: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 16). sector: General: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 4). sector: Real Estate / REITs: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 9). sector: Utilities: in each of its 97 months fewer than 20 of its names have both a value and a return (the most is 10).

Names left out of the sector-neutral figure: 259; of the size-neutral: 531.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0191 | left out | left out | 65 | 10.8 | left out | 0.52 | 0.54 | no verdict |
| split: validation | -0.0131 | left out | left out | 25 | 4.2 | left out | 0.48 | -0.41 | no verdict |
| block: 2016-2018 | +0.0217 | left out | left out | 36 | 6.0 | left out | 0.58 | 0.86 | no verdict |
| block: 2019-2021 | +0.0196 | left out | left out | 31 | 5.2 | left out | 0.48 | 0.45 | no verdict |
| block: 2022-2024 | -0.0206 | left out | left out | 23 | 3.8 | left out | 0.43 | -0.64 | no verdict |
| market: down | -0.0295 | left out | left out | 26 | 4.3 | left out | 0.42 | -1.22 | no verdict |
| market: up | +0.0263 | left out | left out | 64 | 10.7 | left out | 0.55 | 0.71 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | +0.0471 | left out | left out | 22 | 3.7 | left out | 0.64 | 0.86 | no verdict |
| sector: Industrials / Materials | +0.0038 | left out | left out | 90 | 15.0 | left out | 0.54 | 0.10 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0262 | left out | left out | 90 | 15.0 | left out | 0.59 | 0.63 | no verdict |
| sector: Technology / Software | +0.0205 | left out | left out | 90 | 15.0 | left out | 0.54 | 0.35 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0048 | left out | left out | 90 | 15.0 | left out | 0.52 | 0.18 | no verdict |
| size-neutral | +0.0059 | left out | left out | 89 | 14.8 | left out | 0.53 | 0.18 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Biotech / Pharma: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 14). sector: Energy: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 16). sector: General: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 4). sector: Real Estate / REITs: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 9). sector: Utilities: in each of its 90 months fewer than 20 of its names have both a value and a return (the most is 10).

Names left out of the sector-neutral figure: 241; of the size-neutral: 511.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0019 | left out | left out | 58 | 4.8 | left out | 0.59 | 0.08 | no verdict |
| split: validation | -0.0935 | left out | left out | 20 | 1.7 | left out | 0.30 | -3.37 | no verdict |
| block: 2016-2018 | +0.0088 | left out | left out | 36 | 3.0 | left out | 0.67 | 0.54 | no verdict |
| block: 2019-2021 | -0.0081 | left out | left out | 24 | 2.0 | left out | 0.50 | -0.24 | no verdict |
| block: 2022-2024 | -0.1046 | left out | left out | 18 | 1.5 | left out | 0.22 | -3.82 | no verdict |
| market: down | -0.0358 | left out | left out | 18 | 1.5 | left out | 0.44 | -1.61 | no verdict |
| market: up | -0.0186 | left out | left out | 60 | 5.0 | left out | 0.53 | -0.63 | no verdict |
| sector: Banks / Financials | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | +0.0940 | left out | left out | 22 | 1.8 | left out | 0.68 | 1.55 | no verdict |
| sector: Industrials / Materials | -0.0372 | left out | left out | 78 | 6.5 | left out | 0.41 | -0.96 | no verdict |
| sector: Real Estate / REITs | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Retail / Consumer | +0.0322 | left out | left out | 78 | 6.5 | left out | 0.62 | 0.98 | no verdict |
| sector: Technology / Software | -0.0363 | left out | left out | 78 | 6.5 | left out | 0.47 | -0.79 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | -0.0178 | left out | left out | 78 | 6.5 | left out | 0.42 | -0.85 | no verdict |
| size-neutral | -0.0227 | left out | left out | 77 | 6.4 | left out | 0.52 | -0.85 | no verdict |

Blank because there is no rank IC: sector: Banks / Financials: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Biotech / Pharma: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 12). sector: Energy: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 16). sector: General: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 4). sector: Real Estate / REITs: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 0). sector: Telecom / Media: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 9). sector: Utilities: in each of its 78 months fewer than 20 of its names have both a value and a return (the most is 10).

Names left out of the sector-neutral figure: 198; of the size-neutral: 466.

## 9. Coverage

All: 21052 of 40400 name-months have a value (52.1%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6002 | 0 | 0.0 |
| Biotech / Pharma | 1318 | 1059 | 80.3 |
| Energy | 1798 | 968 | 53.8 |
| General | 1883 | 186 | 9.9 |
| Healthcare Services | 2288 | 1757 | 76.8 |
| Industrials / Materials | 9806 | 7896 | 80.5 |
| Real Estate / REITs | 3693 | 0 | 0.0 |
| Retail / Consumer | 6012 | 4883 | 81.2 |
| Technology / Software | 4630 | 2912 | 62.9 |
| Telecom / Media | 1093 | 583 | 53.3 |
| Utilities | 1675 | 808 | 48.2 |

Lowest months: 2020-11-02: 50.2%; 2019-01-02: 50.5%; 2019-02-01: 50.5%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 0.

Names the price door refused: 0 (no price file: 0; any other reason: 0).

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.207% a hold; CMA +0.119; HML +0.045; Mkt-RF -0.046; Mom -0.153; RMW +0.046; SMB +0.059. R squared 0.230, 101 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

