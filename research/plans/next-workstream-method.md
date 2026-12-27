# Which workstream next: the method

Written 27 Dec 2026, from 2:01pm NZ (from the clock), on branch
`lead/next-workstream`, and committed before the rest. It says what makes an idea
worth testing and how the workstreams are ranked. The answer is
`research/plans/next-workstream.md`, written after it.

**This is a planning note. It decides nothing, and it changes no rule and no bar.**
`research/PROGRAM.md` Section 6 is frozen: anything below that would need it
changed is named as such, and is not put forward as if it were free.

## What was read before this was written

- `research/RULES.md`, whole.
- `research/PROGRAM.md`, Sections 1 to 9, 10 and 11.2.
- `research/reports/02a-what-the-bars-miss.md` and its script,
  `research/workstreams/phase_2/bars_power.py`.
- The newest hand-over, on branch `lead/returns` at `e54a914`, read with
  `git show`. It is not copied here.
- The field names of one recorded report (`WS02-NOA_sp500.json`), and none of its
  values.

**Known before the method was written**, so that nobody takes it for blind: the 21
recorded results of WS-06 and WS-02 (none is shown; the hand-over gives each mean IC
and t), report 02a's tables, and that the program's count of tests stands at 62. The
hand-over names WS-01 once, as a workstream that waits for the returns; it names no
next workstream.

**Not read yet**: any file in `research/literature/`, the findings and reviews of
WS-06 and WS-02, and the registry. So no effect size from a paper was in front of
the writer when the rules below were set.

## What this session does not do

- It works out no return and no result, and runs no entry, gate, baseline or bound.
  Recorded figures alone are read.
- It makes no call to SEC, Alpaca or Finnhub, and does not open the data folder.
- The web is used for papers and sources only.
- No idea is ranked higher or lower because of a figure worked out here, since
  there is none. A recorded result of WS-00, WS-06 or WS-02 may be used: it was seen
  before this session.

## 1. What is listed

Every workstream of Section 7 that has not started. Two kinds are kept apart:

- **Candidates for "next"**: a workstream whose ideas are features of single
  stocks, which the harness can judge now on the 101 months.
- **Placed later by the program**: one that Section 5 or 7 puts in a later phase,
  or that registers no entry in the harness. It is listed with the reason and gets
  no chance.

A workstream's **main ideas** are the ones Section 7 names for it and the ones its
literature note treats as main. Each idea is written as one entry would be: one
definition. A variant is listed only where the note says the variant is the one to
test.

## 2. Three kinds of statement, kept apart

Every line of the answer carries one of three marks:

- **Source**: what a paper or a file says, with where.
- **Worked out**: arithmetic done here, by the script named in 2b, from sources
  and assumptions that are named.
- **Assumed**: a choice of the writer's that no source settles.

A figure from a literature note is "source: the note". A figure the note gives and a
fresh lookup of the paper confirms is "source: the paper, confirmed". A figure that
could not be found again is listed as **not confirmed**, and is not dropped.

## 2a. The effect to expect: three cases for each idea

What matters is the true mean rank IC at 21 trading days in the S&P 500 and in the
S&P 400, in 2016 to 2024, which is after publication for almost every idea. Papers
seldom give a rank IC. They give the return of a long-short portfolio. So:

**From a spread to a rank IC.** The lab's own recorded reports hold both, for 21
entries in each index: the mean rank IC, and the top-minus-bottom quintile return.
The conversion is the slope of a line through zero of the second on the first, one
index at a time (recorded figures alone; no return is read). It is used only if
the 21 pairs of an index lie near a line: a correlation of 0.8 or more. If not, it
is **assumed** instead: a quintile spread of 2.80 times the IC times a spread
across stocks of 8% a month in the S&P 500 and 10% in the S&P 400, and the answer
says so. A source's decile spread is taken as 3.51 / 2.80 of a quintile spread and
a tercile spread as 2.18 / 2.80, which is what a straight-line relation between a
signal and returns gives.

**The three cases.**

| Case | What it is |
|---|---|
| Central | The source's figure among large stocks, in years after its publication, turned into a rank IC. Where the source's large-stock figure is from before publication it is cut by 58%, the fall after publication in McLean and Pontiff (2016). Where the source gives only all stocks, equally weighted, it is first halved for size (**assumed**). |
| Low | Zero, where a source finds the effect gone at this size, or after publication. Otherwise half of the central case. |
| High | The source's large-stock figure with no cut for publication; or half of its all-stock figure. |

- The 58% is looked up again before it is used. If it does not come back, the cut
  used is named with its source.
