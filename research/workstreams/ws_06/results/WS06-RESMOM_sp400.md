# WS06-RESMOM on sp400

Workstream ws-06. Inputs: prices, spy_closes. Lag rule: the closes up to the as-of day, the prior month's last trading day; nothing later is handed over. Expected sign: 1. Reference: Blitz, Huij and Martens (2011), Journal of Empirical Finance 18(3).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit bf6275dc6c3e295d6eb85e4bfe8b35a66907d80a, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp400.parquet, SHA-256 1f62bbc887dbadd11e951d5b0f9fb68ad55b3369c8eeb78a1796f3994ac319b2; the run is on 40400 member months in 101 months.
The lab's table spy_closes was handed to the feature: SPY.json, SHA-256 96a28b28a910bc9f68962448dcf25808dea15db68727387cd32ed33291336ddc. A known limit: SPY's closes are total-return closes: its dividends are in it, and a feature's own closes (split-adjusted) have none in them. An adjusted close is moved by every later dividend, so a feature reads the changes of this series and never its level.

## Registered, and the S&P 400's clause

Registry entry WS06-RESMOM (ws_06.yaml, at commit bf6275d): tier B, predicted sign +1, noise seed 6000113.

**The S&P 400's clause (PROGRAM.md Section 6.4). On the predicted side: YES. Clears both bars at 5%: NO.** The headline mean rank IC at 21 trading days in this index is +0.0096; the feature's predicted sign is +1. For promotion PROGRAM.md Section 6.4 asks of the S&P 400 that its headline clears both bars at 5%; or, with a reason registered before its run, that it does not reverse there (its headline mean IC is on the predicted side).

The verdict at the registered tier is the S&P 500's alone: it is in the S&P 500's report, and none is given here. Promotion is that section's.

The FDR step's input is not given here: the FDR step's test is the entry's S&P 500 headline (PROGRAM.md Section 6.4): its input is in the S&P 500's report.

Run 1 of WS06-RESMOM in the sp400.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0096 | 0.51 | 0.51 | 64 | 64.0 | 2.00 | 2.06 | 0.53 | 0.22 | no verdict |
| 63 trading days | +0.0124 | left out | left out | 60 | 20.0 | left out | left out | 0.52 | 0.35 | no verdict |
| 126 trading days | +0.0101 | left out | left out | 53 | 8.8 | left out | left out | 0.49 | 0.37 | no verdict |
| 252 trading days | -0.0001 | left out | left out | 41 | 3.4 | left out | left out | 0.49 | -0.00 | no verdict |

