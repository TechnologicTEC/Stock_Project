# Do Insider Trades and 13F Institutional Holdings Predict US Stock Returns?

*Literature review for a point-in-time, long-only, monthly-rebalanced scoring model on the S&P 500 and S&P 400. Citation-checked version, 3 December 2026.*

**How this version was checked.** Every reference and every number below was confirmed on a primary page: the journal or publisher, RePEc/EconPapers, SSRN, NBER, arXiv, an author or university page, or sec.gov. Search snippets were not counted. Claims I could not confirm were either narrowed to what the verified sources support, replaced with a verified source making the same point, or moved to the last section, *Unverified: do not rely on without checking*. Nothing in the body below depends on that last section.

---

## TL;DR

Only opportunistic (non-routine) insider purchases have strong peer-reviewed evidence that they predict US returns. That evidence covers 1975–2007. The two post-2006 practitioner tests found do not reproduce it, and there is no peer-reviewed post-2010 test. In an S&P 500/400 long-only model rebalanced monthly, treat insider buying as a modest component weighted toward mid caps. 13F signals have mixed-to-weak evidence and are hurt badly by the 45-day reporting lag.

- **Insiders: purchases predict returns; sales mostly don't.**
  - Purchases earned more than 6% a year over 1976–1996, about 58 bp/month (Jeng, Metrick & Zeckhauser 2003). Half of that arrived within a month of the trade.
  - Opportunistic buys earned 72 bp/month long-only, value-weighted, over 1989–2007. Opportunistic buys minus opportunistic sells earned 82 bp/month (Cohen, Malloy & Pomorski 2012).
  - Size: insider abnormal returns fall sharply with firm size (Seyhun 1986; Lakonishok & Lee 2001). Opportunistic buys still predicted returns in the top half of stocks by market cap (Cohen et al. 2012). Jeng et al. find no significant small/large difference.
- **13F signals are weak for this universe.**
  - Change in breadth (Chen, Hong & Stein 2002) and short-term-institution trading (Yan & Zhang 2009) worked in-sample. Yan & Zhang's effect is stronger in small and growth stocks.
  - Institutional demand predicts returns positively over one quarter but strongly negatively over one year (Edelen, Ince & Kadlec 2016).
  - Hedge funds' public 13F picks show little skill (Griffin & Xu 2009). Their confidential holdings do show skill (Agarwal et al. 2013), but these are disclosed too late to trade on.
- **Decay after publication is large, especially outside microcaps.**
  - Predictor returns fall 58% after publication (McLean & Pontiff 2016).
  - 65% of 452 anomalies fail |t| > 1.96 with NYSE breakpoints and value weights (Hou, Xue & Zhang 2020).
  - Across about 200 published anomalies, the median earns 7 bp/month when restricted to post-2005 non-micro stocks (Chen & Welch 2026, working paper).

## Key findings

1. **Purchases dominate sales.** Purchases carry the predictive information; sales show little or none (Lakonishok & Lee 2001; Jeng et al. 2003).
2. **Routine vs. opportunistic is the most useful refinement.** An insider is routine if they traded in the same calendar month in each of the three prior years. Routine trades are 54.8% of all trades and 64.4% of buys. Opportunistic trades carry the predictive power (Cohen et al. 2012).
3. **The size effect is real, but large-cap evidence is indirect.** Cohen et al.'s "large" half is the top half of all CRSP stocks. That cut-off is far below S&P 500 size.
4. **Role-based weights are not robust.** CFOs beat CEOs before SOX. The CFO edge disappears after SOX. CEOs' opportunistic buys beat CFOs' over 2004–2012.
5. **Cluster buying adds information.** Clustered purchases are followed by abnormal returns above 2% in the next month (Alldredge & Blank 2019). Purchases with both executives and directors buying predict best (Kang, Kim & Wang 2018).
6. **Institutional ownership is not a reliable long-only alpha source in large caps.** See the 13F points in the TL;DR.
7. **Reporting lags hurt 13F far more than Form 4.** Form 4 is due within two business days of the trade. A 13F is due 45 days after quarter-end, so holdings are 45–135 days old when used.

---

## A. Insider trading (SEC Forms 3/4/5)

Opportunistic open-market purchases are the strongest signal. Every other insider refinement is weaker or contested.

