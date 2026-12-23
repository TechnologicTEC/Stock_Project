# The filed figures: built, ruled on, made again, and what is still wrong

Written 24 Dec 2026, and brought up to date that morning after the owner's rulings on the
five points of Section 5. The design is `research/plans/filed-figures-design.md`, the
items `filed-figures-items.md`. Every method and pass rule was committed before its data
was read. No return was read but the baseline's own, and no call was made. Figures are
from the result files in `research/workstreams/phase_2/results/`, named in each section.
The files of the first table are kept, with `_run1` in their names.

## Bottom line

- **The five points are ruled on and built**, and the tables made again.
- **The table does what its rules say.** Read a second way, all 3,654,120 figures and
  blanks a feature would be handed came out the same. Built from only the filings public
  by each of 18 days, 18.8 million rows came out the same. The baseline passes its rule.
- **Some figures are still wrong, and no rule covers them.** Of the ten strangest, six are
  slips in the filings: an amount a thousand or a million times off, a wrong sign, or a
  year on another basis than its own nine months. **Section 6 has their size and what is
  suggested. It waits for the owner, and no entry should use the tables before it.**

## 1. The checks

| Check | Result |
|---|---|
| 1. Every figure read a second way, and every blank that may be a zero (`filed_check_two_ways.json`) | **PASSES.** 3,654,120 compared, none different. With the two rulings put back, coverage is the old page's. A table spoiled by hand (one value moved by 1%, one figure dated a day later) was seen, both times |
| 2. The items shared with `one.pit` (`filed_check_engine.json`) | **PASSES.** 224,034 compared, none unexplained: 1,174 are blank for two bases, 13 are periods not yet over |
| 3. A sample held to the filings (`filed_check_filings.json`) | **As before, to the figure.** 108 figures of 23 annual reports, and 296 twelve months of Visa and Berkshire Hathaway, all equal in value. TCF's revenue is as ruled (point 3) |
| 4. **New. No lookahead** (`filed_check_no_lookahead.json`) | **PASSES.** Nine days in each index, one a year, every company: 8,070 companies and days, 18,839,377 rows, none different. A row dated too early was planted 8,043 times and seen each time |
| 5. **New. What is still extreme** (`filed_check_extremes.json`) | **Six of the ten strangest are wrong**: Section 6 |
| The 2021-26 baseline, held to `filed_23_dec` (`filed_24_dec_compare.json`) | **PASSES ITS RULE.** 2,905 values, 2,904 equal. The one that may differ, the commit it ran at, does |
| All long-term debt made from two parts (`filed_debt_total.json`, 23 Dec) | **FAILED**: off by over 1% in 15.5% of periods, against a line of 10%. The item is its own tag alone |

**Check 3's 23 figures that code did not find** are the same 23: ten were read by eye on
23 Dec and are the table's, and 13 stand beyond the part of the report kept on disk.
Its code still fails 10 of the 296 on their day alone, for the reason found that day.

**A fault of the first table, found on the way and put right.** A company sometimes gives
a year again, later, with its days a little off. The first table could then take the later
filing's version and lose the earlier figure: a small lookahead. Now the first made
public is kept, as the design says. 6,870 of 2.86 million figures changed for it
(`filed_table_changes.json`). Check 1 could not see it on 23 Dec, because its second way
chose the pieces as the table did. Both now keep the first made public, and check 4 would
see such a fault by itself.

## 2. Coverage beside the old page

The share (%) of member months with a figure in date. "a > b" is the old page, then the
finished table; one number means no change. Every item and year is in
`filed_check_two_ways.json`. Items not shown did not change, or fell by under 5 points.
Gross profit and liabilities include the figure made from two others.

**S&P 500**