In the S&P 400's report this table gives no verdict: the verdict at the registered tier is the S&P 500's alone (PROGRAM.md Section 6.4), and the S&P 400's clause is above.

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0099 at 21 trading days, t 0.53, 64 dates.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 6000113. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.51 | 2.00 | 2.06 (2.02 to 2.12) | 61.68% | 5.88% | 4000 | no |
| 21 | by split: discovery | 0.32 | 2.04 | 2.09 (2.01 to 2.16) | 74.20% | 5.50% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 0.40 | 2.04 | 2.19 (2.13 to 2.27) | 73.22% | 6.93% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 0.29 | 2.00 | 2.15 (2.10 to 2.23) | 78.47% | 7.17% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (19 dates) | 0.17 | 2.10 | 1.96 (1.90 to 2.01) | 85.55% | 3.67% | 4000 | no |
| 126 | the fixed offset (8 dates) | -1.76 | 2.36 | 2.08 (1.99 to 2.17) | 9.65% | 2.88% | 4000 | no |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.51 | 2.91 | 2.97 (2.91 to 3.06) | 62.03% | 0.60% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2019-04 | 19 | +0.0040 | 0.17 | 2.10 | no |
| 63 | 1 | 2019-02 | 21 | +0.0284 | 0.98 | - | no verdict |
| 63 | 2 | 2019-03 | 20 | +0.0036 | 0.12 | - | no verdict |
| 126 | 0 (fixed) | 2019-07 | 8 | -0.0362 | -1.76 | 2.36 | no |
| 126 | 1 | 2019-02 | 9 | +0.0316 | 1.20 | - | no verdict |
| 126 | 2 | 2019-03 | 9 | +0.0318 | 0.80 | - | no verdict |
| 126 | 3 | 2019-04 | 9 | +0.0263 | 0.66 | - | no verdict |
| 126 | 4 | 2019-05 | 10 | +0.0290 | 0.89 | - | no verdict |
| 126 | 5 | 2019-06 | 8 | -0.0340 | -1.36 | - | no verdict |
| 252 | 0 (fixed) | 2020-01 | 3 | +0.0040 | - | - | figures only |
| 252 | 1 | 2019-02 | 4 | +0.0192 | - | - | figures only |
| 252 | 2 | 2019-03 | 4 | +0.0234 | - | - | figures only |
| 252 | 3 | 2019-04 | 4 | +0.0589 | - | - | figures only |
| 252 | 4 | 2019-05 | 4 | -0.0137 | - | - | figures only |
| 252 | 5 | 2019-06 | 4 | -0.0403 | - | - | figures only |
| 252 | 6 | 2019-07 | 3 | -0.0452 | - | - | figures only |
| 252 | 7 | 2019-08 | 3 | -0.0142 | - | - | figures only |
| 252 | 8 | 2019-09 | 3 | -0.0598 | - | - | figures only |
| 252 | 9 | 2019-10 | 3 | -0.0297 | - | - | figures only |
| 252 | 10 | 2019-11 | 3 | +0.0343 | - | - | figures only |
| 252 | 11 | 2019-12 | 3 | +0.0458 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | +0.16 | -0.29 | -0.06 | -0.10 | +0.29 | +0.13 | no |
| 63 | +0.14 | -0.44 | -0.51 | +0.07 | +0.74 | +0.60 | no |
| 126 | +0.21 | -0.08 | -0.98 | +0.13 | +0.72 | +0.51 | no |
| 252 | -0.42 | +0.97 | -0.64 | +0.68 | -0.60 | -0.18 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 64 (the top fifth's edge: 0); at 63 trading days 0 of 60 (the top fifth's edge: 0); at 126 trading days 0 of 53 (the top fifth's edge: 0); at 252 trading days 0 of 41 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.29 | +0.10 | 64 | 64 |
| 63 | +0.74 | +0.22 | 60 | 60 |
| 126 | +0.72 | +0.00 | 53 | 53 |
| 252 | -0.60 | -1.92 | 41 | 41 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0096 |
| 63 | +0.0124 |
| 126 | +0.0101 |
| 252 | -0.0001 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.327. Cost drag at 20 basis points a side: 1.57% a year (at 10 basis points a side: 0.78% a year).

Months in which equal values cross the edge of the top fifth: 0 of 64.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0043 (t 0.29, Newey-West t 0.29, bar 2.00, 64 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.15, is shown beside it: no verdict is taken from it.
Measured on 64 months and 19572 name-months (306 names a month on average); the headline on 64 months and 24682 name-months (386 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0029 (60 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 60 months and 18332 name-months (306 names a month on average); the headline on 60 months and 23134 name-months (386 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0180 (53 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 53 months and 16162 name-months (305 names a month on average); the headline on 53 months and 20423 name-months (385 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0600 (41 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 41 months and 12454 name-months (304 names a month on average); the headline on 41 months and 15790 name-months (385 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0085 | 0.32 | 0.32 | 33 | 33.0 | 2.04 | 0.48 | 0.19 | the predicted sign: yes |
| split: validation | +0.0106 | 0.40 | 0.40 | 31 | 31.0 | 2.04 | 0.58 | 0.25 | the predicted sign: yes |
| block: 2019-2021 | +0.0029 | 0.11 | 0.11 | 35 | 35.0 | 2.03 | 0.46 | 0.06 | no verdict: no noise bar |
| block: 2022-2024 | +0.0177 | 0.63 | 0.63 | 29 | 29.0 | 2.05 | 0.62 | 0.41 | no verdict: no noise bar |
| market: down | +0.0641 | 2.52 | 2.52 | 29 | 29.0 | 2.05 | 0.72 | 1.62 | no verdict: no noise bar |
| market: up | -0.0356 | -1.42 | -1.42 | 35 | 35.0 | 2.03 | 0.37 | -0.83 | no verdict: no noise bar |
| sector: Banks / Financials | +0.0131 | 0.46 | 0.46 | 64 | 64.0 | 2.00 | 0.50 | 0.20 | no verdict: no noise bar |
| sector: Biotech / Pharma | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Energy | -0.0191 | -0.17 | -0.17 | 6 | 6.0 | 2.57 | 0.67 | -0.24 | no verdict: no noise bar |
| sector: General | -0.1032 | -0.71 | -0.71 | 5 | 5.0 | 2.78 | 0.40 | -1.10 | no verdict: no noise bar |
| sector: Healthcare Services | -0.0423 | -1.47 | -1.47 | 60 | 60.0 | 2.00 | 0.48 | -0.66 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0299 | 1.41 | 1.41 | 64 | 64.0 | 2.00 | 0.53 | 0.61 | no verdict: no noise bar |
| sector: Real Estate / REITs | +0.0240 | 0.75 | 0.75 | 64 | 64.0 | 2.00 | 0.58 | 0.32 | no verdict: no noise bar |
| sector: Retail / Consumer | -0.0007 | -0.03 | -0.03 | 64 | 64.0 | 2.00 | 0.53 | -0.01 | no verdict: no noise bar |
| sector: Technology / Software | -0.0291 | -1.10 | -1.10 | 64 | 64.0 | 2.00 | 0.47 | -0.47 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector-neutral | +0.0050 | 0.32 | 0.32 | 64 | 64.0 | 2.00 | 0.55 | 0.14 | no verdict: no noise bar |
| size-neutral | +0.0068 | 0.37 | 0.37 | 64 | 64.0 | 2.00 | 0.53 | 0.16 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 128; of the size-neutral: 545.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0019 | left out | left out | 31 | 10.3 | left out | 0.48 | -0.06 | no verdict |
| split: validation | +0.0277 | left out | left out | 29 | 9.7 | left out | 0.55 | 0.70 | no verdict |
| block: 2019-2021 | +0.0057 | left out | left out | 33 | 11.0 | left out | 0.52 | 0.18 | no verdict |
| block: 2022-2024 | +0.0205 | left out | left out | 27 | 9.0 | left out | 0.52 | 0.52 | no verdict |
| market: down | +0.0554 | left out | left out | 24 | 8.0 | left out | 0.67 | 1.57 | no verdict |
| market: up | -0.0163 | left out | left out | 36 | 12.0 | left out | 0.42 | -0.48 | no verdict |
| sector: Banks / Financials | -0.0019 | left out | left out | 60 | 20.0 | left out | 0.43 | -0.03 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.0685 | left out | left out | 6 | 2.0 | left out | 0.50 | -1.06 | no verdict |
| sector: General | +0.0481 | left out | left out | 4 | 1.3 | left out | 0.50 | 0.56 | no verdict |
| sector: Healthcare Services | -0.0700 | left out | left out | 58 | 19.3 | left out | 0.33 | -1.10 | no verdict |
| sector: Industrials / Materials | +0.0428 | left out | left out | 60 | 20.0 | left out | 0.65 | 0.91 | no verdict |
| sector: Real Estate / REITs | +0.0180 | left out | left out | 60 | 20.0 | left out | 0.55 | 0.31 | no verdict |
| sector: Retail / Consumer | +0.0148 | left out | left out | 60 | 20.0 | left out | 0.52 | 0.29 | no verdict |
| sector: Technology / Software | -0.0149 | left out | left out | 60 | 20.0 | left out | 0.52 | -0.31 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0080 | left out | left out | 60 | 20.0 | left out | 0.55 | 0.26 | no verdict |
| size-neutral | +0.0055 | left out | left out | 60 | 20.0 | left out | 0.50 | 0.16 | no verdict |

Names left out of the sector-neutral figure: 120; of the size-neutral: 511.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0106 | left out | left out | 28 | 4.7 | left out | 0.39 | -0.38 | no verdict |
| split: validation | +0.0333 | left out | left out | 25 | 4.2 | left out | 0.60 | 1.24 | no verdict |
| block: 2019-2021 | +0.0000 | left out | left out | 30 | 5.0 | left out | 0.43 | 0.00 | no verdict |
| block: 2022-2024 | +0.0233 | left out | left out | 23 | 3.8 | left out | 0.57 | 0.89 | no verdict |
| market: down | +0.0516 | left out | left out | 18 | 3.0 | left out | 0.67 | 2.31 | no verdict |
| market: up | -0.0112 | left out | left out | 35 | 5.8 | left out | 0.40 | -0.39 | no verdict |
| sector: Banks / Financials | -0.0107 | left out | left out | 53 | 8.8 | left out | 0.49 | -0.20 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.1020 | left out | left out | 6 | 1.0 | left out | 0.17 | -3.59 | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | -0.0214 | left out | left out | 53 | 8.8 | left out | 0.45 | -0.36 | no verdict |
| sector: Industrials / Materials | +0.0467 | left out | left out | 53 | 8.8 | left out | 0.60 | 0.95 | no verdict |
| sector: Real Estate / REITs | +0.0053 | left out | left out | 53 | 8.8 | left out | 0.43 | 0.10 | no verdict |
| sector: Retail / Consumer | +0.0223 | left out | left out | 53 | 8.8 | left out | 0.55 | 0.56 | no verdict |
| sector: Technology / Software | -0.0169 | left out | left out | 53 | 8.8 | left out | 0.42 | -0.36 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0090 | left out | left out | 53 | 8.8 | left out | 0.60 | 0.36 | no verdict |
| size-neutral | -0.0014 | left out | left out | 53 | 8.8 | left out | 0.47 | -0.06 | no verdict |

Names left out of the sector-neutral figure: 106; of the size-neutral: 445.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0188 | left out | left out | 21 | 1.8 | left out | 0.38 | -0.68 | no verdict |
| split: validation | +0.0196 | left out | left out | 20 | 1.7 | left out | 0.60 | 0.84 | no verdict |
| block: 2019-2021 | -0.0081 | left out | left out | 23 | 1.9 | left out | 0.43 | -0.29 | no verdict |
| block: 2022-2024 | +0.0101 | left out | left out | 18 | 1.5 | left out | 0.56 | 0.44 | no verdict |
| market: down | +0.0418 | left out | left out | 12 | 1.0 | left out | 0.75 | 2.04 | no verdict |
| market: up | -0.0174 | left out | left out | 29 | 2.4 | left out | 0.38 | -0.66 | no verdict |
| sector: Banks / Financials | -0.0358 | left out | left out | 41 | 3.4 | left out | 0.41 | -0.64 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.1803 | left out | left out | 6 | 1.0 | left out | 0.83 | 4.94 | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | +0.0929 | left out | left out | 41 | 3.4 | left out | 0.59 | 1.22 | no verdict |
| sector: Industrials / Materials | -0.0150 | left out | left out | 41 | 3.4 | left out | 0.37 | -0.35 | no verdict |
| sector: Real Estate / REITs | -0.0025 | left out | left out | 41 | 3.4 | left out | 0.44 | -0.05 | no verdict |
| sector: Retail / Consumer | +0.0501 | left out | left out | 41 | 3.4 | left out | 0.63 | 1.29 | no verdict |
| sector: Technology / Software | +0.0083 | left out | left out | 41 | 3.4 | left out | 0.54 | 0.19 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0134 | left out | left out | 41 | 3.4 | left out | 0.66 | 0.58 | no verdict |
| size-neutral | -0.0093 | left out | left out | 41 | 3.4 | left out | 0.49 | -0.40 | no verdict |

Names left out of the sector-neutral figure: 82; of the size-neutral: 336.

## 9. Coverage

All: 24685 of 40400 name-months have a value (61.1%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6002 | 3848 | 64.1 |
| Biotech / Pharma | 1318 | 908 | 68.9 |
| Energy | 1798 | 821 | 45.7 |
| General | 1883 | 1177 | 62.5 |
| Healthcare Services | 2288 | 1448 | 63.3 |
| Industrials / Materials | 9806 | 6126 | 62.5 |
| Real Estate / REITs | 3693 | 2236 | 60.5 |
| Retail / Consumer | 6012 | 3802 | 63.2 |
| Technology / Software | 4630 | 2564 | 55.4 |
| Telecom / Media | 1093 | 621 | 56.8 |
| Utilities | 1675 | 1006 | 60.1 |

Lowest months: 2016-01-04: 0.0%; 2016-02-01: 0.0%; 2016-03-01: 0.0%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 37 (2016-01, 2016-02, 2016-03, 2016-04, 2016-05, 2016-06, 2016-07, 2016-08, 2016-09, 2016-10, 2016-11, 2016-12, 2017-01, 2017-02, 2017-03, 2017-04, 2017-05, 2017-06, 2017-07, 2017-08, 2017-09, 2017-10, 2017-11, 2017-12, 2018-01, 2018-02, 2018-03, 2018-04, 2018-05, 2018-06, 2018-07, 2018-08, 2018-09, 2018-10, 2018-11, 2018-12, 2019-01).

Names the price door refused: 0 (no price file: 0; any other reason: 0).

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.310% a hold; CMA -0.004; HML +0.030; Mkt-RF +0.069; Mom +0.249; RMW -0.165; SMB -0.171. R squared 0.480, 64 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

