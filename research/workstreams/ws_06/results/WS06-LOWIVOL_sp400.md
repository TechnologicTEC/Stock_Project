# WS06-LOWIVOL on sp400

Workstream ws-06. Inputs: prices, spy_closes. Lag rule: the closes up to the as-of day, the prior month's last trading day; nothing later is handed over. Expected sign: 1. Reference: Ang, Hodrick, Xing and Zhang (2006), Journal of Finance 61(1).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit a89227772511b7770e2ad6580069da4f29b0d720, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp400.parquet, SHA-256 1f62bbc887dbadd11e951d5b0f9fb68ad55b3369c8eeb78a1796f3994ac319b2; the run is on 40400 member months in 101 months.
The lab's table spy_closes was handed to the feature: SPY.json, SHA-256 96a28b28a910bc9f68962448dcf25808dea15db68727387cd32ed33291336ddc. A known limit: SPY's closes are total-return closes: its dividends are in it, and a feature's own closes (split-adjusted) have none in them. An adjusted close is moved by every later dividend, so a feature reads the changes of this series and never its level.

## Registered, and the S&P 400's clause

Registry entry WS06-LOWIVOL (ws_06.yaml, at commit a892277): tier B, predicted sign +1, noise seed 6000111.

**The S&P 400's clause (PROGRAM.md Section 6.4). On the predicted side: YES. Clears both bars at 5%: NO.** The headline mean rank IC at 21 trading days in this index is +0.0168; the feature's predicted sign is +1. For promotion PROGRAM.md Section 6.4 asks of the S&P 400 that its headline clears both bars at 5%; or, with a reason registered before its run, that it does not reverse there (its headline mean IC is on the predicted side).

The verdict at the registered tier is the S&P 500's alone: it is in the S&P 500's report, and none is given here. Promotion is that section's.

The FDR step's input is not given here: the FDR step's test is the entry's S&P 500 headline (PROGRAM.md Section 6.4): its input is in the S&P 500's report.

Run 1 of WS06-LOWIVOL in the sp400.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0168 | 1.03 | 1.03 | 100 | 100.0 | 1.98 | 2.10 | 0.57 | 0.36 | no verdict |
| 63 trading days | +0.0095 | left out | left out | 96 | 32.0 | left out | left out | 0.59 | 0.21 | no verdict |
| 126 trading days | +0.0149 | left out | left out | 89 | 14.8 | left out | left out | 0.56 | 0.30 | no verdict |
| 252 trading days | +0.0225 | left out | left out | 77 | 6.4 | left out | left out | 0.64 | 0.41 | no verdict |

