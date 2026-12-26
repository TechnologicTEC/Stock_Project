# Phase 1 report: the Factor Lab

Written 12 Dec 2026 by the lead session, on branch `research/phase-1`, by
the plan the owner approved that day (`research/plans/phase-1-report-plan.md`).
Every figure here is copied from a result file or the registry, and Section
12 says how each was checked. Result files are in
`research/workstreams/phase-1/results/` unless a path is given. Nothing here
is financial advice.

Changed later on 12 Dec 2026, on the owner's answers after his read: one sentence
of Section 0, a line of Section 1, Section 5 (what the registry fixed to be
said with the result) and Section 7 (the limits that bear on the test).
Sections 9 to 11 describe three drafts as waiting for him. He has since
answered: approved with changes. What became of them is in
`research/CHANGELOG.md` and `research/HANDOFF.md`.

## 0. In plain words

- **What was built.** One shared testing tool, the Factor Lab. Give it an
  idea for picking stocks and it says whether the idea predicted returns,
  using only what was known at the time. It knows who was really in each
  index each month, it has one trusted source of prices and returns, and it
  refuses to peek at the future or at the months set aside for the final
  exam.
- **What was found about the existing score.** The score the site shows was
  tested on six years it had never been tested on, 2016 to 2021, with the
  rules written down beforehand. It showed no sign of predicting returns
  there (the registered reading: not shown). On 2021 to 2026 it points the
  right way but not strongly enough to tell from luck. So, on the evidence,
  the score is not shown to work.
- **What was found about the tool itself.** The usual statistical test is
  too easy to pass. Random numbers that stay the same from month to month,
  which is what most stock factors look like, passed it about 7 times in
  100 where 5 is honest. The lab now also asks a result to beat what such
  random numbers do on the same stocks and months.
- **What was found about the data.** Free price data has faults that matter:
  dividends counted twice, one company's dividends charged to another that
  later took its ticker, spin-offs the price history did not adjust for.
  Each one found was traced to a company filing and fixed, or written down
  as a known limit.
- **What it means.** The research that comes next does not start from a
  score that works. It starts from a tool that is hard to fool and an
  honest "not shown". The site should stop calling the score validated.

## 1. Bottom line

1. **The Factor Lab is built.** One shared tool: who was in each index each
   month, one door for prices, one door for returns with the locks in code,
   the feature interface, the harness with its two bars, the registry and
   the gate checks (Sections 2 and 3).
2. **The existing composite score is not shown to predict returns. Not in
   2016-2021, and not in 2021-26.**
   - *2016-2021*, the one-time test `WS00-H2016`: S&P 500 mean rank IC
     -0.0066, t -0.44, 68 months; S&P 400 -0.0192, t -1.34, 66 months.
     Neither clears the Student's bar or the noise bar. The registered
     reading for both: "not shown in 2016-2021".
   - *2021-26*, the Phase 0 baseline on true members and total returns: S&P
     500 +0.0274, t 1.80; S&P 400 +0.0226, t 1.66. The bar is 2.00. The lab
     reproduces both from Phase 0's saved panels (gate P1-G2).
   - *No data fix made since moves either across the bar.* With every fix
     of 10, 11 and 12 Dec put on those panels the S&P 500 reads +0.0275, t
     1.81. The S&P 400 reads +0.0203, t 1.49 on the 59 months entered from
     September 2021, where the saved panel reads +0.0200, t 1.47 on the
     same months (`fixes_to_12_dec_baseline_effect.json`). The corrections
     of 5 to 7 Dec, measured then, gave +0.0268, t 1.78 and +0.0207, t 1.53
     (`corrections_together_effect.json`).
   - *One month carries much of the S&P 400's figure.* On all 60 months it
     is +0.0226, t 1.66; without the month entered on 2 August 2021 it is
     +0.0200, t 1.47.
   - Said with it: the S&P 400's sector-neutral figure of 2016-2021 (t
     -2.06) is a secondary figure with no verdict and gets no follow-up. It
     is one of 24 secondary figures the run gave, and chance alone would
     put about one of those past its bar (Section 5).
3. **What that means for Phase 2.** The workstreams do not start from a
   score that works. They start from a tool that is hard to fool, and from
   a null result that was registered before it was run.
4. **The site should stop calling the score validated.** That is a
   production change, and it is the owner's. It is on the Phase 4 list. Nothing
   of production was changed or read for this report.

## 2. What was built

