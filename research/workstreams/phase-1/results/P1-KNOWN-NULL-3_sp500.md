# P1-KNOWN-NULL-3 on sp500

Workstream phase-1. Inputs: random numbers. Lag rule: none: pure noise, one number a name, drawn before any return is read. Expected sign: 1. Reference: none: a check of the harness (registry phase-1.yaml, P1-KNOWN-NULL-3).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit ef3384140a77b47545418d616daeecf56ae9272a, the working copy clean (checked before the run); engine tree 0a0be4787d8b, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.

## Registered, and the verdict at the registered tier

Registry entry P1-KNOWN-NULL-3 (phase-1.yaml, at commit ef33841): tier A, predicted sign +1, noise seed 214121501. It is registered as A HARNESS CHECK: a check of the tool, not a test of a signal, outside the FDR family and the count of tests.

**The verdict at the registered tier (Tier A, both bars at 5%): CLEARS BOTH BARS.** The headline rank IC at 21 trading days, on every month, held to both bars at 5%: t 2.80; Student's bar 1.98; noise bar 2.30, from 4000 sticky noise features.

The headline is judged in the S&P 500 (PROGRAM.md Section 6.4): this is the figure the tier's bar is asked of. Promotion is that section's: this verdict is one of the things it asks.

The FDR step's input (no verdict is taken from it): p = 0.0162, the larger of the Student's p (0.0061) and the share of the 20000 noise features at or beyond its |t| (0.0162). PROGRAM.md Section 6.4. This entry is a harness check: it is outside the FDR family, and its p goes to no FDR step.

