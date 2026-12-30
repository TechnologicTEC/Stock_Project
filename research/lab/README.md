# The Factor Lab

Started 5 Dec 2026, part-way through Phase 1, and brought up to date on 14
Dec 2026 (the owner's ruling 6.15 on report 01a; until then this paragraph said
the page "will be completed at the end of Phase 1"). What Phase 1 built is in
its report, `research/reports/01-factor-lab.md`; `research/HANDOFF.md` says
where things stand. This page is what a workstream needs to know before it
uses the lab. A workstream evaluates a feature only through the harness, with
the `evaluate-factor` skill.

Why it is built the way it is: `ADR-001-factor-lab.md`.

## Rules that are in the code, not only on paper

- **Every script starts on the scratch database** (`research.lab0.guard`).
- **The lockbox, June 2024 on, stays locked until a new ruling opens it**
  (ruling L11, 31 Dec 2026): no new feature gets a return entered in a month
  from June 2024 on (`locks.py`, `returns.py`). The lock on
  returns dated before 1 September 2021 lifted on 10 Dec 2026, when the
  one-time 2016-2021 test got its recorded result. The code still reads that
  result, and would lock again if it could not.
- **A result file is never written over** (`results.write_new`). To run a
  script again, rename its earlier result first.
- **A company is never guessed.** Which company a name was in a month comes
  from lists with their evidence (`company_numbers.number_for`).
- **A dry run cannot reach the network** (`pull.no_network`).

## What is here

| Module | What it does |
|---|---|
| `paths.py` | One setting for where the data is (`RESEARCH_DATA_ROOT`) |
| `calendar.py` | The shared month-end calendar, the three splits, the boundary rule |
| `locks.py` | The lockbox refusal, and the pre-September-2021 lock (lifted since 10 Dec 2026) |
| `membership.py` | Who was in each index each month, back to January 2016 |
| `company_numbers.py` | A name's SEC company number, and which company it was in a given month |
| `sectors.py` | SEC industry code to sector: the lab's one sector source |
| `profiles.py` | The sector the existing score reads: a name's own profile, or the lab's rule where it has none |
| `stock_lists.py` | The lab's own copy of the S&P 500 and 400 lists (`stock_lists_17_nov_2026/`), held to its hashes; `profiles.py`'s rule counts its names. The site's lists follow the index, and a scan refuses any code here that reads them |
| `series.py`, `prices.py` | One price series a name, built from its pieces, rulings and the gap rule |
| `split_lists.py`, and `prices.share_splits`, `prices.price_changes` | The rulings on the split lists (the owner, 7 Dec 2026): what scales a share count, and what is done to a name's adjusted closes. Two doors, one table (`split_list_fixes.csv`) |
| `returns.py` | The one door for forward returns |
| `dividends.py` | Are the dividends in a company's filings in its price series? A check, not a fix |
| `share_counts.py` | The share counts in a company's filings, as they stood on a day |
| `share_count_candidates.py` | When a new level of share count is accepted: rule C, the one in use, with the two rules it was measured against |
| `share_classes.py` | The share count of a name with more than one class of share |
| `xbrl_instance.py` | Reads one filing's own data file (class counts; a company's own fact) |
| `market_cap.py` | The market cap, version 1 (`v1_on_day`); the rule before it and Phase 0's fixed correction beside it |
| `universe.py` | The universe table's rows |
| `results.py` | The one door a result file is written through |
| `pull.py`, `env_keys.py` | How a data pull starts, and the only lines it may read from `.env` |
| `engine_pin.py` | The engine version the lab is pinned to, stamped into every result |
| `harness.py` | The harness: `evaluate(feature, config)` puts one feature through every metric of `PROGRAM.md` Section 6.2 and gives one report; `write` saves it as JSON and Markdown, never over an earlier one |
| `registry.py` | The registry check: each registry file's shape, the noise seed's rules, and the program's count of tests |
| `run_settings.py` | A run's settings for either index: its months, members, loader, sectors and market caps |
| `feature_tables.py` | The two tables the lab gives a feature ready made, each held to its hash: SIC codes, and SPY's closes |
| `controls.py` | The four controls a feature's incremental IC is measured beyond, read from the control table held to its hash (made again on 28 Dec 2026, after the returns were put right; the one of 12 Dec is kept as `control_table_run1`) |
| `ruled_counts.py` | The share counts ruled for 81 named member months, each held to the report it stands in |
| `stats.py` | The statistics of Section 6.2 |
| `placebo.py` | The noise bar: the \|t\| that a share of noise features are beyond, on the same names, months and returns |
| `spy.py` | SPY's total-return closes, for the figure "over SPY" |
| `french.py` | The known factors, from the Kenneth French Data Library's files |
| `features/` | The feature interface (`interface.py`) and the existing score's own features (`existing.py`) |

