# The filed figures: built, checked, and what is left open

Written 24 Dec 2026. The design is `research/plans/filed-figures-design.md`, the items
`filed-figures-items.md`. Every method and pass rule was committed before its data was
read. No return was read and no call was made. Figures are from the result files in
`research/workstreams/phase_2/results/`, named in each section.

## Bottom line

- **The three tables and the helper are built.** 40 items; 1.38 million rows for the
  S&P 500 and 1.48 million for the S&P 400.
- **They follow the approved rules.** Read a second way, all 3,654,120 figures a
  feature would be handed came out the same.
- **But the rules themselves give some wrong figures.** The checks found five places
  no rule covers. They are Section 5, each with its size and a suggestion. **No
  workstream should use the tables before the first three are ruled on.**
- **One made figure failed its test**: all long-term debt from its two parts. The item
  is its own tag alone, as ruled before the count.

## 1. The checks

| Check | Result |
|---|---|
| All long-term debt made from two parts, held to `LongTermDebt` as filed (`filed_debt_total.json`) | **FAILS.** Off by over 1% in 15.5% of periods, against a line of 10%. The pair without leases alone: 12.0% |
| 1. Every figure read a second way (`filed_check_two_ways.json`) | **PASSES.** 3,654,120 compared, none different. The coverage of every item whose tags did not change is the old page's. A table spoiled on purpose (one value moved by 1%, one figure dated a day later) was seen |
| 2. The items shared with `one.pit` (`filed_check_engine.json`) | **PASSES as written**: 224,034 compared, 210,771 the same, none unexplained. See below: two of its "explained" ones are wrong figures |
| 3. A sample held to the filings (`filed_check_filings.json`) | **One difference, for the owner** (a bank's revenue: Section 5, point 3). The rest agree |
| The 2021-26 baseline (`filed_23_dec_compare.json`) | **DOES NOT PASS ITS RULE, by the lead's mistake.** Every score figure is equal. Three fields that name the engine's version differ, because the rule named a baseline run before the pin last moved. Against the one run after the engine's words changed (`engine_words_23_dec_...`), only the pin's two fields and the commit differ. The rule is left as written |

**Check 2's differences.** 44 are rule 1 (SEC accepted the report later). 9,403 are the
approved order of tags. 2,283 are flows whose four quarters, as first filed, do not add
up to the year as first filed; 778 of those by over 10%. In 1,533 the engine has four
quarters and the table no twelve months, which it never makes from quarters.

**Check 3's sample**: 23 annual reports of 21 companies.
- 108 figures. 85 were found by code, first after their own words. 10 more were read by
  eye and are the table's ("Long-term indebtedness 1,567,796"). 13 stand beyond the
  part of the report kept on disk and are not judged: six are Total System Services',
  whose accounts are in an exhibit.
- 296 twelve-month figures of Visa and Berkshire Hathaway were added up from their own
  data files. All 296 values are equal. The code failed 10 on their day alone: the copy
  on disk of Berkshire's 2014 year is the 2016 report, and SEC's facts give it first on
  2 March 2015, before the day in the table.
- Changed year ends (Jefferies, Precision Castparts): nothing is put together across
  the change.
- Tickers that changed company (TCF, CZR): each month has the right company's filings.
  The assets handed over before and after each change are that company's own.
- Restated (Howmet, Chemical Financial, the old DuPont): the table keeps the first
  value, and the first report prints it. Howmet's cash flow for 2017 was 701 million,
  then minus 39 million a year later. The later figure is beyond the copy on disk.

## 2. Coverage beside the old page

The share (%) of member months with a figure in date. "a > b" is the old page, then the
finished table; one number means no change. Every item and year is in
`filed_check_two_ways.json`. Items not shown did not change, or fell by under 6 points.
Gross profit and liabilities now include the figure made from two others.

**S&P 500**

| Item | 2016 | 2017 | 2018 | 2019 | 2020 | 2022 | 2024 | All |
|---|---|---|---|---|---|---|---|---|
| revenue | 89.5 > 83.6 | 89.1 > 83.3 | 84.2 > 83.0 | 83.7 > 92.8 | 95.1 > 97.0 | 96.0 > 97.1 | 97.4 > 97.3 | 91.6 > 91.7 |
| cost_of_revenue | 54.8 > 29.8 | 55.3 > 30.2 | 53.3 > 30.6 | 53.0 > 50.5 | 58.8 | 58.2 | 58.5 | 56.4 > 47.5 |
| gross_profit | 34.8 > 45.8 | 35.7 > 46.8 | 34.9 > 46.5 | 34.5 > 57.4 | 35.7 > 61.3 | 35.3 > 59.7 | 36.7 > 60.2 | 35.5 > 55.0 |
| liabilities | 62.7 > 99.4 | 63.3 > 99.3 | 64.2 > 99.2 | 65.3 > 99.3 | 65.8 > 99.5 | 67.8 > 99.4 | 69.4 > 100.0 | 65.8 > 99.5 |
| overheads | 75.7 > 54.6 | 76.0 > 54.1 | 76.2 > 53.3 | 76.7 > 54.1 | 77.3 > 55.1 | 78.5 > 55.2 | 78.8 > 55.3 | 77.2 > 54.6 |
| depreciation | 92.2 > 76.9 | 91.9 > 78.0 | 92.9 > 79.6 | 93.3 > 80.3 | 93.8 > 81.0 | 93.7 > 79.7 | 95.1 > 81.5 | 93.2 > 79.5 |
| shares_sold | 56.7 > 28.3 | 54.8 > 28.8 | 55.2 > 27.4 | 54.9 > 28.7 | 53.4 > 27.9 | 53.6 > 28.6 | 53.2 > 26.6 | 54.2 > 28.2 |
| payables | 76.7 > 68.6 | 75.6 > 67.3 | 74.6 > 66.3 | 74.4 > 65.7 | 74.6 > 65.8 | 75.1 > 66.4 | 74.3 > 66.3 | 75.2 > 66.7 |
| long_term_debt | 87.2 > 76.0 | 86.9 > 75.4 | 86.1 > 75.1 | 85.5 > 74.5 | 85.9 > 75.3 | 86.3 > 74.9 | 86.8 > 75.5 | 86.4 > 75.2 |
| debt_due_in_a_year | 74.7 > 52.1 | 73.6 > 51.6 | 74.0 > 51.7 | 71.7 > 49.8 | 72.2 > 51.5 | 73.6 > 54.1 | 73.8 > 54.1 | 73.2 > 52.2 |
| short_term_borrowings (new) | 27.7 | 26.2 | 26.5 | 26.2 | 27.4 | 26.3 | 26.4 | 26.7 |
| current_debt_all (new) | 24.5 | 25.0 | 24.9 | 24.2 | 23.0 | 21.0 | 21.3 | 23.0 |
| long_term_debt_total (new) | 45.4 | 45.2 | 45.3 | 44.8 | 46.5 | 46.7 | 49.2 | 46.2 |

**S&P 400**

| Item | 2016 | 2017 | 2018 | 2019 | 2020 | 2022 | 2024 | All |
|---|---|---|---|---|---|---|---|---|
| revenue | 81.9 > 74.4 | 81.1 > 72.9 | 75.9 > 72.4 | 77.4 > 87.0 | 91.4 > 93.8 | 92.0 > 94.2 | 92.8 > 94.0 | 85.8 > 85.7 |
| cost_of_revenue | 53.2 > 31.8 | 52.2 > 31.0 | 49.5 > 30.8 | 49.3 > 47.2 | 54.9 | 56.5 | 56.9 | 53.6 > 46.1 |
| gross_profit | 41.6 > 50.7 | 41.8 > 50.5 | 40.2 > 49.8 | 40.5 > 55.7 | 41.2 > 57.9 | 43.6 > 59.8 | 43.5 > 60.4 | 41.8 > 55.6 |
| liabilities | 67.7 > 98.0 | 68.6 > 98.3 | 70.0 > 98.5 | 71.3 > 98.5 | 73.3 > 98.9 | 75.5 > 99.4 | 77.8 > 99.5 | 72.4 > 98.8 |
| overheads | 74.5 > 47.3 | 75.7 > 48.0 | 73.7 > 48.1 | 74.0 > 47.9 | 75.3 > 48.3 | 74.5 > 50.6 | 77.0 > 50.5 | 75.0 > 48.9 |
| depreciation | 90.5 > 80.5 | 91.5 > 82.9 | 91.8 > 82.9 | 92.5 > 83.3 | 92.6 > 83.3 | 90.7 > 79.9 | 92.5 > 80.8 | 91.6 > 81.8 |
| shares_sold | 58.5 > 27.7 | 58.2 > 27.2 | 57.0 > 25.3 | 54.5 > 22.5 | 52.3 > 22.1 | 52.6 > 24.6 | 49.0 > 22.1 | 54.0 > 24.3 |
| payables | 70.4 > 62.5 | 70.7 > 63.1 | 70.9 > 63.4 | 71.0 > 64.6 | 69.3 > 63.6 | 71.1 > 66.5 | 71.8 > 67.3 | 70.6 > 64.5 |
| long_term_debt | 77.4 > 63.8 | 78.4 > 64.3 | 78.3 > 63.5 | 76.8 > 62.5 | 75.0 > 59.7 | 75.6 > 60.9 | 76.5 > 62.6 | 76.5 > 62.1 |
| debt_due_in_a_year | 60.0 > 46.1 | 59.0 > 46.0 | 58.3 > 45.3 | 58.5 > 45.3 | 56.8 > 44.5 | 55.5 > 45.1 | 58.5 > 47.8 | 57.7 > 45.5 |
| short_term_borrowings (new) | 14.7 | 14.9 | 16.0 | 16.4 | 16.9 | 15.4 | 18.2 | 16.0 |
| current_debt_all (new) | 13.7 | 12.8 | 13.0 | 11.9 | 9.5 | 10.9 | 11.8 | 11.5 |
| long_term_debt_total (new) | 44.5 | 43.9 | 42.3 | 43.1 | 45.0 | 44.6 | 46.0 | 44.2 |

## 3. The well-known signals, counted again

| Signal | S&P 500: 2016 | 2017 | 2018 | 2019 | 2020 | 2022 | 2024 | All |
|---|---|---|---|---|---|---|---|---|
| **Gross profit over assets** | 57.0 > 45.7 | 57.6 > 46.8 | 55.8 > 46.5 | 56.0 > 57.4 | 60.8 > 61.3 | 59.0 > 59.6 | 59.9 > 60.2 | 58.3 > 55.0 |
| Sales yield | 79.8 > 74.7 | 86.4 > 80.7 | 81.7 > 80.5 | 81.4 > 90.4 | 92.7 > 94.5 | 93.9 > 94.8 | 95.8 > 95.7 | 88.4 > 88.6 |
| Operating income over enterprise value | 59.6 > 54.6 | 64.5 > 58.9 | 64.9 > 60.1 | 65.2 > 60.7 | 66.5 > 62.0 | 67.7 > 62.5 | 69.2 > 63.7 | 65.7 > 60.7 |
| Piotroski's inputs | 45.1 > 30.5 | 45.3 > 31.0 | 40.8 > 30.3 | 39.4 > 41.9 | 48.2 > 47.2 | 48.6 > 46.3 | 49.7 > 47.2 | 45.9 > 40.5 |
| Debt over assets | 88.5 > 76.2 | 88.5 > 75.8 | 87.8 > 75.7 | 87.3 > 75.1 | 87.8 > 75.8 | 88.3 > 76.0 | 89.3 > 76.3 | 88.2 > 75.8 |
| Net debt raised over assets | 67.4 > 65.0 | 66.3 > 63.3 | 67.6 > 63.9 | 66.7 > 62.7 | 67.6 > 63.1 | 70.3 > 64.3 | 70.9 > 64.5 | 68.4 > 63.9 |
| Altman's inputs | 58.1 > 54.0 | 62.7 > 58.0 | 58.5 > 57.9 | 57.2 > 64.7 | 66.4 > 68.0 | 68.3 > 69.1 | 70.0 > 70.3 | 63.8 > 64.1 |

| Signal | S&P 400: 2016 | 2017 | 2018 | 2019 | 2020 | 2022 | 2024 | All |
|---|---|---|---|---|---|---|---|---|
| **Gross profit over assets** | 56.9 > 50.4 | 56.5 > 50.3 | 54.3 > 49.8 | 54.3 > 55.8 | 57.6 > 58.0 | 59.1 > 59.8 | 60.3 > 60.4 | 57.3 > 55.5 |
| Sales yield | 73.5 > 66.4 | 79.5 > 71.3 | 74.4 > 70.8 | 76.1 > 85.5 | 90.2 > 92.5 | 90.7 > 92.9 | 90.9 > 92.0 | 83.6 > 83.4 |
| Operating income over enterprise value | 58.3 > 52.6 | 63.3 > 57.2 | 63.0 > 55.8 | 60.5 > 54.2 | 59.5 > 52.2 | 57.0 > 51.7 | 59.1 > 53.5 | 59.8 > 53.6 |
| Piotroski's inputs | 40.6 > 30.3 | 40.5 > 29.5 | 36.1 > 27.5 | 32.4 > 35.4 | 40.2 > 39.0 | 41.8 > 40.9 | 43.0 > 42.0 | 39.6 > 35.9 |
| Debt over assets | 78.7 > 64.2 | 79.7 > 64.6 | 80.4 > 63.9 | 78.7 > 62.9 | 77.8 > 60.9 | 77.6 > 62.0 | 79.0 > 63.4 | 78.6 > 62.8 |
| Net debt raised over assets | 56.0 > 53.3 | 53.8 > 51.6 | 53.4 > 49.6 | 53.9 > 50.6 | 52.5 > 48.5 | 48.6 > 43.6 | 53.4 > 45.8 | 52.3 > 48.3 |
| Altman's inputs | 56.7 > 50.3 | 60.1 > 53.2 | 55.8 > 52.8 | 53.7 > 61.9 | 63.2 > 65.2 | 64.0 > 65.1 | 66.7 > 67.4 | 60.7 > 60.4 |

The other nine did not change, but for the payout yield (89.5 to 89.4 and 81.0 to 80.5).

**Where a dropped tag's loss falls mainly in 2016 to 2018**
- **cost_of_revenue: 97% of it, in both indexes.** `CostOfGoodsSold` is an old tag that
  companies left by 2019. So gross profit over assets loses 9 to 11 points in the S&P
  500 and 4 to 7 in the S&P 400 in those three years, and none after.
- **cash, in the S&P 500: 77%** of a small loss (508 member months).
- **revenue: lost in 2016 to 2018 and more than made up from 2019**, when the last full
  year stands in (10% of member months in 2019). Over all years it is level.
- Every other dropped tag's loss is spread over the years.

**Debt over assets** gets most of its loss back if an entry may also use
`long_term_debt_total`: 86.9% and 77.1%, not 75.8% and 62.8% (`filed_open_points.json`).
Its definition has to say so.

## 4. An older period from the first tag

No item is over 1% of member months in either index over all years. **In single years
these are**, and nothing was changed for them: revenue in 2019 (1.3% in the S&P 500, 1.2%
in the S&P 400); and in the S&P 500 alone depreciation in 2016 and 2017 (1.2% and 1.1%),
cash in 2020, 2022 and 2024 (1.1% each) and long_term_debt in 2021 (1.1%).

## 5. What the rules don't settle, for the owner

Sizes are from `filed_open_points.json` (its method committed at `19bdeb2` before it
ran), but for point 4's and 5's, from `filed_check_two_ways.json`.

**1. Two bases in one sum. A wrong figure.** Twelve months are the year, plus the year
to date, less the same part of the year before, each as first filed. When a company
changes what its accounts take in, the year can be on the new basis and the earlier part
on the old. Erie Indemnity, September 2016, in millions: 1,506 + 1,217 - 4,583 = **minus
1,860**. The same 10-Q gives that earlier part again as 1,149. MKS Instruments typed one
quarter a thousand times too large and gets minus 552 billion.
- *How far it reaches*: the two versions of the earlier part differ by over 10% in 1.9%
  of member months for revenue in both indexes, 0.8% and 0.9% for net income, 1.8% and
  1.7% for operating cash flow, and up to 3.2% for income tax.
- *Suggested*: blank where they differ by over 10%. It costs just those shares. Taking
  the new version instead would mix the bases the other way round for some companies.

**2. A period not yet over. A wrong figure.** Some filings carry a mistyped date:
Penumbra's balance filed on 9 August 2021 is dated 30 September 2021. As "first filed" it
then stands in the way of the right one.
- *How far it reaches*: 11 names, 19 member months in the S&P 500 and 47 in the S&P 400.
- *Suggested*: a fact whose period ends after the day it became public is not read. 183
  figures handed over would change and 21 go blank.

**3. A bank's revenue is before interest cost.** TCF Financial's report prints "Total
revenue" of 1,314.0 million for 2016. The table has 1,396.6: the tag `Revenues`, which
is before 82.6 million of interest.
- *How far it reaches*: banks have a revenue in 1,656 member months of the S&P 500 (76%
  of them from this tag) and 1,005 of the S&P 400 (57%). Interest is 12% and 27% of
  revenue there, at the median, and moves with interest rates.
- *Suggested*: no change to the table. Its meaning goes in the skill, and an entry that
  uses revenue says what it does with banks.

**4. A blank read as zero.** Rule 7 lets a feature read "no buyback line" as zero where
operating cash flow is there. But a blank is often a figure that was filed, under a
dropped tag or for a part of the year that makes no twelve months. *How often a blank is
that*: shares_sold 48% and 49%; debt_raised 31% and 22%; debt_repaid 24% and 21%;
buybacks 19% and 22%; capital_spending 16% and 14%; dividends_paid 7% and 8%.
- *Suggested*: the table marks a company and period where some figure other than zero was
  filed for the line, under any tag of the old list, and a feature may read as zero only
  a blank without the mark.

**5. Transition reports are not read.** A company that changes its year end files a 10-KT
or 10-QT. The design reads neither, and nor does the engine. It touches 0.1% of member
months or less for every item. *Suggested*: a known limit.

**Known limits, too small to rule on**: Mohawk's own 2014 report gives a `Revenues` of
minus 116 million, handed over in one member month of the S&P 500. Two values for one
period became public on the same day 5 and 7 times; the first in SEC's order is kept.
