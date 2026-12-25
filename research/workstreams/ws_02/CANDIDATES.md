# WS-02, quality and profitability: the list of candidates

Written 24 Dec 2026, from 1:29pm NZ (from the clock). **Nothing here is registered, no feature is
built, nothing has been through the harness and no return was read.** The definitions are fixed by
this file's first commit: a later change to one is a new idea and is said to be one.

*Added later that day: the list is ruled on. See "Decisions, 24 Dec 2026", near the end.*

## Bottom line

- **Seven ideas are proposed, and `WS02-ALL`.** Five are tier A and two tier B. The program's
  count of tests would go from 54 to 62.
- **They are unlike each other.** The average pair ranks the stocks 0.13 alike in the S&P 500
  and 0.14 in the S&P 400; the closest pair 0.68.
- **Three of them are close relatives of what has been seen** (GPA, PACC, CFOA). Each waits for a ruling.
- **The best idea in the papers, cash-based operating profit, can be built only for about half of
  the companies.** The lines it lacks are on disk, but they are not what holds it back. The proposal is
  not to wait for it. That is the closest call here.
- **Banks, insurers and property companies get no value in any of them.** They are 20% of the
  S&P 500's member months and 24% of the S&P 400's.

## The seven

Twelve months for a flow. Coverage, "new" and "factor" are S&P 500 / S&P 400. Coverage is of the
member months that are not financial companies. "New" is the share of the top fifth replaced each
month. "Factor" is the median rank correlation with the site's profitability factor. Every one has
at least 20 names in all 101 months of both indexes.

| # | ID | Tier | Higher is better | Coverage, % | New, % | Factor |
|---|---|---|---|---|---|---|
| 1 | WS02-GPA | A, clear | gross profit / assets | 61.2 / 66.7 | 5.1 / 5.1 | **0.48 / 0.49** |
| 2 | WS02-NOA | A, clear | less net operating assets / assets a year before | 86.7 / 84.5 | 7.0 / 9.6 | 0.06 / -0.04 |
| 3 | WS02-INVCH | A, clear | less the change in inventory / average assets | 70.7 / 69.4 | 13.4 / 14.1 | -0.14 / -0.14 |
| 4 | WS02-PACC | A, clear | less (net income - operating cash flow) / the size of net income | 91.9 / 90.3 | 10.3 / 12.4 | **-0.53 / -0.54** |
| 5 | WS02-ACCR | A, clear | less balance sheet accruals / average assets | 55.5 / 57.9 | 16.4 / 18.3 | -0.12 / -0.11 |
| 6 | WS02-CFOA | B | operating cash flow / assets | 93.6 / 92.3 | 5.9 / 9.3 | **0.55 / 0.49** |
| 7 | WS02-DGPA | B | gross profit / assets, less the same a year before | 58.3 / 64.1 | 15.2 / 16.8 | 0.03 / 0.06 |

WS-06's price signals replaced 8% to 84% of the top fifth a month in the S&P 500, most of them over
30%. These are calmer.

## Rules that hold for every one

- **A higher value is the one predicted to do better.** The minus sign, where there is one, is in the definition.
- **One day for all.** Every figure in one value has the period end of the assets. A figure for
  another day counts as blank. "Before" is the same tag's figure a year earlier.
- **A blank stays blank.** It is read as zero only where the lab says it may be (`may_be_zero`) and
  only in the lines named below; its figure a year before is then zero too.
- **Financial companies are left out**: SIC codes 6000 to 6999. Today's code is applied to the past
  (WS00-L1). A name with no code is kept: 147 and 202 member months. Hou, Xue and Zhang leave
  them out of every row used here, and so do the papers read on entries 4 and 6 and the list's code for entry 1.
- **Assets must be above zero.**
- One entry covers both indexes, at 21 trading days. No reason is known why a tier B one would work in one
  index only, so each would say "none".
- **They look at figures fresher than the list's.** The list uses the last full year, at
  least six months old. These use the last twelve months, by the day they became public
  (open question 1).

## Each one

HXZ is Hou, Xue and Zhang (2020): top less bottom tenth, value-weighted, held a year. The names and
ratings are Chen and Zimmermann's, checked against their code (release v2.1.0;
`research/literature/ws-02-additions.md`).