*The nine rows above were added on 14 Dec 2026 (the owner's ruling 6.15 on report
01a): the table had stopped before the harness was built.*

## The universe table

`research/data/panels/phase1/universe_sp500.parquet` and
`universe_sp400.parquet`, built by
`research/workstreams/phase-1/build_universe.py` from `universe.py`'s rules
on 28 Dec 2026 (the SEVENTH build, in use since that day; the first six are kept
beside it as `_build1` to `_build6` and must not be used). One
row for each index member each month from January 2016: 66,547 and 52,800
rows, rows in equal to rows out. Beside the sixth, of 25 Dec, it has 115
changed rows, all in the market cap's columns: 81 by a ruled count (15 of
them now blank) and 34 by a stock dividend or reverse split put right with
the returns (`phase_2/results/market_caps_seventh_changes.json`, report 02d,
Part D). A table made again passes the four checks of
`phase_2/market_caps_checks.py` before it is used.

| Column | What it is |
|---|---|
| `cik` | The company the name was that month |
| `sector`, `sic`, `industry` | From the company's SEC industry code |
| `close`, `price_day`, `price_stale` | The close as traded on the name's newest own bar; stale after the leaderboard's 14 days |
| `adv_dollar`, `adv_days` | Average daily dollar volume over the last 21 traded bars |
| `market_cap` | The lab's market cap, **version 1**, below |
| `market_cap_unchecked` | The same figure before the plausibility check |
| `shares` | The share count used, scaled for any split since it was made |
| `share_count_source` | Where the count came from |
| `share_count_how` | The newest count; or the last accepted one while the newest is pending; or a class ruling |
| `share_count_on`, `share_count_age_days` | The day the count describes, and how many days before the as-of day that is |
| `no_market_cap_why` | The reason, where there is no market cap |

The month of January 2016 has no price for any name: it is dated 31 December
2015 and the first bar is 4 January 2016. Six second share classes are never
priced (GOOG, NWS, FOX, DISCK, UA, TFCF).

## Market cap, version 1 (the owner, 5 Dec 2026)

Market cap is a share count, scaled for any split since it was made, times
the close as traded. Version 1 is how the count is chosen. Each part was
measured before it was adopted; the measurements are in
`research/workstreams/phase-1/results/` and `research/CHANGELOG.md`.

