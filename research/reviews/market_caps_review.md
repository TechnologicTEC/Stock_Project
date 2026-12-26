# Review of the lab's market caps

A red-team review of the universe table's `market_cap` and of the table `market_caps` that a feature is handed,
before WS-01 uses them. Written on 25 Dec 2026 on branch `lead/market-caps-review`, by a reviewer who did not
build either. Scripts and results are in `research/reviews/market_caps/`. No call was made to any source, no
entry was run, no return was read or computed, and nothing of the lab's was changed.

## Bottom line

**The arithmetic is sound, and the table can be trusted to be what the rules say. What it rests on is not always
the company's real size on the day, and nothing tells WS-01 so.**

- A second reader, written from the words alone, agrees with the lab on 118,988 of 119,347 member months
  (99.70%). Every one of the 359 differences is put down to a choice, and in 154 of them the lab's choice is
  the right one.
- The table on disk is exactly what today's code and files give: 0 of 119,347 rows differ in any column.
- 39 of 39 sampled market caps come out the same by hand.
- **But after a merger paid in shares, a large share issue or a reverse split, the market cap can be wrong by 2
  to 3 times for one to five months.** In the 20 largest jumps alone that is 44 member months, 40 of them in the
  test window. In 15 of those the right count had already been filed and the lab's own rule held it back (18
  over the whole table).
- Six of the six kinds of fault planted get through the lab's checks in at least one form. The checks stop a
  count a thousand times off. They do not see a count that is 40% off, one class of several, another company's
  file, a split the list lacks, or a close of the wrong day.
- **The skill tells WS-01 one line about market caps.** It does not say how old a count can be, how share
  classes are treated, how many months have none, or that a figure can be from before a deal.

Fourteen issues follow: 2 high, 7 medium, 5 low. None says the table is unusable. Two of them (1 and 2) should
be ruled on before a value signal is read off it, and the words (issue 14) should be fixed before WS-01 starts.

## What was done

| Step | File | What it gives |
|---|---|---|
| A second reading, written before the lab's code was opened | `own_caps.py`, `own_table.py` (commit `45ab0ae`) | One market cap a member month, from SEC's raw facts and the raw price files |
| The comparison, by the rule committed with it | `compare.py`, `results/compare.json` | The kind of each member month, both indexes |
| Each difference put down to one choice | `readings.py`, `results/readings.json` | Eight choices moved to the lab's one at a time, and all eight |
| The table made again from today's code | `rebuild.py`, `results/rebuild.json` | Every row and column against the table on disk |
| What a feature is handed, and the months with none | `handed.py`, `results/handed.json` | The table `market_caps` against the universe table; the reasons |
| Faults planted, by a rule committed first | `plants_rule.md`, `plant.py`, `results/plant.json` | 25 plants on 15 names drawn by seed, through the lab's own functions |
| 40 member months drawn by seed, and the 20 largest jumps | `sample.py`, `results/sample.json`, `by_hand_rule.md`, `by_hand/` | Each worked out by hand from the files on disk |
| Five measurements over the whole table | `measures.py`, `results/measures.json` | Counts held pending, dated ahead, filed after the close, jumps, a count beside the average |
| Three facts for the words | `table_facts.py`, `results/table_facts.json` | Where each count comes from and how old it is; a screen for another scale |
| The largest market cap of every name | `largest_caps.py`, `results/largest_caps.json` | Whether a count a thousand times too large hides under the upper line |

The rules of the words are in `research/lab/README.md`, "The universe table" and "Market cap, version 1". The
table `market_caps` is described in `research/plans/filed-figures-design.md` and in one line of the
`evaluate-factor` skill.

## What is right

1. **The table can be made again.** The lab's own function that makes the rows, run in memory on today's code
   and files, gives the table on disk: 66,547 and 52,800 rows, and no row differs in any of the 22 columns
   (`rebuild.json`). The table was built on 11 Dec 2026 and the lab has changed since; none of it moved a row.
2. **A second reader agrees.** Written blind from the README's words, it agrees on 66,420 of 66,547 member
   months of the S&P 500 and 52,568 of 52,800 of the S&P 400. In the test window: 50,842 of 50,953 and 40,184 of
   40,400 (`compare.json`).
