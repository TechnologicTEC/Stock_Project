# WS-02: papers opened for the findings report

Read 25 Dec 2026, after all eight results were recorded. A reason for a failure is given in
`research/findings/ws_02.md` only where one of these supports it. Each part says what was read.
The long papers were searched for the passages below, not read from end to end.
`research/workstreams/ws_02/findings.py` copies figures from this file.

**Opened again on 25 Dec 2026, for the review's issue 2** (`research/reviews/ws_02_review.md`): Hou, Xue and
Zhang as published and Novy-Marx's PDF, their text taken out and searched; the two others as a search service
gives them. Lines marked "added" are from that reading. Every t now has the sign of its figure: Hou, Xue and
Zhang's Table 3 prints t values as sizes, and their text gives them with a sign ("-0.27% per month (t = -2.19)").

## Novy-Marx, Quality Investing (working paper)

Read: the author's PDF (mysimon.rochester.edu/novy-marx/research/QDoVI.pdf), from the start to the section on
long-only investors, Tables 1 to 5. It has no date on its first page; its sample runs from July 1963 to December
2013. It is in none of the public indexes asked: the one record with this title is another author's.

- Method: top less bottom 30%, weighted by size, NYSE breakpoints, made again each June. Financial companies
  are kept, and are ranked by themselves.
- Table 4, the Russell 1000, % a year. "among large caps none of the strategies, including value, generated
  significant excess returns".
- Gross profit over assets there: 1.95% a year (t 1.49) as a plain spread, and 4.99% a year (t 4.60) once the
  market, size and value are taken out.
- Accruals ("earnings quality") there: 1.27% a year (t 1.18), and 1.85% a year (t 1.72) once the three are taken out.
- In the whole market gross profit over assets earns 2.70% a year (t 2.15).
- Added. The returns are after estimated trading costs, which the paper puts at about half a point a year for the
  strategies among large companies. So they are not plain returns, as the harness's are.
- Added. "None of the strategies" takes in all seven quality measures and value. The abstract calls gross
  profitability particularly powerful among the quality measures, among large companies above all.
- Added. Table 4, the Russell 2000: accruals 2.02% a year (t 2.45); gross profit over assets 3.32% a year (t 2.99).

## Hou, Xue and Zhang (2020), Replicating Anomalies

Read: the authors' PDFs of October 2018 and of the published version (theinvestmentcapm.com): Table 3 with its
note, the text on gross profit over assets, and the definitions in the appendix. January 1967 to December 2016.
High less low, so a minus means that low values did better.

- Table 3, tenths with NYSE breakpoints, weighted by size, % a month: gross profit over assets 0.37% a month (t 2.63); net operating
  assets -0.44 (t -3.25); inventory change -0.44 (t -3.33); percent operating accruals -0.39 (t -2.89); operating
  accruals -0.27 (t -2.19).
- The same table, a regression over all companies each month, weighted by size: gross profit over assets 0.12 (t 2.05); net
  operating assets -0.18 (t -4.87); inventory change -0.13 (t -2.29); percent operating accruals -0.07 (t -1.51);
  operating accruals -0.10 (t -1.66). The last two are under 1.96 in size.
- Gross profit over assets of a year earlier: 0.16% a month (t 1.04). They say the measure over today's assets is mixed with
  the investment effect.
- Added. That 0.16 is from their text, which gives 0.38 (t 2.62) for the measure over today's assets. Their Table 3
  prints 0.17 (t 1.13) and 0.37 (t 2.63). The gap between text and table is the paper's own.
- Added. How the regression weights: each company by its market value, on values cut at the 1st and 99th percentiles
  and standardised each month. The same table's other regression weights every company alike, and there percent operating
  accruals have a slope of -0.11 (t -5.02). They say that such a regression can be dominated by the very small companies.
- Added. Operating accruals there are the balance sheet's before 1988 and the cash flow statement's from then on.
- Net operating assets there, by their appendix, come to long-term debt, debt due within a year, minority interests, preferred
  stock and common equity, less cash and short-term investments, over assets a year earlier. So preferred stock is
  counted, and so is debt due within a year. Companies with no inventory in two years are left out of the inventory change.