The Factor Lab is `research/lab/`: one shared tool that every workstream
uses, so that two sessions cannot measure the same thing two ways. Its tests
are `tests/research/test_lab_*.py`. Each part below says what it is for and
what it refuses to do.

**Who was in each index, and what each company was**

| Module | What it is for | What it refuses |
|---|---|---|
| `membership`, `universe` | Who was in the S&P 500 and the S&P 400 each month from January 2016, one row a member a month, keyed on SEC's company number | A sector that is not known is "not known", never a default |
| `company_numbers`, `identity` | The SEC number of a name, and which days of a price series are that company's own | "Nothing is guessed": a name with no match, or two, is listed for a person |
| `sectors` | One sector source, from SEC's industry codes | It is not tuned to match Finnhub |
| `share_counts`, `share_classes`, `market_cap` | A dated share count and a market cap from it | A count more than 200 days old gives no market cap: "there is NO fallback" |

**Prices**

| Module | What it is for | What it refuses |
|---|---|---|
| `prices`, `series` | The one door from saved price files to a company's own series, fully adjusted (returns) and split-adjusted (momentum, market cap) | "A missing file or a missing day is an error, never a shorter series" |
| `split_lists`, `spin_off_rules` | What is done on a spin-off or split day, from rulings that each cite a filing | A ruling that does not find the step it was made on stops the run |
| `double_dividends`, `whose_dividends`, `filed_dividends` | A dividend listed twice, another company's dividend under a reused ticker, a dividend listed at another amount than the filing's | A row whose filing is not cited is an error; one day takes one ruling |
| `pull`, `price_source`, `env_keys` | The rules of a data pull: Alpaca's window, its pace, a dry run that cannot reach the network | Yahoo Finance is refused even when named; a dry run that tries a call stops |

**Returns and the locks**

| Module | What it is for | What it refuses |
|---|---|---|
| `returns` | The one door for a forward return: total returns, the delisting rule, no return across a cut | "A join nobody has ruled on gives no return, with the reason" |
| `locks` | The lockbox (June 2024 on) and the lock on 2016-2021 | A missing or unreadable registry "also means locked" |
| `calendar` | One monthly calendar for both indexes, the three splits, the boundary rule | A return that straddles two splits "is dropped, not moved" |

**Features and the harness**