3. **Every difference is explained.** With all eight choices moved to the lab's, the two sides agree on every
   member month of the S&P 500 and on all but 4 of the S&P 400 (`readings.json`). Those 4 were read one by one
   (issue 12, last line): the lab's figure is right.
4. **Where the lab chose differently from the words, it is often right.** A count that already stands on a split
   is not scaled again: 28 member months (Alphabet, Hormel, Brown-Forman, TJX, Sherwin-Williams, A. O. Smith),
   and the lab's figure is the right one in each. Whose price bars a name is handed: 122 member months (TCF,
   Valaris, Bemis), the lab right in each, and in the 4 left over. That is 154 of the 359. The quarter's
   average (6 member months) is a difference of reading with no clear right side.
5. **What is handed over is the universe table, value for value.** 64,260 and 50,921 rows, each the same number
   as the universe table's, none handed for a month that has none, and the only member months left out are
   JCI's eight, ruled blank (`handed.json`). The file is held to its hash.
6. **By hand, the figures are the lab's.** All 39 sampled member months that have a market cap come out the same
   to six figures: the count is the newest one filed by the day, it is in age, the split factor is right, and
   the close is the as-of day's close as traded (`by_hand/sample_sp500.md`, `sample_sp400.md`). A second pull
   of prices covers the day in 23 of the 40, and the close is the same in all 23 (`largest_caps.json`). SEC's
   name for the company on the day is the index member's in all 40.
7. **No count a thousand times off survives.** Of the member months with a market cap, 126 have one over 8
   times, or under an eighth of, the same name's own median (18 names). In 16 of the names the count in those
   months is 0.6 to 1.35 times the name's own median count on one share basis: the price moved, not the count.
   The other two are a key that is two companies (Talen) and a count from before a deal (ChampionX)
   (`table_facts.json`, part 2). And a name wrong in every month would not hide either: a figure a thousand
   times too large is 200 billion dollars or more whatever the name, no S&P 400 name ever reaches 200 billion
   (its largest figure is 55.2), and the 85 S&P 500 names that do are each one of the largest companies there
   are, read by eye (`largest_caps.json`). The largest figure in the table is 5.50 trillion dollars (Nvidia, 30
   Sep 2026).
8. **Rule C does its main job.** A count 1,000 times too large or too small, filed once, is never used: of 24
   member months reached by that plant, none takes the wrong count (plants A1 and A5). The same repeated in the
   next filing is still held where the other source is there to contradict it (A3). In the real table Garmin,
   PNM Resources and Carnival each filed such a count and none of it reached a market cap.
9. **A count restated for a split before it was filed is seen**, and not scaled twice: 24 of 24 member months
   (plant C3). A count over 200 days old gives no market cap (431 of 463, plant D2; the rest had a count in
   age). A close over 14 days old gives none (9 of 9, plant F3 with 12 days).
10. **The hold is right four times in five.** Of the 88 member months where a count waits and the last
    accepted one is used, the new count was dropped by the next filing in 64, and in 6 more the hold kept a
    repeated error or a split restated early out (`measures.json`, part 1).

## Issues

Severity: **high** is a market cap wrong by 1.25 times or more, or missing, in member months of the test window,
with nothing in the row to say so. **Medium** is wrong by less, or in fewer than 50 member months, or a hole
that is open and not yet large. **Low** is under 1%, or words.

### 1. High. The count from before a deal stays in use

**What happens.** A market cap is a count as filed times today's close. When a company issues shares in a merger,
the close moves at once and the count moves only when the next report is filed. Until then the figure is the
old company's share count at the new company's price.

**Evidence.** The 20 largest month-to-month jumps that neither the price nor a split explains were worked out by
hand (`by_hand/jumps.md`). In 16 of 20 the months before, or the month after, are wrong for the company's size
on the day. Three are real changes on or after the as-of day, and one is a matter of the close (issue 7).

| | Member months at a wrong level | In the test window | Wrong by |
|---|---|---|---|
| A merger paid in shares, or a share issue (14 jumps) | 40 | 36 | 1.8 to 2.7 times too small |
| A reverse split not in the name's list (2 jumps: Arconic, CalAtlantic) | 4 | 4 | 2.3 and 3.0 times, too big |
| **All 16** | **44** | **40** | |

