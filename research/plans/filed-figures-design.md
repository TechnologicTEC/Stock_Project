# A design: how a feature reads company numbers, by the day each became public

Written 23 Dec 2026. **Approved that night, with two changes: rule 6 for revenue,
and the known limit on the controls. The go to build it came later that night, with
rule 9 added. The items and their tags are `filed-figures-items.md`, approved the same
night: 40 items, not the 37 below. BUILT AND CHECKED that night. The five points these
rules did not settle were ruled on on 24 Dec 2026, and then what the checks still found:
rules 10 to 13 below, with rule 7 made stricter. Rules 14 to 19 came that evening, from the red
team's review and the check of WS-02. The tables were made again after each
round, the fourth time that evening. The results and the known limits are `research/reports/02b-filed-figures.md`.** WS-01 (valuation), WS-02 (quality) and WS-03
(debt) all need it. Coverage figures are from
`research/workstreams/phase_2/results/filings_coverage.json`; the method is the
text of `filings_coverage.py`, committed at `789cc53` before it was run. No return
was read and no call was made.

## Bottom line

- **No new data is needed.** SEC's facts for nearly every member are on disk. A
  company number or a facts file is missing for 0.3% of the S&P 500's member
  months and 0.7% of the S&P 400's.
- **But a feature is handed only nine items of it**, and no cash flow, operating
  income, interest, cash or current assets.
- **The nine have a known flaw.** The engine adds four quarterly figures, and
  most companies file no separate fourth quarter. So its "twelve months" skips
  one on about 84% of name-dates (Phase 0 audit, Section 4.5).
- **The proposal: one table the lab makes once**, held to its hash, with 37 items,
  each dated by the day it became public. A feature reads it through
  `view.table`, as it reads SIC codes. Section 6 does not change.

## What the lab already has

| What | Where | State |
|---|---|---|
| SEC's facts, all tags, with the day each was filed | `raw/edgar/companyfacts`, `raw/edgar_phase1/companyfacts` | 1,442 company files, pulled 2 to 11 Dec 2026 |
| Which company a name was in each month, and whose filings carry on | `research.lab.company_numbers` | In use by the loader |
| Nine items, as first filed | `one.pit` | revenue, gross profit, net income, EPS, equity, assets, liabilities, long-term debt, shares |
| SEC's acceptance time, by report | `raw/edgar/submissions` and two more folders | 86% of the 43,173 reports the facts come from |
| A market cap for each member month | the universe table | 96.3% and 96.6%. A feature is not handed it |
| A repair for the fourth quarter | `research/lab0/fundamentals_fix.py` | Phase 0's. The score's controls do not use it |

**The date is safe already.** Of 36,990 reports with an acceptance time, 12 were
accepted after the day they are dated as filed. Nine of those were one day late,
before that day's close; three were 8, 11 and 223 days late. Half arrive after
4pm, which does no harm: a month is scored on the day before it is entered, and
entered at the close.

## Coverage, by year and index

The share (%) of member months with a figure whose period ended no more than 200
days before. Flows are twelve months. 2024 is January to May. All 37 items and
every year are in the result file.

**S&P 500**

| Item | Handed today | 2016 | 2018 | 2020 | 2022 | 2024 | All |
|---|---|---|---|---|---|---|---|
| Assets | 99.5 | 99.5 | 99.3 | 99.5 | 99.4 | 100.0 | 99.5 |
| Equity | 92.0 | 99.4 | 99.2 | 99.5 | 99.4 | 100.0 | 99.5 |
| Net income | 94.9 | 98.2 | 98.2 | 98.5 | 98.6 | 99.5 | 98.5 |
| Revenue | 86.4 | 89.5 | 84.2 | 95.1 | 96.0 | 97.4 | 91.6 |
| Operating cash flow | no | 95.6 | 93.7 | 97.6 | 98.5 | 99.0 | 96.7 |
| Cash | no | 96.1 | 96.8 | 98.7 | 98.6 | 99.5 | 97.8 |
| Capital spending | no | 85.9 | 85.4 | 84.6 | 84.6 | 85.0 | 85.2 |
| Long-term debt | 69.4 | 87.2 | 86.1 | 85.9 | 86.3 | 86.8 | 86.4 |
| Current assets | no | 82.7 | 81.5 | 82.3 | 83.2 | 83.9 | 82.6 |
| Interest expense | no | 81.0 | 79.9 | 79.7 | 77.8 | 79.0 | 79.5 |
| Operating income | no | 75.4 | 75.6 | 76.3 | 77.0 | 77.2 | 76.2 |
| Buybacks | no | 75.9 | 74.7 | 77.7 | 74.2 | 78.2 | 75.9 |
| Liabilities, its own tag | 65.8 | 62.7 | 64.2 | 65.8 | 67.8 | 69.4 | 65.8 |
| Gross profit, its own tag | 36.5 | 34.8 | 34.9 | 35.7 | 35.3 | 36.7 | 35.5 |

