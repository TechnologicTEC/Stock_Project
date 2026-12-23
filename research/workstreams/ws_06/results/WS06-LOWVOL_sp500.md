# WS06-LOWVOL on sp500

Workstream ws-06. Inputs: prices. Lag rule: the closes up to the as-of day, the prior month's last trading day; nothing later is handed over. Expected sign: 1. Reference: Baker, Bradley and Wurgler (2011), Financial Analysts Journal 67(1).
Months 2016-01 to 2024-05 (101). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.
Run from commit 41fadc0515db33cf41173aa33771523275fe64cf, the working copy clean (checked before the run); engine tree 975364f59770, on the pinned engine: yes; uncommitted changes in the engine: no, in the lab's code: no.
Membership table: membership_monthly_sp500.parquet, SHA-256 ce1b48fe9a4d7c7bc93e998e4996bdfa8938cb9227f1fa1b97a30e949a549e49; the run is on 50953 member months in 101 months.

## Registered, and the verdict at the registered tier

Registry entry WS06-LOWVOL (ws_06.yaml, at commit 41fadc0): tier A, predicted sign +1, noise seed 6000102.

**The verdict at the registered tier (Tier A, both bars at 5%): NOT SHOWN.** The headline rank IC at 21 trading days, on every month, held to both bars at 5%: t 0.45; Student's bar 1.99; noise bar 2.18, from 4000 sticky noise features.

The headline is judged in the S&P 500 (PROGRAM.md Section 6.4): this is the figure the tier's bar is asked of. Promotion is that section's: this verdict is one of the things it asks.

The FDR step's input (no verdict is taken from it): p = 0.6808, the larger of the Student's p (0.6529) and the share of the 20000 noise features at or beyond its |t| (0.6808). PROGRAM.md Section 6.4.

Run 1 of WS06-LOWVOL in the sp500.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Noise bar | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.0126 | 0.45 | 0.45 | 88 | 88.0 | 1.99 | 2.18 | 0.55 | 0.17 | no |
| 63 trading days | -0.0051 | left out | left out | 84 | 28.0 | left out | left out | 0.58 | -0.07 | no verdict |
| 126 trading days | -0.0062 | left out | left out | 77 | 12.8 | left out | left out | 0.49 | -0.08 | no verdict |
| 252 trading days | -0.0092 | left out | left out | 65 | 5.4 | left out | left out | 0.49 | -0.12 | no verdict |

Price-only, beside the total-return headline (a figure, no verdict): mean rank IC +0.0096 at 21 trading days, t 0.35, 88 dates. The price-only door refused 6 name(s): ACE: no price file; DISCK: no price file; FOX: no price file; GOOG: no price file; NWS: no price file; UA: no price file.
The headline rank IC at the hold of one step, on the same months, names and values, with each return read from the split-adjusted closes (no dividends): a figure beside the total-return headline, with no bar and no verdict (the owner, 14 Dec 2026, his ruling 1.2).

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G8; the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is 6000102. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.45 | 1.99 | 2.18 (2.11 to 2.28) | 68.40% | 7.25% | 4000 | no |
| 21 | by split: discovery | -0.15 | 2.00 | 2.19 (2.13 to 2.24) | 89.80% | 7.25% | 4000 | no verdict from it: judged by its sign |
| 21 | by split: validation | 0.95 | 2.04 | 2.20 (2.14 to 2.27) | 39.60% | 6.95% | 4000 | no verdict from it: judged by its sign |
| 21 | incremental | 0.29 | 1.99 | 2.27 (2.21 to 2.36) | 80.45% | 8.80% | 4000 | no verdict from it: judged by its sign |
| 63 | the fixed offset (27 dates) | -0.57 | 2.06 | 2.20 (2.13 to 2.26) | 60.15% | 6.70% | 4000 | no |
| 126 | the fixed offset (12 dates) | -0.52 | 2.20 | 2.14 (2.09 to 2.21) | 61.25% | 4.35% | 4000 | no |

The rows PROGRAM.md Section 6.4 judges by their sign at the hold of one step (by split, discovery and validation; the incremental IC) are each judged by its sign; the row's Student's bar and its own noise bar, made from the same sticky noise features scored as the row is (gate P1-G9), are shown beside it and no verdict is taken from them. The rows are those the promotion rules of PROGRAM.md Section 6.4 name; a row's mean IC and what its sign reads are in its own table, and what promotion asks of it is that section's.

### Tier B: both bars at 0.5%

