# The 37 items, their tags in order, and where the tags mean different things

Written 23 Dec 2026, for the build of `filed-figures-design.md`. **All 12 changes and
all four points of Section 4 were approved that night as suggested, with the
additions in Section 5: 40 items in all.** Sections 1 to 4 stand as they were put.
Figures are from two result files in
`research/workstreams/phase_2/results/`: `filed_items_tags.json` (method committed at
`d5d9dd6`) and `filed_items_proposals.json` (method committed at `b82e6da`). No return
was read and no call was made.

## Bottom line

- **15 items have one tag.** Nothing to settle.
- **22 have two or more, and in all 22 the tags give different numbers** often
  enough to trip the flag set before looking (more than 5% of the periods that both
  tags have are off by more than 1%). So the flag does not sort them. Their
  definitions do.
- **12 of the 22 are suggested for a change. 10 are suggested as they stand**, with
  their two meanings written down.
- **The tag is in every row**, so a feature can always see which one it got.

**A limit of the count.** Two tags are compared only in companies that file both, and
those are the ones where they differ. A company that files one alone may mean the
other by it.

In the tables, "supplies" is the share (%) of member months whose figure comes from
that tag today, S&P 500 then S&P 400. It is the most that dropping the tag can lose.
"Off" is the share of shared periods that differ by more than 1%, then by more than 10%.

## 1. Suggested for a change: 12

