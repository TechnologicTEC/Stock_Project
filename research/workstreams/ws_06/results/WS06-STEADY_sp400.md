# WS06-STEADY on sp400

Workstream ws-06. Inputs: prices. Lag rule: the closes up to the as-of day, the prior month's last trading day; nothing later is handed over. Expected sign: 1. Reference: none: our own reading of Da, Gurun and Warachka (2014), Review of Financial Studies 27(7).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit aaaf4ddb495f7f6fec8a213dcad58696f0c98e4e, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp400.parquet, SHA-256 1f62bbc887dbadd11e951d5b0f9fb68ad55b3369c8eeb78a1796f3994ac319b2; the run is on 40400 member months in 101 months.

## Registered, and the S&P 400's clause

Registry entry WS06-STEADY (ws_06.yaml, at commit aaaf4dd): tier B, predicted sign +1, noise seed 6000112.

**The S&P 400's clause (PROGRAM.md Section 6.4). On the predicted side: YES. Clears both bars at 5%: NO.** The headline mean rank IC at 21 trading days in this index is +0.0063; the feature's predicted sign is +1. For promotion PROGRAM.md Section 6.4 asks of the S&P 400 that its headline clears both bars at 5%; or, with a reason registered before its run, that it does not reverse there (its headline mean IC is on the predicted side).

The verdict at the registered tier is the S&P 500's alone: it is in the S&P 500's report, and none is given here. Promotion is that section's.

The FDR step's input is not given here: the FDR step's test is the entry's S&P 500 headline (PROGRAM.md Section 6.4): its input is in the S&P 500's report.

Run 1 of WS06-STEADY in the sp400.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0063 | 0.36 | 0.36 | 88 | 88.0 | 1.99 | 2.16 | 0.56 | 0.13 | no verdict |
| 63 trading days | +0.0050 | left out | left out | 84 | 28.0 | left out | left out | 0.52 | 0.11 | no verdict |
| 126 trading days | +0.0086 | left out | left out | 77 | 12.8 | left out | left out | 0.56 | 0.21 | no verdict |
| 252 trading days | +0.0384 | left out | left out | 65 | 5.4 | left out | left out | 0.71 | 0.94 | no verdict |

In the S&P 400's report this table gives no verdict: the verdict at the registered tier is the S&P 500's alone (PROGRAM.md Section 6.4), and the S&P 400's clause is above.

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0082 at 21 trading days, t 0.47, 88 dates.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 6000112. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.36 | 1.99 | 2.16 (2.10 to 2.22) | 73.98% | 7.03% | 4000 | no |
| 21 | by split: discovery | -0.15 | 2.00 | 2.14 (2.07 to 2.21) | 89.92% | 6.48% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 0.89 | 2.04 | 2.20 (2.12 to 2.25) | 42.50% | 6.90% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 1.55 | 1.99 | 2.25 (2.18 to 2.32) | 17.70% | 8.18% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (27 dates) | 0.01 | 2.06 | 2.05 (2.00 to 2.11) | 98.98% | 4.95% | 4000 | no |
| 126 | the fixed offset (12 dates) | -0.93 | 2.20 | 2.05 (1.98 to 2.13) | 36.00% | 3.90% | 4000 | no |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.36 | 2.88 | 3.08 (3.02 to 3.17) | 74.20% | 0.92% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2017-04 | 27 | +0.0004 | 0.01 | 2.06 | no |
| 63 | 1 | 2017-02 | 29 | +0.0250 | 0.98 | - | no verdict |
| 63 | 2 | 2017-03 | 28 | -0.0113 | -0.38 | - | no verdict |
| 126 | 0 (fixed) | 2017-07 | 12 | -0.0268 | -0.93 | 2.20 | no |
| 126 | 1 | 2017-02 | 13 | +0.0237 | 0.65 | - | no verdict |
| 126 | 2 | 2017-03 | 13 | +0.0153 | 0.37 | - | no verdict |
| 126 | 3 | 2017-04 | 13 | +0.0510 | 1.08 | - | no verdict |
| 126 | 4 | 2017-05 | 14 | +0.0267 | 0.62 | - | no verdict |
| 126 | 5 | 2017-06 | 12 | -0.0468 | -1.16 | - | no verdict |
| 252 | 0 (fixed) | 2018-01 | 5 | +0.0444 | - | - | figures only |
| 252 | 1 | 2017-02 | 6 | +0.0729 | - | - | figures only |
| 252 | 2 | 2017-03 | 6 | +0.0544 | - | - | figures only |
| 252 | 3 | 2017-04 | 6 | +0.0879 | - | - | figures only |
| 252 | 4 | 2017-05 | 6 | +0.0956 | - | - | figures only |
| 252 | 5 | 2017-06 | 6 | +0.0370 | - | - | figures only |
| 252 | 6 | 2017-07 | 5 | +0.0293 | - | - | figures only |
| 252 | 7 | 2017-08 | 5 | +0.0242 | - | - | figures only |
| 252 | 8 | 2017-09 | 5 | -0.0265 | - | - | figures only |
| 252 | 9 | 2017-10 | 5 | -0.0058 | - | - | figures only |
| 252 | 10 | 2017-11 | 5 | +0.0077 | - | - | figures only |
| 252 | 11 | 2017-12 | 5 | +0.0093 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | +0.15 | -0.07 | -0.13 | +0.04 | +0.00 | -0.15 | no |
| 63 | +0.29 | -0.18 | -0.21 | +0.04 | +0.06 | -0.23 | no |
| 126 | +0.03 | +0.11 | +0.02 | +0.22 | -0.37 | -0.40 | no |
| 252 | -0.93 | +0.66 | -0.99 | +0.54 | +0.71 | +1.64 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 88 of 88 (the top fifth's edge: 67); at 63 trading days 84 of 84 (the top fifth's edge: 64); at 126 trading days 77 of 77 (the top fifth's edge: 58); at 252 trading days 65 of 65 (the top fifth's edge: 49). In those months the names of one value are put in order by ticker, so the ticker decides which of them are in which fifth: read the fifths and the top fifth's rows with that in mind. The rank IC gives equal values one rank and is not touched.

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.00 | -0.28 | 88 | 88 |
| 63 | +0.06 | -0.69 | 84 | 84 |
| 126 | -0.37 | -1.75 | 77 | 77 |
| 252 | +0.71 | -2.44 | 65 | 65 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0063 |
| 63 | +0.0050 |
| 126 | +0.0086 |
| 252 | +0.0384 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.228. Cost drag at 20 basis points a side: 1.09% a year (at 10 basis points a side: 0.55% a year).

