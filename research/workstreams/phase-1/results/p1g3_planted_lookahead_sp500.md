# P1-G3-PLANTED-LOOKAHEAD on sp500

**SUSPECT: TREAT AS A BUG UNTIL EXPLAINED** (suspect: treat as a bug until explained). The mean rank IC is 0.10 or more at 21, 63, 126 trading days. It cannot be recorded as tested until the lead clears it.

Workstream phase-1. Inputs: the NEXT month's return, random numbers. Lag rule: none: it reads the future on purpose. Expected sign: 1. Reference: registry phase-1.yaml, P1-G3.
Months 2021-11 to 2024-05 (31). Purpose: new_feature.
The standard: per-date Spearman rank IC, at least 20 names; t on the effective number of independent dates against Student's t at those dates less one; Newey-West beside it for overlapping holds. A name with no value is left out of every figure and counted under coverage; nothing is filled in.

## 1 and 2. Mean rank IC

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| 21 trading days | +0.2806 | 41.84 | 41.84 | 31 | 31.0 | 2.04 | 1.00 | 26.03 | yes |
| 63 trading days | +0.1494 | 8.83 | 16.33 | 29 | 9.7 | 2.28 | 1.00 | 9.84 | yes |
| 126 trading days | +0.1176 | 5.30 | 12.94 | 25 | 4.2 | 3.09 | 1.00 | 8.99 | yes |
| 252 trading days | +0.0884 | 2.19 | 17.70 | 20 | 1.7 | 28.54 | 1.00 | 5.87 | no |

Months that count at each holding period (the boundary rule): 21: 31; 63: 29 (dropped: {'crosses into lockbox': 2}); 126: 25 (dropped: {'crosses into lockbox': 6}); 252: 20 (dropped: {'crosses into lockbox': 11})

## 3. Quintile forward excess returns

| Holding period | Lowest | 2 | 3 | 4 | Highest | Top less bottom | In order |
|---|---|---|---|---|---|---|---|
| 21 | -3.23 | -1.24 | +0.07 | +1.06 | +3.34 | +6.57 | rising |
| 63 | -3.43 | -0.95 | +0.58 | +1.07 | +2.72 | +6.15 | rising |
| 126 | -3.57 | -1.32 | +1.12 | +1.06 | +2.71 | +6.28 | no |
| 252 | -4.15 | -1.48 | +1.64 | +1.05 | +2.94 | +7.10 | no |

## 4. Long-only top quintile

| Holding period | Over the equal-weighted universe | Over SPY | Dates | Dates with SPY |
|---|---|---|---|---|
| 21 | +3.34 | - | 31 | 0 |
| 63 | +2.72 | - | 29 | 0 |
| 126 | +2.71 | - | 25 | 0 |
| 252 | +2.94 | - | 20 | 0 |

## 5. IC decay

| Holding period | Mean IC |
|---|---|
| 21 | +0.2806 |
| 63 | +0.1494 |
| 126 | +0.1176 |
| 252 | +0.0884 |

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
| split: validation | +0.2806 | 41.84 | 41.84 | 31 | 31.0 | 2.04 | 1.00 | 26.03 | yes |
| block: 2021-2023 | +0.2807 | 37.06 | 37.06 | 26 | 26.0 | 2.06 | 1.00 | 25.18 | yes |
| block: 2024-2026 | +0.2801 | 18.58 | 18.58 | 5 | 5.0 | 2.78 | 1.00 | 28.79 | yes |
| market: down | +0.2820 | 30.54 | 30.54 | 17 | 17.0 | 2.12 | 1.00 | 25.66 | yes |
| market: up | +0.2789 | 27.61 | 27.61 | 14 | 14.0 | 2.16 | 1.00 | 25.56 | yes |
| sector: Banks / Financials | +0.2197 | 8.25 | 8.25 | 31 | 31.0 | 2.04 | 0.94 | 5.13 | yes |
| sector: Biotech / Pharma | +0.2611 | 7.53 | 7.53 | 31 | 31.0 | 2.04 | 0.90 | 4.69 | yes |
| sector: Energy | +0.1420 | 3.78 | 3.78 | 31 | 31.0 | 2.04 | 0.74 | 2.35 | yes |
| sector: General | +0.2618 | 7.43 | 7.43 | 31 | 31.0 | 2.04 | 0.90 | 4.62 | yes |
| sector: Healthcare Services | +0.1971 | 5.92 | 5.92 | 31 | 31.0 | 2.04 | 0.84 | 3.68 | yes |
| sector: Industrials / Materials | +0.2824 | 14.67 | 14.67 | 31 | 31.0 | 2.04 | 1.00 | 9.13 | yes |
| sector: Real Estate / REITs | +0.2011 | 7.95 | 7.95 | 31 | 31.0 | 2.04 | 0.94 | 4.94 | yes |
| sector: Retail / Consumer | +0.2719 | 13.89 | 13.89 | 31 | 31.0 | 2.04 | 1.00 | 8.64 | yes |
| sector: Technology / Software | +0.3077 | 16.50 | 16.50 | 31 | 31.0 | 2.04 | 1.00 | 10.27 | yes |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no |
| sector: Utilities | +0.1681 | 5.56 | 5.56 | 31 | 31.0 | 2.04 | 0.84 | 3.46 | yes |
| sector-neutral | +0.2559 | 31.15 | 31.15 | 31 | 31.0 | 2.04 | 1.00 | 19.38 | yes |
| size-neutral | +0.2752 | 38.41 | 38.41 | 31 | 31.0 | 2.04 | 1.00 | 23.89 | yes |

