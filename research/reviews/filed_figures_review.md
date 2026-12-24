# The filed figures: the red team's review

Written 24 Dec 2026, on branch `lead/filed-figures-review`. The reviewer did not build the
tables. Scripts, rules and result files are in `research/reviews/filed_figures/`. Every rule,
tolerance, seed and sample was committed before the data it judges was read. No return was
read, no entry was run, no call was made to any source, and nothing in the lab was changed.

"Member month" is one name in one month. "Cell" is one member month and one item. "The
window" is the test window: as-of days to 30 April 2024.

## Bottom line

- **The figures are right and none is known too early.** A second reading of SEC's raw
  files, written from the design's words before the lab's code was opened, hands the same
  figure as the lab in every one of 4,773,880 cells once its five open choices are set the
  lab's way, and dates every figure to the same day.
- **Whose filings a month is handed is the weak point.** Six names are handed the wrong
  company in 18 member months, and the lab's checks cannot see that kind of fault: one planted
  in 8 names was seen in none.
- **Two columns can mislead a workstream that trusts them as named.** The figure a year
  before can be another business's after some mergers. `may_be_zero` is True in thousands of
  member months where zero is plainly not the answer, the debt items above all.
- **The sample held to the filings: 52 of 60 equal, none different, 8 could not be checked.**
  Only 0.3% of what is handed for WS-02's items rests on a filing that is on disk.
- **The skill leaves out several things a workstream needs.** They are listed in Section 5.

## The issues

Severity: **medium** is wrong for some names or months, or a trap a workstream is likely to
fall into; **low** is small, or a gap in the words. None is high: nothing found makes a figure
known before it was public, and nothing touches more than 1% of an index's member months in
an item with a wrong figure.

