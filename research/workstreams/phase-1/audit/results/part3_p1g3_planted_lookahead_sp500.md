# P1-G3-PLANTED-LOOKAHEAD on sp500

**SUSPECT: TREAT AS A BUG UNTIL EXPLAINED** (suspect: treat as a bug until explained). The mean rank IC is 0.10 or more at 21, 63, 126 trading days. It cannot be recorded as tested until the lead clears it.

Workstream phase-1. Inputs: the NEXT month's return, random numbers. Lag rule: none: it reads the future on purpose. Expected sign: 1. Reference: registry phase-1.yaml, P1-G3.
Months 2021-11 to 2024-05 (31). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.2806 | 41.89 | 41.89 | 31 | 31.0 | 2.04 | 1.00 | 26.06 | no verdict: no noise bar |
| 63 trading days | +0.1494 | left out | left out | 29 | 9.7 | left out | 1.00 | 9.86 | no verdict |
| 126 trading days | +0.1177 | left out | left out | 25 | 4.2 | left out | 1.00 | 9.02 | no verdict |
| 252 trading days | +0.0885 | left out | left out | 20 | 1.7 | left out | 1.00 | 5.87 | no verdict |

**At 63, 126, 252 trading days the platform's t and the Newey-West t are left out of this report**: neither is calibrated at a hold longer than the step (gate P1-G7 did not pass for either). Both are in the result file beside this report, with the bar they were held to, marked "not calibrated"; no verdict is taken from them. This holds for every figure at those holds below. What is judged at such a hold is in the table of dates whose holds do not overlap, below.

### Both bars

A figure clears the bar only if its |t| is above the exact student's bar and above the noise bar, the |t| that 5% of the sticky noise features are beyond on the same names, months and returns (gate p1-g8; on the 2021-24 history 7.25% of sticky noise clears the student's bar alone at 21 trading days); a figure with no noise bar has no verdict. The noise seed is not given. Every other row of this report keeps its t and its Student's bar and has no verdict: it has no noise bar.

| Holding period | Judged on | t | Student's bar | Noise bar | Noise beyond the t | Noise beyond the Student's bar | Noise features | Clears both |
|---|---|---|---|---|---|---|---|---|
| 21 | every month | - | - | - | - | - | - | no verdict: no noise bar |
| 63 | the fixed offset (10 dates) | - | - | - | - | - | - | no verdict: no noise bar |
| 126 | the fixed offset (5 dates) | - | - | - | - | - | - | no verdict: no noise bar |

### Dates whose holds do not overlap

At a hold longer than the step a figure is judged only on dates whose holds do not overlap: the window's first month and every k-th month after it (the fixed offset), against the exact student's t at those dates less one; the other offsets are shown beside it and no verdict is taken from them; at any hold but 63 and 126 trading days there are figures only. The fixed offset is 0: the window's first month, 2021-11. Such dates are not quite apart: a quarter is not always 63 trading days, so two neighbouring holds can share a day or two.

