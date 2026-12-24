# The filed figures: built, ruled on and checked

Written 24 Dec 2026, and brought up to date that day after each round of the owner's rulings:
two on the first checks, one on the red team's review
(`research/reviews/filed_figures_review.md`) and one on the check of WS-02 before its first
run. The design is `research/plans/filed-figures-design.md`, the items
`filed-figures-items.md`. Every method and pass rule was committed before its data was
read. No return was read but the baseline's own, and no call was made. Figures are from
the result files in `research/workstreams/phase_2/results/`, named in each section. The
earlier files are kept, with `_run1` to `_run4` in their names. A test holds the tables of
Sections 2, 3, 5 and 7 to those files (`tests/research/test_report_02b.py`), but for the
sizes in Section 6.

## Bottom line

- **The filed figures are ready to use.** 40 items for every member month of both indexes,
  through one helper. WS-01, WS-02 and WS-03 no longer wait for them.
- **They do what their rules say.** A second reader, written from the words alone, was set
  beside every cell a feature can be handed: 4,773,880. Three differ, one figure of one
  company, read and let through. Built from only the filings public by each of 18 days, 20.2
  million rows came out the same. The baseline passes its rule.
- **A name is handed its own company's filings**, checked against sources the lab's lists were
  not made from. Six names had another company's in 18 member months; they are ruled one by one.
- **A blank is now much less often a zero.** Of the debt lines' blanks that could be read as
  zero, 41% to 92% no longer can, by item and index. No figure, and no figure a year before, was
  lost for more than 2.3% of an item's member months.
- **Some wrong figures are left, and they are known limits.** They are slips in the filings
  themselves (Section 6). A figure at another scale, where one can be shown, touches at
  most 0.16% of member months in any item.

## 1. The checks

| Check | Result |
|---|---|
| 1. Every figure read a second way, the figure a year before, and every blank that may be a zero (`filed_check_two_ways.json`) | **PASSES.** 3,654,120 compared, none unexplained; 3 read one by one (Section 7). With the rulings that change a figure put back, coverage is the old page's. The year before is compared since the review, and never was before. A table spoiled by hand on 24 Dec, before the last rulings (one value moved by 1%, one figure dated a day later), was seen both times |
| 2. The items shared with `one.pit` (`filed_check_engine.json`) | **PASSES.** 224,034 compared, none unexplained: 1,174 are blank for two bases, 13 are periods not yet over, 11 are blank below zero |
| 3. A sample held to the filings (`filed_check_filings.json`) | **The same at each of the four runs.** 108 figures of 23 annual reports, and 296 twelve months of Visa and Berkshire Hathaway, all equal in value |
| 4. No lookahead (`filed_check_no_lookahead.json`) | **PASSES.** Nine days in each index, one a year, every company: 8,070 companies and days, 20,205,293 rows, none different. A row dated too early was planted 8,043 times and seen each time |
| 5. What is still extreme (`filed_check_extremes.json`) | The ten strangest are read in Section 6. Each is right as filed or a known limit. The last run chose the same ten |
| 6. Whose filings each month hands over (`filed_check_right_company.json`) | **PASSES.** 22,703 cases, none unread, one of them read since. All 18 member months ruled one by one are as ruled. Another company's filings planted in 8 names are seen in all 8. On the tables before the rulings it did not pass, as it should not (`_run1`) |
| 7. The red team's reader, with the new rules, written from the words alone (`filed_second_compare.json`) | **PASSES.** 4,773,880 cells, every month: 3 differ, read one by one (Section 7). Every figure both hand over has the same day |
| The 2021-26 baseline, held to the one before (`review_24_dec_compare.json`) | **PASSES ITS RULE.** 2,905 values, 2,904 equal. The one that may differ, the commit it ran at, does |
| All long-term debt made from two parts (`filed_debt_total.json`, 23 Dec) | **FAILED**: off by over 1% in 15.5% of periods, against a line of 10%. The item is its own tag alone |

**Check 3's 23 figures that code did not find** are the same 23 each time: ten were read by
eye on 23 Dec and are the table's, and 13 stand beyond the part of the report kept on disk.
Its code fails 10 of the 296 on their day alone, for the reason found that day: the copy on
disk of Berkshire's 2014 year is a later report. TCF Financial's revenue is a bank's
(Section 5, point 3).

**A fault of the first table, found on the way and put right.** A company sometimes gives
a year again, later, with its days a little off. The first table could then take the later
filing's version and lose the earlier figure: a small lookahead. Now the first made
public is kept, as the design says. 6,870 of 2.86 million figures changed for it
(`filed_table_changes.json`). Check 1 could not see it on 23 Dec, because its second way then
chose the pieces as the table did. Both now keep the first made public. This page said until
the red team's review that check 4 would see such a fault by itself. It is not shown to: the
review planted it in 12 sets of filings whose rows it changes, and neither check saw it. It
moved nothing a feature is handed in the window there (its issue 12).

