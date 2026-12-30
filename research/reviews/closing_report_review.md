# The closing report: its check

Written 30 Dec 2026, the last check finishing at 10:11pm NZ (from the clock). By a session that did not write the
report, its two steps or their rules (the starter prompt in the hand-over of 30 Dec 2026, with seven points the owner
added). Checked: `research/reports/03-closing.md`, `research/workstreams/phase_3/` and the records beside them, on
branch `lead/closing-report` at `5c06b24`.

No entry and no gate was run, nothing was registered, and neither step was made again with its own script. No return
was read, and nothing from June 2024 on. Nothing of the report was changed. No call was made to SEC, Alpaca or Finnhub.
Production was not read. Nothing was pushed.

**Nothing found changes the answer: the site's score is not shown to predict returns in either period, none of the 24
new signals is shown, and nothing passes the false-discovery step.**

**The branch can go to `main` once the five medium issues are settled. There is no high issue.**

## Bottom line

- **Both steps come back, to every cell.** The count of 65, each of the 65 p's, both readings of the false-discovery
  step and both readings of the watchlist were made again from the registry and the 48 reports, with code that shares
  nothing with the report's. No cell of the report's five tables differs (part 2).
- **No other reading of WS-00's 41 tests could have let an entry pass.** In 10,000 drawn readings, and with all 41 at a
  p of 1, none of the 24 passes (part 2).
- **The order is clean in git.** Rulings L8 and L9, then the three rules in one commit, then each result once, then the
  report. Nothing recorded was changed, `PROGRAM.md` Section 6 is the same text, and the fifteen moved sections of the
  hand-over are word for word (part 1).
- **Every figure held is right but one date.** 106 figures and quotations were held to their files. All 106 are there
  as quoted. In 20 the report's sentence says something other than its source: one is a wrong date (the seven builds),
  and the rest are a qualifier left out.
- **What a reader could take wrongly is in five places** (the medium issues): the first page on the watchlist; the list
  of the site's words, which names 3 places where this check found 37; two claims the site "may say"; the longer
  holds, which were judged and are said not to have been; and two things the bot project is told without their limits.

Issues: 0 high, 5 medium, 13 low.

## How severity is used here

As `research/reviews/ws_18_review.md` uses the words, with the owner's fourth point.

- **High**: could change the answer, a verdict or the recommendation for production.
- **Medium**: a figure or a sentence says more or less than its evidence, and a reader could conclude something else
  because of it.
- **Low**: nothing a reader concludes changes. All of them are in one table.

Each issue says what it touches: the answer, a figure, the meaning of a sentence, or the wording alone. None touches
the answer. The report is made from `research/workstreams/phase_3/closing_words.md`, so the words below are changed
there and the report made again.

## The two sentences the owner asked about

**1. "Seven builds of the universe table, 25 to 28 Dec 2026" (Section 10). The count is right and the dates are
wrong.** Only the sixth and the seventh build are of those days. It is low issue 6.

| Build | Made (NZ) | Where it is written | What it brought |
|---|---|---|---|
| 1 | 5 Dec, 3:33pm to 3:43pm | `archive/LOG-archive.md`, "Task 2.12, the universe table: built, stopped on wrong share counts" | The first table |
| 2 | 5 Dec, evening | `archive/LOG-archive.md`, "market cap version 1, the universe tables rebuilt" | Version 1 of the market cap, the ruling on two classes of share among it |
| 3 | 7 Dec, 5:38pm to 5:46pm | `archive/CHANGELOG-archive.md`, "the third build of the universe tables" | The fixes to the split list |
| 4 | 7 Dec, 7:02pm to 7:14pm | `archive/CHANGELOG-archive.md`, "the fourth build of the universe tables" | One name-month |
| 5 | 11 Dec, night | `CHANGELOG.md`, "the universe table's fifth build also carries the fixes made since 7 Dec" | Two keys, and the fixes since 7 Dec |
| 6 | 25 and 26 Dec | `LOG.md`, 25 Dec ("the new table is made, and it is NOT IN USE") and 26 Dec ("the sixth build in use") | The rulings on deals |
| 7 | 28 Dec | `LOG.md`, 28 Dec ("`a07d861` the seventh build in use") | The ruled counts, and the returns |

