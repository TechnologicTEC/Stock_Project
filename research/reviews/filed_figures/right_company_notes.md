# The right company: whose filings each month hands over

Notes on the cases listed by `right_company.py` (rule committed at `a04ac49`, run once, unchanged).
Result: `results/right_company.json`. Every listed row was read. Settled from saved files only: no
call, no price used, no return. "The window" is as-of days to 30 April 2024: 50,953 member months of
66,547 in the S&P 500 and 40,400 of 52,800 in the S&P 400.

Two things here go beyond the committed rule and were made after the lists were read. They are
marked **(after)**: what the lab's own helper hands on the days of the cases, and a search for a
company number whose later reports restate its earlier total assets by 25% or more.

## Bottom line

- Nearly every month hands over the right company. The faults found touch 15 S&P 500 and 3 S&P 400
  member months (12 and 3 in the window).
- **Six names are handed the wrong company number for some months: JCI, CB and KNX (another company,
  with real figures), ARRS, SKYD and AVGO (a later company, too early).**
- **A second fault is larger.** Where a company was taken over in its accounts by the other side of
  a merger but kept its number, `before` (the year-before figure) is the old business and `value` the
  new one. Found for 5 names, 9 and 48 member months, all in the window.
- Cause of the first: the lab looked for a wrong number only where the number had no report yet. A
  number that already reported for another company was never questioned.

## What is right

- **Structure.** 1,422 keys; 32 change company number; none has two sets on one day. The 4 tickers that
  came back with another company (AA, DD, Q, SNDK) hand each company's filings in its own months.
- **SEC's dated ticker lists, from January 2021.** 62,687 of 64,131 months agree on the key's own
  ticker and 552 more on another ticker the key has had. The other 892 were read: 3 are the SKYD fault;
  the rest are a ticker that changed later (COR was ABC, DOC was PEAK, BNY was BK), a list not yet
  updated, or a month between a merger and the first report (below).
- **Today's numbers.** All 503 S&P 500 names, and the 119 S&P 400 names whose page gives a number, agree.
- **Press releases, December 2015 to August 2021.** Of 836 names that could be compared, 812 agree on
  the day, 16 by another name of the company (CB and JCI, faults below, are among those), 8 differ. The 8:
  AVGO (a fault below), two names the script cut short, one spelling, three tickers another company had
  then (COR, WTW, CADE), and one ticker alias (CHFC set beside the old TCF).
- **ADT** is the old ADT Corp in its five months (to April 2016) and is not a member after.
- **Reused tickers with an `@` key** (HR, COHR, CZR, COR, DOC, VAL) hand the earlier company.
- **The 14 joined sets** (8 in each index, two in both) read nothing the earlier company filed after its
  last day. The earlier company's figures stand until the new one reports, which is right where the
  change was ruled carried on: 11 and 11 such months.
- **Old reports.** 13 and 30 months hand a newest report over 200 days old. All are companies that filed
  late (SCOR, HAIN, OA, FLR, AKRX, SMCI, TRMB, KHC, GEN, XRAY, BAX). The helper's 200 days blanks them.
- **The 35 names listed and not searched.** None is handed another company's figures: before the first
  report there is nothing to hand. AA, ASH and DD have been settled since. JHG, EVHC, EVRG, DWDP and ALTM came
  out of mergers and are blank for 1 to 3 months (fault 5). The other 27 look like spin-offs or new
  listings with no report yet; that was taken from their filing lists, not from a filing that says so.

## Faults

### 1. Another company's filings, with real figures (kind a). 10 and 2 member months, all in the window

| Key | As-of days | Months | Handed | Should be |
|---|---|---|---|---|
| JCI, S&P 500 | 2015-12-31 to 2016-08-31 | 9 | `0000833444`, then Tyco International | Johnson Controls Inc, `0000053669` |
| CB, S&P 500 | 2015-12-31 | 1 | `0000896159`, then ACE Ltd | The Chubb Corp, `0000020171` |
| KNX, S&P 400 | 2017-07-31, 2017-08-31 | 2 | `0001492691`, then Swift Transportation | Knight Transportation, `0000929452` |

