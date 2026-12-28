# How the events the lab's returns miss are looked for

Written on 26 Dec 2026 and committed before any result of part A (`research/reports/02d-returns.md`). Part A measures. It changes no price, no list and no table, runs no entry,
no gate and no baseline, and makes no call to Alpaca. What was looked at before this was written: report 02c, its result files (the 43 days, the three pairs of keys), the lab's
ruling tables, the NAMES of the tags in SEC's facts on disk with how many companies use each, and the first row of each of Alpaca's typed lists. No value, filing or index was read.

## Words

- **An event**: on one day a holder of the company's shares was handed shares or property worth something, or the shares were split or put together, so the close as traded moves for a
  reason that is no gain and no loss. An ordinary or a special dividend in cash is not looked for here (Phase 1 did that).
- **What the lab carries on a day**: the lab's fully adjusted closes, as `prices.stretches_for` hands them over with every ruling in them, against the closes as traded:
  (close as traded / adjusted close) the traded day before, over the same on the day. 1 is nothing. This is a level on two days and not a return.
- **What is left on a day**: what is carried, with the splits of the split-adjusted file, the rulings' splits and the cash dividends on Alpaca's lists taken out.
- **The size of an event**: what was handed out for one share, over the close as traded the day before. From the terms in a filing and a close on disk where both are there. Else from the
  price: the day's move of the close as traded, splits out, against the middle move (median) of every key that day. The second is marked "from the step": it holds the day's own news too.
- **Three classes.** *Confirmed*: a filing on disk says what was handed out, and the sentence is cited. *Likely*: no such sentence on disk, and at least two of these agree: the
  spin-off tag; a completed deal (item 2.01) that day; a Form 10-12B tied to this parent; Alpaca's typed list; a fall on the day of 1% or more against the middle move. *Not an event*: a
  filing, or what the closes and the lists show, says otherwise. Anything else is *cannot be said*, and is listed as that.
- **General knowledge is marked as such.** It may tie a new company to a parent so that the pair can be looked at. It confirms nothing and counts as none of the signs above.

## 1. The known days

The 8-K of each candidate, DuPont's filings that DD's two rulings cite, and Enovis's on disk. For each: what was handed out or split, the rate, the record day, the first day the shares
traded without it, the new symbol, whether it merged into another company the same day. One sentence is copied for each fact, and a script holds each copy to the saved filing, word for word
once the page's marks are taken out. The first day without it: the day the filing gives; else the first traded day after the distribution's hour, when that is after the close or before
the open. Then what the lab carries that day.

## 2. Other keys of one company

- Two keys are one company's if any of these says so: one SEC company number in the universe tables' member months; 20 shared days at the same close as traded; a row of
  `price_pieces.csv`; a common number in `predecessors.csv`.
- Every row of every table that changes or cuts a price is held to every other key of that company: the fixes of the split lists, the spin-offs in no list, the dividends listed twice, of
  another company and at the filed amount, and the months with no return.
- For each: the other key has bars of its own on both sides of the day or it has not; it has the same ruling or not; and what each key carries that day. More than 0.5% apart is listed.
- EHC and HLS, CHRD and OAS: every day on which the two carry a different amount is read against the dividend lists and the filings on disk.

## 3. The wider search, three ways

The names: every key with a member month, under the company number it had. The days: 4 Jan 2016 to 30 Nov 2026, from five years before its first member month to 366 days after its last,
the longest a hold or a feature can reach.

- **Way A, the tag.** `StockholdersEquityNoteSpinoffTransaction` is the only tag in the facts on disk whose name has "spin" in it. Each value that is not zero gives an episode: its
  period, kept where that is 370 days or less; of several that hold each other, the shortest; the first filing of it. The value is a book value and not a market value, so no size is read from it.
  An episode is set aside, and counted, where the value is under 0.1% of the company's market cap (the last one in the table before the period's end).
