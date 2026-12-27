# Which workstream next, if any

Written 27 Dec 2026, from 2:25pm NZ (from the clock), on branch
`lead/next-workstream`. **A planning note: it decides nothing, runs nothing and
changes no rule or bar.** The method is `research/plans/next-workstream-method.md`,
committed at `346c58e` before any literature note was read; its Section 5a was added
before any chance was worked out. Every chance below is in
`research/workstreams/phase_2/results/next_workstream_chances.json`, made by
`next_workstream_chances.py` from `next_workstream_ideas.csv`, which was committed
before the script was run. No return was read.

Each statement is one of three kinds. **Source**: what a paper or a file says.
**Worked out**: arithmetic done here. **Assumed**: a choice no source settles.

## The answer

1. **No remaining workstream has a fair chance of a clear result on these 101
   months, at the sizes it is reasonable to expect.** (Worked out.) A fair chance was
   set, before any figure, at one in two. The two best reach 9% to 23% (WS-07) and 5% to
   25% (WS-01).
2. **If one is run all the same, the method puts WS-07 first** (investment, issuance
   and capital allocation), then WS-01 (valuation), WS-04 (earnings) and WS-03
   (debt). WS-07 and WS-01 are tied by the method's own rule, and the tie is
   broken by a hair. The other six cannot be told apart: each is under 6%.
3. **A clear result would be weak evidence.** With no effect at all, WS-07 would
   still show at least one "clears both bars" about 8% of the time, against 23% at
   best with the expected effects. So roughly one clear result in three would be
   luck, even if the expected sizes are right. (Worked out.)
4. **Nothing is likely to pass the FDR step.** A lone discovery needs a t of about
   3.3 after any of these workstreams. No workstream gets one through more than
   about 4% of the time. (Worked out.)
5. **The picture changes only if the effects have not shrunk since the papers.**
   If each idea were as large today as in its paper's own test among large stocks
   (the high case), WS-07 would give a clear result 51% to 77% of the time. That is
   what running it would really test.
6. **The honest options are at the end.** The cheapest that keeps the question
   open is a short list: one idea, or a handful, each chosen before it is run. None
   of the options needs Section 6 changed but two, which are named there.

## The workstreams, in one table

"At least one clear result" is the chance that at least one entry clears its
tier's bars in the S&P 500. The first figure is the best single entry's; the second
takes the entries as independent. The truth lies between. All are worked out.

| Rank | Workstream | Ideas counted, tests added | Data | At least one clear result: expected sizes | The same with no effect at all | The same if nothing has shrunk | Through the FDR step, expected sizes |
|---|---|---|---|---|---|---|---|
| 1 | WS-07 Investment, issuance | 6, 7 | The lab has all 6 | 9% to 23% | 8% | 51% to 77% | 3% at most |
| 2 | WS-01 Valuation | 8, 9 | The lab has all 8 | 5% to 25% | 8% | 22% to 73% | 4% at most |
| 3 | WS-04 Earnings | 6, 7 | 1 ready; 5 need a request | 5% to 15% | 4% | 22% to 64% | 4% at most |
| 4 | WS-03 Debt | 10, 11 | The lab has all 10 | 4% to 20% | 9% | 9% to 42% | 2% at most |
| 5 to 10 | WS-05 Analysts | 1, 1 | A pull; no free history is confirmed | 5% | 1% | 5% | under 1% |
| | WS-11 Short interest | 4, 5 | A pull; 29 months at most for three | 2% to 4% | 2% | 3% to 8% | 1% |
| | WS-13 Events | 2, 3 | 1 ready; 1 needs a request | 3% | 2% | 3% | under 1% |
| | WS-10 News, attention | 7, 8 | Pulls from new sources | 1% to 2% | 1% | 2% to 5% | 2% |
| | WS-09 Text | 7, 8 | A large pull of filings | 1% to 2% | 1% | 4% to 9% | 1% |
| | WS-08 Insiders | 5, 6 | A pull of SEC's bulk files | 1% at most | 1% at most | 1% to 3% | 1% at most |
| Not candidates | WS-12 Macro | none | | No idea in its note ranks single stocks, so the harness has nothing to judge (source: the note) | | | |
| | WS-14 Combining | none | | Phase 3: it combines promoted signals, and none is promoted | | | |
| | WS-15 Portfolio, bots | none | | Phase 5: it needs a score that works | | | |
| | WS-16, WS-17 | none | | Platform clean-up adds no test and can run beside Phase 2; the literature map is the notes read here | | | |