**JCI.** SEC's record of `0000833444` gives the former name TYCO INTERNATIONAL plc to 2016-09-07. The key
TYC is handed the same number in the same nine months, so two members have identical figures. The lab has
already ruled the point: `phase-1/split_list_rulings.csv`, line 69, from the 8-K of 2016-09-06
(0001104659-16-143068): "The member was Johnson Controls, Inc.". That was used for a split and not for the
company number. Handed on 2015-12-31: assets 12,321 million (Tyco's 10-K of 2015-11-13). The later
company's own 10-K gives Johnson Controls' assets at 2015-09-30 as 29,622 million (0000833444-16-000216).
**It reaches past these tables**: the universe table has `0000833444` for JCI too, so JCI's market cap in
these months is Tyco's share count (424.6 million on 2016-01-29) at JCI's price, and its SIC code Tyco's.

**CB.** S&P's release of 2016-01-13: Extra Space Storage replaces "The Chubb Corp. (NYSE: CB)"; "ACE Ltd.
(NYSE: ACE) is acquiring Chubb"; after it ACE takes the name and the ticker. SEC's former name for
`0000896159` is ACE LTD to 2016-01-15. On 2015-12-31 ACE is a member under its own key, with no row.

**KNX.** S&P's release of 2017-07-06 adds "Knight Transportation Inc. (NYSE:KNX)". SEC's former name for
`0001492691` is SWIFT TRANSPORTATION CO to 2017-08-30, and its 10-Q of 2017-07-24 is Swift's. Assets
handed: 2,591 million. Knight's at 2016-12-31 were 1,078.5 million (0001492691-17-000056).
The merger closed after both days: the 8-K that reports it (item 2.01, 0001144204-17-047372) was filed on
2017-09-11 for an event of 2017-09-07.

The three right numbers are in SEC's saved list of names. **No facts file or filing list is on disk for
any of them**, so the right figures cannot be given without a call; until then the right answer is a blank.
All three figures handed were public. They were not that company's.

### 2. A later company, before the name was that company (kind b). 5 and 1 member months, 2 and 1 in the window

| Key | As-of days | Months | Handed | Should be |
|---|---|---|---|---|
| SKYD, S&P 500 | 2025-05-30 to 2025-07-31 | 3 | `0002041610`, New Pluto Global | Paramount Global, `0000813828` |
| AVGO, S&P 500 | 2015-12-31, 2016-01-29 | 2 | `0001649338`, Broadcom Ltd | Avago Technologies Ltd, `0001441634` |
| ARRS, S&P 400 | 2015-12-31 | 1 | `0001645494`, ARRIS International | ARRIS Group, `0001141107` |

**SKYD.** The new company's successor notice is 2025-08-07 and its name until 2025-08-01 was New Pluto
Global. It filed a 10-Q on 2025-05-14 while still a shell, and the lab's change day is the day before a
number's first report. Handed: assets 0 and equity 0, where Paramount Global's 10-Q of 2025-05-08 was
public. The figures were public. **The choice of company knows the merger 1 to 3 months early.** This is
the one place where the table's own content tells of a later event. It is outside the window.

**ARRS.** Successor notice 2016-01-04. Handed: the shell's assets of 13.2 million. ARRIS Group's 10-Q of
2015-11-06 was public; its filing list is on disk and its facts are not.

**AVGO.** Successor notice 2016-02-02; S&P's release of 2016-01-22 still says Avago Technologies. Nothing
is handed (first report 2016-03-10), so the harm is a blank. `0001441634` is not on disk.

### 3. The year before is another company's (after). 9 and 48 member months, all in the window

The number is right and the figures are as first filed. But the merger was accounted for as the OTHER side
buying this one, so later reports carry the other side's history. The lab keeps the first filed value of
a period, so `before` is the old registrant's.

| Key | As-of days with assets on two businesses | Months | First filed | The later report's own figure for that date |
|---|---|---|---|---|
| JCI, S&P 500 | 2017-02-28 to 2017-10-31 | 9 | Tyco, 12,321 (Sep 2015) | 29,622 |
| KNX, S&P 400 | 2017-11-30 to 2018-10-31 | 12 | Swift, 2,745.7 (Dec 2016) | 1,078.5 |
| CHFC, S&P 400 | 2019-11-29 to 2020-10-30 | 12 | Chemical Financial, 21,498 (Dec 2018) | 23,700 |
| HR, S&P 400 | 2022-08-31 to 2023-07-31 | 12 | Healthcare Trust of America, 6,890 (Dec 2021) | 4,259 |
| COLB, S&P 400 | 2023-05-31 to 2024-04-30 | 12 | the old Columbia, 20,266 (Dec 2022) | 31,849 |

Millions of dollars. Proof for CHFC: the 23,699.612 in its 10-Q of 2019-11-12 is the exact figure the old
TCF (`0000814184`) filed on 2019-02-26.

What a feature is handed: KNX on 2017-11-30, assets 7,548, a year before 2,754. JCI on 2017-02-28, equity
19,577, a year before 4,009, though the same month's net income a year before (1,851) is Johnson Controls'.
**So two items of one month can be two companies.** JCI on 2016-11-30 also pairs new assets (63,253) with
Tyco's revenue (9,661). Rule 10 (two bases) looks at flows only and never at a balance.

The search compared total assets only, at 25%, and CHFC was below that and found by hand. **The list of
names is a floor.** SKYD (CBS and Viacom, 2020-02-28 to 2021-01-29, 12 months) is a milder form: the year
before is CBS alone, 21,859, and the later report joins the two, 44,497.

### 4. The old company's figures between the change and the new company's first report (stale). 8 and 9 member months, 7 and 6 in the window

The change of company was NOT ruled carried on, and the earlier company stands until the later one reports.

- S&P 500: AVGO 2 (Apr, May 2018), CI 2 (Dec 2018, Jan 2019), DIS 2 (Mar, Apr 2019), DOW 1 (Apr 2019),
  BLK 1 (Oct 2024).
- S&P 400: DINO 2 (Mar, Apr 2022), RCM 2 (Jun, Jul 2022), TKO 2 (Sep, Oct 2023), VNOM 3 (Aug to Oct 2025).

Late, never early, and mostly the only accounts public. CI and TKO matter most: the shares are those of a
much larger group than the figures. The design does not say so: it says a later company is never handed an
earlier one's figures. DOW's day rests on the new company's 8-K of 2019-04-02 (change of control, item 5.01).
The same happens under one number, between a merger and the first joint report: JCI 2, KNX 2, CHFC 3, HR 1, COLB 2.

### 5. Blank, or a shell's figures, where an earlier company had real ones

- **A shell's figures** after the merger. This is the known limit on new holding companies. It is wider than
  the report's wording suggests **(after)**:
  FTI 2017-01-31 to 04-28 (assets 74,100 dollars) and **revenue of 0 until 2018-01-31** beside assets of 29.5 billion;
  LIN 2018-11-30 to 2019-02-28 (assets 9 million, equity below zero) and again as the year before from 2019-11-29;
  SW 2024-07-31 to 10-31; SKYD 2025-08-29 to 10-31, then 0 as the year before from 2026-02-27; ARRS 2016-01-29.
  That is 15 and 1 months of current figures, 8 and 1 in the window. Report 02b says 9 in each index, on a
  different count (jumps of a hundred times), which was not made again here.
- **LIN is ruled carried on, yet Praxair's 10-Q of 2018-11-09 for September 2018 is not read**: it came after
  the change day, 2018-10-30. The shell's figures for the same date are handed in its place.
- **VTRS**, 2020-11-30 to 2021-02-26 (4): the Upjohn business alone, assets 11,413 and equity -201, while the
  shares are the joined company's. Mylan's assets were 30,155. The year before is Upjohn's until 2022.
- **Blank with an earlier filer under another number**: STE 2 (STERIS Corp, `0000815065`, 10-Q of 2015-10-30),
  JHG 3 (Janus Capital, not carried on), EVHC 3, EVRG 2, DWDP 2.
- **Blank always**: four banks have no facts file, because they file with their bank regulator: CADE (BancorpSouth),
  OZK, SBNY, FRC. 67 months in the S&P 500 and 326 in the S&P 400, of the 91 and 354 with no report.

## The 77 member months with no row

DISCK, 76 (2015-12-31 to 2022-03-31), and ACE, 1 (2015-12-31). DISCK is Discovery's second share class. The
other second classes (GOOG, NWS, FOX, UA, TFCF) have rows with their company's number, so this one is not
treated like them. Its filings are `0001437107`, already handed for DISCA. ACE's are `0000896159`, handed that day to CB.
The S&P 400 has no such month.

## Counts

| Kind | S&P 500, all | in the window | S&P 400, all | in the window |
|---|---|---|---|---|
| 1. another company | 10 (0.015%) | 10 (0.020%) | 2 (0.004%) | 2 (0.005%) |
| 2. later company, early | 5 (0.008%) | 2 (0.004%) | 1 (0.002%) | 1 (0.002%) |
| 3. year before of another business (a floor) | 9 (0.014%) | 9 (0.018%) | 48 (0.091%) | 48 (0.119%) |
| 4. stale in between, not carried on | 8 (0.012%) | 7 (0.014%) | 9 (0.017%) | 6 (0.015%) |

## What in the lab's lists and code let these through

- `company_numbers.py:246` hands today's number wherever no earlier row covers the month, and nothing says so.
- `phase-1/earlier_numbers.py` looks for an earlier company only where the number has NO report yet. JCI, CB and KNX
  had reports, another company's, so they were never looked at.
- `phase-1/logged_names_against_the_labs_company.py` passes a key if the log's name shares a word with ANY name the
  number ever had. Today's name passed all three. A name held to SEC's name ON THE DAY finds them.
- A change day is the day before the later number's first report. A shell can report before the merger (SKYD), so
  the first report is not the day the name became that company.
- Nothing checks for one number under two member keys that are not share classes. Such a check finds JCI and TYC.

## What would resolve it

1. Rows for JCI, CB, KNX, ARRS, AVGO and SKYD in the lists of earlier companies, each with its filing. The first
   three and AVGO need their facts fetched, which is a source call to be approved.
2. A check that fails when SEC's name on the as-of day shares nothing with the log's name, unless ruled.
3. For fault 3: a ruled list of such mergers with the first joint report's day, and `before` blank across it. Until
   then it is a known limit that the skill should state, above all for growth and change signals.

## Not settled from disk

- AVGO on 2016-01-29: the successor notice was filed on 2016-02-02 for an event that starts on 2016-01-29, the as-of
  day itself. Nothing was handed either way.
- ALTM, 2024-01-31 (1 month, blank): a merger (notice of 2024-01-04) whose earlier filer was not identified on disk.
- The right figures for JCI, CB, KNX and AVGO: no file is held.
- Whether more names belong under fault 3: only assets were searched, and only for a company's first number.
- Whether SKYD's 2020 history counts as a fault or as the rule "as first filed" working as meant. A project decision.

## What the screen cannot see

- Before 2021 there is no dated ticker list. A name wrong only in the middle of a stay, with right names at both ends
  and no gap in its reports, would pass.
- A change between two companies of nearly one name shows only by its days.
- The change logs are edited by volunteers; a stay the log dates wrongly was not tested here.
- For 987 of 1,435 numbers the filing lists on disk are not whole. The facts files fill in the reports, not the notices.
- "Agrees by part of the name" was read as a list (196 rows), not proved row by row from filings.
