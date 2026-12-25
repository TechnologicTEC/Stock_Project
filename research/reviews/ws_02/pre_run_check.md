# WS-02: Quality and profitability — the check before the first run

Written 24 Dec 2026, from 5:52pm to 6:11pm NZ (from the clock), the last check
finishing at 6:09pm. By a session that did not build the features. Checked:
`research/registry/ws_02.yaml`, `research/lab/features/ws_02/`,
`research/workstreams/ws_02/` and `tests/research/ws_02/`, on branch
`research/ws-02-quality` at `6e8c049`.

The harness was not run. No return was computed or read: every check here is made on
the lab's tables of filed figures, on SEC's own facts already on disk, or on git. No
month from June 2024 on was asked for. No feature and no registry line was changed.

## Bottom line

- **No wrong sign, no wrong year, no wrong company and no financial company let in.**
  All seven features and `WS02-ALL` were written again from the registry's words alone,
  from the lab's tables as files, before the workstream's code or the lab's helper was
  opened. Where both versions give a value the two are the same to the last digit:
  372,562 of 372,565 name-months in the two indexes.
- **Ten values worked out by hand from the table's rows, and the combination for one
  name, are the workstream's to the last digit.**
- **The combination is as registered**: the seven of the first commit, a blank counted
  as the middle, four of seven needed, rounded before it is ranked.
- **The process is clean in git.** All eight were registered in one commit before any
  feature file existed, and the registry file has not changed since.
- **One fault matters (issue 1). WS02-NOA and WS02-ACCR read a line as zero for
  companies that did file it, under a name the lab does not look for.** Oracle is given
  no long-term debt in January 2016; it had filed 39.9 billion dollars of it. In the
  S&P 500 this moves 3,135 to 3,576 of WS02-NOA's 35,519 values and 3,283 of
  WS02-ACCR's 22,735. It weakens the two entries; it does not turn them round.
- **A second, smaller one (issue 2)**: WS02-ACCR reads a year's change as nil in 502
  name-months where the table itself holds a figure for the year before.

Issues: 1 high, 1 medium, 5 low.

## Should anything stop the first run?

- **Nothing found stops WS02-GPA, WS02-INVCH, WS02-PACC, WS02-CFOA or WS02-DGPA.**
  They read no blank as zero, and nothing else found touches their values.
- **WS02-NOA and WS02-ACCR should wait for a ruling on issue 1.** Each entry runs once,
  and the fault is known now. `WS02-ALL` waits with them: it is run last in any case.
- The ruling is the owner's. What it could be is under issue 1. Nothing is adopted here.

## How severity is used here

- **High**: values of an entry are wrong for enough names, by enough, that the entry
  should not run before a ruling.
- **Medium**: values are wrong for some names in a way a reader of the result must be
  told. The run need not wait.
- **Low**: a record or a wording to put right, or a small limit to state.

## What is right

Each line is a check that could have failed and did not.

