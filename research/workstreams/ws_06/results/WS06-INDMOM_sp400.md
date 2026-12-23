# WS06-INDMOM on sp400

Workstream ws-06. Inputs: prices, sic_codes. Lag rule: the closes up to the as-of day, the prior month's last trading day; nothing later is handed over. Expected sign: 1. Reference: Moskowitz and Grinblatt (1999), Journal of Finance 54(4).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit 74c1de7fa00f6c7dadcd9102c7dd280afba8b358, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp400.parquet, SHA-256 1f62bbc887dbadd11e951d5b0f9fb68ad55b3369c8eeb78a1796f3994ac319b2; the run is on 40400 member months in 101 months.
The lab's table sic_codes was handed to the feature: universe_sp400.parquet, SHA-256 7b325239236baf2b846866965ba8a4c188e8641016ac762832440342f0853b34. A known limit: the SIC code is today's, applied to the past (registry WS00-L1): no free dated source of codes was found, so how many names changed industry in the window is not known.

## Registered, and the S&P 400's clause

Registry entry WS06-INDMOM (ws_06.yaml, at commit 74c1de7): tier A, predicted sign +1, noise seed 6000106.

**The S&P 400's clause (PROGRAM.md Section 6.4). On the predicted side: YES.** The headline mean rank IC at 21 trading days in this index is +0.0036; the feature's predicted sign is +1. For promotion PROGRAM.md Section 6.4 asks of the S&P 400 that the feature does not reverse: its headline mean IC is on the predicted side, judged by its sign; its bars are shown, and no verdict for promotion is taken from them.

The verdict at the registered tier is the S&P 500's alone: it is in the S&P 500's report, and none is given here. Promotion is that section's.

The FDR step's input is not given here: the FDR step's test is the entry's S&P 500 headline (PROGRAM.md Section 6.4): its input is in the S&P 500's report.

Run 1 of WS06-INDMOM in the sp400.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0036 | 0.24 | 0.24 | 94 | 94.0 | 1.99 | 2.07 | 0.55 | 0.08 | no verdict |
| 63 trading days | +0.0147 | left out | left out | 90 | 30.0 | left out | left out | 0.53 | 0.40 | no verdict |
| 126 trading days | +0.0230 | left out | left out | 83 | 13.8 | left out | left out | 0.51 | 0.59 | no verdict |
| 252 trading days | +0.0220 | left out | left out | 71 | 5.9 | left out | left out | 0.58 | 0.49 | no verdict |