The six at the bottom are not ranked among themselves. The method's tie rule orders
them, but every one is under 6%, and nothing here separates them.

**What a "not shown" would still settle** (not part of the rank). WS-10 is the only
one whose null would decide something for the site: whether the news-sentiment
model and the creator pipeline earn their keep (`PROGRAM.md`, Section 7). WS-01
would say whether valuation, the site's front-runner, does better on fuller
definitions than the site's own three ratios.

## The reasons

### 1. How a paper's figure becomes a chance here

**Source.** Papers give the return of a long-short portfolio, not a rank IC. The
figures used most are Hou, Xue and Zhang (2020), Table 3: top less bottom tenth,
NYSE breakpoints, value weights, 1967 to 2016. They lean to large stocks, and most
of their years are before each idea's publication.

**Source.** McLean and Pontiff (2016): 97 predictors return 26% less out of sample
and 58% less after publication (confirmed; 0.58% a month in sample, 0.26% after).
Green, Hand and Zhang (2017): outside the smallest stocks, the returns to published
characteristics are not different from zero since 2003 (abstract only). Chen and
Zimmermann (2022): value weights or a size screen take about 30% off (confirmed).

**Worked out.** Three cases for each idea, in `next_workstream_ideas.csv`:

| Case | What it is | Typical size here |
|---|---|---|
| Low | Zero: Green, Hand and Zhang is a source that finds these effects gone at this size | 0 |
| Central ("expected") | The paper's large-stock figure, cut by 58% for publication | 0.005 to 0.015 |
| High ("nothing has shrunk") | The paper's large-stock figure as it stands | 0.01 to 0.035 |

**The conversion did not come out as hoped, and this matters.** The method was to
read the spread that goes with an IC from the lab's own 21 recorded reports, if
they lay near a line. They do not: the correlation is 0.62 in the S&P 500 and 0.50
in the S&P 400, under the 0.8 set beforehand. So, as the method said, **the
conversion is assumed**: stocks' monthly returns spread 8% apart in the S&P 500 and
10% in the S&P 400. The lab's own slope, loose as it is, points to a smaller
spread across stocks (about 5.6%). If that were right, every IC here would be about
1.4 times larger. The best single entry's expected chance would then be about 19%
and not 9% (read off the result's own table: a filed-figure signal, Tier A, at
0.015). The answer to the main question would not change.

**Worked out, as report 02a does.** The chance is the share of a noncentral
Student's t above the bar. Months: 101 unless the data starts late. Bars at 101
months, the median of the 21 recorded entries: 2.25 for Tier A and 3.23 for Tier B
in the S&P 500; 2.08 and 2.99 in the S&P 400. Spread of the monthly IC, from the
recorded reports: 0.171 for a price signal (WS-06) and 0.111 for one from filed
figures (WS-02) in the S&P 500; 0.149 and 0.104 in the S&P 400. **Assumed:** any
other family takes the wider one.

What that gives at 101 months, in the S&P 500:

| True IC | Filed figures, Tier A | Filed figures, Tier B | Price or other, Tier A | Price or other, Tier B |
|---|---|---|---|---|
| 0 | 1.3% | 0.1% | 1.3% | 0.1% |
| 0.005 | 4% | 0.3% | 3% | 0.2% |
| 0.01 | 9% | 1% | 5% | 0.5% |
| 0.015 | 19% | 4% | 9% | 1% |
| 0.02 | 34% | 8% | 15% | 2% |
| 0.03 | 68% | 31% | 32% | 8% |
| 0.05 | 99% | 90% | 75% | 39% |