| What was looked for | What was found | Where |
|---|---|---|
| A wrong sign | None. Each formula and its minus sign is the registry's, in the code, in the checker's own version, and in ten values by hand | `compare_*.json`, `by_hand.json` |
| A wrong year before | None. 457,709 figures "a year before" were read into values in the two indexes: every one is the same tag's, 355 to 373 days earlier | `what_is_read_*.json`, `a_year_before` |
| A wrong company | None. Each month's names and scoring day are the same in both versions, and a name reads only the filings that stand for it that month. DOW in July 2019, when the ticker had just become another company's, has no value | `compare_*.json`, `the_same_inputs`; `by_hand.json` |
| Figures of different days in one value | None among this year's figures: each has the period end of `assets`. Among last year's, 78 places of 457,709 (issue 4) | `what_is_read_*.json` |
| A figure too old, or made public after the scoring day | None. The oldest is 187 days old, the newest 25, and none became public after its day | `what_is_read_*.json`, `the_day` |
| A filed zero read as a blank | None. A zero that was filed is a figure, in the code and in both versions' values. Three values of WS02-PACC in the S&P 400 have a net income of exactly nil and are divided by 0.01, as registered | `what_is_read_sp400.json`, `pacc`; `loose_ends_*.json`, `exactly_nil` |
| A blank read as zero | Only in the lines the registry names, and only where the lab's `may_be_zero` says so. But the lab says so too often: issues 1 and 2 | `zero_readings_*.json` |
| Equal values split by rounding | None. No two names of a month have values closer than one part in a million million and not equal, in any of the eight. Two share classes of one company (159 to 362 company-months an entry in the S&P 500) always have the same value. The S&P 400 has no such pair | `compare_*.json`, `equal_values` |
| A financial company let in | None. Of 9,981 and 9,809 member months with a SIC code from 6000 to 6999 (the workstream's count), none has a value in any entry. Six names have no code, and the registry keeps such a name. Only YHOO has a value, in its 18 months. FRC, CADE and OZK have filings named and no row of figures in the table; ACE and DISCK have no filings named. So none of the five has a value | `compare_*.json`, `financial_companies`; `loose_ends_*.json`, `names_with_no_code` |
| The coverage the registry gives | It comes back for all seven in both indexes, to the tenth of a percent (WS02-GPA 25,071 of 40,972, 61.2%) | `compare_*.json`, `name_months` |

## The issues

### 1. High: WS02-NOA and WS02-ACCR read a line as zero that was filed under another name

**What happens.** The registry lets a blank be read as zero in three lines of WS02-NOA
(`long_term_debt`, `minority_interest`, `short_term_investments`) and three of WS02-ACCR
(`short_term_investments`, `debt_due_in_a_year`, `short_term_borrowings`), "only where
the lab says it may be (may_be_zero)". The lab says so where nothing but zero was filed
for the line under the tags on its own list. A company that files the line under another
tag is therefore read as having none. The features do what the registry says. The gap is
in what the lab's `may_be_zero` can see.

**How it was measured.** For every value in which a line was read as zero, SEC's own
facts for the company (the files the table was made from) were opened for the day of
`assets`: was a figure other than zero filed for that day, by the scoring day, under a
tag that is not on the lab's list? The tags were fixed before the counted run, from
what each means, after a first look by hand at which tags the facts hold
(`zero_readings.py`). Each is counted on its own in the result, so a reader can leave
one out.

**Three checked by hand, January 2016** (`zero_readings_sp500.json`, `first`):

| Name | Read as zero | What SEC's facts hold for the day | Beside its assets |
|---|---|---|---|
| ORCL | long_term_debt | `LongTermNotesPayable` 39,940 million | 37.5% |
| AMGN | short_term_investments | `AvailableForSaleSecuritiesCurrent` 27,894 million | 38.8% |
| F | long_term_debt | `DebtAndCapitalLeaseObligations` 126,425 million, a total that holds the part due within a year | 57.6% |

**How many names it touches**, S&P 500 then S&P 400 (`zero_readings_*.json`):

| Entry and line | Values with the line read as zero | Of them, with a figure under another tag | Companies | The middle one beside assets | Over 5% of assets |
|---|---|---|---|---|---|
| NOA, short_term_investments | 24,179 / 20,656 | 1,596 / 778 | 72 / 46 | 2.7% / 2.3% | 667 / 270 |
| NOA, long_term_debt, a tag that says long-term | 3,332 / 4,084 | 965 / 1,075 | 28 / 41 | 21.5% / 18.1% | 880 / 920 |
| NOA, long_term_debt, only a total of debt | the same | 443 / 343 more | 14 / 20 | 30.7% / 15.8% | 432 / 253 |
| NOA, minority_interest | 15,228 / 14,598 | 776 / 616 | 25 / 33 | 1.3% / 1.2% | 221 / 131 |
| ACCR, short_term_investments | 16,031 / 14,328 | 929 / 581 | 56 / 41 | 1.7% / 1.9% | 363 / 189 |
| ACCR, debt_due_in_a_year | 4,209 / 5,092 | 557 / 540 | 36 / 35 | 1.9% / 2.2% | 174 / 134 |
| ACCR, short_term_borrowings | 12,262 / 13,307 | 1,984 / 1,563 | 94 / 87 | 1.6% / 0.8% | 414 / 257 |

Of 35,519 and 25,849 values of WS02-NOA, and 22,735 and 17,721 of WS02-ACCR. The two
debt lines of WS02-ACCR share one list of tags, so a name-month can be in both rows.

- **Many of the "no long-term debt" readings are companies with debt**: 1,408 of 3,332
  in the S&P 500 (four in ten) and 1,418 of 4,084 in the S&P 400 (a third), the totals
  of debt counted in. The commonest tags are
  `ConvertibleLongTermNotesPayable`, `SeniorLongTermNotes`, `LongTermLineOfCredit` and
  `ConvertibleDebtNoncurrent`.
- **Short-term investments are read as zero in two of three WS02-NOA values** (68% and
  80%). Most are true: 6.6% and 3.8% of those readings have a figure under another tag.
  `AvailableForSaleSecuritiesCurrent` is the commonest by far (1,132 and 398).
- **WS02-ACCR reads a change, so what counts there is the year's change** in the other
  tag: over 1% of average assets in 514 and 324 values for investments, and in 1,292 and
  794 for short-term borrowings.

**What it does to the rankings** (`zero_effect_*.json`). The other tags' figures were put
into each entry's own formula, the largest of a line's tags and never their sum, and the
result set beside the registered value. It is the size of an error. It is not a
definition: nothing of it is registered, run or kept.

| | Values | That move | By over 0.05 | By over 0.10 | Rank correlation with the registered: the middle month, the lowest | Of the top fifth, not in the moved one's | Of the bottom fifth |
|---|---|---|---|---|---|---|---|
| S&P 500, WS02-NOA, tags that say long-term | 35,519 | 3,135 | 1,545 | 1,125 | 0.980, 0.920 | 5.2% | 3.4% |
| S&P 500, WS02-NOA, with the totals of debt | 35,519 | 3,576 | 1,973 | 1,539 | 0.969, 0.894 | 5.9% | 4.9% |
| S&P 500, WS02-ACCR | 22,735 | 3,283 | 583 | 205 | 0.950, 0.889 | 8.2% | 8.8% |
| S&P 400, WS02-NOA, tags that say long-term | 25,849 | 2,343 | 1,307 | 1,080 | 0.965, 0.924 | 7.0% | 3.8% |
| S&P 400, WS02-NOA, with the totals of debt | 25,849 | 2,653 | 1,552 | 1,264 | 0.957, 0.897 | 9.1% | 4.7% |
| S&P 400, WS02-ACCR | 17,721 | 2,422 | 381 | 168 | 0.961, 0.916 | 5.8% | 6.1% |

- **Read plainly**: about one WS02-NOA value in ten and one WS02-ACCR value in seven is
  not what its paper would compute, and 3% to 9% of the names in a top or bottom fifth
  are in the wrong fifth. The rankings stay 0.95 to 0.98 alike in the middle month. So
  a real signal would be weakened, by a few percent of its size, and not hidden. This
  is a measurement of values. What it does to a result was not measured, and cannot be
  without a return.
- **The names are not a random draw.** The first eight in January 2016 are AAPL, ADM,
  AKAM, AMGN, BDX, BIIB, BRCM and BSX for investments, and ADI, AKAM, CRM, CTXS, FAST,
  ORCL, REGN and RHT for debt. Which industries they lean to was not counted.
- **The lists of tags are not complete.** The plain words find more (the result's
  `other_tags_the_plain_words_find`), restricted cash and investments most often. So the
  counts are a floor, and a figure under two of a line's tags was counted once.

**What would resolve it.** The owner's ruling, before WS02-NOA runs. Three ways were
seen; none is adopted here.

1. **Run as registered and state the limit.** The findings report gives these counts
   under "Data" and beside both results. Nothing is built.
2. **The lab holds these zeros back.** The lead adds the tags found here to the tags
   that leave a mark (`research.lab.filed_figures.DROPPED`), makes the tables again and
   runs their checks. The names then have no value instead of a wrong one. No feature
   line and no registry word changes, since the registry reads a zero "only where the
   lab says it may be". `features_match` and `enough_values` are then run again, as the
   workstream's hand-over already says for any change.
3. **The lab reads the figures.** The tags are added to the items themselves. That is
   a larger change: each tag needs a ruling on what it means, as the ten items with
   differing tags had.

### 2. Medium: WS02-ACCR reads last year's figure as zero where the table holds one

**What happens.** The registry says of a blank read as zero: "Its figure a year before is
then zero too." So the year's change in that line is nil. The lab's mark holds a zero
back only where a figure other than zero was filed for a period that ended under 365
days before the cash flow's end. A balance sheet exactly a year before is 365 or 366 days
before, so it does not count. A company that had the line last year and has none this
year gets a change of nil, where the true change is the whole of last year's figure.

**Evidence** (`what_is_read_*.json`, `the_year_before_was_not_zero`). The table itself
holds a figure other than zero for the day of `assets` a year before, public by the
scoring day:

| Line | S&P 500 | Over 1% of average assets | Over 5% | S&P 400 | Over 1% | Over 5% |
|---|---|---|---|---|---|---|
| short_term_investments | 92 of 16,031 | 31 | 5 | 53 of 14,328 | 18 | 8 |
| debt_due_in_a_year | 102 of 4,209 | 61 | 21 | 95 of 5,092 | 39 | 8 |
| short_term_borrowings | 89 of 12,262 | 42 | 9 | 71 of 13,307 | 41 | 11 |

283 and 219 name-months: 1.2% of WS02-ACCR's values in each index. The largest is 12.4%
of average assets in the S&P 500 and 15.4% in the S&P 400.

- **The code does what the registry says.** `CANDIDATES.md` names this as a known limit
  ("The lab's mark covers twelve months only"). It gave no size; this is the size.
- **A year of 52 weeks is treated unlike a calendar year.** Its balance sheet a year
  before is 364 days before, so it does count, and the value is blank. That is the
  "mark" difference between the two versions below: 241 name-months, all at 364 days
  but for one name in one month, at 363.
- WS02-NOA is not touched: it reads no change in these lines.

**What would resolve it.** Either the findings report states it with these counts, or
the lead widens the lab's twelve months to take in the balance sheet a year before, so
that these values are blank and not wrong. It goes with the ruling on issue 1.

### 3. Low: a new holding company's small balance sheet gives WS02-NOA its lowest ranks

**Evidence** (`loose_ends_*.json`, `very_large_values`). WS02-NOA divides by `assets` a
year before. Where a new holding company's own first balance sheet stands for the year
before, that is next to nothing, and the value is enormous:

| Name | Months | `assets` a year before, in dollars | WS02-NOA |
|---|---|---|---|
| WRK | 3, from September 2016 | 10 | -1,527,800,000 |
| AMCR | 3, from June 2020 | 130 | -80,567,692 |
| FTI | 1, May 2018 | 74,100 | -141,024 |
| LIN | 4, from December 2019 | 8,929,551 | -6,690 |
| ARRS, S&P 400 | 4, from December 2016 | 13,211,000 | -315 |
| AM, S&P 400 | 3, between October 2019 and April 2020 | 39,408,000 and 47,705,000 | -126 to -165 |

18 name-months, each at the bottom of its month's ranking for a reason that is not the
company's. Nine more values are over 5 in size on assets in the hundreds of millions or
the billions (AMD, CHTR, INCY, and LOGM in the S&P 400): those are not this fault.

In the S&P 400, HRC in December 2021 has an `assets` figure of 4,999.1 dollars, a figure
at another scale. It gives HRC the top rank in three entries that month: 317,677 in
WS02-GPA and WS02-DGPA and 95,237 in WS02-CFOA.

**What would resolve it.** Both are known limits of the lab's table (the hand-over,
"The filed figures"). The findings report names these 19 name-months under "Data".