- **Way B, item 2.01** on the filing lists on disk (8-K, 8-K12B, 8-K12G3; no amendment). For each report the traded days from the report's day to seven days after, the first three. The
  sign is a fall of the close as traded, splits and listed cash dividends out, against the middle move: 10% or more, 5% or more, and 1% or more, each counted. **Most of these reports are
  purchases and sales, and a fall of 1% on one of three days is common, so below 10% this way alone names nothing**: a report is a candidate there only beside way A, way C or the typed list.
  How many are left that no other way speaks for is given, with the calls it would take to read them.
- **Way C, Form 10-12B** in SEC's indexes, 2014 to today: every company that filed one, its first and last, and the exchange's certificate for it (forms that begin CERT), whose day is close
  to its listing. Tied to a parent among the lab's names by, in this order: the company number or name in the lab's tables of terms; Alpaca's typed list, by the symbol in SEC's ticker
  files; the parent's own number at the front of the filing's accession; a filing on disk that names the new company beside the parent; general knowledge, marked. A new company with no parent
  among the lab's names is counted and named in the file.
- **Alpaca's typed list of spin-offs** is a fourth source and is held to the series too, counted apart. It rules nothing.
- **What each way finds that the others miss**: the events found, by the ways that see each.
- **How many each way would find**: the events the lab already carries. They are the spin-offs in `split_list_fixes.csv` and `spin_offs_in_no_list.csv`, one for each company and day.
  Way A finds one if an episode holds the day (seven days' leave each side). Way B if a report's day is within seven days before to three after, and then by the size of the fall as traded.
  Way C if the new company's Form 10-12B was filed in the 730 days before. The share missed by all three is what this search should be expected to miss, with one caution: these events were
  found by Phase 1 from the price files, so they are the ones Alpaca knew of.
- **1% of the price**: by the size above. A candidate whose size cannot be told apart from the day's noise is listed with that said.

## 4. The opposite

For every key and every traded day of its own, all years: what is left on the day. More than 1% either way is listed. Then:
- **No event**: the day has no ruling, no split and no row on any list.
- **Twice**: a ruled event whose day holds more than 1% beyond its ruling's own factor; two days within ten traded days of each other that both hold something for one event; a cash dividend of
  5% or more of the price on a list within ten traded days of a ruled event.
- **It did not happen**: any one adjustment of 3% or more, a split and a cash dividend included, where the close as traded did not fall (or rise) with it: the day's move against the middle one is
  nearer to none than to the adjustment, on a ratio scale. Under 3% the day's noise hides it, and that is a limit.
Each listed day is read, as far as the files allow.

## 5. The 43 days

Each day of part 7 of `market_caps_returns_more.json`, one by one: what the report's items are, what filings of those days are on disk, what the closes and volumes show, what the lists hold. The
verdict: an event, a real move, or cannot be said. Where a real move's cause is known from general knowledge alone, that is said beside it.

## 6. The list of every event

One row for each key and day: the class, the evidence, the size and where it is from, what the lab carries. Then what it touches, in both indexes:
- **Member holds**: the key a member in the month, the entry before the day and the exit on or after it, at 21, 63, 126 and 252 trading days. Entries to May 2024, and from June 2024 on apart.
  Holds are counted. **No return is read**, so the lockbox is not touched.
- **Features that look back over it**: each feature that reads a price, with its own window from its code, and the member months to May 2024 whose window holds the day.
- **What it needs**: the rate, the new company's symbol, and whether its close is on disk. If not, one Alpaca call for each answer the pull's rule asks for, counted.

An event in cash or worth under 1% is not on the list. One that touches no member hold and no feature's window is kept on it, marked.

## 7. PG&E and Permian

The sentences on the covers and in the notes that say which shares the covers count, held to the saved filings as in step 1. Ruling P is then applied month by month. Ruling J's PG&E line
asks that a filing says what the extra shares are: the sentence, and which of its 50 months the two reports speak for.

## If a rule here turns out wrong

It is not changed to make something pass. The fault is written down, in the report, with what was done instead.
