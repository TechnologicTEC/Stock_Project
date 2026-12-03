# Corporate Events and Calendar Effects in US Stocks: Literature Review (citation-checked, final)

*As of 4 December 2026. For an explainable, point-in-time, long-only, monthly-rebalanced scoring model on the S&P 500 (large caps) and S&P 400 (mid caps).*

**Verification status.** I opened every reference's primary record: the journal page, SSRN, NBER, the author's or author's institution's page, or the publisher's PDF. Numbers are stated only where I read them in the paper itself or in an open primary copy. A source counts as verified only if it is on one of those hosts, not on third-party mirrors. Anything I still could not verify is in the final section, **Unverified: do not rely on without checking**, and nothing in the body depends on it.

---

## Bottom line

Only one of the seven signals still holds up as a monthly cross-sectional input for US large and mid caps: **equity issuance, measured as continuous net share issuance**, not as a seasoned-equity-offering (SEO) event flag. **Spin-offs** are a weak, mixed second. The S&P index effect, turn-of-month, pre-holiday, pre-FOMC and January effects have either mostly disappeared since publication or act on the whole market. A monthly long-only stock ranking cannot capture them.

- **Use issuance, not the SEO event.** Long-run abnormal returns after SEOs and buybacks disappear for 2003–2012 events ([Fu & Huang 2016](https://ideas.repec.org/a/inm/ormnsc/v62y2016i4p964-984.html)). Net stock issues still survive value-weighted, NYSE-breakpoint tests over 1967–2016, at −0.64% a month (t = 4.47) ([Hou, Xue & Zhang 2020](https://theinvestmentcapm.com/uploads/1/2/2/6/122679606/houxuezhang2019rfs.pdf), Table 3). They also work in big stocks ([Fama & French 2008](https://econpapers.repec.org/article/blajfinan/v_3a63_3ay_3a2008_3ai_3a4_3ap_3a1653-1678.htm)).
- **Spin-offs are the only event signal whose horizon fits monthly rebalancing.** Over 1965–2000, subsidiaries beat industry- and size-matched firms by 19.4% in the first 12 months, and the gains peak at about 21 months ([McConnell & Ovtchinnikov 2004](https://apps.it.purdue.edu/sites/Home/DirectoryApi/Files/2db5488e-996c-40bf-8204-9206688cd0a0/Download)). The same pattern held over 2001–2012 ([McConnell, Sibley & Xu 2015](https://business.purdue.edu/faculty/mcconnell/publications/The%20Stock%20Price...2013%20jpm.2015.42.1.143.pdf)). But a strategy built on the 1965–1988 evidence failed over 1989–1995 ([McConnell, Ozbilgin & Wahal 2001](https://business.purdue.edu/faculty/mcconnell/publications/spinoffs-ex-ante-2001-vol74.pdf)), returns are skewed, and there are few events. Use it as a low-weight flag.
- **Do not score on the index effect or the four calendar effects.**
  - Index effect: the S&P 500 addition effect fell from 7.4% in the 1990s to below 1% in the 2010s ([Greenwood & Sammon 2025](https://onlinelibrary.wiley.com/doi/10.1111/jofi.13410)). Moving up from the S&P 400 to the S&P 500 now earns a *negative* announcement return ([Vijh & Wang 2022](https://ideas.repec.org/a/bla/finmgt/v51y2022i4p1127-1164.html)).
  - Pre-FOMC drift: fell to 0.09% at press-conference meetings in 2016–2019 ([Kurov, Wolfe & Gilbert 2021](https://www.skidmore.edu/economics/documents/KurovWolfeGilbert-TheDisappearingPre-FOMC-Announce-Drift-200914.pdf)).
  - Turn-of-month: disappeared after 2001 ([Han, Han & Tian 2025](https://ideas.repec.org/a/eee/finlet/v71y2025ics1544612324014909.html)).
  - Pre-holiday: the premium is insignificant in large caps since 1983 ([Ko & Yang 2024](https://cfr.ivo-welch.info/published/papers/ko2021pre.pdf)).
  - January: a small-cap effect.

  At most, calendar evidence can inform *when you trade*.

---

## How much published anomalies decay

Expect roughly half of any published spread to be gone, and more in liquid large caps.

- **[McLean & Pontiff (2016, JF 71(1), 5–32)](https://ideas.repec.org/a/bla/jfinan/v71y2016i1p5-32.html).**
  - Across 97 predictors, portfolio returns are 26% lower out of sample and 58% lower after publication. The authors attribute 32 points (58 − 26) to publication-informed trading.
  - Post-publication declines are larger for predictors with high in-sample returns.
  - Returns stay *higher* for portfolios concentrated in high-idiosyncratic-risk, low-liquidity stocks ([abstract](https://tevgeniou.github.io/EquityRiskFactors/bibliography/AcademicReviewFactor.pdf)). So a liquid S&P 500/400 universe should expect *more* decay, not less.
- **[Hou, Xue & Zhang (2020, RFS 33(5), 2019–2133)](https://academic.oup.com/rfs/article/33/5/2019/5236964).** 452 anomalies, NYSE breakpoints, value-weighted returns, January 1967–December 2016. 65% fail |t| ≥ 1.96 and 82% fail the multiple-testing hurdle of 2.78. Microcaps drive much of the original evidence.
- **[Chen & Zimmermann (2022, Critical Finance Review 11(2), 207–264)](https://www.emerald.com/cfr/article/11/2/207/1324917/Open-Source-Cross-Sectional-Asset-Pricing).** Using the original papers' own weighting choices, often equal-weighted, 98% of the 161 clear predictors reproduce with t > 1.96. A regression of reproduced on original t-statistics has a slope of 0.88.
- **[Jensen, Kelly & Pedersen (2023, JF 78(5), 2465–2518)](https://econpapers.repec.org/RePEc:nbr:nberwo:28432).** With a Bayesian model, most factors replicate, cluster into 13 themes and work out of sample in 93 countries. This is the main counterpoint to Hou–Xue–Zhang.

The studies disagree mostly about weighting, size filters and benchmarks. A large- and mid-cap universe sits on the side of that debate where most anomalies are weakest.

---

## Signal by signal

### 1. S&P index additions and deletions

**Original papers**

- **[Harris & Gurel (1986, JF 41(4), 815–829)](https://econpapers.repec.org/RePEc:bla:jfinan:v:41:y:1986:i:4:p:815-29) and [Shleifer (1986, JF 41(3), 579–590)](https://shleifer.scholars.harvard.edu/publications/do-demand-curves-stocks-slope-down).** Greenwood & Sammon summarise both as finding about +3% around the announcement ([open version](https://dash.harvard.edu/server/api/core/bitstreams/647cc3b7-4803-4748-b181-e5ec8b343de7/content)).
  - Harris & Gurel read the effect as temporary price pressure, as their title states.
  - Shleifer focuses on 1976–1983 and reads the effect as evidence that demand curves slope down. He notes announcement returns were smaller before 1976.
- **[Lynch & Mendenhall (1997, J. Business 70(3), 351–383)](https://ideas.repec.org/a/ucp/jnlbus/v70y1997i3p351-83.html).** After October 1989, S&P began announcing changes about a week in advance. Additions then earned significantly positive returns after the announcement, and deletions negative ones, and these were only partly reversed.
- **[Chen, Noronha & Singal (2004, JF 59(4), 1901–1930)](https://stars.library.ucf.edu/scopus2000/5545).** Over 1962–2000, added firms gained permanently but deleted firms showed no permanent decline.
- **[Petajisto (2011, J. Empirical Finance 18(2), 271–288)](https://ww.petajisto.net/papers/petajisto%202011%20jef%20-%20hidden%20cost%20for%20index%20funds.pdf).** Over 1990–2005, the price impact from announcement to effective day averaged:
  - S&P 500: +8.8% for additions and −15.1% for deletions.
  - Russell 2000: +4.7% and −4.6%.
  - The implied index turnover cost is at least 21–28 bp a year for the S&P 500 and 38–77 bp for the Russell 2000.

**After publication**

- **[Patel & Welch (2017, RAPS 7(2), 172–208)](https://ideas.repec.org/a/oup/rasset/v7y2017i2p172-208..html).** Over 1979–2015, prices revert in the 2000s. Inclusion no longer permanently shifts demand.
- **[Bennett, Stulz & Wang (NBER WP 27593, 2020)](https://www.nber.org/papers/w27593).** For 1997–2017 additions, the positive announcement effect is gone and the long-run effect is negative. Still a working paper.
- **[Greenwood & Sammon (2025, JF 80(2), 657–698)](https://onlinelibrary.wiley.com/doi/10.1111/jofi.13410)** ([author copy](https://marcosammon.com/images/greenwood_sammon.pdf)).
  - Sample: 700 S&P 500 additions and 267 deletions, 1980–2020 (Table 2). The measure is the abnormal return from the day before announcement to the day after the effective date.
  - Additions averaged 3.4% in the 1980s, 7.4% in the 1990s, 5.2% in the 2000s and about 1% in the 2010s, which is not statistically different from zero.
  - Deletions averaged −4.6%, −16.1%, −12.4%, then −0.6% for 2010–2020 in the text. The abstract gives 0.1%.
  - Changes in the kind of firm added explain only a small part of the decline.
  - Migrations from the S&P MidCap 400 rose from about 50% to over 70% of additions. MidCap funds sell what S&P 500 funds buy. In the 2010s, direct additions earned 5.4% and migrations −1.8%.
  - The authors judge front-running to have played a limited role. Their main explanation is more liquidity provision: the price impact per unit of demand fell by about 20 times.
  - Pre-announcement run-ups over trading days [−100, −1] rose from 9.6% in the 1990s to 18.5% in the 2010s (Table 5). The text gives slightly different figures, 10.29% and 19.3%.
- **[Preston & Soe (S&P DJI, 2021)](https://www.spglobal.com/spdji/en/documents/research/research-what-happened-to-the-index-effect.pdf), industry research.** Median excess returns from announcement to effective date:
  - Additions: 8.32% in 1995–1999, 3.64% in 2000–2010, −0.04% in 2011–June 2021.
  - Deletions: −9.58%, −6.99% and +0.06%.
- **[Ben Dor & Rosa: see section 6.]**

**Where studies disagree**

- The early disputes were over permanence (Harris & Gurel vs Shleifer) and asymmetry (Chen, Noronha & Singal).
- [Kumar, Lawrence, Prakash & Rodríguez (2023, JBF 154, 106976)](https://ideas.repec.org/a/eee/jbfina/v154y2023ics0378426623001747.html) use a different abnormal-return method and outlier adjustment. They find permanent effects for both additions and deletions, and especially for "true" changes that do not involve another S&P index.
- For post-2010 data, the evidence agrees that the average S&P 500 effect is about zero.

**Mid caps (S&P 400)**

- **[Becker-Blease & Paul (2010, Financial Review 45(2), 307–330)](https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1540-6288.2010.00249.x).** Equity value rose around additions to the S&P SmallCap and MidCap indexes in 1996–2003. Gains in liquidity and investor recognition are reflected in the permanent part of the price revision.
- **[Vijh & Wang (2022, Financial Management 51(4), 1127–1164)](https://ideas.repec.org/a/bla/finmgt/v51y2022i4p1127-1164.html).** In 2016–2020:
  - Upward additions from the S&P 400 to the S&P 500 earned −2.48% over 3 announcement days.
  - Downward deletions to the S&P 400 earned +1.37%.
  - The authors link this to rising institutional ownership of S&P 400 stocks.
- **Greenwood & Sammon, other indices** ([author copy](https://marcosammon.com/images/greenwood_sammon.pdf), Section 3 and Table 9):
  - S&P MidCap 400 additions fell from 7.8% in the 2000s to 4.96% in the 2010s, and MidCap deletions from −16.1% to −1.5%.
  - Russell 1000 additions fell from 7.7% to 5.4%, and Nasdaq-100 additions from 2.6% to 1.7%.
  - The decline is statistically weaker than for the S&P 500.

**Usability.** The return accrues in the 5–6 days between announcement and effective date, so a month-end rebalance buys after the move. Pre-announcement run-ups have grown, but they overlap with size and momentum. **Not a usable S&P 500 scoring input.** The defensible use is a risk overlay: S&P 400 names likely to migrate up have recently fallen on the announcement.

### 2. Spin-offs

**Original papers**

- **[Cusatis, Miles & Woolridge (1993, JFE 33(3), 293–311)](https://econpapers.repec.org/RePEc:eee:jfinec:v:33:y:1993:i:3:p:293-311).** Over 1965–1988, spin-offs, their parents and the combinations earned significantly positive abnormal returns. Both spin-offs and parents had an unusually high takeover rate, and the abnormal performance is *limited to* firms involved in takeovers ([Penn State record](https://pure.psu.edu/en/publications/restructuring-through-spinoffs-the-stock-market-evidence/)).
- **[McConnell & Ovtchinnikov (2004, J. Investment Management 2(3), 35–44)](https://apps.it.purdue.edu/sites/Home/DirectoryApi/Files/2db5488e-996c-40bf-8204-9206688cd0a0/Download)** ([JOIM page](https://joim.com/predictability-long-term-spinoff-returns)).
  - Sample: 311 pure spin-offs by 267 parents, January 1965–December 2000.
  - Subsidiaries' cumulative excess returns over industry- and size-matched firms were 19.40% at 12 months and 26.32% at 36 months, after peaking at 28.59%. The best holding period was up to about 21 months.
  - Against size and book-to-market benchmarks the figures were 16.08% at 12 months and 20.75% at 36 months.
  - Parents' excess returns are driven almost entirely by one outlier (Republic Waste). Without it, parents do not differ from zero.
- **[McConnell, Sibley & Xu (2015, JPM 42)](https://business.purdue.edu/faculty/mcconnell/publications/The%20Stock%20Price...2013%20jpm.2015.42.1.143.pdf).** 146 spin-offs, 2001–2012.
  - Over 22 months, subsidiaries beat a size and market-to-book benchmark by 0.72% a month (17.1% cumulative). Over 15 months, parents beat theirs by 0.27% a month (3.7%).
  - Much of the mean difference comes from a positively skewed distribution of subsidiary returns.

**Out of sample**

- **[McConnell, Ozbilgin & Wahal (2001, J. Business 74(2))](https://business.purdue.edu/faculty/mcconnell/publications/spinoffs-ex-ante-2001-vol74.pdf).** Buying after spin-offs over 1989–1995, the seven years after the Cusatis sample, did not beat matched-firm or Fama–French benchmarks. Results depend heavily on holding period: buying and holding for 36 months gave +5.1% for parents and −20.9% for subsidiaries.
- **[Open Source Asset Pricing](https://github.com/OpenSourceAP/CrossSection/blob/master/SignalDoc.csv)** rates its "Spinoff" signal only a "likely" predictor: 0.40% a month in sample (t = 2.22), 1965–1988, value-weighted ([Chen & Zimmermann working paper](https://www.federalreserve.gov/econres/feds/files/2021-037pap.pdf), Table 3). The signal is 1 for 24 months after the spin-off.

**After 2010 (weak sourcing)**

- **[Owers & Sergi (2021, Humanities and Social Sciences Communications)](https://www.nature.com/articles/s41599-021-00807-9).** For 249 US spin-offs over 2007–2017, the abnormal return is 3.06% over (−1, +1) around the first press report, and 0.65% around the formal declaration. This is an announcement effect, not drift.
- **[Viitanen (2023, Aalto bachelor's thesis)](https://aaltodoc.aalto.fi/items/2205e355-7665-4f76-94ff-034354473fd6).** 140 US spin-offs, 2010–2022: a 3.63% announcement CAR and no abnormal 36-month returns. Not peer-reviewed.
- **[Lynge & Haargaard (2023, CBS master's thesis)](https://research.cbs.dk/en/studentProjects/spin-off-performance-an-unrelenting-anomaly/).** 609 North American and Western European spin-offs, 2000–2022: CAARs of +12.9%, +19.7% and +28.5% at 12, 24 and 36 months. Not peer-reviewed.

**Where studies disagree.** Whether the effect is about spin-offs or takeovers (Cusatis et al.); whether parents outperform at all (McConnell & Ovtchinnikov); and whether a strategy works out of sample (McConnell, Ozbilgin & Wahal; Viitanen vs Lynge & Haargaard).

**Large vs mid caps.** No verified paper splits results by S&P 500 vs S&P 400 membership. Large S&P 500 parents often spin off entities that land in the S&P 400 or 600, so a mid-cap universe captures more of the subsidiaries.

**Usability.** The horizon, about 21–22 months and front-loaded, suits monthly rebalancing. A flag set to 1 for months 1–18 after regular-way trading starts is explainable and point-in-time. Breadth is the problem: only a handful of events a year fall in an S&P 1000 universe, and returns are skewed. **Mixed. Use as a small tilt, not a core factor.**

### 3. Seasoned equity offerings and net share issuance

**Original papers**

- **[Loughran & Ritter (1995, JF 50(1), 23–51)](https://ideas.repec.org/a/bla/jfinan/v50y1995i1p23-51.html).** Companies issuing stock in 1970–1990 were poor long-run investments. In the five years after the offer, SEO firms returned only 7% a year. An investor would have needed 44% more money in issuers than in size-matched non-issuers to end with the same wealth.
- **[Spiess & Affleck-Graves (1995, JFE 38(3), 243–267)](https://www.sciencedirect.com/science/article/pii/0304405X9400817K).** 1,247 SEOs, 1975–1989. The five-year cumulative adjusted return was −31.24% against industry- and size-matched firms, −39.36% against size-matched firms and −30.99% against book-to-market-matched firms.

**Challenges**

- **[Eckbo, Masulis & Norli (2000, JFE 56(2), 251–291)](https://ideas.repec.org/a/eee/jfinec/v56y2000i2p251-291.html).** Across 7,000+ equity and debt issues, issuers' underperformance reflects lower systematic risk: issuers cut leverage and gain liquidity.
- **[Brav, Geczy & Gompers (2000, JFE 56(2), 209–249)](https://econpapers.repec.org/RePEc:eee:jfinec:v:56:y:2000:i:2:p:209-249)** ([working paper](https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2014/04/9902.pdf)). Underperformance is largely concentrated in the smallest issuers. Four-factor models can price SEO returns, and value-weighted SEO portfolios show little underperformance. Small growth firms do worst after heavy issuance.

**After publication.** [Fu & Huang (2016, Management Science 62(4), 964–984)](https://ideas.repec.org/a/inm/ormnsc/v62y2016i4p964-984.html) find that long-run abnormal returns after SEOs and buybacks disappear for 2003–2012 events. They link this to:

- more institutional investment and lower trading costs;
- better liquidity and tighter governance and disclosure rules;
- firms issuing for operating reasons rather than to exploit mispricing.

**The continuous version holds up**

- **[Pontiff & Woodgate (2008, JF 63(2), 921–945)](https://ideas.repec.org/a/bla/jfinan/v63y2008i2p921-945.html).** After 1970, share issuance predicts returns more significantly than size, book-to-market or momentum, and stays strong after excluding SEO, repurchase and stock-merger data. It does not predict before 1970.
- **[Daniel & Titman (2006, JF 61(4), 1605–1643)](https://econpapers.repec.org/RePEc:bla:jfinan:v:61:y:2006:i:4:p:1605-1643).** Composite equity issuance independently forecasts returns.
- **[Hou, Xue & Zhang (2020)](https://theinvestmentcapm.com/uploads/1/2/2/6/122679606/houxuezhang2019rfs.pdf), Table 3** (NYSE breakpoints, value-weighted, January 1967–December 2016). The original report's figures are confirmed:
  - Net stock issues: −0.64% a month (t = 4.47).
  - Composite equity issuance: −0.57% (t = 3.32).
  - Net equity finance ([Bradshaw, Richardson & Sloan 2006](https://ideas.repec.org/a/eee/jaecon/v42y2006i1-2p53-85.html)): −0.18% (t = 0.96), starting July 1972. It fails.
  - The [internet appendix](https://theinvestmentcapm.com/uploads/1/2/2/6/122679606/replication_internetappendix_2018oct.pdf) gives close robustness figures with microcaps removed: −0.61% (t = 4.19) and −0.55% (t = 3.21).
- **[Cohen & Lys (2006, JAE)](https://www.kellogg.northwestern.edu/academics-research/research/detail/2006/weighing-the-evidence-on-the-relation-between-external-corporate/).** The Bradshaw–Richardson–Sloan financing measure becomes insignificant once total accruals are controlled for.
- **[Chen & Zimmermann (2022)](https://www.emerald.com/cfr/article/11/2/207/1324917/Open-Source-Cross-Sectional-Asset-Pricing).** One-year share issuance (ShareIss1Y) earns 0.62% a month (t = 4.97) in sample ([working paper, Table 2](https://www.federalreserve.gov/econres/feds/files/2021-037pap.pdf)).
- **[Fama & French (2008, JF 63(4), 1653–1678)](https://econpapers.repec.org/article/blajfinan/v_3a63_3ay_3a2008_3ai_3a4_3ap_3a1653-1678.htm).** The net stock issues anomaly shows up in micro, small *and big* stocks in cross-section regressions.

**Where studies disagree.** The debate is mispricing (Loughran & Ritter) vs risk and benchmark choice (Eckbo et al.; Brav et al.). In practice, the SEO *event* effect was partly a small-growth-stock and benchmark artefact, and it has faded. Issuance as a *continuous characteristic* is among the most robust anomalies in value-weighted tests. There is no verified evidence on how it has done since 2020; see the final section.

**Usability.** **Strong, as net share issuance.** In a long-only book, underweight heavy issuers and overweight net repurchasers. Much of the documented spread sits in the short (issuer) leg, so a long-only book captures only part of it. A separate SEO event dummy adds little, and its post-2003 evidence is weak.

### 4. Turn-of-month effect

**Papers**

- **[Ariel (1987, JFE 18(1), 161–174)](https://scilit.com/publications/6d4f0a19f79cdb0fb4dbc2523828000e).** The first documentation of a monthly effect in stock returns (record verified; details in the final section).
- **[Lakonishok & Smidt (1988, RFS 1(4), 403–425)](https://econbiz.de/Record/are-seasonal-anomalies-real-a-ninety-year-perspective-lakonishok-josef/10005564131).** 90 years of daily DJIA data show persistent anomalous returns around the turn of the week, month and year, and around holidays.
- **[Ogden (1990, JF 45(4), 1259–1272)](https://econpapers.repec.org/RePEc:bla:jfinan:v:45:y:1990:i:4:p:1259-72).** Explains the pattern by standardised month-end payments, using 1969–1986 index data.
- **[McConnell & Xu (2008, FAJ 64(2), 49–64)](https://ideas.repec.org/a/taf/ufajxx/v64y2008i2p49-64.html).** CRSP 1926–2005.
  - The average daily value-weighted return over the four-day turn of month was 0.15% (0.22% equal-weighted), against −0.001% (0.04%) on the other 16 days.
  - The effect is not confined to small or low-price stocks, appears in 31 of 35 countries, and is not caused by trading volume or fund flows.
- **[Etula, Rinne, Suominen & Vaittinen (2020, RFS 33(1), 75–111)](https://acris.aalto.fi/ws/portalfiles/portal/40965155/hhz054.pdf).**
  - The monthly payment cycle produces market-wide return reversals around month end, linked to institutions' cash needs.
  - Over January 1980–December 2013 the patterns became more pronounced over time.
  - Over 1995–2013 their strength is associated with the size of the mutual fund industry.

**After publication.** [Han, Han & Tian (2025, Finance Research Letters 71, 106461)](https://ideas.repec.org/a/eee/finlet/v71y2025ics1544612324014909.html) find the effect "disappears entirely after 2001", and Ogden's liquidity explanation no longer holds. They credit the sharp fall in trading costs after 2001.

**Where studies disagree.** Etula et al. (sample to 2013) find month-end reversals strengthening. Han et al. find the classic four-day premium gone after 2001. Both can be true: the reversal window is not the same as the classic four-day window.

**Usability.** An index-level effect cannot rank stocks, and a month-end-rebalanced portfolio is invested through every turn of month anyway. The only use is execution timing, tested as a trading-cost effect. **None as a scoring input.**

### 5. Pre-holiday returns

**Papers**

- **[Ariel (1990, JF 45(5), 1611–1626)](https://econpapers.repec.org/RePEc:bla:jfinan:v:45:y:1990:i:5:p:1611-26).** Over 1963–1982, more than a third of the market's total return came on the eight trading days before holiday closings. Pre-holiday mean returns were 9 to 14 times those of other days.
- **[Lakonishok & Smidt (1988)](https://econbiz.de/Record/are-seasonal-anomalies-real-a-ninety-year-perspective-lakonishok-josef/10005564131).** Persistent holiday anomalies in the DJIA, 1897–1986.
- **[Kim & Park (1994, JFQA 29(1), 145–157)](https://econpapers.repec.org/RePEc:cup:jfinqa:v:29:y:1994:i:01:p:145-157_00).** Abnormal pre-holiday returns on the NYSE, AMEX and NASDAQ, and in the UK and Japan. Unlike the January effect, there is no size effect on pre-holidays.

**After publication**

- **[Vergin & McGinnis (1999, Applied Financial Economics 9(5), 477–482)](https://econpapers.repec.org/RePEc:taf:apfiec:v:9:y:1999:i:5:p:477-482).** Over 1987–1996, excess holiday returns disappeared for large firms and shrank substantially for small firms.
- **[Chong, Hudson, Keasey & Littler (2005, JIMF 24(8), 1226–1236)](https://eprints.ncl.ac.uk/25087).** The pre-holiday effect declined in the US, UK and Hong Kong, but significantly only in the US. In the US it reversed in 1991–1997, with negative mean pre-holiday returns, and was then eliminated in 1997–2003.
- **[Ko & Yang (2024, Critical Finance Review 13(3–4), 531–538)](https://cfr.ivo-welch.info/published/papers/ko2021pre.pdf)**, a formal replication.
  - It confirms 1963–1982: pre-holiday returns of 0.49% vs 0.06% for the equal-weighted CRSP index, and 0.37% vs 0.03% for the value-weighted index.
  - Over 1983–2019, the value-weighted pre-holiday return falls to 0.14% (difference t = 1.92). It is insignificant once weekend and turn-of-year effects are controlled for, and after 1990 even without controls.
  - For the S&P 500 over 1983–2019 the t-statistic is 0.93 (DJIA: 0.64).
  - The equal-weighted index still shows 0.37% (t = 6.76), so the effect survives only in small firms. Weekend and turn-of-year effects also lost their power in large firms after 1983.

**Large vs mid caps.** Gone in large caps. No verified study isolates mid caps; saying they sit in between is inference.

**Usability.** A one-day, index-level effect that monthly rebalancing cannot reach, and dead in this size range. **None.**

### 6. Pre-FOMC announcement drift

**Paper.** [Lucca & Moench (2015, JF 70(1), 329–371)](https://ideas.repec.org/a/bla/jfinan/v70y2015i1p329-371.html); [NY Fed staff report](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr512.pdf).

- Over 131 scheduled meetings from September 1994 to March 2011, the S&P 500 rose an average of 49 bp in the 24 hours before the announcement (t > 4.5).
- This accounts for about 80% of annual realised excess stock returns since 1994.
- Most, but not all, of the 49 industry portfolios show significant excess returns on FOMC days, with financials and banks the largest. These industry results use close-to-close daily returns.
- No such effect appears in Treasuries or money-market futures.

**After publication**

- **[Boguth, Grégoire & Martineau (2019, JFQA 54(6), 2327–2353)](https://ideas.repec.org/a/cup/jfinqa/v54y2019i6p2327-2353_2.html).** After press conferences began in 2011, the drift was limited to announcements with press conferences.
- **[Ben Dor & Rosa (2019, Journal of Fixed Income 28(4), 60–72)](https://doi.org/10.3905/jfi.2019.28.4.060)** (also listed on [Rosa's research page](https://sites.google.com/view/carlorosa/research)). The pre-FOMC equity return fell from about 0.5% per meeting to about 0.1% after 2011, which is no longer significant. They find no comparable effect in rates, currencies, metals or commodities.
- **[Kurov, Wolfe & Gilbert (2021, Finance Research Letters 40, 101781)](https://ideas.repec.org/a/eee/finlet/v40y2021ics1544612320315956.html)** ([author copy](https://www.skidmore.edu/economics/documents/KurovWolfeGilbert-TheDisappearingPre-FOMC-Announce-Drift-200914.pdf)).
  - The mean pre-FOMC return was 0.492% in the Lucca–Moench period. At press-conference meetings it was 0.445% in April 2011–December 2015 and 0.092% in January 2016–December 2019.
  - The drift "essentially disappeared after 2015".
  - Average VIX fell from 17.7 before the December 2015 rate liftoff to 14.7 after it. The authors explain the decline by lower uncertainty. They argue post-publication arbitrage cannot be the main cause, because the drift initially survived at press-conference meetings.
- **[Ignatieva & Ohashi (2024, Applied Economics)](https://www.tandfonline.com/doi/full/10.1080/00036846.2024.2322573).** Find a pre-FOMC drift at press-conference meetings, with an impact that becomes insignificant shortly *after* the announcement.
- **[Song (2026, AFA working paper, HEC Montréal)](https://afajof.org/management/viewp.php?n=260400).** Using 0DTE SPX options, the drift disappears right after Wednesday-expiring 0DTE options were introduced. The author reads this as compensation for previously unobservable event uncertainty.
- **[Hu, Pan, Wang & Zhu (2022, JFE 145(3), 909–936)](https://econpapers.repec.org/RePEc:eee:jfinec:v:145:y:2022:i:3:p:909-936).** Pre-announcement returns are a premium for heightened uncertainty. Similar overnight returns appear before nonfarm payrolls, ISM and GDP releases.

**Where studies disagree.** On *when* the drift ended. Ben Dor & Rosa pool all meetings and find it weak from 2011. Kurov et al. split by press conference and find it lasted at press-conference meetings until 2015. Song ties the end to 0DTE options. None finds it alive at full strength today.

**Usability.** A 24-hour, market-wide effect that a long-only monthly portfolio holds anyway; industry differences mostly reflect beta. **None.**

### 7. January effect

**Papers**

- **[Rozeff & Kinney (1976, JFE 3(4), 379–402)](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=804244).** NYSE monthly returns, 1904–1974. Except for 1929–1940, mean returns differ significantly across months, mainly because of large January returns. [Ritter (1988, JF)](https://site.warrington.ufl.edu/ritter/files/2016/01/The-Buying-and-Selling-Behavior-of-Individual-Investors-at-the-Turn-of-the-Year-1988-07.pdf) cites their Table 1: a 3.48% average January return vs 0.42% for other months. Ritter also notes that the seasonal comes from small stocks and vanishes in a value-weighted index.
- **[Keim (1983, JFE 12(1), 13–32)](https://faculty.wharton.upenn.edu/wp-content/uploads/2014/03/Keim-JFE1983_1.pdf).** Over 1963–1979, nearly half (49.3%) of the small-minus-large risk-adjusted premium is earned in January, and more than a quarter in the first five trading days.
- **[Reinganum (1983, JFE 12(1), 89–104)](https://econpapers.repec.org/RePEc:eee:jfinec:v:12:y:1983:i:1:p:89-104).** Potential tax-loss selling is related to early-January returns but does not fully explain them, as summarised by [Berges, McConnell & Schlarbaum (1984, JF)](https://business.purdue.edu/faculty/mcconnell/publications/the-turn-of-the-year-in-canada.pdf).

**After publication**

- **[Haug & Hirschey (2006, FAJ 62(5), 78–88)](https://ideas.repec.org/a/taf/ufajxx/v62y2006i5p78-88.html).** With value-weighted data for 1802–2004 and equal-weighted data for 1927–2004, the small-cap January effect is "remarkably consistent over time". It survived the 1986 Tax Reform Act. Momentum stocks show a persistently *negative* January effect.
- **[Szakmary & Kiefer (2004, J. Futures Markets 24(8), 755–784)](https://econpapers.repec.org/RePEc:wly:jfutmk:v:24:y:2004:i:8:p:755-784).** In cash and futures markets, the traditional turn-of-year effect is confined to before 1993, when S&P MidCap and Russell 2000 futures were introduced.
- **[Ko & Yang (2024)](https://cfr.ivo-welch.info/published/papers/ko2021pre.pdf).** Turn-of-year effects lost their power in large firms after 1983.

**Where studies disagree.** Haug & Hirschey (to 2004) find persistence in small caps. Futures-based evidence finds the effect gone, at least at the index level.

**Large vs mid caps.** Absent in large caps since the 1980s; Ritter (1988) finds no January seasonal in a value-weighted index. Mid caps are not separately tested. That the S&P 400 is too large for a strong tax-loss mechanism is inference.

**Usability.** January is a full month, so monthly rebalancing *can* express it, but the plain effect is a size tilt, not a stock ranking. The one cross-sectional use is an interaction: lower the momentum weight, or soften the penalty on prior-year losers, in the January rebalance. Test it as a conditional weight and expect little in an S&P 1000 universe. **Weak.**

---

## Data needed to build each signal point in time

Only issuance needs fundamentals data. Every other signal needs an event date or a calendar, and most of that is free. Stamp every input with its filing or announcement time to avoid look-ahead bias.

| Signal | Inputs | Free source | Paid gold standard | Point-in-time trap |
| --- | --- | --- | --- | --- |
| Net share issuance | Split-adjusted shares outstanding 12 months apart (Pontiff–Woodgate); market cap and returns over 60 months (Daniel–Titman) | SEC EDGAR XBRL company facts and Financial Statement Data Sets (dei:EntityCommonStockSharesOutstanding), about 2009 on; free corporate-action data for splits | CRSP shares outstanding with adjustment factors; Compustat CSHO × AJEX (the HXZ definition) | Use the filing acceptance date, not the period end. Before 2009 there is no reliable free history |
| SEO events | Offer date; primary vs secondary shares | EDGAR 424B1/B4 (traditional) and 424B2/B5 (shelf takedowns), with S-3 for context | LSEG/Refinitiv SDC | 424B filings also cover debt, ATM programs and resales, so filter by security type |
| Spin-offs | Announcement, record, distribution and regular-way trading dates | EDGAR Form 10-12B/10-12G and amendments; parent 8-K (Item 2.01 on completion); exchange notices for when-issued and regular-way dates | CRSP distribution and acquisition files | A Form 10 can come months before completion, and some deals are withdrawn. Key the flag to the first regular-way trading date |
| S&P index changes | Announcement and effective dates; constituent history | S&P Dow Jones Indices press releases | CRSP or Compustat constituent history | Crowd-sourced change lists are unverified. Constituent history is also needed to define the universe without survivorship bias |
| Pre-FOMC | Scheduled meeting dates; press-conference flag | Federal Reserve FOMC calendars and historical materials (press conferences at every meeting since 2019) | — | Exclude unscheduled meetings |
| Pre-holiday | Exchange holidays and early closes | NYSE and Nasdaq holiday schedules | — | Check open-source calendars for one-off closures |
| Turn-of-month, January | Trading calendar; daily index returns | Free | — | None |

---

## Ranked summary

| Rank | Signal | Strength of evidence | Works in large caps? | Works in mid caps? | Data needed (free?) |
| --- | --- | --- | --- | --- | --- |
| 1 | Net share issuance / composite equity issuance | Strong (expect post-publication decay) | Yes (value-weighted, NYSE-breakpoint tests; Fama–French big stocks) | Likely (not tested separately for the S&P 400) | Shares-outstanding history: EDGAR XBRL (free, 2009 on); CRSP/Compustat before that |
| 2 | Spin-off subsidiary/parent flag | Mixed | Unclear (skewed; stronger in smaller deals) | Plausibly, but few events | EDGAR Form 10-12B/10-12G and 8-K (free); exchange trading-start dates |
| 3 | SEO event dummy | Weak after 2003 | No reliable evidence | No reliable evidence | EDGAR 424B/S-3 (free, noisy); SDC (paid) |
| 4 | January effect (momentum/loser interaction only) | Weak | No | Weak at best | Trading calendar and returns (free) |
| 5 | S&P index additions/deletions | None for the S&P 500 since 2010; negative for 400→500 migrations | No | Not as a signal; use as a risk overlay for likely migrations | S&P DJI press releases (free); constituent history (CRSP/Compustat, paid) |
| 6 | Turn-of-month | None as a scoring input (gone after 2001) | No | No | Trading calendar (free) |
| 7 | Pre-FOMC drift | None after 2015 | No | No | Federal Reserve FOMC calendar (free) |
| 8 | Pre-holiday | None in large caps since 1983 | No | No evidence | NYSE holiday calendar (free) |

None of the event or calendar papers reports an information coefficient. The effect sizes are event-study CARs, buy-and-hold abnormal returns or long-short spreads, which are not comparable with each other or with a monthly rank IC. Before weighting anything, cut in-sample spreads by about half (McLean–Pontiff), and treat post-2010 data as the holdout.

---

## Citation check: every reference

**Real** = title, first author and year match a primary record I opened. **Supported** = the source text I could open backs the claim made here.

| Reference | Used for | Real? | Supported? | Note |
| --- | --- | --- | --- | --- |
| McLean & Pontiff 2016, JF | Decay baseline | Verified | Yes | Direction of the illiquid/high-IVOL result corrected in v2 |
| Hou, Xue & Zhang 2020, RFS | Decay; issuance | Verified | Yes | Table 3 confirms −0.64/4.47, −0.57/3.32, −0.18/0.96 |
| Chen & Zimmermann 2022, CFR | Decay; signals | Verified | Yes | |
| Jensen, Kelly & Pedersen 2023, JF | Counterpoint to HXZ | Verified | Yes | Added in v2 |
| Harris & Gurel 1986, JF | Index effect | Verified | Yes, narrowed | ~3% via Greenwood & Sammon; price-pressure reading from the title |
| Shleifer 1986, JF | Index effect | Verified | Yes, narrowed | 1976–1983 focus via Greenwood & Sammon |
| Lynch & Mendenhall 1997, J. Business | Index effect | Verified | Yes, narrowed | Abstract only |
| Chen, Noronha & Singal 2004, JF | Asymmetry | Verified | Yes | |
| Petajisto 2011, JEF | Index cost | Verified | Yes | +8.8% / −15.1% confirmed on author's site |
| Patel & Welch 2017, RAPS | Reversion | Verified | Yes | |
| Bennett, Stulz & Wang 2020, NBER WP | Disappearing effect | Verified | Yes | Working paper |
| Greenwood & Sammon 2025, JF | Index effect | Verified | Yes | 700/267 sample, run-ups and other-index figures from author copy |
| Preston & Soe 2021, S&P DJI | Index effect | Verified | Yes | Industry research |
| Kumar et al. 2023, JBF | Asymmetry dispute | Verified | Yes | |
| Becker-Blease & Paul 2010, Financial Review | Mid-cap additions | Verified | Yes, narrowed | Abstract only |
| Vijh & Wang 2022, Financial Management | 400→500 migrations | Verified | Yes | Added in v2 |
| Cusatis, Miles & Woolridge 1993, JFE | Spin-offs | Verified | Yes, narrowed | "Limited to" takeover firms |
| McConnell & Ovtchinnikov 2004, JOIM | Spin-offs | Verified | Yes | 311 spin-offs, 19.40% / 26.32% from Purdue-hosted copy |
| McConnell, Sibley & Xu 2015, JPM | Spin-offs | Verified | Yes | Skewness confirmed |
| McConnell, Ozbilgin & Wahal 2001, J. Business | Spin-off out of sample | Verified | Yes | Added in v2 |
| Owers & Sergi 2021, HSSC | Spin-off announcements | Verified | Yes | 3.06% (−1,+1) confirmed |
| Viitanen 2023, Aalto | Spin-offs after 2010 | Verified | Yes | Bachelor's thesis |
| Lynge & Haargaard 2023, CBS | Spin-offs after 2000 | Verified | Yes | Master's thesis |
| Loughran & Ritter 1995, JF | SEOs | Verified | Yes | |
| Spiess & Affleck-Graves 1995, JFE | SEOs | Verified | Yes | −31.24% / −39.36% / −30.99% confirmed on ScienceDirect |
| Eckbo, Masulis & Norli 2000, JFE | SEO risk view | Verified | Yes | |
| Brav, Geczy & Gompers 2000, JFE | SEO risk view | Verified | Yes | Wharton working paper |
| Fu & Huang 2016, Management Science | SEO decay | Verified | Yes | |
| Pontiff & Woodgate 2008, JF | Net issuance | Verified | Yes | |
| Daniel & Titman 2006, JF | Composite issuance | Verified | Yes | |
| Bradshaw, Richardson & Sloan 2006, JAE | Net equity finance | Verified | Yes | |
| Cohen & Lys 2006, JAE | Challenge to BRS | Verified | Yes | Added |
| Fama & French 2008, JF | Issuance in big stocks | Verified | Yes | |
| Ariel 1987, JFE | Turn-of-month | Verified (record) | Narrowed | Details in final section |
| Lakonishok & Smidt 1988, RFS | Turn-of-month, holidays | Verified (record) | Narrowed | Numbers in final section |
| Ogden 1990, JF | Turn-of-month liquidity | Verified | Yes | |
| McConnell & Xu 2008, FAJ | Turn-of-month | Verified | Yes | |
| Etula et al. 2020, RFS | Month-end liquidity | Verified | Yes | Strengthening over time confirmed |
| Han, Han & Tian 2025, FRL | Turn-of-month gone | Verified | Yes | |
| Ariel 1990, JF | Pre-holiday | Verified | Yes | |
| Kim & Park 1994, JFQA | Pre-holiday | Verified | Yes | |
| Vergin & McGinnis 1999, AFE | Pre-holiday decline | Verified | Yes | Corrected in v2 |
| Chong et al. 2005, JIMF | Pre-holiday decline | Verified | Yes | Hong Kong claim corrected in v3 |
| Ko & Yang 2024, CFR | Pre-holiday replication | Verified | Yes | |
| Lucca & Moench 2015, JF | Pre-FOMC | Verified | Yes, narrowed | 49 bp, t > 4.5, 131 meetings confirmed |
| Boguth, Grégoire & Martineau 2019, JFQA | Press conferences | Verified | Yes | |
| Ben Dor & Rosa 2019, J. Fixed Income | Pre-FOMC after 2011 | Verified | Yes | Record found in v3 |
| Kurov, Wolfe & Gilbert 2021, FRL | Drift gone after 2015 | Verified | Yes | 0.492 / 0.445 / 0.092 confirmed |
| Ignatieva & Ohashi 2024, Applied Economics | Pre-FOMC | Verified | Yes | Corrected in v2 |
| Song 2026, AFA WP | Pre-FOMC, 0DTE | Verified | Yes | |
| Hu, Pan, Wang & Zhu 2022, JFE | Uncertainty premium | Verified | Yes | |
| Rozeff & Kinney 1976, JFE | January | Verified | Yes | 3.48% vs 0.42% via Ritter (1988) |
| Keim 1983, JFE | January | Verified | Yes | Author's copy |
| Reinganum 1983, JFE | January | Verified | Yes | Via Berges et al. (1984) |
| Ritter 1988, JF | January | Verified | Yes | Added |
| Berges, McConnell & Schlarbaum 1984, JF | Reinganum summary | Verified | Yes | Added |
| Haug & Hirschey 2006, FAJ | January | Verified | Yes | |
| Szakmary & Kiefer 2004, JFM | January gone | Verified | Yes | |
| Shah & Baser 2022, J. Asset Management | — | Verified | Orphan | Listed in the original sources but never cited; not used |

---

## Unverified: do not rely on without checking

Nothing in the body or the ranking depends on these. Each line gives the claim from the earlier version and what I tried.

1. **McLean & Pontiff (2016): average monthly return falls from 0.582% in sample to 0.264% after publication.** Tried the SSRN page (failed to load). The journal and RePEc pages show no figures.
2. **Harris & Gurel (1986): sample 1978–1983, and the price rise reverses within about two weeks.** The Wiley journal page failed to load. The only full text I found is a third-party mirror, which suggests the full sample is 1973–1983 with the effect only in 1978–1983. Not confirmed from a primary host.
3. **Shleifer (1986): +2.8% announcement return.** Tried the PDF on the author's Harvard page; it is a scan with no readable text.
4. **Lynch & Mendenhall (1997): +3.8% from announcement to effective date, sample ending 1995.** Tried the NYU working-paper PDF; it is a scan with no readable text. The abstract gives no figures.
5. **Greenwood & Sammon: pooled addition effect across Russell, S&P MidCap/SmallCap and Nasdaq-100 fell from 8.2% to 4.0%.** Read the author copy; the paper gives only per-index figures and no pooled number. Replaced in the body with the per-index figures.
6. **Becker-Blease & Paul (2010): +3.45% from announcement to 60 days after inclusion.** Tried the Wiley, SSRN and RePEc pages; the abstracts give no figure, and no open full text was found.
7. **Cusatis, Miles & Woolridge (1993): three-year returns of 33.6% (subsidiaries), 18.1% (parents) and 13.9% (combined).** The journal page is paywalled and the Penn State record has only the abstract. A third-party copy shows 18.1% for parents and 13.9% for combinations at 36 months, but it is not a primary host.
8. **Open Source Asset Pricing: five-year share issuance (ShareIss5Y) earns 0.52% a month (t = 4.32).** Tried the Federal Reserve working paper; the extracted text leaves Table 2 as a placeholder. The GitHub signal file has no reproduced returns.
9. **Practitioner blog: the value-weighted long leg of one-year issuance has been insignificant since 2020 (+0.20%, t = 0.84).** Opened the cited Substack post; the figure is not there. Recent performance of issuance is not established by any verified source here.
10. **Ariel (1987): over 1963–1981, essentially all of the market's return came in the first half of the trading month.** Tried the MIT DSpace working-paper PDF (download failed). The journal record has no abstract.
11. **Lakonishok & Smidt (1988): 0.22% daily on pre-holidays vs 0.01% on other days; turn-of-month defined as the last trading day plus the first three days of the next month.** No open full text found on a primary host; the OUP attempt returned a different article.
12. **Lucca & Moench (2015): 36 of 49 industries significant, with returns from 23 bp (household goods) to 69 bp (trading).** The NY Fed staff report says only that most of the 49 industries are significant. These figures would be in the internet appendix, which I did not open. Narrowed in the body.
13. **Song (2026): the sample covers 2016–2023.** The AFA page's abstract and introduction do not state the sample years.
14. **Practitioner tabulations: small caps beat large caps in only about half of Januaries since 2000.** These come from marketing blogs, not primary sources. Not used.