**S&P 400**

| Item | Handed today | 2016 | 2018 | 2020 | 2022 | 2024 | All |
|---|---|---|---|---|---|---|---|
| Assets | 98.7 | 97.8 | 98.5 | 98.9 | 99.4 | 99.5 | 98.7 |
| Equity | 93.1 | 98.0 | 98.5 | 98.9 | 99.4 | 99.5 | 98.8 |
| Net income | 93.5 | 95.8 | 96.7 | 98.5 | 97.3 | 99.0 | 97.4 |
| Revenue | 80.8 | 81.9 | 75.9 | 91.4 | 92.0 | 92.8 | 85.8 |
| Operating cash flow | no | 93.5 | 91.1 | 97.9 | 97.0 | 98.7 | 95.4 |
| Cash | no | 95.7 | 96.8 | 98.0 | 98.3 | 99.1 | 97.5 |
| Capital spending | no | 82.0 | 83.1 | 81.5 | 81.0 | 82.2 | 82.2 |
| Long-term debt | 64.3 | 77.4 | 78.3 | 75.0 | 75.6 | 76.5 | 76.5 |
| Current assets | no | 76.5 | 76.5 | 75.0 | 76.0 | 77.4 | 76.1 |
| Interest expense | no | 77.2 | 78.7 | 76.8 | 74.7 | 74.3 | 76.4 |
| Operating income | no | 78.9 | 76.7 | 73.6 | 72.1 | 74.2 | 74.9 |
| Buybacks | no | 66.1 | 62.0 | 65.8 | 62.1 | 71.0 | 65.0 |
| Liabilities, its own tag | 72.4 | 67.7 | 70.0 | 73.3 | 75.5 | 77.8 | 72.4 |
| Gross profit, its own tag | 42.7 | 41.6 | 40.2 | 41.2 | 43.6 | 43.5 | 41.8 |

"Handed today" is the engine's reading over all years. For its flows it counts a
recent quarter, not twelve months, so a high figure there can still hide the
skipped quarter.

**Well-known signals, with every input there at once** (all years)

| For | Signal | S&P 500 | S&P 400 |
|---|---|---|---|
| WS-01 | Book to market; earnings yield | 96.1; 95.2 | 96.3; 94.9 |
| WS-01 | Sales yield; free cash flow yield | 88.4; 80.3 | 83.6; 77.8 |
| WS-01 | Operating income over enterprise value | 65.7 | 59.8 |
| WS-02 | Return on equity; accruals | 98.5; 96.2 | 97.4; 94.8 |
| WS-02 | Gross profit over assets | 58.3 | 57.3 |
| WS-02 | Piotroski's inputs, this year's alone | 45.9 | 39.6 |
| WS-03 | Liabilities over assets; debt over assets | 99.5; 88.2 | 98.7; 78.6 |
| WS-03 | Altman's inputs; interest cover | 63.8; 60.4 | 60.7; 55.5 |

**What is behind the gaps**
- **Banks and property companies.** They have no current assets or gross profit
  to file: 14% and 22% of the S&P 500's have current assets, against 93% to 100%
  in most other sectors.
- **A line that is not there.** A company with no buyback files no buyback line.
  A blank is not a zero.
- **2018 and 2019, revenue only.** A new accounting rule moved companies to a new
  tag. The year before is under the old one, so twelve months cannot be made.
- **Liabilities** often has no line of its own. Assets less equity gives it for
  99.5% and 98.7%.