| Holding period | Offset | Its first month | Dates | Mean IC | t | Bar (exact Student's t) | Clears the bar |
|---|---|---|---|---|---|---|---|
| 63 | 0 (fixed) | 2021-11 | 10 | +0.1749 | 8.37 | 2.26 | no verdict: no noise bar |
| 63 | 1 | 2021-12 | 10 | +0.1258 | 8.84 | - | no verdict |
| 63 | 2 | 2022-01 | 9 | +0.1473 | 14.40 | - | no verdict |
| 126 | 0 (fixed) | 2021-11 | 5 | +0.1230 | 4.55 | 2.78 | no verdict: no noise bar |
| 126 | 1 | 2021-12 | 4 | +0.0945 | 10.29 | - | no verdict |
| 126 | 2 | 2022-01 | 4 | +0.1374 | 5.29 | - | no verdict |
| 126 | 3 | 2022-02 | 4 | +0.1465 | 7.92 | - | no verdict |
| 126 | 4 | 2022-03 | 4 | +0.1242 | 7.72 | - | no verdict |
| 126 | 5 | 2022-04 | 4 | +0.0796 | 3.91 | - | no verdict |
| 252 | 0 (fixed) | 2021-11 | 2 | +0.0560 | - | - | figures only |
| 252 | 1 | 2021-12 | 2 | +0.0615 | - | - | figures only |
| 252 | 2 | 2022-01 | 2 | +0.1405 | - | - | figures only |
| 252 | 3 | 2022-02 | 2 | +0.1553 | - | - | figures only |
| 252 | 4 | 2022-03 | 2 | +0.1174 | - | - | figures only |
| 252 | 5 | 2022-04 | 2 | +0.0150 | - | - | figures only |
| 252 | 6 | 2022-05 | 2 | +0.0874 | - | - | figures only |
| 252 | 7 | 2022-06 | 2 | +0.0926 | - | - | figures only |
| 252 | 8 | 2022-07 | 1 | +0.1416 | - | - | figures only |
| 252 | 9 | 2022-08 | 1 | +0.0141 | - | - | figures only |
| 252 | 10 | 2022-09 | 1 | +0.0995 | - | - | figures only |
| 252 | 11 | 2022-10 | 1 | +0.0639 | - | - | figures only |

Months that count at each holding period (the boundary rule): 21: 31; 63: 29 (dropped: {'crosses into lockbox': 2}); 126: 25 (dropped: {'crosses into lockbox': 6}); 252: 20 (dropped: {'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -3.23 | -1.24 | +0.06 | +1.07 | +3.34 | +6.57 | rising |
| 63 | -3.43 | -0.95 | +0.59 | +1.07 | +2.72 | +6.15 | rising |
| 126 | -3.61 | -1.29 | +1.12 | +1.06 | +2.72 | +6.33 | no |
| 252 | -4.18 | -1.47 | +1.65 | +1.04 | +2.95 | +7.13 | no |

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +3.34 | - | 31 | 0 |
| 63 | +2.72 | - | 29 | 0 |
| 126 | +2.72 | - | 25 | 0 |
| 252 | +2.95 | - | 20 | 0 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.2806 |
| 63 | +0.1494 |
| 126 | +0.1177 |
| 252 | +0.0885 |

## 6. Turnover of the top quintile

Mean share replaced a month: 0.797. Cost drag at 10 basis points a side: 1.91% a year.

## 7. Incremental value

21 trading days: no controls were given.
63 trading days: no controls were given.
126 trading days: no controls were given.
252 trading days: no controls were given.

## 8. Stability

### 21 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: validation | +0.2806 | 41.89 | 41.89 | 31 | 31.0 | 2.04 | 1.00 | 26.06 | no verdict: no noise bar |
| block: 2021-2023 | +0.2807 | 37.11 | 37.11 | 26 | 26.0 | 2.06 | 1.00 | 25.21 | no verdict: no noise bar |
| block: 2024-2026 | +0.2802 | 18.58 | 18.58 | 5 | 5.0 | 2.78 | 1.00 | 28.78 | no verdict: no noise bar |
| market: down | +0.2820 | 30.55 | 30.55 | 17 | 17.0 | 2.12 | 1.00 | 25.67 | no verdict: no noise bar |
| market: up | +0.2789 | 27.68 | 27.68 | 14 | 14.0 | 2.16 | 1.00 | 25.63 | no verdict: no noise bar |
| sector: Banks / Financials | +0.2201 | 8.30 | 8.30 | 31 | 31.0 | 2.04 | 0.94 | 5.16 | no verdict: no noise bar |
| sector: Biotech / Pharma | +0.2611 | 7.53 | 7.53 | 31 | 31.0 | 2.04 | 0.90 | 4.69 | no verdict: no noise bar |
| sector: Energy | +0.1420 | 3.78 | 3.78 | 31 | 31.0 | 2.04 | 0.74 | 2.35 | no verdict: no noise bar |
| sector: General | +0.2618 | 7.43 | 7.43 | 31 | 31.0 | 2.04 | 0.90 | 4.62 | no verdict: no noise bar |
| sector: Healthcare Services | +0.1968 | 5.92 | 5.92 | 31 | 31.0 | 2.04 | 0.84 | 3.68 | no verdict: no noise bar |
| sector: Industrials / Materials | +0.2822 | 14.70 | 14.70 | 31 | 31.0 | 2.04 | 1.00 | 9.15 | no verdict: no noise bar |
| sector: Real Estate / REITs | +0.2029 | 8.07 | 8.07 | 31 | 31.0 | 2.04 | 0.94 | 5.02 | no verdict: no noise bar |
| sector: Retail / Consumer | +0.2719 | 13.89 | 13.89 | 31 | 31.0 | 2.04 | 1.00 | 8.64 | no verdict: no noise bar |
| sector: Technology / Software | +0.3079 | 16.58 | 16.58 | 31 | 31.0 | 2.04 | 1.00 | 10.31 | no verdict: no noise bar |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no verdict: no noise bar |
| sector: Utilities | +0.1678 | 5.54 | 5.54 | 31 | 31.0 | 2.04 | 0.84 | 3.45 | no verdict: no noise bar |
| sector-neutral | +0.2560 | 31.16 | 31.16 | 31 | 31.0 | 2.04 | 1.00 | 19.39 | no verdict: no noise bar |
| size-neutral | +0.2753 | 38.46 | 38.46 | 31 | 31.0 | 2.04 | 1.00 | 23.93 | no verdict: no noise bar |

Names left out of the sector-neutral figure: 19; of the size-neutral: 242.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: validation | +0.1494 | left out | left out | 29 | 9.7 | left out | 1.00 | 9.86 | no verdict |
| block: 2021-2023 | +0.1550 | left out | left out | 26 | 8.7 | left out | 1.00 | 10.40 | no verdict |
| block: 2024-2026 | +0.1013 | left out | left out | 3 | 1.0 | left out | 1.00 | 9.36 | no verdict |
| market: down | +0.1661 | left out | left out | 14 | 4.7 | left out | 1.00 | 10.98 | no verdict |
| market: up | +0.1339 | left out | left out | 15 | 5.0 | left out | 1.00 | 9.42 | no verdict |
| sector: Banks / Financials | +0.1145 | left out | left out | 29 | 9.7 | left out | 0.79 | 3.10 | no verdict |
| sector: Biotech / Pharma | +0.1284 | left out | left out | 29 | 9.7 | left out | 0.79 | 2.31 | no verdict |
| sector: Energy | +0.1151 | left out | left out | 29 | 9.7 | left out | 0.76 | 2.00 | no verdict |
| sector: General | +0.1684 | left out | left out | 29 | 9.7 | left out | 0.83 | 3.12 | no verdict |
| sector: Healthcare Services | +0.0998 | left out | left out | 29 | 9.7 | left out | 0.72 | 2.08 | no verdict |
| sector: Industrials / Materials | +0.1501 | left out | left out | 29 | 9.7 | left out | 0.86 | 4.42 | no verdict |
| sector: Real Estate / REITs | +0.0493 | left out | left out | 29 | 9.7 | left out | 0.66 | 1.01 | no verdict |
| sector: Retail / Consumer | +0.1369 | left out | left out | 29 | 9.7 | left out | 1.00 | 5.66 | no verdict |
| sector: Technology / Software | +0.1794 | left out | left out | 29 | 9.7 | left out | 0.97 | 5.51 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0799 | left out | left out | 29 | 9.7 | left out | 0.66 | 1.58 | no verdict |
| sector-neutral | +0.1372 | left out | left out | 29 | 9.7 | left out | 0.97 | 9.76 | no verdict |
| size-neutral | +0.1464 | left out | left out | 29 | 9.7 | left out | 1.00 | 9.59 | no verdict |

Names left out of the sector-neutral figure: 19; of the size-neutral: 231.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: validation | +0.1177 | left out | left out | 25 | 4.2 | left out | 1.00 | 9.02 | no verdict |
| block: 2021-2023 | +0.1177 | left out | left out | 25 | 4.2 | left out | 1.00 | 9.02 | no verdict |
| market: down | +0.1024 | left out | left out | 9 | 1.5 | left out | 1.00 | 6.42 | no verdict |
| market: up | +0.1263 | left out | left out | 16 | 2.7 | left out | 1.00 | 11.62 | no verdict |
| sector: Banks / Financials | +0.0835 | left out | left out | 25 | 4.2 | left out | 0.68 | 2.39 | no verdict |
| sector: Biotech / Pharma | +0.1091 | left out | left out | 25 | 4.2 | left out | 0.72 | 2.18 | no verdict |
| sector: Energy | +0.0509 | left out | left out | 25 | 4.2 | left out | 0.52 | 0.86 | no verdict |
| sector: General | +0.1046 | left out | left out | 25 | 4.2 | left out | 0.72 | 2.29 | no verdict |
| sector: Healthcare Services | +0.0790 | left out | left out | 25 | 4.2 | left out | 0.64 | 1.46 | no verdict |
| sector: Industrials / Materials | +0.1249 | left out | left out | 25 | 4.2 | left out | 0.92 | 4.13 | no verdict |
| sector: Real Estate / REITs | +0.0460 | left out | left out | 25 | 4.2 | left out | 0.72 | 1.53 | no verdict |
| sector: Retail / Consumer | +0.1019 | left out | left out | 25 | 4.2 | left out | 0.84 | 3.69 | no verdict |
| sector: Technology / Software | +0.1357 | left out | left out | 25 | 4.2 | left out | 0.92 | 3.60 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | +0.0236 | left out | left out | 25 | 4.2 | left out | 0.48 | 0.51 | no verdict |
| sector-neutral | +0.1069 | left out | left out | 25 | 4.2 | left out | 1.00 | 9.45 | no verdict |
| size-neutral | +0.1110 | left out | left out | 25 | 4.2 | left out | 1.00 | 7.75 | no verdict |

Names left out of the sector-neutral figure: 19; of the size-neutral: 210.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: validation | +0.0885 | left out | left out | 20 | 1.7 | left out | 1.00 | 5.87 | no verdict |
| block: 2021-2023 | +0.0885 | left out | left out | 20 | 1.7 | left out | 1.00 | 5.87 | no verdict |
| market: down | +0.0864 | left out | left out | 7 | 1.0 | left out | 1.00 | 4.50 | no verdict |
| market: up | +0.0897 | left out | left out | 13 | 1.1 | left out | 1.00 | 6.77 | no verdict |
| sector: Banks / Financials | +0.0615 | left out | left out | 20 | 1.7 | left out | 0.65 | 1.69 | no verdict |
| sector: Biotech / Pharma | +0.1093 | left out | left out | 20 | 1.7 | left out | 0.75 | 2.06 | no verdict |
| sector: Energy | +0.1294 | left out | left out | 20 | 1.7 | left out | 0.65 | 1.73 | no verdict |
| sector: General | +0.1157 | left out | left out | 20 | 1.7 | left out | 0.80 | 3.05 | no verdict |
| sector: Healthcare Services | +0.0791 | left out | left out | 20 | 1.7 | left out | 0.65 | 1.31 | no verdict |
| sector: Industrials / Materials | +0.0863 | left out | left out | 20 | 1.7 | left out | 0.80 | 2.94 | no verdict |
| sector: Real Estate / REITs | +0.0044 | left out | left out | 20 | 1.7 | left out | 0.55 | 0.08 | no verdict |
| sector: Retail / Consumer | +0.0639 | left out | left out | 20 | 1.7 | left out | 0.75 | 2.33 | no verdict |
| sector: Technology / Software | +0.1065 | left out | left out | 20 | 1.7 | left out | 0.85 | 3.54 | no verdict |
| sector: Telecom / Media | - | left out | left out | 0 | 0.0 | left out | - | - | no verdict |
| sector: Utilities | -0.0002 | left out | left out | 20 | 1.7 | left out | 0.45 | -0.00 | no verdict |
| sector-neutral | +0.0826 | left out | left out | 20 | 1.7 | left out | 1.00 | 6.30 | no verdict |
| size-neutral | +0.0852 | left out | left out | 20 | 1.7 | left out | 0.95 | 5.69 | no verdict |

Names left out of the sector-neutral figure: 19; of the size-neutral: 185.

## 9. Coverage

All: 15500 of 15607 name-months have a value (99.3%).

| Sector | Names | With a value | % |
|---|---|---|---|
| Banks / Financials | 1883 | 1883 | 100.0 |
| Biotech / Pharma | 861 | 861 | 100.0 |
| Energy | 658 | 658 | 100.0 |
| General | 743 | 743 | 100.0 |
| Healthcare Services | 1062 | 1062 | 100.0 |
| Industrials / Materials | 3186 | 3186 | 100.0 |
| Real Estate / REITs | 932 | 932 | 100.0 |
| Retail / Consumer | 2512 | 2504 | 99.7 |
| Technology / Software | 2329 | 2298 | 98.7 |
| Telecom / Media | 471 | 409 | 86.8 |
| Utilities | 945 | 945 | 100.0 |

Lowest months: 2021-11-01: 99.0%; 2021-12-01: 99.0%; 2022-01-03: 99.0%.

## 10. Known factors

Not computed: no factor file.

