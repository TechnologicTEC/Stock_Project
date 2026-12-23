# WS-06: Price-based signals — red-team review

Written 23 Dec 2026, the last check finishing at 10:39pm NZ. By a red-team
session that did not produce the work (`research/PROGRAM.md`, Section 11.3).
Reviewed: `research/findings/ws_06.md`, `research/registry/ws_06.yaml`,
`research/workstreams/ws_06/`, `research/lab/features/ws_06/` and
`tests/research/ws_06/`, on branch `research/ws-06-price` at `cfbb927`.

The harness was not run. No return was computed or read: every check here is
made on closes, on the 26 committed reports, or on git. No month from June 2024
on was asked for. Nothing in the workstream's files was changed.

## Bottom line

- **No mistake was found that would hide a real signal.** All 13 features were
  written again from the registry's words alone, before the workstream's code
  was opened. They give the same values: 1,039,573 name-months in the two
  indexes, none apart, none with a value in one version only.
- **WS06-SEASON reads the right month, with the right sign.** For the hold
  entered on 1 June 2020 it is the return from 31 May 2019 to 28 June 2019.
- **The 13 verdicts stand.** Every headline, t, Student's bar and split sign
  comes back from the saved months. No headline reaches even its Student's bar.
- **The process is clean in git.** Each definition, tier, sign and seed was
  committed before its run, and nothing changed after a result.
- **The main reason a real signal could be missed is low power, and the report
  understates it** (issue 1). If a signal's true rank IC were 0.03, an entry
  would clear its own tier's bars 4% to 36% of the time.
- **Four things in the report or the registry need putting right** (issues 2 to
  5), and seven smaller records. None can change a verdict or the
  recommendation.

Issues: 0 high, 4 medium, 8 low.

## How severity is used here

- **High**: could change a verdict or the recommendation for production.
- **Medium**: a figure or a sentence in the findings report or the registry is
  wrong, or says more than its evidence.
- **Low**: a record to put right or a limit to state. Nothing a reader
  concludes changes.

## The issues

### 1. Medium: the report understates how little these tests could see

