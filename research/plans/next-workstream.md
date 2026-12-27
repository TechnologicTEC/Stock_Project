# Which workstream next, if any

Written 27 Dec 2026, from 2:25pm NZ (from the clock), on branch
`lead/next-workstream`. **A planning note: it decides nothing, runs nothing and
changes no rule or bar.** The method is `research/plans/next-workstream-method.md`,
committed at `346c58e` before any literature note was read; its Section 5a was added
before any chance was worked out. Every chance below is in
`research/workstreams/phase_2/results/next_workstream_chances.json`, made by
`next_workstream_chances.py` from `next_workstream_ideas.csv`, which was committed
before the script was run. No return was read.

**Corrected the same day, after its review** (part 10 says what the review found
and what was done). The script was run a second time; the first run's result is
kept as `next_workstream_chances_run1.json`. Every figure below is the second
run's unless it says otherwise. Where the first words were wrong they are replaced,
and part 10 names each.

Each statement is one of three kinds. **Source**: what a paper or a file says.
**Worked out**: arithmetic done here. **Assumed**: a choice no source settles.

## The answer

1. **No remaining workstream has a fair chance of a clear result on these 101
   months, at the sizes it is reasonable to expect.** (Worked out, on the
   assumptions listed in part 9.) A fair chance was set, before any figure, at one
   in two. No workstream's best single entry is above 9%. Counting its entries as
   independent, the best reaches 32% (WS-01). On the lab's own conversion, which the
   method's rule does not use, those figures are 19% and 54%: the one place a figure
   passes one half, and it counts eight valuation ratios as eight separate chances.
2. **The figures do not choose between WS-01 (valuation), WS-04 (earnings) and
   WS-07 (investment, issuance).** The first run put WS-07 first. The corrected run
   puts WS-01 first, then WS-04 and WS-07. Each has a best entry at 9%. WS-03
   (debt) is behind them. The other six cannot be told apart: each is under 6%.
   What does separate the three is in part 6: the data, how many ideas are close to
   a result already seen, and what happens if nothing has shrunk.
3. **A clear result would be weak evidence.** With no effect at all, one of the
   three would still show at least one "clears both bars" 4% to 8% of the time,
   against 24% to 32% at best with the expected effects. How many clear results
   would be luck depends on how likely the effects are to be there at all, which
   nobody knows. (Worked out.)
4. **Nothing is likely to pass the FDR step.** A lone discovery needs a t of about
   3.3 after any of these workstreams. No workstream gets one through more than
   about 6% of the time. (Worked out.)
5. **The picture changes only if the effects have not shrunk since the papers.**
   If each idea were as large today as in its paper's own test among large stocks
   (the high case), the three would give a clear result 22% to 73% of the time.
   Only WS-07 has a single entry with an even chance then: net share issuance, at
   51%. That is what running any of them would really test.
6. **The honest options are at the end.** The cheapest that keeps the question
   open is a short list: one idea, or a handful, each chosen before it is run. None
   of the options needs Section 6 changed but two, which are named there.

## The workstreams, in one table

"At least one clear result" is the chance that at least one entry clears its
tier's bars in the S&P 500. The first figure is the best single entry's; the second
takes the entries as independent. The truth lies between. All are worked out.

| Rank | Workstream | Ideas counted, tests added | Data | At least one clear result: expected sizes | The same with no effect at all | The same if nothing has shrunk | Through the FDR step, expected sizes |
|---|---|---|---|---|---|---|---|
| 1 to 3, not separable | WS-01 Valuation | 8, 9 | The lab has all 8 | 9% to 32% | 8% | 22% to 73% | 6% at most |
| | WS-04 Earnings | 6, 7 | 1 ready; 5 need a request | 9% to 24% | 4% | 22% to 64% | 6% at most |
| | WS-07 Investment, issuance | 6, 7 | The lab has all 6 | 9% to 24% | 7% | 51% to 73% | 4% at most |
| 4 | WS-03 Debt | 10, 11 | The lab has all 10 | 4% to 20% | 9% | 9% to 42% | 2% at most |
| 5 to 10 | WS-05 Analysts | 1, 1 | A pull; no free history is confirmed | 5% | 1% | 5% | under 1% |
| | WS-11 Short interest | 4, 5 | A pull; 29 months at most for three | 2% to 4% | 2% | 3% to 8% | 1% |
| | WS-13 Events | 2, 3 | 1 ready; 1 needs a request | 3% | 2% | 3% | under 1% |
| | WS-10 News, attention | 7, 8 | Pulls from new sources | 1% to 2% | 1% | 2% to 5% | 2% |
| | WS-09 Text | 7, 8 | A large pull of filings | 1% to 2% | 1% | 4% to 8% | 1% |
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
| Central ("expected") | The paper's large-stock figure, cut by 58% on its years before publication | 0.005 to 0.015 |
| High ("nothing has shrunk") | The paper's large-stock figure as it stands | 0.01 to 0.035 |