**What the checks do not show** (the review, issues 7 and 8)
- **Check 1 is one reading typed twice.** Its second way has the table's own tolerances, order of
  choice, 10% measure, forms and acceptance days. It shows that the two agree, not that the
  reading is what the words say. The second reader of Section 7, written from the words alone, is
  that test.
- **No check covers the acceptance day.** A maker that dated every figure by its filing day would
  pass them all. One unit test holds the function, and the review, which read the acceptance times
  itself, found the same day for every figure. It costs nothing today.
- **Checks 1 and 4 take whose filings a name has from the same lists as the table**, so a wrong
  company agrees with itself. That is what check 6 is for.

## 2. Coverage beside the old page

The share (%) of member months with a figure in date. "a > b" is the old page, then the
finished table; one number means no change. Every item and year is in
`filed_check_two_ways.json`. Items not shown did not change, or fell by under 6 points.
Gross profit and liabilities include the figure made from two others.

**S&P 500**

| Item | 2016 | 2017 | 2018 | 2019 | 2020 | 2022 | 2024 | All |
|---|---|---|---|---|---|---|---|---|
| revenue | 89.5 > 83.4 | 89.1 > 83.3 | 84.2 > 83.0 | 83.7 > 92.7 | 95.1 > 96.9 | 96.0 > 97.1 | 97.4 > 97.3 | 91.6 |
| cost_of_revenue | 54.8 > 29.0 | 55.3 > 29.0 | 53.3 > 30.0 | 53.0 > 49.5 | 58.8 > 56.8 | 58.2 > 56.8 | 58.5 > 58.1 | 56.4 > 46.3 |
| gross_profit | 34.8 > 44.5 | 35.7 > 45.2 | 34.9 > 45.4 | 34.5 > 55.6 | 35.7 > 59.4 | 35.3 > 58.6 | 36.7 > 59.6 | 35.5 > 53.7 |
| liabilities | 62.7 > 99.2 | 63.3 > 99.3 | 64.2 > 99.2 | 65.3 > 99.3 | 65.8 > 99.5 | 67.8 > 99.4 | 69.4 > 100.0 | 65.8 > 99.4 |
| overheads | 75.7 > 52.7 | 76.0 > 52.2 | 76.2 > 51.6 | 76.7 > 52.9 | 77.3 > 53.8 | 78.5 > 53.9 | 78.8 > 54.7 | 77.2 > 53.2 |
| depreciation | 92.2 > 75.7 | 91.9 > 76.6 | 92.9 > 78.5 | 93.3 > 79.2 | 93.8 > 79.7 | 93.7 > 78.8 | 95.1 > 81.1 | 93.2 > 78.5 |
| shares_sold | 56.7 > 27.1 | 54.8 > 27.2 | 55.2 > 26.2 | 54.9 > 27.1 | 53.4 > 27.0 | 53.6 > 27.1 | 53.2 > 25.0 | 54.2 > 26.8 |
| payables | 76.7 > 68.5 | 75.6 > 67.3 | 74.6 > 66.3 | 74.4 > 65.7 | 74.6 > 65.8 | 75.1 > 66.4 | 74.3 > 66.3 | 75.2 > 66.7 |
| long_term_debt | 87.2 > 75.8 | 86.9 > 75.4 | 86.1 > 75.1 | 85.5 > 74.5 | 85.9 > 75.3 | 86.3 > 74.9 | 86.8 > 75.5 | 86.4 > 75.2 |
| debt_due_in_a_year | 74.7 > 52.1 | 73.6 > 51.6 | 74.0 > 51.7 | 71.7 > 49.8 | 72.2 > 51.5 | 73.6 > 54.1 | 73.8 > 54.1 | 73.2 > 52.2 |
| short_term_borrowings (new) | 27.6 | 26.2 | 26.5 | 26.2 | 27.4 | 26.3 | 26.4 | 26.7 |
| current_debt_all (new) | 24.4 | 25.0 | 24.9 | 24.2 | 23.0 | 21.0 | 21.3 | 23.0 |
| long_term_debt_total (new) | 45.3 | 45.2 | 45.3 | 44.8 | 46.3 | 46.7 | 49.2 | 46.1 |

**S&P 400**