In the S&P 400's report this table gives no verdict: the verdict at the registered tier is the S&P 500's alone (PROGRAM.md Section 6.4), and the S&P 400's clause is above.

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0145 at 21 trading days, t 0.89, 100 dates.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 6000111. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 1.03 | 1.98 | 2.10 (2.04 to 2.16) | 32.57% | 6.48% | 4000 | no |
| 21 | by split: discovery | 0.41 | 2.00 | 2.05 (1.97 to 2.11) | 68.53% | 5.45% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 1.27 | 2.04 | 2.24 (2.17 to 2.30) | 25.70% | 7.15% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 1.69 | 1.98 | 2.24 (2.19 to 2.33) | 13.18% | 8.05% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (31 dates) | 0.51 | 2.04 | 2.03 (1.97 to 2.11) | 61.50% | 4.92% | 4000 | no |
| 126 | the fixed offset (14 dates) | 0.52 | 2.16 | 2.19 (2.15 to 2.27) | 62.65% | 5.58% | 4000 | no |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 1.03 | 2.87 | 2.98 (2.93 to 3.03) | 33.45% | 0.72% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-04 | 31 | +0.0166 | 0.51 | 2.04 | no |
| 63 | 1 | 2016-02 | 33 | +0.0101 | 0.37 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | +0.0021 | 0.08 | - | no verdict |
| 126 | 0 (fixed) | 2016-07 | 14 | +0.0226 | 0.52 | 2.16 | no |
| 126 | 1 | 2016-02 | 15 | +0.0071 | 0.15 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | +0.0046 | 0.10 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | +0.0293 | 0.56 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | +0.0297 | 0.77 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | -0.0059 | -0.12 | - | no verdict |
| 252 | 0 (fixed) | 2017-01 | 6 | +0.1094 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | +0.0144 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | +0.0062 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | +0.0446 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | +0.0220 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | -0.0099 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | -0.0080 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | -0.0223 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | -0.0101 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | +0.0129 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | +0.0435 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | +0.0738 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | +0.17 | +0.07 | -0.11 | +0.12 | -0.25 | -0.42 | no |
| 63 | +0.70 | +0.41 | -0.17 | -0.26 | -0.67 | -1.37 | falling |
| 126 | +0.90 | +0.86 | +0.05 | -0.45 | -1.36 | -2.26 | falling |
| 252 | +1.83 | +1.74 | +0.23 | -1.26 | -2.48 | -4.31 | falling |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 100 (the top fifth's edge: 0); at 63 trading days 0 of 96 (the top fifth's edge: 0); at 126 trading days 0 of 89 (the top fifth's edge: 0); at 252 trading days 0 of 77 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | -0.25 | -0.37 | 100 | 100 |
| 63 | -0.67 | -1.07 | 96 | 96 |
| 126 | -1.36 | -2.27 | 89 | 89 |
| 252 | -2.48 | -5.05 | 77 | 77 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0168 |
| 63 | +0.0095 |
| 126 | +0.0149 |
| 252 | +0.0225 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.573. Cost drag at 20 basis points a side: 2.75% a year (at 10 basis points a side: 1.38% a year).

Months in which equal values cross the edge of the top fifth: 0 of 100.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0218 (t 1.69, Newey-West t 1.69, bar 1.98, 99 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.24, is shown beside it: no verdict is taken from it.
Measured on 99 months and 30321 name-months (306 names a month on average); the headline on 100 months and 39989 name-months (400 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0106 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 29042 name-months (306 names a month on average); the headline on 96 months and 38380 name-months (400 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0194 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 26805 name-months (305 names a month on average); the headline on 89 months and 35569 name-months (400 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0248 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 22953 name-months (302 names a month on average); the headline on 77 months and 30751 name-months (399 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0083 | 0.41 | 0.41 | 69 | 69.0 | 2.00 | 0.55 | 0.17 | the predicted sign: yes |
| split: validation | +0.0358 | 1.27 | 1.27 | 31 | 31.0 | 2.04 | 0.61 | 0.79 | the predicted sign: yes |
| block: 2016-2018 | +0.0301 | 1.31 | 1.31 | 35 | 35.0 | 2.03 | 0.57 | 0.76 | no verdict: no noise bar |
| block: 2019-2021 | -0.0089 | -0.28 | -0.28 | 36 | 36.0 | 2.03 | 0.56 | -0.16 | no verdict: no noise bar |
| block: 2022-2024 | +0.0329 | 1.09 | 1.09 | 29 | 29.0 | 2.05 | 0.59 | 0.70 | no verdict: no noise bar |
| market: down | +0.1220 | 6.65 | 6.65 | 41 | 41.0 | 2.02 | 0.85 | 3.60 | no verdict: no noise bar |
| market: up | -0.0563 | -2.85 | -2.85 | 59 | 59.0 | 2.00 | 0.37 | -1.28 | no verdict: no noise bar |
| sector: Banks / Financials | -0.0055 | -0.23 | -0.23 | 100 | 100.0 | 1.98 | 0.48 | -0.08 | no verdict: no noise bar |
| sector: Biotech / Pharma | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Energy | +0.0824 | 1.69 | 1.69 | 50 | 50.0 | 2.01 | 0.60 | 0.83 | no verdict: no noise bar |
| sector: General | +0.0553 | 1.42 | 1.42 | 46 | 46.0 | 2.01 | 0.57 | 0.73 | no verdict: no noise bar |
| sector: Healthcare Services | -0.0099 | -0.36 | -0.36 | 84 | 84.0 | 1.99 | 0.48 | -0.13 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0079 | 0.40 | 0.40 | 100 | 100.0 | 1.98 | 0.54 | 0.14 | no verdict: no noise bar |
| sector: Real Estate / REITs | +0.0114 | 0.43 | 0.43 | 100 | 100.0 | 1.98 | 0.53 | 0.15 | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0076 | 0.37 | 0.37 | 100 | 100.0 | 1.98 | 0.55 | 0.13 | no verdict: no noise bar |
| sector: Technology / Software | +0.0134 | 0.68 | 0.68 | 100 | 100.0 | 1.98 | 0.52 | 0.24 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | -0.5338 | - | - | 1 | 0.0 | - | 0.00 | - | no verdict: no noise bar |
| sector-neutral | +0.0079 | 0.54 | 0.54 | 100 | 100.0 | 1.98 | 0.55 | 0.19 | no verdict: no noise bar |
| size-neutral | +0.0143 | 0.98 | 0.98 | 100 | 100.0 | 1.98 | 0.55 | 0.34 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 200; of the size-neutral: 984.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0007 | left out | left out | 67 | 22.3 | left out | 0.57 | 0.01 | no verdict |
| split: validation | +0.0299 | left out | left out | 29 | 9.7 | left out | 0.66 | 0.89 | no verdict |
| block: 2016-2018 | +0.0324 | left out | left out | 35 | 11.7 | left out | 0.60 | 0.88 | no verdict |
| block: 2019-2021 | -0.0285 | left out | left out | 34 | 11.3 | left out | 0.53 | -0.47 | no verdict |
| block: 2022-2024 | +0.0277 | left out | left out | 27 | 9.0 | left out | 0.67 | 0.81 | no verdict |
| market: down | +0.1140 | left out | left out | 34 | 11.3 | left out | 0.94 | 4.29 | no verdict |
| market: up | -0.0478 | left out | left out | 62 | 20.7 | left out | 0.40 | -1.02 | no verdict |
| sector: Banks / Financials | -0.0326 | left out | left out | 96 | 32.0 | left out | 0.49 | -0.46 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.0986 | left out | left out | 48 | 16.0 | left out | 0.60 | 1.13 | no verdict |
| sector: General | -0.0065 | left out | left out | 41 | 13.7 | left out | 0.49 | -0.09 | no verdict |
| sector: Healthcare Services | +0.0104 | left out | left out | 82 | 27.3 | left out | 0.55 | 0.13 | no verdict |
| sector: Industrials / Materials | -0.0060 | left out | left out | 96 | 32.0 | left out | 0.57 | -0.10 | no verdict |
| sector: Real Estate / REITs | +0.0041 | left out | left out | 96 | 32.0 | left out | 0.56 | 0.05 | no verdict |
| sector: Retail / Consumer | +0.0010 | left out | left out | 96 | 32.0 | left out | 0.53 | 0.02 | no verdict |
| sector: Technology / Software | +0.0167 | left out | left out | 96 | 32.0 | left out | 0.54 | 0.30 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.2331 | left out | left out | 1 | 0.0 | left out | 0.00 | - | no verdict |
| sector-neutral | +0.0004 | left out | left out | 96 | 32.0 | left out | 0.58 | 0.01 | no verdict |
| size-neutral | +0.0032 | left out | left out | 96 | 32.0 | left out | 0.59 | 0.08 | no verdict |

Names left out of the sector-neutral figure: 192; of the size-neutral: 948.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0106 | left out | left out | 64 | 10.7 | left out | 0.56 | 0.19 | no verdict |
| split: validation | +0.0258 | left out | left out | 25 | 4.2 | left out | 0.56 | 0.90 | no verdict |
| block: 2016-2018 | +0.0605 | left out | left out | 35 | 5.8 | left out | 0.60 | 1.60 | no verdict |
| block: 2019-2021 | -0.0387 | left out | left out | 31 | 5.2 | left out | 0.55 | -0.56 | no verdict |
| block: 2022-2024 | +0.0175 | left out | left out | 23 | 3.8 | left out | 0.52 | 0.61 | no verdict |
| market: down | +0.1252 | left out | left out | 26 | 4.3 | left out | 0.85 | 3.46 | no verdict |
| market: up | -0.0307 | left out | left out | 63 | 10.5 | left out | 0.44 | -0.62 | no verdict |
| sector: Banks / Financials | -0.0717 | left out | left out | 89 | 14.8 | left out | 0.38 | -1.08 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.1666 | left out | left out | 44 | 7.3 | left out | 0.73 | 2.13 | no verdict |
| sector: General | -0.0014 | left out | left out | 32 | 5.3 | left out | 0.47 | -0.02 | no verdict |
| sector: Healthcare Services | +0.0384 | left out | left out | 77 | 12.8 | left out | 0.56 | 0.50 | no verdict |
| sector: Industrials / Materials | +0.0039 | left out | left out | 89 | 14.8 | left out | 0.56 | 0.07 | no verdict |
| sector: Real Estate / REITs | +0.0015 | left out | left out | 89 | 14.8 | left out | 0.54 | 0.02 | no verdict |
| sector: Retail / Consumer | +0.0110 | left out | left out | 89 | 14.8 | left out | 0.58 | 0.17 | no verdict |
| sector: Technology / Software | +0.0426 | left out | left out | 89 | 14.8 | left out | 0.57 | 0.76 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.1835 | left out | left out | 1 | 0.0 | left out | 0.00 | - | no verdict |
| sector-neutral | +0.0040 | left out | left out | 89 | 14.8 | left out | 0.64 | 0.09 | no verdict |
| size-neutral | +0.0082 | left out | left out | 89 | 14.8 | left out | 0.56 | 0.19 | no verdict |

Names left out of the sector-neutral figure: 178; of the size-neutral: 879.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0226 | left out | left out | 57 | 4.8 | left out | 0.65 | 0.36 | no verdict |
| split: validation | +0.0223 | left out | left out | 20 | 1.7 | left out | 0.60 | 0.96 | no verdict |
| block: 2016-2018 | +0.1085 | left out | left out | 35 | 2.9 | left out | 0.83 | 3.10 | no verdict |
| block: 2019-2021 | -0.0953 | left out | left out | 24 | 2.0 | left out | 0.42 | -1.27 | no verdict |
| block: 2022-2024 | +0.0127 | left out | left out | 18 | 1.5 | left out | 0.56 | 0.55 | no verdict |
| market: down | +0.1588 | left out | left out | 18 | 1.5 | left out | 0.89 | 4.26 | no verdict |
| market: up | -0.0190 | left out | left out | 59 | 4.9 | left out | 0.56 | -0.35 | no verdict |
| sector: Banks / Financials | -0.0951 | left out | left out | 77 | 6.4 | left out | 0.35 | -1.48 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.2233 | left out | left out | 42 | 3.5 | left out | 0.83 | 3.40 | no verdict |
| sector: General | +0.0467 | left out | left out | 22 | 1.8 | left out | 0.59 | 0.59 | no verdict |
| sector: Healthcare Services | +0.0675 | left out | left out | 65 | 5.4 | left out | 0.65 | 0.85 | no verdict |
| sector: Industrials / Materials | +0.0046 | left out | left out | 77 | 6.4 | left out | 0.57 | 0.08 | no verdict |
| sector: Real Estate / REITs | +0.0054 | left out | left out | 77 | 6.4 | left out | 0.60 | 0.07 | no verdict |
| sector: Retail / Consumer | +0.0160 | left out | left out | 77 | 6.4 | left out | 0.58 | 0.24 | no verdict |
| sector: Technology / Software | +0.0652 | left out | left out | 77 | 6.4 | left out | 0.70 | 0.99 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.1729 | left out | left out | 1 | 0.0 | left out | 0.00 | - | no verdict |
| sector-neutral | +0.0128 | left out | left out | 77 | 6.4 | left out | 0.66 | 0.27 | no verdict |
| size-neutral | +0.0105 | left out | left out | 77 | 6.4 | left out | 0.56 | 0.23 | no verdict |

Names left out of the sector-neutral figure: 154; of the size-neutral: 761.

## 9. Coverage

All: 39993 of 40400 name-months have a value (99.0%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6002 | 5945 | 99.1 |
| Biotech / Pharma | 1318 | 1308 | 99.2 |
| Energy | 1798 | 1777 | 98.8 |
| General | 1883 | 1864 | 99.0 |
| Healthcare Services | 2288 | 2267 | 99.1 |
| Industrials / Materials | 9806 | 9710 | 99.0 |
| Real Estate / REITs | 3693 | 3654 | 98.9 |
| Retail / Consumer | 6012 | 5957 | 99.1 |
| Technology / Software | 4630 | 4575 | 98.8 |
| Telecom / Media | 1093 | 1080 | 98.8 |
| Utilities | 1675 | 1656 | 98.9 |

Lowest months: 2016-01-04: 0.0%; 2016-12-01: 99.8%; 2017-06-01: 99.8%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 1 (2016-01).

Names the price door refused: 0 (no price file: 0; any other reason: 0).

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha -0.087% a hold; CMA -0.085; HML +0.032; Mkt-RF -0.181; Mom +0.187; RMW +0.050; SMB -0.261. R squared 0.696, 100 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