Run 1 of P1-KNOWN-NULL-3 in the sp500.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0116 | 2.80 | 2.80 | 101 | 101.0 | 1.98 | 0.62 | 0.97 | yes |
| 63 trading days | +0.0219 | left out | left out | 97 | 32.3 | left out | 0.68 | 1.79 | no verdict |
| 126 trading days | +0.0299 | left out | left out | 90 | 15.0 | left out | 0.68 | 2.37 | no verdict |
| 252 trading days | +0.0420 | left out | left out | 78 | 6.5 | left out | 0.79 | 2.94 | no verdict |

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0121 at 21 trading days, t 2.95, 101 dates. The price-only door refused 6 name(s): ACE: no price file; DISCK: no price file; FOX: no price file; GOOG: no price file; NWS: no price file; UA: no price file.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 214121501. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 2.80 | 1.98 | 2.30 (2.25 to 2.39) | 1.62% | 9.00% | 4000 | yes |
| 21 | by split: discovery | 3.60 | 1.99 | 2.24 (2.17 to 2.34) | 0.20% | 7.83% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | -0.68 | 2.04 | 2.24 (2.16 to 2.31) | 54.23% | 6.98% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 2.69 | 1.98 | 2.44 (2.37 to 2.52) | 2.97% | 11.10% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (32 dates) | 3.68 | 2.04 | 2.30 (2.24 to 2.36) | 0.18% | 7.75% | 4000 | yes |
| 126 | the fixed offset (15 dates) | 2.89 | 2.14 | 2.15 (2.10 to 2.25) | 1.03% | 5.10% | 4000 | yes |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 2.80 | 2.87 | 3.30 (3.22 to 3.42) | 1.62% | 1.42% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | Its first month | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2016-01 | 32 | +0.0252 | 3.68 | 2.04 | yes |
| 63 | 1 | 2016-02 | 33 | +0.0213 | 2.83 | - | no verdict |
| 63 | 2 | 2016-03 | 32 | +0.0193 | 2.36 | - | no verdict |
| 126 | 0 (fixed) | 2016-01 | 15 | +0.0336 | 2.89 | 2.14 | yes |
| 126 | 1 | 2016-02 | 15 | +0.0312 | 2.52 | - | no verdict |
| 126 | 2 | 2016-03 | 15 | +0.0272 | 2.03 | - | no verdict |
| 126 | 3 | 2016-04 | 15 | +0.0324 | 3.44 | - | no verdict |
| 126 | 4 | 2016-05 | 16 | +0.0239 | 2.63 | - | no verdict |
| 126 | 5 | 2016-06 | 14 | +0.0313 | 2.40 | - | no verdict |
| 252 | 0 (fixed) | 2016-01 | 7 | +0.0543 | - | - | figures only |
| 252 | 1 | 2016-02 | 7 | +0.0412 | - | - | figures only |
| 252 | 2 | 2016-03 | 7 | +0.0412 | - | - | figures only |
| 252 | 3 | 2016-04 | 7 | +0.0312 | - | - | figures only |
| 252 | 4 | 2016-05 | 7 | +0.0289 | - | - | figures only |
| 252 | 5 | 2016-06 | 7 | +0.0342 | - | - | figures only |
| 252 | 6 | 2016-07 | 6 | +0.0356 | - | - | figures only |
| 252 | 7 | 2016-08 | 6 | +0.0417 | - | - | figures only |
| 252 | 8 | 2016-09 | 6 | +0.0483 | - | - | figures only |
| 252 | 9 | 2016-10 | 6 | +0.0510 | - | - | figures only |
| 252 | 10 | 2016-11 | 6 | +0.0495 | - | - | figures only |
| 252 | 11 | 2016-12 | 6 | +0.0505 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -0.13 | -0.01 | +0.06 | -0.02 | +0.11 | +0.24 | no |
| 63 | -0.41 | -0.10 | +0.25 | -0.07 | +0.33 | +0.75 | no |
| 126 | -0.84 | -0.16 | +0.55 | -0.32 | +0.76 | +1.59 | no |
| 252 | -1.61 | -0.65 | +1.14 | -0.77 | +1.88 | +3.49 | no |

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +0.11 | +0.01 | 101 | 101 |
| 63 | +0.33 | -0.04 | 97 | 97 |
| 126 | +0.76 | -0.07 | 90 | 90 |
| 252 | +1.88 | -0.56 | 78 | 78 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0116 |
| 63 | +0.0219 |
| 126 | +0.0299 |
| 252 | +0.0420 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.005. Cost drag at 10 basis points a side: 0.01% a year.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0138 (t 2.69, Newey-West t 2.69, bar 1.98, 99 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.44, is shown beside it: no verdict is taken from it.
Measured on 99 months and 36230 name-months (366 names a month on average); the headline on 101 months and 50493 name-months (500 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0250 (95 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 95 months and 34694 name-months (365 names a month on average); the headline on 97 months and 48483 name-months (500 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0331 (88 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 88 months and 32000 name-months (364 names a month on average); the headline on 90 months and 44973 name-months (500 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0464 (76 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 76 months and 27462 name-months (361 names a month on average); the headline on 78 months and 38960 name-months (499 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0185 | 3.60 | 3.60 | 70 | 70.0 | 1.99 | 0.69 | 1.49 | the predicted sign: yes |
| split: validation | -0.0041 | -0.68 | -0.68 | 31 | 31.0 | 2.04 | 0.48 | -0.42 | the predicted sign: no |
| block: 2016-2018 | +0.0151 | 2.20 | 2.20 | 36 | 36.0 | 2.03 | 0.69 | 1.27 | no verdict: no noise bar |
| block: 2019-2021 | +0.0179 | 2.25 | 2.25 | 36 | 36.0 | 2.03 | 0.64 | 1.30 | no verdict: no noise bar |
| block: 2022-2024 | -0.0005 | -0.09 | -0.09 | 29 | 29.0 | 2.05 | 0.52 | -0.06 | no verdict: no noise bar |
| market: down | +0.0041 | 0.68 | 0.68 | 36 | 36.0 | 2.03 | 0.67 | 0.39 | no verdict: no noise bar |
| market: up | +0.0158 | 2.90 | 2.90 | 65 | 65.0 | 2.00 | 0.60 | 1.24 | no verdict: no noise bar |
| sector: Banks / Financials | +0.0078 | 0.49 | 0.49 | 101 | 101.0 | 1.98 | 0.52 | 0.17 | no verdict: no noise bar |
| sector: Biotech / Pharma | +0.0387 | 1.78 | 1.78 | 101 | 101.0 | 1.98 | 0.56 | 0.61 | no verdict: no noise bar |
| sector: Energy | -0.0119 | -0.53 | -0.53 | 101 | 101.0 | 1.98 | 0.48 | -0.18 | no verdict: no noise bar |
| sector: General | +0.0337 | 1.84 | 1.84 | 101 | 101.0 | 1.98 | 0.59 | 0.63 | no verdict: no noise bar |
| sector: Healthcare Services | +0.0107 | 0.68 | 0.68 | 101 | 101.0 | 1.98 | 0.58 | 0.23 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0149 | 1.52 | 1.52 | 101 | 101.0 | 1.98 | 0.57 | 0.52 | no verdict: no noise bar |
| sector: Real Estate / REITs | +0.0350 | 1.33 | 1.33 | 101 | 101.0 | 1.98 | 0.55 | 0.46 | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0031 | 0.31 | 0.31 | 101 | 101.0 | 1.98 | 0.55 | 0.11 | no verdict: no noise bar |
| sector: Technology / Software | +0.0001 | 0.01 | 0.01 | 101 | 101.0 | 1.98 | 0.44 | 0.00 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | +0.0068 | 0.38 | 0.38 | 101 | 101.0 | 1.98 | 0.54 | 0.13 | no verdict: no noise bar |
| sector-neutral | +0.0120 | 2.67 | 2.67 | 101 | 101.0 | 1.98 | 0.61 | 0.92 | no verdict: no noise bar |
| size-neutral | +0.0120 | 2.75 | 2.75 | 100 | 100.0 | 1.98 | 0.57 | 0.95 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 70; of the size-neutral: 1454.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0320 | left out | left out | 68 | 22.7 | left out | 0.79 | 2.62 | no verdict |
| split: validation | -0.0017 | left out | left out | 29 | 9.7 | left out | 0.41 | -0.18 | no verdict |
| block: 2016-2018 | +0.0268 | left out | left out | 36 | 12.0 | left out | 0.75 | 2.29 | no verdict |
| block: 2019-2021 | +0.0331 | left out | left out | 34 | 11.3 | left out | 0.79 | 2.43 | no verdict |
| block: 2022-2024 | +0.0014 | left out | left out | 27 | 9.0 | left out | 0.44 | 0.15 | no verdict |
| market: down | +0.0116 | left out | left out | 28 | 9.3 | left out | 0.57 | 0.88 | no verdict |
| market: up | +0.0261 | left out | left out | 69 | 23.0 | left out | 0.72 | 2.22 | no verdict |
| sector: Banks / Financials | +0.0242 | left out | left out | 97 | 32.3 | left out | 0.53 | 0.55 | no verdict |
| sector: Biotech / Pharma | +0.0623 | left out | left out | 97 | 32.3 | left out | 0.61 | 1.08 | no verdict |
| sector: Energy | -0.0061 | left out | left out | 97 | 32.3 | left out | 0.52 | -0.10 | no verdict |
| sector: General | +0.0351 | left out | left out | 97 | 32.3 | left out | 0.49 | 0.59 | no verdict |
| sector: Healthcare Services | +0.0369 | left out | left out | 97 | 32.3 | left out | 0.59 | 0.87 | no verdict |
| sector: Industrials / Materials | +0.0208 | left out | left out | 97 | 32.3 | left out | 0.61 | 0.72 | no verdict |
| sector: Real Estate / REITs | +0.0426 | left out | left out | 97 | 32.3 | left out | 0.53 | 0.54 | no verdict |
| sector: Retail / Consumer | +0.0136 | left out | left out | 97 | 32.3 | left out | 0.59 | 0.39 | no verdict |
| sector: Technology / Software | -0.0115 | left out | left out | 97 | 32.3 | left out | 0.47 | -0.31 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0054 | left out | left out | 97 | 32.3 | left out | 0.48 | -0.12 | no verdict |
| sector-neutral | +0.0190 | left out | left out | 97 | 32.3 | left out | 0.61 | 1.34 | no verdict |
| size-neutral | +0.0205 | left out | left out | 96 | 32.0 | left out | 0.68 | 1.64 | no verdict |

Names left out of the sector-neutral figure: 68; of the size-neutral: 1423.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0428 | left out | left out | 65 | 10.8 | left out | 0.82 | 3.66 | no verdict |
| split: validation | -0.0038 | left out | left out | 25 | 4.2 | left out | 0.32 | -0.42 | no verdict |
| block: 2016-2018 | +0.0381 | left out | left out | 36 | 6.0 | left out | 0.81 | 3.63 | no verdict |
| block: 2019-2021 | +0.0433 | left out | left out | 31 | 5.2 | left out | 0.77 | 3.11 | no verdict |
| block: 2022-2024 | -0.0012 | left out | left out | 23 | 3.8 | left out | 0.35 | -0.13 | no verdict |
| market: down | +0.0188 | left out | left out | 19 | 3.2 | left out | 0.53 | 1.37 | no verdict |
| market: up | +0.0328 | left out | left out | 71 | 11.8 | left out | 0.72 | 2.69 | no verdict |
| sector: Banks / Financials | +0.0388 | left out | left out | 90 | 15.0 | left out | 0.59 | 0.84 | no verdict |
| sector: Biotech / Pharma | +0.0979 | left out | left out | 90 | 15.0 | left out | 0.63 | 1.71 | no verdict |
| sector: Energy | +0.0104 | left out | left out | 90 | 15.0 | left out | 0.51 | 0.21 | no verdict |
| sector: General | +0.0197 | left out | left out | 90 | 15.0 | left out | 0.51 | 0.34 | no verdict |
| sector: Healthcare Services | +0.0361 | left out | left out | 90 | 15.0 | left out | 0.60 | 0.87 | no verdict |
| sector: Industrials / Materials | +0.0305 | left out | left out | 90 | 15.0 | left out | 0.67 | 1.22 | no verdict |
| sector: Real Estate / REITs | +0.0488 | left out | left out | 90 | 15.0 | left out | 0.58 | 0.63 | no verdict |
| sector: Retail / Consumer | +0.0210 | left out | left out | 90 | 15.0 | left out | 0.58 | 0.54 | no verdict |
| sector: Technology / Software | -0.0169 | left out | left out | 90 | 15.0 | left out | 0.43 | -0.55 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0085 | left out | left out | 90 | 15.0 | left out | 0.41 | -0.23 | no verdict |
| sector-neutral | +0.0249 | left out | left out | 90 | 15.0 | left out | 0.68 | 1.64 | no verdict |
| size-neutral | +0.0279 | left out | left out | 89 | 14.8 | left out | 0.69 | 2.30 | no verdict |

Names left out of the sector-neutral figure: 65; of the size-neutral: 1371.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | +0.0606 | left out | left out | 58 | 4.8 | left out | 0.93 | 5.14 | no verdict |
| split: validation | -0.0118 | left out | left out | 20 | 1.7 | left out | 0.40 | -1.38 | no verdict |
| block: 2016-2018 | +0.0549 | left out | left out | 36 | 3.0 | left out | 0.97 | 6.46 | no verdict |
| block: 2019-2021 | +0.0594 | left out | left out | 24 | 2.0 | left out | 0.79 | 3.27 | no verdict |
| block: 2022-2024 | -0.0068 | left out | left out | 18 | 1.5 | left out | 0.44 | -0.89 | no verdict |
| market: down | +0.0174 | left out | left out | 13 | 1.1 | left out | 0.46 | 0.91 | no verdict |
| market: up | +0.0469 | left out | left out | 65 | 5.4 | left out | 0.86 | 3.64 | no verdict |
| sector: Banks / Financials | +0.0700 | left out | left out | 78 | 6.5 | left out | 0.63 | 1.52 | no verdict |
| sector: Biotech / Pharma | +0.1475 | left out | left out | 78 | 6.5 | left out | 0.69 | 2.39 | no verdict |
| sector: Energy | +0.0354 | left out | left out | 78 | 6.5 | left out | 0.60 | 0.82 | no verdict |
| sector: General | +0.0184 | left out | left out | 78 | 6.5 | left out | 0.44 | 0.47 | no verdict |
| sector: Healthcare Services | +0.0353 | left out | left out | 78 | 6.5 | left out | 0.62 | 0.81 | no verdict |
| sector: Industrials / Materials | +0.0433 | left out | left out | 78 | 6.5 | left out | 0.64 | 1.85 | no verdict |
| sector: Real Estate / REITs | +0.0539 | left out | left out | 78 | 6.5 | left out | 0.54 | 0.64 | no verdict |
| sector: Retail / Consumer | +0.0237 | left out | left out | 78 | 6.5 | left out | 0.53 | 0.63 | no verdict |
| sector: Technology / Software | -0.0195 | left out | left out | 78 | 6.5 | left out | 0.41 | -0.86 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0011 | left out | left out | 78 | 6.5 | left out | 0.50 | -0.04 | no verdict |
| sector-neutral | +0.0335 | left out | left out | 78 | 6.5 | left out | 0.62 | 1.94 | no verdict |
| size-neutral | +0.0388 | left out | left out | 77 | 6.4 | left out | 0.83 | 2.90 | no verdict |

Names left out of the sector-neutral figure: 58; of the size-neutral: 1274.

## 9. Coverage

All: 50953 of 50953 name-months have a value (100.0%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6327 | 6327 | 100.0 |
| Biotech / Pharma | 2683 | 2683 | 100.0 |
| Energy | 2698 | 2698 | 100.0 |
| General | 2309 | 2309 | 100.0 |
| Healthcare Services | 3307 | 3307 | 100.0 |
| Industrials / Materials | 10102 | 10102 | 100.0 |
| Real Estate / REITs | 3074 | 3074 | 100.0 |
| Retail / Consumer | 8684 | 8684 | 100.0 |
| Technology / Software | 6925 | 6925 | 100.0 |
| Telecom / Media | 1695 | 1695 | 100.0 |
| Utilities | 3002 | 3002 | 100.0 |

Lowest months: 2016-01-04: 100.0%; 2016-02-01: 100.0%; 2016-03-01: 100.0%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 0.

Names the price door refused: 6 (no price file: 6; any other reason: 0). ACE: no price file. DISCK: no price file. FOX: no price file. GOOG: no price file. NWS: no price file. UA: no price file.

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha +0.111% a hold; CMA -0.040; HML -0.027; Mkt-RF -0.008; Mom +0.007; RMW -0.005; SMB -0.048. R squared 0.236, 101 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