| # | Issue | Severity | Member months it touches | What would resolve it |
|---|---|---|---|---|
| 1 | Six names are handed another company's filings, or a later company's too early | Medium | 15 in the S&P 500 (12 in the window), 3 in the S&P 400 (3) | Rows for them in the lists of earlier companies; four need facts that are not on disk (a pull, the owner's to approve), and a blank until then |
| 2 | The lab's checks do not test whose filings a month is handed | Medium | Planted in 8 names: 408 member months moved, seen by neither check | A check of `filed_for` against a source the lists were not made from. `right_company.py` is one |
| 3 | The figure a year before can be another business's, or on another basis | Medium | At least 9 and 48, all in the window | A ruled list of such mergers with `before` blank across them; until then a known limit the skill states |
| 4 | `may_be_zero` is True where zero is not a safe reading | Medium | Debt: 1,353 (2.7%) and 2,113 (5.2%) of the window's member months, with an interest cost beside them | The skill says which items the column is for; or the helper gives it for those items alone |
| 5 | An item is a tag, not a definition: "all long-term debt" was one company's mortgage notes alone | Low | 1 of 3 sampled; not counted in the table | The skill says so; the tags of every item with more than one, not ten of them |
| 6 | Rule 10's 10% is measured on the larger of the two values, not "from the first" | Low | 201 and 177 cells handed that the ruling's words would blank | A ruling on which is meant; then the code or the words |
| 7 | The acceptance day is held by a unit test alone | Low | None today | Nothing in the tables. Report 02b should not say the checks cover it |
| 8 | Check 1 does not compare the figure a year before, and its second way is the same reading typed twice | Low | A planted fault passed both checks in 1 of 12 names | Add `before` to check 1; say in report 02b what check 1 shows |
| 9 | The words leave five choices open | Low | Up to 11.7% of member months in one item, for `may_be_zero` | The design and report 02b say what was built (Section 1) |
| 10 | 77 member months of the S&P 500 have no row | Low | 77 (DISCK 76, ACE 1) | A row for DISCK, as the other second share classes have |
| 11 | Two known limits are wider than report 02b says | Low | 15 and 1 for a shell's figures; 8 and 9 for an old company's | Report 02b's words |
| 12 | A fault of the kind the first table had ("a year given again") is not shown to be caught | Low | Planted in 12 names whose rows it changes: nothing handed in the window moved, and neither check saw it | Report 02b's words: it says check 4 would see such a fault by itself |

**Issue 4 is over a line already set.** The items list (Section 6) says a kind of wrong figure
that touches more than 1% of an index's member months in one item is brought to the owner. The
table's blank is right there; it is the flag beside it that invites a wrong zero. Whether that
counts is the owner's to say.

**Issue 1 is far under that line by its count.** It is rated medium for what it is: the
design says a name is never handed another company's figures, these are, and no check of the
lab can see it.

## 1. The reviewer's own reader, beside the tables

**What was done.** `own_reader.py` goes from SEC's company facts and acceptance times to what a
feature is handed. It was written from `RULES.md`, the design, the items list and report 02b
alone, and committed with the rule of the comparison at `2f4fd0c`, before the lab's code, its
tests or the skill were opened. The comparison (`compare_reader.py`, committed at `a04ac49`
before any figure was compared) runs the lab's own helper for every item, both indexes and
every month the indexes have, December 2015 to November 2026, and sets this reader beside it.
Result: `results/compare_reader.json`, run at `a04ac49` on a clean working copy.

**The rule.** Two cells agree when both have a figure or both are blank, the figures are within
1e-9, the same holds for the figure a year before, and `may_be_zero` is the same.

**What was compared**

| | S&P 500 | S&P 400 |
|---|---|---|
| Member months | 66,547 | 52,800 |
| Cells (40 items) | 2,661,880 | 2,112,000 |
| Of them in the window | 2,038,120 | 1,616,000 |

**Where the words left a choice, the reader made its own.** After the lab's code was read, five
switches were added, each moving one of those choices to the lab's. The reading as committed
stayed the default.

| Cells that differ, every month | S&P 500 | S&P 400 |
|---|---|---|
| As committed | 72,061 (2.7%) | 52,593 (2.5%) |
| of them: the figure itself | 712 | 633 |
| of them: the figure a year before | 13,308 | 10,867 |
| of them: `may_be_zero` | 58,041 | 41,093 |
| **With all five switches moved** | **11,475** | **9,121** |
| of them: the figure itself | **0** | **0** |
| of them: a year before beside a blank figure | 11,355 | 9,015 |
| of them: `may_be_zero` | 120 | 106 |

**What is right, said plainly**

- **Every figure.** With the lab's choices, not one of 4,773,880 cells has another figure, and
  none has a figure on one side and a blank on the other.
- **Every day.** Where both hand a figure (1,831,420 and 1,366,455 sets, days and items), the
  day the lab says it was known is the day this reader gets from SEC's files: none earlier, none
  later. This reader read the acceptance times itself.
- **The figure a year before**, wherever a figure is handed. Report 02b's check 1 never
  compared this column; it is now held in full.
- **The tag and the period end.** As committed, 16 and 10 rows of over three million have the
  same figure under another tag: 23 are a net income (the lab's tag `ProfitLoss`, this
  reader's `NetIncomeLoss`; the one that was read came from a proxy statement, below), and 3 a
  revenue.
- **The 77 member months with no set of filings** are blank on the lab's side in every item.

**What is left with all five moved, and why** (`results/read_differences.json`, at `51fb334`)

- **11,355 and 9,015 cells: the figure is blank on both sides.** The lab's helper hands no
  year before, tag or period end beside a blanked figure; this reader still gives the year
  before. Nothing can be read from it either way. All of them are this.
- **120 and 106 cells: the lab says a blank may not be zero, this reader says it may.** In all
  226 the lab's table has its mark, and every fact behind the mark has no start day (a payment
  tagged on a day, not over a period). The lab counts it and this reader did not. The lab is the
  more careful, and right.

**The five choices the words leave open** (issue 9). Each line gives the cells that moving that
one switch settles, S&P 500 then S&P 400.

| Choice | The words | What is built | Cells |
|---|---|---|---|
| When a blank may be zero | Design, rule 7: the cash flow "for the same period", and a mark for "each item and period" | No figure other than zero for a period ending in the 365 days up to the cash flow's period end. The skill says "in its twelve months" | 56,751; 40,419 |
| The year before | "A change over a year uses the same tag at both ends" | The period that ended 364 days before, within 9 days, nearest to 365 | 1,439; 1,407 |
| The 10% of rule 10 | "over 10% from the first" | Over 10% of the larger of the two | 977; 620 |
| Which forms are read | Not said, but for transition reports | 10-K, 10-Q, 20-F, 40-F and their amendments | 859; 431 |
| What is one period | "with its days a little off" | The exact start and end. A part given again with other days is not a second version for rule 10 | 451; 510 |

- **The first is the large one.** For `long_term_debt_total` the two readings of rule 7 differ
  in 7,793 member months of the S&P 500 (11.7%) and 4,657 of the S&P 400 (8.8%). What is built
  is the safe reading: a company that tags its debt in the annual report alone is not read as
  having none at a quarter end. The design's and report 02b's words should say what the code does.
- **The forms.** Reading every form brings in figures that are not the accounts': in SEC's
  facts for company `0000076334`, `NetIncomeLoss` for the year to June 2026 comes first from a
  proxy statement of 18 September 2026, four weeks after the annual report gave `ProfitLoss`.
  The lab's choice is the sound one. It is not written in the design, the report or the skill.
- **The 10%** (issue 6). Where a second version is between 10% and 11.1% above the first, the
  ruling's words blank the figure and the code does not: 201 and 177 cells handed. Check 1's
  second way uses the same measure, so it could not see this.

## 2. Lookahead

**Nothing is known too early in the tables.** Section 1 dated every figure a second way, from
the raw acceptance times, and found the same day in all of them.

**Then five faults were planted, to see whether the lab's checks would catch each**
(`plant_lookahead.py`, rule and seed committed at `a04ac49`; `results/plant_lookahead.json`).
The table file is held to its hash, so a row changed after the record is refused; that says
nothing of a fault in how the table is made. So each fault was put into the maker, a list or the
helper, in the review's own process, and the lab's check 4 (built from only the filings public
by a day) and check 1 (read a second way) were run as they would run on a table made that way.

| Plant | On | The helper then hands something else | Seen by check 4, on its own days | Seen by check 1 |
|---|---|---|---|---|
| Acceptance: a figure is dated its filing day | All 17 sets with a late report | 0 of 17 | 0 of 17 | 0 of 17 |
| Amended: a later value under the first day | 12 sets, by seed | 11 of 12 (1,828 of 29,520 cells) | 10 of 12 | 10 of 12 |
| A year given again: the later way under the first day | 12 sets, by seed: it changed no row in any. Then 12 more, from the sets it does change | 0 of 12 | 0 of 12 | 0 of 12 |
| Another company: a name's row out of the lists | 8 names, by seed | 7 of 8 (10,735 of 14,440 cells) | **0 of 8** | **0 of 8** |
| The year before, read past the view's cut | 12 days | On 7 of 12 days | On its one day in each index: 2 of 2 | It does not compare the column |

- **Amended reports are well guarded.** The first made public is kept, and both checks see a
  maker that does otherwise. The two it missed: one name where the fault moved nothing handed,
  and one (TRGP) where it moved 8 figures a year before and nothing else. Check 1 does not
  compare that column (issue 8).
- **Another company is not guarded at all** (issue 2). Both checks take a name's set of filings
  from the same lists as the table, so a list with a row missing agrees with itself. The plant
  moved 408 member months (361 in the window). Section 3 shows the lists do have such gaps.
- **Acceptance times** (issue 7). Neither check sees a maker that ignores them: check 1's second
  way reads by the filing day, and check 4 would have to draw a day between a filing and its
  acceptance. A unit test holds the function. **It costs nothing today**: of the 13 sets with a
  late report, one as-of day falls in a gap (30 October 2020), and that report gives no first
  figure. Check 4 also takes its acceptance days from the function the maker uses; this review
  read them separately and agrees.
- **The year before.** A helper that reached past the view would be seen by check 4 on the one
  day in each index that it reads through the helper, by 1 and 2 cells. On 5 of the 10 other
  days drawn it would have handed a figure early.
- **Check 1's second way is not a second reading** (issue 8). It has the table's own tolerances,
  order of choice, 10% measure, forms and acceptance days. "3,654,120 compared, none different"
  shows two typings of one reading agree. It does not show the reading is the words'. Section 1
  is that test, and the reading held.

**A year given again, drawn a second time** (issue 12). In the first draw the fault changed no
row in any of the 12 sets, so nothing was tested. `plant_given_again.py` (committed at
`51fb334` before it ran; `results/plant_given_again.json`) made every set with the fault and
drew from those it changes.

- The fault changes the rows of 111 of 726 sets in the S&P 500 (4,656 rows) and 109 of 898 in
  the S&P 400 (4,096 rows).
- In the 12 drawn from them, six an index, **it moved nothing that the helper hands in the
  window, and neither check saw it**: check 4 on none of its own days, check 1 in no month.
- So this plant is not caught, and where it was planted it costs nothing. Report 02b says of
  the fault the first table had that "check 4 would see such a fault by itself". On these 12
  sets it did not. Why the rows change without anything handed changing was not looked into;
  a later way to an old period, public before 2016, would do it.

## 3. The right company

**Method.** `right_company.py` (rule committed at `a04ac49`, run once, unchanged) holds
`filed_for` to sources the lab's lists were not made from: SEC's 58 dated ticker lists from
January 2021, SEC's own names for each company with their days, the index change logs, S&P's
saved press releases, and the days of each company's reports. It is a screen: what does not
agree is listed, and each listed row was then read. Result `results/right_company.json`; the
reading is `right_company_notes.md`; the cases called faults are on record in
`results/right_company_cases.json`.

**What is right**

- **Nearly every month.** SEC's dated lists agree on the name's own ticker in 62,687 of 64,131
  member months since 2021, and on another ticker it has had in 552 more. The other 892 were
  read: 3 are a fault (SKYD, below).
- **The four tickers that came back as another company** (AA, DD, Q, SNDK) hand each company
  its own filings.
- **The 14 joined sets** read nothing the earlier company filed after its last day.
- **No name has two sets on one day**, and no row of the table is outside a member month.

**Issue 1: six names, 18 member months**

| Name | As-of days | Months | Handed | It was |
|---|---|---|---|---|
| JCI, S&P 500 | 31 Dec 2015 to 31 Aug 2016 | 9 | Tyco International's filings | Johnson Controls Inc |
| CB, S&P 500 | 31 Dec 2015 | 1 | ACE's | The Chubb Corp |
| KNX, S&P 400 | 31 Jul and 31 Aug 2017 | 2 | Swift Transportation's | Knight Transportation |
| SKYD, S&P 500 | 30 May to 31 Jul 2025 | 3 | The new company's, a shell until August | Paramount Global |
| AVGO, S&P 500 | 31 Dec 2015, 29 Jan 2016 | 2 | The new company's: nothing yet | Avago Technologies |
| ARRS, S&P 400 | 31 Dec 2015 | 1 | The new company's, a shell | ARRIS Group |

- **Checked by the reviewer for all six**: the set the table gives, and SEC's name for that
  company on the day. On 31 March 2016 JCI and TYC are handed the same row, assets of 11,431
  million at 25 December 2015, and SEC's name for the company is Tyco International plc.
- **The first three are real figures of another company.** In each, the company that survived
  the merger in SEC's records was the other side. The lists of earlier companies have no row for
  the member's own company, so today's number is handed, and nothing warns.
- **SKYD is the one place where the table tells of a later event**: the choice of company knows
  the merger one to three months early. It is outside the window.
- **JCI reaches past these tables.** The universe table has the same number for it, so its
  market cap in those months is Tyco's share count at JCI's price. That is a finding inside
  2016-21 for the lead to bring to the owner with the rest.
- **Why they were not found before.** The search that made the lists looked for a wrong number
  only where the number had no report yet; these had reports, another company's. The name check
  passed a name if it shared a word with any name the number ever had.
- **The right figures cannot be given from disk** for JCI, CB, KNX and AVGO: no facts file is
  held. Until a pull, the right answer is a blank.

**Issue 3: the year before is another business's.** The number is right and the figures are as
first filed. But where the accounts treat the other side as the buyer, the later reports carry
the other side's history, and the lab keeps the first filed value of a period.

- KNX on 30 November 2017: assets 7,548 million, a year before 2,754 million, which is Swift's.
  Knight's own were 1,079 million.
- JCI on 28 February 2017: assets 48,788 million, a year before 11,431 million, which is Tyco's.
- **Found for five names: JCI 9 member months; KNX, CHFC, HR and COLB 12 each.** That is 9 in
  the S&P 500 and 48 in the S&P 400 (0.12% of the window). **It is a floor**: the helper's search
  looked at total assets alone, at a change of 25%, and was made after the lists were read, not
  under the committed rule. Only JCI and KNX are on record in the result file.
- Rule 10 blanks twelve months on two bases. Nothing does the same for a balance.

**Smaller things** (issues 10 and 11)

- **No row**: DISCK, 76 member months, is a second share class; the other second classes have
  rows. ACE has none on 31 December 2015, the day its filings go to CB.
- **An old company's figures between a change and the new company's first report**, where the
  change was not ruled carried on: 8 and 9 member months. Late, never early. The design says a
  later company is never handed an earlier one's figures, and does not say this.
- **A shell's figures after a merger**: 15 and 1 member months (FTI, LIN, SW, SKYD; ARRS).
  Report 02b gives 9 in each index, on another count.
- **LIN is ruled carried on, yet the earlier company's last quarterly report is read by
  neither side**: it was filed after the change day.

## 4. The meaning: a sample held to the filings

**The sample.** 60 figures over the 17 items WS-02 reads (the 12 named and the five debt items),
drawn by seed 24122026 (`sample_to_filings.py`, rule committed at `a04ac49`;
`results/sample_drawn.json`). Each was looked for in the annual report it came from, by reading:
the line, the column, the number printed and the page's scale (`sample_held.md`). The reviewer
read three of the 60 again in the filings; all three stand.

| | |
|---|---|
| Equal | 52 |
| Not equal | 0 |
| Could not be checked | 8 |

- **Of the 52, 49 were read in the financial statement itself.** Three were read elsewhere in
  the same report. A stricter count is 49 equal and 11 not checked.
- **The 8 that could not be checked**: for 6 the file on disk ends before the line; for 2 no
  single line prints the figure, though the lines that make it up add to it exactly.
- **What could never be checked here.** The filings on disk are the first 2.5 MB of 226 annual
  reports of 97 companies. Of 447,888 figures handed for these items, 1,571 rest on one of them:
  0.3% of the member months. **Twelve months put together from quarterly reports are 22% of what
  is handed for these items, and not one can be held to a filing on disk.** None of the 60 is a
  figure made from two others, so no subtraction was tested. The sample leans on a few
  companies. 52 of 60 is not a rate for the table.

**Does the line mean what the item says?** In 50 of the 52, yes. In two, no (issue 5):

- **`long_term_debt_total`, one company, 2017.** The tag `LongTermDebt` is its line "mortgage
  notes", 1,157 million. Its notes, term loans and credit line are other lines; all its debt is
  2,898 million. The item's name says all long-term debt and hands 40% of it.
- **`gross_profit`, one company, 2016.** The line is its homebuilding business alone.
- As named, but worth knowing: some debt figures have leases in them and some do not; every
  equity and net income figure drawn is the parent's.

**The figure a year before.** In the same report's column for the year before, 49 of 52 agree.
In 3 the company later gave the year again at another value, and the lab keeps the first: right
by its rule, but the change over the year mixes two bases. For one, current assets, the change
is +69% on the lab's two figures and +25% like for like. In the year-before's own report, where
it is on disk, 29 of 29 agree.

## 5. The words: what the skill does not tell a workstream

Counts are from `results/words_evidence.json` (at `51fb334`), on what the lab's helper hands in
the window: 50,953 member months in the S&P 500 and 40,400 in the S&P 400.

**What the skill does say, and rightly**: the 40 items, a blank is not a zero, the 200 days,
revenue's full year, two bases, below zero, another scale, a bank's revenue, gross profit's thin
years, ten items' tags, and the controls' skipped quarter.

**What it leaves out**

1. **`may_be_zero` is given for every item, and is True where zero makes no sense** (issue 4).
   The skill speaks of "no buyback line".
   - **Debt.** All five debt items are blank and every one `may_be_zero` in 4,689 and 6,965
     member months. In 1,353 (2.7%) and 2,113 (5.2%) of the window's member months the same name
     has an interest expense over 0.5% of its assets. It has debt, under tags outside the lists.
     An entry whose definition reads the blank as zero would take 46 and 74 names as free of debt.
   - **Gross profit** is blank and `may_be_zero` in 19,979 and 15,332 member months: banks and
     others with no such line. Assets are "may be zero" in 22.
   - The column means "nothing but zero was filed under this item's tags". It does not mean the
     company has none. The skill should say so, and name the items it is for.
2. **The figure a year before is the first filed figure of that period**, and the skill says
   only "a year earlier, under the same tag". It does not say that a company's later version is
   never used, so a change over a year can span a restatement, or a change of business
   (issue 3). Nor that it is there less often than the figure: operating cash flow 94.9% against
   91.0% of member months in the S&P 500 (92.9% against 85.3% in 2019), `long_term_debt_total`
   46.2% against 42.0%. An entry on a change over a year should give that coverage.
3. **"As first filed" is said of `one.pit` and not of these figures.**
4. **Only ten items' tags are explained, and more than ten have tags that differ** (issue 5).
   - `cash`: 7.4% and 6.5% of figures come from the tag with restricted cash in it.
   - `long_term_debt`: 30.3% and 25.3% from the tag with leases in it; `debt_due_in_a_year`:
     28.5% and 26.1%.
   - `gross_profit`: 35.2% and 24.8% are made, revenue less cost of revenue. The skill does not
     say that gross profit, liabilities and long-term debt can be made from two lines.
   - An item is what the company tagged, not a definition, as the mortgage notes show.
5. **Which forms are read**, and so that a new company has nothing until its first quarterly or
   annual report.
6. **Whose filings a name is handed**: the company it was that month, by the lab's lists, with
   the limits of Section 3. The helper's own text says one sentence of it; the skill none.
7. **Dividing is like taking away.** The skill says to use only names whose two period ends are
   the same day "to take one item from another". The same holds for a ratio: gross profit over
   assets has two period ends in 3.4% and 2.3% of the member months that have both, net income
   over equity in 1.1% and 1.2%.
8. **A figure blanked by a ruling comes with no tag and no period end**, so only
   `may_be_zero` being False tells it from a line that was never filed.

## What was not checked

- **The table `market_caps`.** It is the universe table's, and was not read here but for JCI.
- **Checks 2, 3 and 5 of report 02b** were not run again. Checks 1 and 4 were run on planted
  faults alone.
- **Twelve months against a quarterly filing**, and any figure made from two others against a
  filing: none is on disk.
- **A wrong company in the middle of a stay before 2021**, with right names at both ends and no
  gap in its reports, would pass the screen.
- **The 196 names that agree by part of a name** were read as a list, not proved from filings.
- **Issue 3's list of names** is a floor, and three of its five names are not in a result file.
- **Why the plant of issue 12 changes rows and nothing handed.**

## How it was done

- Commits on this branch: `2f4fd0c` the reader, its tests and the rule; `a04ac49` the switches
  and every script and rule before anything was compared; `51fb334` the first results and four
  counting scripts before they ran; then the last results and this review.
- Two parts went to helpers working to a committed rule: the right-company screen and the
  reading of the 60 filings. The reviewer checked the six names of issue 1, the two examples of
  issue 3 and three of the 60 readings against the tables and the filings.
- The lead's records (`HANDOFF.md`, `LOG.md`, `CHANGELOG.md`) were not touched. Nothing was
  pushed.
