# Short Interest and Options Signals for a Long-Only S&P 500/400 Model: Corrected Literature Review

Dec 4, 2026 · @delta

## What the citation checks changed

All 32 academic references cited here are real. Each one was checked on 4 December 2026 against a publisher, RePEc, NBER, SSRN, arXiv or author record. Two passes changed some numbers and claims. No paper was invented.

**First pass: corrections**

- **The S&P Global vendor study does report a long-only result:** IR 0.46 for the composite lending factor in US large caps, against 0.30 for equity utilization alone.
- **The 2026 arXiv preprint was quoted selectively.** It also finds the call-put IV spread significant in every regime from 2015 to 2026.
- **Effect sizes fixed:**
  - Johnson & So: 0.34%/week, not 1.47%/month.
  - Engelberg, Reed & Ringgenberg: 1.08%/month, not about 0.8%.
  - The "6–10 bp long leg" figure was removed; the source shows none.
- **Details fixed:** FINRA's weekly-reporting filing was withdrawn on 5 August 2026. McLean & Pontiff's pages are 5–31.

**Second pass: resolved**

- **Sample periods confirmed:**
  - Xing–Zhang–Zhao and Cremers–Weinbaum: January 1996 to December 2005.
  - Pan–Poteshman: 1990–2001.
  - Cohen–Diether–Malloy: September 1999 to August 2003.
  - Muravyev–Pearson–Pollet working paper: July 2006 to August 2015.
  - Hong et al.'s data sources.
- **Facts confirmed:**
  - Asquith–Pathak–Ritter's 5.0% figure.
  - Days to cover surviving Markit lending-fee controls.
  - Blau et al.'s "fleeting" finding.
  - The 0.375% typical borrow fee.
  - The S&P Global portfolio construction.
  - Dechow et al. as the source of the Open Source Asset Pricing (OSAP) ShortInterest signal.
  - Julander's 2005–2013 replication results.
- **New caveat:** Cohen–Diether–Malloy test only stocks **below the NYSE median market cap**. Their demand-shift result says nothing direct about the S&P 500.
- **Replaced:**
  - The untraceable "conference paper" became Prado, Saffi & Sturgess (*RFS* 2016).
  - The unnamed stale-price study became Battalio & Schultz (*JF* 2006).
- **Narrowed to what verified sources support:** the Muravyev–Pearson–Pollet (2022) premium figures, Hong et al.'s $3 filter, the published Boehmer–Huszar–Jordan tables, the Jensen–Kelly–Pedersen factor list and the Goldman 3.2% figure.

Everything still unconfirmed is listed in the last section, "Unverified: do not rely on without checking". That section says what each item claims and what was tried.

## Summary

Short-interest and options signals do predict US stock returns. But most of the published spread sits in the short leg of small, hard-to-borrow stocks. For a long-only S&P 500/400 book rebalanced monthly, expect a fraction of the headline numbers.

- **Size dependence is consistent across papers.** Asquith, Pathak & Ritter (2005) find constrained stocks lag by 215 bp/month equal-weighted but only an insignificant 39 bp/month value-weighted. Hong et al.'s days-to-cover spread is 1.19%/month equal-weighted and 0.67%/month value-weighted.
- **Large-cap evidence exists but is thinner.** Boehmer, Jones & Zhang (2008) find shorting flow still predicts returns in the largest NYSE size quintile, at 0.74–1.16%/month. They use proprietary order data, not public short interest.
- **Mid caps are where short interest varies.** Rapach, Ringgenberg & Zhou (2016) report that the variance of short interest peaks in the sixth size decile and is lowest in the largest. That points to the S&P 400 as the more promising universe.
- **Options signals largely re-express the borrow fee.** Muravyev, Pearson & Pollet (JFE 2025) show IV spread and skew predictability falls by at least two-thirds when high-fee stocks are excluded. One 2026 preprint finds the call-put IV spread still significant through 2026, so this is not fully settled.
- **Lending data has the best long-side evidence, but it comes from the vendor.** S&P Global reports long-only IRs of 0.3–0.46 in US large caps for utilization-based factors. These are unaudited vendor backtests.

**What to build:** days to cover (or the short-interest ratio) from free FINRA data, used mainly as a penalty. Add a mild tilt toward liquid, lightly shorted names. Add paid securities-lending utilization only if the budget allows.

## Signal formulas

Each formula below is plain TeX you can copy straight from its block.

Short interest ratio:

```latex
SIR_{i,t}=\frac{\text{Shares sold short}_{i,t}}{\text{Shares outstanding}_{i,t}}
```

Days to cover (Hong et al.), with daily turnover = volume / shares outstanding:

```latex
DTC_{i,t}=\frac{SIR_{i,t}}{\overline{\text{Turnover}}_{i,t}},\qquad \text{Turnover}_{i,d}=\frac{\text{Volume}_{i,d}}{\text{Shares outstanding}_{i,d}}
```

Change in short interest over k periods:

```latex
\Delta SIR_{i,t}=SIR_{i,t}-SIR_{i,t-k}
```

Implied-volatility smirk (Xing, Zhang & Zhao 2010):

```latex
SKEW_{i,t}=IV^{\text{OTM put}}_{i,t}-IV^{\text{ATM call}}_{i,t}
```

Call-put implied-volatility spread (Cremers & Weinbaum 2010), over matched strike/maturity pairs j with weights w (e.g. open interest):

```latex
VS_{i,t}=\sum_{j} w_{j}\left(IV^{\text{call}}_{i,j,t}-IV^{\text{put}}_{i,j,t}\right)
```

Option-to-stock volume (Roll, Schwartz & Subrahmanyam 2010; Johnson & So 2012):