1. **WS02-GPA.** `gross_profit / assets`.
   - *Paper*: Novy-Marx (2013). *List*: GP, clear. The code is this, with financial companies dropped.
   - *Why*: gross profit is the profit line least touched by accounting choices, and prices are slow to pay for it.
   - *Blanks*: no gross profit, no value. No zero is read. Coverage is thinner early: 52%, 54% and 52%
     in 2016 to 2018 and 61% to 69% after, in the S&P 500; 60% to 64% and 63% to 72% in the S&P 400.
   - *For and against*: HXZ 0.37% a month, t 2.63. They say it is partly the investment effect.
     In the Russell 1000 the plain spread is 1.95% a year, t 1.49.
2. **WS02-NOA.** `-(long_term_debt + minority_interest + equity - cash - short_term_investments) / assets before`.
   - Where `long_term_debt` is blank and may not be read as zero, `long_term_debt_total` is used. Where the equity is already the whole group's,
     minority interest is not added.
   - *Paper*: Hirshleifer, Hou, Teoh and Zhang (2004). *List*: NOA, clear. Their code counts
     long-term debt only, as here. It also takes in deferred charges, which are not among the 40 items.
   - *Why*: it adds up all past profit that never became cash. A swollen balance sheet is a warning that
     earnings will not last.
   - *Zeros*: read in debt, minority interest and short-term investments.
   - *For*: HXZ t 3.25.
3. **WS02-INVCH.** `-(inventory - inventory before) / average of assets and assets before`.
   - *Paper*: Thomas and Zhang (2002). *List*: ChInv, clear. The code is the same.
   - *Why*: goods piling up mean slower sales or costs pushed into stock.
   - *Blanks*: a company with no inventory line has no value, not a zero. HXZ do the same.
   - *For*: HXZ t 3.33, the strongest of the seven.
4. **WS02-PACC.** `-(net_income - operating_cash_flow) / |net_income|`. Where net income is nil it is divided by 0.01.
   - *Paper*: Hafzalla, Lundholm and Van Winkle (2011). *List*: PctAcc, clear. The code is the same, on income before
     extraordinary items, where the lab has net income.
   - *Why*: profit not backed by cash fades, and investors are slow to see it.
   - *Zeros*: none is read.
   - *For*: HXZ t 2.89.
5. **WS02-ACCR.** `-((change in current_assets) - (change in cash + short_term_investments) - (change in current_liabilities) +
   (change in the debt in them) - depreciation) / average assets`.
   - The debt in them is `current_debt_all`, or `debt_due_in_a_year + short_term_borrowings` where it has not both years.
   - *Paper*: Sloan (1996). *List*: Accruals, clear. Their code also has taxes payable, and reads a missing one as zero.
     The lab has no such line, so here it is always left out (open question 3).
   - *Zeros*: read in short-term investments and in that debt.
   - *For and against*: HXZ t 2.19, on the cash flow version. Said to have faded since the mid-2000s.
     Mergers move it. Its coverage is the lowest of the seven, 51% in the S&P 500 in 2016.
6. **WS02-CFOA.** `operating_cash_flow / assets`.
   - *Paper*: a part of quality minus junk (Asness, Frazzini and Pedersen 2019). *List*: not on it. **Tier B.**
   - *Why*: Ball and others (2016) find that the cash part of profit is what predicts. This is the widest measure of it.
     Theirs is before interest and tax, and this is after both.
   - *Zeros*: none is read.
7. **WS02-DGPA.** `gross_profit / assets - gross_profit before / assets before`.
   - *Paper*: near Akbas, Jiang and Koch (2017), who take the slope over eight quarters; one year's change is our reading of it. *List*: not on it. **Tier B.**
   - *Why*: a company getting more profitable is priced as if it had stayed the same.
   - *Zeros*: none is read. *Against*: the paper's effect is stronger among small stocks.
   - It ranks 0.38 and 0.32 alike with the growth control.

**`WS02-ALL`** is the average of the seven ranks, by the lab's own words. A name needs four of the seven.
How many names have four was not measured: the "enough values" script shows it before the first run.

## The close relatives: for a ruling, one by one

None of the four parts of the factor is a candidate. A close relative is one that ranks 0.50 or more
alike, either way, with the factor or with one of its parts made from the filed figures. The factor
skips the fourth quarter on about 84% of name-dates and the parts here do not, so the parts are the cleaner comparison.