| Module | What it is for | What it refuses |
|---|---|---|
| `features/interface` | A feature, its label (inputs, lag rule, predicted sign), and the view of the panel it is handed, cut off at its day | Asking for anything later "raises `Lookahead`: an error, not a value" |
| `features/existing`, `loader`, `engine_pin` | The four existing factors and the composite, scored by the engine's own code, with the engine's version pinned | A run on a changed engine or sector rule stops |
| `harness` | `evaluate(feature, config)`: every metric of `PROGRAM.md` Section 6.2 in one report | A new feature on a lockbox month; a mean rank IC of 0.10 or more is stamped "suspect: treat as a bug until explained" |
| `stats`, `placebo`, `calibration` | The rank IC, an honest t, the exact Student's bar, the noise bar | "Never 1.96"; a figure with no noise bar gets no verdict |
| `run_settings` | A run's settings for either index: its months, members, sectors, market caps and loader, and the harness's `Config` from them (built 12 Dec, on the owner's word, so that every workstream runs on the same months and members) | An index the lab does not have; a universe table that does not hold the membership's names |

**The records**

| Module | What it is for | What it refuses |
|---|---|---|
| `registry` | Checks each registry file and adds up the program's count of tests | A test with no count, or two counts |
| `results` | The one door a result file is written through | It "never writes over a file that is already there: it fails instead" |
| `clock_check`, `working_copy`, `script_scan` | No time written ahead of the clock; a traceable run needs a clean working copy; no script reaches the price code without the guard | Each fails the tests, or stops the run |

NOT BUILT, said plainly: charts. The harness's report is tables only.

## 3. The gate checks

A gate check tests the tool, not a signal. Each was registered in
`research/registry/phase-1.yaml` before it ran, with its seed and its
accepted range where it has one. No range was changed after a run.

| Check | What it checks | Result |
|---|---|---|
| P1-G1 | A fresh lab run, measured as the monthly job measures, gives the stored validation figures (within 0.005 of the IC and 0.30 of the t) | PASSES. S&P 500 +0.049865, t 2.0519 (stored +0.050, t 2.05). S&P 400 +0.014838, t 0.7319 (stored +0.015, t 0.72). 61 dates each. `gate_checks.json` |
| P1-G2 | From Phase 0's saved panels the lab gives the Phase 0 baseline, to rounding | PASSES, in two halves. On 8 Dec: S&P 500 +0.0274, t 1.80, 60 months; S&P 400 +0.0200, t 1.47, 59 months, because one month was behind the lock (`gate_checks.json`). On 12 Dec, with the lock lifted: the S&P 400 on all 60 months, +0.0226, t 1.66, 23,730 points (`p1g2_sp400_60_months.json`) |
| P1-G3 | A feature built from next month's return trips the alarm | PASSES. Mean rank IC +0.2806 at 21 trading days; the alarm tripped at 21, 63 and 126. `gate_checks.json` |
| P1-G4 | A feature cannot read past its as-of day | PASSES. 15,607 name-months handed over with nothing dated after the day; three features that asked for a later row each stopped with `Lookahead`. `gate_checks.json` |
| P1-G5 | The lockbox refuses a new feature | PASSES. The returns door refused 30 of 30 lockbox months in each index. `gate_checks.json` |
| P1-G6 | The lock on 2016-2021 holds until the one-time test has a result | PASSES. 543 of 543 refused; with a result recorded, 56 of 56 allowed. `gate_checks.json` |
| P1-G7 | Of 400 pure-noise features, about 5% clear the bar (12 to 29 accepted) | **DID NOT PASS.** At 63 trading days plain noise cleared 0 times by the platform's t and sticky noise 40 times by the Newey-West t. It stays failed on the record. Section 4 has its cause and the remedy. `gate_checks.json` |
| P1-C1 | The lab's returns door gives Phase 0's total returns | PASSES on its third run (4 Dec) and again on 7 Dec. `returns_match_phase0.json` |
| P1-C2 | For each listed split, does the filed share count move by the factor? | A count for the owner's ruling, with no pass mark: of 197 events, 133 follow and 21 do not. `split_list_count.json` |
| P1-C3 | The wrapped factors give Phase 0's saved panels | Run 1 PASSES: no value differs. Run 2: 318 and 232 rows differ where 318 and 233 were expected; the owner ruled that 318 and 232 stand. `wrapped_match_phase0.json` |
| P1-G8 | The noise bar, checked on fresh noise at 21, 63 and 126 trading days | PASSES. Fresh features that clear both bars: plain 19, 24 and 18; sticky 15, 21 and 20 (12 to 29 accepted). `p1g8_placebo_bar.json` |
| P1-C4 | The faster way of scoring noise gives the exact way's figures | PASSES. Largest difference 1.6e-15, on 400 features; 9.5 seconds where the exact way took 233. `p1c4_faster_path.json` |
| P1-G9 | The noise bars of the split rows and the incremental row, on fresh noise | PASSES. Fresh sticky features that clear both: 26, 16 and 21; plain 14, 14 and 11. `p1g9_row_bars.json` |
| P1-G10 | Tier B's noise bar at 0.5%, from 20,000 noise features, on fresh noise | PASSES. Of 4,000 fresh features, sticky 17 and plain 8 clear both bars. The Student's bar at 0.5% is 2.8707; the noise bar is 3.2405. `p1g10_tier_b_bar.json` |

*Added 14 Dec 2026, on the owner's rulings on the audit (report 01a, 3.1 to
3.5):* no gate is run again. Each gate's figures above are the door's at
the commit it ran on; rulings of 8 to 12 Dec changed the door's tables
after, and a few counts move by 1 or 2 when a gate's script is run again,
with no verdict changed but two. P1-C1 would not pass on today's door, by
design of those fixes. P1-G6 and P1-G7's tie are bound to the state of 8
Dec. Each gate's line is in `research/registry/phase-1.yaml`,
`decisions_added_14_dec_2026`.

## 4. What the process caught

Four times the way of working found something that the work itself had
missed. Each is on the record with what it would have cost.

**1. A fresh reader found that a check counted the wrong thing** (10 Dec).
Before the one-time test ran, the owner had a session that had seen none of the
work compare the run script with the registered text, line by line, reading
no data. It listed 17 points. The largest: the check on momentum counted "no
momentum score at all", where the registered words meant "no twelve-month
momentum". By the first reading 2 of 68 months had momentum missing; by the
second 13 of 68, 19.1%, against a line of "more than 20%". The owner ruled which
reading stood before any data was read.