Names left out of the sector-neutral figure: 19; of the size-neutral: 242.

### 63 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: validation | +0.1494 | 8.83 | 16.33 | 29 | 9.7 | 2.28 | 1.00 | 9.84 | yes |
| block: 2021-2023 | +0.1550 | 8.82 | 20.56 | 26 | 8.7 | 2.32 | 1.00 | 10.38 | yes |
| block: 2024-2026 | +0.1011 | 2.67 | 9.81 | 3 | 1.0 | 1.96 | 1.00 | 9.25 | yes |
| market: down | +0.1661 | 6.84 | 16.66 | 14 | 4.7 | 2.88 | 1.00 | 10.97 | yes |
| market: up | +0.1338 | 6.06 | 11.40 | 15 | 5.0 | 2.78 | 1.00 | 9.38 | yes |
| sector: Banks / Financials | +0.1136 | 2.74 | 4.71 | 29 | 9.7 | 2.28 | 0.79 | 3.05 | yes |
| sector: Biotech / Pharma | +0.1284 | 2.08 | 3.86 | 29 | 9.7 | 2.28 | 0.79 | 2.31 | no |
| sector: Energy | +0.1151 | 1.79 | 3.82 | 29 | 9.7 | 2.28 | 0.76 | 2.00 | no |
| sector: General | +0.1684 | 2.80 | 4.03 | 29 | 9.7 | 2.28 | 0.83 | 3.12 | yes |
| sector: Healthcare Services | +0.0996 | 1.85 | 3.09 | 29 | 9.7 | 2.28 | 0.72 | 2.06 | no |
| sector: Industrials / Materials | +0.1501 | 3.96 | 8.10 | 29 | 9.7 | 2.28 | 0.86 | 4.42 | yes |
| sector: Real Estate / REITs | +0.0486 | 0.87 | 1.35 | 29 | 9.7 | 2.28 | 0.62 | 0.96 | no |
| sector: Retail / Consumer | +0.1369 | 5.08 | 10.33 | 29 | 9.7 | 2.28 | 1.00 | 5.66 | yes |
| sector: Technology / Software | +0.1794 | 4.94 | 8.29 | 29 | 9.7 | 2.28 | 0.97 | 5.50 | yes |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no |
| sector: Utilities | +0.0798 | 1.41 | 2.24 | 29 | 9.7 | 2.28 | 0.66 | 1.58 | no |
| sector-neutral | +0.1371 | 8.73 | 16.33 | 29 | 9.7 | 2.28 | 0.97 | 9.73 | yes |
| size-neutral | +0.1464 | 8.58 | 15.73 | 29 | 9.7 | 2.28 | 1.00 | 9.56 | yes |

Names left out of the sector-neutral figure: 19; of the size-neutral: 231.