**The conversion did not come out as hoped, and this matters.** The method was to
read the spread that goes with an IC from the lab's own 21 recorded reports, if
they lay near a line. They do not: the correlation is 0.62 in the S&P 500 and 0.50
in the S&P 400, under the 0.8 set beforehand. So, as the method said, **the
conversion is assumed**: stocks' monthly returns spread 8% apart in the S&P 500 and
10% in the S&P 400. The lab's own slope, loose as it is, points to a smaller
spread across stocks (about 5.6%). If that were right, every IC here would be about
1.4 times larger. The script was run once more that way
(`next_workstream_chances_labs_slope.json`). The best single entry's expected
chance is then 19% and not 9%, and the count that takes entries as independent
reaches 54% for WS-01, 47% for WS-04 and 41% for WS-07. **So the main answer leans
on this one assumption more than on any other.**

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
| 0.015 | 19% | 3.5% | 9% | 1% |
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
| Low growth of capital spending | 0.46 (t 3.76) | B: the list calls the one-year version indirect | 0.01, 0.015 | 1%, 4% | 83% |
| Research spending over market value | 0.70 (t 2.75), not confirmed | A | 0.015, 0.025 | 9%, 22% | 84% |
| No dividend cut; a dividend begun (two flags) | Event studies; about 1 name in 100 flagged (assumed) | A | 0, 0.005 | 1%, 3% each | 50% |
| The combination | | B | 0.010, 0.023 | 0.5%, 3.5% | |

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
| Earnings yield; book-to-market; sales-to-price | 0.44, 0.54, 0.50 | A | 0.01, 0.015, 0.01; then 0.015 to 0.02 | 5%, 9%, 5%; then 9% to 15% | 75% to 84% |
| Cheapness inside the industry | 0.19 in the largest fifth, not significant (Golubov and Konstantinidi 2019) | B | 0.005, 0.005 | 0.2% | 63% |
| Cheap and profitable together | 0.62, thirds of the 500 largest (Novy-Marx 2013) | B | 0.015, 0.035 | 1%, 13% | 84% |
| The combination | | B | 0.017, 0.033 | 1.5%, 10% | |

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
| Return around the last announcement | 0.70 (t 5.45) | A | 0.015, 0.025 | 9%, 22% | A request: announcement days |
| Earnings surprise against own past | 0.46 (t 3.48) | A | 0.01, 0.015 | 9%, 19% | A request: more than a year of quarters |
| Revenue surprise | 0.32 (t 2.28) | A | 0.005, 0.01 | 4%, 9% | The same |
| Earnings acceleration | 0.90, equal weights (a draft) | B | 0.005, 0.015 | 0.3%, 4% | The same |
| A year's change in return on equity | 0.75 (t 5.53) | B | 0.01, 0.025 | 1%, 18% | The lab has it |
| Expected to report next month | 0.61, a flag (Frazzini and Lamont 2007) | B | 0.015, 0.035 | 1%, 13% | A request: announcement days |
| The combination | | B | 0.015, 0.032 | 1%, 10% | |

- **Source.** Martineau (2022): for large stocks, drift after earnings has been
  "non-existent since 2006" (confirmed). So the low case is the likely one for the
  surprise ideas.
- **Close to what is seen.** The change in return on equity is near WS02-DGPA,
  whose S&P 400 result came out on the wrong side.
