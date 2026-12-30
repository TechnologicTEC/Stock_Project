# WS-18, the final three: the design

Written 27 Dec 2026, from 3:34pm NZ (from the clock), on branch `research/ws-18-final-three`. **A design. Nothing
is registered, built or run, and no return was worked out.** The rulings it follows, F1 to F11, are in `LOG.md`,
word for word; F6 to F11 came after the design's review, and it was brought in line with them the same day. The data folder was not opened: every count below is from a result file already in the
repository, and is named.

Each statement is one of three kinds. **Source**: what a paper, the list or a file says. **Worked out**:
arithmetic done here. **Chosen**: a choice no source settles, listed again in Section 9.

**Note, 29 Dec 2026: WS18-NSI is dropped, before registration, by rulings F15 and F17.** Its definition had gained a condition that day, and neither version of it does what the ruling asks. Section 12 says when, why and what was
measured. What the sections below say of three entries was written when there were three; Section 6's drafts are of the two that are left and of their combination. No return had been read.

## Bottom line

1. **All three ideas can be defined from a source that was read, and all three are Tier A.** Chen and
   Zimmermann's list rates each "clear": `ShareIss1Y`, `RD` and `cfp`.
2. **The figure for research spending is settled.** Hou, Xue and Zhang (2020), Table 3, give 0.70% a month, t
   2.75. The planning note's "not confirmed" can come off.
3. **Operating cash flow to price is close to three rows already seen, and may be registered (ruling F6).** It is a price ratio, as the
   site's own valuation factor is, and its top line is WS02-CFOA's and half of WS02-PACC's. If it ranks the stocks 0.80 or more like any row
   already seen, it is the same test again and is dropped.
4. **Research spending speaks for a third of the S&P 500 and a quarter of the S&P 400.** The rest file no such
   line and have no value.
5. **The likeliest result is "not shown" for all four entries.** At the size expected, a single entry clears its bars 5%
   to 8% of the time, and the combination 1% to 3.5%.
6. **WS18-NSI has no value before about March 2017**, 87 months in place of 101. The lab's list of splits starts in January 2016, and a
   change over a year needs a year of it. The review found this (Section 11).

## 1. What was read

| Source | What was opened | Where |
|---|---|---|
| Chen and Zimmermann, Open Source Asset Pricing | The table `SignalDoc.csv` (331 rows), and the code of the three signals: `ShareIss1Y.py`, `RD.py`, `cfp.py`; also `SignalMasterTable.py`, `CompustatAnnual.py` and parts of `CRSPMonthly.py`, which make their inputs | github.com/OpenSourceAP/CrossSection, commit `9f05339` of 27 Oct 2026, the head of its main branch. Release v2.1.0 is of the same day |
| Pontiff and Woodgate (2008), Journal of Finance 63(2) | The full text: data, definition, Table III | The Journal's pages at repec.udesa.edu.ar |
| Fama and French (2008), Journal of Finance 63(4) | The full text: Tables II to IV, the appendix | The same site |
| Chan, Lakonishok and Sougiannis (2001), Journal of Finance 56(6) | The full text: data, Tables III and IV | lsvasset.com |
| Desai, Rajgopal and Venkatachalam (2004), The Accounting Review 79(2) | Its sample, definitions, Table 2 and the test of negative cash flows, as a search service gives a text copy at thefreelibrary.com | The published pages are a scan with no text, and were not read |
| Hou, Xue and Zhang (2020), Review of Financial Studies 33(5) | The full text: Tables 3 and 4, and the definitions A.2.24, A.3.10 and A.5.4 | global-q.org |

**Hou, Xue and Zhang's three rows** (source; Table 3, top less bottom tenth, % a month, held a year). They leave out
financial companies and those with negative book equity. The row for issuance is the high end less the low.

| Row | NYSE breakpoints, value weights | The same, in the first paper's years | Every stock, value weights | Weighted slope (WLS) |
|---|---|---|---|---|
| Nsi, net stock issues | -0.64 (t 4.47) | -0.86 (t 4.77) | -0.78 (t 5.19) | -0.17 (t 4.32) |
| Rdm, research spending to market | **0.70 (t 2.75)** | 0.47 (t 1.38) | 0.79 (t 2.23) | 0.37 (t 2.32) |
| Ocp, operating cash flow to price | 0.70 (t 3.14) | 0.57 (t 2.11) | 0.83 (t 3.26) | 0.27 (t 2.63) |