**Where.** Findings, line 5 ("a small effect would not be seen") and line 661
("a t of 2 then needs a mean IC of about 0.024 for a signal as calm as the
score, and 0.043 for one as jumpy as momentum").

**Evidence.** That estimate was made before any run, from two assumed spreads.
The entries' own months are now recorded, and none of the 13 is as calm as the
score: their month-to-month spreads are 0.132 to 0.263, 0.171 in the middle.
From each entry's own spread, months and bars
(`research/reviews/ws_06/results/power_check.json`, under `each`, `ws06s_words`):

| | Lowest of the 13 | Highest of the 13 |
|---|---|---|
| Mean IC at which the t would be 2 | 0.026 (REVIND) | 0.056 (LOWVOL) |
| Mean IC at which the t would reach the entry's own bars | 0.036 (SEASON) | 0.075 (RESMOM) |
| True IC needed for an 80% chance of clearing them | 0.049 (SEASON) | 0.097 (RESMOM) |

| Chance of clearing its own tier's bars | The 5 tier A entries | The 8 tier B entries |
|---|---|---|
| if the true IC is 0.03 | 14% to 36% | 4% to 16% |
| if the true IC is 0.05 | 35% to 81% | 17% to 69% |

So the report's 0.024 is below what any entry needed, and its range stops below
what 4 of the 13 needed for a t of 2. "A small effect would not be seen" is
true, and an effect that is not small would mostly not be seen either. Report
02a ("What the bars would miss") says the same, and its figures come back
(part 6 below).

**What would resolve it.** In "Risks", replace the estimate made before the
runs with the entries' own figures. In the bottom line, say that a signal of
the size the papers find would mostly read "not shown" here. The notes headed
"Why it may have failed" are the template's; one line could say that at this
power "not shown" needs no reason.

### 2. Medium: WS06-STEADY gives equal names unequal values, and some of its figures follow rounding

**Where.** `research/lab/features/ws_06/steady.py`, `up_less_down`. Findings,
line 594 (74 of 88 and 67 of 88 months) and line 605 ("their fifths, top fifth
and turnover partly follow the alphabet"). Registry, WS06-STEADY's test plan
("Many names can share a value, so a fifth can be cut by ticker").

**Evidence.** The value is the share of up days less the share of down days
over 231 steps. The code works out `ups / 231 - downs / 231`. In floating
point that is not always the same number for two names with the same ups less
downs: `120 / 231 - 100 / 231` is 0.08658008658008653 and `121 / 231 -
101 / 231` is 0.08658008658008659, though both are 20 / 231. The harness ranks
those two names apart, by a difference in the 17th digit.

Measured on closes (`steady_ties_sp500.json`, `steady_ties_sp400.json`), with
the red team's version, `(ups - downs) / 231`, as the exact one:

| | S&P 500 | S&P 400 |
|---|---|---|
| Largest difference between the two versions' values | 8.3e-17 | 8.3e-17 |
| Different values in a month, middle month: exact / the workstream's | 73 / 115 | 68 / 118 |
| Name-months whose rank differs between the two | 74% | 77% |
| Correlation of the two versions' ranks, lowest month | 0.99978 | 0.99971 |
| Most the mean rank IC could differ, whatever the returns were | 0.017 | 0.019 |
| Months in which equal values cross the top fifth's edge: exact / the report's | 80 / 74 of 88 | 77 / 68 of 88 |
| Months whose top-fifth turnover differs from the report's | 40 of 87 | 39 of 87 |

The last two rows are from `tie_to_reports_sp500.json` and `_sp400.json`.
"The report's" count there is the one each report file holds beside its
turnover, on the names with a value. The findings report prints 67 for the
S&P 400, which is the count on the names that also have a return.

**What it does not change.** The verdict. The headline is +0.0054 (t +0.27).
To reach its bars the mean IC would have to be 0.064. The most the rounding
could move it is 0.017, and that ceiling would need the rounding to line up
with the returns in every month. The S&P 400's "clears both bars at 5%: no"
cannot change either (it needs 0.038; +0.0063 and a ceiling of 0.019).

**What it does touch.** The rows judged by their sign are all inside the
ceiling: +0.0025, +0.0107 and +0.0060 in the S&P 500, and the S&P 400's
headline, +0.0063. So their "yes" cannot be vouched for from closes alone. The
fifths, the top fifth, the turnover (21% and 23%) and the count of months with
ties are computed on an order that partly follows rounding, not the alphabet.
The list's own script has the same line (`candidate_shapes.py`, line 116), so
the check of the features against it could not see this, and no test asks
whether two such names share a value.

**What would resolve it.** State it in the findings report as a known limit of
WS06-STEADY, with the ceiling, and correct the sentence on the alphabet and the
two counts. A change to the feature is a change after a result: it needs the
lead's word and a run again, and at t +0.27 it is not worth one. A later
feature built from counts should take the difference of the counts first.

### 3. Medium: the reason given for WS06-MACD rests on another quantity

**Where.** Findings, line 418. Also the registry's prior evidence for
WS06-MACD, `CANDIDATES.md` line 156, and `research/literature/ws-06-additions.md`
line 48.

**Evidence.** The 2018 draft of Avramov, Kaplanski and Subrahmanyam was opened
for this review. Its Appendix A defines MACD as the nine-day exponential
average of the difference between the 26-day and 12-day averages of price.
That is the signal line, not scaled by price. WS06-MACD is the line less its
signal line, over price. The t of 1.63 (Appendix B) is one of 24 control slopes
in one regression, so it does not say what the variable does alone. The
sentence "That fits a signal with little in it at this hold" has no support.

**What would resolve it.** Say what the report says of WS06-RSI and WS06-BOLL:
no paper read tests this rule. The registry's text was written before the run
and is not rewritten: a dated line beside it would carry the correction.

### 4. Medium: four other reasons are one-sided, or wider than their paper

A citation check was made against the papers' own text. Each paper exists and
every DOI in "Papers cited" points to the paper named. Every figure quoted from
Hou, Xue and Zhang (2020) matches in size and t. These four sentences say more
than the paper:

| Entry, line | What the report says | What the paper has |
|---|---|---|
| WS06-HIGH52, 227 | Hou, Xue and Zhang find 0.13% a month (t 0.38); Barroso and Wang find momentum takes in the effect | True at a one-month hold. At a six-month hold the same paper's row is significant (0.56%, t 2.01), and George and Hwang hold for six months. Barroso and Wang also find the effect is not taken in once conditions are allowed for |
| WS06-REVIND, 266 | Both papers find reversal inside industries among large, liquid stocks | Hameed and Mian do. What Da, Liu and Schaumburg show in the largest, most liquid group is what is left after cash-flow news is taken out |
| WS06-INDMOM, 305 | It "holds with large companies carrying the weight" | The weights are by size inside an industry only. The industries are then averaged equally, with financials left out |
| WS06-LOWVOL, 153 | Novy-Marx finds most of the effect is in return for the risk taken | The two figures are the paper's. Its stated finding is that size, profitability and value explain the effect |

The reviewer did not open these four papers again: the rows are as the citation
check reports them, with its links. The reviewer did confirm the points that the
workstream's own notes carry (issue 5).

**What would resolve it.** Reword each sentence to the paper's scope. For
WS06-HIGH52, add the six-month row and the hold length: the entry tests one
month, which is not the published design.

### 5. Low: three figures of prior evidence in the registry are of another strategy or drop a condition

| Entry | The registry says | The source, and the workstream's own note |
|---|---|---|
| WS06-REV1M | Jegadeesh (1990), 2.49% a month between the extreme tenths | 2.49% is the strategy ranked on regression forecasts, in abnormal returns. Ranking on last month's return alone gives 1.99%. `ws-06-price.md`, lines 188 and 189, says so |
| WS06-INDMOM | Monthly industry momentum loses 0.29% a month after costs | That is for ranking on one month, at 90% turnover (`ws-06-price.md`, line 163). This entry reads six months and replaces 36% of its top fifth a month |
| WS06-LOWVOL | Profitability and value explain it, "which are both controls here" | The paper needs size as well (`ws-06-additions.md`, line 77). The four controls hold no size |

WS06-STEADY's "4.92% over six months among large stocks" is the gap in momentum
profit between the two kinds of stock, not momentum itself: the note has it
right and the registry's wording can be read either way.

No verdict reads these fields. **What would resolve it:** a dated correction
line in the registry or the literature note. The registered text stays.

### 6. Low: "differ from their papers in ways given above" is not complete

**Where.** Findings, line 664, and line 618.

- WS06-LOWVOL: only the difference from Hou, Xue and Zhang's one month is
  given. Baker, Bradley and Wurgler, the paper named as its source, use up to
  60 months of monthly returns (`ws-06-price.md`, line 257).
- WS06-INDMOM: its equal weights inside the index are in the registry and not
  in the report.
- Every entry: a signal is read at the close of the last market day of a
  month, and the hold is entered at the close of the next market day. That is
  the protocol (Section 6.1), and it is right for a bot. The papers hold from
  the month end. For the fast signals (WS06-REV1M, WS06-REVIND, WS06-RSI,
  WS06-BOLL, WS06-MACD) the day in between may carry part of a published
  effect. The report does not say so. Its size cannot be measured without
  returns and was not measured.
- Line 618 says the figures quoted from papers are copied from
  `ws-06-additions.md`. That holds for every number. What is said of Barroso
  and Wang is in `ws-06-price.md`.

**What would resolve it.** Three lines in "Risks" and one word in line 618.

### 7. Low: WS06-REV1M's records are thinner than the other 12

- Its values were checked against the list's definition on four S&P 500
  months, by the workstream's log, and no file of that check is saved. The
  other 12 have `features_match_*.json`. This review closes it: the blind
  version agrees on all 99 months in both indexes (49,475 and 39,572
  name-months).
- It ran before the lab's changes of 23 Dec (engine tree `a438fc0`, the other
  24 reports `975364f`). Its two reports have no count of ties and no list of
  the lab's tables. The lead's baseline of that day says no figure moved; that
  was not checked again here.
- The Coverage table reads "not in the report" for its ties. From the same
  values the count is 0 of 99 months in both indexes
  (`tie_to_reports_*.json`).

**What would resolve it.** Nothing more is needed. The count of 0 can go into
the table with this file named.

### 8. Low: the registry's comment on where the definitions were fixed says a little too much

The comment at the head of the 12 says each definition "is the one
CANDIDATES.md and candidate_shapes.py were committed with (ff94a20 and
c2ce773)". That is true of the two together. The list's rows are one line
each. The details (n - 1 or n, 253 closes, how RSI and MACD are started, 231
steps, the regressions' constant, SPY's total-return closes) were fixed by the
script's code at `c2ce773`, 11:00am, and first put into words at the
registration, 6:02pm. WS06-REV1M's result existed from 11:39am.

No value moved: the features equal that script to the last digit, and a second
reader of the registry's words gets the same values. The rough sizes and the
prior evidence of the 12 were also written after WS06-REV1M's result, and three
entries say so. **What would resolve it:** one sentence saying that the code
fixed the details.

### 9. Low: WS06-LOWVOL's reference names a paper with another window

The report lists this entry's tier as a place for a red team. It is settled on
`main` since: "Another window than the list's keeps the tier only if a paper
uses that window, and the entry cites it" (`research/RULES.md`, "How a tier is
read off the list"). The year of days is Novy-Marx's (2016), which the entry
cites under prior evidence. Its `reference` field names Baker, Bradley and
Wurgler, whose window is up to 60 months. No verdict turns on it: at t +0.45
the headline clears at neither tier. **What would resolve it:** name
Novy-Marx (2016) beside the reference, by a dated line.

### 10. Low: the largest |t| among the judged rows is not in the findings report

WS06-SEASON is on the unpredicted side almost everywhere outside validation:

| WS06-SEASON, 21 trading days | S&P 500 | S&P 400 |
|---|---|---|
| Headline t | -1.21 | -2.09 (Student's bar 1.99, noise bar 2.18) |
| Discovery, 57 months, t | -2.00 | -2.94 |
| Validation, 31 months, t | +0.60 | +0.35 |
| Incremental t | -1.41 | -3.18 |

The report prints the means and the S&P 500's t. Among the 104 headline, split
and incremental rows of the 26 reports, the four largest |t| are these four of
WS06-SEASON's; the next is 1.69. The S&P 400's incremental t of -3.18 is the
largest and is not printed. These are figures with no verdict, on the side
that promotes nothing, among 13 entries with many rows each, and validation
has the other sign. The feature is not at fault: its month and sign were
checked three ways (part 1).

**What would resolve it.** One line under WS06-SEASON that names the figures as
having no verdict. A test of "the same month a year before reverses" would be
a new idea: its own entry, and months not yet seen.

### 11. Low: report 02a, the power estimate

Not the workstream's document. Its main table comes back (part 6). Three
things for its author:

- Three cells of the table "A calmer signal" are one off in the last digit.
  Its own result file gives valuation 15.467% and 33.451%, which round to 15%
  and 33%; the report prints 16% and 34%. Growth's spread is 0.14247, which
  rounds to 0.142; the report prints 0.143.
- "23% by the recorded months" depends on the block: 23.6% with blocks of 6,
  25.9% with 3, 25.1% with 12, 25.0% with blocks of random length. "23% to
  26%" is safer.
- It guesses that the gap between its two columns comes from a good month
  being followed a little more often by a bad one, and says this was not
  tested. It is supported: resampling the months one at a time, which keeps
  their shape and drops their order, gives back the formula's figure (31.0%
  against 30.8% at 0.03, tier A).

### 12. Low: what cannot be made again from what the reports save

Stated so that nobody takes these as checked. All were compared with the
stored figure only.

- Every noise bar and its interval: the noise features' t values are not
  saved. No headline depends on one, since none reaches its Student's bar. Two
  of the four longer-hold rows clear narrowly: WS06-MACD in the S&P 400 at 63
  days (|t| 2.110, noise bar 2.071, its interval 2.014 to 2.149) and
  WS06-SEASON in the S&P 500 at 126 days (|t| 2.232, the interval's top 2.232).
- All 13 inputs to the FDR step: in each the share of noise is the larger of
  the two figures, so the printed p is never the Student's p. Only "the larger
  of the two" could be confirmed. Four of them would print 0.0001 higher by
  rounding half up; nothing turns on it.
- The price-only mean IC, the fifths, the top fifth over the index and over
  SPY, the means in up and down markets, and the known-factor rows: only
  averages are saved.

## What was checked and found right

### Part 1. The features

**How.** `research/reviews/ws_06/blind_features.py` holds the 13, written from
the registry's words. It was committed at `1b10198` with the rule of the
comparison, before `research/lab/features/ws_06/`, the definitions in
`candidate_shapes.py` or the tests were opened. `compare_features.py` then
handed both versions the lab's own panel for every member of each index in
each of the 101 months.

**The rule, written first.** The two agree in a month when the same names have
a value and every value is within 1e-9 x max(1, |value|).

| Entry | Months with a value | S&P 500: name-months, apart | S&P 400: name-months, apart | Largest difference |
|---|---|---|---|---|
| WS06-REV1M | 99 | 49,475, 0 | 39,572, 0 | 0 |
| WS06-LOWVOL | 88 | 43,724, 0 | 34,871, 0 | 2.8e-17 |
| WS06-SEASON | 88 | 43,724, 0 | 34,871, 0 | 0 |
| WS06-HIGH52 | 88 | 43,724, 0 | 34,871, 0 | 0 |
| WS06-REVIND | 99 | 43,422, 0 | 32,240, 0 | 1.1e-16 |
| WS06-INDMOM | 94 | 41,160, 0 | 30,382, 0 | 2.2e-16 |
| WS06-GOLDEN | 91 | 45,283, 0 | 36,141, 0 | 0 |
| WS06-RSI | 96 | 47,896, 0 | 38,277, 0 | 0 |
| WS06-MACD | 96 | 47,896, 0 | 38,277, 0 | 0 |
| WS06-BOLL | 99 | 49,487, 0 | 39,585, 0 | 0 |
| WS06-LOWIVOL | 100 | 49,998, 0 | 39,993, 0 | 2.8e-17 |
| WS06-STEADY | 88 | 43,724, 0 | 34,871, 0 | 8.3e-17 |
| WS06-RESMOM | 64 | 31,424, 0 | 24,685, 0 | 2.8e-14 |

All 1,190 entry-months agree in each index. No name has a value in one version
only. The first month with a value is the same in both versions for every
entry, and is the one the registry gives
(`compare_features_sp500.json`, `compare_features_sp400.json`).

- **The sign.** Each of the red team's versions takes its sign from the
  registry's words. Equal values mean equal signs, for all 13.
- **The as-of day.** In all 101 months the scoring day is the market day
  before the entry day and falls in the calendar month before it. No name was
  handed a close dated after it.
- **Which stock each value belongs to.** Compared key by key: none apart.
- **WS06-SEASON's month.** The workstream's values agree with the registered
  reading in 88 of 88 months in each index. Against the same return one
  calendar month earlier, and one later, they agree in 0 months, with a mean
  rank correlation of -0.03. For the month entered on 1 June 2020 and scored
  on 29 May 2020, the two closes read are those of 28 June 2019 and 31 May
  2019: June 2019's return, a year before the month held.
- **Were the reports made on these values?** A report does not save its
  values. It does save, for each month, how many members had a value and how
  much of the top fifth was new. Both follow from the values alone.
  `tie_to_reports.py` works them out from the red team's values. For 12 of the
  13 entries in each index every month comes back exactly: the counts, the
  turnover (1,090 months in each index), and the months with ties. A wrong
  month, a turned sign or a value on the wrong name would change who is in the
  top fifth. The 13th is WS06-STEADY: its counts come back and its order does
  not (issue 2).
- **The code**, read after the comparison: every feature reads only what the
  view hands it, cut at the scoring day. Each is unchanged by a constant
  rescaling of a name's closes, so a later split cannot leak through a price
  level. SPY's series is read through its changes only. Every file in
  `research/lab/features/ws_06/` has one commit. The tests cover the scoring
  day, the 14-day rule, each window's shortest length, the industry of five
  and SEASON's month. One correctness fault: issue 2.

**Not checked here:** how the harness joins a value to its return, and the
returns themselves. That needs returns.

### Part 2. The numbers

`recompute_numbers.py` reads the 26 reports' saved months and writes the
formulas again; it does not import the harness's statistics. Stored against
recomputed, to 1e-9 (the largest gap is 2e-15):

- the headline's months, mean, spread, t, Student's bar at 5% and at 0.5%: 26
  of 26, and the verdict at the tier, 13 of 13;
- the discovery and validation means, t and signs: 26 of 26 each;
- the incremental row's mean, t and sign: 26 of 26;
- the 63 and 126-day rows on dates whose holds do not overlap: 52 of 52, and
  the same 4 clear both bars;
- the Student's p of each headline: 13 of 13;
- the sector-neutral and size-neutral means: 26 of 26 each.

The effective number of dates at 21 trading days is the number of months
(`research/lab/stats.py`, line 180), and the t is the mean over its standard
error on those months.

Of the findings report's figures, 996 cells and phrases were held against
these: 548 recomputed, 169 partly, 279 against a stored figure only. None
differs. The power check recomputed all 26 headline t values a second time,
separately, and they agree.

### Part 3. The process

From git. The full table of commits and times is the audit's; a sample of each
kind was checked again by the reviewer (every run commit, the registry at one
run commit, the history of the feature files and of the results folder).

- **Order.** WS06-REV1M was registered at 11:20am, built at 11:28am and run
  from 11:34am. The other 12 were registered together at 6:02pm, built at
  6:11pm, compared with the list's values at 6:19pm, and run one at a time
  from 6:22pm to 8:48pm, the S&P 500 before the S&P 400.
- **Each report names its commit.** All 26 are ancestors of the branch's head.
  At each, the working copy was clean, the entry read "pre-registered", and
  its definition, tier, sign and seed are today's.
- **Nothing changed after a result.** Across the registry file's history only
  status, result and report path ever change. No file in the results folder
  was ever modified, renamed or deleted. No definition row of `CANDIDATES.md`
  changed after its first commit.
- **The tiers.** WS06-REVIND and WS06-LOWIVOL went from A to B after
  WS06-REV1M's result existed. They moved under a rule recorded before that
  result (11:20am), and to the stricter bar. At t +0.92 and +0.71 neither
  would clear at tier A.
- **The seeds.** 6000101 to 6000113: distinct, in the workstream's range, in
  no other registry file, and the same in registry, report and record.
- **No test missing from the registry was found.** Only the two run scripts
  call the harness. `candidate_shapes.py` and `features_match.py` read closes
  and no return after the scoring day. The results folder holds 78 run files,
  2 of shapes and 4 of matches; no second record, no renamed run. The reflog
  shows no amend, reset or rebase after a run.
- **The lockbox.** All 26 reports run from 2016-01 to 2024-05. No date key is
  later. Holds that would cross into June 2024 are dropped: 2 months at 63
  trading days, 6 at 126, 11 at 252.
- **Paths and names.** The 43 commits of the workstream touch only its own
  paths, and hold no name, email or path of one computer.

**A limit.** Git cannot show a run whose files were deleted before a commit.
The clock leaves little room for one: on the branch, 2 to 3.5 minutes pass
between one run's files being committed and the next run's record, and a run
takes about 2.5 to 4.5 minutes from its record to its commit, after its own
start-up. It is evidence, not proof.

**Seen in passing, outside the branch.** One commit subject already on `main`
(`ba74e11`, made before the rule of 23 Dec) holds the owner's first name, as do
the six run files that `research/RULES.md` lists as kept.

### Part 4. The report's words

The claims were sorted against the evidence in
`research/reviews/ws_06/claim_ledger.json`: 28 claims, of which 16 are
supported, 10 are uncertain (wider than their evidence, or missing a
condition), 1 is unsupported (WS06-MACD's reason) and 1 is a recommendation.
The 11 that are not supported as written are issues 1, 3, 4, 5 and 6.

- **No conclusion rests on a row with no verdict.** The report says so of its
  price-only, sector-neutral and incremental figures, and keeps to it.
- **The S&P 400's "yes" for WS06-REVIND** is called what it is: a mean of
  +0.00005, in effect zero.
- **The four longer-hold rows are treated fairly.** With 52 rows held to bars
  at 5%, about 2.6 would clear by chance if the rows were independent; 4 do.
  The reports hold more that supports the caution. Each row is judged on one
  fixed starting month, and at the other starting months the same row has
  other signs:

  | Row | The fixed start | The other starts |
  |---|---|---|
  | WS06-SEASON, S&P 500, 126 days | -2.23 | +0.27, +1.81, +1.53, +2.38, -0.46 |
  | WS06-SEASON, S&P 400, 63 days | -2.73 | +1.30, +0.04 |
  | WS06-REVIND, S&P 400, 126 days | +2.59 | -0.21, -0.61, +0.48, -1.10, +0.14 |
  | WS06-MACD, S&P 400, 63 days | -2.11 | +0.74, +2.39 |

  So "wrong side" is no sign of a reversed effect, and the one row on the
  predicted side is no sign of an effect.
- **WS06-GOLDEN** says plainly that it does not test the live bot's rule.
- **"Rejected"** is explained as Section 6.4's word, and the report says it
  does not mean the idea is worth nothing.
- **Papers.** All 15 DOIs resolve to the paper named. Chen and Zimmermann's
  table (release v2.1.0, 331 signals, the hash the workstream recorded) gives
  each entry the name and rating the registry quotes, and its seasonality
  signal is the return of the same month a year before, as WS06-SEASON has it.
  Every figure quoted from Hou, Xue and Zhang matches. One paper (Han, Zhou
  and Zhu) was seen second-hand only. Several were read in a draft, as the report
  itself says of its own reading.

### Part 5. Its own list of places for a red team

| The place | What was found |
|---|---|
| The 4 longer-hold rows | Treated fairly (part 4) |
| The cut by ticker in WS06-INDMOM and WS06-STEADY | The rank IC gives equal values their average rank, so the cut cannot move it (`research/lab/stats.py`, `rank_ic`). WS06-INDMOM's counts of months with ties come back exactly: 92 of 94 and 91 of 94. WS06-STEADY's do not: issue 2 |
| Today's industry codes | 99.7% of the S&P 500's member months and 99.5% of the S&P 400's have a code, so a missing code leaves almost nobody out. 87.5% and 81.6% are in a two-digit group of 5 or more; the rest are names in small industries. A month has 26 to 30 such groups in the S&P 500 and 21 to 26 in the S&P 400, and the three largest hold about 30% of the covered names (`codes_coverage.json`). How many names changed industry in the window cannot be measured: there is no dated source. That stays a known limit, as the report says |
| The tier of WS06-LOWVOL | Settled on `main`; no verdict turns on it (issue 9) |

### Part 6. The power estimate

Report 02a and its script were read at commit `039086e` (on `main` since pull
request 7). `power_check.py` works its figures out another way: the chance is
integrated directly, not taken from a library's noncentral t, and checked by
drawing 200,000 histories; the recorded months are resampled with seeds of its
own, five ways.

- **The main table comes back.** Its 8 cells by formula agree to the digit
  printed, each with the lowest and the highest of the 13. Entry by entry the
  largest gap from the report's own figure is 1.5e-14. Its 8 cells "by the
  recorded months" agree within the 1.5 points allowed; the largest gap is 0.7
  of a point.
- "What an entry needs" comes back: 4 of 4 rows.
- The rule with the signs and the S&P 400, drawn again: 30.1% and 6.7% at
  0.03, 72.3% and 36.2% at 0.05, against the report's 29.5%, 6.9%, 72.8% and
  36.2%.
- A lone discovery in the FDR step: 7.8% at 0.03 and 38.4% at 0.05, as printed.
- The spread of the 13 (0.171; 0.132 to 0.263), the 8 of 13 entries whose
  months correlate below zero with the month before, and the two indexes'
  correlation (0.73 to 0.93) come back.

**Does the method hold?** Yes, for what it claims. It counts a clear on the
predicted side only, holds each entry to its own recorded bars, and says what
it cannot say. Two limits it does not state: an entry's spread is itself an
estimate from 64 to 100 months, and the "recorded months" column moves by 2
points with the length of the block (issue 11).

**Does WS-06's wording agree with it?** In direction, yes. In size, no: the
report says "small" where report 02a and this check both find that an effect
of 0.03 would be missed about 7 times in 10 at tier A and more than 9 in 10 at
tier B (issue 1).

## What was not done

- **No second source was asked for a sample of the data.** Section 11.3 asks
  for a spot check against SEC EDGAR or a data connector. That is a pull, and a
  pull needs its count shown and a go first (`research/RULES.md`). It can be
  done on the lead's word: ten SIC codes against EDGAR is ten calls.
- **Nothing on the returns' side**, by instruction: the returns, the join of
  values to returns, the noise bars.
- **The 77 lab files** that changed between WS06-REV1M's run and the other 12
  were not read; the lead's baseline covers them.
- **The published versions** of the papers read in draft, and the four papers
  of issue 4, were not opened by the reviewer.
- **The quoted rulings** are as the files give them.

## How this was made, and how to make it again

Three parts were given to separate sessions under the reviewer: the numbers,
the git history and the papers. The reviewer checked a sample of each before
using it: all 26 headline t values recomputed a second time; the run commits,
the registry at a run commit and the file histories read again; the MACD
appendix opened, and four paper points confirmed in the workstream's own
notes.

From the working copy's top, with `RESEARCH_DATA_ROOT` set to the data folder:

```
python -m research.reviews.ws_06.compare_features sp500      (and sp400)
python -m research.reviews.ws_06.tie_to_reports sp500        (and sp400)
python -m research.reviews.ws_06.steady_ties sp500           (and sp400)
python -m research.reviews.ws_06.recompute_numbers
python -m research.reviews.ws_06.power_check
python -m research.reviews.ws_06.codes_coverage
```

Each writes one file into `research/reviews/ws_06/results/` through the lab's
results door and refuses to write over it. Each ran once. Five of the six
start on the lab's scratch database with no network; `recompute_numbers.py`
reads JSON files only and opens no database.

One figure in `codes_coverage.json` is not what its label suggests: its split
into "past names" counts keys with an "@" in them, which is 273 member months
of the S&P 400 and none of the S&P 500. It does not separate past members, and
nothing here uses it.

For the lead's check of the branch: these files are the red team's. They are
in `research/reviews/`, which is not one of the workstream's own paths.