### 4. Low: a figure a year before is not held to the day of assets a year before

**Evidence.** The registry's "one day for all" is held for this year's figures. For last
year's, the lab hands over the same tag's figure nearest to 365 days earlier, a line at
a time. In 21 places of 261,716 in the S&P 500 and 57 of 195,993 in the S&P 400 a line's
figure a year before is of another day than `assets` a year before
(`what_is_read_*.json`). Two kinds were seen:

- the same year-end balance filed under two dates a few days apart, with one value
  (SYNA, EXEL, PRGO): nothing is wrong with the value;
- a balance sheet restated on the first day of the new year, after a new accounting
  rule, taken as "a year before" because it is a day nearer to 365: LDOS's debt due
  (80 million in place of 72), VSAT's assets (4,242 million in place of 3,915).

For `assets` alone, 71 of 40,524 name-months in the S&P 500 and 51 of 30,002 in the S&P
400 have two balance sheets 355 to 373 days before, with different values. They differ
by over 5% in 16 and 15 (`loose_ends_*.json`, `two_balance_sheets`).

**Which side the words support.** The checker's version leaves these values blank, the
workstream's gives them. The registry says "before" is "as the lab hands it over", and
the workstream's hand-over says openly that last year's figures are not held to one
day. So the workstream's is the registry's. It is a known limit: 66 name-months.