| Item | 2016 | 2017 | 2018 | 2019 | 2020 | 2022 | 2024 | All |
|---|---|---|---|---|---|---|---|---|
| revenue | 89.5 > 83.6 | 89.1 > 83.3 | 84.2 > 83.0 | 83.7 > 92.7 | 95.1 > 96.9 | 96.0 > 97.1 | 97.4 > 97.3 | 91.6 |
| cost_of_revenue | 54.8 > 29.1 | 55.3 > 29.0 | 53.3 > 30.0 | 53.0 > 49.5 | 58.8 > 56.8 | 58.2 > 56.8 | 58.5 > 58.1 | 56.4 > 46.3 |
| gross_profit | 34.8 > 44.6 | 35.7 > 45.2 | 34.9 > 45.4 | 34.5 > 55.6 | 35.7 > 59.4 | 35.3 > 58.6 | 36.7 > 59.6 | 35.5 > 53.7 |
| liabilities | 62.7 > 99.4 | 63.3 > 99.3 | 64.2 > 99.2 | 65.3 > 99.3 | 65.8 > 99.5 | 67.8 > 99.4 | 69.4 > 100.0 | 65.8 > 99.5 |
| overheads | 75.7 > 52.8 | 76.0 > 52.2 | 76.2 > 51.6 | 76.7 > 52.9 | 77.3 > 53.8 | 78.5 > 53.9 | 78.8 > 54.7 | 77.2 > 53.2 |
| depreciation | 92.2 > 75.9 | 91.9 > 76.6 | 92.9 > 78.5 | 93.3 > 79.2 | 93.8 > 79.7 | 93.7 > 78.8 | 95.1 > 81.1 | 93.2 > 78.5 |
| shares_sold | 56.7 > 28.0 | 54.8 > 28.4 | 55.2 > 27.2 | 54.9 > 28.2 | 53.4 > 27.8 | 53.6 > 28.5 | 53.2 > 26.6 | 54.2 > 28.0 |
| payables | 76.7 > 68.6 | 75.6 > 67.3 | 74.6 > 66.3 | 74.4 > 65.7 | 74.6 > 65.8 | 75.1 > 66.4 | 74.3 > 66.3 | 75.2 > 66.7 |
| long_term_debt | 87.2 > 76.0 | 86.9 > 75.4 | 86.1 > 75.1 | 85.5 > 74.5 | 85.9 > 75.3 | 86.3 > 74.9 | 86.8 > 75.5 | 86.4 > 75.2 |
| debt_due_in_a_year | 74.7 > 52.1 | 73.6 > 51.6 | 74.0 > 51.7 | 71.7 > 49.8 | 72.2 > 51.5 | 73.6 > 54.1 | 73.8 > 54.1 | 73.2 > 52.2 |
| short_term_borrowings (new) | 27.7 | 26.2 | 26.5 | 26.2 | 27.4 | 26.3 | 26.4 | 26.7 |
| current_debt_all (new) | 24.5 | 25.0 | 24.9 | 24.2 | 23.0 | 21.0 | 21.3 | 23.0 |
| long_term_debt_total (new) | 45.4 | 45.2 | 45.3 | 44.8 | 46.5 | 46.7 | 49.2 | 46.2 |

**S&P 400**

| Item | 2016 | 2017 | 2018 | 2019 | 2020 | 2022 | 2024 | All |
|---|---|---|---|---|---|---|---|---|
| revenue | 81.9 > 74.3 | 81.1 > 72.9 | 75.9 > 72.4 | 77.4 > 86.9 | 91.4 > 93.8 | 92.0 > 94.1 | 92.8 > 93.9 | 85.8 > 85.6 |
| cost_of_revenue | 53.2 > 30.8 | 52.2 > 30.3 | 49.5 > 29.7 | 49.3 > 45.5 | 54.9 > 53.3 | 56.5 > 54.6 | 56.9 > 56.3 | 53.6 > 44.8 |
| gross_profit | 41.6 > 49.4 | 41.8 > 49.7 | 40.2 > 48.7 | 40.5 > 53.5 | 41.2 > 55.7 | 43.6 > 58.2 | 43.5 > 59.9 | 41.8 > 54.2 |
| liabilities | 67.7 > 98.0 | 68.6 > 98.3 | 70.0 > 98.5 | 71.3 > 98.5 | 73.3 > 98.9 | 75.5 > 99.4 | 77.8 > 99.5 | 72.4 > 98.8 |
| overheads | 74.5 > 45.9 | 75.7 > 46.9 | 73.7 > 45.5 | 74.0 > 46.2 | 75.3 > 47.3 | 74.5 > 48.6 | 77.0 > 49.8 | 75.0 > 47.4 |
| depreciation | 90.5 > 79.7 | 91.5 > 82.0 | 91.8 > 81.5 | 92.5 > 81.3 | 92.6 > 81.7 | 90.7 > 79.0 | 92.5 > 79.8 | 91.6 > 80.6 |
| shares_sold | 58.5 > 27.5 | 58.2 > 26.8 | 57.0 > 25.2 | 54.5 > 22.3 | 52.3 > 21.7 | 52.6 > 24.5 | 49.0 > 22.1 | 54.0 > 24.1 |
| payables | 70.4 > 62.5 | 70.7 > 63.1 | 70.9 > 63.4 | 71.0 > 64.6 | 69.3 > 63.6 | 71.1 > 66.5 | 71.8 > 67.3 | 70.6 > 64.5 |
| long_term_debt | 77.4 > 63.8 | 78.4 > 64.3 | 78.3 > 63.5 | 76.8 > 62.5 | 75.0 > 59.7 | 75.6 > 60.9 | 76.5 > 62.6 | 76.5 > 62.1 |
| debt_due_in_a_year | 60.0 > 46.1 | 59.0 > 46.0 | 58.3 > 45.3 | 58.5 > 45.3 | 56.8 > 44.5 | 55.5 > 45.1 | 58.5 > 47.8 | 57.7 > 45.5 |
| short_term_borrowings (new) | 14.7 | 14.9 | 16.0 | 16.4 | 16.9 | 15.4 | 18.2 | 16.0 |
| current_debt_all (new) | 13.7 | 12.8 | 13.0 | 11.9 | 9.5 | 10.9 | 11.8 | 11.5 |
| long_term_debt_total (new) | 44.5 | 43.9 | 42.3 | 43.1 | 45.0 | 44.6 | 46.0 | 44.2 |