- **Limits.** The lab reads annual and quarterly reports, not the press release
  that comes first, so the announcement day is not in its tables. The lab's saved
  filing lists hold form and item codes (`research/lab/deals.py` reads them), so
  the days are probably on disk. It is still a request. The data folder was not
  opened. The announcement return is taken at a price signal's spread, which is an
  assumption: at a filed figure's spread its chance would be 19% and not 9%.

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
| WS-01 | 0.023, 0.017, 0.013 | 1.5%, 10% |
| WS-04 | 0.020, 0.015, 0.012 | 1%, 10% |
| WS-07 | 0.013, 0.010, 0.008 | 0.5%, 3.5% |
| WS-03 | 0.009, 0.007, 0.005 | 0.3%, 1% |

**At the expected sizes, in no workstream does the combination have a better
chance than the best single entry.** (If nothing has shrunk and the members are
only 0.1 alike, WS-01's and WS-04's combinations edge past their best entry.) Averaging lifts the IC above a typical member's, though not above the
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
least one clear result at the expected sizes, entries taken as independent. **It is
not robust, and this note no longer names a first choice on it.**

| Reading | The first four, in order |
|---|---|
| The first run, before the review | WS-07, WS-01, WS-04, WS-03 |
| The corrected run | WS-01, WS-04, WS-07, WS-03 |
| The corrected run, without the ideas close to a row already seen | WS-04, WS-07, WS-01, WS-03 |
| The corrected run, by the tier rule as first committed | WS-04 first, at 9% to 14%; every other under 7% |

- In the corrected run WS-01 has 32%, and WS-04 and WS-07 24% each. All three have
  a best entry at 9%.
- WS-01's eight points come from holding six Tier A ratios that are much alike. The
  count takes them as six separate chances.
- The 9% itself leans on an assumption: a signal from filed figures is taken as
  calmer (0.111) than one with a price in it (0.171). WS-02's own entries ran from
  6% to 14% at the same true IC.
- **Section 5a of the method, written after the papers' figures were known, decides
  much of the order.** By the tier rule as first committed almost every idea is
  Tier B. Without the ideas close to a row already seen, WS-04 is 9% to 23%, WS-07
  9% to 21%, WS-03 4% to 20% and WS-01 5% to 16%.

**What does separate the three.**

| | WS-01 | WS-04 | WS-07 |
|---|---|---|---|
| Ideas on figures the lab already hands over | 8 of 8 | 1 of 6 | 6 of 6 |
| Ideas that would go to the owner first, as close to a result already seen | 4 | 1 | 1 |
| The chance of a clear result with no effect at all | 8% | 4% | 7% |
| The best single entry if nothing has shrunk | 22% | 22% | 51% |

**The best case for WS-01, the corrected run's first.** It has the most Tier A
ideas, all on data the lab has. Valuation is the site's front-runner, so even a
null says something about the site. Three of its ideas are not parts of the site's
own factor. **The case against it.** Half its ideas would go to the owner first,
and without them it is 5% to 16%. Its ratios are much alike, so its true chance is
near the 9%. The incremental row would cost it most, since valuation is one of the
four controls. Book-to-market is weak among the largest stocks.

**The best case for WS-07, the first run's first.**

- It holds an idea that a source finds among big stocks by name: net share
  issuance. Its t in Hou, Xue and Zhang (4.47) is the highest of any Tier A idea on
  figures the lab already hands over.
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
- **A clear result would not settle it.** With no effect at all a clear result
  still comes 7% of the time, and the FDR step would very likely turn a true one down.