## The design

**Three tables**, made once by the lab, each held to its hash, asked for by name
through `settings.lab_tables(...)`. None needs a request.

| Table | A row is | Columns |
|---|---|---|
| `filed_figures` | one figure, on the day it became known | date, filings, item, tag, period_end, kind (balance, twelve months, or a full year as filed), value |
| `filed_for` | one member month | date (its as-of day), key, filings |
| `market_caps` | one member month | date (its as-of day), key, market_cap |

`filings` names the set of filings that stand for a name that month. It is there
because a ticker can change company: a later company is never handed an earlier
one's figures, unless that is already ruled "carried on". Between a change that was not
ruled carried on and the later company's first report, the earlier company still stands
for the name, so its figures are handed: late, never early (8 and 9 member months; the
red team's review, 24 Dec 2026). Rule 16 has the months the lists got wrong.

**Which forms are read**: 10-K, 10-Q, 20-F, 40-F and their amendments. No proxy
statement, no 8-K and no transition report (rule 12). So a new company has nothing until
its first quarterly or annual report.

**The rules in it**, with the words brought to what is built (the red team's review found
five places where the words left a choice; the code stands and was not changed for them)
1. **The day.** A figure is dated the later of its filing day and its acceptance
   day in New York. With no acceptance time, the filing day.
2. **Twelve months** are a year as filed; or the year, plus the year to date, less
   the same part of the year before. It is dated the day its last piece was filed.
   No quarter is skipped, and it is the only way to read a cash flow.
3. **One tag at a time.** Each item has a short ordered list of tags. The first
   with a figure in date is used, two are never mixed in a figure, and the tag is
   in the row.
4. **A change over a year uses the same tag at both ends**, or is blank. The year before is
   the period that ended 364 days before, within nine days; of two, the one nearest to 365.
   It is the figure first filed for that period, and rule 15 blanks it where it was filed
   again far from that.
5. **Too old is blank.** 200 days by default, and a feature may ask for less.
   Rule 6 is the one exception.
6. **Revenue falls back to the last full year.** Wherever twelve months of revenue
   that ended in the last 200 days can't be made, the last full year as filed is
   used, up to 400 days old, and the row is marked. It holds in every year and for
   any cause, not for 2018 and 2019 alone. It is for revenue and no other item. A
   current twelve months from any of its tags comes first: the stand-in is used
   only when no tag gives one (project decision, 23 Dec 2026).
7. **A blank stays blank.** A feature may read "no buyback line" as zero only if
   its registered definition says so, and only where the same company's operating
   cash flow is there. **And only a blank without the mark**
   (the owner, 24 Dec 2026): the table marks each item and period for which a figure
   other than zero was filed, under any tag the item has or had, from the day it was
   public. A blank has the mark where a marked period ended in the 365 days up to the last
   day of that cash flow, and not on that last day alone: a company that tags its debt in
   its annual report only is not read as having none at a quarter end. The helper's column
   `may_be_zero` holds all but the definition. Rule 14 says for which items it is given.
8. **Amounts in US dollars only.** Share counts carry `one.splits`, as now.
9. **A figure made from two others** (project decision, 23 Dec 2026, with the go to
   build), such as revenue less cost of revenue or assets less equity, uses the
   same period end and the same length of period for both, or is blank. It is
   dated by the later of the two.
10. **Two bases are blank** (the owner, 24 Dec 2026). Twelve months are blank where
   the part of the year before had been filed again at a value over 10% from the
   first. **The 10% is of the larger of the two values**, so a second version up to 11.1%
   above the first is let stand (the owner, 24 Dec 2026: the code stands, the words are
   corrected). A period is its exact first and last day: a part given again with its days a
   little off is not a second version. Only versions public by the day the figure is dated
   are compared: a later
   filing never blanks an earlier day. No later tag fills the blank, and no older
   period. Revenue alone may then use its last full year, from the same tag.
11. **A period that ends after the day it became public is not read** (the same day).
12. **Transition reports, a missing second version for rule 10, and gross profit's
   thinner years 2016 to 2018 are known limits** (the same day). An entry that uses
   gross profit gives its coverage by year, and one that uses revenue says what it
   does with banks, whose revenue is before their interest cost.
13. **A figure below zero is blank in a line that can never be** (the owner, later that
   day), as for two bases. The 23 lines are `filed-figures-items.md`, Section 6. A figure
   put together or made from one that is below zero is blank too. A figure at another
   scale, and a new holding company's own balance sheet before its merger, are known
   limits; an entry that uses a change in the filed share count says in its registered
   definition what size of change it treats as blank.

**Three more, project decisions of 24 Dec 2026 on the red team's review**
(`research/reviews/filed_figures_review.md`). They were written here and committed before
they were built and before what they change was counted.

14. **`may_be_zero` is given only for the items where a company can truly have none**: 16 of
   the 40, listed in `filed-figures-items.md`, Section 7. For every other item it is False.
   **And where all five debt items are blank but an interest cost above zero was filed in the
   same twelve months, none of the five may be zero.** The twelve months are rule 7's: the 365
   days up to the last day of the operating cash flow. The interest cost is any figure above
   zero filed under a tag of `interest_expense` for a period that ended in them and public by
   the day, whether or not twelve months can be made of it.
15. **The figure a year before is blank where that period was filed again, by the view's day,
   at a value over 10% from the first**, measured as rule 10 measures it: of the larger of the
   two, every version public by the day against the first. It holds for balances and for
   twelve months. A later filing never blanks an earlier day; once blank, it stays blank.
   Nothing fills it, and the figure itself is not touched. How it is read:
   - a balance, or a year as filed: its own later versions, of the exact same period;
   - twelve months put together from three pieces, or a figure made from two others: on each
     day a piece was filed again, the sum is made again from the newest version of every piece
     and held to the sum first made. **Of two filings on one day, the one SEC accepted later is
     the newest** (the owner, 24 Dec 2026, on the one figure where it matters, Papa John's
     operating income to March 2019). On the very day a piece is filed twice the code still tries
     both values, which dates three figures of Stericycle 9 August 2016 and not 12 August; no
     month is scored between the two days;
   - share counts are not covered: the ruling names balances and twelve months, and a count
     filed again at another value is most often a split, which the lab puts in itself. How
     many it would blank is counted.
16. **Six names in 18 member months**, where the lists of earlier companies gave another
   company or a later one too early, are ruled one by one in
   `research/workstreams/phase_2/filed_for_rulings.csv`, each with its filing. SKYD and ARRS
   get their own company's filings where they are on disk (ARRS's facts are not, so its one
   month is blank). JCI, CB, KNX and AVGO are blank in the months listed: they have no row in
   `filed_for`. JCI's market cap is blank there too. The rows are for these three tables
   alone: the universe table, `one.pit` and the four controls keep the company they had, a
   known limit. No pull was made.