### 5. Low: four differences from the list's code that the entries do not state

`SignalDoc.csv` and the code of release v2.1.0 were opened
(`Signals/pyCode/Predictors/GP.py`, `NOA.py`, `ChInv.py`, `PctAcc.py`, `Accruals.py`; the
table's SHA-256 begins `0ceb11020c2138c2`, as the workstream's note says). Each formula is
the entry's, but for what the entry states and these:

- **WS02-NOA's equity is all of shareholders' equity**, preferred stock in it. The code
  has common equity (`ceq`), which leaves preferred stock out.
- **WS02-NOA's prior evidence is for the paper's measure**, which counts debt due within
  a year too. The workstream's own note says so (`ws-02-additions.md`, the row for NOA);
  the entry cites Hou, Xue and Zhang's 0.44% (t 3.25) without it.
- **The list's code leaves financial companies in** for NOA, ChInv, PctAcc and Accruals,
  and drops them only for GP. The registry drops them for all seven, and says so as a
  rule, not as a difference from the code.
- **Where the cash flow is missing, the list's PctAcc falls back on the balance sheet.**
  Here the value is blank.

**What would resolve it.** A line each in the findings report. No registry line needs
changing: none of the four changes a tier.

### 6. Low: tier A for the five rests on a decision that is not yet in RULES.md

