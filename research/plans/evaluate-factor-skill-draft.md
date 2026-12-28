# The `evaluate-factor` skill: the text the owner approved, with his changes

Written 12 Dec 2026 by the lead session as a proposal. **APPROVED WITH
CHANGES by the owner that afternoon** (`research/CHANGELOG.md`, 12 Dec 2026, "an
afternoon session, 3:08pm"). His five changes are made below, and each step
is traced to `research/RULES.md` or to `PROGRAM.md` Section 6.

**THE SKILL IS SAVED** (12 Dec 2026, session 2, his point 3c: "Save the
skill with skill-creator, as Section 9A.1 says"), after his point 3a was
built: the harness now does what step 6 says. The saved file is the text
below, word for word, and a test holds it to this file
(`tests/research/test_evaluate_factor_skill.py`). To change the skill,
change the text here on his word, then the saved file.

Three sentences were added to the text he approved, each from a ruling of
his in session 2 and each his to strike: in step 6 ("a noise seed that is
written anywhere else in the registry files"), in step 8 (the report's one
line) and in step 12 (the FDR step's input). See the tables below.

One sentence was added to step 8 on 12 Dec 2026, session 4, on his word
("The skill's step 8: add that the S&P 400's report opens with "the S&P
400's clause" and gives no verdict at the tier. On my word."): "The S&P
400's report opens with "the S&P 400's clause" and gives no verdict at the
tier." Nothing else of the text is changed.

**CHANGED IN SESSION C1, 14 Dec 2026, on his rulings on report 01a** (his
words: "the skill with 6.4, 6.6, 4.9 and B1's and B2's changes"). Steps 1,
5, 6, 7, 10, 11 and 13 changed; the table "Changed in session C1" at the
end gives each change and its source. The sentences the lead wrote beyond
a ruling's own words are marked there, each his to strike.

**CHANGED IN SESSION C3, 14 Dec 2026, on his word on session C2's finding**
(each index a run of its own; the template's seed). Steps 1, 6, 7 and 13
changed; the table "Changed in session C3" at the end gives each change.

**CHANGED ON 22 DEC 2026, on his ruling 4 on report 01c (the words) and with
what the code of 20 to 22 Dec made out of date.** He saw each change old
beside new and approved them that day with three corrections (step 4's
imports, step 7's backticks, step 11's words after a clearance). Steps 1 to 7
and 11 to 14 changed; the table "Changed on 22 Dec 2026" at the end gives
each change.

**CHANGED THAT EVENING, on his word that work reaches `main` by pull
request** ("Change the words wherever they say otherwise"). Two sentences:
step 7 said "The lead commits it on main", and step 11 said "committed on
main". Both now say that it reaches main by pull request. **He ruled on 23
Dec 2026 that they stand.**

**CHANGED ON 24 DEC 2026, on the owner's rulings on report 02b, Section 5**: under
"The 40 items", when a blank may be read as zero (point 4), figures blank for two
bases (point 1), what a bank's revenue is (point 3), and the coverage by year that
an entry on gross profit gives; and, on his answer to its Section 6, "Below zero" and
"Another scale". The words are the lead's, each the owner's to strike.

## Where it lives

`.claude/skills/evaluate-factor/SKILL.md` in the repo, so that every
workstream session's working copy has it.

## The skill's text

```
---
name: evaluate-factor
description: "Use when a research workstream is about to test a candidate factor (feature) in the Factor Lab: registering it, building it, running the harness on both indexes, and reading the verdict. Not for production code and not for the lockbox."
---

# Evaluate one factor, the same way every time

The rules are research/RULES.md and research/PROGRAM.md Section 6. This
skill is the order of work. It adds no rule. If a step here and those two
disagree, stop and ask the owner.

## Before any number

1. REGISTER FIRST. In research/registry/ws_XX.yaml write the hypothesis, its
   id, its definition (exactly what is computed), its PREDICTED SIGN, its
   tier, and its noise seed, a number in WS-XX's range (XX,000,001 to
   XX,999,999) that no entry has used. Status "pre-registered", result "not
   run", n_variants_tried 1. Write the seed with no leading zero (WS-06
   writes 6000101, as the template does): one that starts with a zero is
   refused.
   THE PREDICTED SIGN IS ALWAYS +1: write every feature so that a higher
   value is the one predicted to do better. A minus sign, where one is
   needed, goes in the definition. The harness does not turn a feature
   round: its top fifth, its figure over SPY and its turnover are always
   about the highest values. The registry check refuses any other sign in a
   workstream's file.
   THE TIER. Tier A means the idea is a clear or likely predictor in Chen
   and Zimmermann's Open Source Asset Pricing: the reference quotes its name
   there. An idea that is not on it is tier B.
   The list's rating of the exact definition decides the tier: one rated
   neither clear nor likely is tier B, whatever a close relative is rated.
   Another window than the list's keeps the tier only if a paper uses that
   window, and the entry cites it. Where the list's words and its code
   differ, the code decides: open the code.
   Write too the prior evidence (where Hou, Xue and Zhang (2020) disagree,
   say so), the rough size and the horizon you predict, the test plan, and
   for a tier B entry you do not expect to work in both indexes, the reason.
   The registry check asks for none of these, nor for the definition or the
   reference; the red team reads them all.
   You may register a batch of entries in one commit and build their
   features in one commit or a few. They are then run one at a time.
   A NEW WORKSTREAM REGISTERS ONE MORE ENTRY, WSXX-ALL, in the same commit
   as all its others and before any of them runs: the equal-weight average
   of their ranks. See "The combination entry", below.
   An entry that only checks the harness is the lead's: it is in
   phase-1.yaml to phase-4.yaml, with harness_check: true. Those files have
   no seed range, and the registry check does not open the reports they name.
   The template, research/registry/ws_XX.yaml (its workstream keeps the
   hyphen, though the file's name has an underscore):
       workstream: ws-XX
       registered_on: YYYY-MM-DD
       registered_by: the session that registers it
       questions:
         - id: WSXX-SHORT-NAME
           name: the feature, in a few words
           hypothesis: what is predicted, and why
           definition: exactly what is computed, so that a higher value is the one predicted to do better
           tier: A
           reference: for tier A the paper, and the idea's name in Chen and Zimmermann's list; for tier B none
           prior_evidence: what the papers found, for and against, and in large stocks where they say
           predicted_sign: 1
           rough_size: the mean rank IC you expect, for example 0.02
           horizon: 21 trading days
           test_plan: what is run, and what would count against the hypothesis
           reason_for_one_index: for tier B, why it may not work in both; else none
           noise_seed: 6000101
           status: pre-registered
           n_variants_tried: 1
           result: not run
   Then commit it: the hook is the check. The pre-commit hook runs the
   research tests and refuses the commit on any failure or error. Make no
   second run by hand just before a commit, and never bypass the hook (no
   --no-verify). READ THE LINE the hook prints: the last line of pytest,
   which says how many passed and whether any failed or stopped with an
   error (for example "2,160 passed, 3 skipped"). An exit code is not the
   line, and neither is "it finished". If the commit is refused, show the
   lines that start FAILED with the last line, and stop. Only after the
   commit, compute.
   A commit of nothing but run files, recorded results or notes runs a short
   set of the tests, in about half a minute. Any other runs them all, and so
   does the one that holds your HANDOFF.md, a session's last. "All" leaves
   out a closed workstream's tests where nothing they read has changed. The
   hook says which it ran, and why.
2. A variant is a new entry. Another window, transform or lag is a variant,
   and so is another universe than the two indexes. One entry covers both
   indexes: the S&P 400 is its second run, not a second entry. Every
   variant is registered and counted, the failures included.
   An entry close to a row already seen (REVIND after a report's
   sector-neutral row, say) is allowed only if its definition was committed
   before that row was seen. Otherwise it goes to the owner.

## Build

3. Write the feature, in research/lab/features/ws_XX/, as
   research.lab.features.interface.Feature with its
   Label (id, workstream, inputs, lag_rule, expected_sign, literature_ref).
   The Label's id and sign are the entry's, and its workstream is written as
   the registry file writes it (ws-06). No code compares the two
   workstreams: write it right, the report prints it. Its inputs are never empty: a
   feature that reads only the month's names says ("the month's names",).
   The feature reads only the view it is handed. Asking for anything dated
   after the as-of day raises Lookahead: that is an error to fix, never to
   catch. The combination has a module of its own, combined.py: see "The
   combination entry", below.
   A feature built from counts takes the difference of the counts first and
   divides after: (ups - downs) / 231, not ups / 231 - downs / 231, which
   gives two equal names different last digits, and ranks them apart.
4. Test first, and see the test fail. A test makes its own small panel, with
   a row dated after the as-of day that the feature must not see:
       from datetime import date
       import pandas as pd
       from research.lab import calendar
       from research.lab.features import interface
       month = calendar.Month("2020-03", date(2020, 2, 28), date(2020, 3, 2))
       rows = {"date": [date(2020, 2, 3), date(2020, 3, 2)], "key": ["AAA", "AAA"], "x": [1.0, 9.0]}
       panel = interface.Panel(None, [month], {"2020-03": ["AAA"]}, universe="sp500", tables={"mine": pd.DataFrame(rows)})
       assert feature.values(panel.at(month.as_of)).to_dict() == {"AAA": 1.0}
5. Prices, filings and returns come only through the lab's doors
   (research.lab.prices, research.lab.loader, research.lab.returns). Every
   script starts on the lab's scratch database:
   research.lab0.guard.use_scratch(research.lab.paths.scratch_db()). With no
   path it opens another file, an empty one in your own worktree. A script
   that should make no call, and any script that asks the engine for bars,
   also runs inside research.lab.pull.no_network(). Run a script from the
   worktree's top as a module, python -m research.workstreams.ws_XX.<script>:
   run by its path, it cannot import the lab. In every shell that runs one,
   set RESEARCH_DATA_ROOT to the main folder's research/data: a worktree
   holds no data, and without it the run stops with DataMissingError. A
   workstream pulls no data: it
   writes a request in research/requests/ and the lead pulls. A result is
   written only through research.lab.results.write_new; a new feature's
   report is written by evaluate itself (step 7). No file under
   research/workstreams/ names phase-3.yaml or P3-FREEZE. Scans in the
   research tests refuse a commit with a script that has neither the scratch
   start nor no_network, asks for bars outside no_network, writes a result
   another way or names the freeze.

## What a feature is handed, and what it is not

`one = view.name(key)` is one name as the loader hands it over. Everything is
cut off at the as-of day, the day before the month is entered.

| What | Handed | How, and what to know |
|---|---|---|
| The month and its names | yes | `view.keys()`, `view.month`, `view.as_of`, `view.universe` |
| Closes | yes | `one.prices["close"]`: split-adjusted, with no dividends, from 4 January 2016 and only since the name's last cut |
| The newest close as traded | yes | `one.raw_close` |
| Splits | yes | `one.splits`: (first day on the new basis, factor) |
| Company numbers, by the day each became public | if asked for (step 6) | `filed.figures(view, "net_income")`, from `research.lab.features import filed`: a row a name, with value, before (a year earlier, under the same tag), tag, period_end, stands_in and may_be_zero. 40 items, below. It reads `view.table("filed_figures")` and `view.table("filed_for")`; do not read them yourself. **Use this for a new entry** |
| Market caps | if asked for (step 6) | `filed.market_caps(view)`, from `view.table("market_caps")`: the lab's own. January 2016 has none. `filed.market_cap_counts(view)` says where each share count came from and how old it is. Read "The market caps", below, first |
| The engine's filed figures | yes | `one.pit`, as first filed, by the day filed: revenue, gross_profit, net_income, eps_diluted, equity, assets, liabilities, long_term_debt, shares. `{}` where the lab has no filings. Single quarters, most often with no fourth: four of them added up are not a year |
| Which company it is | yes | `one.cik`, `one.key`, `one.ticker`, `one.as_of`, `one.notes` |
| An earlier scoring day | yes | `view.at(day)`, or `view.name(key, on=day)`. A later one raises Lookahead |
| A costly step shared by features | yes | `view.remember(tag, build)`, kept for the one day |
| SIC codes | if asked for (step 6) | `view.table("sic_codes")`: date, key, sic; read the rows dated `view.as_of`. Today's code applied to the past: limit WS00-L1, printed in the report. A name with no code has no row |
| SPY's closes | if asked for (step 6) | `view.table("spy_closes")`: date, close. Total-return closes: dividends are in it, and a name's own closes have none. Read its changes, never its level: later dividends move an old level. The first month has no row |
| Data of your own | after a request | `view.table(name)`: a panel table with the day each row became public |
| Open, high, low and volume | no | They are in the raw files: a request |
| Dividends | no | A request |
| A sector | no | `one.profile` is blank. The harness makes the sector-neutral row itself |
| The French factors | no | Not in features (the owner, 23 Dec 2026): no day is known on which each value became public. The report's Section 10 measures exposure to them |
| A return, a control's value, another feature's value | no | The harness holds them |

### The 40 items of `filed.figures(view, item)`

Twelve months, in dollars: revenue, cost_of_revenue, gross_profit,
operating_income, pretax_income, income_tax, net_income, interest_expense,
overheads, research_and_development, depreciation, operating_cash_flow,
capital_spending, dividends_paid, buybacks, shares_sold, debt_raised,
debt_repaid. Balances, in dollars: assets, liabilities, equity, cash,
short_term_investments, current_assets, current_liabilities, receivables,
inventory, payables, plant, goodwill, retained_earnings, long_term_debt (due
after a year), debt_due_in_a_year (long-term debt falling due),
short_term_borrowings (short from the start), current_debt_all (both of those),
long_term_debt_total, minority_interest, preferred_stock. Share counts, on the
day's basis: shares_engine_tag, shares_cover_page. Their tags in order are
research.lab.filed_figures.ITEMS.

**A blank is not a zero.** A figure is blank when its period ended over 200 days
before the as-of day; ask for less with max_age. A blank "no buyback line" may be
read as zero only if the registered definition says so, and only where
may_be_zero is True: the company's operating_cash_flow is there, and by that day nothing but zero had been filed for the
line, under any tag on the lab's lists, in its twelve months (for a balance, up to 374 days back). The zero is for
that cash flow's period_end. Revenue alone falls back to the last full year,
up to 400 days old, marked stands_in. Banks and property companies have no gross
profit and no current assets: the definition says what the entry does with them.

**What `may_be_zero` means.** That nothing but zero was filed under this item's tags or any other tag for the same line
(research.lab.filed_other_tags), a balance being looked for up to 374 days back. It does not mean that the company has none.
The lists are not complete: it may have filed the line under a tag outside them. So it is given only for the 16 items of which a company can truly have none, and
is False for every other: buybacks, dividends_paid, shares_sold, debt_raised, debt_repaid;
long_term_debt, debt_due_in_a_year, short_term_borrowings, current_debt_all,
long_term_debt_total; short_term_investments, minority_interest, preferred_stock,
goodwill, inventory, research_and_development. Where all five debt items are blank but an
interest cost above zero was filed in the same twelve months, none of the five may be zero.

**The year before**, the column `before`, is the figure first filed for that period; a later version is never used.
Where the period had been filed again, by the as-of day, at a value over 10% from the first, it is blank. It can still
be another business's: after a merger in which the other side counts as the buyer, a balance at a quarter's end is
seldom filed again. It is there less often than the figure, so an entry on a change over a year gives the coverage of
`before`, by year. Share counts are not blanked so: a second value is most often a split's, which the lab puts in itself.

**As first filed.** Every figure is the value first made public for its period; a later correction is never used.

**Which forms are read.** 10-K, 10-Q, 20-F and 40-F, with their amendments. So a new company has nothing until its
first quarterly or annual report.

**Whose filings a name is handed.** Those of the company it was that month, by the lab's lists. JCI, CB, KNX and AVGO
are blank in 14 member months of 2015 to 2017, where the lists had another company and its own is not on disk; ARRS has
nothing in its first month. After a change of company not ruled carried on, the earlier one's figures stand until the
new one reports: late, never early. A new holding company hands over its own small balance sheet until its first report
after the merger. DISCK has no filings and no price file.

**Two items together.** To take one item from another, or to divide one by another, use only names whose two
period_end are the same day. gross_profit and assets differ in 3.4% and 2.3% of the member months that have both.

**A figure blanked by a ruling** (two bases, below zero) comes with no tag and no period_end, like a line that was
never filed. For the 16 items, may_be_zero is False for the first; for the others nothing in the row tells them apart.

**Two bases.** Twelve months are the year, plus the year to date, less the same part of the year before. Where that
earlier part had been filed again, by the figure's day, at a value over 10% from the first, the figure is blank: no
later tag and no older period fills it. Revenue alone may then use its last full year, from the same tag. Where the
earlier part was not filed again there is nothing to compare, and a wrong figure can stand: a known limit.

**Below zero.** A figure below zero is blank, in the same way, in the 23 lines that can never be: money paid out or
received, things owned, most amounts owed, and share counts (research.lab.filed_figures.NEVER_BELOW_ZERO). Not in
revenue, income, tax, cash flow, equity, retained earnings, a cost, depreciation or debt due in a year.

**Another scale.** Some reports give a figure a thousand or a million times too large or too small, and nothing blanks
it: a known limit. An entry that uses a change in the filed share count says in its registered definition what size of
change it treats as blank. For a company's size use filed.market_caps, which these slips do not reach.

**The market caps.** The newer of two filed share counts, at most 200 days old, at the as-of day's close. 73 names with
more than one class of share, and Carnival to 7 May 2026, use a quarter's AVERAGE, at most 280 days old: it can be 5%
to 10% under all the classes together. GOOGL's is every class at GOOGL's price; GOOG has none. A blank is not a small
company: after the first month 3.37% of member months have none in the S&P 500 (30.6% of Telecom / Media) and 3.37% in
the S&P 400, so give the coverage by sector. Blank too: while a new count waits for a second filing; a count from before
a deal completed within 24 months of an S-4; JCI through 31 Oct 2016. A deal with no S-4 can leave an old count standing.
81 member months go by a ruling: the balance sheet's count for CPAY, GXO, JBHT, PCG, GNW and DLTR, none for RGA, PR and AA. Known and left: GRMN's count is 4% to 10% too large to Jan 2020, CZR's is old on 30 Oct 2020, and GME's and RGEN's of autumn 2026 are not settled.
A count filed on the as-of day is used even if it came after 4pm New York. More: research/lab/README.md.

**A bank's revenue is before its interest cost.** Most come from the tag `Revenues`, which is larger than the "total
revenue" the bank prints and moves with interest rates. An entry that uses revenue says what it does with banks.
An entry that uses gross_profit gives its coverage by year: it is thinner in 2016 to 2018.

Ten items come from tags that do not all mean the same. The first with a figure in date is used, and the row's tag says which:

| Item | Its tags in order, and what each means |
|---|---|
| net_income | `NetIncomeLoss`: the parent's. `ProfitLoss`: the whole group's, minority holders' share in it. `NetIncomeLossAvailableToCommonStockholdersBasic`: after preferred dividends |
| equity | `StockholdersEquity`: the parent's. `StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest`: the whole group's, minority holders' share in it |
| pretax_income | `IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest`: with the profit from part-owned companies. `IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments`: without it |
| interest_expense | `InterestExpense`: all interest. `InterestExpenseDebt`: on debt alone. `InterestAndDebtExpense`: with other costs of debt. `InterestExpenseNonoperating`: outside operations |
| research_and_development | `ResearchAndDevelopmentExpense`: all of it. `ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost`: without research bought with another company |
| operating_cash_flow | `NetCashProvidedByUsedInOperatingActivities`: all of it. `NetCashProvidedByUsedInOperatingActivitiesContinuingOperations`: without businesses being sold or closed |
| capital_spending | `PaymentsToAcquirePropertyPlantAndEquipment`: on plant and equipment. `PaymentsToAcquireProductiveAssets`: with software and other intangibles |
| dividends_paid | `PaymentsOfDividendsCommonStock`: to common holders. `PaymentsOfDividends`: to preferred and minority holders too |
| short_term_investments | `ShortTermInvestments`: all of them. `MarketableSecuritiesCurrent`: securities alone. `AvailableForSaleSecuritiesDebtSecuritiesCurrent`: one class of debt security |
| receivables | `AccountsReceivableNetCurrent`: owed by customers. `ReceivablesNetCurrent`: with loans and all else owed |

Nine more have more than one tag, nearer in meaning, and the figures can still be apart:

| Item | Its tags in order, and what each means |
|---|---|
| revenue | `Revenues`: the total. `RevenueFromContractWithCustomerExcludingAssessedTax`: from customers' contracts alone, so no rent, insurance or interest. `RevenueFromContractWithCustomerIncludingAssessedTax`: the same, with sales taxes in it. `SalesRevenueNet`: sales, the tag in use before 2018 |
| cost_of_revenue | `CostOfRevenue`: all of it. `CostOfGoodsAndServicesSold`: of goods and services sold |
| depreciation | `DepreciationDepletionAndAmortization`: with depletion and amortization. `DepreciationAmortizationAndAccretionNet`: net of accretion. `DepreciationAndAmortization`: without depletion |
| shares_sold | `ProceedsFromIssuanceOfCommonStock`: common stock. `ProceedsFromIssuanceOrSaleOfEquity`: any equity, preferred stock too |
| debt_raised | `ProceedsFromIssuanceOfLongTermDebt`: long-term debt. `ProceedsFromIssuanceOfDebt`: short-term debt too. `ProceedsFromDebtNetOfIssuanceCosts`: less what it cost to raise |
| debt_repaid | `RepaymentsOfLongTermDebt`: long-term debt. `RepaymentsOfDebt`: short-term debt too |
| cash | `CashAndCashEquivalentsAtCarryingValue`: cash. `CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents`: with restricted cash in it |
| long_term_debt | `LongTermDebtNoncurrent`: without leases. `LongTermDebtAndCapitalLeaseObligations`: with finance leases in it |
| debt_due_in_a_year | `LongTermDebtCurrent`: without leases. `LongTermDebtAndCapitalLeaseObligationsCurrent`: with finance leases in it |

**An item is what the company tagged, not a definition.** One company's long_term_debt_total
in 2017 is its mortgage notes, 40% of its debt; one's gross_profit is its homebuilding alone.
And three items can be made from two lines where no tag has them, and the row's tag then
names both: gross_profit (revenue less cost of revenue), liabilities (assets less equity)
and long_term_debt (all of it less the part due in a year).

An entry that uses the level of interest_expense, short_term_investments or
receivables gives, in its findings report, the share of its values that came from each tag
(filed.share_by_tag, on the tag columns of its months).

The score's four controls still skip the fourth quarter on about 84% of
name-dates, and these figures do not. So a value or quality entry can look new
only because it repairs that flaw. Its findings report says so beside the
incremental row.

## The combination entry, WSXX-ALL

One for each new workstream (WS-06 has none: its results were seen first): the
plain average of all its entries' ranks. It is tier B and one test. Several weak
signals of one idea, averaged, can make a stronger one.

The template of WSXX-ALL, the last entry of the file. The registry check holds
its definition to these words and `combines` to every other entry of the commit:

       - id: WSXX-ALL
         name: the equal-weight combination of this workstream's entries
         combines: [WSXX-SHORT-NAME]
         hypothesis: what is predicted, and why the entries add up
         definition: >
           The plain average of the ranks of every entry named under combines.
           Each month, inside the index: each entry's values are ranked over
           the names that have one and put on a scale from -0.5 (lowest) to
           +0.5 (highest), where equal values share a rank; an entry with fewer
           than 20 names that month counts as blank for all. A name's value is
           the sum of its ranks divided by the number of entries, blanks
           included, so that a blank adds nothing; it is rounded to 12 decimals
           before it is ranked. A name with a rank in fewer than half of the
           entries has no value.
         tier: B
         reference: none
         predicted_sign: 1
         rough_size: the mean rank IC you expect, for example 0.03
         horizon: 21 trading days
         test_plan: what is run, and what would count against the hypothesis
         reason_for_one_index: none
         noise_seed: 6000199
         status: pre-registered
         n_variants_tried: 1
         result: not run

It gives a reason for one index only where every member has one. Its feature is
in research/lab/features/ws_XX/combined.py, which writes no signal again:

       FEATURE = combination.of("WSXX-ALL", "ws-XX", [one.FEATURE, two.FEATURE])
       TABLES = ("filed_figures", "filed_for", "market_caps")

`combination` is research.lab.features.combination, the features are the entries'
own in the order of `combines`, and TABLES is every lab table any of them reads.

THE ORDER OF WORK. All entries and WSXX-ALL are registered in one commit. All are
built. Then, before the first entry runs, a script shows for each index that each
gives enough values: at least 20 names with a value in at least half of the
window's months, in both indexes. It reads no return. Commit its file each time:

       python -m research.lab.enough_values ws_XX sp500

It writes results/enough_values_sp500.json. An entry that does not give enough is
taken out of `combines` by a dated line in WSXX-ALL, committed before the first
run. It stays in the registry with the reason, and still counts as a test. Then
the two files are renamed (_run1) and the script is run on the list that is left.
A dated line reads:

       taken_out:
         WSXX-SHORT-NAME:
           date: 2026-12-28
           reason: fewer than 20 names in more than half of the sp400's months

After the first run no member is taken out for any reason: one that is "not
shown" stays in. Where one is found faulty, or its report is stamped, the case is
ruled on and the combination waits. The combination is run last. An entry
registered later is not in it, and there is no second combination.

## Run

6. Write the run script and commit it. One entry at a time. The run script takes the index.
   Each index is a run of its own: run it for the S&P 500 ("sp500"), commit
   that run's files (step 7), then run it for the S&P 400 ("sp400") and
   commit that run's. In each run:
       settings = research.lab.run_settings.for_index(index)
       config = settings.config(settings.months_in(), purpose="new_feature",
                                source=settings.source())
       report = research.lab.harness.evaluate(feature, config)
   New data comes in as a panel table with a "date" column, the day it
   became public, passed as settings.config(..., tables={name: table}) and
   read in the feature only through view.table(name). A feature module
   never opens a file: a scan fails one that does.
   The lab's own tables need no request. Ask for the ones the feature
   reads, and no other: tables=settings.lab_tables("sic_codes", "spy_closes"),
   or for company numbers all three of
   settings.lab_tables("filed_figures", "filed_for", "market_caps").
   Each is held to its hash, the report names it with its known limit, and
   any other table under one of these names is refused.
   Pass no seed, no tier and no tier_b by hand, and nothing else: under
   "new_feature" the Config is exactly what these lines make, and anything
   passed by hand is refused. The harness reads the feature's registry
   entry by its id and takes the tier, the predicted sign and the noise
   seed from it. It refuses an id with no entry, an entry that is not
   "pre-registered", a registry file with uncommitted changes, a noise seed
   that another entry's seed field or a gate's recorded seed holds, that
   starts with a zero or that is outside XX,000,001 to XX,999,999, a tier,
   sign or seed changed since the entry was first committed, and a Label
   whose sign is not the entry's. It refuses a working copy that is not
   clean, and takes its own stamp: the report names the commit. It stops
   the run on a name the price door refused for any reason but "no price
   file", and on a value that is not a number. It refuses a feature when no
   month has at least 20 names with a value and at least two different
   values among them: no run is used. It makes Tier B's bar in every run,
   and the report gives the verdict at the registered tier. Note: the
   registry rule lives in the harness, so a workstream's numbers come only
   from the harness. The returns door checks no entry.
   months_in() gives discovery and validation only (January 2016 to May
   2024). The lockbox (June 2024 on) is refused by the harness and by the
   returns door. Do not work around it. Do not put a run's settings
   together any other way.
7. evaluate writes the run's files itself, into
   research/workstreams/ws_XX/results/: its record before any return is
   read (`<ENTRY-ID>_<index>_record1.json`), then its noise features' t
   values (`<ENTRY-ID>_<index>_noise1.json`), from which every noise bar can
   be made again (research.lab.noise_file.bars_again), then its report
   (`<ENTRY-ID>_<index>.json` and `.md`). harness.write refuses a new feature's
   report. Commit each run's files, unchanged, before the next index is
   run: the hook is the check. The harness refuses a working copy that is
   not clean, so the S&P 400's run is refused while the S&P 500's files are
   uncommitted. When a run's own files are what make the working copy
   unclean, commit them: never delete, clean, stash or check them out.
   One report per entry and index: a second run is refused. A run counts
   from its record, so one that stops partway counts: commit its record and
   tell the lead. A run again is made only on the lead's recorded word, a
   runs_again line in one of the lead's files, phase-1.yaml to phase-4.yaml.
   It reaches main by pull request, and you merge main into your branch. First
   rename both files of the earlier report, the .json and the .md (_run1),
   and commit that; after a run that stopped partway there is no report to
   rename, and the line names its record. A result is never written over.

## Read the verdict as the harness gives it

8. THE HEADLINE (rank IC, 21 trading days, every month, in the S&P 500): it
   clears the bar only if it clears BOTH the Student's bar and the noise
   bar. Tier A: both bars at 5%. Tier B: both bars at 0.5%. The report's
   first section gives it in one line, "The verdict at the registered
   tier": "not shown", or "clears both bars". The S&P 400's report opens
   with "the S&P 400's clause" and gives no verdict at the tier. The
   Markdown prints these words in capitals ("NOT SHOWN", "YES"); record them
   in small letters, as step 13 does.
9. THE SIGN ROWS: by split, discovery and validation, "the predicted sign:
   yes or no"; the incremental IC, "in the predicted direction: yes or no".
   Their noise bars are shown beside them and no verdict is taken from
   them.
10. 63 and 126 trading days: the fixed offset's verdict, by both bars. It
    is not part of a tier's rule. 252: figures only. Every other row is
    figures with no verdict. Do not quote a row without a verdict as
    evidence: a figure with no verdict is not cited as evidence for or
    against a feature, in a findings report or anywhere else. The verdict
    is the harness's: you do not give one. The price-only figure beside
    the headline (returns from the split-adjusted closes) is a figure with
    no verdict. The report says in how many months equal values cross the
    edge of a fifth: in those the ticker decides which of them are in which
    fifth, so read the quintile, top fifth and turnover rows with that in
    mind. A by-sector row with no rank IC is blank, and a line under its
    table says why.
11. If the report is stamped "suspect" (a mean rank IC of 0.10 or more,
    either sign), treat it as a bug until explained, and STOP: the second
    index is not run until the owner rules, and the harness refuses it. Commit
    the run's files. The entry reads "suspect: with the lead", with the
    result in step 13's words and that report's path; the registry check
    names the report under any other status. The lead clears it in a
    clears_<date> line of phase-1.yaml to phase-4.yaml. It reaches main by
    pull request, and you merge main into your branch. Then the entry goes back to
    "pre-registered" with the result "not run in the sp400; the sp500 run,
    stamped and cleared" (the check asks that a pre-registered entry's
    result start with "not run"), the second index is run, and step 13
    records both.

## Promotion is Section 6.4's, not yours

12. Tier A promotes only if all of these hold:
    - the predicted sign in discovery and validation;
    - the S&P 500 headline clears both bars at 5%;
    - the incremental IC is in the predicted direction;
    - it does not reverse in the S&P 400: the S&P 400's headline mean IC is
      on the predicted side. That is judged by its sign; its bars are
      shown, and no verdict is taken from them;
    - it survives the FDR step, which the lead runs across the program:
      Benjamini-Hochberg at 10%; one test per registered entry, its S&P 500
      headline; every variant and every failure counts; an entry's p is
      the larger of its Student's p and the share of the 20,000 noise
      features at or beyond its |t|; an entry registered as a harness
      check is outside the family. The S&P 500's report prints that p as
      the FDR step's input: no verdict is taken from it.
    Tier B: the same, with the headline at both bars at 0.5%, and it must
    work in both indexes: the S&P 400's headline clears both bars at 5%;
    or, with a reason registered before its run (reason_for_one_index), it
    does not reverse there.
13. Record the result in the registry entry as the reports give it, only
    when both reports are committed: the status "tested (<date>)", the
    result, and report_path, the two reports' JSON paths as a list. The
    result reads the S&P 500 report's verdict ("not shown" or "clears both
    bars") and the S&P 400 report's clause in their own words: "on the
    predicted side: yes", "no" or "no figure", and for tier B also "clears
    both bars at 5%: yes", "no" or "no figure". PUT THE RESULT IN QUOTES:
    the clause holds a colon, and YAML cannot read the line without them:
       result: "not shown (t 1.20); the S&P 400, on the predicted side: yes"
    The registry check opens each report an entry names: there must be one
    for each index, the harness's own for that entry, with the entry's
    tier, sign, seed and words, unchanged since the commit that added it,
    and not stamped unless the lead has cleared it. A failure is recorded
    like a pass: every variant and every failure counts.

## If the data looks wrong

14. Apply the materiality rule. An item that touches no member month in the
    test window, or moves no member hold by more than 1%, is recorded as a
    known limit, in your findings report under "Data". An item above that
    line is brought to the owner; nothing is fixed before his word, and a fix is
    recorded with what it touches before it is made.
```

## His five changes, and where each is

| His change | Where |
|---|---|
| Steps 9 and 12: the incremental row is "in the predicted direction", not "positive" | Step 9; step 12, third line |
| Step 6: no seed, tier or tier_b passed by hand; the harness takes them from the registry (3a) | Step 6: the call passes none, and the paragraph under it says what the harness takes and what it refuses |
| Step 12: the S&P 400 and FDR clauses as in 6.4's new readings | Step 12, in the words of Section 6.4 as edited on 12 Dec |
| Step 1: say what "read the line" means | Step 1, second paragraph |
| Each step traces to `RULES.md` or Section 6; a step that does not is added to Section 6 or cut | The table below |

## Each step, and the rule it comes from

Section 6 is `PROGRAM.md` Section 6 as edited on 12 Dec 2026 (it calls the owner
"Delta").

| Step | Comes from |
|---|---|
| 1. Register first; tests alone; read the line; commit; then compute | Section 6.4, "What an entry registers before its run". Section 6.5, "A rule, tolerance or sample is written down and committed before the data it judges is read". `RULES.md`, "The tests and the commit are two commands" (added 12 Dec) |
| 2. A variant is a new entry | Section 6.4: "A variant (another window, transform, lag or universe) is an entry of its own"; the FDR step, "Every variant and every failure counts" |
| 3. The feature and its Label; Lookahead | Section 6.5, "One door": "a feature reads only what the feature interface hands it, cut off at its as-of day" |
| 4. Test first | `RULES.md`, "How code is written and committed": "Test first, and see each test fail" |
| 5. The lab's doors; `no_network` | Section 6.5, "One door". `RULES.md`, "Added on 7 Dec 2026": "A script that should make no call runs inside `pull.no_network()`" |
| 6. The run, on both indexes, from `run_settings` and the registry | Section 6.1 (two universes, each reported separately). Section 6.3 (discovery and validation; the lockbox). Section 6.4, "What an entry registers before its run". Section 6.5, "One door" (`research.lab.run_settings`). `RULES.md`: a script is committed before the data it judges is read |
| 7. Save; never write over; say why it is run again | `RULES.md`, "How a measurement is made": "A result file is never written over", and how a script is run again: "rename its earlier result (`_run1`, ...) and commit it first, with a line saying why it is run again" (his words of 12 Dec, session 2) |
| 8. The headline, both bars | Section 6.2, item 1. Section 6.4: the headline is judged in the S&P 500; both bars; Tier B's bar |
| 9. The sign rows | Section 6.4, "Where a tier judges a row by its sign, it is judged by its sign" |
| 10. 63, 126 and 252; every other row; no verdict, no evidence | Section 6.1, horizons. Section 6.4, its last two lines, and "The verdict is the harness's". "Do not quote a row without a verdict as evidence" comes from Section 6.4's last line: "A figure with no verdict is not cited as evidence for or against a feature, in a findings report or anywhere else" (added on his written approval, 12 Dec, session 2) |
| 11. The suspect stamp | Section 6.5, "The suspect stamp" |
| 12. Promotion | Section 6.4: the two tiers and the readings under them |
| 13. Record the result | Section 6.4: "a session records it as the report gives it"; "Every variant and every failure counts" |
| 14. The materiality rule | Section 6.5, "Data faults found from Phase 2 on". `RULES.md`, "Added on 8 Dec 2026" |

**Added to Section 6 so that a step has a source** (both are in the
changelog note of the Section 6 edit, for him to strike):

- Section 6.4, "What an entry registers before its run": steps 1, 2, 6 and
  13 come from it.
- Section 6.5, "One door", now names `research.lab.run_settings`: step 6's
  "Do not put a run's settings together any other way" comes from it.

**Cut, because no rule in `RULES.md` or Section 6 says it:**

- Step 1 asked the registry entry for "its inputs, its lag rule". They are
  on the feature's Label (step 3), which the feature interface requires.
- Step 4: "Made-up numbers only in tests."
- Step 7: "and say why it was run again." **BACK IN, on his answer in
  session 2 (12 Dec):** the rule went into `RULES.md`'s line on running a
  script again, and step 7 says it.
- Step 10: "Do not quote a row without a verdict as evidence." In its
  place, Section 6.4's words: the verdict is the harness's. **BACK IN, on
  his answer in session 2 (12 Dec):** its rule was added to Section 6.4 on
  his written approval, and step 10 says it, traced to that line.

So two of the four stay cut (the entry's inputs and lag rule; "Made-up
numbers only in tests"), as he said: "The four sentences cut from the
skill: stand, except two."

## What step 6 rests on

- `research.lab.run_settings` is built (12 Dec, on his word), with a check
  on the real tables that it gives, for the S&P 500, exactly what the gate
  checks ran on (`results/run_settings_check.json`).
- **BUILT IN SESSION 2 (12 Dec): the harness reads the registry (his point
  3a).** `research.lab.harness` and `research.lab.registry.registered`;
  `tests/research/test_lab_harness_registry.py` and
  `test_lab_registered.py`. Under "new_feature" a seed, a Tier B switch or
  a size of noise passed by hand is refused, so step 6's call is the only
  one that runs.
- A fresh worktree can make step 6's settings on the real tables once
  `RESEARCH_DATA_ROOT` names the data folder
  (`results/fresh_worktree_check.json`).

## One change of form, found when the skill was saved (session 2)

The description he approved was written over four lines with no quotes. It
holds a colon ("the Factor Lab: registering it"), and a skill's header is
read as YAML, where that is an error: skill-creator's validator refused
the file ("mapping values are not allowed here"), and the skill would not
have loaded. The description is now on one line, in quotes. ITS WORDS ARE
NOT CHANGED.

## Added in session 2 to the text he approved, and where each comes from

| Added | Comes from |
|---|---|
| Step 6: "a noise seed that is written anywhere else in the registry files" | His answer, point 4: "3a refuses a noise seed that any other entry in the working copy's registry files uses". Section 6.4: "its noise seed, a number no other entry has used" |
| Step 8: "The report's first section gives it in one line, "The verdict at the registered tier": "not shown", or "clears both bars"." | His point 3a: "the report gives the verdict at the registered tier"; Section 6.4, "What an entry registers before its run". "not shown" is his word; "clears both bars" is the lead's |
| Step 12: "The S&P 500's report prints that p as the FDR step's input: no verdict is taken from it." | His answer, point 5: "The report prints the FDR step's p: yes, the larger of the two p's, labelled as the FDR step's input, with no verdict taken from it" |

The first row above (step 6, "a noise seed that is written anywhere else in
the registry files") no longer holds: see the next table.

## Changed in session C1 (14 Dec 2026), and where each change comes from

His rulings of 14 Dec 2026 on report 01a are in `research/CHANGELOG.md`,
2026-12-14, "SESSION A, 9:07am", with his answers in "SESSION B1, 10:05am"
and his word in "SESSION B2" and "SESSION C1". "The lead's" marks words
written beyond a ruling's own, each his to strike.

| Step | Changed | Comes from |
|---|---|---|
| 1 | The file is `ws_XX.yaml`; the seed in WS-XX's range; `n_variants_tried 1`; the template | 6.5 (the underscore); 6.15 (the range, `registry.seed_range`); 6.6: "A template entry in the skill, with the file's header lines and every field; n_variants_tried is 1 for each entry". The template passes `registry.check_file` and the test count (`tests/research/test_evaluate_factor_skill.py`). Its `hypothesis` and `reference` fields are the lead's: the check reads neither |
| 1 | "Write the seed with no leading zero" | The lead's, from a measurement of 14 Dec 2026: YAML reads 06000001 as 1,572,865 (an octal number), and 09000001 as text; the harness would refuse either |
| 1 | The hook is the check; no second run by hand; never bypass it; read the line it prints; show the FAILED lines and stop | 6.4: "Reword the skill's step 1 to match "the hook is the check"", in the words of `RULES.md` (12 Dec 2026, session 3, for a workstream too) |
| 5 | The scratch start or `no_network`; a script that asks the engine for bars inside `no_network`; results only through the door; the freeze's file never named; the scans refuse a commit | 4.7 and 1.4 ("The scans cover research/workstreams/** and catch any write into a results folder, and a script with neither the scratch start nor no_network"); 3.3 ("Any script that asks the engine for bars runs inside no_network"); his word on B1's first reading ("a scan fails if any file under research/workstreams/ names phase-3.yaml or P3-FREEZE"). `research.lab.rule_scan` |
| 6 | New data as a panel table read through `view.table`; a feature module never opens a file | 6.1, his words: "New data comes in as a panel table with a "date" column, the day it became public, and a feature reads it only through view.table. A feature module never opens a file; a scan test fails one that does" |
| 6 | Nothing else passed by hand; the Config exactly what these lines make | 6.2 with 4.3, 4.2, 1.3 and 6.7 (built in B2) |
| 6 | The seed refused if another entry's seed field or a gate's recorded seed holds it, or outside the range (replacing "written anywhere else in the registry files") | B1: the seed rule of 14 Dec 2026 (`registry._held_elsewhere`) and 6.15's range |
| 6 | A working copy that is not clean is refused; the harness takes its own stamp | 4.4, built in B1 |
| 6 | The run stops on a name the door refused for another reason than "no price file", and on a value that is not a number | 4.6 and 4.12, built in B2. The sentence is the lead's |
| 6 | "the registry rule lives in the harness, so a workstream's numbers come only from the harness" | 4.9, his answer: "one line in the skill: the registry rule lives in the harness, so a workstream's numbers come only from the harness". "The returns door checks no entry" is the lead's |
| 7 | `harness.write(report, folder)` with no name; one report per entry and index; a run again only on the lead's `runs_again` line | 4.5 and his choice A, built in B2 |
| 10 | The price-only figure, a figure with no verdict | 1.2: "Every report gives a price-only headline beside the total-return one: a figure, no verdict" (built in C1). The sentence is the lead's |
| 11 | The entry reads "suspect: with the lead" | 6.9: "A status for a stamped run ("suspect: with the lead"), accepted by the check and refused by the harness" |
| 13 | `report_path`, a list of the two reports; the check opens each | 4.5: "The registry check opens the report a tested entry names" (built in B2) |

## Changed in session C3 (14 Dec 2026), and where each change comes from

His word is in `research/CHANGELOG.md`, 2026-12-14, "SESSION C3", in full.
Item 1 there: "Each index is a run of its own. The run script takes the
index; the session runs it for the S&P 500, commits that report (the hook
is the check), then runs it for the S&P 400 and commits that. The clean
working copy rule stays as built. The entry's result is recorded only when
both reports are committed. Change the skill's steps 6, 7 and 13 to say
so, in the draft first, then the saved file." Found by `P1-KNOWN-NULL-3`'s
run (session C2): the old step 6 ("For each index in turn") ran both
indexes in one run, and the first report left the working copy unclean for
the second.

| Step | Changed | Comes from |
|---|---|---|
| 1 | The template's seed is `6000101` (WS-06's), not `XX000101`; the sentence on the leading zero says "as the template does" | His word: "the skill's template shows a real seed with no leading zero (noise_seed: 6000101, for WS-06) in place of XX000101". "as the template does" is the lead's |
| 6 | "The run script takes the index. Each index is a run of its own": the S&P 500, its report saved and committed, then the S&P 400; "For each index in turn" taken out | Item 1, his words |
| 7 | "Commit each report before the next index is run: the hook is the check", and why: the harness refuses a working copy that is not clean | Item 1, his words; "The report is written into the working copy ... uncommitted" is the lead's, from the run of 14 Dec |
| 13 | "only when both reports are committed" | Item 1: "The entry's result is recorded only when both reports are committed" |

The two runs he asked for are tests of the harness as built
(`tests/research/test_lab_harness_registry.py`): two indexes in one working
copy, evaluate, write, commit, evaluate, which passes; and the old loop,
evaluate, write, evaluate, refused at the second index.

## Changed on 22 Dec 2026, and where each change comes from

His rulings of 20 Dec 2026 on report 01c and his words of 22 Dec are in
`research/CHANGELOG.md`; the last of them in 2026-12-22, "THE WORDS". The
numbers are report 01c's findings.

| Step | Changed | Comes from |
|---|---|---|
| 1 | The rough size, the horizon, the test plan and Tier B's reason, as fields of the template; the check does not ask for them | 4.10, his ruling 4b of 22 Dec: "The check does not require them; the red team reads them" |
| 1, 6 | A seed that starts with a zero is refused; a tier, sign or seed changed since the entry's first commit is refused | 2j and 2a of 20 Dec, built |
| 1, 3 | The workstream keeps its hyphen; the Label's workstream and inputs | 4.22, 5.6 |
| 2 | Another universe than the two indexes; one entry covers both | 4.7, his ruling 4a of 22 Dec |
| 4 | The example of a test, which runs as it stands | 5.5; the imports are his correction |
| 5 | The scratch start with the lab's own file; "also" inside `no_network`; a script run as a module; no pulls | 5.3 and 4.13; 5.1; 4.1 with his ruling 4 of 20 Dec |
| 5, 6, 7 | `evaluate` writes a run's files itself; its record; both files renamed for a run again; how the lead's word arrives | 2a of 20 Dec, built; 4.17; 4.4 |
| 6 | A feature with no month of 20 names and two different values among them is refused | His words of 22 Dec, built |
| 7 | "commit them: never delete, clean, stash or check them out" | His word of 22 Dec: "The words session puts the same line in the skill" |
| 11 | On a stamp the session stops; the clearance; what the entry reads after it | 2h of 20 Dec, built. After a clearance the result must not read a bare "not run" (his correction). His example, "sp500 run, stamped and cleared; sp400 not run", is refused by the registry's check, which asks that a pre-registered entry's result start with "not run"; the same words the other way round are accepted by the check and the harness |
| 12 | The name of the field that holds Tier B's reason | 4.10 |
| 13 | The two reports' own words, in quotes; what the check holds | 2b of 20 Dec and his word a of 22 Dec, built |
| 14 | "in the test window"; known limits in the findings report, under "Data" | 4.21, his ruling 4d of 22 Dec |

## Changed on 23 Dec 2026, and where each change comes from

His rulings on WS-06's 18 places are in `research/CHANGELOG.md`, 2026-12-23,
"WS-06's 18 PLACES", in his words. "Old" is one of the eight places of 22 Dec
("RUN 2" there) that were only words. The sentences are the lead's, each his
to strike.

| Step | Changed | Comes from |
|---|---|---|
| 1 | The predicted sign is always +1 | Ruling 1; `registry.check_file` |
| 1 | What Tier A means; Hou, Xue and Zhang in the prior evidence | Ruling 4, and his word on WS-06's list that day |
| 1 | The definition and the prior evidence, in the template | Ruling 17 |
| 1 | The check asks for none of the fields named, the reference included | Old 3 |
| 1, 6 | A batch registered together, run one at a time | Ruling 16a |
| 1 | A harness check is the lead's | Old 7 |
| 1 | The hook's short set | Ruling 16b, and his word that afternoon: "change RULES.md, the skill and HANDOFF.md to say it is in force" |
| 2 | An entry close to a row already seen | Ruling 3 |
| 3 | Where the feature's file goes; no code compares the workstreams | Old 2 and 4 |
| 5 | `RESEARCH_DATA_ROOT` | Old 1 |
| The table | Everything a feature is handed, and what it is not | Rulings 6, 7 and 8. A test holds it to the loader, the view and the two tables |
| 6 | The lab's own two tables | Ruling 7; `research/lab/feature_tables.py` |
| 8 | The Markdown's capitals | Old 5 |
| 10 | Equal values at the edge of a fifth | Ruling 2 |
| 1 | How a tier is read off the list: the exact definition's rating, another window, and words against code | Project decision, 23 Dec 2026, on places 1 to 3 of WS-06's seven new ones |
| 10 | A blank by-sector row says why | The same, place 5; `harness._why_blank` |
| The table | Company numbers by the day each became public, the 40 items, both meanings of the ten that have two, and market caps handed over | Project decisions, 23 Dec 2026: `filed-figures-design.md` and `filed-figures-items.md`; `research/lab/filed_figures.py`. Tests hold the table to it |
| 6 | The three tables of the filed figures | The same; `research/lab/feature_tables.py` |

## Changed on 24 Dec 2026, and where each change comes from

| Step | Changed | Comes from |
|---|---|---|
| 1, 3, and "The combination entry, WSXX-ALL" | One more entry for each new workstream, its template, its module, its order of work | `combination-entry-design.md`, approved 23 Dec 2026, with the two rules added on the go to build; `registry.combination_problems`, `features/combination.py`, `enough_values.py`. Tests hold the template to the check |
| 3 | A feature built from counts | The review of WS-06, issue 2; the list at the end of `LOG.md`'s entry "WS-06 IS CLOSED" |
| 1 | What "all" the tests leaves out | The same go, point 4; `hook_set.py` |
| 7 | A run also writes its noise features' t values | The same go, point 3, on issue 12 of the review of WS-06; `noise_file.py` |
| The table's 40 items | What `may_be_zero` means and its 16 items, the year before, as first filed, the tags of the other nine items and the figures made from two lines, the forms read, whose filings, dividing, a figure blanked by a ruling | The red team's review of the filed figures, Section 5, points 1 to 8, and the decisions on it that day; `filed-figures-design.md`, rules 14 to 16 |
| "A blank is not a zero", "What `may_be_zero` means" | Any other tag for the same line, a balance up to 374 days back, the lists not complete | The check of WS-02 before its first run, issues 1 and 2, and the decisions on it that day; the same design, rules 17 and 19 |