**Gross profit's thinner years, 2016 to 2018, are a known limit** (the owner, 24 Dec
2026). The dropped tag `CostOfGoodsSold` stays dropped. An entry that uses gross profit
gives its coverage by year.

## 3. The well-known signals, counted again

| Signal | S&P 500: 2016 | 2017 | 2018 | 2019 | 2020 | 2022 | 2024 | All |
|---|---|---|---|---|---|---|---|---|
| **Gross profit over assets** | 57.0 > 44.9 | 57.6 > 45.2 | 55.8 > 45.7 | 56.0 > 56.3 | 60.8 > 59.6 | 59.0 > 58.5 | 59.9 > 59.6 | 58.3 > 53.9 |
| Sales yield | 79.8 > 74.7 | 86.4 > 80.7 | 81.7 > 80.5 | 81.4 > 90.2 | 92.7 > 94.5 | 93.9 > 94.8 | 95.8 > 95.7 | 88.4 > 88.5 |
| Operating income over enterprise value | 59.6 > 53.0 | 64.5 > 56.7 | 64.9 > 57.2 | 65.2 > 58.4 | 66.5 > 60.9 | 67.7 > 61.4 | 69.2 > 63.3 | 65.7 > 59.2 |
| Piotroski's inputs | 45.1 > 29.2 | 45.3 > 27.9 | 40.8 > 28.8 | 39.4 > 40.1 | 48.2 > 45.4 | 48.6 > 45.3 | 49.7 > 46.6 | 45.9 > 39.0 |
| Debt over assets | 88.5 > 76.2 | 88.5 > 75.8 | 87.8 > 75.7 | 87.3 > 75.1 | 87.8 > 75.8 | 88.3 > 76.0 | 89.3 > 76.3 | 88.2 > 75.8 |
| Net debt raised over assets | 67.4 > 64.8 | 66.3 > 63.0 | 67.6 > 63.7 | 66.7 > 62.3 | 67.6 > 62.9 | 70.3 > 64.1 | 70.9 > 64.3 | 68.4 > 63.7 |
| Altman's inputs | 58.1 > 52.3 | 62.7 > 55.7 | 58.5 > 55.6 | 57.2 > 62.5 | 66.4 > 66.8 | 68.3 > 68.2 | 70.0 > 69.9 | 63.8 > 62.6 |

| Signal | S&P 400: 2016 | 2017 | 2018 | 2019 | 2020 | 2022 | 2024 | All |
|---|---|---|---|---|---|---|---|---|
| **Gross profit over assets** | 56.9 > 49.2 | 56.5 > 49.5 | 54.3 > 48.8 | 54.3 > 54.1 | 57.6 > 56.4 | 59.1 > 58.3 | 60.3 > 59.9 | 57.3 > 54.3 |
| Sales yield | 73.5 > 66.4 | 79.5 > 71.3 | 74.4 > 70.7 | 76.1 > 85.5 | 90.2 > 92.5 | 90.7 > 92.8 | 90.9 > 92.0 | 83.6 > 83.4 |
| Operating income over enterprise value | 58.3 > 50.5 | 63.3 > 55.0 | 63.0 > 52.8 | 60.5 > 51.4 | 59.5 > 50.3 | 57.0 > 50.0 | 59.1 > 52.9 | 59.8 > 51.7 |
| Piotroski's inputs | 40.6 > 29.2 | 40.5 > 27.5 | 36.1 > 25.5 | 32.4 > 33.4 | 40.2 > 37.3 | 41.8 > 39.7 | 43.0 > 41.2 | 39.6 > 34.4 |
| Debt over assets | 78.7 > 64.2 | 79.7 > 64.6 | 80.4 > 63.9 | 78.7 > 62.9 | 77.8 > 60.9 | 77.6 > 62.0 | 79.0 > 63.4 | 78.6 > 62.8 |
| Net debt raised over assets | 56.0 > 52.8 | 53.8 > 51.2 | 53.4 > 49.3 | 53.9 > 50.4 | 52.5 > 48.2 | 48.6 > 43.5 | 53.4 > 45.5 | 52.3 > 47.9 |
| Altman's inputs | 56.7 > 48.4 | 60.1 > 51.2 | 55.8 > 50.0 | 53.7 > 59.1 | 63.2 | 64.0 > 63.3 | 66.7 > 66.5 | 60.7 > 58.5 |