"The tables built on 5 Dec" in the lab's code (`research/lab/market_cap.py`, line 122) are builds 1 and 2 of this same
table. The data folder was not opened: the dates are the logs' own. The row's cause is half out of place too: the
fix for two classes of share came with build 2, on 5 Dec, and only the deals belong to 25 to 28 Dec.

**2. "By a slightly stricter reading of the same rule, neither would be on that list" (Section 1). Yes, the first
page needs to say when the reading was chosen.** It is medium issue 1.

## The issues

### 1. Medium: the first page does not say that the watchlist's reading was chosen after every result was known

**Touches**: the meaning of a sentence. No figure: Section 3 has every figure right.

**What was found.** Section 3 says it plainly, in bold: the meaning of "in the S&P 400" was settled "when every result
was known", and "The choice decides the whole list." Ruling L7 asks for exactly that. The first page, which is written
for a reader who goes no further, says only that "a slightly stricter reading" would empty the list. That reader is
left to think that the list came from a rule fixed beforehand, and that the reading in use is the natural one.

"Slightly" is not carried either. The other reading asks for three more signs. By the signs alone, 6 of the 24 entries
pass the reading in use and 3 pass the other (`results/checks.json`, C5).

**What would settle it, in exact words.** In "The nearest two", in place of the last sentence: "Which reading of the
rule to use was settled after every result was known, and that choice decides the whole list: by the other reading,
which asks for three more signs in the S&P 400, neither would be on it."

### 2. Medium: Section 6 names three places where the site's words go too far, and there are 37; three claims the site makes have no row

**Touches**: the meaning of a sentence (the list reads as the whole of it), and a claim that is missing.

**What was found.** "Where today's words go further than the evidence" has three bullets. A session that changes the
site's words from this section would change five sentences. This check found 37 places: 17 in `README.md`, 19 in the
pages and the code whose words they show, and 1 in the code alone. All 37 are listed below, each held to its file and
lines. Two of the pages that show the old figure carry no audit note at all: the first page's "Signal confidence"
panel and the Screener, both of which say "faint tilt" whether or not the stored figure is significant.

Three claims the site makes have no row in the table:

- **The projection's lean.** "about +0.28%/yr per point above 50", "That rate was measured" (`README.md` 360 to 364
  and 835 to 841; `app/pages/3_health.py` 148 to 150 and 165 to 169). It was measured on the monthly job's figures,
  with both errors in. The lean is locked off in the code (`engine/projections.py`, line 80) and the words still stand.
- **One stock's track record.** "has shown decent predictive power for this ticker" (`engine/screener_validation.py`
  154 to 155, shown on the Screener).
- **The bots' page.** "the ranking's skill was measured on 3-month returns" (`app/_bot_panels.py`, line 223).

The third bullet says that the Validation page's note "says rightly that the result was overstated and is not
significant". The note's words are "On corrected data the edge is smaller and not statistically significant", which
still speaks of an edge.

**What would settle it, in exact words.**

- After the three bullets: "These three are examples, not the whole list. The check of this report found 37 places:
  `research/reviews/closing_report/site_words.csv`. Phase 4 lists the pages and the words from the site itself."
- In the third bullet, after "is not significant": ", though its "the edge is smaller" still speaks of an edge."
- Two rows more in the table:
  - `| "A point of score has been worth about +0.28% a year" (the projection's lean) | No | The rate was measured on the monthly job's figures, with both errors in. The lean is switched off in the code, and the words still stand |`
  - `| "The score has shown predictive power for this stock" | No | One stock's own dates cannot say, as the page itself says, and the program did not test it |`

### 3. Medium: two claims marked "Yes" would not be read by a visitor as the evidence has them

**Touches**: the meaning of a sentence. Every figure in both rows is right.