**2. A second fresh reader found a fault that would have cost six hours**
(10 Dec). The lock read the whole registry for every return. Measured at
0.064 seconds a read, on about 350,000 returns, that is some six hours. After
the fix, 350,000 checks take 7.6 seconds. The smoke run could not have shown
it: it ran on months where the registry is not read.

**3. The smoke ran both stages in one process, and so missed a fault** (10
Dec). Stage 2 of the one-time test stopped with an error before it wrote
any result. It asked for something only stage 1 had set up. The smoke had
run both stages in one process, so its stage 2 found what its stage 1 had
left in memory. No figure was seen. The fix was made on the owner's word, stage 1
was run again and matched the first run value for value (3,041 values, 0
differences), and only then did stage 2 run.

**4. Gate P1-G7 failed, and the cause was studied before any remedy** (8
Dec). The calibration on pure noise did not pass at 63 trading days. The
range was not widened. The study showed that only dates whose holds do not
overlap give honest counts (33 of 36 counts inside the range). A larger
measurement on the real returns then showed a second fault at 21 trading
days: of 4,000 sticky noise features, 290 clear the Student's bar, 7.25%
(6.47% to 8.10%), where 5% is honest. A sticky feature is one number a name
that hardly changes, which is what a real factor looks like. So the
Student's bar alone lets too much through. THE REMEDY, the owner's ruling: a
figure must clear BOTH the Student's bar and the noise bar, the |t| that 5%
of such noise is beyond on the same names, months and returns. Gates P1-G8,
P1-G9 and P1-G10 check that bar on fresh noise. P1-G7 stays failed on the
record.

**The practices Phase 2 keeps**

- Before a one-time run, a reader who has not seen the work compares the
  code with the registered text.
- A smoke run of a script in stages runs one stage a command.
- A gate that fails stops the work. Its cause is studied before a remedy,
  and its range is not changed.
- A rule, tolerance or sample is written down and committed before the data
  it judges is read.
- A result file is never written over.
- Tests are run in a command of their own, and the line is read before a
  commit. (This one was broken six times on the morning this report was
  written, and is said in the changelog.)

## 5. The one-time test, WS00-H2016

**What it was.** The existing four-factor composite score had only ever been
measured on 2021-26. `WS00-H2016` asked whether it ranks returns among true
index members in the years before that, at a hold of 21 trading days. It was
registered on 3 Dec 2026 before any of those years was read, and it runs
once: those years are also the years Phase 2 searches, so a second look
would not be a test.

**Stage 1, the gates, read no return.** No month failed a gate: 68 of 68
months for the S&P 500 and 66 of 66 for the S&P 400. Both comparability
checks passed: valuation could be scored for 71.6% and 75.5% of names (60%
was the line), and twelve-month momentum was missing in 19.1% and 19.7% of
months (the line was "more than 20%", so it passed by under one month).

**Stage 2, the result** (`ws00_h2016.json`; registry `ws-00.yaml`). The
wording of each possible verdict was fixed before the run.

| | S&P 500 | S&P 400 |
|---|---|---|
| Mean rank IC | -0.0066 | -0.0192 |
| t | -0.44 | -1.34 |
| Months | 68 | 66 |
| The Student's bar | 1.9960 | 1.9971 |
| The noise bar | 2.2887 | 1.9965 |
| Clears both bars | no | no |
| The registered reading | "not shown in 2016-2021" | "not shown in 2016-2021" |

**Figures with no verdict**, each registered as secondary. No factor alone
clears a bar in either index: valuation +0.0113 (t 0.55) and +0.0068 (t
0.37); momentum -0.0230 (t -0.91) and -0.0236 (t -1.05). Entered from
February 2017, when twelve-month momentum exists: +0.0025 (t 0.14) and
-0.0119 (t -0.73). The S&P 400's sector-neutral figure is -0.0246 (t
-2.06). It is a secondary figure, it carries no verdict, and by the owner's word
it gets no follow-up of any kind on this window.