The other nine fell by at most 2.4 points (accruals, to 93.8% and 92.4%).

**Debt over assets** gets most of its loss back if an entry may also use
`long_term_debt_total`: 86.9% and 77.1% (`filed_open_points.json`). Its definition has to
say so.

## 4. An older period from the first tag

No item is over 1% of member months in either index over all years. In single years
these are, and nothing was changed for them: revenue in 2019 (1.3% and 1.2%); and in the
S&P 500 alone depreciation in 2016 and 2017 (1.2% and 1.1%), cash in 2020, 2022 and 2024
(1.1% each) and long_term_debt in 2021 (1.1%).

## 5. The five points, as ruled on 24 Dec 2026 and built

**1. Two bases.** Twelve months are the year, plus the year to date, less the same part of
the year before. Where that earlier part had been filed again at a value over 10% from the
first, the figure is blank.
- Only versions public by the day the figure is dated are compared, so a later filing never
  blanks an earlier day. The lead reads "versions" as every one public by then, not the
  newest alone: 247 of 16,815 blanks turn on that.
- No later tag fills the blank, and no older period. Revenue alone may use its last full
  year, from the same tag: a full year now stands in for 5.0% and 4.9% of member months, up
  from 3.2% and 3.1%. Gross profit does not follow it.
- **A known limit: often there is no second version to compare**, and a wrong figure can then
  stand. The table below gives it by item, S&P 500 then S&P 400. The first two columns are
  shares (%) of all member months, the last of the figures put together from pieces.
- **And the ruling holds the earlier part to itself, not the year to its parts.** Wynn's
  case in Section 6 is one it cannot see.

| Item | Blank for two bases | No second version | Of the figures put together |
|---|---|---|---|
| revenue | 1.9, 2.0 | 2.1, 2.0 | 3.3, 3.3 |
| cost_of_revenue | 1.1, 1.3 | 1.7, 1.9 | 4.9, 5.6 |
| gross_profit | 1.3, 1.5 | 1.2, 1.1 | 3.1, 2.7 |
| operating_income | 1.9, 2.6 | 0.5, 0.5 | 0.8, 1.0 |
| pretax_income | 2.2, 2.4 | 2.8, 3.1 | 4.3, 4.8 |
| income_tax | 3.3, 3.1 | 0.5, 0.8 | 0.7, 1.1 |
| net_income | 0.8, 1.0 | 0.8, 1.3 | 1.1, 1.8 |
| interest_expense | 0.7, 0.7 | 1.2, 1.2 | 2.1, 2.3 |
| overheads | 1.4, 1.5 | 0.5, 0.5 | 1.2, 1.5 |
| research_and_development | 0.6, 0.5 | 0.3, 0.4 | 1.6, 2.5 |
| depreciation | 1.1, 1.2 | 1.2, 1.3 | 2.1, 2.2 |
| operating_cash_flow | 1.8, 1.7 | 2.5, 3.0 | 3.6, 4.3 |
| capital_spending | 1.0, 1.0 | 0.6, 1.1 | 1.0, 1.8 |
| dividends_paid | 0.1, 0.2 | 1.2, 1.0 | 2.1, 2.3 |
| buybacks | 0.3, 0.3 | 2.3, 2.8 | 4.3, 6.4 |
| shares_sold | 0.2, 0.3 | 0.9, 0.7 | 4.8, 4.7 |
| debt_raised | 0.2, 0.2 | 3.6, 2.0 | 11.2, 10.7 |
| debt_repaid | 0.4, 0.3 | 2.5, 1.8 | 7.3, 6.7 |

**2. A period not yet over.** A fact whose period ends after the day it became public is
not read: 116 facts in the S&P 500 and 177 in the S&P 400 (`filed_figures.json`).