**(a) "Since 2021 it has pointed the right way, by no more than luck could give": "Yes, with both halves".** A visitor
reads "pointed the right way" as good news, and the half about luck as small print. The evidence cell holds what the
claim leaves out: in 2016 to 2021 it pointed the wrong way in both indexes. As written, the row lets the site give the
kinder period alone. "Both halves" can be read as the two halves of the sentence and not the two periods.

**(b) "Two of its six parts, news sentiment and analysts, have never been tested against returns".** True of the
monthly index validation and of the research program, which is what report 00 says. But the site's own Validation
page tests one stock, and a visitor's own stocks, with all six parts rebuilt: "All six factors are reconstructed
point-in-time" (`app/pages/6_validation.py`, lines 42 to 45). A visitor who has run that page would read "never been
tested" as wrong.

**What would settle it, in exact words.**

- Row 2, the claim: "In 2016 to 2021 the score pointed the wrong way and since 2021 the right way, each time by no more
  than luck alone could give". Its second cell: "Yes, with both periods given together".
- Row 4, the claim: "Two of its six parts, news sentiment and analysts, are left out of the index validation and were
  not tested by the research program". Its evidence, added at the end: "The site's own test of one stock does use them,
  on dates the page itself calls too few to judge by."

### 4. Medium: Section 4 says that longer holds were not judged, and each entry has a verdict at 63 and 126 trading days

**Touches**: the meaning of a sentence. Nothing of the answer: a tier's rule reads the one-month headline alone.

**What was found.** "Longer holds, small companies and other definitions were not judged." `PROGRAM.md` Section 6.4:
"The verdicts at 63 and 126 trading days stay, by both bars on the fixed offset. They are not part of a tier's rule."
Each of the 48 reports has two, and the findings reports of WS-06 and WS-02 count them (4 of 52 and 3 of 32 clear both
bars). Over all three workstreams, 7 of 96 clear both bars at 5%, where luck alone gives about 5: 2 on the predicted
side (WS02-NOA in the S&P 500 and WS06-REVIND in the S&P 400, both at 126 trading days) and 5 on the other
(`results/checks.json`, C8). A reader of the closing report learns none of it, and the bot project, which chooses how
long to hold, is told that the question was never looked at.

**What would settle it, in exact words.** In place of that bullet's second sentence: "At 63 and 126 trading days each
report also gives a verdict, on dates whose holds do not overlap, which is no part of a tier's rule. Of those 96
verdicts 7 clear both bars, where luck alone gives about 5: 2 on the predicted side (WS02-NOA in the S&P 500 and
WS06-REVIND in the S&P 400, both at 126 trading days) and 5 on the other. Small companies and other definitions were
not judged."

### 5. Medium: the bot project is told that the simulator reproduces the bots and what the backtests gave, without the limits their source gives

**Touches**: the meaning of a sentence. Every figure of Section 7 is right (the table below).

**(a) "The bots do what their rules say", and "A simulator that reproduces the live bots".** Report 00, Section 6:
"golden cross 130 of 131 runs; top 15, Strong Buy and top decile 6 of 6 each; creator 42 of 42." For the three bots
that buy on the score the check is six runs each. "Every one ... that was checked" is true and does not say how few.

**(b) The backtests.** Report 00 ends its backtests with "These are four-factor backtests of six-factor bots. They are
a proxy." Section 7 gives their figures, and says that Top 15 is outside its backtest's range, without it.

**What would settle it, in exact words.**

- In place of the bullet's second sentence: "The simulator gives back 130 of golden cross's 131 decisions, 42 of 42 of
  creator's, and 6 of 6 for each of the three bots that buy on the score. Six runs each is a thin check."
- At the end of the bullet on backtests: "They are backtests of the four-factor score, and the bots trade the
  six-factor one: a stand-in, as report 00 says."

### The low issues

None changes what a reader concludes.