```latex
O/S_{i,t}=\frac{\text{Option contract volume}_{i,t}}{\text{Stock share volume}_{i,t}}
```

Open-buy put-call ratio (Pan & Poteshman 2006):

```latex
PC_{i,t}=\frac{\text{Put open-buy volume}_{i,t}}{\text{Put open-buy volume}_{i,t}+\text{Call open-buy volume}_{i,t}}
```

## Short interest level and days to cover

The short-interest level predicts returns strongly when equal-weighted and weakly when value-weighted. Days to cover holds up better in large stocks, but it is still smaller there.

### Short interest as a share of shares outstanding

**[Asquith, Pathak & Ritter (2005)](https://www.sciencedirect.com/science/article/abs/pii/S0304405X05001170), *JFE* 78(2):243–276. Verified ([full text](https://economics.mit.edu/sites/default/files/publications/Short%20Interest%2C%20Institutional%20Ownership.pdf)).**

- Sample: NYSE-Amex 1980–2002 and Nasdaq NMS from July 1988 to December 2002.
- Signal: "constrained" stocks are those in the 99th percentile of short interest/shares outstanding and the lowest third of institutional ownership.
- Effect: four-factor alpha of −215 bp/month equal-weighted over 1988–2002, but an insignificant −39 bp/month value-weighted for the combined sample. The NYSE-Amex-only sample shows −315 bp and Nasdaq −112 bp. These are very small portfolios, so read them as noisy.
- Scale: only 5.0% of stocks in an average month have short interest above institutional ownership. Only about 21 stocks a month qualify as constrained.

**[Dechow, Hutton, Meulbroek & Sloan (2001)](<https://doi.org/10.1016/s0304-405x(01)00056-3>), "Short-sellers, fundamental analysis, and stock returns," *JFE* 61(1):77–106. Verified.**

- Short sellers target stocks with low fundamentals-to-price ratios.
- The [OSAP signal documentation](https://github.com/OpenSourceAP/CrossSection/blob/master/SignalDoc.csv) lists this paper as the source of its ShortInterest signal. It rates the signal a "likely" predictor, with a 35 bp equal-weighted spread over the original 1976–1993 sample.

**[Boehmer, Huszar & Jordan (2010)](https://econpapers.repec.org/article/eeejfinec/v_3a96_3ay_3a2010_3ai_3a1_3ap_3a80-97.htm), "The good news in short interest," *JFE* 96(1):80–97. Verified.**

- Sample: NYSE, Amex and Nasdaq, 1988–2005.
- The abstract says heavily traded stocks with low short interest earn significant positive abnormal returns. The high-short-interest effect "can be transient and of debatable economic significance."
- Effect: figures here come from the 2009 [working paper](https://www.researchgate.net/publication/222669888_The_Good_News_in_Short_Interest), not the published tables. Lightly shorted portfolios earn four-factor alphas of about 1.3%/month equal-weighted and "approximately half that" value-weighted.
- Caveat: these portfolios have market betas of about 0.5 and load like small-cap value. [CXO Advisory](https://www.cxoadvisory.com/short-selling/long-play-when-shorts-are-away/)'s summary of the paper notes large caps are less likely to have very low short interest.

**[Julander (2014)](https://digitalcommons.usu.edu/gradreports/428/), Utah State University master's report. Verified (not refereed).**

- Replicates Boehmer–Huszar–Jordan for 2005–2013 and 2010–2013 with Fama-French three-factor alphas.
- The lowest-1% SIR portfolio earned an alpha of 1.72%/month in 2010–2013, with a beta of 0.37. The 99% portfolio was insignificant.
- There is no size split. Treat it as weak post-publication support for the long tilt.

**[Boehmer, Jones & Zhang (2008)](https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1540-6261.2008.01324.x), "Which shorts are informed?", *JF* 63(2):491–527. Verified.**

- Sample: proprietary NYSE order data, 2000–2004. This measures shorting flow, not short interest.
- Effect: heavily shorted stocks underperform lightly shorted ones by 1.16% over 20 trading days (15.6% annualized).
- Size, from the [working paper](https://business.columbia.edu/sites/default/files-efs/pubfiles/4054/Which%20Shorts%20are%20Informed.pdf): the effect appears in all five size quintiles. In the largest quintile it is 0.74–1.16%/month.
- The free proxy, FINRA's daily Reg SHO short-volume files, mixes market-maker hedging with informed shorting and is not equivalent.

**[Hanson & Sunderam (2014)](https://ideas.repec.org/a/oup/rfinst/v27y2014i4p1238-1286..html), *RFS* 27(4):1238–1286. Verified.** They infer from the cross-section of short interest that arbitrage capital in value and momentum grew from the late 1980s, and that this capital lowered strategy returns.

**[Rapach, Ringgenberg & Zhou (2016)](https://ideas.repec.org/a/eee/jfinec/v121y2016i1p46-65.html), *JFE* 121(1):46–65. Verified.**

- Aggregate short interest predicts the equity premium (annual R² 12.89% in sample, 13.24% out of sample, 1973–2014). This is a timing signal, not a stock-ranking signal.
- From the [paper](https://down.aefweb.net/WorkingPapers/w716.pdf): short-interest variance peaks in the sixth size decile (7.26) and falls to 1.05 in the largest.
- Critique: [Priestley (2019, SSRN 3384620)](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3384620) shows the predictability disappears if 2008 short-interest data is excluded.

**Market level:** [Nasdaq (Mackintosh, March 2022)](https://www.nasdaq.com/articles/short-interest-in-decline) reports median S&P 500 short interest of 1.6–2.9% over the prior decade. It peaked in March 2016 for all size groups. Large-cap short interest runs about half the mid- and small-cap level.

### Days to cover

**[Hong, Li, Ni, Scheinkman & Yan, "Days to Cover and Stock Returns," NBER WP 21166 (2015)](https://www.nber.org/papers/w21166). Rev. April 2016 [version](https://www.cicfconf.org/sites/default/files/paper_23.pdf) also checked. Verified as a working paper; no journal version found.**

- Data, from the [NBER PDF](https://www.nber.org/system/files/working_papers/w21166/w21166.pdf): exchange short interest for 1988–2008 (Amex 2005–2008 from Compustat) and Compustat for 2009–2012. Common stocks only.
- Effect: the low-minus-high DTC decile earns 1.19%/month equal-weighted (t = 6.67) and 0.67%/month value-weighted (t = 2.24). The 4- and 5-factor alphas are about 1.3% EW and about 0.70% VW.
- Robustness: results hold when stocks under $5 are excluded, and when turnover is averaged over prior months.
- Fee controls: DTC stays significant controlling for Markit fees (Fee1 from November 2006, Fee2 from October 2003) and for short interest divided by institutional ownership.
- Size: "the DTC premium is smaller when considering larger stocks." Dropping the bottom 20% of NYSE size, the 2016 version still reports a significant 0.79%/month spread. No test at S&P 500 or S&P 400 size was found.
- Risk: a −64% cumulative drawdown for the value-weighted strategy in August–October 2008, around the short-sale ban.
- Long-only use: treat DTC as a penalty and avoid high-DTC names, especially in the S&P 400.

## Changes in short interest and lending fees

Lending fees are the strongest stock-level shorting signal in the literature. Changes in public FINRA short interest have no dedicated verified study. The best evidence on shorting-demand shifts comes from small caps.

### Changes in short interest

I found no verified study of month-to-month changes in FINRA short interest alone.

**[Cohen, Diether & Malloy (2007)](https://ideas.repec.org/a/bla/jfinan/v62y2007i5p2061-2096.html), "Supply and demand shifts in the shorting market," *JF* 62(5):2061–2096. Verified.**

- Data, from the [Wiley text](https://onlinelibrary.wiley.com/doi/10.1111/j.1540-6261.2007.01269.x): loan fees and quantities from one large institutional lender, September 1999 to August 2003. Price ≥ $5.
- **Size caveat:** the tests use only stocks **below the NYSE median market cap**. The lender's large-cap programme was concentrated in 2002–2003.
- Effect: an outward shift in shorting demand predicts a −2.98% abnormal return the next month (t = −3.96). The paper finds no strong evidence that supply shifts predict returns.
- Building this signal needs lending data (fee plus quantity), not just short interest.

**[Prado, Saffi & Sturgess (2016)](https://doi.org/10.1093/rfs/hhw058), "Ownership Structure, Limits to Arbitrage, and Stock Returns: Evidence from Equity Lending Markets," *RFS* 29(12):3211–3244. Verified.**

- This replaces the original's untraced "conference paper" figure.
- With Markit data, August 2006 to December 2010, an outward demand shift predicts −0.469% the following week.
- The effect sits in stocks with concentrated institutional ownership: −0.475%/week, against −0.005% for low-concentration stocks.
- That is consistent with little effect in widely held large caps.

### Lending fees, utilization and short-selling risk (paid data)

**[Drechsler & Drechsler, "The Shorting Premium and Asset Pricing Anomalies," SSRN 2387099](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2387099). Verified as a working paper; no journal version found.**

- Effect: the cheap-minus-expensive-to-short portfolio earns 1.31%/month gross, 0.78% net of fees, with a 1.44% four-factor alpha.
- Eight large anomalies "effectively disappear within the 80% of stocks that have low fees."
- Implication: for most S&P 500 names, which are cheap to borrow, the fee mainly flags the few "special" stocks to avoid.

**[Engelberg, Reed & Ringgenberg (2018)](https://onlinelibrary.wiley.com/doi/abs/10.1111/jofi.12601), "Short-Selling Risk," *JF* 73(2):755–786. Verified.**

- Signal: predicted variance of loan fees. Markit data, July 2006 to December 2011.
- In the [working paper](https://uncipc.org/wp-content/uploads/2017/06/Reed_2018-11wp.pdf), the equal-weighted low-minus-high quintile earns 1.08%/month, and it is positive in every short-interest quintile (0.63–1.19%).

**[Engelberg, Evans, Leonard, Reed & Ringgenberg (2025)](https://pubsonline.informs.org/doi/10.1287/mnsc.2023.00152), "The Loan Fee Anomaly: A Short Seller's Best Ideas," *Management Science* 71(7):5529–5551. Verified.**

- Compared with 102 other anomalies, the loan fee has the highest monthly long-short return (4.01%) and Sharpe ratio (0.66).
- It "exhibits strong persistence throughout the sample."
- 42% of its outperformance is information not contained in other anomalies.

**[Muravyev, Pearson & Pollet (2022)](https://ideas.repec.org/a/bla/jfinan/v77y2022i3p1787-1828.html), "Is There a Risk Premium in the Stock Lending Market? Evidence from Equity Options," *JF* 77(3):1787–1828. Verified.**

- The abstract finds the borrow-fee risk premium "small", and finds that fee risk does not predict fee-adjusted returns.
- An earlier [2017 version](https://jhfinance.web.unc.edu/wp-content/uploads/sites/12369/2016/11/2017JH_MuravyevPearsonPollet.pdf) (July 2006 to December 2013) estimates the premium within a fraction of a percent a year of zero, including for hard-to-borrow stocks.
- The same authors' [options working paper](https://fmai.memberclicks.net/assets/docs/Derivatives2022/MuravyevPearsonPollet.pdf) uses Markit's buy-side "IndicativeFee". That fee is higher than the lender-side fee and is most commonly 0.375% a year. Sorting on it "delivers only modest risk- and fee-adjusted returns."

**Vendor evidence (S&P Global Market Intelligence, not peer reviewed):**

- [May 2023 study](https://cdn.ihsmarkit.com/www/pdf/0923/Securities-Finance-Research---Using-Bond-to-Equity-Short-Interest-to-Enhance-Signal-in-Equity-Short-Interest.pdf):
  - Universe and method: about 1,570 US large caps (at or above median market cap), January 2008 to February 2023. Top vs bottom 10%, equal-weighted, outliers removed, 2-day data lag.
  - Long-short: the best custom combination earned about 9.6% a year (IR 0.8). The paper says this is 10% above equity utilization alone, which implies about 0.73 for utilization.
  - **Long-only:** composite IR 0.46, against 0.30 for equity utilization.
- [Bond-linked study](https://www.spglobal.com/content/dam/spglobal/mi/en/documents/secure/Securities-Finance-Research-Bond-Linked-Equity-Factors-Enhance-Signal-in-Equity-Short-Interest.pdf) and [October 2023 summary](https://cdn.ihsmarkit.com/www/pdf/0124/Securities-Finance---Summary-of-Research-Papers---Oct-2023.pdf):
  - Universe and method: about 1,100 US large caps, April 2015 to July 2023. Top vs bottom 30%, equal-weighted, outliers removed.
  - Result: the Active Utilization + Bond Value Divergence composite earned about 8.2% a year (IR 0.9). Bond Value Divergence, a bond-market factor, was the better long-side selector.
  - Negative Sentiment factor (January 2008 to June 2023): long-side and short-side IRs of about 1.0 or more. It failed in sharp rallies (March–May 2009, Q2 2020).
- [2019 factor study](https://www.spglobal.com/content/dam/spglobal/mi/en/documents/products/MI_1119_SPI-Securities-Finance-Summary-Internal-Research-Papers.pdf), July 2009 to May 2019:
  - Short interest, utilization and indicator factors were negatively related to forward returns in both the Russell 1000 and the Russell 2000.
  - The [Russell 2000 report](https://cdn.ihsmarkit.com/www/pdf/0321/MSF-Factor-Performance_R2K_v2_1.pdf) gives mean ICs of −0.031 for short interest, −0.023 for days to cover, −0.048 for utilization and −0.053 for active utilization. There, the utilization factors beat the vendor's short-interest and days-to-cover factors.
- [Markit commentary (20 April 2015)](https://cdn.ihs.com/www/blog/commentary/pdf/Short-sellers-ride-out-recent-market-highs.pdf): over the prior five years, the most expensive-to-borrow 10% of US large caps underperformed by a cumulative 18.5%, against more than 90% for small caps.

## Options signals

Options signals predict returns mainly through decile 10, which is mostly hard-to-borrow stocks. So they add little to a long-only large/mid-cap book. The call-put IV spread is the one exception still under debate.

### Implied-volatility smirk

**[Xing, Zhang & Zhao (2010)](https://ideas.repec.org/a/cup/jfinqa/v45y2010i03p641-662_00.html), *JFQA* 45(3):641–662. Verified.**

- Sample, from the [author's final draft](http://www.ruf.rice.edu/%7Eyxing/option-skew-FINAL.pdf): OptionMetrics, January 1996 to December 2005. Stocks above $5; about 840 firms a week.
- Effect: steepest-smirk stocks underperform the least-pronounced by 10.9% a year, risk-adjusted. The predictability lasts at least 6 months.

**[Muravyev, Pearson & Pollet (2025)](https://ideas.repec.org/a/eee/jfinec/v172y2025ics0304405x25001618.html), "Why does options market information predict stock returns?", *JFE* 172, 104153. Verified.**

- Implied volatilities embed the stock borrow fee. Predictability from IV spread and skew "decreases by at least two-thirds if high-fee stocks are excluded."
- [2022 working paper](https://fmai.memberclicks.net/assets/docs/Derivatives2022/MuravyevPearsonPollet.pdf): Markit buy-side fees, July 2006 to August 2015.
  - High-fee stocks (fee above 1% a year) are about 7% of observations, concentrated in decile 10.
  - Spread-sorted decile 10 earns −0.67%/month; deciles 1–8 are all near zero. There is no meaningful long-side abnormal return.

**[Li & Wang (arXiv 2608.26115, dated May 2026)](https://arxiv.org/abs/2608.26115), "Option-Implied Signals and Crash Risk," 2015–2026. Verified as an unrefereed preprint.**

- The next-month smirk coefficient falls from −0.023 (t = −5.5) in 2015–2019 to −0.006 (t = −1.5) in 2023–2026. It turns positive at three months.
- The Cremers–Weinbaum IV spread and a risk-neutral skewness measure "remain significant in every regime and specification."
- The sample spans 10,026 underlyings, not just large caps, and the paper does not adjust for borrow fees.

### Call-put implied-volatility spread

**[Cremers & Weinbaum (2010)](https://ideas.repec.org/a/cup/jfinqa/v45y2010i02p335-367_00.html), "Deviations from Put-Call Parity and Stock Return Predictability," *JFQA* 45(2):335–367. Verified.**

- Sample, from the [SSRN draft](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=968237): OptionMetrics, January 1996 to December 2005.
- Effect: stocks with relatively expensive calls beat those with expensive puts by 50 bp/week. Both legs show abnormal returns.
- The authors say rebate rates confirm the result is not driven by hard-to-borrow stocks. "The degree of predictability decreases over the sample period."
- Closing-price caveat: they note, citing Battalio & Schultz, that non-synchronous closing prices can create apparent parity violations. They handle this by starting returns at the next day's open.
- Disputed by Muravyev, Pearson & Pollet (2025) using daily Markit fees.

**[Battalio & Schultz (2006)](https://ideas.repec.org/a/bla/jfinan/v61y2006i5p2071-2102.html), "Options and the Bubble," *JF* 61(5):2071–2102. Verified.** With intraday data from the 1999–2000 internet bubble, they find almost no divergence between synthetic and actual stock prices. This replaces the original's untraceable "SCIRP" stale-price study.

**[Bali & Hovakimian (2009)](https://ideas.repec.org/a/inm/ormnsc/v55y2009i11p1797-1812.html), "Volatility Spreads and Expected Stock Returns," *Management Science* 55(11):1797–1812. Verified.** Cited here only for direction: returns relate positively to the call-put IV spread and negatively to the realized-minus-implied spread.

**[An, Ang, Bali & Cakici (2014)](https://ideas.repec.org/a/bla/jfinan/v69y2014i5p2279-2337.html), "The Joint Cross Section of Stocks and Options," *JF* 69(5):2279–2337. Verified.** Large monthly increases in call (put) IV predict high (low) returns. The decile spread is about 1%/month and persists up to six months.

### Put-call volume ratios

**[Pan & Poteshman (2006)](https://econpapers.repec.org/RePEc:oup:rfinst:v:19:y:2006:i:3:p:871-908), *RFS* 19(3):871–908. Verified.**

- Data, from the [author PDF](https://www.mit.edu/~junpan/volume.pdf): CBOE open-buy volume, January 1990 to December 2001. 91 to 359 stocks a day.
- Effect: low-ratio stocks beat high-ratio stocks by more than 40 bp the next day and more than 1% over the next week.
- The source is nonpublic information.

**[Blau, Nguyen & Whitby (2014)](https://epublications.marquette.edu/fin_fac/92), "The Information Content of Option Ratios," *Journal of Banking & Finance* 43:179–187. Verified.**

- Sample: OptionMetrics, 1996–2012.
- Unsigned P/C ratios predict next-day returns, but "the return predictability in P/C ratios is fleeting."
- O/S predicts negative returns at daily, weekly and monthly horizons.

### Option volume relative to stock volume

**[Roll, Schwartz & Subrahmanyam (2010)](https://ideas.repec.org/a/eee/jfinec/v96y2010i1p1-17.html), "O/S: The relative trading activity in options and stock," *JFE* 96(1):1–17. Verified.** Defines O/S and links it to informed trading before earnings.

**[Johnson & So (2012)](https://econpapers.repec.org/RePEc:eee:jfinec:v:106:y:2012:i:2:p:262-286), "The option to stock volume ratio and future returns," *JFE* 106(2):262–286. Verified.** The lowest O/S decile beats the highest by 0.34% per week (19.3% annualized). O/S is stronger when short-sale costs are high.

**[Ge, Lin & Pearson (2016)](https://ideas.repec.org/a/eee/jfinec/v120y2016i3p601-622.html), *JFE* 120(3):601–622. Verified.** Signed volume shows embedded leverage is the main channel. Opening call purchases are the strongest predictor.

**Muravyev, Pearson & Pollet (2022 working paper):** net of fees, the decile 10 minus decile 1 O/S portfolio earns −0.06%/month (t = −0.5). Low-fee stocks show no significant effect. So Blau et al.'s monthly O/S predictability does not survive borrow costs. (The paper's introduction and its table text give slightly different decile figures.)

## Disagreements and behaviour since 2010

The main splits are over how the portfolios are weighted and over who carries the information: short sellers or option traders. Since 2010 the evidence points to smaller but non-zero effects.

### Where studies disagree

- **Equal- vs value-weighting.** Asquith–Pathak–Ritter find no reliable value-weighted effect from short-interest levels. Boehmer–Jones–Zhang find shorting flow works even in the largest size quintile. Hong et al. fall in between: days to cover is significant value-weighted, but smaller.
- **Options vs borrow fees.** Cremers–Weinbaum, Xing–Zhang–Zhao and Pan–Poteshman say informed traders prefer options. Muravyev–Pearson–Pollet say the option signals mechanically embed the borrow fee. Ge–Lin–Pearson point to leverage instead. The Li–Wang preprint finds the IV spread still significant through 2026, but it does not control for fees.
- **Net-of-fee profits.** Drechsler & Drechsler find 0.78%/month net of fees. Muravyev–Pearson–Pollet, using buy-side fees, find only modest fee-adjusted returns. For a long-only investor this matters little: you pay no fee, but you also cannot earn the short-leg return.
- **Risk premium vs mispricing.** Engelberg–Reed–Ringgenberg treat fee risk as a limit to arbitrage. Muravyev–Pearson–Pollet (2022) find the fee-risk premium small.
- **Aggregate short interest.** Rapach et al. report strong market-level predictability. Priestley shows it disappears without 2008.

### Since 2010

- **General decay.** [McLean & Pontiff (2016)](https://onlinelibrary.wiley.com/doi/abs/10.1111/jofi.12365), *JF* 71(1):5–31: across 97 predictors, returns are 26% lower out of sample and 58% lower after publication.
- **Weighting and costs.** [Chen & Zimmermann (2022)](https://doi.org/10.1561/104.00000112), *Critical Finance Review* 11(2):207–264, confirm the decay but find returns stay positive. Value-weighting or a size screen cuts mean returns by about one-third ([FEDS version](https://www.federalreserve.gov/econres/feds/files/2021-037pap.pdf)).
- **Net of trading costs.** [Chen & Velikov (2023)](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/zeroing-in-on-the-expected-returns-of-anomalies/945133D5A3ECEEAF466AEE91551FD225), *JFQA* 58(3):968–1004: net of spreads, post-publication effects and modern trading, the average anomaly earns about 4 bp/month.
- **Value-weighted replication.** [Hou, Xue & Zhang (2020)](https://ideas.repec.org/a/oup/rfinst/v33y2020i5p2019-2133..html), *RFS* 33(5):2019–2133: with NYSE breakpoints and value weights, 65% of 452 anomalies fail at |t| ≥ 1.96. In the trading-frictions category, 102 of 106 fail.
- **Bayesian replication.** [Jensen, Kelly & Pedersen (2023)](https://onlinelibrary.wiley.com/doi/full/10.1111/jofi.13249), *JF* 78(5):2465–2518: 82.4% of factors replicate (CAPM alpha, Bayesian). None of their 13 themes is a short-selling or options theme. So their verdict does not speak directly to these signals.
- **Short-interest levels.**
  - Hong et al.: mean short ratio peaked at about 5.5% in 2008 and fell to about 4% by 2012.
  - Goldman's [Top of Mind issue 96 (25 February 2021)](https://www.goldmansachs.com/pdfs/insights/pages/gs-research/the-short-and-long-of-recent-volatility-f/report.pdf) put median S&P 500 short interest at 1.5% of market cap at the start of 2021. That was the lowest in at least 25 years.
  - Press reports of Goldman research in June and September 2026 put it at 3.2%, the highest since 2008 ([CNN](https://www.cnn.com/2026/07/23/business/short-selling-investing-wall-street), [Seeking Alpha](https://seekingalpha.com/news/4638686-sp-500-short-interest-surges-as-bearish-bets-hit-decade-highs)). The Goldman note itself was not seen; see the last section.
- **Options.** Cremers–Weinbaum already saw decay within 1996–2005. The Li–Wang preprint finds the smirk insignificant in 2023–2026 but the IV spread still significant.
- **Lending.** S&P Global reports its Negative Sentiment factor was stronger in the most recent 2.5 years (to mid-2023) than over 2008–2020.
- **Squeeze events.** Days-to-cover strategies lost 64% around the 2008 ban. Goldman's most-shorted basket rallied 98% in the three months to late January 2021.

## Data and point-in-time construction

Short interest, short volume, fails, shares outstanding and 13F holdings are free. Lending fees, implied volatilities and signed option volume are paid.

| Data | Source and cost | Point-in-time notes |
| --- | --- | --- |
| Short interest | [FINRA](https://www.finra.org/filing-reporting/regulatory-filing-systems/short-interest) Rule 4560, **free**, twice monthly | Members report by the second business day after settlement. FINRA publishes 7 business days after settlement ([Federal Register](https://www.federalregister.gov/documents/2026/05/18/2026-09864/self-regulatory-organizations-financial-industry-regulatory-authority-inc-notice-of-filing-of-a)). Index each value to its publication date. The weekly-reporting filing [SR-FINRA-2026-012](https://www.finra.org/rules-guidance/rule-filings/sr-finra-2026-012) was **withdrawn on 5 August 2026** ([SEC list](https://www.sec.gov/rules-regulations/self-regulatory-organization-rulemaking/finra?file_number=&order=field_publish_date&page=2&release_number=&sort=desc)), so the twice-monthly schedule stands. |
| Pre-FINRA short-interest history | Exchange files; Compustat short interest (paid). Compustat covers NYSE-Amex from 1976 and Nasdaq from 2003 (Hong et al.); Rapach et al. use it from January 1973 | History is fragmented. Split-adjusted and unadjusted versions exist. |
| Daily short-sale volume | FINRA Reg SHO daily files, **free** | Flow, not positions. Inflated by market-maker shorting. |
| Fails-to-deliver | SEC FTD data, **free** | Noisy; useful mainly as a hard-to-borrow flag. |
| Large short positions | SEC Rule 13f-2 / Form SHO | **Not available yet.** Compliance is exempted until 2 January 2028, with the first Form SHO due 14 February 2028. Rule 10c-1a lending-data dissemination is set for 29 March 2029, after the Fifth Circuit's 25 August 2025 remand ([Federal Register](https://www.federalregister.gov/documents/2025/12/08/2025-22158/order-granting-temporary-exemptive-relief-pursuant-to-sections-13f3-and-36a1-of-the-securities)). |
| Shares outstanding / float | SEC EDGAR XBRL cover-page counts, **free**; CRSP (paid) | Use shares outstanding unless you have point-in-time float. Lag filing values to the filing date. |
| Institutional ownership | 13F filings on EDGAR, **free** | 45-day lag after quarter end; use the filing date. |
| Lending fees, utilization, supply | S&P Global Securities Finance (formerly Markit), **paid** | Vendor states history from 2002; daily from 28 June 2006. Use the buy-side indicative fee, most commonly 0.375% a year (Muravyev–Pearson–Pollet). The vendor applies a 2-business-day lag. |
| Implied volatilities, option volume | OptionMetrics IvyDB via WRDS (paid, from 1996); OPRA/CBOE (paid) | IVs embed the borrow fee. Skip a day between signal and holding period, because closing prices are non-synchronous. |
| Signed open-buy option volume | CBOE / Nasdaq ISE open-close data, **paid** | Needed for Pan–Poteshman. Unsigned P/C ratios predict only at short horizons (Blau et al.). |
| Index membership | S&P constituent history (paid via S&P, CRSP or Compustat) | Score only stocks that were members on each rebalance date. |

**Build rules**

1. On each month-end rebalance date, use the latest FINRA short interest whose *publication* date is on or before that date.
2. Compute turnover for DTC from trading days up to the rebalance date. Hong et al. find similar results with prior-month turnover.
3. Rank within the S&P 500 and the S&P 400 separately, and within sector.
4. Use high fee or high utilization as an exclusion flag, not a linear score.
5. Stress-test the squeeze periods: Q4 2008, March–May 2009, Q2 2020 and January 2021.

## Recommendations and ranked signals

Build days to cover from free FINRA data first. Add lending utilization if you can pay for one dataset. Leave options signals for a later test.

1. **Days to cover (or SIR) as a penalty,** ranked within each index and sector. Expect a small effect in the S&P 500 and a larger one in the S&P 400. Cap its weight, because squeezes reverse it sharply.
2. **A mild tilt toward liquid, lightly shorted names,** following Boehmer–Huszar–Jordan and Julander. Check that it is not just a small-value tilt in disguise.
3. **If you buy one dataset, buy lending data rather than options data.** It is the only signal with a reported long-only large-cap result: IR 0.30–0.46, vendor-reported.
4. **Options:** if you already have OptionMetrics, test the call-put IV spread first, on low-fee stocks only. Test the change in IV (An et al.) second.
5. **Validate from 2010 onward** on value-weighted, member-only portfolios. Report the long-leg excess return against the index separately from the long-short spread.

| Rank | Signal | Evidence | Large caps? | Mid caps? | Data needed |
| --- | --- | --- | --- | --- | --- |
| 1 | Lending fee / utilization | Strong (Drechsler; Loan Fee Anomaly, persistent through its sample) | Mixed: few specials; vendor long-only IR 0.30–0.46 (unaudited) | Probably yes; no peer-reviewed mid-cap split | Paid: S&P Global Securities Finance |
| 2 | Days to cover | Strong (EW 1.19%, VW 0.67%/month, 1988–2012; survives fee controls; working paper) | Weaker; still 0.79%/month after dropping the bottom 20% | Likely; not tested separately | Free: FINRA + volume + shares outstanding |
| 3 | Short interest ratio (low SIR = long tilt) | Mixed: EW strong, VW insignificant (APR); positive long leg (BHJ; Julander 2005–2013) | Weak for SI level; shorting *flow* works in the top size quintile (BJZ) | Plausible; most SI variance sits here (RRZ) | Free: FINRA + EDGAR |
| 4 | Call-put IV spread | Mixed: decayed in sample; at least 2/3 explained by fees (MPP); significant 2015–2026 in one preprint | Weak | Weak | Paid: OptionMetrics (+ fees to purge) |
| 5 | Change in call/put IV | Mixed: one main paper, about 1%/month | Not established | Not established | Paid: OptionMetrics |
| 6 | IV smirk | Mixed to weak: insignificant 2023–2026 (preprint) | Weak / none recently | Weak | Paid: OptionMetrics |
| 7 | Change in short interest / shorting demand | Weak for FINRA-only changes; lending-data demand shifts work in small caps (CDM, below NYSE median) and concentrated-ownership stocks (PSS) | Not established | Not established | Free FINRA; paid lending data for demand shifts |
| 8 | Option-to-stock volume | Weak for long-only: monthly predictability (Blau) disappears net of fees (−0.06%/month, MPP) | No | No | Paid or low-cost option volume |
| 9 | Put-call volume ratio | Strong at day/week horizons with signed data; unsigned predictability is fleeting (Blau) | Not at a monthly horizon | Not at a monthly horizon | Paid: CBOE/ISE open-close |

No study found tests these signals within S&P 500 or S&P 400 membership after 2010. The large/mid-cap columns are inferred from value-weighted results, size splits and vendor backtests.

## References and verification status

Every reference was looked up in two passes on 4 December 2026, using Exa search and fetches of publisher, RePEc, NBER, SSRN, arXiv, author and repository pages. "Real" means title, first author and year match a record. "Claims" covers the numbers this review attributes to the source.

| Reference | Real | Claims | Note |
| --- | --- | --- | --- |
| Asquith, Pathak & Ritter 2005, JFE 78(2) | verified | supported | 215/39 bp and 5.0% confirmed |
| Dechow, Hutton, Meulbroek & Sloan 2001, JFE 61(1) | verified | supported | OSAP attribution confirmed |
| Boehmer, Huszar & Jordan 2010, JFE 96(1) | verified | supported (WP figures) | Published tables not seen; see last section |
| Julander 2014, Utah State master's report | verified | supported | Not refereed |
| Boehmer, Jones & Zhang 2008, JF 63(2) | verified | supported | Large-cap quintile 0.74–1.16%/month |
| Hanson & Sunderam 2014, RFS 27(4) | verified | supported | Abstract |
| Rapach, Ringgenberg & Zhou 2016, JFE 121(1) | verified | supported | Mid-cap variance confirmed |
| Priestley 2019, SSRN 3384620 | verified | supported | Depends on 2008 |
| Hong, Li, Ni, Scheinkman & Yan 2015, NBER w21166 | verified (WP) | supported | Data sources and fee controls confirmed; $3 filter dropped |
| Cohen, Diether & Malloy 2007, JF 62(5) | verified | supported | Sept 1999–Aug 2003; below-median stocks only |
| Prado, Saffi & Sturgess 2016, RFS 29(12) | verified | supported | Replaces untraced conference figure |
| Drechsler & Drechsler, SSRN 2387099 | verified (WP) | supported | Abstract |
| Engelberg, Reed & Ringgenberg 2018, JF 73(2) | verified | supported | 1.08%/month EW (WP) |
| Engelberg, Evans, Leonard, Reed & Ringgenberg 2025, Mgmt Sci 71(7) | verified | supported | Abstract |
| Muravyev, Pearson & Pollet 2022, JF 77(3) | verified | supported (narrowed) | Specific bp figures moved to last section |
| Muravyev, Pearson & Pollet 2025, JFE 172 | verified | supported | WP sample Jul 2006–Aug 2015 |
| Xing, Zhang & Zhao 2010, JFQA 45(3) | verified | supported | 1996–2005 confirmed |
| Li & Wang 2026, arXiv 2608.26115 | verified (preprint) | supported | Unrefereed |
| Cremers & Weinbaum 2010, JFQA 45(2) | verified | supported | 1996–2005 confirmed |
| Battalio & Schultz 2006, JF 61(5) | verified | supported | Replaces "SCIRP" study |
| Bali & Hovakimian 2009, Mgmt Sci 55(11) | verified | supported | Direction only |
| An, Ang, Bali & Cakici 2014, JF 69(5) | verified | supported | Abstract |
| Pan & Poteshman 2006, RFS 19(3) | verified | supported | 1990–2001 confirmed |
| Blau, Nguyen & Whitby 2014, JBF 43 | verified | supported | "Fleeting" confirmed |
| Roll, Schwartz & Subrahmanyam 2010, JFE 96(1) | verified | supported | Definition |
| Johnson & So 2012, JFE 106(2) | verified | supported | 0.34%/week |
| Ge, Lin & Pearson 2016, JFE 120(3) | verified | supported | Abstract |
| McLean & Pontiff 2016, JF 71(1):5–31 | verified | supported | 26%/58% |
| Hou, Xue & Zhang 2020, RFS 33(5) | verified | supported | 102 of 106 |
| Jensen, Kelly & Pedersen 2023, JF 78(5) | verified | supported (narrowed) | Theme claim only |
| Chen & Zimmermann 2022, CFR 11(2) | verified | supported | One-third cut |
| Chen & Velikov 2023, JFQA 58(3) | verified | supported | 4 bp/month |
| S&P Global papers (May 2023, Sept/Oct 2023, 2019) | verified | supported | Vendor; unaudited |
| Markit commentary, 20 April 2015 | verified | supported | 18.5% vs over 90% |
| Nasdaq, Mackintosh, March 2022 | verified | supported |  |
| Goldman Sachs Top of Mind 96, Feb 2021 | verified | supported | Kostin quote |
| FINRA SR-FINRA-2026-012 | verified | supported | Withdrawn 5 August 2026 |
| SEC Form SHO exemptive order, Dec 2025 | verified | supported | Federal Register |

## Unverified: do not rely on without checking

Each item below is something the review or the original report relied on that could not be confirmed from a primary source. The report either narrows the claim or no longer depends on the item.

- **Boehmer, Huszar & Jordan (2010), published JFE alpha tables.** Claim: lightly shorted portfolios earn about 1.3–1.4%/month EW and about 0.5–0.65%/month VW. Tried: the EconPapers and ScienceDirect abstracts (tables paywalled), SSRN 1405511 (working paper), ResearchGate WP and CXO. The report quotes only the working-paper figures.
- **Muravyev, Pearson & Pollet (2022, JF), specific figures.** Claims: fee-risk premium of 31 bp a year mean and 28 bp median (19/23 bp for fees above 1%). Also a 1.4%/month gross fee-sort return and a 20–30% prime-broker markup. Tried: Wiley abstract, SSRN 2799315 page, the 2017 working paper (which gives different, near-zero estimates) and the authors' 2022 options paper. The report now says only that the premium is small.
- **Hong et al., $3 minimum price filter.** Claim: the sample excludes stocks under $3. Tried: the NBER PDF data section and the 2016 revision; only a $5 robustness test was found. Dropped from the report.
- **Goldman Sachs 2026 notes, median S&P 500 short interest of 3.2% of market cap.** Tried: goldmansachs.com (client-only), CNN, Seeking Alpha, a MarketWatch-sourced write-up and TradingKey. One report calls it share of index capitalization rather than the median stock. The report cites it as press-reported.
- **Jensen, Kelly & Pedersen, individual factors.** Claim: none of the 153 characteristics uses short interest or option data. Tried: the JF paper's Section II and jkpfactors.com. The factor list is in an XLSX and an Internet Appendix that were not opened. The report claims only that no theme covers these signals.
- **Original report: "a later conference paper" in which a 3.27%/month demand-shift return falls to 0.37% after costs.** Tried: the AEA 2014 PDF from the original's source list. That is Prado, Saffi & Sturgess, and the figure is not in it; no other author or title was given. Replaced with Prado, Saffi & Sturgess (RFS 2016).
- **Original report: unnamed "SCIRP" study arguing that parity deviations reflect stale closing prices.** Tried: the SCIRP page, which is a reference listing, not a paper record. Replaced with Battalio & Schultz (2006), as cited by Cremers & Weinbaum.
- **Original report: Cardano Capital Substack post on the Goldman 3.2% figure.** Not opened in either pass. Replaced with press reports.
- **Chen–Zimmermann signal-level returns (ShortInterest, skew1, OptionVolume1, CPVolSpread).** Not a claim in the report, but the post-2010 analysis needs them. The OSAP return files were not downloaded. Pull them before relying on post-publication estimates for these signals.