| Item | Tags in order today (supplies) | What is wrong | Suggested | Coverage, now to suggested |
|---|---|---|---|---|
| revenue | 1 `RevenueFromContractWithCustomerExcludingAssessedTax` (35.0; 34.7) 2 `RevenueFromContractWithCustomerIncludingAssessedTax` (4.8; 5.4) 3 `Revenues` (36.2; 31.3) 4 `SalesRevenueNet` (12.5; 11.2) 5 `SalesRevenueGoodsNet` (2.5; 3.1) 6 `RevenuesNetOfInterestExpense` (0.6; 0.1) | 1 and 2 are revenue from customers' contracts. Rent, insurance and interest are outside it. 3 is the total, and larger than 1 in 38.8% of shared periods. 5 is goods alone. 6 is after interest | 3, 1, 2, 4. Drop 5 and 6 | 91.6 to at least 88.4; 85.8 to at least 82.7 |
| cost_of_revenue | 1 `CostOfRevenue` (15.9; 13.0) 2 `CostOfGoodsAndServicesSold` (31.6; 33.1) 3 `CostOfGoodsSold` (8.9; 7.5) | 3 is goods alone | Drop 3 | 56.4 to at least 47.5; 53.6 to at least 46.1 |
| overheads | 1 `SellingGeneralAndAdministrativeExpense` (54.6; 48.9) 2 `GeneralAndAdministrativeExpense` (22.5; 26.1) | 2 leaves out selling costs. Off 92.7; 90.7 | Drop 2 | 77.2 to 54.6; 75.0 to 48.9 |
| depreciation | 1 `DepreciationDepletionAndAmortization` (51.9; 56.7) 2 `DepreciationAmortizationAndAccretionNet` (8.1; 6.4) 3 `DepreciationAndAmortization` (19.5; 18.7) 4 `Depreciation` (13.7; 9.8) | 4 leaves out amortization. Off 91.6; 74.5 against 1 | Drop 4 | 93.2 to 79.5; 91.6 to 81.8 |
| buybacks | 1 `PaymentsForRepurchaseOfCommonStock` (74.7; 63.5) 2 `PaymentsForRepurchaseOfEquity` (1.3; 1.5) | 2 takes in preferred stock. Off 70.7; 62.5 | Drop 2 | 75.9 to 74.7; 65.0 to 63.5 |
| shares_sold | 1 `ProceedsFromIssuanceOfCommonStock` (23.8; 22.9) 2 `ProceedsFromStockOptionsExercised` (26.5; 29.9) 3 `ProceedsFromIssuanceOrSaleOfEquity` (3.9; 1.2) | 2 is staff using their options, not a sale of new shares. Off 84.7; 81.8 | Drop 2 | 54.2 to 28.2; 54.0 to 24.3 |
| debt_raised | 1 `ProceedsFromIssuanceOfLongTermDebt` (42.3; 27.5) 2 `ProceedsFromIssuanceOfDebt` (6.7; 4.7) 3 `ProceedsFromDebtNetOfIssuanceCosts` (2.6; 1.0) 4 `ProceedsFromIssuanceOfSeniorLongTermDebt` (4.7; 4.2) | 4 is senior debt alone. 2 takes in short-term debt, and is kept | Drop 4 | 56.3 to 51.6; 37.3 to 33.1 |
| debt_repaid | 1 `RepaymentsOfLongTermDebt` (45.4; 35.9) 2 `RepaymentsOfDebt` (6.4; 5.4) 3 `RepaymentsOfSeniorDebt` (3.0; 2.4) | As above | Drop 3 | 54.8 to 51.8; 43.7 to 41.2 |
| cash | 1 `CashAndCashEquivalentsAtCarryingValue` (89.6; 89.9) 2 `CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents` (7.2; 6.3) 3 `CashAndDueFromBanks` (1.0; 1.3) | 3 is one part of a bank's cash. Off 87.6; 81.5. 2 takes in restricted cash (off 40.6; 20.1), and is kept | Drop 3 | 97.8 to 96.8; 97.5 to 96.2 |
| payables | 1 `AccountsPayableCurrent` (66.7; 64.5) 2 `AccountsPayableAndAccruedLiabilitiesCurrent` (8.5; 6.1) | 2 takes in unpaid wages, taxes and interest. Off 97.9; 96.9 | Drop 2 | 75.2 to 66.7; 70.6 to 64.5 |
| long_term_debt | 1 `LongTermDebtNoncurrent` (51.9; 45.8) 2 `LongTermDebtAndCapitalLeaseObligations` (22.8; 15.7) 3 `LongTermDebt` (11.7; 15.0) | 1 and 2 leave out what is due within a year. 3 takes it in, so adding `debt_due_in_a_year` counts it twice. Off 59.8; 21.0 | In place of 3: `LongTermDebt` less `LongTermDebtCurrent`, by rule 9 | 86.4 to 75.2; 76.5 to 62.1 |
| debt_due_in_a_year | 1 `LongTermDebtCurrent` (37.4; 33.6) 2 `DebtCurrent` (15.5; 7.3) 3 `ShortTermBorrowings` (13.8; 8.5) 4 `LongTermDebtAndCapitalLeaseObligationsCurrent` (6.6; 8.3) | Three meanings. 1 and 4 are the part of long-term debt due soon. 3 is borrowing that was short from the start. 2 is both | Question 2, below | 73.2 to at least 44.0; 57.7 to at least 41.9 |

**How the suggestions did against the rules set before looking**

| Suggestion | Held to | Result |
|---|---|---|
| Revenue: the total first | Operating income plus all costs and expenses (425 companies) | **Holds.** 10.9% of periods off by over 1%, against 19.1% today; 4.2% against 8.5% off by over 10%. It moves 7.8% and 6.2% of the figures by more than 1% |
| Keep `SalesRevenueGoodsNet` | The same | **Fails**: 19.2% off, and only 11 companies. So it is suggested for dropping |
| Keep `CostOfRevenue`; `CostOfGoodsAndServicesSold`; `CostOfGoodsSold` | Revenue less gross profit | Holds, 3.8% off; holds, 5.6%; **fails**, 14.8% (228 companies) |
| Long-term debt less the part due in a year | `LongTermDebtNoncurrent` (587 companies) | **Holds**: 12.6% off, against 59.8% for the tag it replaces |
| Debt due in a year as `LongTermDebtCurrent` plus `ShortTermBorrowings` | `DebtCurrent` (78 companies) | **Fails**: 51.8% off, no better than `LongTermDebtCurrent` alone (50.0%). Not put forward |

`RevenuesNetOfInterestExpense` could not be tested: no company that uses it files the
other two lines. It is suggested for dropping on its definition.