So an entry needs a true IC of about 0.025 from filed figures, or 0.04 from prices,
for an even chance at Tier A. The earlier workstreams registered expected sizes of
0.005 to 0.02 themselves (`registry/ws_06.yaml`, `ws_02.yaml`).

### 2. The four workstreams with a figure worth reading

In each table: the source's figure is % a month, top less bottom tenth, from Hou,
Xue and Zhang (2020) unless said. The tier is as Chen and Zimmermann's list rates
the idea (`SignalDoc.csv`, read 27 Dec 2026). Chances are worked out. "S&P 400" is
the chance of being on the predicted side, which is all Tier A asks there.

**WS-07, investment and issuance.** All six read figures the lab already hands over.

| Idea | Source's figure | Tier | Expected IC, and if nothing has shrunk | Chance in the S&P 500: expected, not shrunk | S&P 400, expected |
|---|---|---|---|---|---|
| Little net share issuance over a year | 0.64 (t 4.47) | A | 0.01, 0.025 | 9%, 51% | 83% |
| Low asset growth | 0.44 (t 2.89) | A | 0.005, 0.015 | 4%, 19% | 69% |
| Low growth of capital spending | 0.46 (t 3.76) | A | 0.005, 0.015 | 4%, 19% | 69% |
| Research spending over market value | 0.70 (t 2.75), not confirmed | A | 0.01, 0.025 | 5%, 22% | 75% |
| No dividend cut; a dividend begun (two flags) | Event studies; about 1 name in 100 flagged (assumed) | A | 0, 0.005 | 1%, 3% each | 50% |
| The combination | | B | 0.008, 0.023 | 0.3%, 3.5% | |

- **Source.** Fama and French (2008) find net issuance in big stocks too (slope
  -1.71, t -5.28), and asset growth "absent for big stocks" (confirmed).
- **Limits.** Net issuance reads the filed share counts, the lab's weakest filed
  item: a count can be at another scale (0.13% of member months), and a year-before
  figure can be another business's after some mergers. Research spending is filed by
  part of the index only. Composite issuance over five years is left out: it needs
  60 months of prices, and they start in 2016.
- **Close to what is seen.** Asset growth is near WS02-NOA and WS02-INVCH, both
  not shown; it would go to the owner first. Net payout yield is counted under
  WS-01.

**WS-01, valuation.** All eight read the filed figures and the lab's market caps.

| Idea | Source's figure | Tier | Expected IC, and if nothing has shrunk | Chance in the S&P 500: expected, not shrunk | S&P 400, expected |
|---|---|---|---|---|---|
| Enterprise multiple | 0.54 (t 2.86) | A | 0.01, 0.02 | 5%, 15% | 75% |
| Operating cash flow to price | 0.70 (t 3.14) | A | 0.01, 0.025 | 5%, 22% | 75% |
| Net payout yield | 0.64 (t 3.40) | A | 0.01, 0.025 | 5%, 22% | 75% |
| Earnings yield; book-to-market; sales-to-price | 0.44, 0.54, 0.50 | A | 0.005 to 0.01, 0.015 to 0.02 | 3% to 5%, 9% to 15% | 63% to 75% |
| Cheapness inside the industry | 0.19 in the largest fifth, not significant (Golubov and Konstantinidi 2019) | B | 0.005, 0.005 | 0.2% | 63% |
| Cheap and profitable together | 0.62, thirds of the 500 largest (Novy-Marx 2013) | B | 0.015, 0.035 | 1%, 13% | 84% |
| The combination | | B | 0.014, 0.033 | 1%, 10% | |

- **Close to what is seen.** Earnings yield, book-to-market and sales-to-price are
  the three parts of the site's own valuation factor, which is recorded as not shown
  in both periods. The last idea is half WS02-GPA. All four would go to the owner
  first. Without them WS-01's figure falls to 5% to 16%.
- **Source.** Book-to-market is weak among the largest stocks (Israel and
  Moskowitz 2013: 3.70% a year, t 1.90, in the largest fifth; confirmed).