| Idea | With the factor | Gross margin | Net margin | Return on equity | Less debt to equity |
|---|---|---|---|---|---|
| GPA | 0.48 / 0.49 | 0.44 / 0.46 | 0.28 / 0.25 | **0.51** / 0.41 | 0.11 / 0.32 |
| PACC | **-0.53 / -0.54** | -0.06 / 0.00 | **-0.54 / -0.56** | **-0.59 / -0.58** | -0.12 / -0.16 |
| CFOA | **0.55** / 0.49 | 0.33 / 0.23 | 0.47 / 0.41 | **0.60 / 0.52** | 0.17 / 0.24 |

- **GPA: proposed.** It is margin times turnover, and the turnover half was never seen.
- **PACC: proposed.** It leans the other way from the factor. That is in its make-up: low profit beside
  the cash flow gives it a high value.
- **CFOA: proposed.** It is profit in cash, which no part of the factor reads.
- About a quarter to a third of what each ranking says is in the factor's (the squares of these figures).

## How alike they are

Median rank correlation, S&P 500 above the diagonal and S&P 400 below it.

| | GPA | NOA | INVCH | PACC | ACCR | CFOA | DGPA |
|---|---|---|---|---|---|---|---|
| GPA | | 0.39 | -0.13 | -0.22 | 0.11 | **0.68** | 0.11 |
| NOA | 0.23 | | 0.12 | -0.02 | 0.09 | 0.24 | 0.13 |
| INVCH | -0.11 | 0.17 | | 0.28 | 0.30 | -0.03 | 0.04 |
| PACC | -0.21 | 0.06 | 0.33 | | 0.46 | -0.11 | 0.00 |
| ACCR | 0.04 | 0.14 | 0.39 | 0.44 | | 0.21 | -0.01 |
| CFOA | 0.57 | 0.09 | 0.05 | -0.01 | 0.31 | | 0.16 |
| DGPA | 0.19 | 0.15 | 0.05 | 0.00 | 0.00 | 0.14 | |

With the other three controls:

| | Valuation | Growth | Momentum |
|---|---|---|---|
| GPA | -0.21 / -0.21 | 0.08 / 0.15 | 0.08 / 0.06 |
| NOA | -0.05 / -0.04 | -0.05 / -0.06 | 0.05 / 0.02 |
| INVCH | 0.10 / 0.09 | -0.24 / -0.24 | -0.01 / 0.04 |
| PACC | 0.03 / 0.04 | -0.31 / -0.30 | -0.05 / -0.02 |
| ACCR | -0.03 / 0.02 | -0.06 / -0.12 | 0.06 / 0.05 |
| CFOA | -0.20 / -0.23 | 0.20 / 0.22 | 0.16 / 0.15 |
| DGPA | -0.01 / 0.01 | 0.38 / 0.32 | 0.12 / 0.12 |

**What it means for the combination.** By the design's formula, seven ideas this unlike make an average
1.98 and 1.94 times as strong as one of them, **if every one of them is real and equally strong**. That is
arithmetic and not a forecast.

## The limits, and what they left

Committed at `fb2b1c0`, before the first run. **They were set in this session and not by a ruling.**

| Limit | Value |
|---|---|
| How alike two may be | under 0.70, either sign, in either index; the later one in a fixed order goes |
| How like the site's factor | under 0.70; from 0.50, or with any of its parts, a close relative for a ruling |
| Least coverage, in both indexes | 20 names in half of the months; half of the companies that are not financial; a third of them in every year |
| How many | ten at most |

Three coverage figures were known from report 02b when they were set: gross profit over assets,
accruals, and Piotroski's inputs (39.0% and 34.3% of all members). No correlation was.

19 ideas were measured. Nine passed; seven are proposed. The other twelve:

