# Valuation Signals and US Stock Returns: Literature Review (Citation-Checked)

As of 2 December 2026. Prepared for an explainable, point-in-time, long-only, monthly-rebalanced stock-scoring model for the S&P 500 and S&P 400.

## Citation check: what changed

All 34 papers and sources that support claims in this report were looked up and opened in a public record: the journal, a repository, the author's page, SSRN, NBER, or the publisher. None looks invented. Claims that the original report got wrong or overstated have been corrected in the text. Items that still could not be verified from a primary source are moved to the final section, **Unverified: do not rely on without checking**. No conclusion in this report depends on them.

Method: no reference-lookup tool was available. Each entry was searched on the web and checked against a primary record. Numbers and quotes were checked against the paper's own text wherever an open copy could be fetched. A search snippet was not counted as verification.

## Bottom line

Valuation measures still predict US stock returns, but by much less than the original papers report, and least reliably among the largest stocks. The best-replicated signals are net payout yield, operating-cash-flow yield and the enterprise multiple. Raw book-to-market is the weakest common signal in US large caps.

- **Ranking.** In Hou, Xue & Zhang (2020), 1967–2016, NYSE breakpoints, value-weighted deciles, the high-minus-low spreads are:
    - net payout yield 0.64%/month (t = 3.40)
    - operating-cash-flow-to-price 0.70% (t = 3.14)
    - enterprise multiple 0.54% (t = 2.86)
    - book-to-market 0.54% (t = 2.61), sales-to-price 0.50% (t = 2.37) and earnings yield 0.44% (t = 2.26), all only marginal
    - dividend yield alone 0.25% (t = 1.03), which fails
- **Size.** The value premium decreases with firm size and is weak among the largest stocks. Israel & Moskowitz (2013) find value alphas insignificant in the largest size quintile. Israel, Laursen & Richardson (2021) find only weak evidence for B/P in US large caps.
- **Industry-relative measurement.** Comparing a firm with its current industry peers captures the predictive part of market-to-book (Golubov & Konstantinidi 2019). The industry's valuation versus its own trailing five-year level adds nothing. This evidence is weakest in the largest size quintiles, so it supports industry-neutral construction more than it proves a large-cap gain.
- **Since 2007.** HML averaged −0.86% a year from January 2008 to March 2025, against +5.20% a year over 1926–2007 (Li, Ng & Swaminathan 2026). The drawdown is mostly explained by a collapsing value–growth valuation spread and by book value missing intangibles (Arnott et al. 2021; Eisfeldt, Kim & Papanikolaou 2022). Li et al. conclude the underperformance is cyclical, not permanent. The bear case (Lev & Srivastava 2022) is not refuted.

For a long-only S&P 500 / S&P 400 model, use an industry-neutral composite of EV/EBIT, cash-flow yield and net payout yield. Pair it with gross profitability, test the two indexes separately, and expect roughly half the published effect sizes.

## Key findings

1. **Published magnitudes are inflated.** Across 97 predictors, McLean & Pontiff (2016) find portfolio returns 26% lower out of sample and 58% lower after publication. Hou, Xue & Zhang (2020) find 42% of their 68 value-versus-growth anomalies significant with NYSE breakpoints and value weights.
2. **Enterprise-value and cash-flow yields beat book-to-market.** Enterprise multiples, operating-cash-flow-to-price and net payout yield have higher t-statistics than B/M in the replication data. Loughran & Wellman (2011) and Gray & Vogel (2012) find the same.
3. **Large caps are the hard case.** Israel & Moskowitz (2013): the value premium decreases with size and is insignificant among the largest stocks. Long positions supply about 60% of value profits (abstract), which matters for a long-only design.
4. **Measure value within industries, with caution in mega caps.** Golubov & Konstantinidi (2019) and Asness, Porter & Stevens (2000) find within-industry valuation carries the predictability. In value-weighted portfolios, the industry-relative component is not significant in the two largest size quintiles.
5. **Quality helps value, especially in large caps.** Novy-Marx (2013) finds controlling for gross profitability greatly improves value strategies, especially among the largest stocks. Piotroski's annual F-score works mainly in small and medium firms and fails the value-weighted replication; its quarterly version passes.
6. **Adjusting book for intangibles helps.** Capitalising R&D and part of SG&A improves B/M: Arnott et al. find +2.2 points a year since 2007, and Eisfeldt et al. find higher returns across their whole sample. Two of the main studies have practitioner ties, and the post-2007 window is short.

## Details by signal