1. **The ordinary count.** The newer of two counts from the company's
   filings: the one on a report's cover page and the one on its balance
   sheet (the tag the website's engine reads). No more than 200 days old. A
   count of zero is no count.
2. **A new level has to be accepted (rule C).** A count more than 2 times,
   or less than half of, the last accepted count is pending. Until it is
   accepted the last accepted count is used, while that is no more than 200
   days old. It is accepted the day it is filed if a known split explains
   it, if the other source agrees on that day, or if the last accepted count
   was a shell company's (under 100,000 shares). Otherwise it is accepted
   when the next filing repeats it, unless the other source contradicts it.
   A company's counts are walked by the day each was filed, one SEC company
   number at a time, so nothing from after the day is used.
3. **Names with more than one class of share.** SEC's facts files hold no
   cover count for most of them. By his ruling:
   - 73 names use the **quarter's average count**, up to 280 days old, and
     never an ordinary count. An average is not a count on a day.
   - **Berkshire Hathaway** uses the cover counts read from each of its
     reports: class A x 1,500 + class B, for the class B price.
   - **Visa** uses its own as-converted total, read from each report.
   - **Carnival** uses the average until 7 May 2026, when its two companies
     became one, and the ordinary count from that day.
   - 16 names get no market cap (`share_class_rulings.csv`).
   - 15 more rows of that file say "not a class matter: not settled". Those
     names get the ordinary count.
4. **The plausibility check.** A market cap under $0.2 billion or over $20
   trillion is no market cap that month. The unchecked figure stays in
   `market_cap_unchecked` and the row says why. (The upper line was $6
   trillion on 5 Dec and is $20 trillion since 7 Dec 2026, the owner's ruling:
   measured first, it flags exactly the same 53 name-months,
   `results/plausibility_upper_line.json`. The tables built on 5 Dec keep
   the old wording of the reason on those rows; no value differs.)

5. **The rulings of 25 Dec 2026** (the owner, on the review of the market
   caps). No market cap while a newer count waits to be accepted, nor on a
   count from before a deal completed within 24 months of an S-4 (`deals.py`).
   An amendment's value replaces the first from the day it is filed.
   Transition reports (10-KT, 10-QT) are read, for share counts only. A count
   dated after its own filing day is not read.
6. **The counts ruled for named months** (rulings J, O and L2, 26 and 28 Dec
   2026; `ruled_counts.py`, `phase_2/market_cap_count_rulings.csv`). In 66
   member months of CPAY, GXO, JBHT, PCG, GNW and DLTR the cover counts shares
   that are not outstanding, or is out of line, and the same report's balance
   sheet count is used. In 15 of RGA, PR and AA no right count was known on the
   day, so there is no market cap. Each count is held to the report it stands in.

There is no general fallback to the average: it was within 2% of a real
count on 87.51% of name-dates, against the 90% the owner asked for.

### How much it covers

Every figure here is the table's in use
(`phase_2/results/market_caps_table_facts.json`, 28 Dec 2026). Of the 117,901
name-months that have a price, **3,441 have no market cap: 2.9%** (S&P 500
2.6%, S&P 400 3.4%). 359 names have at least one such month. The fifth build
had 2,712: the rulings of 25 Dec 2026 took 720 away and gave 6, and those on
named months took 15 more.

| Why | Name-months |
|---|---|
| More than one class of share and no ruling gives a count (the 16 names) | 1,060 |
| A deal was completed since the count, within 24 months of an S-4 | 634 |
| The newest count is over 200 days old | 460 |
| No SEC company number, or no facts file | 390 |
| No count filed by the day under either source | 353 |
| More than one class: the ruling gives no count in age that day | 334 |
| A newer count waits for the next filing to repeat it | 80 |
| The newest count is pending and the last accepted one is over 200 days old | 57 |
| Outside $0.2 billion to $20 trillion | 56 |
| The count is ruled wrong for the month, and no right one was known on the day | 15 |
| The price is over 14 days old | 2 |

By sector, of the name-months with a price:

| Sector | No market cap | Of | Share |
|---|---|---|---|
| Telecom / Media | 487 | 3,052 | 16.0% |
| Retail / Consumer | 763 | 18,852 | 4.0% |
| Energy | 216 | 5,636 | 3.8% |
| Banks / Financials | 521 | 16,089 | 3.2% |
| Industrials / Materials | 512 | 26,115 | 2.0% |
| Real Estate / REITs | 163 | 8,561 | 1.9% |
| Technology / Software | 231 | 15,256 | 1.5% |
| General | 75 | 5,568 | 1.3% |
| Utilities | 60 | 6,093 | 1.0% |
| Healthcare Services | 70 | 7,092 | 1.0% |
| Biotech / Pharma | 39 | 5,266 | 0.7% |
| Sector not known | 304 | 321 | 94.7% |

29 names with two years or more in the table have no market cap in any month.
Among them: Tyson, Constellation Brands, Stifel, Dish, Discovery, Dillard's,
Erie, Greif, Coca-Cola Consolidated, Warner Music, TKO.

Where each count in use came from: the cover page on 107,866 name-months, the
engine's tag on 689 (66 of them ruled), the quarter's average on 5,645, Berkshire's reports on
131, Visa's on 129. None rests on a last accepted count any more.

### Limits of version 1. Read these before using it

- **It is not what the 2016-2021 test uses.** That test is registered on
  Phase 0's market cap, with the fixed split scaling.
- **Two repeated errors get through rule C, and the plausibility check then
  takes them out.** Hexcel's cover gives a count a million times too large
  on two filings of 2024; there is no second source to contradict the
  repeat, so rule C accepts it. Its four name-months (November 2024 to
  February 2025) come to about 5,000 trillion dollars and get no market cap.
  The old Dow Chemical, as a subsidiary, filed 100 shares; that one
  name-month is also taken out. **Rule C protects against a repeated error
  only where the second source exists. Without the plausibility check both
  of these would be in the table.**
- **A count wrong by less than 2 times passes everything.** Rule C looks for
  jumps beyond 2 times, and the plausibility range is wide.
- **The upper line has no notion of the year.** It is $20 trillion since 7
  Dec 2026; at $6 trillion it sat 8% above the largest real market cap in
  the table (Nvidia, 5.50 trillion dollars, October 2026). The wrong counts
  it is there for are far above either line (Hexcel, about 4,750 trillion).
  A wrong count that lands between a company's real size and 20 trillion
  passes it.
- **The $0.2 billion line takes out a real company in trouble.** Measured:
  one name-month in eleven years (SunEdison, April 2016, 171 million
  dollars). The smallest market cap left in the table is 218 million. A
  member that falls under the line is not a random company.
- **What is known and left as it is.** Caesars' count of 30 Oct 2020 is from
  before a sale of shares (one month, 23% too small). Garmin's cover gives the
  shares issued, 4% to 10% too many, to January 2020. GameStop's (Sep to Nov
  2026) and Repligen's (Oct and Nov 2026) are 12% and 13% over their balance
  sheets, and nothing on disk says which is right. PG&E's of July to September 2023 is
  1.4% under the cover less its own shares. (Reports 02c and 02d.)