| Item | 2016 | 2017 | 2018 | 2019 | 2020 | 2022 | 2024 | All |
|---|---|---|---|---|---|---|---|---|
| revenue | 81.9 > 74.3 | 81.1 > 72.9 | 75.9 > 72.4 | 77.4 > 86.9 | 91.4 > 93.8 | 92.0 > 94.1 | 92.8 > 93.9 | 85.8 > 85.6 |
| cost_of_revenue | 53.2 > 30.8 | 52.2 > 30.3 | 49.5 > 29.7 | 49.3 > 45.5 | 54.9 > 53.3 | 56.5 > 54.6 | 56.9 > 56.3 | 53.6 > 44.8 |
| gross_profit | 41.6 > 49.4 | 41.8 > 49.7 | 40.2 > 48.7 | 40.5 > 53.5 | 41.2 > 55.7 | 43.6 > 58.2 | 43.5 > 59.9 | 41.8 > 54.2 |
| liabilities | 67.7 > 98.0 | 68.6 > 98.2 | 70.0 > 98.5 | 71.3 > 98.5 | 73.3 > 98.9 | 75.5 > 99.4 | 77.8 > 99.5 | 72.4 > 98.8 |
| overheads | 74.5 > 45.9 | 75.7 > 46.9 | 73.7 > 45.5 | 74.0 > 46.2 | 75.3 > 47.3 | 74.5 > 48.6 | 77.0 > 49.8 | 75.0 > 47.4 |
| depreciation | 90.5 > 79.7 | 91.5 > 81.9 | 91.8 > 81.5 | 92.5 > 81.3 | 92.6 > 81.7 | 90.7 > 79.0 | 92.5 > 79.8 | 91.6 > 80.6 |
| shares_sold | 58.5 > 26.8 | 58.2 > 25.5 | 57.0 > 24.3 | 54.5 > 21.4 | 52.3 > 21.2 | 52.6 > 23.5 | 49.0 > 20.8 | 54.0 > 23.1 |
| payables | 70.4 > 62.5 | 70.7 > 63.1 | 70.9 > 63.4 | 71.0 > 64.6 | 69.3 > 63.6 | 71.1 > 66.5 | 71.8 > 67.3 | 70.6 > 64.5 |
| long_term_debt | 77.4 > 63.8 | 78.4 > 64.3 | 78.3 > 63.3 | 76.8 > 62.4 | 75.0 > 59.7 | 75.6 > 60.9 | 76.5 > 62.6 | 76.5 > 62.1 |
| debt_due_in_a_year | 60.0 > 46.1 | 59.0 > 45.9 | 58.3 > 45.3 | 58.5 > 45.3 | 56.8 > 44.5 | 55.5 > 45.1 | 58.5 > 47.8 | 57.7 > 45.5 |
| short_term_borrowings (new) | 14.7 | 14.9 | 16.0 | 16.4 | 16.9 | 15.4 | 18.2 | 16.0 |
| current_debt_all (new) | 13.7 | 12.8 | 13.0 | 11.9 | 9.5 | 10.9 | 11.8 | 11.5 |
| long_term_debt_total (new) | 44.5 | 43.8 | 42.3 | 43.1 | 45.0 | 44.6 | 46.0 | 44.1 |

**Gross profit's thinner years, 2016 to 2018, are a known limit** (the owner, 24 Dec
2026). The dropped tag `CostOfGoodsSold` stays dropped. An entry that uses gross profit
gives its coverage by year.

## 3. The well-known signals, counted again

| Signal | S&P 500: 2016 | 2017 | 2018 | 2019 | 2020 | 2022 | 2024 | All |
|---|---|---|---|---|---|---|---|---|
| **Gross profit over assets** | 57.0 > 44.7 | 57.6 > 45.2 | 55.8 > 45.7 | 56.0 > 56.3 | 60.8 > 59.6 | 59.0 > 58.5 | 59.9 > 59.6 | 58.3 > 53.9 |
| Sales yield | 79.8 > 74.5 | 86.4 > 80.7 | 81.7 > 80.5 | 81.4 > 90.2 | 92.7 > 94.5 | 93.9 > 94.8 | 95.8 > 95.7 | 88.4 > 88.5 |
| Operating income over enterprise value | 59.6 > 52.8 | 64.5 > 56.7 | 64.9 > 57.2 | 65.2 > 58.4 | 66.5 > 60.9 | 67.7 > 61.4 | 69.2 > 63.3 | 65.7 > 59.1 |
| Piotroski's inputs | 45.1 > 29.1 | 45.3 > 27.9 | 40.8 > 28.8 | 39.4 > 40.1 | 48.2 > 45.4 | 48.6 > 45.3 | 49.7 > 46.6 | 45.9 > 39.0 |
| Debt over assets | 88.5 > 76.0 | 88.5 > 75.8 | 87.8 > 75.7 | 87.3 > 75.1 | 87.8 > 75.8 | 88.3 > 76.0 | 89.3 > 76.3 | 88.2 > 75.8 |
| Net debt raised over assets | 67.4 > 64.3 | 66.3 > 62.8 | 67.6 > 63.5 | 66.7 > 62.1 | 67.6 > 62.8 | 70.3 > 63.8 | 70.9 > 64.2 | 68.4 > 63.4 |
| Altman's inputs | 58.1 > 52.2 | 62.7 > 55.7 | 58.5 > 55.6 | 57.2 > 62.5 | 66.4 > 66.8 | 68.3 > 68.2 | 70.0 > 69.9 | 63.8 > 62.6 |