How it was confirmed: the page's text in reading order gives the heading "NYSE-VW NYSE-EW All-VW All-EW FM-WLS FM-OLS
NYSE-VW-SS FM-WLS-SS" and, under it, the row `Rdm 0.70 2.75 1.56 6.43 0.79 2.23 1.77 5.44 0.37 2.32 0.44 4.98 0.47 1.38
0.11 0.69`. **In the first paper's own years the value-weighted figure is not significant.** The planning note did not
say so.

## 2. What holds for all three

These lines are part of each definition.

- **The as-of day** is the lab's: the last trading day before the month is entered. Everything read was public by it.
- **The filed figures** are the lab's (`research.lab.features.filed`), as first filed, by the day each became public. A
  flow is twelve months. No figure whose period ended over 200 days before the as-of day is used.
- **How fresh.** The list reads yearly figures at least six months old, and share counts six months old. Here they are read as
  soon as they are public. The project decision of 24 Dec 2026 covers it: "A yearly definition read on the last twelve
  months, by the day they became public, keeps the list's rating: the formula and the span are the same, and only how soon it
  is read differs."
- **The market value**, where one is needed, is `filed.market_caps`: the lab's own, for the whole company, at the
  as-of day's close. The list's is the whole company's too (`mve_permco`), at a month's end. January 2016 has none, so
  two of the three entries have 100 months and not 101.
- **Property trusts have no value in any of the three.** The list keeps share codes 10, 11 and 12 only
  (`SignalMasterTable.py`, line 49), and a real estate investment trust has a code ending in 8. Here that is SIC code 6798. (That CRSP's
  second digit 8 means a trust is general knowledge, not read here.)
- **The SIC code** is today's, applied to the past (limit WS00-L1). A name with no code is kept.
- **A blank stays blank.** Nothing is ever read as zero: `may_be_zero` is not used.
- **Nothing is trimmed, logged or made relative to a sector.** The harness ranks, so a cut at the ends would change nothing, and a
  sector version would be a variant.
- **A higher value is the one predicted to do better.** The predicted sign is +1.

## 3. WS18-NSI: little net share issuance over a year

(Note, 29 Dec 2026: dropped, by rulings F15 and F17. The definition gained the condition of Section 12 that day, before any return was read, and is not registered. This section is kept as it was written.)

**The main paper.** Pontiff and Woodgate (2008): the change in the log of shares outstanding over a year, the count adjusted for
splits. They use counts six months old "to be conservative", since the vendor's dates were uncertain. **The list**: `ShareIss1Y`,
"Share issuance (1 year)", predictor, 1_clear. **Its code**: (shares six months ago less shares eighteen months ago) over
the shares eighteen months ago, where shares are `shrout` times `cfacshr`. (The table's words say `shrout/cfacshr`. The code multiplies, and the code decides.)

**The definition**

    value = -(count now - count a year before) / count a year before

| Point | What is settled |
|---|---|
| The two counts | `value` and `before` of one item, never one from each. First `shares_cover_page`, the count on the report's cover. Where it lacks either of the two, `shares_engine_tag`, the count on the balance sheet. Where that lacks either, blank |
| Why the cover first | It is there with a year before for 87.1% of the S&P 500's member months and 87.7% of the S&P 400's; the balance sheet's for 57.9% and 63.8% (`filed_check_two_ways.json`, "with_a_year_before"). WS-02 took the same order for the same use, on 24 Dec 2026, before any of its results |
| The dates | The count now is the newest in date. The one before describes the day 364 days earlier, within nine days (the lab's rule 4). Each is as first filed |
| Splits | Both counts are put on the as-of day's basis by the lab's share-split list (`one.splits`), which leaves out a split already in the count. The feature does nothing more. A split after the as-of day changes nothing |
| **A count from before the split list starts** | **Blank where the count before describes a day before 4 January 2016.** The list is read off the price files, and that is their first day. Only three splits before it were added by hand (Ross Stores, Edwards, Global Payments, all 2015), and at least one is known to be missing (CalAtlantic, one for five, 1 October 2015; `research/reviews/market_caps/by_hand/jumps.md`). A missed two-for-one would read as the largest issuer in the index. The pair is chosen first: where the cover's pair is blank for this, the balance sheet's is not tried. **So the entry starts about March 2017 and has about 87 months, not 101** (56 of discovery, 31 of validation) |
| Stock dividends | A stock dividend is a split of 1.05, 1.03 or 1.08 in that list, once `lead/returns` is on `main` (its ruling Q). It is then no issuance |
| Spin-offs | They do not scale a share count. The list already leaves them out |
| Shares issued in a merger | **They count as issuance.** Pontiff and Woodgate count them, and find the result with and without stock mergers |
| A new company number after a merger | The lab's list of companies decides. **Carried on** (14 changes): the earlier company's count is the one before. In 13 of the 14 rows one new share was given for one old (`carried_on.csv`). The terms of the other, Pinnacle in January 2026, were not read, and it is outside the test window. **Not carried on**: blank until the new company's own count is a year old |
| An exchange of shares at another ratio, same name | Where the lab's list holds it (Charter, May 2016, 0.9042), it is taken out as a split is. Where it does not, it reads as issuance or as a purchase, unless the size rule blanks it |
| A change of share class | A company with several classes files no single cover count that the lab can read. So it takes the balance sheet's count at both ends, or is blank. In the year after a company goes from several classes to one, or the other way, one end is missing on the cover and the same applies. **No average count is used, and no count is added up from classes** |
| The size of change that is blank | **More than double, or less than half: blank.** Exactly double or half is kept. The next item is not tried in its place: the pair is chosen first and the size is judged after |
| A count of zero | The value is blank, and the other item is not tried |
| Banks and insurers | Kept. The list's code keeps them, and so does Pontiff and Woodgate's sample |
| Property trusts | Blank (Section 2) |

**Why double and half.** (Chosen, on the lab's own rule.) The lab's market caps already treat a count over 2 times or under half the
last one as not to be trusted alone (rule C, 5 Dec 2026), and WS-02 used the same two limits. It catches a figure at another scale, a shell
company's count and a missed large split. **What it costs**: a company that really doubled its shares in a year is dropped, though it is what
the idea is about. In Fama and French's top fifth of issuers the average is 20% to 26% of the shares, so a doubling is rare.
**What it misses**: a two-for-one split absent from the list, in a company that also bought shares back, reads as 1.9 and passes. Before 2016 that
would be common, which is why those counts are blank. From 2016 on the list was read in the filings and put right (`P1-C2`), and it would be rare.

**Why not Pontiff and Woodgate's own error rule.** They undo a change of over 20% that is 95% reversed within three months. That
reads the three months after, which nobody had on the day. It is not used, and nothing stands in for it.

**Tier: A.** The span, twelve months, is the list's and the paper's.

**Expected size: 0.01.** (Worked out.) 0.64 a month, with the 58% fall after publication (McLean and Pontiff 2016) put on the 82% of
the source's years before 2008, leaves 0.30, which is an IC of 0.011 at the planning note's assumed spread of 8% across stocks. As large
as in the source it would be 0.023.
**For large stocks**: Fama and French (2008) find it in big stocks as in small, slope -1.71, t -5.28.
**Against**: Pontiff and Woodgate find nothing before 1970, which Fama and French call the more serious stain on it. The strong negative
returns are in the top fifth of issuers alone. No source gives a figure among large stocks after 2016. **Hou, Xue and Zhang's own two figures point lower**: 0.86 in the
first paper's years and 0.64 over all of them leave about 0.17 a month for the years outside the paper's (the planning note's sum), an IC of about 0.006. They agree on the direction.

**Known limits**
- The cover can hold the shares issued and not those outstanding. The market caps have rulings for the known cases (CPAY, GXO, JBHT, PCG,
  GNW, DLTR), and **those rulings do not reach the filed counts**. They are 35 member months in the test window, and each error can come back a year later as
  the count before. Garmin's 27 months are 4% to 10% out. A known limit, not repaired.
- A figure at another scale: 0.13% of member months for the balance sheet's count, 0.04% and 0.03% for the cover's (report 02b). The size rule
  takes these.
- Tootsie Roll's 3% stock dividends of 2020 to 2025 are not in the split list: it reads as a 3% issuer each year.
- A count filed again at another value is not blanked (13 and 5 member months for the cover, 245 and 170 for the balance sheet).
- About one member month in eight has no cover count with a year before. How many the balance sheet fills is not known until it is
  counted. The gap is worst in Telecom / Media (46.2% and 57.4% have a cover count at all, `filings_coverage.json`).
- No standing check of the lab looks at the change in a count over a year. One is made before registration (rulings F9 and F11; Section 8), on twenty values in each index, of which at least fifteen must be held to a filing. It says little of the rest.
- The first year or so of the window has no value, so discovery is judged on about 56 months and not 70.

**Close to a result already seen? No.** No entry so far reads a share count or a purchase of shares. No ruling is needed on what it is made of. How like it is to every row already seen is
measured before registration all the same, and at 0.50 or more it goes to the owner (ruling F10).

## 4. WS18-RDM: research spending over market value

**The main paper.** Chan, Lakonishok and Sougiannis (2001): research spending over the market value of equity, stocks in five
groups, and **a separate group for stocks with no research spending**. **The list**: `RD`, "R&D over market cap", predictor, 1_clear. **Its
code**: `xrd / mve_permco`, and a missing `xrd` is dropped. The table and the code agree.

**Is a company that files none a zero? No source read says so.**
- The paper puts such stocks in a group of their own, and does not rank them.
- The list's code leaves a missing figure missing. Its data step reads 30 other items as zero when missing, and `xrd` is not one of them
  (`CompustatAnnual.py`, lines 164 to 170).
- Hou, Xue and Zhang "keep only firms with positive R&D expenses".

(Another signal of the list, research capital over assets, does read missing as zero. It is another idea and rated for small companies alone.)

**The definition**

    value = research_and_development / market cap

| Point | What is settled |
|---|---|
| Spending | The lab's item, twelve months, as `filed.figures` gives it: `ResearchAndDevelopmentExpense`; only where that has no figure in date, the line without research bought with another company, even if it is newer. A figure the lab blanks for two bases is not filled by the second line |
| No line filed | **Blank, never zero**, even where the lab says it may be zero |
| A filed zero | Zero, as the list's code has it. (Hou, Xue and Zhang drop it; the code decides) |
| Below zero | Blank. A cost can be below zero for a time in the filings, and it is then not spending. The list's code would keep it: the one difference |
| Market value | The whole company's, at the as-of day's close. Blank where the lab has none |
| Banks and insurers | Kept if they file the line. Almost none does: 0.0% of the S&P 500's bank months and 2.8% of the S&P 400's |
| Property trusts | Blank (Section 2) |

**What is left out, and what it means** (`filed_check_two_ways.json`, "covered", 2016 to May 2024)

| | S&P 500 | S&P 400 |
|---|---|---|
| Member months with a figure | 31.4% (28.2% in 2016, 36.8% in 2024) | 26.7% (25.4%, 29.8%) |
| **Left out** | **68.6%** | **73.3%** |
| Names a month, on average (worked out) | 158 | 107 |
| Names in a top fifth, about | 32 | 21 |
| Left out because nothing but zero was filed, by the lab's marks | 55.6% | 60.6% |
| Left out for another reason | 13.0% | 12.7% |

By sector, on the earlier count of the same item (`filings_coverage.json`): Biotech / Pharma 92.7% and 67.5%, Technology / Software 77.1% and
77.9%, Healthcare Services 50.5% and 54.5%, Industrials / Materials 38.8% and 37.5%; Utilities, Real Estate and Banks 4% or less.

- **The result is about the companies that file research spending, and says nothing of the rest.** "Low" means a company that spends little,
  not one that spends nothing.
- It is largely a ranking inside technology, health care and industry. A clear result could be one of those sectors against another. The
  harness's sector-neutral row bears on that, as a figure with no verdict.
- **Fewer names make a noisier month.** The noise in a month's rank IC from the count of names alone is 0.08 with 158 names and 0.10 with
  107, against 0.05 with 430 (worked out: one over the root of the names less one). The harness's noise bar is made on the same names, so the bar is fair, but
  the test sees less.
- **Some companies come and go inside a year.** One that gives the line in its annual report alone has a figure for 200 days after its
  year ends and then none. At 400 days the coverage would be 39.7% and 33.7%, on the earlier count. The list holds a yearly figure for twelve
  months. The lab's helper refuses more than 200 days, and nothing is asked for: a limit.

**Tier: A.** The formula and the span are the list's.

**Expected size: 0.01.** (Worked out, then rounded down.) 0.70, cut on the 62% of the source's years before 2001 (its row starts in July 1976), leaves 0.38 a month, an
IC of 0.0135. The planning note has 0.015. It is put at 0.01 because technology and drug stocks spread wider than the 8%
assumed, which makes the IC smaller for the same return (chosen). As large as in the source it would be 0.025.
**For large stocks**: the nearest is Hou, Hsu, Wang, Watanabe and Xu (2022), 0.41% a month, t 2.18, in the largest fifth, as the literature note
gives it; not opened here.
**Against**: not significant with value weights in the first paper's years (t 1.38). Chan and others say the stocks that rank high are past losers
with low profit. Their Table IV, equal weights, first year: 15.8% for the lowest fifth, 26.5% for the highest, and 19.9% for stocks with no research spending,
which is near the middle.

**Known limits**
- The market caps' limits, until the seventh build. This design waits for it.
- Two tags that differ in meaning: 28.5 and 3.5 points of coverage in the S&P 500, 26.2 and 1.0 in the S&P 400 (`filed-figures-items.md`). The
  findings report gives the share from each.
- Twelve months on two bases with no second version: 1.6% and 2.5% of the figures put together from pieces.
- The market value can already hold a company just bought, while the twelve months of spending do not. It reads low for up to a year.

**Close to a result already seen? Not by what it is made of.** No entry so far reads research spending. But the market value is under it, and
high values are past losers with low profit, so it may lean on the valuation, momentum and profitability controls. How much is not known.
**It is measured from values before registration, against every row already seen** (Section 8), and at 0.50 or more it goes to the owner (ruling F10).

## 5. WS18-OCFP: operating cash flow to price

**The main paper.** Desai, Rajgopal and Venkatachalam (2004): operating cash flow over the market value of equity, where the cash flow is worked
out as earnings plus depreciation less working capital accruals, and the market value is at the end of the fourth month after the year ends. **The
list**: `cfp`, "Operating Cash flows to price", predictor, 1_clear. **Its code**: the filed operating cash flow (`oancf`) over `mve_permco`; where
no cash flow was filed, income less accruals in its place. The table and the code agree.

**The definition**

    value = operating_cash_flow / market cap

| Point | What is settled |
|---|---|
| Cash flow | The lab's item, twelve months, as `filed.figures` gives it: `NetCashProvidedByUsedInOperatingActivities`; only where that has no figure in date, the same for continuing operations, even if it is newer. A figure the lab blanks for two bases is not filled by the second line |
| No cash flow filed | Blank. The list's second way (income less accruals) is not used: it needs taxes payable, which the lab does not hand over, and touches the 5% or so with no figure |
| Whose market value | The whole company's, every class of share, as the lab's market caps give it |
| On what day | The as-of day's close. The paper's is four months after the year's end and Hou, Xue and Zhang's is in December; the list's code takes the month's own, as here |
| A negative cash flow | **Kept, and ranked lowest.** The list's code keeps it. The paper keeps it, tests it, and finds the result no different without it. Hou, Xue and Zhang drop it |
| Banks, insurers and property companies | **Blank: SIC codes 6000 to 6999.** The paper drops them, and so do Hou, Xue and Zhang. A bank's operating cash flow moves with loans held for sale and with trading. The list's code does not drop banks and insurers: a difference, said in the entry |

**What is left out.** Financial companies are 19.6% of the S&P 500's member months and 24.3% of the S&P 400's (9,981 of 50,953 and
9,809 of 40,400, `candidate_values_*.json`). Of all members 94.9% and 93.7% have a cash flow, fewest in 2018 (89.5% and 87.4%).

**Tier: A**, with the two differences said. WS-02's entries were allowed theirs in the same way (its `CANDIDATES.md`, questions 3 and 6).

**A point on the list's own evidence.** Its table quotes "2E R1", 1.275% a month and t 2.77. In the text copy read, Panel E of the paper's Table 2 is the older cash
flow, earnings plus depreciation: 15.3% a year, t 2.77. Operating cash flow is Panel F: 14.9% a year, t 2.65. So the list seems to quote the row above the
right one. The two are nearly equal and the code is of operating cash flow, so the rating is taken to stand.

**Expected size: 0.01.** (Worked out.) 0.70, cut on the 71% of the source's years before 2004 (its row starts in July 1972), leaves 0.35 a month, an IC of 0.013. As
large as in the source it would be 0.025.
**For large stocks**: no figure among large stocks alone was found; value weights with NYSE breakpoints are the nearest.
**Against**: the version on one quarter fades within six months (0.47, t 1.82). Value measures as a group have been weak since 2007
(`ws-01-valuation.md`).

**Known limits**
- The market caps' limits, as above, and the lag after a company is bought.
- **The controls skip the fourth quarter on about 84% of name-dates, and this entry does not.** So its incremental row can look new only
  because it repairs that. The findings report says so beside the row.
- Twelve months on two bases with no second version: 3.6% and 4.3% of the figures put together, most in 2018 (9.1% and 11.4%).
- 10 member months at another scale in the S&P 500, none found in the S&P 400.

**Close to a result already seen? Yes, to three. Ruled on: it may be registered (F6).**

| Row seen | How it is close | What was seen (figures with no verdict of their own unless said) |
|---|---|---|
| The site's valuation factor: price to earnings, to book and to sales | The same kind of thing: a yearly amount over the market value. In Hou, Xue and Zhang's Table 4 the value measures rank stocks 0.44 alike on average | 2016 to 2021: S&P 500 +0.0113 (t 0.55), S&P 400 +0.0068 (t 0.37). 2021 to 2026: +0.0218 (t 1.17) and +0.0249 (t 1.48) (`ws-00.yaml`; report 00) |
| WS02-CFOA, operating cash flow over assets | The same top line, over assets in place of market value | S&P 500 +0.0178 (t 1.44); S&P 400 +0.0087. Not shown |
| WS02-PACC, low percent operating accruals | The same cash flow is half of it: cash flow less profit, over the size of the profit | S&P 500 -0.0045 (t -0.42); S&P 400 -0.0031. Not shown |

`RULES.md` (23 Dec 2026): "An entry close to a row already seen is allowed only if its definition was committed before that row was seen.
Otherwise it comes to me." This definition was not. So it was put as a question. For allowing it: the definition is the
paper's of 2004, and nothing in it was fitted to any of the three. Against: the two nearest rows lean the predicted way, so a clear result would be partly one already glimpsed. (The third
leans the other way.) The planning note marked this idea "close: no"; this design does not agree with it.

**What was ruled**
- F6: it may be registered. Its likeness to every row already seen is measured from values alone and reported in the entry. **Under 0.80 with every one of them it goes ahead without another
  ruling. At 0.80 or more with any of them, in either index, the sign left out, it is dropped and not replaced.** The line of 0.50 is not put to this entry.
- F7: a clear result is always reported with those three rows beside it, and with the words that two of them already leaned the same way.

## 6. The draft registry entries

**Text only. `registry/ws_18.yaml` does not exist, and this session does not make it.** The session that registers copies this, fills in the
date, itself, and the places marked `<...>` from Section 8's measures, and changes nothing else. All four go in one commit. (If an entry is dropped before then, it is
left out, and WS18-ALL loses its name from `combines` and the words that speak of it, and gains the line on banks at the end of this section.)

(Note, 29 Dec 2026: WS18-NSI's draft is taken out by rulings F15 and F17, and WS18-ALL is changed as this section says: its name, the words that speak of it, and the line on banks. The draft as it was is in git, at `a7e0807`. No return had been read.)

```yaml
workstream: ws-18
registered_on: <the day>
registered_by: <the session that registers it>
questions:
  - id: WS18-RDM
    name: Research spending over market value
    hypothesis: >
      Of the companies of an index that file research spending, those that spend most
      for their market value do better over the next 21 trading days than those that
      spend least. The reason given is that the spending lowers today's profit, and
      that investors give too little for what it may bring.
    definition: >
      research_and_development / market cap. The spending is twelve months, the newest
      whose period ended no more than 200 days before the as-of day, under the first of
      the lab's two tags that has one; a figure the lab blanks is not filled by the second.
      The market cap is the lab's, for the whole company, at the as-of day's close. A
      company with no figure has no value: it is never read as zero, whatever may_be_zero says. A filed
      zero is zero. A figure below zero is blank. SIC code 6798 (property trusts) has no
      value; the code is today's, applied to the past, and a name with no code is kept.
    tier: A
    reference: >
      Chan, Lakonishok and Sougiannis (2001), The Stock Market Valuation of Research and
      Development Expenditures, Journal of Finance 56(6). In Chen and Zimmermann's Open
      Source Asset Pricing it is the clear predictor RD, "R&D over market cap". Their
      code is this formula, and leaves a missing figure missing. The list reads the last
      full year, at least six months old. This is the yearly definition read on the last
      twelve months, by the day they became public: the formula and the span are the
      same, and only how soon it is read differs, so it keeps the rating (project
      decision, 24 Dec 2026). A version on one quarter's flow is another definition. One
      difference: a figure below zero is blank here.
    prior_evidence: >
      For: Hou, Xue and Zhang (2020) 0.70% a month, t 2.75, value weights, 1976 to 2016,
      companies with spending above zero alone. Against: 0.47, t 1.38, in the first
      paper's years. High values are past losers with low profit, so it may lean on the
      controls. Median monthly rank correlation with every row already seen, by index:
      <from the measure; each under 0.50 in size, or the ruling given>. IT SPEAKS FOR PART OF THE INDEX ONLY: 31.4% of the S&P 500's
      member months and 26.7% of the S&P 400's have a figure, most of them in
      technology, health care and industry. Coverage: <by index and year>.
    predicted_sign: 1
    rough_size: 0.01
    horizon: 21 trading days
    test_plan: >
      One run in the S&P 500, then one in the S&P 400, on the 100 months of discovery
      and validation with a market cap. Against it: the S&P 500's headline does not
      clear both bars at 5%; the mean IC is on the wrong side in discovery or in
      validation; the incremental IC is on the wrong side; the S&P 400's headline is on
      the wrong side. The findings report gives the share of values from each tag.
      "Not shown" is the likeliest result: at a true IC of 0.01 it clears its bars about
      5% of the time, and less if so few names make its months noisier.
    reason_for_one_index: none
    noise_seed: 18000002
    status: pre-registered
    n_variants_tried: 1
    result: not run

  - id: WS18-OCFP
    name: Operating cash flow to price
    hypothesis: >
      The companies of an index that take in the most operating cash for their market
      value do better over the next 21 trading days than those that take in the least.
      The reason given is that prices follow reported profit too closely, and are slow to
      see the cash behind it.
    definition: >
      operating_cash_flow / market cap. The cash flow is twelve months, the newest whose
      period ended no more than 200 days before the as-of day, under the first of the lab's
      two tags that has one; a figure the lab blanks is not filled by the second. The market
      cap is the lab's, for the whole company, at the as-of day's close. A negative cash flow is
      kept and ranks lowest. A company with no figure has no value, and nothing stands in
      for it. SIC codes 6000 to 6999 (banks, insurers, property) have no value; the code
      is today's, applied to the past, and a name with no code is kept.
    tier: A
    reference: >
      Desai, Rajgopal and Venkatachalam (2004), Value-Glamour and Accruals Mispricing: One
      Anomaly or Two?, The Accounting Review 79(2). In Chen and Zimmermann's Open Source
      Asset Pricing it is the clear predictor cfp, "Operating Cash flows to price". Their
      code is this formula. Two differences: where no cash flow was filed it takes income
      less accruals, and here the value is blank; and it keeps banks and insurers, which
      the paper leaves out, as here. The list reads the last full year, at least six
      months old. This is the yearly definition read on the last twelve months, by the
      day they became public: the formula and the span are the same, and only how soon it
      is read differs, so it keeps the rating (project decision, 24 Dec 2026). A version
      on one quarter's flow is another definition, and the list does not rate it a
      predictor.
    prior_evidence: >
      For: Hou, Xue and Zhang (2020) 0.70% a month, t 3.14, value weights, 1972 to 2016,
      with negative cash flows left out; 0.57, t 2.11, in the first paper's years.
      Against: no figure for large stocks alone was found, and value measures have been
      weak since 2007.
      CLOSE TO THREE ROWS ALREADY SEEN, and allowed by a ruling of 27 Dec 2026 (F6, in
      research/workstreams/ws_18/LOG.md), made before any value of it was seen: "Under 0.80
      with every one of them, it goes ahead without another ruling. At 0.80 or more with any
      of them, in either index, it is the same test again: it is dropped and not replaced."
      The site's valuation factor: 2016 to 2021 +0.0113 (t 0.55) and +0.0068 (t 0.37), 2021 to
      2026 +0.0218 (t 1.17) and +0.0249 (t 1.48), S&P 500 then S&P 400. WS02-CFOA, the same
      cash flow over assets: +0.0178 (t 1.44) and +0.0087, not shown. WS02-PACC, of which
      the same cash flow is half: -0.0045 (t -0.42) and -0.0031, not shown. None of these is
      evidence for or against this entry. Median monthly rank correlation with every row
      already seen, by index: <from the measure; each under 0.80 in size>. Coverage: <by
      index and year>.
    predicted_sign: 1
    rough_size: 0.01
    horizon: 21 trading days
    test_plan: >
      One run in the S&P 500, then one in the S&P 400, on the 100 months of discovery and
      validation with a market cap. Against it: the S&P 500's headline does not clear both
      bars at 5%; the mean IC is on the wrong side in discovery or in validation; the
      incremental IC is on the wrong side; the S&P 400's headline is on the wrong side.
      The findings report says beside the incremental row that the controls skip the
      fourth quarter and this entry does not. A clear result is always reported with the
      three rows above beside it, and with the words that two of them already leaned the
      same way (ruling F7, 27 Dec 2026). "Not shown" is the likeliest result: at a
      true IC of 0.01 it clears its bars about 5% of the time.
    reason_for_one_index: none
    noise_seed: 18000003
    status: pre-registered
    n_variants_tried: 1
    result: not run

  - id: WS18-ALL
    name: the equal-weight combination of this workstream's entries
    combines: [WS18-RDM, WS18-OCFP]
    hypothesis: >
      The companies of an index that rank high on average over the two entries do
      better over the next 21 trading days than those that rank low. Each is a different
      sign that a company is cheap for what it does with its cash: it
      spends on research that lowers its profit, or it takes in much cash for its price.
      They are expected to rank the stocks unlike each other, so the noise of one should
      partly cancel that of another, if the entries are real.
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
    prior_evidence: >
      None of its own. Against: a name needs one of the two, so almost no financial
      company has a value (only a bank or insurer that files research spending, and it has
      one from that alone). For the two in three that file no research spending it is one
      entry and not the average of two. If research spending is the only one that is
      real, most names carry none of it.
    predicted_sign: 1
    rough_size: 0.015
    horizon: 21 trading days
    test_plan: >
      Run last, after both runs of the two, one run in the S&P 500 and then one in the
      S&P 400, on the months with a value. Against it: the S&P 500's headline does not
      clear both bars at 0.5%; the S&P 400's does not clear both at 5%; the mean IC is on
      the wrong side in discovery or in validation; the incremental IC is on the wrong
      side.
    reason_for_one_index: none
    noise_seed: 18000004
    status: pre-registered
    n_variants_tried: 1
    result: not run