Examples, each checked against the filed counts: International Flavors, 26 Feb to 30 Apr 2021, 14.5 to 15.2
billion dollars where the count in the annual report filed 22 Feb gives 34 to 35; Arconic, 30 Nov 2016 to 31
Jan 2017, 24 to 30 billion where the count filed 9 Nov gives 8 to 10; Johnson Controls, 30 Sep and 31 Oct
2016, 2.19 times too small, in the two months after the eight that are ruled blank.

**How far it reaches.** The 20 are the largest. Over the whole table 170 month-to-month changes of the count in
use are beyond 1.25 times, 72 beyond 1.5 times and 15 beyond 2 times; 147, 60 and 15 of them in the window
(`measures.json`, part 4). Not every one is a deal. How many member months stand at a wrong level before each
was not counted here: in the 20 read by hand it is 2.75 a jump where there is any.

**Is it known.** The README lists it in one clause: "after a merger paid in shares the count in use stays the
one from before the deal until the next count is filed". It gives no size, and nothing WS-01 reads repeats it.

**What would resolve it.** A ruling, on a measurement. What can be known on the day: the company's own current
report of a completed deal (form 8-K, item 2.01) filed after the day the count describes. The filing lists on
disk hold the item codes. A month with one could be given no market cap, or be marked. That needs a count of
how many months it would blank, and of how many of the 170 it would catch. Until then: a known limit, stated
in the skill with its size.

### 2. High. Rule C holds back a real change, and the right count waits

**What happens.** A count more than 2 times, or less than half of, the last accepted one waits until the next
filing repeats it. Meanwhile the old count is used. That is the rule working as designed against an error. A
merger looks the same to it.

**Evidence** (`measures.json`, part 1; names checked against the filed counts).

| The row says | Member months | In the window | Of them, the new level lasted |
|---|---|---|---|
| "the last accepted count: the newest is pending" | 88 | 78 | 24 |
| No market cap: pending, and the last accepted one too old | 57 | 26 | 38 |

- Of the 24, **18 are a real change, and the market cap is wrong by 2.0 to 3.0 times though the right count was
  on file**: Arconic 3, Coterra 3, International Flavors 3, Ingersoll Rand 3, CalAtlantic 1, Kite Realty 3,
  LogMeIn 2. All 18 are in the window. The other 6 are Hexcel's repeated error and a split that First
  Financial Bankshares restated early, where the hold gave the right figure.
- Of the 38 with no market cap, 29 are Nextracker's, June 2024 to October 2026: its facts file holds no newer
  count in those years, so the one count there waits and then grows too old (`table_facts.json`, part 3). The
  other 9: Warner Bros. Discovery 4, CrowdStrike 2, Olin 2, Coterra 1. Seven are in the window.
- **Once a wrong level is accepted, the rule turns on the right count.** Planted (A2): a count 1,000 times too
  large in both sources of one filing is accepted the day it is filed. Nine member months take it. When the
  honest count arrives it is the one held "pending", and 4 more months stay about 1,003 times too large with a
  row that says the newest count is waiting. The same with no second source (A4).

**Is it known.** The README says a real change waits one filing and that "some of those are right". It does not
say that 18 are wrong by 2 times or more.

**What would resolve it.** A ruling. Three ways, each measurable on the 88 and the 57: (a) give no market cap
while a count waits, which removes the 18 wrong months and loses 70 right ones; (b) accept a waiting count
when the company filed an item 2.01 between the two counts; (c) leave it, and state the size. Nextracker needs
a ruling of its own: it is one of the 15 rows of `share_class_rulings.csv` marked "not settled".

### 3. Medium. The first value filed is kept though the company corrected it

**What happens.** Where a day's count is filed twice, the lab keeps the first value. The reason given in the
code is sound: a later report may restate an old count for a split. The same line keeps an error that the
company itself corrected by an amendment before the as-of day.

**Evidence** (`readings.json`, the choice "one day": 41 member months, 33 in the window). Seventeen are
amendments, 15 in the window:

| Name | As-of days | First filed | Amendment | The lab's figure is |
|---|---|---|---|---|
| Plantronics | 31 May to 31 Jul 2018 | 49,290,493 (10-K, 9 May) | 33,261,047 (10-K/A, 16 May) | 48% too high |
| Sealed Air | 30 Nov 2017 to 31 Jan 2018 | 229,996,518 (10-Q, 9 Nov) | 180,386,348 (10-Q/A, 27 Nov) | 27% too high |
| Amedisys | 28 Feb, 31 Mar 2025 | 38,368,072 | 32,810,291 | 17% too high |
| Visteon | 31 Jul to 30 Sep 2019 | 24,954,249 | 27,954,249 | 11% too low |
| MarketAxess | 29 Mar 2019 | 40,585,293 | 37,669,211 | 8% too high |
| BJ's Wholesale | 31 Dec 2021 to 28 Feb 2022 | 145,348,881 | 135,964,608 | 7% too high |
| Kroger | 30 Apr, 31 May 2018 | 865,976,354 | 854,098,314 | 1.4% too high |

"The lab's figure is" is against the amended count. The other 24 are of another kind, mostly a later quarterly
report whose cover carries an earlier report's date, so that the newer count is not seen. All but one are under
1% (Wells Fargo, 2.5%, two member months).

**Is it known.** No. The README does not say that the first filed value is kept.

**What would resolve it.** Where an amendment (a form ending "/A") gives another value for the same day and is
filed by the as-of day, use the amendment's. Moving this one choice changes 41 member months and no other.

### 4. Medium. Transition reports are not read

**What happens.** The lab reads forms 10-K, 10-Q, 20-F and 40-F with their amendments, as the engine does. A
company that changes its financial year files a 10-KT or a 10-QT, with a cover count like any other.

**Evidence** (`readings.json`, the choice "forms": 49 member months, all in the window; 19 names). The largest:
Jefferies, 31 Jan to 29 Mar 2019, 5% too high. In 5 member months there is no market cap at all though a count
was public: Aspen Technology, 31 Aug to 31 Oct 2022, and Orbital ATK, 28 Feb and 31 Mar 2017.

**Is it known.** No. The words do not say which forms are read.

**What would resolve it.** Read 10-KT and 10-QT for share counts. It is the lab's own list
(`share_counts.ACCEPTED_FORMS`), and changing it for counts alone leaves the engine's figures as they are.

### 5. Medium. A cover page dated ahead freezes the count

**What happens.** A count is taken to describe the day its cover gives. A cover dated a year ahead by a slip is
then the "newest" count until a real count passes that date, and every count filed in between is ignored. The
age rule cannot see it: the age is below zero.

**Evidence** (`measures.json`, part 2): 34 member months, 27 in the window, 6 names. Foot Locker's quarterly
report filed 11 Sep 2019 is dated 9 Sep 2020, and its count is used for 15 months. American Airlines' report
filed 23 Jul 2026 is dated 17 Jul 2027: its count is in use from July 2026 and will stay until a count dated
after that. The count in use is within 2.7% of the newest honest one in all 34. Planted (D3): 92 of 125 member
months take the wrong count and nothing refuses it.

**Is it known.** No.

**What would resolve it.** Do not read a count that describes a day after the day it was filed. Moving this one
choice changes 34 member months and no other. It is small today and open-ended for American Airlines, which is
in the lockbox months.

### 6. Medium. A count that is not the whole company

**What happens.** The ordinary count is the cover page's. For a few companies that is one listing or one class.

**Evidence.**
- **Carnival.** In 60 of its 131 member months with an average to set it beside, the cover count is under 0.8
  of the company's own quarter's average (median 0.745), all 60 in the window (`measures.json`, part 5; the
  sampled month, 31 Mar 2026, is about 10% low). The likely reason is that the average counts the shares of
  Carnival plc, a second listed company of the same group, and the cover does not: SEC's ticker list of 21
  April 2026 carries it as a registrant of its own and the lists from July do not, Alpaca's typed list turns
  its symbol into CCL on 8 May 2026, and the next cover count is 0.99 of the average. No filing on disk says
  so, and this review does not rule it. It has no row in `share_class_rulings.csv`.
- **The 73 names on a quarter's average.** In two of the six sampled, the classes on the cover add up to more
  than the average, because the average leaves out unvested shares: Houlihan Lokey 5.4% low, Watsco 7 to 10%
  low. The README gives the general figure (within 2% on 102 of 129 months).