In the S&P 400's report this table gives no verdict: the verdict at the registered tier is the S&P 500's alone (PROGRAM.md Section 6.4), and the S&P 400's clause is above.

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0076 at 21 trading days, t 0.50, 94 dates.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 6000106. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.24 | 1.99 | 2.07 (2.01 to 2.13) | 81.55% | 5.92% | 4000 | no |
| 21 | by split: discovery | 0.11 | 2.00 | 2.12 (2.05 to 2.20) | 92.12% | 6.28% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 0.28 | 2.04 | 2.15 (2.10 to 2.23) | 79.92% | 6.42% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 0.49 | 1.99 | 2.21 (2.16 to 2.29) | 67.45% | 8.08% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (29 dates) | 0.62 | 2.05 | 1.98 (1.92 to 2.08) | 53.70% | 4.50% | 4000 | no |
| 126 | the fixed offset (13 dates) | 0.75 | 2.18 | 2.16 (2.08 to 2.24) | 47.58% | 4.80% | 4000 | no |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.24 | 2.88 | 2.90 (2.84 to 2.99) | 82.10% | 0.53% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-10 | 29 | +0.0142 | 0.62 | 2.05 | no |
| 63 | 1 | 2016-08 | 31 | +0.0185 | 0.90 | - | no verdict |
| 63 | 2 | 2016-09 | 30 | +0.0111 | 0.43 | - | no verdict |
| 126 | 0 (fixed) | 2017-01 | 13 | +0.0244 | 0.75 | 2.18 | no |
| 126 | 1 | 2016-08 | 14 | +0.0286 | 0.73 | - | no verdict |
| 126 | 2 | 2016-09 | 14 | +0.0065 | 0.15 | - | no verdict |
| 126 | 3 | 2016-10 | 14 | +0.0393 | 1.02 | - | no verdict |
| 126 | 4 | 2016-11 | 15 | +0.0381 | 1.28 | - | no verdict |
| 126 | 5 | 2016-12 | 13 | -0.0014 | -0.03 | - | no verdict |
| 252 | 0 (fixed) | 2017-01 | 6 | +0.0698 | - | - | figures only |
| 252 | 1 | 2017-02 | 6 | +0.1051 | - | - | figures only |
| 252 | 2 | 2017-03 | 6 | +0.0808 | - | - | figures only |
| 252 | 3 | 2017-04 | 6 | +0.0555 | - | - | figures only |
| 252 | 4 | 2017-05 | 6 | -0.0125 | - | - | figures only |
| 252 | 5 | 2017-06 | 6 | -0.0572 | - | - | figures only |
| 252 | 6 | 2017-07 | 5 | -0.0087 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | -0.0487 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | -0.0125 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | -0.0093 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | +0.0356 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | +0.0615 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | +0.12 | -0.05 | -0.10 | +0.06 | -0.04 | -0.16 | no |
| 63 | -0.43 | +0.19 | -0.05 | +0.37 | -0.08 | +0.34 | no |
| 126 | -0.44 | -0.58 | +0.34 | +0.05 | +0.63 | +1.07 | no |
| 252 | -0.32 | -0.94 | -0.13 | +0.21 | +1.19 | +1.51 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 94 of 94 (the top fifth's edge: 91); at 63 trading days 90 of 90 (the top fifth's edge: 87); at 126 trading days 83 of 83 (the top fifth's edge: 80); at 252 trading days 71 of 71 (the top fifth's edge: 69). In those months the names of one value are put in order by ticker, so the ticker decides which of them are in which fifth: read the fifths and the top fifth's rows with that in mind. The rank IC gives equal values one rank and is not touched.

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | -0.04 | -0.29 | 94 | 94 |
| 63 | -0.08 | -0.87 | 90 | 90 |
| 126 | +0.63 | -1.00 | 83 | 83 |
| 252 | +1.19 | -2.69 | 71 | 71 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0036 |
| 63 | +0.0147 |
| 126 | +0.0230 |
| 252 | +0.0220 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.366. Cost drag at 20 basis points a side: 1.76% a year (at 10 basis points a side: 0.88% a year).