- **A cover page can count other shares than the report's own balance sheet.**
  Measured on 26 Dec 2026: of 108,651 member months on a cover count 69,812
  can be compared, and 1,251 differ by over 10%. The cover looks right in
  1,153 of them (`phase_2/market_caps_cover_list.csv`; report 02c). A
  difference under 10% is a known limit, and so is a cover with no balance
  sheet count to set beside it (38,839).
- **A deal with no S-4 leaves the old count in use** until the next one is
  filed (as Alcoa's was in 2024, now ruled blank), and so does an S-4 the lab's lists do not hold under
  that company number (Pinnacle, January and February 2026).
- **A split's factor is not exact** (issue 9 of the review): it is the middle
  of a ratio of prices kept to the cent, 3.000512 for a three-for-one. It
  moved 71 member months by at most 0.017%.
- **A count filed on the as-of day itself is used, whatever the hour** (issue
  10). 1,210 member months rested on one accepted at or after 4pm New York.
- **A cover count can be copied from a year before** (issue 11): Cardinal
  Health's for 31 Oct 2017 is that of 27 Oct 2016, 1% to 2% high for the
  quarter. One source cannot show it, and it was not searched for. (The
  figures of issues 9 to 11 are the review's, on the fifth build.)
- **A real change waits one filing where there is no second source to agree
  with it.** Until then there is no market cap (80 name-months, and 57 more
  where the last accepted count is too old as well).
  Garmin has none in 16 months of 2016 to 2019: its covers of a
  thousand times too many shares wait, or the last accepted count grows too old.
- **The price files' split lists hold events that are not splits of the
  company's shares, and lack a real split now and then. COUNTED, READ IN THE
  FILINGS, RULED AND FIXED on 7 Dec 2026** (`registry/phase-1.yaml`, `P1-C2`;
  `split_list_rulings.csv`, `unchecked_jump_rulings.csv`;
  `split_list_fixes.csv`, 48 rows). A price file carries a factor on the day
  of a spin-off or a merger as if the shares had been split (Community
  Health, 2 May 2016: 0.25, with 113 million shares before and after). Use
  the two doors, never `own_splits` on its own:
  - **`prices.share_splits`** for what scales a share count. The 35
    spin-offs, the data error and the mergers scale none; three reverse
    splits that came with spin-offs scale by the split's own one for three;
    Silgan's two for one of 2017 and three two-for-ones of 2015 (Global
    Payments, Edwards, Ross Stores), which no price file's list holds, are
    added.
  - **`prices.price_changes`** (with `fixed_closes`) for the adjusted closes.
    `stretches_for` applies it to the fully adjusted closes that returns are
    read from. **Anything else that reads adjusted closes must apply it
    too.** The split-adjusted closes the engine reads for momentum are not
    yet put through it: that is the loader of plan task 2.14.
  What is left, each a known limit: SW (16 May 2016) is not settled, so
  nothing is scaled and no return crosses the day; SunPower (November 2026)
  is pending; a count restated before a split takes effect is scaled a
  second time (the 3 name-months known, Aimco's of 2019, are put right by ruling FF); the 23 spin-offs whose listed factor is over 1
  keep Alpaca's own adjustment, which has not been compared with the
  engine's; one Silgan dividend, ex on the day of the split the series
  lacks, is understated by about 0.14%. A company number's counts can also
  run across several keys (Alcoa, Arconic, Howmet), each key with its own
  list. **Phase 0's market-cap correction, fixed, reads `share_splits`**
  (`market_cap.phase0_correction_fixed`).
- **A name's bars can be cut where no return may cross**: a join between two
  price files that is not one share for one, or a day ruled "no return
  across" (Ingersoll Rand, Johnson Controls, CIVI, SW, Arconic). The bars
  before the day and the bars from it are separate stretches. Two member
  months are ruled to have no return at all (`no_return_months.csv`: Alcoa,
  November 2016; Arconic, April 2020).
- **The 73 names' count is an average over a quarter.** On a sample of older
  reports the classes' cover counts add up to it within 2% on 102 of 129
  months and within 10% on 124. Where one of these names also has an
  ordinary count (177 name-months), the two differ by more than 2% on 118.
  The average is used regardless.
- **Nothing checks an average in use except the plausibility range.** EchoStar's
  average is filed in thousands in some reports; 14 of its name-months come
  to 5 to 35 million dollars and get no market cap. An average wrong by a
  factor that keeps it inside the range would pass.
- **The 280 days make an average up to nine months old.** They are there
  because an annual report gives no fourth-quarter average.
- **Berkshire's 1,500** is cited from its report of 9 November 2026 and
  applied to all 46 reports. As a check, each report's own average of
  equivalent class A shares is within 5% of the cover total at 1,500 in 45
  of them; the report of November 2018 tags no such average.
- **Visa** has no figure in four annual reports (2015 to 2018); the
  quarterly report before each covers those months, except January 2016.
- **Filings are not carried across a change of company number** in the
  share counts, though 13 changes are ruled "carried on" for the
  fundamentals (`carried_on.csv`). The first count under a new number is
  taken as it is.
- **A shell company's own count is used while it is the newest**; the
  plausibility check then takes the market cap away (Baker Hughes, Aspen
  Technology, DXC, TechnipFMC, Viatris, Amcor, Corteva, Knife River, Smurfit
  Westrock, Arris: 33 name-months).

**What a workstream must do about it.** Report coverage by sector with every
valuation or size result: Telecom / Media is missing 16% of its name-months.
Say which rows rest on an average (`share_count_source`). Do not read a
missing market cap as a small company.