"At least" is today's coverage less all that the dropped tags supply. Those three
lists were not counted as they now stand. The finished table gives the true figure.

## 2. Two meanings, suggested as they stand: 10

Here the later tag is the company's own line for nearly the same thing, and dropping
it loses more than it mends. **The three marked * are the closest calls.**

| Item | Tags in order (supplies) | The difference | Off |
|---|---|---|---|
| net_income | 1 `NetIncomeLoss` (86.4; 86.2) 2 `ProfitLoss` (10.4; 9.0) 3 `NetIncomeLossAvailableToCommonStockholdersBasic` (1.7; 2.1) | 1 is the parent's. 2 is the whole group's, with minority holders' share: the company has such holders in 69.3% and 56.4% of the months that use it. 3 is after preferred dividends | 2: 47.7; 14.8. 3: 40.3; 12.0 |
| equity | 1 `StockholdersEquity` (92.0; 93.1) 2 `StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest` (7.4; 5.7) | 1 is the parent's, 2 the whole group's: minority holders in 33.7% and 10.5% of the months that use it | 45.3; 14.4 |
| pretax_income | 1 `IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest` (59.3; 57.1) 2 `IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments` (31.7; 31.7) | 1 has the share of profit from part-owned companies in it, 2 does not | 19.7; 9.9 |
| interest_expense * | 1 `InterestExpense` (68.2; 69.7) 2 `InterestExpenseDebt` (6.5; 4.0) 3 `InterestAndDebtExpense` (4.8; 2.7) 4 `InterestExpenseNonoperating` (0.0; 0.0) | 2 is on debt alone, 3 takes in other costs of debt. 4 supplies no month yet | 2: 78.2; 51.6. 3: 41.3; 18.7 |
| research_and_development | 1 `ResearchAndDevelopmentExpense` (28.5; 26.2) 2 `ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost` (3.5; 1.0) | 2 leaves out research bought with another company | 40.9; 23.6 |
| operating_cash_flow | 1 `NetCashProvidedByUsedInOperatingActivities` (85.4; 83.1) 2 `NetCashProvidedByUsedInOperatingActivitiesContinuingOperations` (11.3; 12.3) | 2 leaves out businesses being sold or closed | 30.6; 15.3 |
| capital_spending | 1 `PaymentsToAcquirePropertyPlantAndEquipment` (67.7; 68.4) 2 `PaymentsToAcquireProductiveAssets` (17.6; 13.8) | 2 takes in software and other intangibles | 56.5; 45.9 |
| dividends_paid | 1 `PaymentsOfDividendsCommonStock` (46.5; 42.3) 2 `PaymentsOfDividends` (29.0; 19.8) | 2 takes in dividends to preferred and minority holders | 32.5; 17.9 |
| short_term_investments * | 1 `ShortTermInvestments` (17.5; 11.1) 2 `MarketableSecuritiesCurrent` (8.1; 3.2) 3 `AvailableForSaleSecuritiesDebtSecuritiesCurrent` (3.9; 3.0) | 3 is one class of security, 2 is securities alone | 2: 75.5; 73.5 (20 companies). 3: 52.8; 43.7 |
| receivables * | 1 `AccountsReceivableNetCurrent` (61.0; 57.3) 2 `ReceivablesNetCurrent` (14.2; 12.2) | 1 is owed by customers, 2 takes in loans and all else owed | 71.7; 49.0 |

"Off" is against tag 1.

## 3. One tag: 15

Supplies, S&P 500 then S&P 400.