Unless noted, "HXZ" figures are from Hou, Xue & Zhang (2020): NYSE/Amex/Nasdaq stocks, NYSE breakpoints, value-weighted decile high-minus-low returns per month, mostly 1967–2016. Their "shorter-sample" column approximates each original study's period; it is not the originally published estimate.

### 1. Earnings yield (E/P)

- **Evidence.** Basu (1983), as replicated by HXZ: 0.44%/month (t = 2.26). The Fama–MacBeth WLS slope is 0.20 (t = 2.38). On the shorter sample it is 0.77% (t = 1.97), so the effect has decayed.
- **Quarterly E/P** (latest quarter's earnings, updated after the announcement date) is much stronger: 0.93% at a 1-month horizon (t = 4.94) and 0.59% at 6 months (t = 3.42).
- **Large vs mid caps.** HXZ's value-weighted deciles are dominated by stocks above the NYSE median ($2.6bn at end-2016), so they mostly reflect large and mid caps. No study found reports S&P 500 and S&P 400 separately.
- **Disagreement.** Gray & Vogel (2012) find E/M trails EBITDA/TEV. Israel, Laursen & Richardson (2021) find B/P weak in US large caps and not significant alongside E/P among the largest stocks.
- **Data.** Net income before extraordinary items, shares, price, earnings announcement or filing date.

### 2. Book-to-market (B/M)

- **Evidence.** HXZ replication of Rosenberg, Reid & Lanstein (1985): 0.54%/month (t = 2.61); FM-WLS slope 0.20 (t = 2.06). With current-price market equity (Asness & Frazzini 2013): 0.46% (t = 2.12). Quarterly B/M at a 1-month horizon is insignificant: 0.43% (t = 1.70).
- **Post-publication.** Fama & French (2021, abstract): value premiums over the market are on average much lower in the second half of July 1963–June 2019. Monthly volatility is too high to reject equal expected premiums in the two halves; forecasting regressions show a reliable decline only if coefficients are assumed constant. (The period-by-period figures are in the Unverified section.)
- **Size.** Israel & Moskowitz (2013), 86 years of US data: the value premium decreases monotonically with size; in the largest quintile the value spread alpha is 2.19% a year (t = 1.14), insignificant. Loughran (1997): in the largest size quintile (73% of market value), B/M has no significant explanatory power for 1963–1995; Fama–French results are driven by a January seasonal and low returns on small, young growth firms.
- **Disagreement.** Jensen, Kelly & Pedersen (2023) find overall factor replication rates of 77.3% in mega caps and 79.8% in large caps (NYSE 80th–100th and 50th–80th percentiles). This is for all factors, not value, so it does not overturn the B/M-in-large-caps weakness.
- **Verdict.** Mixed for large caps, modest for mid caps. Do not use raw B/M alone.
- **Data.** Stockholders' equity, preferred stock, deferred taxes, shares, price.

### 3. EV/EBIT and EV/EBITDA (enterprise multiple)

- **Loughran & Wellman (2011).** EM = (equity + debt + preferred − cash) / EBITDA. An EM factor built like Fama–French factors earns 5.28% a year; low-EM firms earn higher returns.
- **Gray & Vogel (2012).** NYSE/AMEX/Nasdaq non-financial, non-utility stocks above the NYSE 10th percentile, July 1971–December 2010, annual June rebalancing into quintiles. EBITDA/TEV is the best-performing metric: cheapest quintile 17.66% a year equal-weighted, 14.39% value-weighted. Value-weighted results are weaker, which the authors read as valuation metrics working better in smaller stocks.
- **HXZ.** EM deciles −0.54%/month (t = 2.86); FM-WLS slope −0.17 (t = 2.16); quarterly EM −0.71% (t = 3.21). The shorter-sample estimate (−0.67%, t = 3.27) is close, so decay is limited.
- **After publication.** Gray's own 2011–2015 update (practitioner blog, mid/large caps) found enterprise multiples last in that window, with EBIT/TEV somewhat better than EBITDA/TEV.
- **EBIT vs EBITDA.** Peer-reviewed tests use EBITDA. EBIT's edge rests only on practitioner evidence.
- **Verdict.** Strong overall; probably the best single ratio for large and mid caps, though no study isolates the S&P 400.
- **Data.** Operating income (plus D&A for EBITDA), short- and long-term debt, preferred, noncontrolling interest, cash and short-term investments, market cap. Exclude financials.

### 4. EV/Sales (sales-to-price)

- **Barbee, Mukherji & Raines (1996).** Over 1979–1991, sales-price and debt-equity had more explanatory power for returns than B/M or market value.
- **HXZ.** S/P earns 0.50%/month (t = 2.37); FM-WLS slope 0.29 (t = 2.30). On the shorter sample it is only 0.41% (t = 1.30), so the in-sample result does not hold with value weights.
- **EV/Sales itself** has no peer-reviewed test found; it is a practitioner extension.
- **Verdict.** Mixed. Use only within industries and at low weight.
- **Data.** TTM revenue plus EV components.

### 5. Free-cash-flow yield and cash-flow yields

- **HXZ.** Operating-cash-flow-to-price (Desai, Rajgopal & Venkatachalam 2004), from 1972: 0.70%/month (t = 3.14). Lakonishok–Shleifer–Vishny (1994) cash-flow-to-price: 0.43% (t = 2.14). Quarterly OCF/P: 0.64% (t = 2.28) at 1 month, insignificant at 6 months (0.47%, t = 1.82).
- **Gray & Vogel (2012).** FCF/TEV cheapest quintile 16.57% a year equal-weighted. Value-weighted three-factor alphas are 2.48% for EBITDA/TEV and 2.22% for FCF/TEV; the other metrics have no reliable alpha. Gray's 2011–2015 update rated FCF/EV the best metric of that window.
- **Fu, Xu, Zeng & Zheng (2024).** Past returns and free cash flows each predict returns after controlling for the other; buying high-FCF winners and shorting low-FCF losers beats plain momentum.
- **Verdict.** Strong for OCF yield; mixed-to-strong for FCF yield. Capex makes FCF noisier and penalises growth investment.
- **Data.** Operating cash flow, capex, price, EV components.

### 6. Shareholder yield / net payout yield

- **Boudoukh, Michaely, Richardson & Roberts (2007).** Payout = dividends + repurchases; net payout also subtracts issuance. Both contain more cross-sectional information than dividend yield, and the high-minus-low payout yield portfolio is a priced factor. Portfolio tests cover 1984–2003.
- **HXZ, from 1972.** Net payout yield 0.64%/month (t = 3.40); payout yield 0.38% (t = 1.86); dividend yield 0.25% (t = 1.03). Quarterly net payout fails at every horizon: 0.19% (t = 0.86) at 1 month, 0.25% (t = 1.19) at 6 months, 0.31% (t = 1.55) at 12 months.
- **Overlap.** Much of the work is done by issuance, which overlaps with net share issuance (Pontiff & Woodgate 2008: HXZ −0.64%, t = 4.47).
- **Disagreement.** Israel, Laursen & Richardson (2021) find only mixed evidence that heavy buybacks impaired value measures.
- **Verdict.** Strong for the annual measure. Use net payout, never dividend yield alone, and do not expect a quarterly update to help.
- **Data.** Dividends paid, repurchases, stock issuance (cash-flow statement), market cap.

## Cross-cutting topics

### Industry-relative vs own-history valuation

Industry-relative cheapness is well supported; cheapness versus a stock's own history is not.

- **Golubov & Konstantinidi (2019), "Where Is the Risk in Value? Evidence from a Market-to-Book Decomposition".** US CRSP/Compustat, tests 1975–2013, excluding financials and firms under $10M. Market-to-book splits into firm-specific error (price vs value implied by current industry multiples), sector error (current industry multiples vs the average of industry multiples over the past five years, including the current one) and long-run value-to-book.
    - Working-paper figures, monthly low-minus-high: firm-specific error 0.852% return-weighted (Sharpe 0.90) and 0.411% value-weighted; market-to-book 0.754% and 0.588%.
    - Sector error and long-run value-to-book earn about 0.12%/month, insignificant.
    - The firm-specific error is significant in all but the largest size quintile (return-weighted) and all but the two largest (value-weighted).
    - The abstract says the market-to-value component drives all of the value strategy's return.
- **Replication.** Beccalli, Doninelli & Orsini (2023), US 1975–2016, find the market-to-book spread comes almost entirely from the firm-specific error.
- **Asness, Porter & Stevens (2000), AQR/SSRN working paper.** All NYSE, AMEX and Nasdaq stocks, June 1963–November 1998. Size, B/M, cash-flow-to-price and other characteristics are reliably priced within industry, and within-industry measures give more precise estimates.
- **Own history.** No peer-reviewed US stock-level test was found. An MSCI blog by Virgaonkar & Alighanbari (May 2021) z-scores each stock's B/P, E/P, cash earnings/P, EBIT/EV and forward E/P against its own five-year history of daily data, in a global model over 2001–2020. It reports low correlation with cross-sectional value but gives no numbers in the text. Baba Yara, Boons & Tamoni (2021) show value returns are predictable from the value spread; that is factor timing, not a stock signal.
- **Verdict.** Use industry-relative construction. Treat own-history valuation as unproven.

### Value + quality (avoiding value traps)

- **Novy-Marx (2013).** Gross profits-to-assets has roughly the same power as B/M, and controlling for it greatly improves value strategies, especially among the largest, most liquid stocks.
    - Among the largest stocks, the profitability spread is 26 bp/month (t = 1.88) versus 14 bp (t = 0.95) for value. The two correlate at −0.58, and a 50/50 mix has a Sharpe ratio of 0.44 versus 0.34 for the market.
    - Among the 500 largest non-financials, buying the top 150 and shorting the bottom 150 on combined profitability and B/M ranks (June rebalance) earns 0.62%/month, Sharpe 0.74. Walmart and Johnson & Johnson were among the largest long holdings at the end of 2010.
    - Combining profitability with value lowers portfolio volatility.
- **Novy-Marx, "The Quality Dimension of Value Investing" (practitioner paper).** Popular quality add-ons help value in small caps; gross profitability is the best add-on in large caps.
- **Piotroski (2000).** 14,043 high-B/M firm-years, 1976–1996. A nine-signal F-score raises high-B/M returns by at least 7.5% a year; long winners/short losers earns 23% a year. Gains are concentrated in small and medium firms, low-turnover firms and firms with no analyst following; differentiation is weak among the largest firms.
- **HXZ.** Annual F-score fails with value weights (0.29%, t = 1.11). Quarterly F-score passes (Fq1 0.52%, t = 2.32; Fq6 0.48%, t = 2.39). HXZ classify it as a profitability anomaly.
- **Verdict.** Value + gross profitability is the best-supported upgrade for both indexes. Use a quarterly-updated F-score as a secondary filter, expecting more effect in the S&P 400.

### Intangibles-adjusted book value

- **Arnott, Harvey, Kalesnik & Linnainmaa (2021).** Intangibles = capitalised R&D + 30% of SG&A + acquired intangibles. iHML beats HML by 1.3 points a year over July 1963–June 2020, and by 2.2 points a year after 2007. The drawdown shrinks from 13½ years and −54.8% to 3½ years and −43.0%. The outperformance is significant at 5% only if treated as a single test. Research Affiliates disclosed a commercial interest.
- **Eisfeldt, Kim & Papanikolaou (2022).** Adds SG&A-based intangible capital to book. The intangible value factor prices assets as well as or better than HML with substantially higher returns, across the whole sample including recent decades, and sorts better within industries.
- **Park (2022).** iHML earns 5.9% a year (July 1976–December 2017) and 6.2% (July 1997–December 2017), versus 3.9% and 3.6% for HML.
- **Lev & Srivastava (2022).** Blame accounting that misidentifies value and glamour stocks, and a slowdown in value–glamour mean reversion during 2007–2018. They say value has been largely unprofitable for almost 30 years and leave open whether the slowdown is transitory.
- **Verdict.** Intangibles-adjusted B/M clearly beats raw B/M. Whether it beats earnings- and cash-flow-based yields is not established.
- **Data.** 10+ years of R&D and SG&A, plus goodwill and acquired intangibles.

## Since 2007: dead or cyclical?

The weight of evidence says cyclical and mismeasured, with a smaller premium to expect, not zero.

- **Li, Ng & Swaminathan (2026).** HML averaged 5.20% a year from July 1926 to December 2007 and −0.86% a year from January 2008 to March 2025. An implied value premium built from implied cost of capital forecasts value–growth cycles (main sample 1977–2023). They conclude recent underperformance reflects cyclical variation rather than a permanent shift.
- **Arnott et al. (2021).** HML fell 54.8% from January 2007 to June 2020. The value factor's relative valuation went from the top quartile of its history at the start of 2007 to the bottom percentile by June 2020. Changes in the valuation spread explain the entire drawdown with room to spare; revaluation accounts for 116% of the shortfall.
- **Israel, Laursen & Richardson (2021).** Underperformance is mainly due to a widening gap between prices and fundamentals. Long–short industry-neutral value shows little sensitivity to interest-rate levels. They find critiques of value generally lacking in substance, but also that B/P has weak evidence in the US large-cap universe.
- **Fama & French (2021).** The second-half decline is large on average but not statistically distinguishable.
- **Lev & Srivastava (2022).** The bear case: slower value–glamour mean reversion during 2007–2018 and accounting that misses intangibles.

Implications: give value a modest weight, avoid raw B/M, and use profitability as a hedge because it is negatively correlated with value. For year-by-year HML returns after 2020, compute them from the Ken French Data Library files directly.

## Point-in-time data requirements

Free SEC EDGAR XBRL data supports a clean test from about 2010 (large filers) or 2011 (all filers) onward. Anything earlier needs paid data.

- **Fields.**
    - Income statement: net income before extraordinary items, operating income, D&A, revenue, COGS, gross profit, R&D, SG&A.
    - Balance sheet: total equity, preferred stock, deferred taxes, short- and long-term debt, cash and short-term investments, noncontrolling interest, total assets, goodwill and intangibles.
    - Cash-flow statement: operating cash flow, capex, dividends paid, repurchases, stock issuance.
    - Market data: shares outstanding, daily prices, point-in-time industry codes.
- **Lags.** HXZ use quarterly earnings only after the announcement date (Compustat RDQ) and impose a 4-month lag on other quarterly items. Only 37% of earnings announcements include a balance sheet (Chen, DeFond & Park 2002, as cited by HXZ). Median filing lags are 46 days for NYSE/Amex and 52 days for Nasdaq (Easton & Zmijewski 1993). For a monthly model, treat the EDGAR acceptance timestamp of the 10-Q/10-K as the known date, and use current price, not fiscal-year-end price (Asness & Frazzini 2013).
- **XBRL phase-in (SEC Release 33-9002, January 2009).** Fiscal periods ending on or after:
    - June 15, 2009: large accelerated filers with public float above $5bn
    - June 15, 2010: all other large accelerated filers
    - June 15, 2011: all remaining US GAAP filers
- **EDGAR caveats.** Restatements arrive as later filings, so keep the first-filed value. Tags vary by firm, so map EV components carefully. EDGAR has no prices or index-membership history.
- **Paid data.** Pre-2009 backtests need Compustat (ideally point-in-time/snapshot) and CRSP for delisting-adjusted returns. Survivorship-free S&P 500/400 membership comes from S&P, CRSP or Compustat index files.

An EDGAR-based 2010–2026 test covers value's worst stretch, so it is a conservative test. Intangibles adjustment needs 10+ years of R&D and SG&A, so with EDGAR alone it is usable only from about 2020.

## Recommendations

Build one industry-neutral value composite, pair it with profitability, and validate it on each index separately.

1. **Composite inputs:** EV/EBIT (or EBITDA), operating-cash-flow or FCF yield, annual net payout yield, and quarterly-updated E/P. Add EV/Sales and intangibles-adjusted B/M at low weights.
2. **Z-score each input within GICS industry,** not across the market and not against the stock's own history. Expect the industry-relative gain to be smallest in the largest S&P 500 names.
3. **Combine about 50/50 with gross profitability.** Use a quarterly F-score or accruals only as tie-breakers, mainly in the S&P 400.
4. **Exclude financials and REITs from EV-based inputs,** or score them on B/M and E/P within their sector.
5. **Haircut backtested spreads by about half** (McLean & Pontiff) and test the S&P 500 and S&P 400 separately. Published large-vs-mid evidence comes from NYSE size buckets, not index membership.

## Ranked summary

Ranked by strength of evidence for a long-only large/mid-cap model. "Large" and "mid" come from NYSE size buckets and value-weighted sorts; no study tests S&P 500 and S&P 400 membership directly.

| Rank | Signal | Strength of evidence | Works in large caps? | Works in mid caps? | Data needed |
| --- | --- | --- | --- | --- | --- |
| 1 | Value + gross profitability composite | Strong | Yes, moderately (500-largest test: 0.62%/month, Sharpe 0.74; large-cap profitability spread alone t = 1.88) | Likely (strong in smaller firms) | Revenue, COGS, total assets + valuation inputs |
| 2 | Net payout / shareholder yield (annual) | Strong | Yes (value-weighted evidence) | Likely, not isolated | Dividends, repurchases, issuance, market cap |
| 3 | EV/EBIT(DA) | Strong | Yes; weak 2011–2015 per practitioner update | Likely, not isolated | EBIT, D&A, debt, cash, preferred, minority interest, market cap |
| 4 | Operating-cash-flow / FCF yield | Strong (OCF/P); mixed-to-strong (FCF) | Yes (OCF/P value-weighted; FCF/TEV value-weighted alpha 2.22%) | Likely | Operating cash flow, capex, price/EV |
| 5 | Industry-relative construction (applies to all) | Strong overall | Not significant in the two largest size quintiles (value-weighted) | Yes | Point-in-time GICS/SIC codes |
| 6 | Earnings yield (quarterly-updated) | Mixed (annual) to strong (quarterly) | Yes, modest | Likely | Net income/EPS, announcement dates, price |
| 7 | Intangibles-adjusted B/M | Mixed–strong | Probably (factor-level evidence) | Probably | Book equity, 10+ years of R&D and SG&A, goodwill |
| 8 | EV/Sales (S/P) | Mixed | Weak; fails value-weighted in original sample | Uncertain | Revenue, EV components |
| 9 | Book-to-market (raw) | Mixed (weak in recent decades) | Weak; insignificant in largest quintile | Modest | Book equity, preferred, deferred taxes |
| 10 | Piotroski F-score (as value filter) | Mixed (annual fails value-weighted test; quarterly passes) | Weak | Yes (small/medium firms) | Nine accounting signals, 2 years of statements |
| 11 | Dividend yield alone | Weak/none | No | No | Dividends, price |
| 12 | Valuation vs own history | Weak/none | Unproven | Unproven | 5+ years of point-in-time ratios |

## Caveats

- **No index-level split.** No peer-reviewed study reports S&P 500 and S&P 400 separately. The size evidence comes from NYSE percentile buckets and value-weighted sorts.
- **Little long-only evidence.** The main direct guides are Israel & Moskowitz's long-side share of value profits (about 60% in the abstract; "about half" in the conclusion) and Piotroski's long-leg results.
- **Working-paper figures.** Golubov & Konstantinidi's numbers come from the 2017 working-paper version; the published version may differ slightly.
- **Source bias.** Several key papers come from managers with a commercial interest in value (Research Affiliates, AQR).

## References

All entries were looked up on 2 December 2026. "Verified" means title, first author and year match the linked record.

| Reference | Venue | Verdict | Record |
| --- | --- | --- | --- |
| Arnott, Harvey, Kalesnik & Linnainmaa (2021), Reports of Value's Death May Be Greatly Exaggerated | Financial Analysts Journal 77(1): 44–67 | Verified | [record](https://econpapers.repec.org/RePEc:taf:ufajxx:v:77:y:2021:i:1:p:44-67) |
| Asness & Frazzini (2013), The Devil in HML's Details | Journal of Portfolio Management 39(4) | Verified | [record](https://www.aqr.com/insights/research/journal-article/the-devil-in-hmls-details) |
| Asness, Porter & Stevens (2000), Predicting Stock Returns Using Industry-Relative Firm Characteristics | SSRN working paper 213872 | Verified | [paper](https://www.aqr.com/Insights/Research/Working-Paper/Predicting-Stock-Returns-Using-IndustryRelative-Firm-Characteristics) |
| Baba Yara, Boons & Tamoni (2021), Value Return Predictability across Asset Classes and Commonalities in Risk Premia | Review of Finance 25(2): 449–484 | Verified | [record](https://econpapers.repec.org/RePEc:oup:revfin:v:25:y:2021:i:2:p:449-484.) |
| Barbee, Mukherji & Raines (1996), Do Sales–Price and Debt–Equity Explain Stock Returns Better than Book–Market and Firm Size? | Financial Analysts Journal 52(2): 56–60 | Verified | [record](https://rpc.cfainstitute.org/research/financial-analysts-journal/1996/do-salesprice-and-debtequity-explain-stock-returns-better-than-bookmarket-and-firm-size) |
| Basu (1983), The Relationship between Earnings' Yield, Market Value and Return for NYSE Common Stocks: Further Evidence | Journal of Financial Economics | Verified (cited via HXZ) | [record](https://macsphere.mcmaster.ca/handle/11375/5497) |
| Beccalli, Doninelli & Orsini (2023), Value Premium and Macroeconomic Variables | European Financial Management 29: 1336–1374 | Verified | [paper](https://publicatt.unicatt.it/retrieve/333bbf7d-99da-42c1-bb48-76cdec36df61/Euro%20Fin%20Management%20-%202022%20-%20Beccalli%20-%20Value%20premium%20and%20macroeconomic%20variables.pdf) |
| Boudoukh, Michaely, Richardson & Roberts (2007), On the Importance of Measuring Payout Yield | Journal of Finance 62(2): 877–915 | Verified | [record](https://econpapers.repec.org/RePEc:bla:jfinan:v:62:y:2007:i:2:p:877-915) |
| Desai, Rajgopal & Venkatachalam (2004), Value-Glamour and Accruals Mispricing: One Anomaly or Two? | The Accounting Review 79(2): 355–385 | Verified (cited via HXZ) | [record](https://scholars.duke.edu/publication/803862) |
| Easton & Zmijewski (1993), SEC Form 10K/10Q Reports and Annual Reports to Shareholders: Reporting Lags and Squared Market Model Prediction Errors | Journal of Accounting Research 31(1): 113–129 | Verified (cited via HXZ) | [record](https://econpapers.repec.org/RePEc:bla:joares:v:31:y:1993:i:1:p:113-129) |
| Eisfeldt, Kim & Papanikolaou (2022), Intangible Value | Critical Finance Review 11(2): 299–332 | Verified | [record](https://econpapers.repec.org/RePEc:now:jnlcfr:104.00000113) |
| Fama & French (2021), The Value Premium | Review of Asset Pricing Studies 11(1): 105–121 | Verified (abstract-level claims only) | [record](https://papers.ssrn.com/abstract=3525096) |
| Fu, Xu, Zeng & Zheng (2024), Free Cash Flows and Price Momentum | Journal of Accounting, Auditing & Finance 39(3): 726–753 | Verified (abstract-level claims only) | [record](https://research.polyu.edu.hk/en/publications/free-cash-flows-and-price-momentum/) |
| Golubov & Konstantinidi (2019), Where Is the Risk in Value? Evidence from a Market-to-Book Decomposition | Journal of Finance 74(6): 3135–3186 | Verified | [record](https://econpapers.repec.org/RePEc:bla:jfinan:v:74:y:2019:i:6:p:3135-3186) |
| Gray & Vogel (2012), Analyzing Valuation Measures: A Performance Horse Race over the Past 40 Years | Journal of Portfolio Management 39(1): 112–121 | Verified | [paper](https://alphaarchitect.com/wp-content/uploads/2022/11/AAJPMFall12AnalyzingValuationMeasures.pdf) |
| Gray (2016), Update on the valuation metric horse race 2012–2015 | Alpha Architect blog (practitioner) | Verified | [page](https://alphaarchitect.com/update-on-the-valuation-metric-horserace-2012-2015/) |
| Hou, Xue & Zhang (2020), Replicating Anomalies | Review of Financial Studies 33(5): 2019–2133 | Verified | [paper](https://global-q.org/uploads/1/2/2/6/122679606/houxuezhang2020rfs.pdf) |
| Israel & Moskowitz (2013), The Role of Shorting, Firm Size, and Time on Market Anomalies | Journal of Financial Economics 108(2): 275–301 | Verified | [record](https://econpapers.repec.org/RePEc:eee:jfinec:v:108:y:2013:i:2:p:275-301) |
| Israel, Laursen & Richardson (2021), Is (Systematic) Value Investing Dead? | Journal of Portfolio Management 47(2): 38–62 | Verified | [record](https://lbsresearch.london.edu/id/eprint/1791) |
| Jensen, Kelly & Pedersen (2023), Is There a Replication Crisis in Finance? | Journal of Finance 78(5): 2465–2518 | Verified | [record](https://econpapers.repec.org/RePEc:nbr:nberwo:28432) |
| Lakonishok, Shleifer & Vishny (1994), Contrarian Investment, Extrapolation, and Risk | Journal of Finance 49(5): 1541–1578 | Verified (cited via HXZ) | [record](https://econpapers.repec.org/RePEc:bla:jfinan:v:49:y:1994:i:5:p:1541-78) |
| Lev & Srivastava (2022), Explaining the Recent Failure of Value Investing | Critical Finance Review 11(2): 333–360 | Verified | [record](https://econpapers.repec.org/RePEc:now:jnlcfr:104.00000115) |
| Li, Ng & Swaminathan (2026), Is the Value Premium Dead? Forecasting Value–Growth Cycles with the Implied Value Premium | Journal of Financial and Quantitative Analysis 61(5): 2205–2237 | Verified (new) | [paper](https://www.cambridge.org/core/product/435A9DD112FA371FD268C05757B9E1E3/core-reader) |
| Loughran (1997), Book-to-Market across Firm Size, Exchange, and Seasonality: Is There an Effect? | JFQA 32(3): 249–268 | Verified | [record](https://ideas.repec.org/a/cup/jfinqa/v32y1997i03p249-268_00.html) |
| Loughran & Wellman (2011), New Evidence on the Relation between the Enterprise Multiple and Average Stock Returns | JFQA 46(6): 1629–1650 | Verified | [record](https://econpapers.repec.org/RePEc:cup:jfinqa:v:46:y:2012:i:06:p:1629-1650_00) |
| McLean & Pontiff (2016), Does Academic Research Destroy Stock Return Predictability? | Journal of Finance 71(1): 5–32 | Verified | [record](https://academicnewsletter.sufe.edu.cn/info/359722) |
| Novy-Marx (2013), The Other Side of Value: The Gross Profitability Premium | Journal of Financial Economics 108(1): 1–28 | Verified | [record](https://econpapers.repec.org/RePEc:eee:jfinec:v:108:y:2013:i:1:p:1-28) |
| Novy-Marx, The Quality Dimension of Value Investing | Practitioner paper | Verified | [paper](https://www.ivey.uwo.ca/media/3775548/novy-marx.pdf) |
| Park (2022), An Intangible-Adjusted Book-to-Market Ratio Still Predicts Stock Returns | Critical Finance Review 11(2): 265–297 | Verified | [record](https://econpapers.repec.org/RePEc:now:jnlcfr:104.00000100) |
| Piotroski (2000), Value Investing: The Use of Historical Financial Statement Information to Separate Winners from Losers | Journal of Accounting Research 38 (Suppl.): 1–41 | Verified | [paper](https://www.ivey.uwo.ca/media/3775523/value_investing_the_use_of_historical_financial_statement_information.pdf) |
| Pontiff & Woodgate (2008), Share Issuance and Cross-Sectional Returns | Journal of Finance 63(2): 921–945 | Verified | [record](https://econpapers.repec.org/RePEc:bla:jfinan:v:63:y:2008:i:2:p:921-945) |
| Rosenberg, Reid & Lanstein (1985), Persuasive Evidence of Market Inefficiency | Journal of Portfolio Management 11(3): 9–17 | Verified (cited via HXZ) | [record](https://api.crossref.org/works/10.2307/j.ctv1mjqtwg.9) |
| SEC Release 33-9002 (2009), Interactive Data to Improve Financial Reporting | Federal Register 74: 6776 | Verified | [record](https://www.govinfo.gov/link/fr/74/6819) |
| Virgaonkar & Alighanbari (2021), The Theory of (Value) Relativity | MSCI blog, 5 May 2021 | Verified | [page](https://www.msci.com/research-and-insights/blog-post/the-theory-of-value-relativity) |

The original research report's source list also included pages not used for any claim: a Course Hero file, a Nigerian price-to-sales study, a Substack post, Summitward, LedgerTouch, Tryvantage and arXiv 2004.02670. They are not cited here. Its link to Israel & Moskowitz on afphila.com (a non-publisher mirror) was replaced with the journal record.

## Unverified: do not rely on without checking

Each item below appeared in the original report and could not be confirmed from a primary source. None of the conclusions above depends on it.

- **Fama & French (2021) period figures:** value premium over the market 0.42%/month (1963–1991) vs 0.11% (1992–2019); big value 0.36% vs 0.05%. Tried: SSRN abstract page and PDF download (download failed), Chicago Booth Fama-Miller page (links only to SSRN), OUP journal page (paywalled). The same figures appear in two secondary summaries (CXO Advisory, Benefits Canada). The large-cap point now rests on Israel & Moskowitz, Loughran and Israel–Laursen–Richardson.
- **Fama & French (2021) "a puny 0.05 percent" quote:** not found in any opened source. Tried: the sources above.
- **Fu, Xu, Zeng & Zheng (2024):** FCF-enhanced momentum beats plain momentum by about 0.72%/month, using a $5+ US stock sample with size and B/M controls. Tried: SSRN abstract (no numbers), University of Bristol repository (published PDF failed to load; accepted manuscript embargoed), SAGE journal page (failed to load). The FCF verdict now rests on Gray & Vogel's value-weighted alpha and HXZ's OCF/P result.
- **HML annual returns:** +22.2% (2021), +31.7% (2022), −11.1% (2023), −7.0% (2024), plus a −57.8% drawdown from December 2006 to September 2020 and HML 29.6% below its 2006 peak as of July 2026. Source: MoneyScience factor-investing page (secondary, citing the Ken French Data Library). Tried: the French data files, which are zip archives that could not be downloaded or read here. Replaced in the text by Li, Ng & Swaminathan (2026) and Arnott et al. (2021). The claim that value "rebounded strongly in 2021–2022 and lagged again in 2023–2024" also depends on these figures and was removed from the text.
- **Boudoukh et al. (2007) portfolio returns of 1.57%, 1.53% and 1.59%/month** for the cash-flow, Treasury-stock and net payout measures. Tried: the authors' hosted copy of the published paper. Its Table III, as read, gives different highest-decile figures (1.74%, 1.60%, 1.68%, July 1984–December 2003). That reading came through an automated extract and was not checked line by line, so neither set of numbers is used.
- **Israel & Moskowitz "59.4% in the body":** the paper does contain a 59.4% figure, but in its table on global stocks, not US HML. The US figure is about 60% in the abstract and "about half" in the conclusion. Tried: SSRN abstract and the author-hosted full text. The figure is not used for US conclusions.