### 126 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: validation | +0.1176 | 5.30 | 12.94 | 25 | 4.2 | 3.09 | 1.00 | 8.99 | yes |
| block: 2021-2023 | +0.1176 | 5.30 | 12.94 | 25 | 4.2 | 3.09 | 1.00 | 8.99 | yes |
| market: down | +0.1022 | 2.27 | 12.98 | 9 | 1.5 | 63.87 | 1.00 | 6.41 | no |
| market: up | +0.1262 | 5.44 | 9.51 | 16 | 2.7 | 5.16 | 1.00 | 11.53 | yes |
| sector: Banks / Financials | +0.0824 | 1.40 | 2.72 | 25 | 4.2 | 3.09 | 0.64 | 2.37 | no |
| sector: Biotech / Pharma | +0.1091 | 1.29 | 3.12 | 25 | 4.2 | 3.09 | 0.72 | 2.18 | no |
| sector: Energy | +0.0509 | 0.51 | 1.67 | 25 | 4.2 | 3.09 | 0.52 | 0.86 | no |
| sector: General | +0.1046 | 1.35 | 3.80 | 25 | 4.2 | 3.09 | 0.72 | 2.29 | no |
| sector: Healthcare Services | +0.0781 | 0.85 | 2.02 | 25 | 4.2 | 3.09 | 0.64 | 1.44 | no |
| sector: Industrials / Materials | +0.1251 | 2.43 | 6.93 | 25 | 4.2 | 3.09 | 0.92 | 4.12 | no |
| sector: Real Estate / REITs | +0.0441 | 0.86 | 2.91 | 25 | 4.2 | 3.09 | 0.72 | 1.46 | no |
| sector: Retail / Consumer | +0.1018 | 2.18 | 6.73 | 25 | 4.2 | 3.09 | 0.84 | 3.69 | no |
| sector: Technology / Software | +0.1355 | 2.12 | 5.08 | 25 | 4.2 | 3.09 | 0.92 | 3.59 | no |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no |
| sector: Utilities | +0.0236 | 0.30 | 0.86 | 25 | 4.2 | 3.09 | 0.48 | 0.51 | no |
| sector-neutral | +0.1067 | 5.55 | 10.21 | 25 | 4.2 | 3.09 | 1.00 | 9.42 | yes |
| size-neutral | +0.1109 | 4.56 | 10.74 | 25 | 4.2 | 3.09 | 1.00 | 7.74 | yes |

Names left out of the sector-neutral figure: 19; of the size-neutral: 210.

### 252 trading days

| | Mean IC | t | Newey-West t | Dates | Independent dates | Bar (Student's t) | Share positive | IC-IR a year | Clears the bar |
|---|---|---|---|---|---|---|---|---|---|
| split: validation | +0.0884 | 2.19 | 17.70 | 20 | 1.7 | 28.54 | 1.00 | 5.87 | no |
| block: 2021-2023 | +0.0884 | 2.19 | 17.70 | 20 | 1.7 | 28.54 | 1.00 | 5.87 | no |
| market: down | +0.0860 | 1.30 | 8.29 | 7 | 1.0 | 1.96 | 1.00 | 4.50 | no |
| market: up | +0.0897 | 2.04 | 14.18 | 13 | 1.1 | 37813.95 | 1.00 | 6.77 | no |
| sector: Banks / Financials | +0.0587 | 0.61 | 1.99 | 20 | 1.7 | 28.54 | 0.65 | 1.64 | no |
| sector: Biotech / Pharma | +0.1093 | 0.77 | 4.32 | 20 | 1.7 | 28.54 | 0.75 | 2.06 | no |
| sector: Energy | +0.1294 | 0.65 | 2.63 | 20 | 1.7 | 28.54 | 0.65 | 1.73 | no |
| sector: General | +0.1157 | 1.14 | 7.24 | 20 | 1.7 | 28.54 | 0.80 | 3.05 | no |
| sector: Healthcare Services | +0.0819 | 0.51 | 2.54 | 20 | 1.7 | 28.54 | 0.65 | 1.37 | no |
| sector: Industrials / Materials | +0.0861 | 1.10 | 5.19 | 20 | 1.7 | 28.54 | 0.80 | 2.94 | no |
| sector: Real Estate / REITs | +0.0018 | 0.01 | 0.05 | 20 | 1.7 | 28.54 | 0.50 | 0.03 | no |
| sector: Retail / Consumer | +0.0638 | 0.87 | 6.42 | 20 | 1.7 | 28.54 | 0.75 | 2.33 | no |
| sector: Technology / Software | +0.1067 | 1.32 | 2.80 | 20 | 1.7 | 28.54 | 0.85 | 3.53 | no |
| sector: Telecom / Media | - | - | - | 0 | 0.0 | - | - | - | no |
| sector: Utilities | -0.0003 | -0.00 | -0.02 | 20 | 1.7 | 28.54 | 0.45 | -0.01 | no |
| sector-neutral | +0.0823 | 2.35 | 8.59 | 20 | 1.7 | 28.54 | 1.00 | 6.30 | no |
| size-neutral | +0.0851 | 2.12 | 13.72 | 20 | 1.7 | 28.54 | 0.95 | 5.69 | no |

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