**[Seyhun (1986)](https://www.sciencedirect.com/science/article/abs/pii/0304405X86900607), "Insiders' Profits, Costs of Trading, and Market Efficiency," *Journal of Financial Economics* 16(2):189–212.**
- Sample: about 60,000 open-market insider trades in 769 firms, 1975–1981.
- Size: insiders' 50-day abnormal return falls from 4.5% for firms under $25 million to 0.9% for firms over $1 billion.
- Outsiders who copy insiders earn non-positive abnormal returns after bid-ask spread and commissions, even with selective rules.
- Seyhun's later book, [*Investment Intelligence from Insider Trading*](https://econpapers.repec.org/RePEc:mtp:titles:0262692341) (MIT Press, 1998), covers the same data over a longer period.

**[Lakonishok & Lee (2001)](https://ideas.repec.org/a/oup/rfinst/v14y2001i1p79-111.html), "Are Insider Trades Informative?", *Review of Financial Studies* 14(1):79–111.**
- Sample: all NYSE, AMEX and Nasdaq firms, 1975–1995.
- Little price movement occurs when insiders trade or report. Insiders are contrarians in aggregate.
- Cross-sectional predictability is driven by smaller firms.
- The information comes from purchases; sales have no predictive ability.

**[Jeng, Metrick & Zeckhauser (2003)](https://ideas.repec.org/a/tpr/restat/v85y2003i2p453-471.html), "Estimating the Returns to Insider Trading," *Review of Economics and Statistics* 85(2):453–471.**
- Sample: Form 4 filings from January 1975 to May 1996. The performance analysis runs from 1976.
- Signal: a calendar-time portfolio of stocks bought (or sold) by insiders.
- Purchases earn more than 6% a year in abnormal returns; sales earn nothing significant.
- The [published version](https://scholar.harvard.edu/sites/scholar.harvard.edu/files/rzeckhauser/files/insider_trading.pdf) gives 58 bp/month on average, 52–68 bp across models.
- About a quarter of the abnormal return accrues in the first 5 days and half in the first month.
- Purchases in small firms do not earn significantly more than in large firms. Top executives do not beat other insiders.

**[Cohen, Malloy & Pomorski (2012)](https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1540-6261.2012.01740.x), "Decoding Inside Information," *Journal of Finance* 67(3):1009–1043 ([NBER WP 16454](https://www.nber.org/system/files/working_papers/w16454/w16454.pdf)).**
- Data: Thomson Reuters insider filings, January 1986 to December 2007. Portfolio tests use 1989–2007.
- Signal: an insider who traded in the same calendar month in each of the three prior years is routine; all others are opportunistic. The label is set each January from past trades only.
- Monthly five-factor alphas:

| Portfolio | Value-weighted | Equal-weighted |
| --- | --- | --- |
| Opportunistic buys (long-only) | 0.72% (t = 2.27) | 1.58% (t = 7.03) |
| Routine buys (long-only) | 0.09% (t = 0.34) | 0.87% (t = 5.00) |
| Opportunistic buys minus sells | 0.82% (t = 2.15) | 1.80% (t = 6.07) |

- Size split (Table IX, return regressions, stocks split at the median market cap):
  - Top half: opportunistic buys +0.55%/month (t = 2.31); routine buys +0.08% (not significant).
  - Bottom half: opportunistic buys +0.80%/month (t = 2.78).
- The most informed opportunistic traders are local, non-executive insiders at geographically concentrated, poorly governed firms.
- Opportunistic traders are more likely to face SEC enforcement.
- **Post-2006 evidence (practitioner studies, not peer-reviewed):**
  - A [free-data replication](https://insider-trading-study.vercel.app/) on Form 4 filings from 2006 to March 2026 reproduces the split (58.7% routine vs. the paper's 55%). It finds no return edge for opportunistic trades.
  - An [Equibles study](https://equibles.com/research/what-happens-after-an-insider-buys-evidence-from-47-458-open-market-purchases) covers purchases from January 2020 to August 2025; the routine/opportunistic labels apply from 2023. One-year returns were 9.55% for routine buyers and 4.35% for opportunistic buyers. Neither placebo-adjusted difference is significant. Across all 47,458 purchases, the stocks lagged the S&P 500 by 12.95 points over a year.

**[Brochet (2010)](https://econbiz.de/Record/information-content-of-insider-trades-before-and-after-the-sarbanes-oxley-act-brochet-fran%C3%A7ois/10003970628), "Information Content of Insider Trades before and after the Sarbanes-Oxley Act," *The Accounting Review* 85(2):419–446.**
- SOX §403 brought in two-business-day Form 4 reporting.
- Abnormal returns and volumes around purchase filings are significantly larger after SOX.
- With controls for pre-planned trades and other factors, returns around sale filings are also more negative after SOX ([author summary](https://corpgov.law.harvard.edu/2009/10/30/sox-and-insider-trades/)).

**Cluster buying.**
- [Alldredge & Blank (2019)](https://ideas.repec.org/a/bla/jfnres/v42y2019i2p331-360.html), "Do Insiders Cluster Trades with Colleagues?", *Journal of Financial Research* 42(2):331–360.
  - Insiders cluster trades around colleagues' trades, more so when information asymmetry is high.
  - Clustered purchases are followed by abnormal returns above 2% the next month.
- [Kang, Kim & Wang, "Cluster Trading of Corporate Insiders"](https://journal.tinkoff.ru/media/insider-pdf-002.pdf) (working paper, November 2018; no journal version found).
  - Sample: US insiders, 1986–2016; 457,539 purchases and 1,001,188 sales. Over 40% of insider trades are clustered.
  - 21-day buy-and-hold abnormal return: 3.80% for clustered purchases vs. 1.95% for isolated ones. Over 90 days: 6.41% vs. 3.95%.
  - In a stock-month panel, months after cluster purchases return about 0.65% more.
  - Clusters with both executives and directors predict best.

**CEO, CFO and other insiders.**
- [Wang, Shin & Francis (2012)](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/abs/are-cfos-trades-more-informative-than-ceos-trades/B7DD71285F1326E694CC860193C87710), *JFQA* 47(4):743–762.
  - Over 1992–2002, CFO purchases earned a 12-month excess return 5% higher than CEO purchases.
  - The edge persists after disclosure and is linked to better earnings surprises.
- [Knewtson & Nofsinger (2014)](https://www.emeraldinsight.com/doi/abs/10.1108/MF-02-2013-0035), "Why Are CFO Insider Trades More Informative?", *Managerial Finance* 40(2):157–175. CFO superiority in purchases disappears after SOX.
- [Chowdhury, Mollah & Zaman (EFMA 2015)](https://efmaefm.org/0EFMAMEETINGS/EFMA%20ANNUAL%20MEETINGS/2015-Amsterdam/papers/EFMA2015_0367_fullpaper.pdf), "Are CEOs more Informative than CFOs?"
  - Sample: 88,868 CEO and CFO trades at 2,271 firms, 2004–2012.
  - CEOs' opportunistic buys earn higher abnormal returns than CFOs'.
- **Conclusion:** use "officer or director, opportunistic, open-market purchase." Drop any CFO bonus.

**Rule 10b5-1 plans.**
- Adopted 14 December 2022 ([SEC press release 2022-222](https://www.sec.gov/news/press-release/2022-222); [fact sheet, Release 33-11138](https://sec.gov/files/33-11138-fact-sheet.pdf)).
- Cooling-off for directors and officers: the later of 90 days, or two business days after the quarter's results are disclosed, capped at 120 days. Other persons (not issuers): 30 days.
- Overlapping plans are barred. Single-trade plans are limited to one in any 12 months.
- A Form 4/5 checkbox flags 10b5-1 trades for reports filed on or after 1 April 2023. All bona fide gifts must be reported on Form 4.
- The SEC's [insider data sets](https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets) added the checkbox as the AFF10B5ONE field in July 2025, back-filled to 2023.
- Plan trades were not uninformed before the reform. [Jagolinzer (2009)](https://ideas.repec.org/a/inm/ormnsc/v55y2009i2p224-239.html), *Management Science* 55(2):224–239, finds plan sales systematically follow good and precede bad firm performance. They earn larger abnormal returns than non-participants' trades.

---

## B. Institutional holdings (SEC Form 13F)

No 13F signal has robust, tradable, large-cap evidence. The best candidates work mostly in small stocks and at short horizons.

**[Gompers & Metrick (2001)](https://ideas.repec.org/a/oup/qjecon/v116y2001i1p229-259..html), "Institutional Investors and Equity Prices," *Quarterly Journal of Economics* 116(1):229–259.**
- Large 13F institutions held 26.8% of the US equity market in March 1980 and 51.5% in December 1996 ([NBER Digest](https://www.nber.org/digest/feb99/institutional-investors-drive-large-cap-prices)).
- That shift alone could explain a nearly 50% rise in large-company stock prices relative to small.
- This is a demand and price-pressure paper, not a stock-selection signal.
- [Blume & Keim (2014 working paper)](https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2014/04/03.14.Keim_.pdf) find the opposite of a large-stock tilt:
  - Institutions, especially hedge funds, cut holdings of larger stocks and added smaller stocks over 1980–2010.
  - Since 1990, institutions have underweighted the stocks making up the largest 40% of market value.

**[Yan & Zhang (2009)](https://ideas.repec.org/a/oup/rfinst/v22y2009i2p893-924.html), "Institutional Investors and Equity Returns: Are Short-Term Institutions Better Informed?", *Review of Financial Studies* 22(2):893–924.**
- Short-term (high-turnover) institutions drive the Gompers–Metrick link between ownership and returns.
- Their trading forecasts returns and earnings surprises, and the effect does not reverse.
- The effect is stronger for small and growth stocks. Long-term institutions' trading predicts nothing.

**[Chen, Hong & Stein (2002)](http://www.columbia.edu/~hh2679/breadth-jfe.pdf), "Breadth of Ownership and Stock Returns," *Journal of Financial Economics* 66(2–3):171–205.**
- Data: CDA/Spectrum mutual-fund holdings, 1979–1998.
- Signal: ΔBreadth, the quarterly change in the share of funds (present in both quarters) holding the stock. Stocks are sorted into deciles across the whole sample.
- The lowest decile underperforms the highest by 3.82% over 6 months and 6.38% over 12 months.
- After size, book-to-market and momentum adjustment: 2.92% over 6 months and 4.95% over 12 months.
- An [AI-generated replication](https://dmurav.com/replications/releases/v2026-09-06/reports/paper-4887d9464557.pdf) (August 2026) is indicative only:
  - Raw spread 5.24% (t = 3.97); adjusted 1.99% (t = 1.94).
  - A 1999–2003 out-of-sample test shows −7.48% (t = −0.81).
- Related: [Lehavy & Sloan (2008)](https://dx.doi.org/10.1007/s11142-007-9063-y), *Review of Accounting Studies* 13(2–3):327–361. Future returns are negatively related to changes in investor recognition.

**[Edelen, Ince & Kadlec (2016)](https://ideas.repec.org/a/eee/jfinec/v119y2016i3p472-488.html), "Institutional Investors and Stock Return Anomalies," *Journal of Financial Economics* 119(3):472–488.**
- Institutions buy the short leg (overvalued stocks) of anomalies, and those stocks then do particularly badly.
- The relation between institutional demand and returns is positive at a quarterly horizon but strongly negative at one year.
- The [2014 SSRN draft](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2359744) uses twelve anomalies. There, abnormal returns are concentrated almost entirely in stocks where institutional demand is on the wrong side.
- Related: [Cao, Liang, Yao & Zhang (2020 working paper)](https://finance.business.uconn.edu/wp-content/uploads/sites/723/2020/03/liqexp_202002.pdf).
  - Institutions trade in the right direction on short-horizon anomalies and the wrong direction on long-horizon ones.
  - The authors attribute this mainly to liquidity preference. Averaged across all anomaly categories, net institutional trading is not significantly wrong.

**Herding, persistence and reversal.**
- [Nofsinger & Sias (1999)](https://ideas.repec.org/a/bla/jfinan/v54y1999i6p2263-2295.html), *Journal of Finance* 54(6):2263–2295.
  - Changes in institutional ownership move strongly with same-period returns.
  - There is no reversal the next year: stocks institutions buy beat those they sell.
- [Sias, Starks & Titman (2006)](https://www.jstor.org/stable/10.1086/508002), *Journal of Business* 79(6):2869–2910. Institutional trading has both temporary and permanent (information) price effects.
- [Dasgupta, Prat & Verardo (2011)](https://econpapers.repec.org/RePEc:bla:jfinan:v:66:y:2011:i:2:p:635-653), *Journal of Finance* 66(2):635–653.
  - Persistent buying or selling over several quarters predicts long-term reversal: persistently sold stocks beat persistently bought ones.
  - The effect is concentrated in smaller stocks.

**Hedge-fund holdings.**
- [Griffin & Xu (2009)](https://doi.org/10.1093/rfs/hhp026), "How Smart Are the Smart Guys?", *Review of Financial Studies* 22(7).
  - Hedge funds beat mutual funds at stock picking by only 1.32% a year, value-weighted. The gap is insignificant equal-weighted.
  - There is no sector or style timing, and only weak evidence that funds differ in skill.
- [Agarwal, Jiang, Tang & Yang (2013)](https://ideas.repec.org/a/bla/jfinan/v68y2013i2p739-783.html), *Journal of Finance* 68(2):739–783 ([working-paper text](https://business.columbia.edu/sites/default/files-efs/pubfiles/6037/Hedge_fund_skill.pdf)).
  - Confidential holdings beat the same funds' original holdings over 2–12 month horizons. The four-factor gap is 5.17% a year at 12 months.
  - Using Griffin & Xu's method, confidential holdings beat original holdings by 5.0% a year value-weighted and 3.5% equal-weighted (DGTW-adjusted).
  - These positions are public only once the amendment is filed, so the alpha cannot be traded in real time.
- [Amir-Ghassemi, Papanicolaou & Perlow](https://par.nsf.gov/servlets/purl/10424653), "Aggregate Alpha in the Hedge Fund Industry: A Further Look at Best Ideas," *Journal of Portfolio Management* (DOI [10.3905/jpm.2021.1.313](https://doi.org/10.3905/jpm.2021.1.313)).
  - Sample: about 1,500 hedge funds' 13F holdings, June 1999 to December 2018.
  - Gross alpha was 17–30 bp/month before the financial crisis and 5–9 bp/month afterwards. The post-crisis gross alpha was statistically insignificant.
- [Angelini, Iqbal & Jivraj, "Systematic 13F Hedge Fund Alpha"](http://wp.lancs.ac.uk/fofi2020/files/2020/04/FoFI-2020-090-Farouk-Jivraj.pdf) (Barclays/Novus; FoFI 2020).
  - Sample: May 2004 to June 2019, rebalanced 47 days after quarter-end.
  - Tracking fundamental equity hedge funds gives a six-factor alpha of 0.32%/month. Tracking the rest of the hedge-fund universe gives −0.003% (not significant).

**Crowding.** The evidence is mixed, and studies define crowding differently.
- [Sias, Turtle & Zykaj (2016)](https://experts.arizona.edu/en/publications/hedge-fund-crowds-and-mispricing), *Management Science* 62(3):764–784.
  - Hedge-fund equity portfolios are "remarkably independent."
  - Common hedge-fund demand predicts higher later returns, with no reversal even in stress periods.
- [Brown, Howard & Lundblad (2022)](https://academic.oup.com/rfs/article-abstract/35/7/3231/6371884), "Crowded Trades and Tail Risk," *Review of Financial Studies* 35(7):3231–3271.
  - The return gap between high- and low-crowdedness portfolios is sizable and distinct from standard factors.
  - Funds more exposed to crowdedness suffer larger drawdowns when the hedge-fund industry is under stress.
- [Zhong, Ding & Tay (2017)](https://doi.org/10.3905/jpm.2017.43.4.087), "The Impact on Stock Returns of Crowding by Mutual Funds," *Journal of Portfolio Management* 43(4).
  - Their measure combines correlated mutual-fund trading with illiquidity, 1981–2012.
  - Least-crowded minus most-crowded stocks earned up to 14.53% a year in abnormal returns.
  - Most of it came from the least-crowded stocks, which look like stocks mutual funds neglect.
- [Chincarini, Lazo-Paz & Moneta, "Following the Crowd"](https://www.efmaefm.org/0efmameetings/efma%20annual%20meetings/2022-rome/papers/efma%202022_stage-3032_question-full%20paper_id-176.pdf) (EFMA/AEA 2022).
  - Over the full sample, going long the stocks with the most institutional ownership (or the most institutions) and short those with the least earns no abnormal return.
  - Anomaly alphas are concentrated in crowded long-leg stocks, survive publication, and are stronger among transient institutions.
- **Conclusion:** for a long-only S&P 500/400 book, use crowding mainly as a tail-risk overlay. The return evidence points in different directions depending on the definition and comes largely from neglected or illiquid stocks.

**Best ideas and cloning.**
- [Cohen, Polk & Silli, "Best Ideas"](https://eprints.lse.ac.uk/24471) (LSE FMG Discussion Paper 624, 2008; [2010 draft](https://www.lse.ac.uk/Events/Events-Assets/PDF/2017/2017-LT01/20110224-Christopher-Polk-Best-Ideas.pdf)). Managers' highest-conviction stocks beat the market by about 1–2.5% per quarter.
- [Antón, Cohen & Polk, "Best Ideas"](https://www.hbs.edu/ris/Publication%20Files/21-004_f616ddeb-db44-495b-915a-0b5191d9ccf3.pdf) (HBS Working Paper 21-004, June 2020).
  - Sample: US equity mutual funds, 1983–2018, top 25% most active. Hedge-fund results are similar.
  - Best ideas beat the market by 2.8–4.5% a year. The six-factor alpha is 37 bp/month (t = 3.34).
  - Best ideas work best in illiquid, growth and momentum stocks.
  - They are measured at the true holding date, not the public disclosure date. No journal version was found.
- [Frank, Poterba, Shackelford & Shoven (2004)](https://econpapers.repec.org/RePEc:ucp:jlawec:y:2004:v:47:i:2:p:515-41), "Copycat Funds," *Journal of Law and Economics* 47(2):515–541. After expenses, copycats of high-expense 1990s funds earned statistically indistinguishable, possibly higher, returns.
- [Verbeek & Wang (2013)](https://repub.eur.nl/pub/41023), *Journal of Banking & Finance* 37(9):3454–3471.
  - After costs, copycats match their target funds.
  - Their relative success rose after quarterly disclosure became mandatory in 2004.

---

## Where studies disagree

| Question | One side | Other side |
| --- | --- | --- |
| Are insider returns a small-firm effect? | Yes: Seyhun (1986); Lakonishok & Lee (2001) | No significant difference: Jeng et al. (2003). Opportunistic buys work in the top half by market cap: Cohen et al. (2012) |
| Which insider matters? | CFO over CEO, 1992–2002: Wang, Shin & Francis (2012) | CFO edge gone post-SOX: Knewtson & Nofsinger (2014). CEO over CFO, 2004–2012: Chowdhury et al. (2015). No rank effect: Jeng et al. (2003) |
| Do institutions trade on information? | Yes at short horizons: Nofsinger & Sias (1999); Yan & Zhang (2009); Chen, Hong & Stein (2002) | Negative at one year: Edelen et al. (2016). Reversal after persistent trading: Dasgupta et al. (2011). Little skill in public hedge-fund picks: Griffin & Xu (2009) |
| Do crowded stocks underperform? | Yes, least-crowded beat most-crowded: Zhong et al. (2017). Crowdedness explains tail risk: Brown et al. (2022) | No reversal after common hedge-fund demand: Sias et al. (2016). Anomaly alphas concentrated in crowded long-leg stocks: Chincarini et al. (2022) |
| Do opportunistic insider buys still work after 2006? | No peer-reviewed evidence either way | Two practitioner studies find no edge (2006–2026; 2023–2025) |
| Is Thomson 13F (S34) data reliable? | WRDS published fixes in summer 2018 | Stale and dropped institutions from 2013 (Ben-David et al.). Discrepancies for S&P 500 firms after the 2018 update (Backus, Conlon & Sinkinson) |

## Post-publication decay and behaviour since 2010

Expect a few basis points per month of long-short spread from any one of these signals in S&P 500/400 stocks after 2010, and less from a long-only tilt.

- [McLean & Pontiff (2016)](https://econpapers.repec.org/RePEc:bla:jfinan:v:71:y:2016:i:1:p:5-32), *Journal of Finance* 71(1):5–32.
  - Across 97 predictors, returns are 26% lower out of sample and 58% lower after publication.
  - Decay is larger for predictors with higher in-sample returns. Returns are higher in high-idiosyncratic-risk, illiquid stocks.
- [Hou, Xue & Zhang (2020)](https://ideas.repec.org/a/oup/rfinst/v33y2020i5p2019-2133..html), *Review of Financial Studies* 33(5):2019–2133.
  - With NYSE breakpoints and value weights, 65% of 452 anomalies fail |t| > 1.96, including 96% of trading-frictions anomalies. The failure rate is 82% at the 2.78 hurdle.
  - Microcaps are about 3% of market cap (3.28% in Table 2) but about 60–61% of stocks ([NBER WP 23394](https://www.nber.org/system/files/working_papers/w23394/w23394.pdf)).
- [Chen & Zimmermann (2022)](https://nowpublishers.com/article/Details/CFR-0112), *Critical Finance Review* 11(2):207–264.
  - For the 161 predictors clearly significant in the original papers, 98% of reproductions find t > 1.96 ([FEDS version](https://www.federalreserve.gov/econres/feds/files/2021-037pap.pdf)).
  - Returns decay after publication but stay positive, before trading costs.
  - Signal-level data are free at openassetpricing.com.
- [Jensen, Kelly & Pedersen (2023)](https://research-api.cbs.dk/ws/portalfiles/portal/95651880/theis_ingerslev_jensen_et_al_is_there_a_replication_crisis_in_finance_publishersversion.pdf), *Journal of Finance* 78(5):2465–2518.
  - Baseline US replication rate: 55.6% (OLS on raw returns). 61.3% after excluding factors insignificant in the original studies. 82.4% with their Bayesian method.
  - Factors cluster into 13 themes and work out of sample across 93 countries.
- [Chen & Welch, "What Useful Alphas?"](https://arxiv.org/abs/2607.06502) (arXiv 2607.06502; draft 24 August 2026; not peer-reviewed).
  - The median of about 200 Chen–Zimmermann anomalies earned 48 bp/month through 2005, all stocks.
  - Post-2005 only: 19 bp. Non-micro only (top 3,000 stocks within the top 90% of market cap): 26 bp. Both: 7 bp.
  - A tighter top-1,000-stocks, top-80%-of-cap universe also gives about 7 bp after 2005.
  - Modest allowances for luck or trading costs would remove even these 7 bp.
- **Hedge-fund 13F alpha:** gross alpha fell from 17–30 bp/month before the crisis to 5–9 bp/month after (Amir-Ghassemi et al.).
- **Insider signals since 2010:** no peer-reviewed test found. Both practitioner tests are negative (section A).

## Reporting lags and tradability

Form 4 information is nearly current. 13F information is 45–135 days old, and the best-performing 13F positions arrive later still.

- **Form 4:**
  - Electronic filing on EDGAR has been mandatory since 30 June 2003 ([SEC Release 33-8230](https://www.sec.gov/files/rules/final/33-8230.htm)). The two-business-day deadline came with SOX §403 (Brochet 2010).
  - Since SOX, more of the price reaction occurs at the filing date (Brochet 2010).
  - Half of insider abnormal returns accrue within a month of the trade (Jeng et al. 2003). A month-end rebalance captures only the slower remainder.
  - Score on the filing date and let the signal decay over 3–6 months.
- **Form 13F:**
  - "Each filing is due within 45 days after the end of the calendar quarter" for managers with $100 million or more in 13(f) securities ([SEC Form 13F FAQ](https://www.sec.gov/rules-regulations/staff-guidance/division-investment-management-frequently-asked-questions/frequently-asked-questions-about-form-13f)).
  - Holdings are 45 days old at the deadline and up to about 135 days old before the next filing.
  - Managers use the 45-day window strategically: index-like institutions delay after large outflows, and hedge funds delay around votes ([Christoffersen, Danesh & Musto, working paper](https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2014/04/13-15.musto_.pdf)).
  - 13F filings show only long equity positions.
  - Confidential positions appear only in later 13F-HR/A amendments (Agarwal et al. 2013).
- **Look-ahead trap:** using the period-of-report date instead of the filing date for 13F, or the trade date instead of the filing date for Form 4, inflates backtests. Both SEC data sets carry FILING_DATE alongside PERIODOFREPORT (13F) or TRANS_DATE (Form 4).

## Data: point-in-time construction, free vs. paid

All core inputs are free from the SEC. Paid Thomson/LSEG files add pre-2006 insider data and pre-2013 13F history, but the 13F file has documented gaps.

| Data | Free source | Coverage | Point-in-time notes |
| --- | --- | --- | --- |
| Insider trades (Forms 3/4/5) | [SEC Insider Transactions Data Sets](https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets) | January 2006 onward, quarterly | Key on FILING_DATE. Keep 4/A amendments as new information from their own filing date. Use transaction code P for buys. AFF10B5ONE flags 10b5-1 trades (2023 onward). |
| Insider trades, mid-2003 to 2005 | EDGAR Form 4 XML filings | Electronic filing mandatory from 30 June 2003 | Must be parsed from EDGAR. Earlier history needs a paid source (Thomson/LSEG insider filings via WRDS). |
| 13F holdings | [SEC Form 13F Data Sets](https://www.sec.gov/dera/data/form-13f) | XML filings from 2013 Q2 | Use FILING_DATE, not PERIODOFREPORT. Treat 13F-HR/A amendments as new filings. Map CUSIPs historically. |
| 13F before 2013 | EDGAR text filings, or Thomson S34 via WRDS (paid) | S34 from 1980 | See S34 problems below |
| Hedge-fund manager list | Form ADV screens, or commercial hedge-fund databases | Varies | Judgement-heavy; partly paid |

- **Thomson S34 problems:**
  - Stale reports for some top institutions in sporadic quarters before June 2013, for example BlackRock in March 2010. Stale reports and dropped institutions rise from 2013.
  - In 2015 the data under-reported 13F institutional ownership by about 10% (Ben-David, Franzoni, Moussawi & Sedunov, [NBER WP 22247](https://www.nber.org/system/files/working_papers/w22247/w22247.pdf), published in *Management Science* 67(11):6629–6659, 2021).
  - As of May 2020, S34 was still missing some entities, such as BlackRock, for 2018 ([WRDS](https://wrds-www.wharton.upenn.edu/documents/1414/WRDS_Ownership_Data.pdf)).
  - Discrepancies for S&P 500 constituents remain even after the updated dataset posted in summer 2018 ([Backus, Conlon & Sinkinson](https://faculty.som.yale.edu/michaelsinkinson/common-ownership-data/)).
  - Build from EDGAR after June 2013, or cross-check S34 against it.
- The routine/opportunistic flag needs three years of each insider's history before the scoring date. With the free SEC data sets alone, a clean flag starts in about 2009.

## Recommendations for the model

1. **Build one insider component.**
   - Use opportunistic open-market purchases (code P) by officers and directors, scored on filing date.
   - Exclude 10b5-1-flagged trades from April 2023.
   - Add a cluster bonus that favours clusters including both executives and directors.
   - Weight it more in the S&P 400 than the S&P 500. Use no CFO bonus.
2. **Size the weight from the long-only figure, not the 82 bp headline.** The long-only value-weighted opportunistic-buy alpha was 72 bp/month over 1989–2007. Post-2006 practitioner evidence is negative.
3. **Use insider sales only as a weak veto flag.**
4. **Don't use institutional ownership level or one-year change as alpha in large caps.**
   - If you test a 13F signal, test quarterly ΔBreadth (count of 13F holders, lagged to filing date) in mid caps.
   - Use a one-quarter horizon, where Edelen et al. find a positive relation.
5. **Use crowding as a tail-risk overlay.** One example is a cap on names with extreme hedge-fund concentration relative to trading volume.
6. **Skip hedge-fund cloning and sell-side "VIP basket" signals.** Results depend on which managers are selected, and gross alpha has decayed since 2009.
7. **Validate from 2010 onward, by index.** Report S&P 500 and S&P 400 results separately, value-weighted. As a working rule of thumb (my judgement, not a sourced figure), treat a large-cap information coefficient above about 0.02–0.03 for these signals with suspicion.

## Ranked summary

| Rank | Signal | Strength of evidence | Works in large caps? | Works in mid caps? | Data needed |
| --- | --- | --- | --- | --- | --- |
| 1 | Opportunistic insider purchases (Cohen, Malloy & Pomorski) | Strong 1986–2007; two negative post-2006 practitioner tests; no peer-reviewed update | Some evidence (top half by market cap, 1989–2007); untested on the S&P 500; likely weak now | Plausible, moderate | Form 4 (free SEC data sets from 2006; EDGAR XML from mid-2003); 3+ years of insider history; filing dates |
| 2 | All insider net purchases (code P) | Strong historically (Seyhun; Lakonishok & Lee; Jeng et al.), size-concentrated | Weak | Moderate | Form 4 (free) |
| 3 | Cluster insider buying | Mixed: one peer-reviewed paper plus one working paper | Unknown: no size split | Plausible | Form 4 (free), daily filing dates |
| 4 | ΔBreadth (Chen, Hong & Stein) | Mixed to weak: strong in-sample; weak in an AI replication; negative 1999–2003 | Weak / unknown | Uncertain | 13F holder counts (free from 2013 Q2; S34 before), filing dates |
| 5 | Short-term-institution trading (Yan & Zhang) | Mixed: strongest in small and growth stocks | Weak | Weak to moderate | 13F with turnover classification |
| 6 | Mutual-fund "best ideas" | Mixed: working papers only; strongest in illiquid stocks; measured at true holding date, not disclosure date | Weak | Uncertain | Fund holdings (N-PORT/N-Q) plus benchmark weights |
| 7 | CFO (vs. CEO/other) purchases | Weak: pre-SOX only; gone or reversed after | No | No | Form 4 officer titles (need cleaning) |
| 8 | Institutional ownership level or one-year change | Weak: wrong side of anomalies at one year | No (as alpha) | No (as alpha) | 13F (free) |
| 9 | Hedge-fund holdings / consensus longs | Weak: little skill in public holdings; post-2009 gross alpha insignificant | No | Weak | 13F plus hedge-fund manager list (partly paid) |
| 10 | Crowding as a return predictor | Mixed: sign depends on the definition; strongest in neglected or illiquid stocks | No (risk flag only) | Uncertain (risk flag) | 13F plus manager classification; trading volume |
| 11 | 13F cloning / copycat portfolios | Weak: matches targets; depends on which managers are picked | No | No | 13F (free) |
| 12 | Insider sales (all) | Weak / none | No | No (veto only) | Form 4 (free) |
| 13 | Confidential 13F holdings | Strong in-sample, not tradable in real time | Not implementable | Not implementable | 13F-HR/A amendments (free; arrive late) |

No study checked here reports separate S&P 500 and S&P 400 results for any signal. The large-cap and mid-cap columns are inferences from size splits, value-weighted results and non-micro samples.

---

## Unverified: do not rely on without checking

Each item below appeared in an earlier version of this report. I could not confirm it on a primary page after a second attempt. None of the conclusions above depends on it.

1. **Alldredge & Blank (2019): purchases within two days of another insider purchase earn about 2.1% next month, 0.9 pp more than solitary purchases (sample 1986–2014).** Tried the Wiley article page and the SSRN abstract; neither shows these figures. They appear only in practitioner summaries (Interactive Brokers, 2iQ). The body uses only the verified "above 2%" figure.
2. **Wang, Shin & Francis (2012): CFO 12.14% vs CEO 1.77% 12-month returns.** Tried the Cambridge abstract page; the figures are not in the abstract, and the full text is paywalled. Only a blog repeats them.
3. **"Kallunki et al." on cluster trading.** Searched. Found Kallunki, Nilsson & Hellström (2009, *Journal of Accounting and Economics*) and Kallunki et al. (2018, *JFE*), both on Swedish insiders' motives and wealth, not clustering. I could not identify what the original report meant.
4. **Aalto University thesis said to confirm Cohen, Malloy & Pomorski.** The Aalto repository link failed on two attempts. Level, author and sample are unknown.
5. **Edelen, Ince & Kadlec (2016): the published version uses seven anomalies (vs. twelve in the 2014 draft).** The published abstract (RePEc; SSRN 2506683) gives no count; the full text is paywalled.
6. **Amir-Ghassemi, Papanicolaou & Perlow: *JPM* volume 48(3), pages 220–239.** The JPM site refused access. Only the DOI and online date (9 December 2021) were confirmed.
7. **A "2023 AFA paper" saying Thomson 13F data "does not have quality issues."** Searched; not found.
8. **Goldman Sachs Hedge Fund VIP basket performance.** Claimed: beat the S&P 500 in 59% of quarters since 2001, averaging 43 bp per quarter; its worst month relative to the index in July 2026. The only page found (Evidence Investor) relays Goldman's own data via press reports. No primary or peer-reviewed source was found.
9. **Before SOX, Form 4 was due by the 10th of the month after the trade.** Not stated in Brochet's abstract or in SEC Release 33-8230 as read. The body says only that SOX introduced the two-business-day deadline.
10. **Chen, Hong & Stein sorted stocks within NYSE size quintiles.** The paper's own text describes deciles across the whole sample, so this was dropped.
11. **Cohen, Polk & Silli (2010 draft): best ideas still earn significant returns using holdings as of their public disclosure date, and most alpha comes from the least popular best ideas.** The 2010 PDF was not reopened. The verified 2020 version measures best ideas at the true holding date and finds them strongest in illiquid, growth and momentum stocks.
12. **Most 13F filers file close to the 45-day deadline.** No source opened gives a filing-date distribution. The body cites only the verified finding that managers delay strategically (Christoffersen, Danesh & Musto).

---

## Sources opened for this version

Each source is linked where it is first used in the text. Additional pages opened: [Interactive Brokers summary of cluster-trading research](https://www.interactivebrokers.com/campus/traders-insight/securities/stocks/what-corporate-insider-buying-can-tell-investors-evidence-from-academic-research/) (secondary; used only to document item 1 above), [Evidence Investor on the Goldman Sachs VIP basket](https://www.evidenceinvestor.com/post/hedge-fund-crowding-vip-basket) (secondary; item 8), and [Kallunki et al. (2018), JFE](https://doi.org/10.1016/j.jfineco.2018.06.005) (item 3).