**Evidence.** The five tier A entries are the list's GP, NOA, ChInv, PctAcc and Accruals,
each rated `1_clear` there, each named in its reference. WS02-CFOA and WS02-DGPA are on
the list under no name: the table was searched for operating cash flow and for gross
profit, and holds neither formula. So far the tiers are right by `RULES.md`.

`RULES.md` also says: "Another window than the list's keeps the tier only if a paper
uses that window, and the entry cites it." The entries read the last twelve months by
the day they became public, where the list reads the last full year, six months old. No
paper is cited for that. The tier is kept by a project decision of 24 Dec 2026, recorded
in `CANDIDATES.md` (decision 1) and quoted in each entry.

**What would resolve it.** The lead adds the rule to `RULES.md`, as the workstream's
hand-over already asks.

### 7. Low: the list says three coverage figures were known when its limits were set

**Evidence.** `CANDIDATES.md`, under "The limits, and what they left": "Three coverage
figures were known". The script committed with the limits names four
(`candidate_values.py`, its docstring): the fourth is overheads, 53.2% and 47.4%. That is
the line by which operating profit fails the limit of half the companies. The limits
were still committed before any result, and the decisions let them stand.

**What would resolve it.** A dated line in `CANDIDATES.md` naming the fourth.

## The comparison, name by name