| Signal | S&P 400: 2016 | 2017 | 2018 | 2019 | 2020 | 2022 | 2024 | All |
|---|---|---|---|---|---|---|---|---|
| **Gross profit over assets** | 56.9 > 49.2 | 56.5 > 49.5 | 54.3 > 48.8 | 54.3 > 54.1 | 57.6 > 56.4 | 59.1 > 58.3 | 60.3 > 59.9 | 57.3 > 54.3 |
| Sales yield | 73.5 > 66.4 | 79.5 > 71.3 | 74.4 > 70.7 | 76.1 > 85.5 | 90.2 > 92.5 | 90.7 > 92.8 | 90.9 > 92.0 | 83.6 > 83.4 |
| Operating income over enterprise value | 58.3 > 50.5 | 63.3 > 55.0 | 63.0 > 52.8 | 60.5 > 51.4 | 59.5 > 50.3 | 57.0 > 50.0 | 59.1 > 52.9 | 59.8 > 51.7 |
| Piotroski's inputs | 40.6 > 29.2 | 40.5 > 27.5 | 36.1 > 25.5 | 32.4 > 33.3 | 40.2 > 37.3 | 41.8 > 39.7 | 43.0 > 41.2 | 39.6 > 34.3 |
| Debt over assets | 78.7 > 64.2 | 79.7 > 64.5 | 80.4 > 63.9 | 78.7 > 62.9 | 77.8 > 60.9 | 77.6 > 62.0 | 79.0 > 63.4 | 78.6 > 62.8 |
| Net debt raised over assets | 56.0 > 52.2 | 53.8 > 51.1 | 53.4 > 48.9 | 53.9 > 50.1 | 52.5 > 48.0 | 48.6 > 43.5 | 53.4 > 45.2 | 52.3 > 47.7 |
| Altman's inputs | 56.7 > 48.4 | 60.1 > 51.2 | 55.8 > 50.0 | 53.7 > 59.1 | 63.2 | 64.0 > 63.3 | 66.7 > 66.5 | 60.7 > 58.5 |

The other nine fell by at most 2.4 points (accruals, to 93.8% and 92.4%).

**Debt over assets** gets most of its loss back if an entry may also use
`long_term_debt_total`: 86.9% and 77.1% on the first table (`filed_open_points.json`). Its
definition has to say so.

## 4. An older period from the first tag

No item is over 1% of member months in either index over all years. In single years
these are, and nothing was changed for them: revenue in 2019 (1.3% and 1.2%); and in the
S&P 500 alone depreciation in 2016 and 2017 (1.2% and 1.1%), cash in 2020, 2022 and 2024
(1.1% each) and long_term_debt in 2021 (1.1%).

## 5. The rulings of 24 Dec 2026, as built

**1. Two bases.** Twelve months are the year, plus the year to date, less the same part of
the year before. Where that earlier part had been filed again at a value over 10% from the
first, the figure is blank.
- The 10% is of the larger of the two values, so a second version up to 11.1% above the first
  is let stand (the review, issue 6; the code stands, and the words were put right). By the
  narrower words 201 and 177 more cells would be blank.
- A period is its exact first and last day. A part given again with its days a little off is not
  a second version.
- Only versions public by the day the figure is dated are compared, so a later filing never
  blanks an earlier day. Every one public by then is compared, not the newest alone: 247 of
  16,815 blanks turn on that (`filed_table_changes.json`).
- No later tag fills the blank, and no older period. Revenue alone may use its last full
  year, from the same tag: a full year now stands in for 5.0% and 4.9% of member months, up
  from 3.2% and 3.1%. Gross profit does not follow it. (The owner let these readings stand.)
- **A known limit: often there is no second version to compare**, and a wrong figure can then
  stand. The table gives it by item, S&P 500 then S&P 400. The first two columns are shares
  (%) of all member months, the last of the figures put together from pieces.
- **And the ruling holds the earlier part to itself, not the year to its parts.** Where the
  year is on another basis than its own nine months and the sum stays above zero, a wrong
  figure can stand too: a known limit.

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
| shares_sold | 0.2, 0.3 | 0.8, 0.6 | 4.7, 4.3 |
| debt_raised | 0.2, 0.2 | 3.5, 2.0 | 11.2, 10.9 |
| debt_repaid | 0.4, 0.3 | 2.5, 1.8 | 7.2, 6.7 |

**2. A period not yet over.** A fact whose period ends after the day it became public is
not read: 116 facts in the S&P 500 and 177 in the S&P 400 (`filed_figures.json`).

**3. A bank's revenue** is before its interest cost. The table is unchanged. The skill says
what it means, and an entry that uses revenue says what it does with banks.

**4. A blank read as zero.** The table marks each item and period for which a figure other
than zero was filed, from the day it was public: under any tag the item has or had, and since
that evening any other tag for the same line. The helper's column `may_be_zero` is True only for
a blank without the mark, beside an operating cash flow, and only for 16 of the 40 items
(Section 7). The mark is looked for in the 365 days up to that cash flow's last day, and for a
balance 374, not on the last day alone. A figure blanked by a ruling is never one. A feature
still needs its registered definition to say so. Of the blanks beside an operating cash flow,
the share that may not be read so: debt_repaid 86% and 82%, debt_raised 80% and 78%,
shares_sold 78% and 77%, buybacks 33% and 36%, dividends_paid 29% and 23%, and capital_spending
all, since it is off the list.

**5. Transition reports** (10-KT, 10-QT) are not read: a known limit, 0.1% of member months
or less for every item.