**How many such figures there were, beside that t of -2.06.** The run gave
24 secondary figures with a t and a Student's bar of their own, 12 for each
index: each of the four factors alone, valuation alone at its own bar, the
sector-neutral composite, the platform version, 63 and 126 trading days on
the fixed offset, the names with all four factors, the months from February
2017, and the composite against price-only returns. Sixteen were held to a
5% bar and eight (each factor alone) to a bar for 5% shared between four. So
chance alone would put about one of the 24 past its bar (16 x 0.05 + 8 x
0.0125 = 0.9), and one is past it: this one. Two things to read with that.
The 24 are not independent, because they share months and returns, so 0.9
is a guide and not a test. And the bar here is the Student's bar alone,
which Section 4 shows lets too much through. Not in the 24: the failure
runs below, which repeat figures already counted, and 252 trading days,
which has no t. With the S&P 400's six failure figures counted too it is 30
figures, and 1.2 by chance.

**Said with the result,** as the registry fixed before the run.

- *Price-only returns* (secondary (i)). The same scores, names and months
  against returns that hold no dividend, beside the result: S&P 500 -0.0020
  (t -0.14) on 68 months; S&P 400 -0.0171 (t -1.19) on 66. A figure, no
  verdict. It was registered as able to turn nothing.
- *The failure sensitivity runs* (secondary (g)). A company that failed
  inside a hold keeps its return to the last traded price in the result.
  The test was run twice more, giving such a company -30% and then -100%
  on top of that. S&P 500: the check reaches no member row at any hold, so
  both runs are the result itself. S&P 400: it reaches 1, 3, 7 and 23
  member rows at 21, 63, 126 and 252 trading days, and at -30% and at -100%
  no figure moves in the fourth decimal: at 21 trading days -0.0192 (t
  -1.34), the result itself; at 63, -0.0385 (t -1.69); at 126, -0.0409 (t
  -1.25, where it was t -1.24). Said with it, as registered: that the check
  moves little is not "failures do not matter". Most names that failed had
  left their index, for size, before their shares stopped trading.
- *January 2016,* the sentence fixed on 10 Dec before stage 2: "January 2016
  is in the window on a composite of two factors, growth and profitability.
  It is scored on 31 December 2015, the day before the first bar, so no
  name has a valuation or a momentum score that month. By the registered
  words it passes the gates, and it stands as registered (the owner, 10 Dec
  2026)."
- *What a pass would have been.* Fixed at registration on 3 Dec: "A pass is
  SUPPORTING EVIDENCE. It is not a clean holdout". Said with the result: "A
  pass would have been supporting evidence, not a clean holdout; this is
  not a pass." The reason is that 2016-2021 MAY HAVE BEEN SEEN. An earlier draft
  of `PROGRAM.md` said those years had been looked at twice. Phase 0's
  search found no trace of any evaluation on them, and it cannot prove
  there was none: a run from a notebook or a chat leaves nothing behind.
  Live forward data stays the decisive test of the existing score.

**The first attempt.** Stage 2 first stopped with an error before any
result (point 3 of Section 4). The stopped run is counted: the program's
count of tests is 41, and `WS00-H2016` counts 2.

**It stands as recorded.** No re-run and no variation, whatever is later
found or fixed in the lab's tables. The data fixes of 10 to 12 Dec (Section
6) were made after it, for Phase 2. They are not a second look at it.

## 6. The data: what the price series needed

Alpaca's free price history is the lab's only price source. It is asked by
ticker, and it adjusts prices from its own lists of splits and dividends.
Phase 1 found seven kinds of fault in that. Each fix is a row in a table kept
with the workstream, and each row cites what it rests on. The price door
reads the tables and stops with an error if a row does not find the series
as it was ruled on.

| What was wrong | The rule | The table, and how much |
|---|---|---|
| **A ticker's bars are not always one company's.** Asked by an old ticker, Alpaca carries on into whoever used it next | The identity rule: a series is a company's own only while SEC's dated lists carry its number under the ticker. A company is never guessed | `series_rulings.csv`, 20 rows; `price_pieces.csv`, 47 rows in 27 keys |
| **Two companies shared one key.** CoreSite Realty and Physicians Realty Trust were priced and scored as Cencora and Healthpeak, which took their tickers | Each got a key of its own on 11 Dec | 52 and 46 S&P 400 member months moved to the new keys |
| **A spin-off or merger listed as a share split,** so the adjusted price fell by three quarters on a day nothing fell | Each event read in the company's filing; the engine's own spin-off factor from a cited rate and a pulled close | `split_list_fixes.csv`, 48 rows: 32 take the spin-off factor |
| **A spin-off that no list holds,** so momentum reads the day as a fall | The engine's factor goes into both series; Alpaca's own step comes out | `spin_offs_in_no_list.csv`, 26 rows in 24 keys: 25 take the factor, and one (Technip Energies) is left as it is |
| **A dividend taken out twice** | Every real dividend is taken out exactly once | `dividends_listed_twice.csv`, 48 rows: 46 fixed, 2 that cannot be settled |
| **Another company's dividends in a series,** where a ticker changed hands | The other company's dividends are put back | `dividends_of_another_company.csv`, 196 days: BNY 122, DOC 33, COR 24, CADE 17 |
| **A dividend listed at another amount than the filing's** | Where the filing is cited, the filed amount is used | `dividends_at_the_filed_amount.csv`, 1 day: Macerich, 21 April 2020, listed 1.40 and 0.50, filed 0.50 |