Both versions were made for every member of each index in each of the 101 months. The
rule was committed with the checker's version, before the workstream's code was opened:
the same names have a value, every value is within one part in a thousand million of
the other, and every name has the same rank in both.

| | S&P 500 | S&P 400 |
|---|---|---|
| Member months | 50,953 | 40,400 |
| Name-months with a value in both, the seven together | 212,003 | 160,562 |
| Of them, equal to the last digit | 212,000 | 160,562 |
| With a value in one version only, or apart | 550 | 487 |
| WS02-PACC and WS02-CFOA | no difference | no difference |
| The combination's own arithmetic, on the workstream's seven | 35,096 of 35,096 equal | 25,945 of 25,945 equal |

From `compare_sp500.json` and `compare_sp400.json`. Every one of the 1,037 differences
has a cause (`what_is_read_*.json`, `the_differences`: none is "not explained"). There
are five causes, each a place where a second reader took the words another way:

| Cause | Entries | S&P 500 | S&P 400 | Which side the words support |
|---|---|---|---|---|
| Gross profit made from two other figures: the helper takes the newest of them, the checker took the first in the lab's order | GPA, DGPA | 185 | 68 | The workstream's. The registry names the lab's helper as the source of every figure |
| A line with no figure for the day and a zero filed for an earlier day: the helper's `may_be_zero` is False, the checker read a zero | NOA, ACCR | 207 | 267 | The workstream's: "only where the lab says it may be" |
| A figure other than zero for a period that ended 364 days before the cash flow's end: inside the helper's twelve months, outside the checker's | NOA, ACCR | 134 | 101 | The workstream's by the same words. The lab's rule itself is issue 2 |
| Both of the last two | NOA, ACCR | 6 | 0 | The workstream's |
| A figure a year before that is 377 days earlier: inside the checker's window, outside the helper's (355 to 373) | INVCH | 3 | 0 | The workstream's: "as the lab hands it over" |
| A figure a year before of another day than `assets` a year before | INVCH, DGPA, ACCR | 15 | 51 | The workstream's, as issue 4 says |

`WS02-ALL` differs wherever a member does, since every rank of the month moves a little:
its lowest month's rank correlation between the two versions is 0.996 and 0.994.

**No difference is a fault of the workstream's code.** In every one the workstream read
the registry as it is written. The checker's version was the wider or the narrower
reading, and it is left as it was committed.

## Ten values by hand

From the table's rows, chosen by item, tag and period end, with neither version's code
(`by_hand.json`). Dollars in millions.