**6. Below zero.** In a line that can never be below zero, a figure that is, is blank, as for
two bases. So is one put together or made from it.
- The list was settled on what each line means and committed before anything was built
  (`filed-figures-items.md`, Section 6, at `2e6cdc4`): 23 of the 40 items.
- Depreciation, debt due in a year and all current debt are not on it. Banks give the first net
  of accretion, and issue costs can take the other two a little below zero.
- What it blanks, as a share (%) of member months, with their number:

| Item | S&P 500 | S&P 400 |
|---|---|---|
| shares_sold | 1.21 (614) | 1.0 (406) |
| debt_raised | 0.43 (217) | 0.28 (115) |
| debt_repaid | 0.14 (73) | 0.2 (81) |
| buybacks | 0.15 (76) | 0.09 (37) |
| dividends_paid | 0.13 (67) | 0.02 (7) |
| capital_spending | 0.08 (43) | 0.06 (23) |
| long_term_debt_total | 0.04 (21) | 0.0 (0) |
| long_term_debt | 0.0 (0) | 0.04 (15) |
| preferred_stock | 0.0 (0) | 0.01 (6) |
| shares_engine_tag | 0.01 (3) | 0.0 (0) |

- shares_sold loses more than the 0.81% and 0.66% measured before the ruling, because twelve
  months with a piece below zero are blank too, whatever they add up to.

**Known limits, too small to rule on**: Mohawk's own 2014 report gives a `Revenues` of minus
116 million, handed over in one member month of the S&P 500. Two values for one period
became public on the same day 5 and 7 times; the first in SEC's order is kept.

## 6. The wrong figures that are left: known limits