- **Over the whole table** the screen finds no other name persistently below its average. Of the member months
  on an ordinary count that have an average to compare, 99.2% of the S&P 500's and 98.6% of the S&P 400's are
  within 0.8 to 1.25 of it. Those above are a count newer than the average after a deal (issue 1 seen from the
  other side), and 539 where one of the two was filed in thousands or millions. The market caps there are of
  ordinary size (what is right, 7), so it is the average that is off, and an ordinary name does not use it.
- **Planted** (B1, B2): a count at 0.6 or 1.4 of the true one from a day on is used in 487 of 487 member
  months. Nothing in the lab compares a count with anything but the count before it.

**What would resolve it.** A ruling for Carnival. And a standing check, run when the table is made: each
ordinary count beside the quarter's average, with the names outside a band read one by one.

### 7. Medium. Under Armour's closes from April to December 2016 look like another class's

**What happens.** `price_pieces.csv` gives the key UAA the bars of the file asked as "UAA" from 8 Apr 2016.
Until 6 Dec 2016 those bars are the lower-priced of two series, and from 7 Dec the higher-priced. The file
asked as "UA" in March 2016 is the mirror image.

**Evidence** (the raw price files; no filing on disk names the change). On 6 and 7 Dec 2016 the file in use
closes at 25.41 and 32.27, and the other at 30.94 and 27.03. The file in use is the lower on 166 of 169 shared
days before, and the higher on 268 of 268 after. On the 8 as-of days from 29 Apr to 30 Nov 2016 its close is 7%
to 17% below the other's.

**What it touches.** 8 member months of the market cap, all in the window, 7% to 17% low if the other file is
the class the key stands for. **And it is not only a market cap matter**: the two closes either side of 7 Dec
2016 are two different shares, and a hold over that day reads the step. That is for the lead to bring forward
under the rule on a failure inside the window.

**What would resolve it.** The company's own notice of the symbol change read in a filing (not on disk: a
pull), then a ruling on the piece. This review settles nothing here: a company is never guessed.

### 8. Medium. What the lab's checks cannot see

Twenty-five faults were planted on 15 names drawn by seed, through the lab's own functions, after a control
that gave the table's own figure in every member month of all 15 (`plant.json`). "Reached" is the member months
the fault could touch.

| Fault | Plant | Reached | No market cap | Honest figure kept | Wrong figure, nothing said | Wrong figure, row says "pending" |
|---|---|---|---|---|---|---|
| Another scale, once (x 1,000) | A1 | 24 | 2 | 0 | 0 | 22, within 2% of honest |
| Another scale, both sources | A2 | 34 | 17 | 4 | **9, at 1,000 times** | 4, at 1,003 times |
| Another scale, repeated | A3 | 51 | 25 | 0 | 0 | 26, within 3% |
| The same, no second source | A4 | 51 | 39 | 0 | **9, at 1,000 times** | 29, up to 999 times |
| Another scale, under 2 times (x 1.9) | A6 | 24 | 0 | 0 | **24** | 0 |
| The whole file at another scale | A7 | 715 | 547 | 0 | **168, at 1,000 times** | 0 |
| One class counted (x 0.6) | B1 | 487 | 0 | 0 | **487** | 0 |
| A class counted twice (x 1.4) | B2 | 487 | 0 | 0 | **487** | 0 |
| A split, rightly handled (control) | C1 | 22 | 0 | 22 | 0 | 0 |
| A split the list lacks | C2 | 22 | 0 | 0 | **22, at half** | 0 |
| A count restated before it was filed | C3 | 24 | 0 | 24 | 0 | 0 |
| A count restated before the split takes effect | C4 | 24 | 0 | 0 | **12, at double** | 12, within 1% |
| A count not restated after the split | C5 | 27 | 0 | 0 | **21, at half** | 6, within 1% |
| Known too early (a wrong filing day) | D1 | 22 | 0 | 3 | **19** | 0 |
| Very old | D2 | 463 | 431 | 3 | 29, within 3% | 0 |
| Dated ahead | D3 | 125 | 0 | 33 | **92** | 0 |
| Another company's file | E1 | 715 | 0 | 0 | **715, up to 10 times** | 0 |
| Another company's counts from a day on | E2 | 487 | 0 | 0 | **487** | 0 |
| Another company's bars from a day on | E3 | 485 | 0 | 0 | **485** | 0 |
| The close of the wrong day | F1 | 713 | 0 | 0 | **713** | 0 |
| A close adjusted for a later split | F2 | 230 | 0 | 0 | **230, at half** | 0 |
| A close 9 trading days old | F3 | 9 | 0 | 0 | **9** | 0 |
| A close 12 trading days old | F3 | 9 | 9 | 0 | 0 | 0 |