- **The same arithmetic on the notes' own figures points lower.** Net share
  issuance is 0.86 in its paper's years and 0.64 over 1967 to 2016, which leaves
  about 0.17 a month for the years outside the paper's (the review's sum, made
  again here). That is under the 0.30 the expected case uses.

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
| B. One idea | Net share issuance alone, registered and run once | 1 test. 9% if the effect has shrunk as usual, 51% if not at all, 1.3% if there is none. A "not shown" would say little | No change to Section 6. But `RULES.md` has every new workstream register a combination entry, so one idea alone needs the owner's ruling |
| C. A short list across workstreams | The ideas with an expected IC of 0.01 or more at Tier A: ten of them, from WS-01, WS-04 and WS-07 | 13 tests: the ten, and a combination entry for each of three registry files. 9% to 52% for at least one, and 12% with no effect at all (arithmetic on the result's rows, not the script's). The 52% counts six valuation ratios as separate chances | No change to Section 6. It needs a ruling on how entries from three workstreams are filed |
| D. One whole workstream | WS-01, WS-04 or WS-07 | 9, 7 or 7 tests, and a session or two. 9% to 32%, or 9% to 24% | No change |
| E. Wait for months | Each month adds one. An effect of 0.02 from filed figures needs 155 | Years. And the months from June 2024 are the lockbox | **Needs 6.3 changed** to use lockbox months for anything but Phase 3's one run |
| F. A longer history | Prices before 2016, with the companies that left | **Source:** the lab's free price history starts on 4 January 2016, and the methods note names no free source before it. Even back to 2009 gives about 185 months, and in 2012 only 37% of names had all three fundamental factors (Section 6.3) | **Needs 6.3 changed** (the splits), and a source that is not known to be free |
| G. Stop after a set number | Fix now how many more entries the program will run, and which | The owner's rule. It caps the FDR step's cost | No change |
| H. Measure the decay before spending a test | Read each idea's published long-short returns for the years after its publication, from the open data `PROGRAM.md` names (Chen and Zimmermann's), and set the expected sizes from that | No lab test. But it is a look at returns inside the test window: an idea read this way has in part been seen. So it needs the owner's word, and the definitions registered first | No change |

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
- That the decay after publication is the average one, 58%, for every idea.

### 10. What the review found, and what was done (27 Dec 2026)

A subagent that did not write this note was told to prove the ranking wrong. It made
18 rows' sizes and chances again, and all ten workstreams' figures, and found them
equal to the result file. Its seven points, each checked here against its source:

| The review's point | Checked against | What was done |
|---|---|---|
| 1. One cut of 58% for every idea double counts: the source's years are mostly after publication for the older ideas. And the notes hold some ideas' own figures outside their paper's years | `ws-07-capital.md`, lines 182 to 183; the list's years of publication | **Stands.** The cut now falls on the years before publication alone (method, Section 5b), and the script was run again. The sums from the notes' own figures are named in part 6 and not used in the rank: they rest on 7 to 16 years each |
| 2. "The method puts WS-07 first" is not supported. Three orders are in the result and WS-07 leads one; Section 5a decides the order | The result's `ranking`; the first run | **Stands.** The answer no longer names a first choice. Part 6 gives the orders and says what Section 5a changed |
| 3. "9% against 5%" rests on the assumed spread by family | Report 02a, line 90; `findings/ws_02.md` | **Stands.** Said in part 6 and under WS-04 |
| 4. Growth of capital spending over one year is not Tier A | The list itself: `grcapx1y`, "indirect" | **Stands.** The row is Tier B, and the script was run again |
| 5. "No fair chance" survives, but several figures are "slim" and not "poor", and it rests on assumptions | The run on the lab's own slope | **Stands.** The answer gives both conversions and names the one figure above one half |
| 6. Options B and C need a ruling; C is 10 tests or more; F ignores how thin the early filings are; an option is missing | `RULES.md`, "the combination entry"; Section 6.3 | **Stands.** The table is corrected, and option H is added with its cost |
| 7. Words: "one in three would be luck"; "the one idea"; "in no workstream"; three printed figures; the filing lists | The result file; `research/lab/deals.py` | **Stands.** Each is corrected |

- **Not taken up:** the review's own most favourable case (a cut prorated to each
  idea's years, unrounded, on the lab's slope) gives ceilings of 44% to 49% and no
  best entry above 21%. The corrected run and the run on the lab's slope bracket it.
- **Not done by the review, and still open:** Hou, Xue and Zhang's own table was
  not opened by it; the S&P 400 figures were not checked; no source was found for
  the spread across stocks.
- **One slip in making this note:** eight small corrections to the first draft
  were made with a one-line script and not with the file tools, against the rule.
  The file was checked whole afterwards (357 lines, every change in place).