| Item | Tag | Supplies |
|---|---|---|
| gross_profit | `GrossProfit`, then made: revenue less cost of revenue | 35.5; 41.8 by its own tag |
| operating_income | `OperatingIncomeLoss` | 76.2; 74.9 |
| income_tax | `IncomeTaxExpenseBenefit` | 97.4; 95.3 |
| assets | `Assets` | 99.5; 98.7 |
| liabilities | `Liabilities`, then made: assets less equity | 65.8; 72.4 by its own tag |
| current_assets | `AssetsCurrent` | 82.6; 76.1 |
| current_liabilities | `LiabilitiesCurrent` | 82.6; 76.1 |
| inventory | `InventoryNet` | 58.7; 54.2 |
| plant | `PropertyPlantAndEquipmentNet` | 86.3; 83.8 |
| goodwill | `Goodwill` | 86.3; 81.3 |
| retained_earnings | `RetainedEarningsAccumulatedDeficit` | 95.4; 93.0 |
| minority_interest | `MinorityInterest` | 52.2; 38.3 |
| preferred_stock | `PreferredStockValue` (its par or stated value, not its market value) | 40.7; 36.8 |
| shares_engine_tag | `CommonStockSharesOutstanding` | 59.2; 65.7 |
| shares_cover_page | `dei:EntityCommonStockSharesOutstanding` (absent for a company with several classes of share) | 91.9; 93.3 |

## 4. For the owner to settle

1. **The 12 changes**, as suggested, or some of them.
2. **debt_due_in_a_year.** Suggested: the part of long-term debt due within a year,
   `LongTermDebtCurrent` then `LongTermDebtAndCapitalLeaseObligationsCurrent`. It has
   one meaning, and with `long_term_debt` it makes all long-term debt with nothing
   counted twice. The cost: short-term borrowings are then in no item, and coverage
   falls by up to 29 points in the S&P 500 and 16 in the S&P 400. The other way is
   today's list, with a figure that is sometimes a part and sometimes the whole.
3. **Assets less equity: which equity.** Suggested: the whole group's where it is
   filed for that day, or else the parent's. Against `Liabilities` as filed it is off
   by over 1% in 13.9% of periods, and the parent's in 25.5%: the parent's leaves the
   minority holders' share inside the liabilities.
4. **How rule 9 is read.** The lead's reading: the item's own tag comes first. Where
   it has none in date, the figure is made at the newest period that BOTH lines have.
   Where revenue is a full year that stands in, the cost of revenue of that same year
   may be as old as it is, up to 400 days. That is the one place an item other than
   revenue is read past 200 days.

**What a changed list does to one check.** The design holds the finished table's
coverage to its own page, but for revenue. That page was counted on today's lists. So
for each item that changes, the coverage expected is counted again on its new list,
by the script that made the page, before the table is read.

## 5. Approved, with five additions (project decisions, 23 Dec 2026)

**1. Three more items**, so that no debt is lost and each has one meaning. A blank in
any of them is not a zero.

| Item | Tags in order | Meaning |
|---|---|---|
| short_term_borrowings | `ShortTermBorrowings` | Borrowing that was short from the start |
| current_debt_all | `DebtCurrent` | All debt due within a year, the two kinds together |
| long_term_debt_total | `LongTermDebt`, or else made from two parts of the same day | All long-term debt, the part due within a year in it |

The two parts come from one pair of tags: `LongTermDebtNoncurrent` and
`LongTermDebtCurrent`, both without leases, or `LongTermDebtAndCapitalLeaseObligations`
and `LongTermDebtAndCapitalLeaseObligationsCurrent`, both with. Never one of each. The
made total is held to `LongTermDebt` as filed by a pass rule committed before the
count (`filed_debt_total.py`). If it fails, the item is its own tag alone. **It failed**
that night: off by over 1% in 15.5% of periods, against a line of 10%. So the item is
`LongTermDebt` alone.

**2. The order for revenue.** A current twelve months from any of its tags comes
before a full year that stands in. The stand-in is used only when no tag gives a
current figure.

**3. An older period from an earlier tag.** How often the first tag in date gives an
older period than a later tag has is counted, by item and year. Nothing is changed for
it. An item where it is more than 1% of member months is brought to the owner.

**4. The finished coverage**, by year and index, is shown beside the old page, with
the well-known signals counted again, gross profit over assets above all. It says
where a dropped tag's loss falls mainly in 2016 to 2018.

**5. The ten kept as they are** have both their meanings in the skill's table. **An
entry that uses the level of interest_expense, short_term_investments or receivables
gives the share of its values that came from each tag.**

## 6. The lines that can never be below zero (the owner, 24 Dec 2026; the list committed before anything is built)