Read with four cautions, each in the result file. The classes are counted over every member month of the
names, so they can add up to more than "reached". "Honest figure kept" is sometimes chance: one name's count
did not change. A plant of a missing class ruling (B3) proved nothing, since the three names drawn have no
ordinary count in age. And a day filed twice (D4) reaches no month by the rule's own words; the lab kept the
first value on all 12 names, which is issue 3.

**What it means.** The lab's checks are the 2-times band against the count before, the range of 0.2 billion to
20 trillion dollars, and the two ages. They stop a large slip in one filing. They do not stop: a whole file at
another scale where the company is under 20 billion dollars; anything under 2 times; another company's file,
counts or bars; a split missing from the list; a close of another day.

**What would resolve it.** Standing checks, run each time the table is made, as the filed figures have six:
the rebuild (`rebuild.py`); a count beside the quarter's average; the close beside the second pull; and the
check of whose filings a name is handed (`filed_check_right_company`) put to the universe table's own company
numbers, which it does not read today.

### 9. Low. A split's factor is not exact

The factor is the median of a ratio of prices kept to the cent, so a three-for-one is 3.000512 and a
four-for-one 3.99957. It moves 71 member months by at most 0.017% (`readings.json`, the choice "split factor":
75 member months, 58 in the window; the other 4 are a step of this reader's own, Honeywell's spin-off of 2016,
where the lab is right to scale nothing). **Resolve:** set a step found to the simplest fraction near it.

### 10. Low. A count accepted after the close of the as-of day

3,135 member months rest on a count filed on the as-of day itself. By SEC's acceptance time, 1,210 were accepted
at or after 4pm New York that day (873 in the window), 1,569 before, and 356 have no time on disk
(`measures.json`, part 3). It is the lab's convention everywhere: "filed on or before the day". A count moves
little between two reports, so the size is small (the sampled case is 0.07%). **Resolve:** a line in the skill
that says so. No change asked.

### 11. Low. A cover count copied from a year before

Cardinal Health's report for 31 Oct 2017 carries, to the share, the count of 27 Oct 2016; the figure is 1% to 2%
high for the quarter. Found in the sample; not counted over the table. **Resolve:** nothing can, from one
source. A known limit.

### 12. Low. Three places the table hands over a figure the rulings would not

- Johnson Controls is blank to 31 Aug 2016 by ruling. On 30 Sep and 31 Oct 2016 the figure handed over is still
  the earlier company's count, 2.19 times too small (issue 1).
- Chubb, 29 Jan 2016: the count is from before the merger of that month, 1.42 times too small.
- For 11 company numbers the facts file is on disk twice, and the lab reads the earlier pull. The counts are
  the same in all 11 (`own_table.json`), so nothing moves today.

The 4 member months the comparison left (Valaris, 30 Apr to 31 Jul 2019): this side's split list is made from
its own reading of the price pieces and lacks the reverse split of April 2019. The lab's has it. Its figures
are right by its rule; 30 Apr is one of the 44 of issue 1.

### 13. Low. The README describes an older table

- It says the table is "the FOURTH build" of 7 Dec 2026. The table on disk is the fifth, of 11 Dec.
- Its coverage figures are the second build's: 2,965 name-months with a price and no market cap, 2.5%; S&P 400
  3.3%. Today's are 2,712, 2.30%; S&P 400 2.82% (`handed.json`: the member months with none, less those with
  no close and the eight ruled blank). Its table of reasons and its table by sector are of that older build
  too. Telecom / Media is given as 15.2% of the name-months that have a price; of all its member months in the
  S&P 500, the keys with no price file counted, 29.5% have nothing handed over.