**And three more that evening, on the check of WS-02 before its first run** (its report is
`research/reviews/ws_02/pre_run_check.md` on WS-02's branch, issues 1 and 2). Written and
committed before anything was searched or counted.

17. **A figure other than zero filed under another tag for the same line leaves the mark**, so
   the blank may not be zero. It gives no figure: the item stays blank. It holds for the 16
   items of rule 14. The tags are in `filed-figures-items.md`, Section 8: the check's own
   lists for the five items it looked at, totals of debt included, and for the other eleven a
   search of SEC's facts by plain words with each tag settled by its meaning. Two marks are
   made from two figures of one day, as the check made them: the whole group's equity and the
   parent's, where they differ, for `minority_interest`; and cash with short-term investments
   where it is above cash, for `short_term_investments`. Each is dated the day the later of
   the two was public, as first filed. The interest-cost rule of rule 14 stays, since no list of
   tags is complete.
18. **`AvailableForSaleSecuritiesCurrent` may be read as a figure of `short_term_investments`,
   as its last tag, if it passes a test**: where it and `MarketableSecuritiesCurrent` are filed
   for the same day, they differ by over 1% in no more than 10% of cases, over at least 30
   companies (`filed_investments_tag.py`). If it fails, or there are too few, it only leaves
   the mark.
19. **For a balance the mark looks back 374 days**, not 365: a figure other than zero for a day
   up to 374 days before the last day of the operating cash flow counts, so that last year's
   balance is seen, and a 52-week year and a calendar year are treated alike. A line of twelve
   months keeps its 365 days, and so does the interest cost.

**One helper** in `research.lab.features` reads them for a feature: the newest
figure of an item for every name on the view's day, and the one a year before.
Features of one month share the work. No feature handles tags, days or quarters
itself, so the three workstreams cannot each do it their own way.

**What does not change.** `one.pit`, the engine, the four controls and the
baseline.

**A known limit that follows: the controls keep the skipped quarter.** The
incremental row measures a new feature against the score's own factors, as the
engine makes them. So a value or quality entry can look new only because it
repairs that flaw. **Every findings report on such an entry says so beside its
incremental row.** The flaw in the site's score is item 2 of the Phase 4 list
(`registry/ws-00.yaml`, `trailing_twelve_months`).

**Two items in one figure**: left open when the design was approved, settled by
rule 9. Where revenue is a full year that stands in, a cost of revenue taken from
it (rule 6 with choice 3) is of the same year.

**Its size**: 2.80 million rows for the S&P 500 and 3.02 million for the S&P 400
(`results/filed_figures.json`), a file for each index. Not quite half are the marks
of rules 7 and 17. The figures themselves are the rows they were before rules 14 to 19; what is
new is marks, the days a figure was filed again, and interest costs above zero, none of which
carries a value. The rows are
`research/lab/filed_figures.py`, the helper `research/lab/features/filed.py`, and the
tables are handed over by `research/lab/feature_tables.py`.

**How it would be checked**, each rule committed before its data is read
- Tests first: a figure filed the day after is not seen; a control beside each.
- A sample of figures held to the filings themselves. 227 annual reports are
  already on disk.
- The items it shares with `one.pit`, value by value, with every difference
  explained by a rule above.
- Coverage printed again from the finished table: it must match this page, but for
  revenue, which rule 6 raises.
- Two more since 24 Dec 2026: on a sample of days the figures are built again from only
  the filings public by then; and the most extreme values over assets are listed, and the
  ten strangest read.
- Two more since the red team's review that day: whose filings each month hands over, held to
  sources the lab's lists were not made from (check 6); and the red team's reader with rules
  14, 15, 17 and 19, written from these words by somebody who had not opened the lab's code,
  beside every cell a feature is handed (check 7).
- **A case that two readings part on is read and brought to the owner.** It is let through on
  his word, one by one, by a file that names its filing and holds what was read
  (`filed_right_company_read.csv` for check 6, `filed_differences_read.csv` for checks 1 and 7).
  No check is loosened for it. Two are there, over 4 member months.

## What is not in it

- **The earnings release.** A company often gives its results in a press release
  some weeks before the filing. Figures here arrive with the filing: late, never
  early. WS-04 is the workstream for the release.
- Segment figures, debt by maturity and the notes. SEC's facts do not carry them
  in a usable form.
- Restated history as a data vendor gives it.

## The choices, decided 23 Dec 2026

1, 3, 4 and 5 as proposed; 2 made a rule for every year.

| # | Choice | Decided | Why, and what the other costs |
|---|---|---|---|
| 1 | The value as first filed, or as last corrected by that day | As first filed | It is the rule in force. In a rough count on 60 companies, of the figures given again later, 9% of cash flows, 6% of revenues and 3% of net incomes had moved by more than 1% |
| 2 | Revenue where twelve months can't be made | Rule 6: the last full year, up to 400 days old, marked, in any year | Coverage goes at most from 91.6% to 95.0% in the S&P 500 and from 85.8% to 89.4% in the S&P 400 (in 2018 from 84% to 90%, and from 76% to 82%). At most, because the count at 400 days also took twelve months that end at a quarter. The finished table gives the true figure. Joining two tags was not chosen: nobody has checked a rule for it |
| 3 | Gross profit | Its own tag, or revenue less cost of revenue | With assets, 58% and 57%, against 36% and 42% for the tag alone |
| 4 | Banks and property companies | Left blank where the line does not exist | Each entry says so in its definition. A rule of their own would be a feature of its own |
| 5 | Hand over the market cap | Yes, the lab's own | Every value signal needs one. If each workstream makes its own, there would be three |