**The ten strangest figures** over assets, chosen by a rule and read against the filings'
own data as SEC holds it. One annual report of an earlier year is on disk as text (Apache's);
no other page was read, and nothing was fetched.

| Company, month | What is handed | Reading |
|---|---|---|
| YUM, Nov 2016 | 367,005,511 million shares | Wrong: a million times too large. A year before: 431 million |
| Arthur J. Gallagher, Jun 2020 | 189,621,000 million shares | Wrong: a million times too large. A year before: 185 million |
| PG&E, Jan 2016 | 490,177,833 million shares | Wrong: a million times too large. A year before: 475 million |
| Antero Midstream, Mar 2020 | debt of 2,892,249 million | Wrong: a thousand times too large. Four later filings say 2,892 million |
| Hill-Rom, Dec 2021 | assets of 4,999 dollars | Wrong: given in millions. A year before: 4,671 million |
| New York Times, Jun 2019 | debt due in a year of minus 254 million | Wrong: filed with the wrong sign. The line is not on the list of ruling 6 |
| Apache, Mar 2016 | depreciation of 29,372 million | Right: write-downs are in the line. The 2014 page adds up the same way |
| WestRock, Sep 2016 | assets a year before: 10 dollars | Right as filed: the new holding company, before the merger |
| Amcor, Jun 2020 | assets a year before: 130 dollars | Right as filed: the same |
| Linde, Dec 2018 | assets of 8.9 million | Right as filed: the same |

Wynn's minus 837 million of shares sold, in the first list of ten, is now blank.

**1. A figure at another scale** (the owner, 24 Dec 2026: a known limit). Counted where another
filing, or the next period, shows a figure to be a hundred times off or more
(`filed_slips.json`). So it is the least it can be: Hill-Rom filed nothing later, and is not in
it. The share (%) of member months it touches, with their number:

| Item | S&P 500 | S&P 400 |
|---|---|---|
| debt_due_in_a_year | 0.16 (84) | 0.12 (47) |
| shares_engine_tag | 0.13 (65) | 0.13 (51) |
| debt_repaid | 0.12 (61) | 0.1 (40) |
| debt_raised | 0.11 (56) | 0.08 (33) |
| current_debt_all | 0.09 (45) | 0.02 (7) |
| income_tax | 0.03 (16) | 0.08 (31) |
| short_term_borrowings | 0.08 (40) | 0.05 (19) |
| net_income | 0.05 (24) | 0.04 (16) |
| cash | 0.04 (19) | 0.05 (19) |
| pretax_income | 0.02 (10) | 0.04 (16) |
| buybacks | 0.02 (9) | 0.04 (17) |
| shares_sold | 0.04 (19) | 0.03 (11) |
| shares_cover_page | 0.04 (20) | 0.03 (12) |
| long_term_debt_total | 0.02 (8) | 0.04 (16) |
| operating_income | 0.01 (6) | 0.03 (14) |
| equity | 0.03 (17) | 0.0 (2) |
| retained_earnings | 0.03 (13) | 0.01 (6) |
| revenue | 0.01 (6) | 0.02 (10) |
| operating_cash_flow | 0.02 (10) | 0.0 (0) |
| capital_spending | 0.0 (0) | 0.02 (8) |
| assets | 0.02 (8) | 0.0 (0) |
| cost_of_revenue | 0.01 (3) | 0.0 (0) |
| depreciation | 0.0 (0) | 0.01 (6) |
| dividends_paid | 0.0 (0) | 0.01 (6) |
| short_term_investments | 0.01 (5) | 0.01 (4) |
| current_assets | 0.01 (4) | 0.0 (0) |
| inventory | 0.01 (3) | 0.0 (0) |
| payables | 0.0 (0) | 0.01 (3) |
| goodwill | 0.01 (6) | 0.01 (3) |
| long_term_debt | 0.0 (0) | 0.01 (5) |
| minority_interest | 0.01 (5) | 0.0 (0) |
| liabilities | 0.0 (2) | 0.0 (0) |
| plant | 0.0 (2) | 0.0 (0) |

- None was found in gross_profit, interest_expense, overheads, research_and_development,
  current_liabilities, receivables and preferred_stock.
- **The lab's own market caps are not touched**: beside a wrong share count, 301 were looked at
  and all lie between 1.0 and 115 billion dollars (`filed_table_changes.json`).
- The verdict is taken on ranks, so a wrong figure is one name in the wrong place that month,
  however large it is.
- **An entry that uses a change in the filed share count says in its registered definition what
  size of change it treats as blank.** The skill says so.
- A rule was measured and not taken: blank where a figure is a hundred times off the company's
  last one. For the share counts, assets, liabilities and equity it catches 94 slips, misses
  83, and blanks 253 others, often the right figure that follows a slip.

**2. A new holding company's own balance sheet, before its merger** (WestRock, Amcor, Linde): a
known limit (the same day). Among assets, a jump of a hundred times that no later filing shows
to be wrong stands in 9 member months of each index: 7 companies, Hill-Rom among them. The
review counted it another way, by the months between a merger and the new company's first real
report: 15 in the S&P 500 (FTI, Linde, SW, SKYD) and 1 in the S&P 400 (ARRS, since ruled).

**An old company's figures after a change** (the review, issue 11). Where a change of company was
not ruled carried on, the earlier company's figures stand until the new one first reports: 8 and
9 member months. Late, never early.

**3. Below zero in a line that is not on the list** (written down without asking: under 1% of
member months). As filed: debt_due_in_a_year 16 and 29 member months, current_debt_all 0 and 13,
depreciation 6 and 33. Put together: depreciation 19 and 63, revenue 0 and 6. Many are right, a
bank's net accretion above all. Some are a wrong sign, as the New York Times's.

The sizes in this section were counted on the third set of tables. The figures' own rows are
the same in the fourth, but for the 18 member months ruled one by one.

## 7. The red team's review and the check of WS-02: what was decided, and what it takes

The rules are 14 to 19 of the design, each written and committed before its data was counted.
The counts are `filed_decisions_count.json`: the test window's member months, 50,953 in the
S&P 500 and 40,400 in the S&P 400, before the decisions and after. Every change is put down to
a decision; none was left over. **No item loses over 5% of its member months in figures or in
the figure a year before.**

**Whose filings (rule 16).** Six names had another company's filings, or a later one's too
early, in 18 member months, 15 of them in the window. Paramount Global (SKYD) now has its own.
JCI, CB, KNX and AVGO are blank there, and so is ARRS, whose own facts are not on disk. JCI's market cap is blank
in 8 member months. An item loses at most 10 member months in the S&P 500 and 3 in the S&P 400.
The universe table and the controls keep the company they had: a known limit. **DISCK has no
filings and no price file** (76 member months): a known limit.

**When a blank may be a zero (rules 14, 17 and 19).** `may_be_zero` is given for the 16 items
below, of which a company can truly have none. The other 24 never have it: 144,541 and 125,480
blanks of theirs lose it, gross profit (19,979 and 15,332) and cost of revenue most.
For the 16 the table gives the zeros held back, of those that were handed before, and how many
each rule holds back by itself: 17, another tag for the same line; 19, last year's balance; 14,
an interest cost beside five blank debt items. One flag can be under two or three of them.

| Item | Zeros held back, S&P 500 | By rules 17; 19; 14 | Zeros held back, S&P 400 | By rules 17; 19; 14 |
|---|---|---|---|---|
| buybacks | 1,418 of 9,499 (14.9%) | 1,418; 0; 0 | 1,815 of 10,378 (17.5%) | 1,815; 0; 0 |
| dividends_paid | 2,287 of 10,407 (22.0%) | 2,287; 0; 0 | 2,124 of 12,755 (16.7%) | 2,122; 0; 0 |
| shares_sold | 10,199 of 17,772 (57.4%) | 10,199; 0; 0 | 7,728 of 14,385 (53.7%) | 7,726; 0; 0 |
| debt_raised | 11,167 of 15,841 (70.5%) | 11,167; 0; 0 | 13,833 of 19,463 (71.1%) | 13,831; 0; 0 |
| debt_repaid | 14,054 of 17,418 (80.7%) | 14,054; 0; 0 | 13,424 of 17,373 (77.3%) | 13,422; 0; 0 |
| long_term_debt | 3,945 of 5,495 (71.8%) | 3,287; 2,975; 2,997 | 5,830 of 7,774 (75.0%) | 4,778; 4,105; 4,666 |
| debt_due_in_a_year | 5,068 of 11,735 (43.2%) | 2,205; 1,702; 3,366 | 6,443 of 14,926 (43.2%) | 2,225; 1,597; 5,086 |
| short_term_borrowings | 18,210 of 34,433 (52.9%) | 15,210; 10,950; 3,542 | 12,771 of 31,103 (41.1%) | 8,447; 5,659; 5,204 |
| current_debt_all | 29,091 of 35,880 (81.1%) | 26,141; 19,702; 3,442 | 24,313 of 33,048 (73.6%) | 20,014; 14,912; 5,247 |
| long_term_debt_total | 18,264 of 19,760 (92.4%) | 17,619; 14,602; 3,058 | 15,356 of 17,219 (89.2%) | 14,396; 11,581; 4,771 |
| short_term_investments | 3,329 of 33,111 (10.1%) | 3,082; 2,543; 0 | 2,180 of 30,640 (7.1%) | 2,028; 1,639; 0 |
| minority_interest | 2,414 of 22,738 (10.6%) | 2,253; 2,086; 0 | 1,862 of 22,860 (8.1%) | 1,698; 1,468; 0 |
| preferred_stock | 1,342 of 28,362 (4.7%) | 1,264; 1,094; 0 | 553 of 23,570 (2.3%) | 510; 452; 0 |
| goodwill | 344 of 5,202 (6.6%) | 290; 299; 0 | 514 of 5,943 (8.6%) | 457; 472; 0 |
| inventory | 3,615 of 19,351 (18.7%) | 3,555; 3,021; 0 | 2,723 of 16,818 (16.2%) | 2,694; 2,149; 0 |
| research_and_development | 546 of 28,871 (1.9%) | 545; 0; 0 | 356 of 24,842 (1.4%) | 354; 0; 0 |

- **The other tags** are `research/lab/filed_other_tags.py`: the WS-02 check's own lists in
  whole, and more names that say the same line, settled by meaning before anything was counted.
  The owner let the added ones stand. Each can only hold a zero back.
- **The lists are not complete**: tags that fewer than five companies filed were not read. The
  interest-cost rule covers part of it.
- **`AvailableForSaleSecuritiesCurrent` gives no figure.** It was to be read as a last tag of
  short_term_investments if it passed a test, and it failed: over 1% apart in 95 of 205 cases,
  against a line of 10% (`filed_investments_tag.json`).

**The figure a year before, filed again (rule 15).** Blank where its period had been filed
again, by the view's day, at a value over 10% from the first. The table gives what the rule
takes, and the share (%) of all member months that now have a figure a year before. An entry on
a change over a year gives that coverage, by year.

| Item | The year before, S&P 500 | Has one | The year before, S&P 400 | Has one |
|---|---|---|---|---|
| income_tax | 1,037 of 46,202 (2.24%) | 88.6 | 622 of 35,866 (1.73%) | 87.2 |
| revenue | 853 of 44,598 (1.91%) | 85.8 | 652 of 33,019 (1.97%) | 80.1 |
| pretax_income | 672 of 42,775 (1.57%) | 82.6 | 462 of 32,962 (1.4%) | 80.4 |
| operating_income | 568 of 36,813 (1.54%) | 71.1 | 483 of 28,087 (1.72%) | 68.3 |
| research_and_development | 233 of 15,556 (1.5%) | 30.1 | 164 of 10,431 (1.57%) | 25.4 |
| overheads | 342 of 26,165 (1.31%) | 50.7 | 255 of 18,366 (1.39%) | 44.8 |
| gross_profit | 320 of 26,040 (1.23%) | 50.5 | 251 of 20,956 (1.2%) | 51.2 |
| receivables | 373 of 37,652 (0.99%) | 73.1 | 299 of 27,468 (1.09%) | 67.2 |
| cash | 478 of 49,107 (0.97%) | 95.4 | 322 of 38,503 (0.84%) | 94.5 |
| payables | 326 of 33,690 (0.97%) | 65.5 | 214 of 25,679 (0.83%) | 63.0 |
| cost_of_revenue | 215 of 22,224 (0.97%) | 43.2 | 185 of 16,923 (1.09%) | 41.4 |
| inventory | 255 of 29,528 (0.86%) | 57.4 | 179 of 21,628 (0.83%) | 53.1 |
| depreciation | 320 of 38,895 (0.82%) | 75.7 | 362 of 31,608 (1.15%) | 77.3 |
| operating_cash_flow | 370 of 46,376 (0.8%) | 90.3 | 216 of 36,186 (0.6%) | 89.0 |
| debt_raised | 188 of 24,108 (0.78%) | 46.9 | 104 of 11,931 (0.87%) | 29.3 |
| plant | 321 of 43,548 (0.74%) | 84.8 | 223 of 33,475 (0.67%) | 82.3 |
| debt_repaid | 180 of 24,536 (0.73%) | 47.8 | 150 of 15,407 (0.97%) | 37.8 |
| debt_due_in_a_year | 174 of 24,176 (0.72%) | 47.1 | 156 of 16,728 (0.93%) | 41.0 |
| goodwill | 284 of 43,222 (0.66%) | 84.3 | 221 of 32,179 (0.69%) | 79.1 |
| short_term_borrowings | 77 of 12,287 (0.63%) | 24.0 | 56 of 5,758 (0.97%) | 14.1 |
| interest_expense | 222 of 39,219 (0.57%) | 76.5 | 167 of 29,739 (0.56%) | 73.2 |
| capital_spending | 225 of 41,980 (0.54%) | 81.9 | 268 of 31,923 (0.84%) | 78.3 |
| long_term_debt_total | 109 of 21,405 (0.51%) | 41.8 | 121 of 16,350 (0.74%) | 40.2 |
| net_income | 231 of 49,109 (0.47%) | 95.9 | 277 of 38,162 (0.73%) | 93.8 |
| shares_sold | 56 of 12,987 (0.43%) | 25.4 | 33 of 8,815 (0.37%) | 21.7 |
| equity | 189 of 50,155 (0.38%) | 98.0 | 163 of 39,460 (0.41%) | 97.3 |
| current_assets | 152 of 41,758 (0.36%) | 81.6 | 102 of 30,445 (0.34%) | 75.1 |
| current_debt_all | 39 of 10,903 (0.36%) | 21.3 | 29 of 4,317 (0.67%) | 10.6 |
| short_term_investments | 47 of 13,886 (0.34%) | 27.2 | 11 of 6,283 (0.18%) | 15.5 |
| long_term_debt | 118 of 36,879 (0.32%) | 72.1 | 66 of 23,906 (0.28%) | 59.0 |
| retained_earnings | 154 of 48,232 (0.32%) | 94.3 | 120 of 37,134 (0.32%) | 91.6 |
| current_liabilities | 109 of 41,734 (0.26%) | 81.7 | 47 of 30,448 (0.15%) | 75.2 |
| buybacks | 83 of 36,479 (0.23%) | 71.4 | 171 of 23,737 (0.72%) | 58.3 |
| liabilities | 90 of 49,979 (0.18%) | 97.9 | 50 of 39,245 (0.13%) | 97.0 |
| minority_interest | 41 of 25,666 (0.16%) | 50.3 | 27 of 14,795 (0.18%) | 36.5 |
| preferred_stock | 23 of 19,861 (0.12%) | 38.9 | 10 of 13,860 (0.07%) | 34.3 |
| assets | 39 of 50,367 (0.08%) | 98.8 | 39 of 39,543 (0.1%) | 97.8 |
| dividends_paid | 15 of 37,727 (0.04%) | 74.0 | 47 of 24,343 (0.19%) | 60.1 |

- **The two share counts are left out**: a count filed again is most often a split, which the lab
  puts in itself. The rule would have blanked 245 and 170 member months of shares_engine_tag and
  13 and 5 of shares_cover_page (`filed_check_two_ways.json`).
- **A known limit: after a merger the year before can still be another business's.** A balance at
  a quarter's end is seldom filed again. For the five names the review found, total assets a year
  before stand in 47 of 57 member months. The Paramount of 2020 (CBS and Viacom) is a milder form.

| Name | Index | Member months | Blank now | Still handed |
|---|---|---|---|---|
| JCI | S&P 500 | 9 | 0 | 9 |
| KNX | S&P 400 | 12 | 2 | 10 |
| CHFC | S&P 400 | 12 | 3 | 9 |
| HR | S&P 400 | 12 | 2 | 10 |
| COLB | S&P 400 | 12 | 3 | 9 |

**The words that left a choice** (the review, issue 9). The code stood, and the design now says
what it does: when a blank may be zero; the year before, which ended 364 days before, within nine
days; the 10%, of the larger value; the forms read, 10-K, 10-Q, 20-F and 40-F with their
amendments; and one period, its exact first and last day.

**An item is what the company tagged, not a definition** (issue 5). One company's "all long-term
debt" was its mortgage notes alone, 40% of what it owed. The skill gives the tags of every item
that has more than one.

**Read one by one and let through** (the owner, 24 Dec 2026). Neither reading was changed and no
check was loosened. Two cases, 4 member months in all:

| Case | Check | Member months | Why the table stands |
|---|---|---|---|
| ARRS, whose filings, 31 Dec 2015 | 6 | 1 | It is handed ARRIS Group, as ruled. The index's name when it left is the later company's, whose successor notice is of 4 Jan 2016 (0001193125-16-419999) (`filed_right_company_read.csv`) |
| Papa John's (PZZA), operating income a year before, May to July 2020 | 1 and 7 | 3 | One quarter was filed twice on 7 May 2019, at two values. The lab takes the one SEC accepted later (0001558370-19-004276), and is within 10%. The other readings try both (`filed_differences_read.csv`) |

- **A known limit that touches no member month.** On the very day a piece is filed twice the lab
  still tries both values. It dates three figures of Stericycle as filed again on 9 August 2016
  and not on 12 August, and no month is scored between the two.