- Its counts by source are close and not the table's: cover page 108,532 against 108,752, the average 5,568
  against 5,554, pending 96 against 88 (`table_facts.json`).
- Its list of columns leaves out `share_count_on` and `share_count_age_days`.
- It says 73 names use the average, Berkshire and Visa have their own, and 16 have none. `share_class_rulings.csv`
  has 15 more rows, "not a class matter: not settled". They get the ordinary count. Nothing says so.

### 14. Medium for WS-01. The skill does not say what WS-01 must know

The question was: does the skill tell WS-01 what it must know, such as how old a share count can be and how
share classes are treated? **No.** The skill has one row: "`filed.market_caps(view)`, from
`view.table("market_caps")`: the lab's own. January 2016 has none", and one sentence that market caps are not
reached by a figure filed at another scale. A workstream's reading list (`PROGRAM.md`, Section 11.2) does not
include `research/lab/README.md`, where the rest is.

What a run's report prints of the table is also wrong for one row in twenty: "Its share count is the newer of
two filed ones, at most 200 days old" (`feature_tables.MARKET_CAP_LIMIT`). For 5,554 member months it is a
quarter's average, up to 280 days old.

What WS-01 needs, each line with its figure from today's table:

| What | The fact | Where it is measured |
|---|---|---|
| How old a count can be | Up to 200 days from the day it describes. Median 59 days; 5.8% of the S&P 500's cover counts and 4.2% of the S&P 400's are over 100 days old | `table_facts.json`, part 1 |
| The 73 names with more than one class | A quarter's AVERAGE, not a count on a day, up to 280 days old: 5,554 member months, 39% and 43% of them over 100 days old. It can be 5% to 10% under all the classes together | `table_facts.json`; issue 6 |
| Berkshire, Visa | The lab's own reading of each report: class A x 1,500 + class B at the class B price; Visa's own as-converted total | README |
| Names with no market cap at all | 23 of 721 in the S&P 500 and 27 of 885 in the S&P 400 have none in any month: among them the 16 ruled to have none (Tyson, Constellation Brands, Stifel, Greif), four banks with no SEC facts file (Bank OZK, Cadence, Signature, First Republic) and the keys with no price file | `handed.json` |
| How many months have none | 2.70% and 2.82% after the first month; 2.80% and 2.48% in the window. **29.5% of Telecom / Media in the S&P 500** | `handed.json` |
| A blank is not a small company | A name with none has no row. A value signal has no value there, and the names missing are not a random draw | README says it; the skill does not |
| A figure can be from before a deal | 170 jumps of the count in use beyond 1.25 times; off by 1.8 to 3 times in 44 member months around the 20 largest | Issues 1 and 2 |
| A row cannot be told apart | A feature is handed `date`, `key`, `market_cap` and nothing else. The README asks a workstream to "say which rows rest on an average (`share_count_source`)": no door hands a feature that column | `feature_tables.py`; README |
| Alphabet | GOOGL's figure is every class at GOOGL's price. GOOG has none | `handed.json` |
| The day | The count known by the END of the as-of day, at that day's close as traded | Issue 10 |

Not in the words either, and each cost this reader a difference: which forms are read (issue 4); that the first
value filed is kept (issue 3); that a split already in a count is not applied again; that the "tag the engine
reads" is three tags; what a row of `price_pieces.csv` with no days means.

**What would resolve it.** A paragraph in the skill beside the row, with the ten lines above; the limit a
report prints corrected; and the README brought to the table on disk.

## The months with no market cap, and why

After the first month, which is scored on 31 Dec 2015 before the first price bar and has none for any of its 504
and 400 names (`handed.json`):