- **Limits.** The market caps hold 76 member months known to be wrong until the
  seventh build. The four controls skip the fourth quarter, so a valuation entry can
  look new only because it repairs that. A valuation signal jumps like a price
  signal: the site's valuation factor has a recorded spread of 0.169.

**WS-04, earnings.**

| Idea | Source's figure | Tier | Expected IC, and if nothing has shrunk | Chance in the S&P 500: expected, not shrunk | Data |
|---|---|---|---|---|---|
| Return around the last announcement | 0.70 (t 5.45) | A | 0.01, 0.025 | 5%, 22% | A request: announcement days |
| Earnings surprise against own past | 0.46 (t 3.48) | A | 0.005, 0.015 | 4%, 19% | A request: more than a year of quarters |
| Revenue surprise | 0.32 (t 2.28) | A | 0.005, 0.01 | 4%, 9% | The same |
| Earnings acceleration | 0.90, equal weights (a draft) | B | 0.005, 0.015 | 0.3%, 4% | The same |
| A year's change in return on equity | 0.75 (t 5.53) | B | 0.01, 0.025 | 1%, 18% | The lab has it |
| Expected to report next month | 0.61, a flag (Frazzini and Lamont 2007) | B | 0.015, 0.035 | 1%, 13% | A request: announcement days |
| The combination | | B | 0.013, 0.032 | 1%, 10% | |

- **Source.** Martineau (2022): for large stocks, drift after earnings has been
  "non-existent since 2006" (confirmed). So the low case is the likely one for the
  surprise ideas.
- **Close to what is seen.** The change in return on equity is near WS02-DGPA,
  whose S&P 400 result came out on the wrong side.
- **Limits.** The lab reads annual and quarterly reports, not the press release
  that comes first, so the announcement day is not in its tables. Whether the
  filing lists on disk hold it was not checked: the data folder was not opened.

**WS-03, debt.** Ten ideas, all on figures the lab has. Four have an expected IC
of 0.005 at Tier A and a chance of 4% each (little net debt raised, 0.30, t 2.45;
little outside financing, 0.29, t 1.58; a small rise in financial liabilities, 0.32,
t 3.09; cash over assets, 0.27, t 1.36). Net debt to price is 3%. The rest are at
or near the control: the O-score (0.09, t 0.48), book leverage (0.02, t 0.12),
failure probability (Tier B; -0.02% a month from 2004 on, confirmed), and two with
no paper's figure. Its count of tests, 11, is the highest and its best entry the
weakest of the four. Limits: banks, insurers and property companies need a rule of
their own, and the debt lines are filed under tags that differ in meaning.

### 3. The other six, briefly

| Workstream | Why it comes out so low |
|---|---|
| WS-05 Analysts | **Source:** no free history of estimates or target prices exists for 2016 to 2024, so revisions, the best-supported idea, cannot be built. One idea is left, the change in the consensus rating, and a free history for it is not confirmed. Later studies find it gone after 2000 (found in the lookup) |
| WS-11 Short interest | **Source:** the free official files cover listed stocks for about five rolling years only. That leaves 29 months at most, all in validation. Option signals need paid data. When listed stocks first appeared in the free files could not be confirmed |
| WS-13 Events | Calendar effects are the same for every stock on a day, so they cannot rank. Two ideas are left: a spin-off flag (few names) and index additions, whose effect is "less than 1%" now and lasts days (confirmed) |
| WS-10 News, attention | No paper gives a monthly figure for large stocks. Search volume is not point-in-time. Two S&P-sized results are nil. Every idea is Tier B |
| WS-09 Text | Two replications on the S&P 500 find the main idea, change in the whole filing, with the wrong sign or an IC of 0.008 at most. Call transcripts are paid. Every idea is Tier B, and it needs the largest pull |
| WS-08 Insiders | The one large-stock result is a regression in the larger half of all stocks, 1989 to 2007. Few names are flagged in a month, so the IC is small. None of the insider ideas is on the list, so every one is Tier B |