**What 12 Dec added,** on the owner's rulings of that day:

- *Eight spin-off days* got their close and the engine's factor: GE's day of
  25 February 2019 (Wabtec) and seven of 2021-26. Nine Alpaca calls, made at
  noon NZ as counted beforehand. They reach 90 member months of momentum
  and 8 member holds of 21 days.
- *COR, DOC and CADE:* 24, 33 and 17 days of another company's dividends put
  back. COR's were sorted by holding each step to CoreSite's own close.
  CADE's were ruled on SEC's dated lists, which carry the ticker under
  Cadence Bancorporation's number on 11 copies of 2021.
- *Macerich:* the series was 28.78% too high across one day.

**The check on the door.** After each change a level check holds every row
to the closes as traded: an adjusted close against the close as traded on
the same day, on two days, never a return. It has been run 15 times. Run 9
failed on one row and run 10 on three; the check's words were corrected on
the owner's word, not the door. The fifteenth run passes: 26 spin-off rows, 196 days of
another company's dividends, 46 doubled dividends and 1 filed amount, with
no row failed (`price_door_level_check.json`). One row is listed beyond
rounding, Silgan's of 30 May 2017, a known limit.

*Added 14 Dec 2026:* the level check was run a sixteenth time, inside
`no_network`, after two tables' rows were repaired on the owner's rulings on
report 01a (2.5). It passes with every figure the same as the fifteenth
run's. `price_door_level_check.json` is now the sixteenth run's file; the
fifteenth's is `price_door_level_check_run15.json`.

**Data clean-up for Phase 1 stops here** (the owner, 11 Dec). Anything found
later goes through the materiality rule during Phase 2: an item that touches
no member month, or moves no member hold by more than 1%, is recorded as a
known limit; anything above that line is brought to him.

## 7. Known limits

Each was measured and left on purpose. The full records are in
`research/data/LIMITS.md`, `research/registry/ws-00-archive.yaml` and the
changelog.

| What | How big | Why it was left |
|---|---|---|
| Alpaca's dividend list misses some special dividends, and the adjusted series follows the list | Cracker Barrel 2016 to 2019; Ford in early 2016. Of 10,388 filed dividends or years checked, 249 were flagged (2.4%), and a planted miss is seen only about 6 times in 10 | the owner, 4 Dec: no series is patched from filings. A missing dividend understates a payer's return |
| Cadence Bank's own dividend of 14 December 2021 is not in the series | 0.20 a share, 0.69% of the close. One S&P 400 hold of 21 days | the owner, 12 Dec: a known limit |
| The rule for a dividend listed at another amount than the filing is used for one day only | Macerich, 21 April 2020 | Data clean-up for Phase 1 stops; no other day was looked for |
| The lab's LIST of dividend events is matched by symbol | For a renamed company it lacks what was paid under the earlier ticker; for BNY, COR, DOC and CADE it holds another company's rows | Nothing the harness reads uses the list. A dividend feature must not, for these keys |
| Technip Energies' spin-off of 16 February 2021 is left as Alpaca has it | One S&P 500 hold of 21 days; it cannot be shown to be under 1% | Its first close is in Paris, and no free source gives it |
| Silgan, 30 May 2017 | One dividend understated by about 0.14% | Below the line |
| Avient, 11 June 2020 | The series is 0.74% too high across one S&P 400 hold | Under the 1% line |
| Two doubled-dividend days cannot be settled | Aaron's, 16 September 2020; GE, 25 June 2021 | The step fits neither reading |
| CoreSite's and Physicians Realty's member months in Phase 0's saved S&P 400 panel | 4 and 31 rows, scored there as Cencora and Healthpeak | Left out of the baseline measurement, not re-scored |
| The fully adjusted file of CoreSite's own key may take out Cencora's later dividends | One figure for every close, so no return inside CoreSite's span moves. Not measured | Recorded so that it is not met as a surprise |
| The look-ahead alarm does not see a small leak | An IC of 0.03, say | Gate P1-G4 guards the door instead |
| One passing seed does not show a noise bar is exact | P1-G9's discovery row: 26 where 20 is expected, inside the range | Said with each gate's result |