- Where sources disagree, the central case takes the one closest to this setting
  (large and mid-size US stocks, monthly, recent years) and the others are named.
- The S&P 400's case is the S&P 500's, unless a source gives a figure for mid-size
  stocks.
- Each case is rounded to the nearest 0.005. A central case above 0.05 is cut to
  0.05: Section 1 of the program calls +0.02 to +0.05 "a good result" for a single
  factor, and Section 6.5 treats 0.10 as a bug.
- Where no source gives a figure that can be turned into an IC, the idea gets
  0.02 as its central case, 0 as its low and 0.03 as its high (**assumed**), and
  the answer says that it is a default and not a reading of a paper.

## 2b. The chance of clearing the bars

**As report 02a works it out**, by its formula (`bars_power.chance`): with n
months of true mean m and spread s, the t follows the noncentral Student's t with
n - 1 degrees of freedom and centre m x root(n) / s, and the chance is its share
above the bar, on the predicted side.

- **n**: 101 months, unless the idea's data starts after January 2016. Then it is
  the months from its first usable month to May 2024 (**assumed** from the source's
  stated start; no month is counted on data).
- **The bar**: the higher of the Student's bar at n - 1 and the noise bar, at 5% for
  Tier A and at 0.5% for Tier B. The noise bar is the median of the 21 recorded
  entries' own, in that index.
- **The spread s** comes from recorded reports alone, by family:
  - a price signal: the median recorded spread of WS-06's 13 entries;
  - a signal from filed figures: the median of WS-02's seven signals;
  - any other family (analysts, insiders, text, short interest, news): no spread is
    recorded for one, so it is given at both, and **the ranking uses the wider of
    the two** (**assumed**, on the careful side).
- **The tier**: A only where the literature note records that Chen and Zimmermann's
  list rates the exact definition clear or likely. Otherwise B.
- **In each index.** S&P 500: the chance of clearing the tier's bars. S&P 400: the
  chance that the mean is on the predicted side (all Tier A asks there), and the
  chance of clearing both bars at 5% (what Tier B asks there without a registered
  reason). The two indexes' chances are given side by side and not multiplied:
  report 02a found the rest of a tier's rule costs about one point.
- **Through the FDR step**: the chance of clearing the higher of the tier's bar and
  the t a lone discovery needs under Benjamini-Hochberg at 10%, at the program's
  count of tests after the workstream's own are added.
- **The control**: every figure is also given at a true IC of zero. That is the
  chance of a clear result from an idea that does nothing.

The script is `research/workstreams/phase_2/next_workstream_chances.py`. It reads
the recorded reports of WS-06 and WS-02 and one table of ideas,
`next_workstream_ideas.csv`, which holds for each idea its workstream, tier,
family, months and three cases. **The table is committed before the script is
run.** The script reads no return, and runs inside `pull.no_network()`.

## 3. A workstream's combination entry

`WSXX-ALL` is the equal-weight average of its entries' ranks: Tier B, one test.
If K signals have true ICs m1 to mK, and any two rank the stocks alike with an
average correlation of r, the average's IC is

    (m1 + ... + mK) / root(K + K x (K - 1) x r)

(the arithmetic of `research/plans/combination-entry-design.md`). The chance then
follows 2b at Tier B's bars, with the spread of the members' family.

**How alike the members are is assumed**, and said: r is given at 0.1, 0.3 and
0.6. The central one is 0.3, unless a source says how alike the members are, or a
recorded file of WS-02's does for its own members: then that is named and used.
The spread of a combination is taken as its family's; WS02-ALL's recorded spread
is set beside its members' to show whether that holds for the one case there is.

## 4. What a choice costs

- **Tests added**: one for each entry, and one for the combination.
- **The FDR step**: the t a lone discovery needs at 62 tests, and at 62 plus the
  workstream's. The same is given for the program if every listed idea were
  registered.

## 5. How the workstreams are ranked

**By one figure, fixed here: the chance that at least one of the workstream's
entries clears its tier's bars in the S&P 500, at the central case.** It is given
two ways, since nobody knows how alike the entries' outcomes are:

- **the floor**: the best single entry's chance (as if the others always agreed
  with it);
- **the ceiling**: one less the product of each entry's chance of missing (as if
  they were independent).

The workstreams are sorted by the ceiling. Two within five points of each other are
tied, and a tie is broken in this order: the lower chance at a true IC of zero; data
the lab already has, before a request, before a pull; fewer tests.

The script does the sorting. The words around it (the best case for the first
choice, the strongest case against it) do not move it.