```

### How alike the three are expected to be

**Little: about 0.1 for the average pair.** (Source for the anchor, chosen for the rest.) In Hou, Xue and Zhang's Table 4, Panel A, measures of value and of
investment rank stocks 0.10 alike on average, value and intangibles 0.12, investment and intangibles 0.06. Those are averages over
many measures and every stock, not these three in these indexes.

| Pair | Expected | Why |
|---|---|---|
| NSI and OCFP | A little alike, 0.1 to 0.2 | Companies with much cash for their price can buy back shares. Fama and French say that those that buy back tend to have higher net cash flows |
| RDM and OCFP | Near nil, either way | Both have the market value underneath, which pulls them together. Research spending is taken out of the cash flow, which pushes them apart, most of all in young drug companies |
| NSI and RDM | Near nil, or a little against | Companies that spend on research pay staff in shares, and young ones sell new shares. The large ones buy back heavily |

- **What the average can gain** (worked out). Three entries equally strong and 0.1 alike make one 1.6 times as strong as each; two make one 1.35 times
  as strong. Most names have two. So 0.01 each gives about 0.014 to 0.016: hence 0.015. This is arithmetic if all three are real, not a forecast.
- **Its chance.** At 0.015 it clears Tier B's bars 1% to 3.5% of the time (the planning note's table). It is not the best chance here.
- **What the average leans to.** A name with three ranks can reach plus or minus 0.5; one with two can reach only 0.33. So the companies that file research
  spending are over-represented in its top and bottom fifths. That follows from the program's one fixed way of averaging. It is said in the findings report and not changed.
- **Its first year is another universe.** Until about March 2017 WS18-NSI is blank, and a name needs two ranks. So for about 13 months the average ranks only the companies that file research
  spending, about 150 and 105 names, and after that most of the index. The findings report says so beside its rows.
- **If one is dropped before the first run** (F2), it leaves `combines` by the dated line of the skill, or is never in it if it goes before registration. With two members,
  half of the entries is one: **a bank with a share count alone would then have a value.** If only one is left there is nothing to combine, and it goes to the owner.

## 7. What each result would mean, written before any is seen

The chance of each, at the planning note's figures (worked out there; in the S&P 500, both bars at 5% for the single entries):

| Entry | No effect at all | The size expected, 0.01 | As large as in the source |
|---|---|---|---|
| WS18-NSI, on 87 months (worked out here by the note's formula, which gives its 9% and 51% at 101) | 1.3% | 8% | 44% |
| WS18-RDM | 1.3% | 5%, or less | 22%, or less |
| WS18-OCFP | 1.3% | 5% | 22% |
| At least one of the three, taken as separate | 4% | 17% | 66% |

**A clear result**: the S&P 500's report says "clears both bars".
- It is the first step and not the last. For Tier A the sign must also be right in discovery, in validation, in the incremental row and in the S&P 400.
- **Then it still has to pass the final false-discovery step**, over every entry of the program. With these four the count is 66, and an entry that stands alone needs a t of
  about 3.26 (worked out; 3.24 at 62). An entry that clears its bars at a t between 2.3 and 3.2 most likely does not pass it. Until that step it is "clears both bars" and nothing more: nothing is promoted, and nothing in the
  screener or the bots changes.
- It would be weak evidence. With no effect in any of the three, one would still clear its bars 4% of the time.
- WS18-NSI: that companies which buy back shares did better here. WS18-RDM: that it held among companies that file research spending, and no wider. WS18-OCFP: only with its
  incremental row beside it, and with the words on the fourth quarter.
- **A clear result for WS18-OCFP is always reported with three rows beside it** (ruling F7): the site's valuation factor, WS02-CFOA and WS02-PACC, **and with the words that two of them already leaned the same way**.
  That holds wherever the result is given: the registry entry, the findings report, the hand-over and any later summary.
- A mean rank IC of 0.10 or more is stamped "suspect". It is treated as a fault, and the work stops.

**A result close to the bar**: "not shown", on the predicted side, with a t at or above the one-sided 5% value of Student's t (about 1.66).
- **It is recorded as "not shown", and is treated in every way as any other "not shown".** The word "close" gives it no right to anything: no second look, no other window, no other universe, no sector version.
- It is said to be what luck gives about one time in twenty for each entry with no effect, and also what a true effect of 0.01 to 0.02 often gives. The months cannot tell the two apart.
- Whether it goes on a watchlist is settled once, by the program's one written rule for every entry, which is not written yet.
  (Note, 28 Dec 2026: it is written now. It is ruling L5, word for word in `research/LOG.md` of that day, and it is applied once, in the closing report.)

**"Not shown"**: everything else.
- **It is not "no effect".** With the spreads the planning note uses, a mean of zero would leave room for a true IC of about 0.024 either way for WS18-NSI and 0.034 for the
  other two (worked out: twice 0.111 over the root of 87, and twice 0.171 over the root of 100). So a mean of zero would not even speak against effects as large as the papers' (0.023 and 0.025), and the size expected, 0.01, would stay possible for all three.
- A large t on the wrong side is "not shown" too, and counts against the idea. The sign is not turned round and tried again.
- For the site: a null for WS18-OCFP says that a fuller price ratio did not do visibly better than the site's own three. It does not say that the site's factor fails.

**Whatever they show, the search then closes (F3).** No entry is added, varied or run again because of a result. It opens again only for a new source of data or a longer history, by a new ruling.

## 8. What has to be in place, and what the build needs

**Before registration (F4)**
1. `lead/returns` on `main` with its second half: the split list with the stock dividends, the seventh build of the market caps, the control table made again, the bound and the baseline.
2. **The check of the change in a share count (rulings F9 and F11)**, before any return is read:
   - *Drawn*: in each index, the twenty values of WS18-NSI farthest from zero, either side, among those the definition leaves standing, the size rule included. A value that stands in several months is one value: one company and one pair of counts. Equal
     distances go by the key, then the month.
   - *Held to*: the filings on disk. No call is made. One whose filing is not on disk is listed by name as not checked, is counted neither right nor wrong, and none is drawn in its place.
   - *Enough of them* (ruling F11): **the check counts only if at least fifteen of the twenty in each index can be held to a filing.** If fewer can, in either index, the filings that are missing are put in a request in `research/requests/`, by name and with their exact count, and
     **nothing is registered until they are read or a ruling is given**. The twenty drawn do not change: once the filings are read, the same twenty are judged.
   - *Wrong* means that the company's shares did not change by about that much: a split missed or put in twice, a figure at another scale, shares issued for shares outstanding, one class for all, or another company's count. Shares issued in a merger are right.
   - *Then*: an error found is recorded as a known limit, or goes by the materiality rule. **The size rule is not moved.** At least fifteen held to a filing and five or fewer wrong, in each index: the work goes on. **More than five of the twenty in either index: it comes back for a ruling**, and nothing is registered before it.
   - The rule is written in the script's own text and committed before the draw.
3. **Measures from values alone, no return**, by a script of this workstream's with its rule committed first, as WS-02's `candidate_values.py`:
   - coverage of each entry by index, year and sector; for WS18-NSI also from which count, and how many are blanked for size, for the split list's first day and for a zero;
   - the median monthly rank correlation of each with **every row already seen**: the four controls, the parts of the site's valuation factor, WS-02's seven entries and their combination, and WS-06's thirteen; and with each other.
     The size is read without its sign, in each index by itself, and held to the line before it is rounded. Each figure is reported in the entry.
   - **For WS18-NSI and WS18-RDM the line is 0.50** (ruling F10): at 0.50 or more with any row already seen, in either index, the entry goes to the owner before registration. The figure is WS-02's of 24 Dec 2026, which it put to the site's factor and its parts.
   - **For WS18-OCFP the line is 0.80** (ruling F6): under it with every row already seen, the entry goes ahead without another ruling. At 0.80 or more with any of them, in either index, it is dropped and not replaced.
   - Likeness among the three themselves is given and decides nothing.
   - **"Too few values" has one test**: the rule of `RULES.md`, at least 20 names with a value in at least half of the window's months, in both indexes. WS-02 also asked for half of the companies that are not financial. That was a limit of its own and is not used here:
     WS18-RDM would fail it, with at most 39% and 35% of them, and that is known now. F1 names the idea, and its narrow reach is stated in place of a limit.
   - **Nothing measured there changes a definition.** Its only effects are: the places marked `<...>` are filled, WS18-NSI or WS18-RDM goes for a ruling, WS18-OCFP is dropped, or an entry with too few values is dropped.

**Before the first run**: `research.lab.enough_values ws_18` in both indexes. WS18-RDM is the one to watch; at 158 and 107 names a month it should pass.

**What the lab does not hand over yet** (nothing in `research/lab` was changed)

| What | Needed? | What is done |
|---|---|---|
| The seventh build of the market caps, and the split list with stock dividends | Yes | Both come with `lead/returns` |
| The splits and stock dividends from mid-2014 to 3 January 2016 | No: ruled out (F8) | They are not pulled or read. WS18-NSI is blank where it would need them, and keeps its 87 months or so |
| A check of the change in a share count over a year. The six standing checks look at the counts and not at their change, and at no split between the two days | Yes: ruled (F9, F11) | Made by this workstream before registration, as item 2 above says |
| The rulings on wrong cover counts (J and O) for the filed counts | Not asked for | They reach the market caps alone. A known limit, with its size in Section 3 |
| One count for a company with several classes of share, a year apart | Not asked for | Blank, or the balance sheet's |
| Spending from an annual report for more than 200 days | Not asked for | A limit, Section 4 |
| Taxes payable, for the list's second way to a cash flow | Not asked for | Blank |
| The hashes of the lab's tables in a result made from them | On the lead's list already | The measures of this section should carry them |
| `PROGRAM.md` Section 7 stops at WS-17, and `CLOSED` in `hook_set.py` | The lead's | The registry code takes any two digits: `ws_18.yaml` gives 18,000,001 to 18,999,999. No entry holds a seed there |

**The build itself**: `research/lab/features/ws_18/` with `parts.py` (the SIC codes; the pair of counts), `nsi.py`, `rdm.py`, `ocfp.py` and `combined.py`; tests in `tests/research/ws_18/`. Tables:
`filed_figures`, `filed_for`, `market_caps`, `sic_codes`. Each table row in Sections 3 to 5 is a test, with a row dated after the as-of day that must not be seen.

## 9. What was chosen here, on what, and what was known

**What this session had seen when it chose**: WS-02's eight rows, the valuation factor's rows, that none of WS-06's thirteen is shown (not their figures), and the planning note's chances. No return of any of
the three ideas in these indexes has been worked out by anyone in the program, and none was read here.

| Choice | On what | Could a result already seen have moved it? |
|---|---|---|
| The three ideas | Ruling F1, on the planning note's list | **It could have.** The note was written with every row of WS-02 and WS-06 known, and it took their spreads for its chances. WS18-OCFP is of the one family whose seen rows all lean the predicted way. The note's own reasons are the papers' figures and the data on hand |
| Blank before the split list starts | What the list covers, found by the review | No. It was decided with no value of the entry seen |
| Cover count first, then the balance sheet's | Coverage, and WS-02's order, set before its results | No |
| Double and half | The lab's rule C, and WS-02's | No |
| Property trusts out of all three | The list's code | No |
| Banks and insurers in NSI and RDM | The list's code | No |
| All financial companies out of OCFP | The paper, and Hou, Xue and Zhang. The list's code differs | It is also WS-02's choice for WS02-CFOA, whose row was seen. The reason given stands without it |
| Negative cash flows kept; a filed zero kept | The list's code | No |
| Research spending below zero blank | No source ranks it | No |
| No line filed is blank | The paper, the list's code, and Hou, Xue and Zhang | No |
| Expected size 0.01 for RDM, where the planning note has 0.015 | The unrounded 0.0135, and the wider spread of such stocks | It decides nothing in a run |
| 0.50 for WS18-NSI and WS18-RDM; 0.80 for WS18-OCFP | WS-02's line, and ruling F10; ruling F6 | Not this session's. Both were set before any likeness was measured |
| How the twenty share counts are drawn, and what "wrong" means | Rulings F9 and F11; the words they leave open are settled here | No. No value of the entry has been seen |
| "Close to the bar" from the one-sided 5% value | A usual level, for a sign said beforehand | It changes no verdict |

**Where the design could look ahead, and why it does not**: counts and figures are as first filed, by the day public; a split after the as-of day is not put in; Pontiff and Woodgate's rule that waits three months is not used; market caps are the as-of
day's. **What remains**: the SIC code is today's; the lab's lists of splits, of companies carried on and of share classes were ruled in 2026 from filings of the time; a count or figure filed on the as-of day after the close is used, one day before the month is entered.

**What could not be confirmed**
- Desai and others from the published pages: a text copy was read. Whether the list meant Panel E or F.
- Any figure for the three among large stocks after 2016.
- Hou, Hsu, Wang, Watanabe and Xu (2022), and McLean and Pontiff (2016): taken from the literature and planning notes, not opened.
- That SIC 6798 matches the vendor's share code for trusts, name by name.
- How many member months have a balance sheet pair where the cover has none, and how many the size rule blanks.
- How like the controls each is. It is measured before registration.
- The spread of 8% across stocks behind every expected size: the planning note's assumption.

## 10. What waits for a ruling

(Note, 28 Dec 2026: one thing waits now. The second check of the share counts, ruling F13, found four of the S&P 500's ten largest falls in the count wrong, where two are allowed. The hand-over has them.)

(Note, 29 Dec 2026: that is ruled on, by F15 to F17. WS18-NSI is dropped: Section 12. One thing waits now. WS18-RDM and the site's valuation factor rank the S&P 500 0.5104 alike, over the line of 0.50, so by ruling F10 it goes to the owner before registration. The hand-over has the figures.)

(Note, later on 29 Dec 2026: that is ruled on too, by F18 to F20. WS18-RDM may be registered, with the words of F18 beside any clear result; WS18-NSI stays dropped; and the false-discovery step is over 65 tests. The three entries are in `research/registry/ws_18.yaml`. No definition was changed. Nothing waits now.)

**Nothing now.** The one question, whether WS18-OCFP may be registered, was answered on 27 Dec 2026 by ruling F6.

Three things found before registration could still bring one: WS18-NSI or WS18-RDM at 0.50 or more with a row already seen (F10); more than five of the twenty share counts wrong in either index (F9); and fewer than fifteen of them that can be held to a
filing (F11), which brings a request, and a ruling if the filings are not read. If WS18-OCFP is dropped
(F6), no ruling is needed: the combination is of the other two, with what Section 6 says of that.

## 11. What the review found, and what was done (27 Dec 2026)

A subagent that did not write this design was told to look for anything left open, anything that could look ahead, and anything chosen because of a result already seen. It found no look-ahead. Each of its
points was checked here against its source.

| The review's point | Checked against | What was done |
|---|---|---|
| 1. The split list starts in January 2016, and a change over a year reaches back to mid-2014. A missed two-for-one would rank as the largest issuer | `pull.py` (the first bar, 4 Jan 2016); `prices.own_splits`; the fixes table on this branch and on `lead/returns` (three splits before 2016 in each); the market caps' review on CalAtlantic | **Stands, and it is the one that mattered.** Such a value is blank. 87 months, and the chances worked out again |
| 2. "Too few values" had no line before registration, and WS-02's stricter one was not named | `RULES.md`, 24 Dec 2026; WS-02's `CANDIDATES.md` | **Stands.** One test, the rule's; that WS18-RDM would fail WS-02's is said |
| 3. The line for a close relative left out most rows already seen | `RULES.md`, 23 Dec 2026 | **Stands.** Every row seen is measured, WS-06's too. (The lines are since rulings F6 and F10's) |
| 4. WS18-OCFP is close to WS02-PACC as well, which leans the other way; and the planning note marked it "close: no" | `registry/ws_02.yaml`; the entry's reports | **Stands.** The row is added in the table, the entry and the question |
| 5. "Financial companies have no value" in the combination is not true of one that files research spending | `combination.py`; Section 4's own 2.8% | **Stands.** Corrected |
| 6. "Not this session's" does not answer whether a seen result moved the three ideas | The planning note | **Stands.** Section 9 says that it could have |
| 7. Two shares of years before publication counted from 1967 | Hou, Xue and Zhang's rows start in 1976 and 1972 | **Stands.** 62% and 71%; the expected sizes do not move |
| 8. The planning note's lower figure for issuance was left out | Its part 6 | **Stands.** Added in Section 3 and in the entry |
| 9 to 12. QuidelOrtho's ratio is in its row; the list's words and code differ on `cfacshr`; a zero count; the order of the tags | `carried_on.csv`; `SignalDoc.csv`; `filed.py` | **Stand.** Each is corrected |

**Found here while checking**: until about March 2017 the combination can rank only the companies that file research spending (Section 6).
**Not checked by the review**: Desai and others' panels, which it had no text of; the two papers named in Section 9 as not opened; how many member months point 1 touches, which needs the data.

## 12. The condition of ruling F15, and why WS18-NSI is dropped (29 Dec 2026)

**When and why the condition was added**: on 29 Dec 2026, by ruling F15, because the second check of the share counts had found four of the S&P 500's ten largest falls wrong. Each of the value's two counts was to be borne out by the average share count
of the report that first gave it, up to 1.15 times apart. **No return had been read, for this entry or any other of the workstream.** The rule for both versions is the text of `count_averages.py`, committed at `cbde938` and `c7cdd05`, before either was measured.

**What was measured** (`results/count_averages_sixty.json`, on the sixty values already held to filings)

| | Of the five wrong, kept | Of the fifty-five right, kept |
|---|---|---|
| Version 1 | 1: FFIN | 35 |
| Version 2, a count also stands where a deal with an S-4 was completed | 1: FFIN | 48 |

- **Neither blanks all five, so by F15 the entry is dropped.** By F2 it is not replaced, and by F17 the work goes on with the other two. The 1.15 was not moved and no other repair was made. The second check was not made again, since F16 asks for it with the version chosen and there is none.
- **Why FFIN is kept.** Its report of 30 April 2019 had already restated for a two for one split that took effect on 4 June. It did so for the count (135,702,134) and for the average (135,494,254) alike, so the report bears its own count out. The fault is in what comes after: the lab
  puts that split in once more, since it took effect after the report was filed. An average from the same report cannot show it.
- **The reading that this turns on**, written before anything was measured: the count is taken as filed, and the average as the report gives it, with only a split in effect by the count's day put in. The ruling does not say what is done where the report's average already holds a split that
  was not in effect by then. Nothing was taken out of an average. Were such a split taken out, FFIN's average would be about 67.7 million and the value would be blank. That was not measured, on the sixty or on anything else.
- The right values lost. Version 1: LUMN twice, OKE, FIS twice, LHX and GPN twice in the S&P 500; WBS twice, PR, MODG, SYNH twice, MDR twice, HTZ, AZTA, VVV and TRN in the S&P 400. Version 2 loses seven of these: PR, SYNH twice, HTZ, AZTA, VVV and TRN. Two of the sixty have a count whose report
  gives no average (LIN and DVN), and it stands.
- Of all the entry's values, version 1 would blank 2.30% in the S&P 500 and 3.19% in the S&P 400, and version 2 1.26% and 1.96%, under the 10% that would have stopped the work (`results/count_averages_blanks_*.json`, with the years and the signs).

**What it changes in the combination, WS18-ALL**
- It is of two. Half of two is one, so a name needs one rank alone. Most names have only WS18-OCFP's, and their value is half of that rank. A bank or insurer has one only where it files research spending.
- The part of Section 6 on its first year being another universe no longer holds: both entries start in February 2016.
- The expected size in the draft, 0.015, was worked out for three. The same arithmetic for two gives 0.0135. The draft is changed only as Section 6 says, so it keeps 0.015. It decides nothing in a run.
- The program's count of tests becomes 65 with these three, and not 66.