The ruling: a figure below zero is blank in a line that cannot be below zero, as for two
bases. "Only lines that can never be below zero are on it. Revenue, income, tax, cash flow,
equity and retained earnings are not. A figure made from a blanked one is blank too." The
list is settled on what each line means. The cases on file (`filed_slips.json`) were read
only to test a meaning that was in doubt.

**On it: 23 items**

| Items | Why it cannot be below zero |
|---|---|
| capital_spending, dividends_paid, buybacks, debt_repaid | Each is money paid out, given as an amount |
| shares_sold, debt_raised | Each is money received, given as an amount |
| assets, current_assets, cash, short_term_investments, receivables, inventory, plant, goodwill | A thing owned is worth nothing at the least |
| liabilities, current_liabilities, payables, short_term_borrowings, long_term_debt, long_term_debt_total | An amount owed. Issue costs are taken off what was borrowed, and are less than it |
| preferred_stock | The par or stated value of shares in issue |
| shares_engine_tag, shares_cover_page | A number of shares |

**Not on it: 17 items**

| Items | Why |
|---|---|
| revenue, gross_profit, operating_income, pretax_income, net_income, income_tax, operating_cash_flow, equity, retained_earnings | Named by the owner, or a profit |
| cost_of_revenue, overheads, research_and_development, interest_expense | A cost can be a credit for a time, when a provision is put back, and interest is sometimes given net |
| depreciation | One of its tags is net of accretion. Banks and insurers give it below zero and mean it (FNB, UBSI, W. R. Berkley) |
| debt_due_in_a_year, current_debt_all | The next year's share of issue costs is taken off even where no debt falls due, so a small amount below zero can be right (Brocade, minus 0.2 million) |
| minority_interest | Minority holders can owe their share of losses |

**How it is read**
- It holds for a figure as filed, one put together from pieces and one made from two
  others. "Made from a blanked one" takes in the pieces: twelve months put together from a
  year or a part of a year that is itself below zero, in a line on the list, are blank
  whatever they add up to.
- The value first made public decides. A later filing that puts it right does not undo the
  blank, as no later filing undoes any figure.
- Nothing fills the blank, and it is never read as zero. No line on the list is revenue, so
  nothing stands in.
- What is left below zero wrongly in a line not on the list is a known limit.

**What is brought to the owner from the round that follows, said before it is run.** A check
that fails; or a wrong figure above the materiality line of `RULES.md` (8 Dec 2026), which
is read from prices, and a filed figure moves no price. So that the line can be crossed at
all, a kind of wrong figure that touches more than 1% of an index's member months in any one
item is brought too. The rest is written down as a known limit.

## 7. The items whose blank may be a zero (the owner, 24 Dec 2026; the list committed before it is built)

The ruling, on issue 4 of the red team's review: `may_be_zero` "is given only for items where
a company can truly have none". For every other item it is False.

**On it: 16 items**

| Items | What a company can truly have none of |
|---|---|
| buybacks, dividends_paid, shares_sold, debt_raised, debt_repaid | It did not do it that year |
| long_term_debt, debt_due_in_a_year, short_term_borrowings, current_debt_all, long_term_debt_total | "The debt items": it owes nothing of that kind |
| short_term_investments, minority_interest, preferred_stock, goodwill, inventory, research_and_development | It holds, issued or spends none |

**The five debt items together.** Where all five are blank but an interest cost above zero was
filed in the same twelve months, none of the five may be zero: the company has debt, under tags
outside the lists. A debt item that is blank beside another that is there is judged by its own
marks, as before.

**What is brought to the owner from the round that follows, said before it is run.** Any item
that loses over 5% of its member months to one of the decisions, any check that fails, and
nothing smaller. An item taken off this list loses the flag by the decision itself: its count
is given, and it is not brought as a loss. "Its member months" are, in each index and in the
test window, those in which the item had what is lost: the figure, the figure a year before, or
the flag. That is the stricter of the two ways to read it. **Since that evening the line is for
figures alone** (the owner, 24 Dec 2026): for zeros held back the count is given by item and
index, and nothing is brought for its size.