**Limits that bear on the one-time test.** The result of `WS00-H2016`
(Section 5) is read with these. Each is a line of the result file's own
list, `said_with_the_result` in `results/ws00_h2016.json`: 22 lines, fixed
to be said with the result. That list is the full one. These five are the
ones the owner asked to have here.

| What | How big |
|---|---|
| Sectors are today's labels applied to the past, and names that left before 2021 are on a fallback (Phase 0's, by SEC industry code) | 9.1% of the scored S&P 500 member rows are on the fallback, and 24.9% of the S&P 400's |
| Four banks have no facts file: OZK, CADE, SBNY and FRC | 235 member months |
| Before 2021, which company a ticker meant rests on the change log alone | SEC's dated ticker lists start in January 2021. A ticker reused inside 2016-2020 by a company the log does not name would not be seen |
| No twelve-month momentum because of the lab's cuts | 67 member months: 32 by the three passes with no same-company join, and 35 by a cut the engine may not read across |
| Share counts | Coty's count is from before its deal (13 member months). Where a split's factor is close to 1 (SL Green, 0.97), whether a share count already stands on it can go either way: the size of that is the 3% |

## 8. What was found after the test

After the result was recorded, the differences its data check had shown in
2016-2021 were sorted, as data quality for Phase 2 and not to revisit the
test (`data_check_2016_2021_sort.json`).

- 1,137 holds differed between the returns door and a rebuild from listed
  events, in 75 names.
- **Most are the list, not the series.** 960 of them are a series that
  steps where nothing is listed: a company whose ticker changed, in the
  months before the change. The list was asked by today's symbols and holds
  nothing a company paid under an earlier one.
- **What was above the line** was brought to the owner and fixed on his rulings
  of 11 and 12 Dec: two keys that each stood for two companies (Section 6),
  another company's dividends in four series, a dividend carried twice,
  and two days read in a filing (Macerich and GE).

The result of `WS00-H2016` stands with the data it ran on.

## 9. The evaluation protocol, to be frozen

`PROGRAM.md` Section 6 says it is "frozen once Phase 1 ends" and that a
change needs the owner's written approval. Phase 1 made rulings that the harness
now enforces and the section does not yet say. The draft that writes them
in, each with its date and where it is recorded, is
`research/plans/section-6-frozen-draft.md`. In short:

- A figure that gets a verdict must clear both bars.
- A hold longer than a month is judged only on dates whose holds do not
  overlap; 252 trading days is figures only.
- Costs: 10 basis points a side for the S&P 500; 20 for the S&P 400, with
  10 shown beside it.
- Where a promotion rule asks for a bar, both bars; Tier B's at 0.5%. Where
  it judges a row by its sign, the row is judged by its sign.
- The lock on 2016-2021 is lifted. The lockbox is not.
- The identity rule and the materiality rule for data faults.

`PROGRAM.md` is not changed until he approves the draft in writing.

## 10. For Phase 2

*Added 14 Dec 2026, on the owner's ruling 6.8 on the audit (report 01a): this
section was written on 12 Dec, before the skill and the prompt were
saved.* What is saved, and where: the skill is saved at
`.claude/skills/evaluate-factor/SKILL.md`; the workstream prompt is
`research/PROGRAM.md` Section 11.2 as applied, not the draft in
`research/plans/`; the rules a session follows are `research/RULES.md`;
where a workstream writes is `PROGRAM.md` Section 9; Tier B's bar is made
in every new feature's run, not only when a run asks for it. The skill is
brought in line with his rulings of 14 Dec in a later session (C).

*The next two bullets were reworded on 22 Dec 2026, on the owner's ruling 4 on
report 01c: they still called the skill and the prompt drafts.*

- **The `evaluate-factor` skill** is saved at
  `.claude/skills/evaluate-factor/SKILL.md`, on his approval of 12 Dec, and
  was brought in line with his rulings of 14, 20 and 22 Dec.
- **The kickoff prompt for a workstream session** is `research/PROGRAM.md`
  Section 11.2. It starts from `research/RULES.md` and the hand-over, states
  the both-bars rule and the identity rule, and names the literature report
  by file.