PROGRAM.md Section 6.4, Tier B: the headline at the hold of one step is held to both bars at 0.5%: the exact two-sided 0.5% Student's t at the effective dates less one, and the |t| that 0.5% of the sticky noise features are beyond on the same names, months and returns (gate P1-G10). The 5% verdict above is not changed by it.

| Holding period | Judged on | t | Student's bar at 0.5% | Noise bar at 0.5% | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both at 0.5% |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | 0.45 | 2.88 | 3.10 (3.04 to 3.18) | 68.08% | 0.96% | 20000 | no |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact Student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2016-01. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | First month with a value | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2017-04 | 27 | -0.0287 | -0.57 | 2.06 | no |
| 63 | 1 | 2017-02 | 29 | +0.0009 | 0.02 | - | no verdict |
| 63 | 2 | 2017-03 | 28 | +0.0115 | 0.24 | - | no verdict |
| 126 | 0 (fixed) | 2017-07 | 12 | -0.0378 | -0.52 | 2.20 | no |
| 126 | 1 | 2017-02 | 13 | +0.0246 | 0.36 | - | no verdict |
| 126 | 2 | 2017-03 | 13 | +0.0296 | 0.36 | - | no verdict |
| 126 | 3 | 2017-04 | 13 | -0.0215 | -0.28 | - | no verdict |
| 126 | 4 | 2017-05 | 14 | +0.0066 | 0.10 | - | no verdict |
| 126 | 5 | 2017-06 | 12 | -0.0448 | -0.60 | - | no verdict |
| 252 | 0 (fixed) | 2018-01 | 5 | +0.0570 | - | - | figures only |
| 252 | 1 | 2017-02 | 6 | +0.0670 | - | - | figures only |
| 252 | 2 | 2017-03 | 6 | +0.0277 | - | - | figures only |
| 252 | 3 | 2017-04 | 6 | -0.0261 | - | - | figures only |
| 252 | 4 | 2017-05 | 6 | -0.0250 | - | - | figures only |
| 252 | 5 | 2017-06 | 6 | -0.0654 | - | - | figures only |
| 252 | 6 | 2017-07 | 5 | -0.0903 | - | - | figures only |
| 252 | 7 | 2017-08 | 5 | -0.0649 | - | - | figures only |
| 252 | 8 | 2017-09 | 5 | -0.0890 | - | - | figures only |
| 252 | 9 | 2017-10 | 5 | -0.0700 | - | - | figures only |
| 252 | 10 | 2017-11 | 5 | +0.0983 | - | - | figures only |
| 252 | 11 | 2017-12 | 5 | +0.0657 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 101; 63: 97 (dropped: {'crosses into validation': 2, 'crosses into lockbox': 2}); 126: 90 (dropped: {'crosses into validation': 5, 'crosses into lockbox': 6}); 252: 78 (dropped: {'crosses into validation': 12, 'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | +0.17 | +0.01 | +0.00 | -0.11 | -0.07 | -0.24 | no |
| 63 | +0.61 | +0.18 | -0.01 | -0.21 | -0.57 | -1.17 | falling |
| 126 | +1.30 | +0.54 | -0.10 | -0.39 | -1.35 | -2.65 | falling |
| 252 | +3.64 | +0.94 | -0.63 | -0.47 | -3.49 | -7.13 | no |

Months in which equal values cross the edge of a fifth: at 21 trading days 0 of 88 (the top fifth's edge: 0); at 63 trading days 0 of 84 (the top fifth's edge: 0); at 126 trading days 0 of 77 (the top fifth's edge: 0); at 252 trading days 0 of 65 (the top fifth's edge: 0).

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | -0.07 | -0.22 | 88 | 88 |
| 63 | -0.57 | -1.07 | 84 | 84 |
| 126 | -1.35 | -2.33 | 77 | 77 |
| 252 | -3.49 | -6.18 | 65 | 65 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.0126 |
| 63 | -0.0051 |
| 126 | -0.0062 |
| 252 | -0.0092 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.075. Cost drag at 10 basis points a side: 0.18% a year.

Months in which equal values cross the edge of the top fifth: 0 of 88.

## 7. Incremental value

21 trading days, beyond valuation, growth, profitability, momentum: mean IC +0.0066 (t 0.29, Newey-West t 0.29, bar 1.99, 88 dates). In the predicted direction: yes (the feature's predicted sign: positive). Its own noise bar, 2.27, is shown beside it: no verdict is taken from it.
Measured on 88 months and 32272 name-months (367 names a month on average); the headline on 88 months and 43722 name-months (497 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
63 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0144 (84 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 84 months and 30744 name-months (366 names a month on average); the headline on 84 months and 41727 name-months (497 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
126 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0210 (77 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 77 months and 28060 name-months (364 names a month on average); the headline on 77 months and 38235 name-months (497 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.
252 trading days, beyond valuation, growth, profitability, momentum: mean IC -0.0354 (65 dates; the platform's t and the Newey-West t are left out: they are in the result file).
Measured on 65 months and 23547 name-months (362 names a month on average); the headline on 65 months and 32267 name-months (496 names a month on average). A name that lacks any of the controls is left out of this row; nothing is filled in.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0052 | -0.15 | -0.15 | 57 | 57.0 | 2.00 | 0.51 | -0.07 | the predicted sign: no |
| split: validation | +0.0455 | 0.95 | 0.95 | 31 | 31.0 | 2.04 | 0.61 | 0.59 | the predicted sign: yes |
| block: 2017-2019 | +0.0337 | 0.91 | 0.91 | 35 | 35.0 | 2.03 | 0.54 | 0.53 | no verdict: no noise bar |
| block: 2020-2022 | +0.0023 | 0.05 | 0.05 | 36 | 36.0 | 2.03 | 0.58 | 0.03 | no verdict: no noise bar |
| block: 2023-2025 | -0.0089 | -0.13 | -0.13 | 17 | 17.0 | 2.12 | 0.47 | -0.11 | no verdict: no noise bar |
| market: down | +0.1967 | 5.99 | 5.99 | 32 | 32.0 | 2.04 | 0.88 | 3.67 | no verdict: no noise bar |
| market: up | -0.0926 | -2.86 | -2.86 | 56 | 56.0 | 2.00 | 0.36 | -1.32 | no verdict: no noise bar |
| sector: Banks / Financials | +0.0443 | 1.08 | 1.08 | 88 | 88.0 | 1.99 | 0.55 | 0.40 | no verdict: no noise bar |
| sector: Biotech / Pharma | +0.0869 | 2.80 | 2.80 | 88 | 88.0 | 1.99 | 0.66 | 1.03 | no verdict: no noise bar |
| sector: Energy | +0.0267 | 0.67 | 0.67 | 88 | 88.0 | 1.99 | 0.53 | 0.25 | no verdict: no noise bar |
| sector: General | +0.0318 | 1.03 | 1.03 | 88 | 88.0 | 1.99 | 0.57 | 0.38 | no verdict: no noise bar |
| sector: Healthcare Services | -0.0067 | -0.25 | -0.25 | 88 | 88.0 | 1.99 | 0.45 | -0.09 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.0200 | 0.73 | 0.73 | 88 | 88.0 | 1.99 | 0.58 | 0.27 | no verdict: no noise bar |
| sector: Real Estate / REITs | -0.0297 | -0.87 | -0.87 | 88 | 88.0 | 1.99 | 0.48 | -0.32 | no verdict: no noise bar |
| sector: Retail / Consumer | +0.0208 | 0.60 | 0.60 | 88 | 88.0 | 1.99 | 0.57 | 0.22 | no verdict: no noise bar |
| sector: Technology / Software | -0.0006 | -0.02 | -0.02 | 88 | 88.0 | 1.99 | 0.51 | -0.01 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | -0.0497 | -1.50 | -1.50 | 88 | 88.0 | 1.99 | 0.41 | -0.56 | no verdict: no noise bar |
| sector-neutral | +0.0152 | 0.62 | 0.62 | 88 | 88.0 | 1.99 | 0.55 | 0.23 | no verdict: no noise bar |
| size-neutral | +0.0076 | 0.28 | 0.28 | 88 | 88.0 | 1.99 | 0.53 | 0.10 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 57; of the size-neutral: 792.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0086 | left out | left out | 55 | 18.3 | left out | 0.60 | -0.11 | no verdict |
| split: validation | +0.0016 | left out | left out | 29 | 9.7 | left out | 0.55 | 0.02 | no verdict |
| block: 2017-2019 | +0.0686 | left out | left out | 35 | 11.7 | left out | 0.69 | 1.19 | no verdict |
| block: 2020-2022 | -0.0608 | left out | left out | 34 | 11.3 | left out | 0.56 | -0.71 | no verdict |
| block: 2023-2025 | -0.0507 | left out | left out | 15 | 5.0 | left out | 0.40 | -0.74 | no verdict |
| market: down | +0.1747 | left out | left out | 27 | 9.0 | left out | 0.93 | 3.86 | no verdict |
| market: up | -0.0903 | left out | left out | 57 | 19.0 | left out | 0.42 | -1.27 | no verdict |
| sector: Banks / Financials | +0.0427 | left out | left out | 84 | 28.0 | left out | 0.58 | 0.39 | no verdict |
| sector: Biotech / Pharma | +0.1263 | left out | left out | 84 | 28.0 | left out | 0.70 | 1.53 | no verdict |
| sector: Energy | +0.0511 | left out | left out | 84 | 28.0 | left out | 0.61 | 0.47 | no verdict |
| sector: General | +0.0460 | left out | left out | 84 | 28.0 | left out | 0.56 | 0.60 | no verdict |
| sector: Healthcare Services | -0.0425 | left out | left out | 84 | 28.0 | left out | 0.44 | -0.60 | no verdict |
| sector: Industrials / Materials | +0.0132 | left out | left out | 84 | 28.0 | left out | 0.62 | 0.18 | no verdict |
| sector: Real Estate / REITs | -0.0817 | left out | left out | 84 | 28.0 | left out | 0.43 | -0.92 | no verdict |
| sector: Retail / Consumer | -0.0021 | left out | left out | 84 | 28.0 | left out | 0.52 | -0.02 | no verdict |
| sector: Technology / Software | +0.0024 | left out | left out | 84 | 28.0 | left out | 0.50 | 0.04 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0812 | left out | left out | 84 | 28.0 | left out | 0.40 | -0.95 | no verdict |
| sector-neutral | +0.0090 | left out | left out | 84 | 28.0 | left out | 0.60 | 0.14 | no verdict |
| size-neutral | -0.0145 | left out | left out | 84 | 28.0 | left out | 0.54 | -0.21 | no verdict |

Names left out of the sector-neutral figure: 55; of the size-neutral: 762.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0142 | left out | left out | 52 | 8.7 | left out | 0.52 | -0.17 | no verdict |
| split: validation | +0.0105 | left out | left out | 25 | 4.2 | left out | 0.44 | 0.20 | no verdict |
| block: 2017-2019 | +0.1082 | left out | left out | 35 | 5.8 | left out | 0.66 | 2.16 | no verdict |
| block: 2020-2022 | -0.1099 | left out | left out | 31 | 5.2 | left out | 0.42 | -1.20 | no verdict |
| block: 2023-2025 | -0.0775 | left out | left out | 11 | 1.8 | left out | 0.18 | -2.50 | no verdict |
| market: down | +0.1798 | left out | left out | 19 | 3.2 | left out | 0.79 | 4.07 | no verdict |
| market: up | -0.0671 | left out | left out | 58 | 9.7 | left out | 0.40 | -0.91 | no verdict |
| sector: Banks / Financials | +0.0980 | left out | left out | 77 | 12.8 | left out | 0.70 | 0.91 | no verdict |
| sector: Biotech / Pharma | +0.1981 | left out | left out | 77 | 12.8 | left out | 0.81 | 3.01 | no verdict |
| sector: Energy | +0.1060 | left out | left out | 77 | 12.8 | left out | 0.69 | 1.08 | no verdict |
| sector: General | +0.0823 | left out | left out | 77 | 12.8 | left out | 0.62 | 1.04 | no verdict |
| sector: Healthcare Services | -0.0488 | left out | left out | 77 | 12.8 | left out | 0.43 | -0.68 | no verdict |
| sector: Industrials / Materials | +0.0310 | left out | left out | 77 | 12.8 | left out | 0.68 | 0.41 | no verdict |
| sector: Real Estate / REITs | -0.1403 | left out | left out | 77 | 12.8 | left out | 0.34 | -1.68 | no verdict |
| sector: Retail / Consumer | -0.0030 | left out | left out | 77 | 12.8 | left out | 0.49 | -0.03 | no verdict |
| sector: Technology / Software | +0.0039 | left out | left out | 77 | 12.8 | left out | 0.55 | 0.06 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.1064 | left out | left out | 77 | 12.8 | left out | 0.40 | -1.13 | no verdict |
| sector-neutral | +0.0202 | left out | left out | 77 | 12.8 | left out | 0.57 | 0.30 | no verdict |
| size-neutral | -0.0193 | left out | left out | 77 | 12.8 | left out | 0.47 | -0.28 | no verdict |

Names left out of the sector-neutral figure: 52; of the size-neutral: 711.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: discovery | -0.0048 | left out | left out | 45 | 3.8 | left out | 0.53 | -0.05 | no verdict |
| split: validation | -0.0191 | left out | left out | 20 | 1.7 | left out | 0.40 | -0.46 | no verdict |
| block: 2017-2019 | +0.1293 | left out | left out | 35 | 2.9 | left out | 0.69 | 2.52 | no verdict |
| block: 2020-2022 | -0.1919 | left out | left out | 24 | 2.0 | left out | 0.29 | -2.28 | no verdict |
| block: 2023-2025 | -0.0865 | left out | left out | 6 | 1.0 | left out | 0.17 | -3.49 | no verdict |
| market: down | +0.1333 | left out | left out | 13 | 1.1 | left out | 0.85 | 4.84 | no verdict |
| market: up | -0.0448 | left out | left out | 52 | 4.3 | left out | 0.40 | -0.54 | no verdict |
| sector: Banks / Financials | +0.1730 | left out | left out | 65 | 5.4 | left out | 0.74 | 1.50 | no verdict |
| sector: Biotech / Pharma | +0.2837 | left out | left out | 65 | 5.4 | left out | 0.91 | 5.25 | no verdict |
| sector: Energy | +0.1557 | left out | left out | 65 | 5.4 | left out | 0.78 | 1.81 | no verdict |
| sector: General | +0.0997 | left out | left out | 65 | 5.4 | left out | 0.68 | 1.35 | no verdict |
| sector: Healthcare Services | -0.0895 | left out | left out | 65 | 5.4 | left out | 0.42 | -1.48 | no verdict |
| sector: Industrials / Materials | +0.0365 | left out | left out | 65 | 5.4 | left out | 0.69 | 0.52 | no verdict |
| sector: Real Estate / REITs | -0.1765 | left out | left out | 65 | 5.4 | left out | 0.20 | -2.35 | no verdict |
| sector: Retail / Consumer | -0.0052 | left out | left out | 65 | 5.4 | left out | 0.51 | -0.05 | no verdict |
| sector: Technology / Software | -0.0332 | left out | left out | 65 | 5.4 | left out | 0.42 | -0.46 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.1068 | left out | left out | 65 | 5.4 | left out | 0.35 | -1.07 | no verdict |
| sector-neutral | +0.0288 | left out | left out | 65 | 5.4 | left out | 0.60 | 0.42 | no verdict |
| size-neutral | -0.0303 | left out | left out | 65 | 5.4 | left out | 0.43 | -0.42 | no verdict |

Names left out of the sector-neutral figure: 45; of the size-neutral: 616.

## 9. Coverage

All: 43724 of 50953 name-months have a value (85.8%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 6327 | 5506 | 87.0 |
| Biotech / Pharma | 2683 | 2349 | 87.6 |
| Energy | 2698 | 2220 | 82.3 |
| General | 2309 | 2034 | 88.1 |
| Healthcare Services | 3307 | 2891 | 87.4 |
| Industrials / Materials | 10102 | 8756 | 86.7 |
| Real Estate / REITs | 3074 | 2718 | 88.4 |
| Retail / Consumer | 8684 | 7362 | 84.8 |
| Technology / Software | 6925 | 6017 | 86.9 |
| Telecom / Media | 1695 | 1233 | 72.7 |
| Utilities | 3002 | 2581 | 86.0 |

Lowest months: 2016-01-04: 0.0%; 2016-02-01: 0.0%; 2016-03-01: 0.0%.

Months in which fewer than 20 names have a value, so that they drop out of every figure that needs 20: 13 (2016-01, 2016-02, 2016-03, 2016-04, 2016-05, 2016-06, 2016-07, 2016-08, 2016-09, 2016-10, 2016-11, 2016-12, 2017-01).

Names the price door refused: 6 (no price file: 6; any other reason: 0). ACE: no price file. DISCK: no price file. FOX: no price file. GOOG: no price file. NWS: no price file. UA: no price file.

## 10. Known factors

Of the top quintile's return less the equal-weighted universe's, 21 trading days: alpha -0.055% a hold; CMA +0.178; HML -0.207; Mkt-RF -0.248; Mom +0.185; RMW +0.228; SMB -0.198. R squared 0.741, 88 dates.

The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ (2026-12-07T22:49:43+00:00), made from the CRSP database of 202609. A known limit: the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on the day of download, and a later download can give other figures.