**3. A bank's revenue** is before its interest cost. The table is unchanged. The skill says
what it means, and an entry that uses revenue says what it does with banks.

**4. A blank read as zero.** The table marks each item and period for which a figure other
than zero was filed, under any tag the item has or had, from the day it was public. The
helper's column `may_be_zero` is True only for a blank without the mark, beside an operating
cash flow. A blank for two bases is never one. A feature still needs its registered
definition to say so. The share of blanks that carry the mark: shares_sold 49% and 50%,
debt_raised 31% and 22%, debt_repaid 25% and 21%, buybacks 20% and 23%, capital_spending 20%
and 17%, dividends_paid 8% and 8%.

**5. Transition reports** (10-KT, 10-QT) are not read: a known limit, 0.1% of member months
or less for every item.

**Known limits, too small to rule on**: Mohawk's own 2014 report gives a `Revenues` of minus
116 million, handed over in one member month of the S&P 500. Two values for one period
became public on the same day 5 and 7 times; the first in SEC's order is kept.

## 6. What is still wrong, for the owner

**The ten strangest figures** over assets, chosen by a rule and read against the filings'
own data as SEC holds it. Of the ten, one annual report of an earlier year is on disk as
text (Apache's); no other page was read, and nothing was fetched.

| Company, month | What was handed | Reading |
|---|---|---|
| YUM, Nov 2016 | 367,005,511 million shares | **Wrong**: a million times too large. A year before: 431 million |
| Arthur J. Gallagher, Jun 2020 | 189,621,000 million shares | **Wrong**: a million times too large. A year before: 185 million |
| PG&E, Jan 2016 | 490,177,833 million shares | **Wrong**: a million times too large. A year before: 475 million |
| Antero Midstream, Mar 2020 | debt of 2,892,249 million | **Wrong**: a thousand times too large. Four later filings say 2,892 million |
| Hill-Rom, Dec 2021 | assets of 4,999 dollars | **Wrong**: given in millions. A year before: 4,671 million. The whole balance sheet is so, and buybacks have the wrong sign |
| Wynn, Dec 2022 | shares sold: minus 837 million | **Wrong**: the year 2021 says 4.7 million, its own first nine months 841.9 million |
| Apache, Mar 2016 | depreciation of 29,372 million | Right: write-downs are in the line. The 2014 page adds up the same way |
| WestRock, Sep 2016 | assets a year before: 10 dollars | Right as filed: the new holding company, before the merger |
| Amcor, Jun 2020 | assets a year before: 130 dollars | Right as filed: the same |
| Linde, Dec 2018 | assets of 8.9 million | Right as filed: the same. The liabilities beside it are the old company's, of another day |

**How far the slips reach** (`filed_slips.json`, its method committed at `ea0196e` before it
ran), of 50,953 and 40,400 member months:

**A. Below zero in a line that cannot be**, such as a payment, a receipt or a debt.
- 894 figures in the S&P 500 and 644 in the S&P 400. Three quarters are put together from
  pieces, as Wynn's; the rest were filed so.
- By item, shares_sold has most: 0.81% and 0.66% of member months. Next is debt_raised, 0.41%
  and 0.28%. No other item is over 0.25%.
- *Suggested*: such a figure is blank, as for two bases: nothing fills it, and it is never
  read as zero. It costs just those shares. It would not take out a wrong figure of this
  kind that stays above zero.

**B. Another scale.** A later filing, or the next period, shows a figure to be a hundred times
off or more.
- At least these member months: share counts 85 and 63, balances 261 and 131, flows 311 and
  254. (Hill-Rom filed nothing later, so its case is not among them.)
- **The lab's own market caps are not touched**: beside a wrong share count, 301 were looked at
  and all lie between 1.0 and 115 billion dollars (`filed_table_changes.json`).
- *A rule was measured and is not suggested*: blank where the figure is a hundred times off the
  company's last one. For the share counts, assets, liabilities and equity it catches 94
  slips, misses 83, and blanks 253 others: real changes, and often the right figure that
  follows a slip.
- *Suggested*: a known limit. The verdict is taken on ranks, so a wrong figure is one name in
  the wrong place that month, however large it is. An entry that needs a company's size uses
  the lab's market cap and not a filed share count.

**C. A new holding company's own balance sheet**, before its merger (WestRock, Amcor, Linde).
*Suggested*: a known limit. Among assets, a jump of a hundred times that no later filing shows to
be wrong stands in 9 member months of each index: 7 companies, Hill-Rom among them.