| # | Where | What was found | Touches | Exact words that would settle it |
|---|---|---|---|---|
| 6 | Section 10, the row on market caps | "Seven builds of the universe table, 25 to 28 Dec 2026". Five were made on 5, 5, 7, 7 and 11 Dec (above) | A figure (a date) | "Seven builds of the universe table, from 5 to 28 Dec 2026: five by 11 Dec, and two more on 25 to 28 Dec for the deals" |
| 7 | Section 11, last bullet | "skip a quarter on about 84% of dates". The sources say name-dates (`HANDOFF.md`, the known limits) | A figure's unit | "on about 84% of name-dates" |
| 8 | Section 2, "How WS-00's were read" | "Two could be argued: WS00-F2 ... and WS00-M1". Some of the 39 at a p of 1 have a large t as what they are, a paired difference: WS00-R1's is -5.64 for the score in the S&P 500 at one month. Read as a test it would pass. It measures what dividends do to the figure, not whether a signal predicts | The meaning of a sentence | Add: "Some of the 39 have a large t of their own as a paired difference (WS00-R1: -5.64). Each measures an error in the data and not a signal, and the second reading covers them too." |
| 9 | Section 6, rows 1 and 7 | "+0.0275 (t 1.81)" is the lab's later figure. Section 2 reads Phase 0's own, +0.0274 (t 1.80, p 0.0763). One thing measured twice, and the report does not say so. "With both put right" is +0.0274: the other has the later fixes in too | A figure | Row 1, added: "(Phase 0 measured the first as +0.0274, t 1.80, which is what Section 2 reads.)" |
| 10 | Section 6, the row on large and middle-sized companies | "+0.023 as the monthly job measures it". Report 00: "as the platform measures it", on the monthly grid of 21 trading days, not the job's own 91-day dates | The meaning of a sentence | "+0.023 by the site's method at one month (today's lists, its market cap, prices alone)" |
| 11 | Section 7, backtests | "The best Deflated Sharpe Ratio is 0.18". That is the best on corrected scores; the best of the 16 runs is 0.88, on the site's scores. The window is not given | A figure's qualifier | "Over 58 months to 31 Jul 2026 ... The best Deflated Sharpe Ratio on corrected scores is 0.18 (0.88 on the site's), and the bar is 0.95." |
| 12 | Section 7, fills | "Orders filled at the open cost 17.9 basis points". The 224 were queued for the open, and the average is mostly those filled late | A figure's qualifier | "Orders queued for the open cost 17.9 basis points on average against the official open (224 fills): 7.2 when filled in the first minute and 32.0 later. The middle one cost 2.0." |
| 13 | Section 7, last bullet of "What is known" | "about 16 years to reach a t of 2". The note, Section 10: "So 16 years is optimistic": it is the wait for an even chance | The meaning of a sentence | Add: "Those are the waits for an even chance. The note calls 16 years optimistic." |
| 14 | Section 7, the table | Golden cross's -3.00% and +0.41 are before SPY's dividend, which the account was owed and not paid: 0.25 points (report 00, Section 6.1). The rule quoted lower down, "measured on total return", is not yet applied to the table | A figure's qualifier | Add to the first bullet: "Its -3.00% is before a SPY dividend of 0.25 points that the account was owed and not paid." |
| 15 | Section 4, last bullet | The list of ideas never tested leaves out valuation (WS-01) and investment and issuance (WS-07), which never opened either. Section 12 has both | A list | "valuation, debt, earnings surprises, analysts, investment and issuance, insiders, filing text, news, short interest, macro and events. Their workstreams never opened; WS-18 took three ideas from two of them." |
| 16 | Section 1, "How a signal was judged" | "held for years". `PROGRAM.md` Section 1: "that holds up out of sample" | Wording alone | "In large companies 0.02 to 0.05 that holds up on new data is good." |
| 17 | Section 8, last paragraph | "in 2012 ... for 37% of the companies". Report 00, Section 3.4: of the names that were in an index in 2021 to 2026, "not the members of each earlier year" | A figure's qualifier | "for 37% of the companies that were in an index in 2021 to 2026" |
| 18 | Section 1, "What was tested"; Section 10, the largest cost | "24 new signals": two of them are averages of the others (WS02-ALL, WS18-ALL). And "for four of them nothing narrower is known": Section 5 gives six that turn on a move nobody knows | Wording alone | "24 new signals, two of them averages of the others"; "for six of them the bound turns on a move that is not known, and for four of those it settles nothing" |

## Section 6, claim by claim

Each row's evidence was held to its file (`held.csv`, rows 6-1 to 6-12). "The same way" is whether a visitor to the site
would read the claim as the evidence has it.

| Claim | The evidence, held | Would a visitor read it the same way? |
|---|---|---|
| "The score is not shown to predict returns" | Right. -0.0066 (t -0.44) and -0.0192 (t -1.34): `ws00_h2016.json`. +0.0275 (t 1.81) and +0.0205 (t 1.51), bar 2.00: `LOG.md`, 28 Dec. The second is on 59 months | Only with Section 1's "What 'not shown' means" beside it. Alone, "not shown" reads as "not yet tested" to some and "shown not to" to others |
| "Since 2021 it has pointed the right way, by no more than luck could give" | Right | No: issue 3(a) |
| "The score is a summary of a company's figures, with the reason for each part" | A description; nothing to hold | Yes |
| "Two of its six parts ... have never been tested against returns" | Right of the index test: report 00, Section 1 | No: issue 3(b) |
| "24 further signals were tested by rules fixed beforehand, and none was shown" | Right: part 2 | Nearly. "None was shown" needs its end: "to predict returns" |
| "The score is validated", "works", "a real but faint edge": No | Right | Yes |
| "A rank IC of about +0.05" (t 2.15, or 2.05): not as a finding | Right. 2.15 is `README.md`; 2.05 the stored run. With both put right: low issue 9 | Yes |
| "Valuation alone clears its bar" (t 3.08, or 3.12): No | Right: 1.05 (report 00), 1.17 (registry WS00-F1), 0.55 (`ws00_h2016.json`) | Yes |
| "Large companies and not middle-sized ones": No | Right in its figures; low issue 10 | Yes |
| "About two-thirds of it is genuine stock selection": No | Right. Report 00 has the same split the other way round, "about a third ... is which sectors it leans to", of a figure that is not shown | Yes |
| "Stocks marked Strong Buy do better": No | Right of the S&P 500 (registry WS00-C1). In the S&P 400 one pair is out of order | Yes |
| "The score has been proved worthless": No | Right | Yes |
| "The bots show whether the score works": No | Right: Section 7 | Yes |
| Any claim that leans on WS02-NOA or WS18-RDM: No | Right: ruling L5 | Yes |
| *Missing*: the projection's lean, one stock's track record, the bots' page | | Issue 2 |

## Section 7, figure by figure

Every figure is right. 28 rows of `held.csv` (7-1 to 7-12b) hold them to report 00, Section 6, the registry, the note
on portfolios and the bots' own code.

| What Section 7 says | Its source | Holds | What the source adds |
|---|---|---|---|
| 31 Aug to 1 Dec 2026, 65 sessions, SPY -3.41% | Report 00, 6.1 | Yes | |
| The five rows: return, against SPY, largest fall | Report 00, 6.1, the same five rows | Yes, all fifteen figures | Golden cross: low issue 14 |
| Golden cross has never placed an order of its own | Report 00, 6.1 | Yes | Its only order is the test's SPY buy of 1 Sep |
| 8.6 points lower; 5.9% to 18.9% against 17.2% to 25.7%; SPY 13.4% | Report 00, 6.3 | Yes | 8 pairs, 58 months to 31 Jul 2026; a stand-in: issue 5(b) |
| Deflated Sharpe 0.18, bar 0.95 | Report 00, 6.3 | Yes | Low issue 11 |
| Golden cross 1993 to 2026: 9.21% against 10.68%; -32.3% against -55.2% | Report 00, 6.3 | Yes | 16 round trips; at 10 basis points |
| 130 of 131, and every one of the others checked | Report 00, 6.2 | Yes | Issue 5(a) |
| 17.9 basis points; the middle one 2.0 | Report 00, 6.1; registry WS00-BT | Yes | Low issue 12 |
| Top 15 at its 1% point; six reasons, none tested | Report 00, 6.3; registry | Yes | |
| 16 years at 0.5, 44 at 0.3 | `ws-15-portfolio.md`, Section 10 | Yes | Low issue 13 |
| Three of the bots buy on the score | `engine/bot/strategies/__init__.py` | Yes | Top 15, Strong Buy, top decile |
| The three rules of `phase_5_conventions` | Registry `ws-00.yaml` | Yes | Two more stand there: the SPY account, and Top 15's range |
| What the papers say | `ws-15-portfolio.md`, its summary | Yes | "realistic costs" |

## The site's other sentences

Read in the files on the branch, which are `main`'s (`2c9844d`): the branch changes nothing outside `research/` and
`tests/`. Each row is held to its file and lines (`site_words.csv`; rule D2). None was changed. Words inside braces are
filled in by the page. Which branch of a page a visitor sees depends on what production has stored, which was not read.
"In the report" is whether Section 6 names it: the place, the claim alone, or neither.

| # | File, lines | Words | Why it goes further | In the report |
|---|---|---|---|---|
| R1 | `README.md` 24-25 | "It now has an answer: a small, marginally-significant edge" | Not shown in either period | no |
| R2 | `README.md` 84-87 | "the composite score has a cross-sectional information coefficient of **+0.051 (t = 2.15)**, positive on 69% of dates." | The figure carries both errors | the figure |
| R3 | `README.md` 87-88 | "Real, but faint" | Not shown | yes |
| R4 | `README.md` 89 | "About **two-thirds is genuine stock selection**; the rest is sector tilt." | Divides an effect that is not shown | yes |
| R5 | `README.md` 91-95 | "The Oct run clears it narrowly" | The run carries both errors | no |
| R6 | `README.md` 99-100 | "**It did not replicate on mid caps.**" | Nothing to replicate: the gap is +0.001 on true members | the claim |
| R7 | `README.md` 106-108 | "**The composite works; none of its four measurable factors does**" | Not shown | yes |
| R8 | `README.md` 108-111 | "**valuation alone, t = 3.08**, clears the multiple-test bar." | Its t is 1.05, and 1.17 at one month | the claim |
| R9 | `README.md` 96-97 | "the projection's lean is off until a run clears the bar." | Out of date: locked off whatever a run shows | no |
| R10 | `README.md` 115-118 | "the only clean test left is live forward data." | Out of date: the 2016 to 2021 test has run | no |
| R11 | `README.md` 360-364 | "at the rate a point of score has actually been worth" | The rate was measured with both errors in | no |
| R12 | `README.md` 835-841 | "from the S&P 500 walk-forward" | The same rate, given as measured | no |
| R13 | `README.md` 839-841 | "with a significant S&P 500 validation on record." | None on corrected data is significant | no |
| R14 | `README.md` 850-851 | "a measured lean, not a forecast" | The same rate | no |
| R15 | `README.md` 1114-1117 | "IC +0.046 to +0.051 on the S&P 500, none on the S&P 400" | The figures carry both errors | the figure |
| R16 | `README.md` 1120-1122 | "so the S&P 500 result (+0.051, t = 2.15) is a large-cap finding, not a general one." | Not a finding in large companies either | the claim |
| R17 | `README.md` 1125-1128 | "which are the first out-of-sample test of the ranking with real (paper) fills" | Three months of bot returns cannot say | the claim |
| S1 | `app/pages/6_validation.py` 55-57 | "On corrected data the edge is smaller and not statistically significant." | "the edge is smaller" still speaks of an edge | as right |
| S2 | `app/pages/6_validation.py` 55-57 | "A corrected test is being built." | Out of date | yes |
| S3 | `app/pages/6_validation.py` 42-45 | "so there's no look-ahead" | The stored run's market cap let later splits leak in | no |
| S4 | `app/pages/6_validation.py` 199-201 | "but hits every factor alike, which is why comparing factors is still fair" | Not alike: valuation's figure fell by 0.0220 (t 3.48) on the true members | no |
| S5 | `app/pages/6_validation.py` 121-123 | "That supports using the score as a whole as a faint tilt." | Shown only if a stored run clears its bar | no |
| S6 | `app/pages/6_validation.py` 309-311 | "Use the **S&P 500 section above** for that question" | Sends the reader to the stored run | no |
| S7 | `app/pages/2_screener.py` 191-195 | "a *faint tilt*, {sig}." | "Faint tilt" whether or not it is significant; no audit note | no |
| S8 | `app/pages/2_screener.py` 219-223 | "where the S&P 500 shows a faint but real tilt." | Not shown in either index | yes |
| S9 | `app/pages/2_screener.py` 225-226 | "as a live test of whether that holds" | The bots' returns cannot say | the claim |
| S10 | `app/main.py` 221-225 | "Faint tilt" | The first page's panel, over the stored figure; no audit note | no |
| S11 | `app/main.py` 221-225 | "How well this screener has ranked stocks against each other." | The stored figure carries both errors | no |
| S12 | `app/pages/3_health.py` 148-150 | "because that is the only place the edge was measured" | No edge is shown there either | no |
| S13 | `app/pages/3_health.py` 165-169 | "That rate was measured: across five years of S&P 500 history, higher scores beat the average stock by about that much." | Measured with both errors in | no |
| S14 | `engine/projections.py` 283 | "not an S&P 500 company, and the score's edge was only measured there" | No edge is shown there | no |
| S15 | `engine/screener_validation.py` 154-155 | "has shown decent predictive power for this ticker" | A verdict from one stock's own dates | no |
| S16 | `engine/screener_validation.py` 192 | "the S&P 500 validation is the test that can." | Names the stored run as the judge | no |
| S17 | `app/_bot_panels.py` 223 | "the ranking's skill was measured on 3-month returns" | No skill of the ranking is shown | no |
| S18 | `app/_bot_panels.py` 424 | "the ranking separated the two ends, which is the result this strategy exists to find" | A result read off a few days of two portfolios | the claim |
| S19 | `app/_bot_panels.py` 169-172 | "green entered, red exited." | Golden cross has never placed an order of its own | no |
| S20 | `engine/bot/strategies/composite_rebalance.py` 6 | "**The one with evidence behind it.**" | In the code alone; no page shows it | no |

The site's warnings are there and are carried: "not a prediction" (`app/pages/2_screener.py` 29-30), "**Not
statistically significant.**" (`app/pages/6_validation.py` 110), "a scoreboard in progress, not a result"
(`app/pages/11_bot.py` 590-591), and "Not financial advice" on the first page and in `README.md`.

## What was checked and found right

All of it is `research/reviews/closing_report/checks.py`, its rules committed at `0c6c8cd` before it was run, and its
result `results/checks.json`. All 17 rules hold.

### Part 1. The order of the commits, and what else changed

- `af98543` rulings L8 and L9; `6a4ca11` the three rules together; `6bd1079` the step's result; `e4deee9` the
  watchlist's; `26adeff` the report. Each result names its parent as the commit it was made from. Each rule file and
  each result has one commit, and each rule's hash is the one its result wrote down.
- L5, L6 and L7, and F3 and F20, are on `main` at `2c9844d`.
- **Both rules were written when every result was known.** They say so themselves. So "committed before it was run"
  means before the step was made, not before the figures were seen. The report says this of the watchlist (Section 3)
  and the rule's own text says it of the step. The two readings of the step, which agree, are what makes this harmless
  there.
- From `2c9844d` to `5c06b24`, 20 files changed. None is a registry file, a findings report, a review, a report from
  00 to 02d, or a result but the two added. `PROGRAM.md` Section 6 is the same text. The archive file is the old
  hand-over less three sections, to the letter: fifteen sections moved.

### Part 2. The two steps

- **The count**: 65, from each entry's own count or the dated block that gives it: 41, 13, 8 and 3.
- **WS-00's 41** (`ws00_tests.csv` against the registry). The rows of each entry are its count. Two have a headline by
  ruling L8's words, WS00-F1 and the finished run of `WS00-H2016`, and their p's come back: 0.0763 and 0.7053. Each of
  the 39 "no" was read against its entry. Each follows from "an S&P 500 headline rank IC at one month with a t" as the
  rule reads it: what the test was registered to measure is a paired difference, a count, a return of a portfolio or a
  coverage. **Could a "yes" be missing?** Not one that matters. Three rows hold a rank IC with a t beside what they
  measure (WS00-F2, 2.01; WS00-M1, 1.60; and valuation alone inside WS00-F3 and WS00-F1, 1.17). None is near the step's
  line of 0.0015, and the second reading covers every case. Low issue 8 is the one thing a reader is not told.
- **The step**: 0 of 65 pass as recorded; with WS-00's at 0, the 41 and none of the 24. All 26 rows of the table, and
  the rank and line of the other 39, come back.
- **Any other reading**: in 10,000 draws of WS-00's 41 p's, none of the 24 passes in any.
- **The watchlist**: WS02-NOA and WS18-RDM by L5 as L7 reads it, none by the other reading. All 24 rows of the table
  and the nine ranges come back. No entry is promoted.
- **Section 4's table**: all six rows come back from the three power files. 5 of WS-02's 8 are at 95% or more at 0.05,
  and none of the others.

### Part 3. The words

- **The first page** stands for a new reader but for issue 1. It says what a rank IC is, what the two bars are and
  what "not shown" means, without a term left unexplained.
- **No "not shown" is softened**, and none is told as proof of no effect. "It is not proof that a signal is worthless"
  and "That does not turn a 'not shown' into a 'maybe'" stand together.
- **The nine verdicts** are told as "could have changed in the worst case" everywhere. "Could not have changed" is
  nowhere in the report.
- **No figure with no verdict is used as evidence** for or against an entry. The S&P 400's three rows in Section 3 are
  there because ruling L7 asks for the other reading.
- **What the hand-over asked of the report**, its seven points: each is done. WS02-DGPA's "yes" has its side beside it,
  and WS-18 is in `CLOSED` with its line in `READS_TOO`.
- **Two commit times of Section 12** are git's: 9:42am and 9:35pm on 29 Dec 2026.

## What could not be checked

- **The site as it runs.** Which words a visitor sees depends on what production has stored. Production was not read.
- **"None has been removed"** of the 38 labelled features (Section 12): no source dated after 3 Dec 2026 was found.
- **The data folder.** The dates of the seven builds are the logs' own.
- **That each workstream's rules came before its results.** It rests on each workstream's own review, not on this one.
- **The sentences of Sections 9 to 12 that hold no figure.**

## For the lead

- The five medium issues and the thirteen low ones wait for rulings. Each has its words.
- Section 6's list is what the site's words are changed by next. `site_words.csv` is offered as its start.
- One test of this check was wrong on its first run (it counted a line wrongly) and was put right. No rule was changed.
- The 37 places were held to their lines once before the first commit, to check what a search had handed back.
  The other rules were first run after it.

## How this was made, and how to make it again

- `research/reviews/closing_report/checks.py`: the rules, in its opening text. `held.csv`: 106 figures and
  quotations, each with its source, and what differs in 20 of them. `site_words.csv`: the 37 places.
  `tests/research/test_closing_review.py`: 24 tests, every one seen to fail first.
- Three searches were made by subagents, which changed nothing: the site's words, the sources of Sections 6 and 7, and
  the sources of the rest. Each line they handed back was held to its file by the script, or read, before it was used.
- To make it again: rename `results/checks.json`, commit it, and run
  `python -m research.reviews.closing_report.checks` from the working copy's top.