| Entry | Name, month entered | The sum | By hand | The workstream's |
|---|---|---|---|---|
| WS02-GPA | KO, April 2022 | 23,298 / 94,354 | 0.2469211692 | the same |
| WS02-DGPA | KO, April 2022 | 23,298 / 94,354 - 19,581 / 87,296 | 0.0226153591 | the same |
| WS02-CFOA | AAPL, March 2021. Year ends in September | 88,921 / 354,054 | 0.2511509544 | the same |
| WS02-PACC | MSFT, September 2019. Year ends in June | -(39,240 - 52,185) / 39,240 | 0.3298929664 | the same |
| WS02-INVCH | WMT, May 2018. Year ends in January | -(43,783 - 43,046) / ((204,522 + 198,825) / 2) | -0.0036544216 | the same |
| WS02-INVCH | HWM, June 2020. It was AA until October 2016 and ARNC until March 2020 | -(2,512 - 2,612) / ((18,465 + 18,361) / 2) | 0.0054309455 | the same |
| WS02-CFOA | HWM, June 2020 | 373 / 18,465 | 0.0202003791 | the same |
| WS02-NOA | HD, June 2020. Year ends in January. Two blanks read as zero | -(31,622 + 0 - 3,490 - 8,696 - 0) / 51,515 | -0.3772881685 | the same |
| WS02-ACCR | ORLY, June 2020. Three blanks read as zero | -(552.154 - 230.350 - 298.600 + 0 - 280.874) / 10,585.212 | 0.0243424506 | the same |
| WS02-NOA | EHC, June 2018, S&P 400. It was HLS until December 2017 | -(2,544.4 + 243.8 + 1,197.0 - 86.4 - 0) / 4,703.8 | -0.8288617713 | the same |
| WS02-ALL | HWM, June 2020. Five of the seven | (0.192754 + 0.266551 - 0.452632 - 0.475000 - 0.474359) / 7 | -0.134669486781 | the same |

- HWM's figures a year before were filed while its ticker was ARNC. The year follows
  the company, not the ticker.
- For each blank read as zero it was held that the item has no row of a period in date,
  no mark in the twelve months, and a cash flow for the day. HD files no minority
  interest and no short-term investments; ORLY's last figure for debt due in a year is
  of December 2014.
- For `WS02-ALL` each rank was made by counting the names below HWM: 240th of 346 in
  WS02-NOA, 221st of 288 in WS02-INVCH, 19th of 381 in WS02-PACC, 6th of 201 in
  WS02-ACCR, 11th of 391 in WS02-CFOA. Its two blanks add nothing and the sum is still
  divided by seven.
- **DOW, July 2019, has no value in any entry**, as it should. The ticker had become
  Dow Inc's. It had 50 rows by the scoring day, all balances, and no twelve months of
  its own. The older company's figures were not handed to it.

## The words

| Entry | The list's name and rating | The list's code | Stated by the entry | Not stated |
|---|---|---|---|---|
| WS02-GPA | GP, clear | (revenue - cost of goods) / assets; SIC 6000 to 6999 dropped | Fresher figures | Nothing found |
| WS02-NOA | NOA, clear | (long-term debt + minority + deferred charges + common equity - cash and short-term investments) / assets a year before | Long-term debt only; no deferred charges; fresher figures | Issue 5: the equity, the prior evidence, financial companies |
| WS02-INVCH | ChInv, clear | The year's change in inventory / average assets | Fresher figures | Financial companies |
| WS02-PACC | PctAcc, clear | (income - cash flow) / the size of income; 0.01 at nil | Net income for income before extraordinary items; fresher figures | The code's fall-back; financial companies |
| WS02-ACCR | Accruals, clear | The year's change in current assets, less cash, less current liabilities, plus the debt in them and taxes payable, less depreciation, over average assets | No taxes payable; fresher figures | Financial companies |
| WS02-CFOA | Not on the list | | Tier B | |
| WS02-DGPA | Not on the list | | Tier B | |

- **Accruals**: the list's words leave out depreciation and its code takes it off. The
  entry follows the code, as `RULES.md` asks.
- **The papers** were not opened again. Their formulas are taken as the workstream's
  note and the list's code give them. Hou, Xue and Zhang's figures in the entries were
  not checked against the paper.

## The combination