| Why | S&P 500 | In the window | S&P 400 | In the window |
|---|---|---|---|---|
| No close on the day (six keys with no price file: GOOG, NWS, FOX, DISCK, UA, ACE) | 542 | 449 | 0 | 0 |
| More than one class of share and no ruling gives a count (the 16 names) | 465 | 300 | 595 | 312 |
| The newest count is over 200 days old | 325 | 267 | 137 | 78 |
| More than one class: the average is not in age that day | 215 | 183 | 120 | 102 |
| No count filed by the day under either source | 114 | 96 | 239 | 210 |
| No SEC company number, or no facts file | 67 | 67 | 323 | 271 |
| Outside 0.2 billion to 20 trillion dollars | 27 | 24 | 26 | 10 |
| A count waits and the last accepted one is over 200 days old | 20 | 18 | 37 | 8 |
| The price is over 14 days old | 0 | 0 | 2 | 0 |
| Ruled blank for the table handed over (JCI; the universe table has a figure) | 8 | 8 | 0 | 0 |
| **All** | **1,783 of 66,043** | **1,412 of 50,449** | **1,479 of 52,400** | **991 of 40,000** |

- **By year** the share is 1.9% to 3.2% in the S&P 500 and 2.0% to 4.1% in the S&P 400, highest in 2025 and
  2026 in the S&P 400.
- **By sector**, S&P 500: Telecom / Media 29.5% (621 of its member months), Retail / Consumer 4.6%, every
  other known sector 2.2% or less. S&P 400: Telecom / Media 8.7%, Banks / Financials 3.6%, Retail / Consumer
  3.4%. A name with no sector has none in 88% and 100% of its months.
- **By name**: 23 names of the S&P 500 and 27 of the S&P 400 have none in any month; 72 and 57 more have none
  in some.
- **The second reader gives the same answer** on which months have none: 4,151 member months have none on both
  sides, and where only one side has none the cause is one of issues 3 to 5 or this reader's own reading.
- Two reasons hide a count that exists: "over 200 days old" where a transition report was not read (issue 4),
  and "a count waits" where the change was real (issue 2).

## What could not be checked

- **The count at its source.** The first page of the report is on disk for none of the 39 sampled months, so
  every count rests on SEC's facts file, which the lab reads too. A slip in that file that is also on the cover
  cannot be seen either way.
- **Berkshire's and Visa's tables** are the lab's own readings of their reports. They were used as they are.
- **Whose filings a name is handed.** The second reader took the universe table's company number. In the
  sample the company was the member in every case that disk could tell.
- **Closes before 10 Nov 2020** have no second pull to stand beside.
- **One class or several**, for an ordinary name, rests on the absence of a class tag and on the count sitting
  near the average. The facts file leaves out figures reported by class.
- **Hamilton Lane** (sampled, no market cap by ruling): the report that held its count on the day is not on
  disk. For size alone, a later count gives about 4.7 billion dollars; the ruling costs its 27 member months.
- **Most of the deals** behind the jumps are known only by an 8-K's item code: the text is not on disk. One
  (Leidos, 2016) could not be named from disk at all.
- **A repeated cover count** (issue 11) was not searched for over the table.

## For the lead

- **Commits on the branch**, oldest first: `45ab0ae` (the second reading and the rule, 12:08pm NZ), `795806f`,
  `6c80c60`, `689cd6c`, `09e2099`, and the one that holds this file. Times from `git log`.
- **Two scripts ran twice**, each first result kept and committed before the second run, with the reason in
  the script's first lines: `readings.py` (a blank read back from a table as a figure) and `measures.py` (two
  lines too loose). The review reads the second run of each.
- **The hook was over its time line** at every commit that ran every test: 14 min 16 s, 10 min 41 s, 7 min 5 s,
  6 min 13 s and 6 min 33 s, each with another session's test run or one of this session's subagents busy on
  the PC. Every run passed: the fifth read 3,821 passed, 3 skipped. The commit that holds this file ran after
  these words were written.
- **One slip against the standing rules:** three lines of `measures.py` were changed once through a Python
  one-liner and not the file tools. The change was held to `git diff` line by line straight after: the three
  replacements and nothing else.
- **Subagents** worked the hand sample, the jumps and the plants. Their claims that this review leans on were
  checked against the raw files before use: the counts and closes of Arconic, International Flavors,
  CalAtlantic, Carnival and Cardinal Health, the Under Armour files, and the planting code.
- **Nothing was fixed**, nothing of the lab's was edited, and WS-02's branch was not touched.
- **Above the line of 8 Dec** (a member month in the window, by a size read from levels): issues 1, 2, 3, 4, 5,
  6 and 7. Issue 7 is a price matter inside the window as well as a market cap one.