Months in which equal values cross the edge of the top fifth: 68 of 88.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0152 (t 1.55, Newey-West t 1.55, bar 1.99, 88 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.25, is shown beside it: no verdict is taken from it.
Measured on 88 months and 27113 name-months (308 names a month on average); the headline on 88 months and 34867 name-months (396 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0152 (84 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 84 months and 25839 name-months (308 names a month on average); the headline on 84 months and 33278 name-months (396 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0208 (77 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 77 months and 23613 name-months (307 names a month on average); the headline on 77 months and 30497 name-months (396 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0507 (65 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 65 months and 19780 name-months (304 names a month on average); the headline on 65 months and 25717 name-months (396 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0033 | -0.15 | -0.15 | 57 | 57.0 | 2.00 | 0.51 | -0.07 | the predicted sign: no |
| split: validation | +0.0239 | 0.89 | 0.89 | 31 | 31.0 | 2.04 | 0.65 | 0.55 | the predicted sign: yes |
| block: 2017-2019 | -0.0018 | -0.07 | -0.07 | 35 | 35.0 | 2.03 | 0.49 | -0.04 | no verdict: no noise bar |
| block: 2020-2022 | -0.0012 | -0.05 | -0.05 | 36 | 36.0 | 2.03 | 0.56 | -0.03 | no verdict: no noise bar |
| block: 2023-2025 | +0.0388 | 0.92 | 0.92 | 17 | 17.0 | 2.12 | 0.71 | 0.77 | no verdict: no noise bar |
| market: down | +0.0890 | 4.16 | 4.16 | 38 | 38.0 | 2.03 | 0.74 | 2.34 | no verdict: no noise bar |
| market: up | -0.0566 | -2.54 | -2.54 | 50 | 50.0 | 2.01 | 0.42 | -1.24 | no verdict: no noise bar |
| sector: Banks / Financials | +0.0197 | 0.81 | 0.81 | 88 | 88.0 | 1.99 | 0.53 | 0.30 | no verdict: no noise bar |
| sector: Biotech / Pharma | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Energy | +0.0588 | 1.86 | 1.86 | 40 | 40.0 | 2.02 | 0.65 | 1.02 | no verdict: no noise bar |
| sector: General | -0.0323 | -0.70 | -0.70 | 32 | 32.0 | 2.04 | 0.47 | -0.43 | no verdict: no noise bar |
| sector: Healthcare Services | -0.0376 | -1.12 | -1.12 | 82 | 82.0 | 1.99 | 0.48 | -0.43 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0091 | 0.48 | 0.48 | 88 | 88.0 | 1.99 | 0.48 | 0.18 | no verdict: no noise bar |
| sector: Real Estate / REITs | +0.0553 | 2.07 | 2.07 | 88 | 88.0 | 1.99 | 0.57 | 0.76 | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0008 | 0.04 | 0.04 | 88 | 88.0 | 1.99 | 0.53 | 0.02 | no verdict: no noise bar |
| sector: Technology / Software | +0.0259 | 1.06 | 1.06 | 88 | 88.0 | 1.99 | 0.59 | 0.39 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector-neutral | +0.0120 | 0.83 | 0.83 | 88 | 88.0 | 1.99 | 0.57 | 0.31 | no verdict: no noise bar |
| size-neutral | +0.0034 | 0.25 | 0.25 | 88 | 88.0 | 1.99 | 0.57 | 0.09 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 176; of the size-neutral: 798.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0041 | left out | left out | 55 | 18.3 | left out | 0.49 | -0.09 | no verdict |
| split: validation | +0.0221 | left out | left out | 29 | 9.7 | left out | 0.59 | 0.53 | no verdict |
| block: 2017-2019 | +0.0181 | left out | left out | 35 | 11.7 | left out | 0.51 | 0.49 | no verdict |
| block: 2020-2022 | -0.0397 | left out | left out | 34 | 11.3 | left out | 0.44 | -0.82 | no verdict |
| block: 2023-2025 | +0.0758 | left out | left out | 15 | 5.0 | left out | 0.73 | 1.95 | no verdict |
| market: down | +0.0655 | left out | left out | 33 | 11.0 | left out | 0.67 | 1.91 | no verdict |
| market: up | -0.0342 | left out | left out | 51 | 17.0 | left out | 0.43 | -0.75 | no verdict |
| sector: Banks / Financials | +0.0280 | left out | left out | 84 | 28.0 | left out | 0.56 | 0.43 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.1161 | left out | left out | 38 | 12.7 | left out | 0.71 | 1.87 | no verdict |
| sector: General | +0.0387 | left out | left out | 29 | 9.7 | left out | 0.48 | 0.59 | no verdict |
| sector: Healthcare Services | -0.0182 | left out | left out | 80 | 26.7 | left out | 0.47 | -0.20 | no verdict |
| sector: Industrials / Materials | -0.0067 | left out | left out | 84 | 28.0 | left out | 0.50 | -0.14 | no verdict |
| sector: Real Estate / REITs | +0.0483 | left out | left out | 84 | 28.0 | left out | 0.61 | 0.69 | no verdict |
| sector: Retail / Consumer | -0.0066 | left out | left out | 84 | 28.0 | left out | 0.52 | -0.13 | no verdict |
| sector: Technology / Software | +0.0491 | left out | left out | 84 | 28.0 | left out | 0.61 | 0.89 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0151 | left out | left out | 84 | 28.0 | left out | 0.56 | 0.41 | no verdict |
| size-neutral | -0.0012 | left out | left out | 84 | 28.0 | left out | 0.58 | -0.04 | no verdict |

Names left out of the sector-neutral figure: 168; of the size-neutral: 763.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0075 | left out | left out | 52 | 8.7 | left out | 0.56 | -0.16 | no verdict |
| split: validation | +0.0419 | left out | left out | 25 | 4.2 | left out | 0.56 | 1.41 | no verdict |
| block: 2017-2019 | +0.0417 | left out | left out | 35 | 5.8 | left out | 0.63 | 1.28 | no verdict |
| block: 2020-2022 | -0.0669 | left out | left out | 31 | 5.2 | left out | 0.39 | -1.48 | no verdict |
| block: 2023-2025 | +0.1160 | left out | left out | 11 | 1.8 | left out | 0.82 | 5.26 | no verdict |
| market: down | +0.0420 | left out | left out | 26 | 4.3 | left out | 0.65 | 1.10 | no verdict |
| market: up | -0.0085 | left out | left out | 51 | 8.5 | left out | 0.51 | -0.20 | no verdict |
| sector: Banks / Financials | +0.0212 | left out | left out | 77 | 12.8 | left out | 0.58 | 0.35 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.1090 | left out | left out | 34 | 5.7 | left out | 0.65 | 2.02 | no verdict |
| sector: General | +0.0835 | left out | left out | 21 | 3.5 | left out | 0.71 | 1.67 | no verdict |
| sector: Healthcare Services | +0.0107 | left out | left out | 75 | 12.5 | left out | 0.55 | 0.12 | no verdict |
| sector: Industrials / Materials | -0.0079 | left out | left out | 77 | 12.8 | left out | 0.45 | -0.17 | no verdict |
| sector: Real Estate / REITs | +0.0575 | left out | left out | 77 | 12.8 | left out | 0.57 | 0.93 | no verdict |
| sector: Retail / Consumer | +0.0119 | left out | left out | 77 | 12.8 | left out | 0.51 | 0.28 | no verdict |
| sector: Technology / Software | +0.0785 | left out | left out | 77 | 12.8 | left out | 0.71 | 1.34 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0190 | left out | left out | 77 | 12.8 | left out | 0.66 | 0.55 | no verdict |
| size-neutral | +0.0007 | left out | left out | 77 | 12.8 | left out | 0.49 | 0.03 | no verdict |

Names left out of the sector-neutral figure: 154; of the size-neutral: 697.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0234 | left out | left out | 45 | 3.8 | left out | 0.67 | 0.52 | no verdict |
| split: validation | +0.0723 | left out | left out | 20 | 1.7 | left out | 0.80 | 2.60 | no verdict |
| block: 2017-2019 | +0.0869 | left out | left out | 35 | 2.9 | left out | 0.83 | 3.19 | no verdict |
| block: 2020-2022 | -0.0648 | left out | left out | 24 | 2.0 | left out | 0.46 | -1.49 | no verdict |
| block: 2023-2025 | +0.1687 | left out | left out | 6 | 1.0 | left out | 1.00 | 10.47 | no verdict |
| market: down | +0.1077 | left out | left out | 18 | 1.5 | left out | 0.83 | 2.99 | no verdict |
| market: up | +0.0119 | left out | left out | 47 | 3.9 | left out | 0.66 | 0.30 | no verdict |
| sector: Banks / Financials | +0.0345 | left out | left out | 65 | 5.4 | left out | 0.57 | 0.56 | no verdict |
| sector: Biotech / Pharma | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Energy | +0.1847 | left out | left out | 32 | 2.7 | left out | 0.84 | 4.14 | no verdict |
| sector: General | +0.1134 | left out | left out | 16 | 1.3 | left out | 0.75 | 1.97 | no verdict |
| sector: Healthcare Services | +0.0452 | left out | left out | 63 | 5.2 | left out | 0.62 | 0.47 | no verdict |
| sector: Industrials / Materials | +0.0098 | left out | left out | 65 | 5.4 | left out | 0.49 | 0.22 | no verdict |
| sector: Real Estate / REITs | +0.1060 | left out | left out | 65 | 5.4 | left out | 0.69 | 1.71 | no verdict |
| sector: Retail / Consumer | +0.0371 | left out | left out | 65 | 5.4 | left out | 0.62 | 0.99 | no verdict |
| sector: Technology / Software | +0.1187 | left out | left out | 65 | 5.4 | left out | 0.71 | 2.14 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector-neutral | +0.0453 | left out | left out | 65 | 5.4 | left out | 0.78 | 1.31 | no verdict |
| size-neutral | +0.0252 | left out | left out | 65 | 5.4 | left out | 0.57 | 0.93 | no verdict |

Names left out of the sector-neutral figure: 130; of the size-neutral: 588.

## 9. Coverage

All: 34871 of 40400 name-months have a value (86.3%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6002 | 5258 | 87.6 |
| Biotech / Pharma | 1318 | 1176 | 89.2 |
| Energy | 1798 | 1509 | 83.9 |
| General | 1883 | 1609 | 85.4 |
| Healthcare Services | 2288 | 2037 | 89.0 |
| Industrials / Materials | 9806 | 8469 | 86.4 |
| Real Estate / REITs | 3693 | 3163 | 85.6 |
| Retail / Consumer | 6012 | 5225 | 86.9 |
| Technology / Software | 4630 | 3896 | 84.1 |
| Telecom / Media | 1093 | 925 | 84.6 |
| Utilities | 1675 | 1428 | 85.3 |

Lowest months: 2016-01-04: 0.0%; 2016-02-01: 0.0%; 2016-03-01: 0.0%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 13 (2016-01, 2016-02, 2016-03, 2016-04, 2016-05, 2016-06, 2016-07, 2016-08, 2016-09, 2016-10, 2016-11, 2016-12, 2017-01).

Names the price door refused: 0 (no price file: 0; any other reason: 0).

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha -0.121% a hold; CMA -0.136; HML -0.115; Mkt-RF +0.007; Mom +0.337; RMW +0.062; SMB -0.131. R squared 0.663, 88 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