### 4. The combination entry

`WSXX-ALL` is the average of a workstream's ranks. **Assumed:** how alike its
members are. No note gives a figure for any workstream. The one recorded case is
WS-02: two of its pairs ranked the stocks +0.68 and +0.46 alike.

| Workstream | Its IC at the expected sizes, if the members are 0.1, 0.3 or 0.6 alike | Chance at Tier B, S&P 500, at 0.3 alike: expected, not shrunk |
|---|---|---|
| WS-01 | 0.019, 0.014, 0.011 | 1%, 10% |
| WS-04 | 0.017, 0.013, 0.010 | 1%, 10% |
| WS-07 | 0.010, 0.008, 0.006 | 0.3%, 3.5% |
| WS-03 | 0.009, 0.007, 0.005 | 0.3%, 1% |

**In no workstream does the combination have a better chance than the best single
entry.** Averaging lifts the IC above a typical member's, though not above the
best member's where some members are near zero. And Tier B's bar is 3.23 where
Tier A's is 2.25, which costs more than the averaging gains. Valuation ratios are surely more than
0.3 alike, so WS-01's figure is generous. One thing may help a little: WS02-ALL's
recorded spread was 0.082 where its members' median is 0.111, and the chance above
takes the wider one.

### 5. What each choice costs

- The count stands at 62. A lone discovery needs a t of 3.24 now (worked out).
- After any one of these workstreams it needs 3.25 to 3.29. If every counted idea
  were registered, 65 more tests, it would need 3.46.
- So one workstream costs little at the FDR step. The step is already at Tier B's
  level for a lone Tier A discovery, as report 02a said.

### 6. The ranking, the best case for the first choice, and the case against

**The ranking is the script's**, by the figure fixed in the method: the chance of at
least one clear result at the expected sizes, entries taken as independent. WS-01
has 25% and WS-07 23%. Within five points they are tied, and the tie goes to the
lower chance with no effect at all: 7.9% against 8.0%. **That is a hair.** What
truly separates them is the best single entry: 9% against 5%.

By the method's first tier rule (Tier A only where the note records the rating)
almost every idea is Tier B and every workstream is under 10%. Without the ideas
close to a row already seen, WS-07 is 9% to 20%, WS-03 4% to 20% and WS-01 5% to 16%.

**The best case for WS-07.**

- It holds the one idea in the whole list that a source finds among big stocks by
  name: net share issuance. Its t in Hou, Xue and Zhang (4.47) is the highest of
  any Tier A idea on figures the lab already hands over.
- It reads filed figures, which are calm. The same true IC is seen about twice as
  often as in a price signal.
- The lab has every figure it needs. No request, no pull.
- It adds 7 tests, the fewest of the four with WS-04, and its chance with no effect
  is the lowest but one.

**The strongest case against it.**

- **It is one idea.** Net share issuance carries WS-07's figure. The other five
  add as much chance of a lucky clear result as of a true one.
- **The same kind of test has just been run and came out empty.** WS-02's five
  Tier A entries are also "clear" on the list, also from filed figures, with
  figures of 0.27 to 0.44 in the same table. None is shown, and a true IC of 0.03
  is outside what the months allow for six of its eight entries. That speaks
  against the high case, which is where WS-07's fair chance lives.
- **No source confirms the effect after 2016**, or after publication among large
  stocks. Green, Hand and Zhang say such effects are gone since 2003.
- **Share counts are the lab's weakest filed figures**, and the market caps were
  being repaired this week.
- **A clear result would not settle it.** About one in three would be luck, and the
  FDR step would very likely turn it down.

### 7. The plain answer, and the options

**At realistic sizes, no. No remaining workstream has a fair chance of a clear
result on these months.** The bars are not the reason alone. An effect of 0.01,
which is what the papers' large-stock figures come to after their usual decay,
needs far more months than there are:

| True IC | Months for an even chance, filed figures, Tier A | The same for a price signal |
|---|---|---|
| 0.01 | 621 (52 years) | 1,481 |
| 0.015 | 276 (23 years) | 658 |
| 0.02 | 155 (13 years) | 370 |
| 0.03 | 69 | 165 |