## Green, Hand and Soliman (2011), Going, Going, Gone?

Read: the abstract, on the publisher's page. The paper itself was not opened.

- The returns to Sloan's accruals "appear to have decayed in U.S. stock markets to the point that they are, on
  average, no longer reliably positive".
- They put it down in part to more hedge fund money trading on it, and perhaps, more weakly, to a smaller signal.

## McLean and Pontiff (2016), Does Academic Research Destroy Stock Return Predictability?

Read: the abstract, on the publisher's page.

- 97 published predictors: returns are 26% lower out of sample and 58% lower after publication.

## Akbas, Jiang and Koch (2017), The Trend in Firm Profitability and the Cross-Section of Stock Returns

Read: the abstract, on the publisher's page, and the opening of the November 2015 draft. The results were not opened.

- The recent path of profit predicts returns, and the level of profitability does not take that in.
- The abstract says nothing of large companies against small ones, and nothing of one year's change taken alone. What
  `ws-02-additions.md` says on small stocks is from summaries and is not used as a reason.
- Added. The 0.83% a month in the registry is in a summary of an early draft (alphaarchitect.com, January 2015), which
  says that it is with equal weights, 1977 to 2012. A summary of the November 2015 draft (paperswithbacktest.com) gives
  1.02% with equal weights and 0.43% weighted by size, and says that the effect is weaker for large companies. The paper itself
  was not opened, so none of this is confirmed.

## Lim, Sotes-Paladino, Wang and Yao (2024), The value of growth

Read: the authors' draft of 26 September 2023 (eprints.lancs.ac.uk/id/eprint/209602), the abstract and the introduction. Its tables
were not opened then; Table 4 was, later that day (the lines marked "added"). Published in the Journal of Banking and Finance.

- Growth in profitability predicts returns, and "the effect should diminish with firm scale". They find both.
- Between strong and weak growth, raw returns and those adjusted for risk "decrease monotonically with firm size". Inside every
  group by size they are positive and significant.
- Added. Their measure is the change over a year in one quarter's operating profit over book equity: revenue less cost of goods,
  overheads and interest, over the book equity of four quarters before. It is not gross profit over assets.
- Added. Table 4 of the draft, raw returns weighted by size, 1975 to 2019, strong growth less weak: 2.10% a month (t 12.10)
  in the smallest fifth of companies and 0.31% a month (t 2.14) in the largest.

## Oyeniyi (2018), The (Gross Profitability) Trend is Your Friend

Read: as a search service gives them, the tables for the US of S&P Global Market Intelligence's report of June 2018. An industry report,
not a paper. January 1988 to February 2018, fifths, ranked inside each sector, financial companies left out.

- Gross profit of one quarter over assets, less the same a year before. The rank correlation with the next month's return is
  0.011 in the Russell 1000 and 0.019 in the Russell 2000, both marked significant at 1%.
- WS02-DGPA takes twelve months and not one quarter, and does not rank inside sectors.
- Added. Table 5 tests other ways to measure the trend, in the Russell 3000 alone. A year's change in twelve months' gross profit
  over assets, which is WS02-DGPA's own definition, has a rank correlation of 0.011 in the Russell 3000, and the quarterly one 0.016 there.
  Both are marked significant at 1%, on the ranking inside each sector.

## Asness, Frazzini and Pedersen (2019), Quality minus junk

Read: the published PDF's definitions of its profitability measures.

- Cash flow over assets there is net income plus depreciation, less the change in working capital and **less capital
  spending**. WS02-CFOA is operating cash flow, with no capital spending taken off. So it is near that part of quality
  minus junk and not the same. The registry says "a part of quality minus junk". The tier, B, does not rest on it.

## Not opened again

Ball and others (2016) and Hafzalla and others (2011) were opened on 24 Dec 2026 (`ws-02-additions.md`). Sloan (1996),
Thomas and Zhang (2002), Hirshleifer and others (2004), Novy-Marx (2013) and Chen and Zimmermann (2022) are cited as the source of an idea, a definition or a tier, not for a reason.