| Idea | List | Coverage, % | Why it is left out |
|---|---|---|---|
| OPA, (gross profit - overheads) / assets | OperProfRD, likely | 47.0 / 47.0 | Under half in both. Only about six in ten companies file overheads as a line. Also 0.71 / 0.70 like GPA |
| OPBE, the same less interest, over equity | OperProf, likely | 41.1 / 39.8 | Under half. 0.77 / 0.74 like return on equity. HXZ t 1.34 |
| CBPART, cash-based profit without three of its lines | not as built | 47.0 / 47.0 | Under half. See the next section |
| FSCORE, Piotroski's nine points | PS, clear, **for the cheapest fifth of stocks only** | 40.6 / 42.5 | Under half, and 26.7% in 2018. On the whole index it would be tier B. HXZ t 1.11 |
| OVHGAP, sales growth less overheads growth | near GrSaleToGrOverhead, likely | 51.2 / 47.9 | Under half in the S&P 400. HXZ t 0.10 |
| DATO, change in revenue / assets | near ChAssetTurnover, clear | 81.2 / 77.5 | 0.86 / 0.80 like DGPA, which comes first |
| CFACC, accruals from the cash flow / assets | not on it | 91.7 / 90.0 | 0.79 / 0.77 like PACC, which is tier A |
| FCFA, free cash flow / assets | not on it | 90.5 / 89.7 | 0.88 / 0.83 like CFOA |
| ROIC, return on invested capital | roic, **not a predictor** | 76.8 / 78.8 | 0.81 / 0.70 like CFOA; 0.70 / 0.68 like the factor |
| ROA, net income / assets | roaq is one quarter's | 96.9 / 95.8 | 0.76 / 0.77 like the factor; 0.82 / 0.86 like return on equity |
| **INVGAP, sales growth less inventory growth** | near GrSaleToGrInv, likely | 57.5 / 55.8 | **It passed.** Tier B with one year back. HXZ t 0.74, and 0.57 / 0.58 like INVCH, which has the better record |
| **RECGAP, sales growth less receivables growth** | near GrSaleToGrReceivables, indirect | 71.1 / 67.6 | **It passed.** The list does not call it a predictor. HXZ t 1.47. It replaces 20.5% a month, the most of the nine |

The last two are left out by choice and not by a limit. With both, the combination's figure by the
same formula is 2.05 and 2.01 in place of 1.98 and 1.94, and only if they are as real as the others.
Each would also raise the hurdle for all.

## What today's tables cannot build

This is settled before anything is registered, because a later entry cannot join `WS02-ALL`. "On
disk" is the share of member months, financial companies left out, for which SEC's facts already hold the
line (`results/facts_on_disk.json`), S&P 500 / S&P 400. **None of it needs a pull.**

### A line that is not among the 40 items