The options, each with what it costs. **None is proposed. The choice is the
owner's.**

| Option | What it is | What it costs | Section 6 |
|---|---|---|---|
| A. Stop testing single signals now | Phase 2 ends at 62 tests. The program reports that nothing is shown and why the months cannot show it | No test. The questions stay open. The watchlist's one written rule is still owed | No change. The program's plan (Sections 5 and 7) is the owner's to cut short |
| B. One idea | Net share issuance alone, registered and run once | 1 test. 9% if the effect has shrunk as usual, 51% if not at all, 1.3% if there is none. A "not shown" would say little | No change. A workstream of one entry has no combination; that is a rule of 24 Dec, not of Section 6 |
| C. A short list across workstreams | The ideas with an expected IC of 0.01 or more at Tier A: seven of them, from WS-07, WS-01 and WS-04 | 7 or 8 tests. About 9% to 34% for at least one, and about 9% with no effect at all (arithmetic on the result's rows, not the script's) | No change. Section 7 groups ideas by workstream, and it is not frozen |
| D. One whole workstream | WS-07, or WS-01 | 7 or 9 tests, and a session or two. 9% to 23%, or 5% to 25% | No change |
| E. Wait for months | Each month adds one. An effect of 0.02 from filed figures needs 155 | Years. And the months from June 2024 are the lockbox | **Needs 6.3 changed** to use lockbox months for anything but Phase 3's one run |
| F. A longer history | Prices before 2016, with the companies that left | **Source:** the lab's free price history starts on 4 January 2016, and the methods note names no free source before it. Even back to 2009 gives about 185 months | **Needs 6.3 changed** (the splits), and a source that is not known to be free |
| G. Stop after a set number | Fix now how many more entries the program will run, and which | The owner's rule. It caps the FDR step's cost | No change |

Two things would raise the chances and are **not** free, so they are named and not
proposed: judging a combination at Tier A's bar, and counting the longer holds in a
tier's rule. Both are Section 6.4.

### 8. What was read, and what could not be confirmed

- **Read by the writer:** `RULES.md`; `PROGRAM.md` Sections 1 to 11.2; report 02a
  and its script; the newest hand-over on `lead/returns` (`e54a914`); the findings
  of WS-06 and WS-02 in their main parts and the reviews' bottom lines; the tiers
  and expected sizes in the two registry files; the two notes on papers opened again.
- **Read by subagents, one note each, whole:** the 15 literature notes and
  `methods.md`. Each also looked its main papers up again. Their hand-backs are
  claims: the list's ratings were read again by the writer from the list itself, and
  the figures used are marked "confirmed" in the table of ideas only where a page
  was seen in this session.
- **Not confirmed:** any figure among large stocks after publication, for almost
  every idea (the exceptions are named above); research spending's row; the
  dividend event figures; the cluster-buying figures; the main text paper's size
  facts; when listed stocks entered the free short-interest files; a free history of
  analyst ratings; the grouping behind two figures. Green, Hand and Zhang was read
  in its abstract alone.
- **Found to differ from a note:** the earnings note quotes an earlier version of
  Hou, Xue and Zhang (0.74 where the published table has 0.70); the short-interest
  note offers an equal-weighted 0.79% as large-stock evidence; the insiders note
  reads "no significant difference by size" where the paper's large firms show
  nothing.

### 9. What this note assumes, in one place

- The conversion from a spread to an IC (8% and 10% across stocks).
- A halving for size where a source has all stocks only.
- The same case in the S&P 400 as in the S&P 500.
- The share of names flagged, for each yes-or-no idea.
- The wider spread for every family but filed figures.
- 0.3 for how alike a workstream's entries are.
- That each list of "main ideas" is what a workstream would register. A workstream
  designs its own list, and adds ten ideas of its own.
- That months are independent. Report 02a found that drawing the recorded months in
  blocks lowers a price signal's chance by up to 8 points.