- **The literature reports** are in `research/literature/`: one for each of
  WS-01 to WS-15 and `methods.md` for every session.
- **One call gives a run's settings for either index.** The harness takes
  one index's months, members, loader, sectors and market caps. Until 12
  Dec those were put together in two Phase 1 scripts. On the owner's word they
  are now one tested module, `research.lab.run_settings`. On the real tables
  it gives, for the S&P 500, exactly what every gate of Phase 1 ran on
  (`run_settings_check.json`), and for each index 132 months: 70 of
  discovery, 31 of validation and 31 of the lockbox.
- **What the workstreams start from.** Not a score that works. A tool that
  is hard to fool, and a null result that was registered before it was run.

## 11. The Phase 4 list, and what waits for the owner

**The Phase 4 list** (`research/registry/ws-00.yaml`, `phase_4_list`) holds
13 production items found on the way. None was changed, and production was
not read from this working copy.

1. Biotech companies are filed under technology (20 of 1,154 names).
2. The engine's trailing twelve months skips the fourth quarter on most
   name-dates.
3. Market cap is wrong before a spin-off, as it is before a split.
4. Bars stored under SW that are WestRock's.
5. Chesapeake's bankruptcy reads as a return.
6. The engine can fall back to Yahoo Finance unasked.
7. The significance bar is too low below 5 degrees of freedom.
8. A dividend Alpaca's list holds twice.
9. A spin-off that no list holds: momentum reads the day as a fall.
10. A ticker another company used before (COR, DOC, BNY).
11. A parent whose prices refresh weekly misses its spin-off adjustment.
12. **The site should stop calling the score validated** (the owner, 12 Dec).
13. A dividend listed at another amount than the filing (Macerich), and
    the earlier company's dividends in CADE's series.

*Added 14 Dec 2026, on the owner's rulings on the audit (report 01a, 7.6 and
8.1 to 8.7):* dated additions to items 3, 9, 10 and 11, nothing above them
edited, and three more items. The list now holds 16:

14. The platform's own t is not calibrated at a hold longer than its step.
15. A price fetch that fails says nothing.
16. The research folder in the site's image (`research/` in
    `.dockerignore`).

*Added 22 Dec 2026, on the owner's ruling on the check before the merge:* one more
item, so the list holds 17:

17. A workflow that runs the tests on every push, on a branch of its own.

*Added 23 Dec 2026, on the owner's word:* item 17 was built on 22 Dec, ahead of
Phase 4. Two more items, so the list holds 19:

18. Remove the fallback for an exchange alpaca-py does not know.
19. One locked set of package versions for this PC, GitHub and the Space.

*Added 25 Dec 2026, on the owner's ruling 6 on the market caps:* one more item,
so the list holds 20:

20. Whether production's prices miss the same hand-outs and splits as the lab's
    do, and what that does to the site's momentum score.

**What waits for the owner**

1. **The three drafts** in `research/plans/`: Section 6 as it would be
   frozen, prompt 11.2 refreshed, and the `evaluate-factor` skill. None is
   applied. He answers them separately.
2. **Three readings of the lead's that he can overrule.** Tier B's bar is
   made for the headline at 21 trading days only, and only when a run asks
   for it. CoreSite's close counts as "the day before" only within 7
   calendar days of the ex-day. BFH's 12 rows are left out of the baseline
   measurement, not re-scored, because BFH is a past member in Phase 0's
   lists.
3. **At the merge, his:** the lock's words in `CLAUDE.md` (reworded as lifted
   on 22 Dec 2026; those in `PROGRAM.md` Section 6.3, prompt 11.2 and the red
   team's checklist were changed on the branch on 12 and 14 Dec); the branch
   tagged locally `research/phase-1-archive` before it is squashed, and the
   tag never pushed.

## 12. How the numbers were checked

`research/workstreams/phase-1/check_report_numbers.py` holds each figure
quoted in this report to its source, as Phase 0's report was checked. A
figure passes when a value in the named result file rounds to it, or, for a
figure that is only in the registry or the changelog, when the record holds
the words; and in both cases only if the report shows the figure the same
way. It reads files only and computes nothing new. The one count it makes
itself is Section 5's: how many secondary figures the result file holds,
how many are past their bar, and each figure's own level added up. The
count of checks and of the lab's tests on the day are in the hand-over
(`research/HANDOFF.md`), copied from the run lines.