Months in which equal values cross the edge of the top fifth: 91 of 94.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0065 (t 0.49, Newey-West t 0.49, bar 1.99, 94 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.21, is shown beside it: no verdict is taken from it.
Measured on 94 months and 23862 name-months (254 names a month on average); the headline on 94 months and 30378 name-months (323 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0190 (90 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 90 months and 22824 name-months (254 names a month on average); the headline on 90 months and 29101 name-months (323 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0269 (83 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 83 months and 21019 name-months (253 names a month on average); the headline on 83 months and 26877 name-months (324 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0361 (71 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 71 months and 17898 name-months (252 names a month on average); the headline on 71 months and 23060 name-months (325 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0022 | 0.11 | 0.11 | 63 | 63.0 | 2.00 | 0.56 | 0.05 | the predicted sign: yes |
| split: validation | +0.0065 | 0.28 | 0.28 | 31 | 31.0 | 2.04 | 0.55 | 0.17 | the predicted sign: yes |
| block: 2016-2018 | +0.0064 | 0.20 | 0.20 | 29 | 29.0 | 2.05 | 0.55 | 0.13 | no verdict: no noise bar |
| block: 2019-2021 | -0.0004 | -0.02 | -0.02 | 36 | 36.0 | 2.03 | 0.56 | -0.01 | no verdict: no noise bar |
| block: 2022-2024 | +0.0059 | 0.24 | 0.24 | 29 | 29.0 | 2.05 | 0.55 | 0.15 | no verdict: no noise bar |
| market: down | +0.0342 | 1.55 | 1.55 | 40 | 40.0 | 2.02 | 0.65 | 0.85 | no verdict: no noise bar |
| market: up | -0.0190 | -0.92 | -0.92 | 54 | 54.0 | 2.01 | 0.48 | -0.43 | no verdict: no noise bar |
| sector: Banks / Financials | +0.0165 | 0.47 | 0.47 | 94 | 94.0 | 1.99 | 0.57 | 0.17 | no verdict: no noise bar |
| sector: Biotech / Pharma | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Energy | -0.0468 | -0.82 | -0.82 | 20 | 20.0 | 2.09 | 0.40 | -0.63 | no verdict: no noise bar |
| sector: General | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Healthcare Services | +0.0027 | 0.10 | 0.10 | 81 | 81.0 | 1.99 | 0.52 | 0.04 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0079 | 0.44 | 0.44 | 94 | 94.0 | 1.99 | 0.55 | 0.16 | no verdict: no noise bar |
| sector: Real Estate / REITs | -0.0294 | -0.54 | -0.54 | 21 | 21.0 | 2.09 | 0.43 | -0.41 | no verdict: no noise bar |
| sector: Retail / Consumer | -0.0460 | -1.68 | -1.68 | 94 | 94.0 | 1.99 | 0.45 | -0.60 | no verdict: no noise bar |
| sector: Technology / Software | -0.0050 | -0.20 | -0.20 | 94 | 94.0 | 1.99 | 0.51 | -0.07 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector-neutral | -0.0048 | -0.40 | -0.40 | 94 | 94.0 | 1.99 | 0.47 | -0.14 | no verdict: no noise bar |
| size-neutral | +0.0007 | 0.05 | 0.05 | 94 | 94.0 | 1.99 | 0.54 | 0.02 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 35; of the size-neutral: 499.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0292 | left out | left out | 61 | 20.3 | left out | 0.56 | 0.74 | no verdict |
| split: validation | -0.0159 | left out | left out | 29 | 9.7 | left out | 0.48 | -0.57 | no verdict |
| block: 2016-2018 | +0.0203 | left out | left out | 29 | 9.7 | left out | 0.52 | 0.54 | no verdict |
| block: 2019-2021 | +0.0304 | left out | left out | 34 | 11.3 | left out | 0.56 | 0.74 | no verdict |
| block: 2022-2024 | -0.0111 | left out | left out | 27 | 9.0 | left out | 0.52 | -0.40 | no verdict |
| market: down | +0.0212 | left out | left out | 34 | 11.3 | left out | 0.59 | 0.56 | no verdict |
| market: up | +0.0107 | left out | left out | 56 | 18.7 | left out | 0.50 | 0.30 | no verdict |
| sector: Banks / Financials | -0.0016 | left out | left out | 90 | 30.0 | left out | 0.44 | -0.02 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.0434 | left out | left out | 20 | 6.7 | left out | 0.45 | -0.50 | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | -0.0092 | left out | left out | 79 | 26.3 | left out | 0.47 | -0.13 | no verdict |
| sector: Industrials / Materials | +0.0315 | left out | left out | 90 | 30.0 | left out | 0.61 | 0.67 | no verdict |
| sector: Real Estate / REITs | +0.0055 | left out | left out | 19 | 6.3 | left out | 0.42 | 0.09 | no verdict |
| sector: Retail / Consumer | -0.0379 | left out | left out | 90 | 30.0 | left out | 0.44 | -0.47 | no verdict |
| sector: Technology / Software | -0.0012 | left out | left out | 90 | 30.0 | left out | 0.48 | -0.02 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | -0.0000 | left out | left out | 90 | 30.0 | left out | 0.49 | -0.00 | no verdict |
| size-neutral | +0.0103 | left out | left out | 90 | 30.0 | left out | 0.52 | 0.31 | no verdict |

Names left out of the sector-neutral figure: 28; of the size-neutral: 480.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0431 | left out | left out | 58 | 9.7 | left out | 0.53 | 1.02 | no verdict |
| split: validation | -0.0236 | left out | left out | 25 | 4.2 | left out | 0.44 | -0.90 | no verdict |
| block: 2016-2018 | +0.0137 | left out | left out | 29 | 4.8 | left out | 0.45 | 0.33 | no verdict |
| block: 2019-2021 | +0.0633 | left out | left out | 31 | 5.2 | left out | 0.58 | 1.50 | no verdict |
| block: 2022-2024 | -0.0195 | left out | left out | 23 | 3.8 | left out | 0.48 | -0.74 | no verdict |
| market: down | +0.0493 | left out | left out | 26 | 4.3 | left out | 0.54 | 1.20 | no verdict |
| market: up | +0.0110 | left out | left out | 57 | 9.5 | left out | 0.49 | 0.29 | no verdict |
| sector: Banks / Financials | -0.0002 | left out | left out | 83 | 13.8 | left out | 0.52 | -0.00 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.0476 | left out | left out | 20 | 3.3 | left out | 0.40 | -0.50 | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | -0.0109 | left out | left out | 74 | 12.3 | left out | 0.46 | -0.16 | no verdict |
| sector: Industrials / Materials | +0.0406 | left out | left out | 83 | 13.8 | left out | 0.64 | 0.92 | no verdict |
| sector: Real Estate / REITs | -0.0042 | left out | left out | 16 | 2.7 | left out | 0.56 | -0.06 | no verdict |
| sector: Retail / Consumer | -0.0301 | left out | left out | 83 | 13.8 | left out | 0.42 | -0.41 | no verdict |
| sector: Technology / Software | -0.0075 | left out | left out | 83 | 13.8 | left out | 0.52 | -0.14 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0010 | left out | left out | 83 | 13.8 | left out | 0.49 | 0.04 | no verdict |
| size-neutral | +0.0155 | left out | left out | 83 | 13.8 | left out | 0.52 | 0.44 | no verdict |

Names left out of the sector-neutral figure: 20; of the size-neutral: 443.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0328 | left out | left out | 51 | 4.2 | left out | 0.63 | 0.64 | no verdict |
| split: validation | -0.0053 | left out | left out | 20 | 1.7 | left out | 0.45 | -0.22 | no verdict |
| block: 2016-2018 | +0.0082 | left out | left out | 29 | 2.4 | left out | 0.59 | 0.17 | no verdict |
| block: 2019-2021 | +0.0478 | left out | left out | 24 | 2.0 | left out | 0.62 | 0.85 | no verdict |
| block: 2022-2024 | +0.0100 | left out | left out | 18 | 1.5 | left out | 0.50 | 0.50 | no verdict |
| market: down | +0.0274 | left out | left out | 18 | 1.5 | left out | 0.56 | 0.62 | no verdict |
| market: up | +0.0202 | left out | left out | 53 | 4.4 | left out | 0.58 | 0.44 | no verdict |
| sector: Banks / Financials | +0.0223 | left out | left out | 71 | 5.9 | left out | 0.55 | 0.25 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | -0.0884 | left out | left out | 20 | 1.7 | left out | 0.45 | -0.76 | no verdict |
| sector: General | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Healthcare Services | -0.0315 | left out | left out | 62 | 5.2 | left out | 0.50 | -0.42 | no verdict |
| sector: Industrials / Materials | +0.0249 | left out | left out | 71 | 5.9 | left out | 0.55 | 0.50 | no verdict |
| sector: Real Estate / REITs | -0.0648 | left out | left out | 9 | 1.0 | left out | 0.44 | -0.87 | no verdict |
| sector: Retail / Consumer | +0.0093 | left out | left out | 71 | 5.9 | left out | 0.56 | 0.13 | no verdict |
| sector: Technology / Software | +0.0470 | left out | left out | 71 | 5.9 | left out | 0.62 | 0.82 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0156 | left out | left out | 71 | 5.9 | left out | 0.61 | 0.52 | no verdict |
| size-neutral | +0.0167 | left out | left out | 71 | 5.9 | left out | 0.54 | 0.40 | no verdict |

Names left out of the sector-neutral figure: 12; of the size-neutral: 378.

## 9. Coverage

All: 30382 of 40400 name-months have a value (75.2%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6002 | 5347 | 89.1 |
| Biotech / Pharma | 1318 | 1175 | 89.2 |
| Energy | 1798 | 1347 | 74.9 |
| General | 1883 | 1305 | 69.3 |
| Healthcare Services | 2288 | 2081 | 91.0 |
| Industrials / Materials | 9806 | 6566 | 67.0 |
| Real Estate / REITs | 3693 | 3189 | 86.4 |
| Retail / Consumer | 6012 | 2949 | 49.1 |
| Technology / Software | 4630 | 4234 | 91.4 |
| Telecom / Media | 1093 | 648 | 59.3 |
| Utilities | 1675 | 1541 | 92.0 |

Lowest months: 2016-01-04: 0.0%; 2016-02-01: 0.0%; 2016-03-01: 0.0%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 7 (2016-01, 2016-02, 2016-03, 2016-04, 2016-05, 2016-06, 2016-07).

Names the price door refused: 0 (no price file: 0; any other reason: 0).

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha -0.066% a hold; CMA -0.323; HML +0.227; Mkt-RF -0.047; Mom +0.074; RMW +0.127; SMB -0.047. R squared 0.120, 94 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