Beside the rank, and not part of it: the same two figures at the low and the high
case, the same through the FDR step, and what a "not shown" would still settle for
the platform (for example whether a pipeline is kept).

**How the words are used.** For a workstream, on the central case:

| Word | Means |
|---|---|
| A fair chance | One in two or better |
| A slim chance | Between one in five and one in two |
| A poor chance | Under one in five |

- "Yes, a fair chance" needs the floor at one in two or better.
- "No" is said when even the ceiling is under one in two.
- Between the two, the answer is "it depends on how alike the entries are", with
  both figures.

For a single idea the same three words are used of its own chance.

## 5a. Added on 27 Dec 2026, after the notes were read and before any chance was worked out

The method above was committed at `346c58e` before any literature note was read.
Read, the notes showed five places where it could not be carried out as written, or
would mislead. They are settled here, **before the script exists and before any
chance is worked out**. What was known when this was written: the papers' figures
(the table of ideas), and rough sizes from mental arithmetic with an assumed
conversion. No chance had been worked out for any idea.

1. **The tier.** The notes of most workstreams record no rating from Chen and
   Zimmermann's list. The rule above would make every idea there Tier B, which is
   not what a workstream registers: it reads the list (`RULES.md`, "How a tier is
   read off the list"). So the list itself was read (`SignalDoc.csv`, the
   repository's `master`, 27 Dec 2026, 331 rows; WS-06 and WS-02 read release
   v2.1.0). **The ranking uses the tier as the list rates the idea; the ranking by
   the first rule is given beside it.** An idea whose definition here is not the
   list's own stays B.
2. **The low case is zero for every idea.** Green, Hand and Zhang (2017) find
   that, outside the smallest stocks, the returns to published characteristics as
   a class are not different from zero since 2003. That is "a source that finds
   the effect gone at this size". So the low case is the control, and "half of the
   central case" is never used.
3. **The default.** 0.02 was set before any figure was read. The figures that can
   be turned into an IC come out well under it, so the default would put an idea
   with no evidence above the ideas with evidence. **An idea with no figure that
   can be turned into an IC takes the median central case, and the median high
   case, of the ideas that have one.** The script works both out.
4. **A yes-or-no signal** (an event flag) has no top and bottom tenth. For one, a
   source's gap between the flagged names and the rest is turned into an IC as the
   gap, times root(p x (1 - p)), over the spread across stocks, where p is the
   share of names flagged in a month. The spread across stocks is the conversion's
   quintile figure over 2.80. **p is assumed** for each such idea, and said.
5. **Two more bases.** A figure for all stocks from years after publication is
   halved for size and not cut for publication. Where the central case rests on a
   large-stock test after publication and the first paper's own figure is larger,
   the first paper's figure is the high case.

Also settled here, as readings of the method and not changes to it:

- An idea is **counted** in its workstream's figure only if it can be built on
  free, point-in-time data, with enough months left in the window to be an entry.
  The others are listed with the reason.
- An idea **close to a row already seen** would go to the owner before it is
  registered (`RULES.md`, 23 Dec). It is counted, and the workstream's figure is
  also given without such ideas.
- An idea that two workstreams could hold is counted once, under the one whose
  part of Section 7 names it.
- A workstream's combination entry is taken at the widest spread among its
  members' families.

## 5b. Corrected on 27 Dec 2026, after the review

The review found the method carried out wrongly in two places. Both are put right.
The first run's result is kept as `next_workstream_chances_run1.json`, and the script
was run again. **These corrections were made with the first run's figures and the
review in hand**, so the answer gives both runs.

1. **The cut for publication fell on years that were already after it.** Section 2a
   cuts a figure "from before publication". Hou, Xue and Zhang's years, 1967 to
   2016, are mostly after publication for the older ideas (earnings yield, 1977;
   book-to-market, 1980), and those were cut by the full 58% all the same. Now the
   cut falls only on the share of the source's years before publication
   (`next_workstream_published.csv`). A figure that mixes x before and 0.42 x after
   leaves 0.42 / (b + 0.42 (1 - b)) of itself after publication, where b is that share.
2. **One idea had a tier the list does not give it**: growth of capital spending
   over one year, which the list has under its own name and calls indirect. It is B.

Beside the main run, the script is run once more on the lab's own slope
(`--labs-slope`), which the rule of Section 2a does not use. It goes to a file of its
own, so that the answer can be read both ways.

## 6. How the answer is checked

A subagent that did not write the answer is given it, this method, the table of
ideas and the sources, and is told to prove the ranking wrong. Each of its points is
checked against the source by the writer. A point that stands is corrected in the
answer with a dated line; one that does not is listed with the reason.