| Idea | List | What the lead would add | On disk, % | Wait? |
|---|---|---|---|---|
| **Cash-based operating profit** (Ball and others 2016). HXZ t 3.57, the best here | CBOperProf, clear | Three things: prepaid costs, deferred revenue (within and after a year), accrued costs | Both years: prepaid 53.5 / 65.6; deferred within a year 37.5 / 37.0; accrued 60.1 / 65.4 | **No, but it is close.** Below |
| The same from the cash flow statement (the paper's Table 3) | the paper's, not the list's | The year's change in receivables, in inventory and in payables | 80.0 / 80.0; 65.7 / 64.3; 82.6 / 81.5. With gross profit and overheads: 37.6 / 37.8 | No: covers less still |
| Taxable to book income (Lev and Nissim 2004) | Tax, clear | Deferred tax expense | 79.1 / 79.1 | No. HXZ t 1.06 |
| Change in deferred revenue (Prakash and Sinha 2013) | DelDRC, likely | Deferred revenue within a year | Both years 37.5 / 37.0 | No: under half |
| Percent total accruals (Hafzalla and others 2011) | PctTotAcc, clear | Investing and financing cash flow | 95.6 / 94.9; 95.5 / 94.8 | No. HXZ t 3.14, but it needs shares sold, which is there for only 27% and 23% of all members, and half of its blanks may not be read as zero. It also counts payouts, which are WS-07's |
| Total accruals (Richardson and others 2005) | TotalAccruals, clear | The same two | The same | No. HXZ t 1.63 |
| Abnormal accruals (Xie 2001) | AbnormalAccruals, clear | Gross plant | 58.0 / 55.8 | No. HXZ t 2.95, but it is a regression inside each two-digit industry, and an index has too few names in most |

**The close call: cash-based operating profit.**
- *What holds it back is overheads, not the missing lines.* Gross profit and overheads are both there for 48.7% and 48.5% of the
  companies. No added line can lift it over that, and the limit is half.
- *Its nearest version today, CBPART, ranks 0.82 and 0.78 like CFOA*, and 0.95 and 0.89 like plain
  operating profit. So CFOA already brings most of it, for 93.6% and 92.3% of the companies.
- *What waiting would buy*: tier A in place of tier B for the cash idea, and the best published record. At
  the spread of the existing profitability factor and a true IC of 0.03, tier A's bars are cleared 63% of the time and tier
  B's 28% (report 02a).
- *What it would cost*: the lead adds the lines and makes the table again with its checks before anything is
  registered. It is over 0.70 like CFOA in its nearest version, so CFOA would then go.
- **Proposed: do not wait.** If the limit of half is thought too strict for the best idea in the papers,
  this is the one to wait for.

### More than one year back

The lab's table reaches back far enough; the helper hands over one year. The lead would let it hand over older ones.

| Idea | List | Years back | On disk, % | Wait? |
|---|---|---|---|---|
| Sales growth less inventory growth, on two years' average (Abarbanell and Bushee 1998) | GrSaleToGrInv, likely | 2 | Inventory 70.1 / 68.4; revenue 84.3 / 79.5 by any tag, 76.9 / 72.9 by one | No. HXZ t 0.74 |
| Sales growth less overheads growth, the same way | GrSaleToGrOverhead, likely | 2 | Overheads 59.8 / 56.9 | No. HXZ t 0.10 |
| Change in asset turnover (Soliman 2008) | ChAssetTurnover, clear | 2, and four more lines | Other current liabilities 43.8 / 34.4, the thinnest | No: under half |
| Stable or predictable earnings; volatility of return on assets | roavol, EarningsPersistence and others: indirect | 5 | Net income in all five 88.8 / 85.4 | No. The report finds no premium |
| Margin stability | not on it | 5 | Gross profit in all five 48.1 / 52.9 | No. t 0.36 at most in the report |
| Accrual quality (Francis and others 2005) | AccrualQuality, indirect | 5 or more | not counted | No |
| Quality minus junk (Asness and others 2019) | not on it | 5 | as above | No. Its growth part needs five years and its safety part is WS-03's and WS-06's. `WS02-ALL` does the averaging |

### A single quarter

The helper hands over twelve months, never one quarter. Akbas's eight-quarter trend needs it: DGPA is the
one-year reading. So does return on assets of one quarter (roaq, clear), which is a near copy of return on equity. Not worth waiting for.

## Left to other workstreams

| Idea | List | Whose |
|---|---|---|
| Asset growth, change in net operating assets, capital spending, share issuance, payouts, research spending | many, clear | WS-07 |
| Leverage, distress (Altman, Ohlson), cash holdings, interest cover | many | WS-03 |
| Change in quarterly taxes, earnings streaks, earnings consistency | clear, one likely | WS-04 |
| Cash flow, sales or assets against price | clear or likely | WS-01 |

## Other ideas left out, never measured

| Idea | Why |
|---|---|
| Cost of sales and overheads / assets (OPLeverage, clear) | A sign of risk, not of quality, and it bets against operating profit. No workstream lists it: it is named here so that it is not lost |
| Mohanram's score (MS, clear) | For the dearest fifth of stocks only, and it needs quarterly history |
| Gross margin's growth less sales growth (indirect) | Close to gross margin, which is seen |
| Net income with research added back / assets | A variant of ROA |
| Effective tax rate (ETR, indirect) | The list does not call it a predictor |
| Goodwill's share of assets | About deals: WS-07's |
| Share of cash flow spent on plant | WS-07's |
| Years of loss; a flag for a loss | Two values, or few names in these indexes |
| How far the profit measures agree | No paper gives it a direction |
| Any of the seven against its industry | The harness makes the sector-neutral row itself, and each would be one more test |

## Known limits that touch the seven

- **Tier A rests on the list's definitions, on fresher figures** (open question 1).
- **The controls skip the fourth quarter; these figures do not.** A result can look new only because it repairs
  that. The findings report says so beside the incremental row.
- A figure at another scale, a new holding company's small balance sheet and two bases with no second version are left as
  they are (report 02b).
- A blank read as zero has its year before read as zero too. The lab's mark covers twelve months only.
- GPA, ACCR and DGPA cover 56% to 67% of the companies that are not financial, and say nothing about the rest.
- **How little one test can see**: at a true IC of 0.03 and the factor's spread, tier A is missed 37% of the time and tier B 72%
  (report 02a). "Not shown" is a likely answer for several.

## Open questions

Each has a proposed answer.

1. **Does fresher data keep tier A?** The list rates the yearly versions. It has versions on one quarter's flow, rated "indirect", which would be tier B.
   Ours are neither: the yearly definition, brought up to date each quarter. *Proposed: tier A*, with the difference in each entry's reference.
2. **GPA, PACC and CFOA are close relatives of the seen factor.** *Proposed: all three allowed.*
3. **ACCR has no taxes payable, and NOA no deferred charges.** The list's code reads missing taxes payable as zero; SEC's facts
   on disk hold them for 55.9% and 50.1%, so the lead could add them. Its code for NOA would leave a name with no
   deferred charges blank. *Proposed: tier A for both*, with the difference said.
4. **Wait for cash-based operating profit?** *Proposed: no.*
5. **Are NOA and INVCH this workstream's?** HXZ file both under investment. Their own papers are about earnings that will not last, and neither WS-07's
   list nor its literature report names them. *Proposed: here.* WS-07 is then told.
6. **Financial companies left out of all seven, and so of `WS02-ALL`.** *Proposed: yes.*
7. **The limits were set in this session.** Is half of the companies the right least coverage? It removes both forms of operating profit. *Proposed: it stands.*
8. **INVGAP and RECGAP passed and are left out by choice.** *Proposed: left out.*

## Decisions, 24 Dec 2026 (project decisions, made before any result)

Written from 3:06pm NZ (from the clock). Everything above this heading stays as it was first committed (`f5d0cbf`), but for
one line that points here. **No definition is reworded.**

**The seven and `WS02-ALL` are approved, with the proposed answers to all eight questions**, and three
decisions, in their own words:

1. "Question 1. A yearly definition read on the last twelve months, by the day they became public, keeps the list's rating: the
   formula and the span are the same, and only how soon it is read differs. A version on one quarter's flow is another
   definition. Each entry says this."
2. "PACC, GPA and CFOA are allowed. Each entry gives its correlation with the seen factor, and that the factor was "not shown" in both periods.
   PACC's says that it leans against that factor."
3. "Cash-based operating profit is not waited for. INVGAP and RECGAP stay out. None of the three is registered later because of a
   result."

So the eight questions are settled:

| Question | Settled as |
|---|---|
| 1. Fresher data and tier A | Tier A is kept: decision 1 |
| 2. GPA, PACC, CFOA | Allowed: decision 2 |
| 3. ACCR with no taxes payable, NOA with no deferred charges | Tier A for both, with the difference said in the entry |
| 4. Cash-based operating profit | Not waited for: decision 3 |
| 5. NOA and INVCH | WS-02's, and not WS-07's. The lead tells WS-07 |
| 6. Financial companies | Left out of all seven, and so of `WS02-ALL` |
| 7. The limits set in part 1 | They stand |
| 8. INVGAP and RECGAP | Left out: decision 3 |

## Put right after the check, 24 Dec 2026

Written from 10:02pm NZ (from the clock), before any result. The text above stays as it was.

**Four coverage figures were known when the limits were set, and not three** (the check before the first run,
`research/reviews/ws_02/pre_run_check.md`, issue 7). "The limits, and what they left" names three. The fourth is overheads as a line,
53.2% and 47.4% of all member months (report 02b). The script committed with the limits names all four (`candidate_values.py`, "What was known
when the limits were set"; `fb2b1c0`). It is the line by which both forms of operating profit, OPA and OPBE, fail the limit of half of the
companies. The limits were still committed before any result, and the decision that they stand (question 7) is not changed by this.

**The coverage given above is of the tables of filed figures before the decisions of 24 Dec 2026.** The tables were made again that evening.
The new coverage is in `results/coverage_change_sp500.json` and `coverage_change_sp400.json`.

## Where the figures are from

`results/candidate_values_sp500.json`, `candidate_values_sp400.json` and `candidate_picks.json` (`candidate_values.py`);
`results/facts_on_disk.json` (`facts_on_disk.py`); the papers' in `research/literature/ws-02-quality.md` and
`research/literature/ws-02-additions.md`. In `facts_on_disk.json` a figure is dated by its filing day, not by SEC's
acceptance time, so its shares are close to what the table would give and are not the table's.