## 8. The other tags that leave the mark (the owner, 24 Dec 2026, rule 17)

**How a tag is settled, written before the search.** The search (`filed_zero_tags_search.py`)
lists every us-gaap tag in dollars whose name holds an item's plain words and that at least
five of the companies filed with a figure other than zero, in a quarterly or annual report,
in alphabetical order. A tag is then settled by what its name means and by nothing else. It
is on an item's list where a company with a figure other than zero under it cannot safely be
read as having none of the line:
- the same line under another name, or before something is taken off it;
- a part of the line;
- a total that may hold the line, as the check of WS-02 took totals of debt;
- for money paid or raised, the same act as the equity statement gives it: cash dividends
  declared, shares bought back, shares sold.

It is not on the list where the name is of another thing: what others owe the company; a
fair value, a maturity table, a rate, a gain or a tax; the change in a balance; a figure of a
company bought, sold or part-owned; a pledge, a limit or an amount not yet used; an amount of
one plan or one event given in a note.
A name that does not say which is left off and written down. Tags that fewer than five
companies filed are not read: a known limit, which the interest-cost rule partly covers.

**The lists, settled that evening after the search and before anything was counted**, are
`research/lab/filed_other_tags.py`: names and nothing else. The search looked at 1,327
companies (`results/filed_zero_tags_search.json`).

| Item | Tags | What they are |
|---|---|---|
| short_term_investments | 18, and one mark of two figures | The check's 12; six more whose names say current investments |
| minority_interest | 16, and one mark of two figures | The check's 4; the parts by kind of holder, and redeemable shares at their redemption value |
| long_term_debt | 44 | The check's 13 that say long-term and its 12 totals of debt; 11 more that say long-term, eight more totals |
| debt_due_in_a_year | 22 | The check's 13; nine more that say current or short-term |
| short_term_borrowings | 23 | The same, and `DebtCurrent`, the total of the two kinds |
| current_debt_all | 25 | The same as for debt due in a year, with the two kinds' own tags |
| long_term_debt_total | 56 | Those of long_term_debt, its own two tags, and what falls due of it |
| buybacks | 6 | Shares bought back, by the equity statement and net of shares sold |
| dividends_paid | 18 | Ordinary and preferred, cash dividends declared, a partnership's distributions |
| shares_sold | 23 | New shares, an offering, options and staff plans, preferred stock, own shares sold again |
| debt_raised | 42 | By kind of debt, and 14 lines of raised less repaid |
| debt_repaid | 42 | The same |
| preferred_stock | 6 | With what was paid above par, and at its liquidation or redemption amount |
| goodwill | 4 | Before write-downs, with other intangibles, by segment |
| inventory | 50 | Its parts, by method, by trade, before reserves |
| research_and_development | 3 | Software; research bought and written off |

**Left off, by meaning.** To the check's five items nothing was added but names that say the
line itself, or debt totals like its own: totals of securities that do not say current
(`MarketableSecurities`, `AvailableForSaleSecurities`) stay off, as the check left them.
Restricted cash and investments: not free to use. Dividends to minority holders: not the company's own
shareholders. Shares given to staff, for a purchase or a conversion: not sold for cash. Warrants. Goodwill and
inventory of a company bought or being sold. Reserves against inventory. `ExtinguishmentOfDebtAmount`: one
event, often without cash.
**Left off because the name does not say which**: `PaymentsForRepurchaseOfOtherEquity`,
`PaymentsOfDistributionsToAffiliates`, `StockIssuedDuringPeriodValueTreasuryStockReissued`, the
`TemporaryEquity` lines that do not name their holder, `OtherBorrowings`, `BorrowedFunds`,
`LineOfCreditFacilityAmountOutstanding`, advances from Federal Home Loan Banks with no term, and
securities sold under agreements to buy them back.

**The test of `AvailableForSaleSecuritiesCurrent` (rule 18): it fails.** It is over 1% from
`MarketableSecuritiesCurrent` in 95 of 205 cases (46.3%), over 33 companies, against a line of 10%
(`results/filed_investments_tag.json`). So it is no tag of the item and leaves the mark alone.