| Asked | Found |
|---|---|
| Does it hold every entry of the first commit? | Yes. The first commit of the registry file (`8d8262a`) holds the seven and `WS02-ALL`. `combines` names the seven in that order, and `combined.py` hands the lab's function the seven features in the same order. The registry check finds no problem in it |
| Does it count a blank as the middle? | Yes. Ranks run from -0.5 to +0.5, a blank adds nothing, and the sum is divided by seven. HWM above is a case by hand |
| Does it need four of seven? | Yes. No name with three has a value and none with four lacks one: the checker's combination of the workstream's seven gives the same names, 35,096 and 25,945 |
| Does it round before ranking? | Yes, to 12 decimals. No two names of a month are closer than one part in a million million and not equal |
| Fewer than 20 names | Never happens. Every entry has 20 names in all 101 months of both indexes (the workstream's `enough_values_*.json`). In the checker's version the thinnest entry has 176 names in its thinnest month in the S&P 500 and 144 in the S&P 400 (`own_version_*.json`) |

## The process

Checked in git. A subagent read the history first; each claim used here was then checked
against git by the checker.

- **Registered before built: yes.** All ten feature files first appear in `045564b`,
  after the registry's commit `8d8262a`. Git cannot show when a file was typed before it
  was committed.
- **One commit for all eight, unchanged since: yes.** The registry file has one commit.
- **The measuring script came first, and read no return.** `candidate_values.py`
  (`fb2b1c0`) computed the values of 19 ideas before anything was registered, as the
  hand-over's first step asks. Nothing in the workstream's code reads a return or the
  harness. The measuring script reads share splits, for one idea's share count, and the
  stored scores of the site's four factors: neither is a return.
- **No idea that was tried is missing from the list.** The script computes 19 ideas and
  four parts of the site's factor, in both of its versions; all 19 are in
  `CANDIDATES.md` with what was decided. No idea has a second version in any commit, so
  `n_variants_tried: 1` is right.
- **The limits came before the results, and were not changed.** They are in `fb2b1c0`;
  the first result files are in `699f5a7`. The picking code is the same before and after
  the fix between them.
- **The limits left nine, and seven were proposed.** INVGAP and RECGAP passed and were
  left out by choice. The list says so, with reasons, and decision 3 rules on it.
- **No result file was changed after it was added.**
- One wording gap: issue 7.

## What was not checked

- The lab's tables themselves: how each figure is made, and whose filings stand for a
  name. Another session checks them. Both versions here read the same tables, so a
  mistake in a table is in both.
- The papers, and Hou, Xue and Zhang's figures.
- What issue 1 does to a result. No return was read.
- In which years and industries the readings of issue 1 fall.

## The check's own record

- **Five commits before this one**, on the workstream's branch: `044b715` the checker's
  version, its tests and the rule of the comparison; `f07dd72` its values counted, with
  one hash of them all, before the workstream's code was opened; `1431ecd` the
  comparison; `94e119a` what the features read; `89f77b1` the values by hand and the
  zero readings. Each script's rule or list of tags was committed before its first run,
  but for `loose_ends.py`: it holds counts with no rule, and comes with its results in
  the commit that holds this file.
- **The checker's values did not change after the workstream's code was opened**: the
  comparison holds them to the committed hash, in both indexes.
- **Tests**: 48 for the checker's scripts, in `tests/research/ws_02/test_review_*.py`.
  The 25 of the checker's version were written first and seen to fail on an empty stub.
  Those of the later scripts were written beside them, not before.
- **One script was run on three months as a trial** before its full run
  (`what_is_read.py`, after its rules were committed). A trial writes nothing.
- **Four looks were made by hand, outside any script**: which other tags SEC's facts
  hold for the lines read as zero, before the lists of tags were fixed; the rows behind
  six differences (LRCX, LDOS, SYNA, EXEL, VSAT, PRGO); the rows of the names chosen for
  the values by hand; and the three zero readings of January 2016. Every other figure
  in this file is from a result file.
- **The hook** ran every research test at each commit: 3,153, 3,153, 3,165, 3,172 and
  3,175 passed, 3 skipped each time. The first took 424 seconds, four over the line of
  seven minutes for two sessions, with the other session's work running on the PC. The
  others took 378, 341, 264 and 269 seconds.
- **From outside**: five files of Chen and Zimmermann's code and their table, read from
  GitHub. No data was pulled and nothing was pushed.
