# Corporate Investment and Financing Signals — Literature Review (citation-checked)

Dec 3, 2026 · @delta

## Citation check: what changed

All 39 academic works cited here exist. Four had wrong or missing metadata and three were misread in the first version; all are fixed below. On 3 December 2026 I looked up every work on its publisher, RePEc, SSRN, NBER or Cambridge Core page. I also checked the main figures against the full texts of Hou, Xue and Zhang (2020), Jensen, Kelly and Pedersen (2023), McLean and Pontiff (2016) and the buyback working papers.

Corrections made in this version:

1. **Lipson, Mortal and Schill (2011) were misread.** Their abstract says the asset growth effect is *pervasive* and that contrary evidence comes from specification choices. The effect is absent only in low idiosyncratic-volatility firms. They side with Cooper, Gulen and Schill on size, not against them.
2. **INSEAD WP 2016/34 has a different title and confirmed authors.** It is "Volatility and the Buyback Anomaly" by Evgeniou, Junqué de Fortuny, Nassuphis and Vermaelen. The four-year figure is 12.92% (t = 12.72), not 12.90% (t = 12.70). The title used before belongs to their February 2016 draft. The paper also finds value-weighting makes the alphas insignificant.
3. **Manconi, Peyer and Vermaelen is now dated and placed.** The published title is "Are Buybacks Good for Long-Term Shareholder Value? Evidence from Buybacks around the World", in the *Journal of Financial and Quantitative Analysis* (online September 2018). The "only in the U.S." line also names takeover risk, not efficiency alone.
4. **The "Ig, investment growth (Xie 2001)" attribution is a mismatch.** Xie (2001) is "The mispricing of abnormal accruals" (*Accounting Review*). Hou, Xue and Zhang also cite Xing (2008, *RFS*), the investment-growth paper. Xing (2008) is the paper that defines investment growth, so the report now credits Xing. How Hou, Xue and Zhang label the row is listed under Unverified.
5. **Michaely, Thaler and Womack's sample was misstated.** It is 561 initiations and 887 omissions, 1964–1988.
6. **The Mitchell and Stafford quote was right after all.** My first-pass "correction" relied on a web page with different wording. The published abstract says "virtually no evidence of reliable abnormal performance", so the original quote stands.
7. **The R&D-to-sales result was overstated.** Chan, Lakonishok and Sougiannis find little raw-return relation, but report a 3.25%-a-year spread after size and book-to-market adjustment. The Hou, Xue and Zhang replication is insignificant.
8. **Authorship of NBER WP 22894 is now confirmed** as Linnainmaa and Roberts.

Also added: Gray and Johnson (2011) now read (Australia, effect present in big stocks). The unnamed international R&D study is named (Hou, Hsu, Wang, Watanabe and Xu, 2022). Cakici and Zaremba (2021) and Man Group's "Questioning Quality" are now identified. Fama (1998) is verified directly.

**Second pass (3 December 2026).** I re-checked every flagged item against the journal page, SSRN, NBER, the authors' own pages or the full text. These are now verified and restored, with sources:

- Rau and Vermaelen's figures
- Moeller et al.'s 2.24 points (NBER version)
- Titman, Wei and Xie's 0.168% a month
- the quarterly R&D-to-market 1.12%
- Fu and Huang's post-2003 figures
- the CFA Institute observation on CMA since 2013
- Hou, Xue and Zhang's 73.7% and 68.4% replication rates
- Pontiff and Woodgate's sample
- Hou, Hsu, Wang, Watanabe and Xu's size results
- Lev and Sougiannis's findings
- the XBRL phase-in dates and journal volumes

What I still could not verify is in the last section, "Unverified: do not rely on without checking".

## Bottom line

Net share issuance is the only signal here with strong evidence in big US stocks. Asset growth is real but smaller than first reported, and studies disagree on whether it works in big stocks. Event signals (buyback announcements, dividend events, acquirer status) are weak once returns are value-weighted.

- **Core signal: net share issuance.** Fama and French (2008) find it in micro, small and big stocks. Hou, Xue and Zhang (2020) report −0.64% a month (t = 4.47) with NYSE breakpoints and value weights, 1967–2016.
- **Secondary tilt: asset growth.** Cooper, Gulen and Schill (2008) report −1.05% a month value-weighted; Hou, Xue and Zhang cut it to −0.44% (t = 2.89). Fama and French (2008) find it absent in big stocks. Lipson, Mortal and Schill (2011) and Gray and Johnson (2011, Australia) find it in large stocks too. CMA earned −0.3% a year from January 2007 to May 2026 (third-party calculation on French data). Weight it modestly, more in mid caps than large.
- **Event signals: weak.** Long-run drift after buybacks, dividend initiations and acquisitions shrinks or vanishes with value-weighting, calendar-time methods or post-2003 US data.
- **Data.** Every core input can be built point in time from free SEC EDGAR XBRL data from 2009. Earlier backtests need CRSP and Compustat.

## Reading the size evidence for the S&P 500 and S&P 400

Academic "big" stocks are the closest proxy for the S&P 500, and "small" (non-micro) plus the bottom of "big" is the closest proxy for the S&P 400. Microcap results do not apply to your universe.

| Source | Microcap | Small | Big | Breakpoints |
| --- | --- | --- | --- | --- |
| [Fama and French (2008)](https://repec.udesa.edu.ar/pub/Finanzas/Journals/Journal%20of%20Finance/63/4/4.pdf) | below NYSE 20th pct | NYSE 20th–50th | above NYSE median | $610m and $2.3bn, June 2005 |
| [Hou, Xue and Zhang (2020)](https://global-q.org/uploads/1/2/2/6/122679606/houxuezhang2020rfs.pdf) | below NYSE 20th pct | NYSE 20th–50th | above NYSE median | $724m and $2.6bn, end 2016 |
| [Jensen, Kelly and Pedersen (2023)](https://research-api.cbs.dk/ws/portalfiles/portal/95651880/theis_ingerslev_jensen_et_al_is_there_a_replication_crisis_in_finance_publishersversion.pdf) | micro 1st–20th, nano below 1st | NYSE 20th–50th | large 50th–80th, mega top 20% | NYSE percentiles |

Fama and French note that their "big" group spans both megacaps and midcaps. So a "big" result mixes S&P 500 and upper S&P 400 names.

Microcaps are 60.7% of firms but only 3.21% of market cap in Hou, Xue and Zhang's sample. Their OLS short portfolio puts 62.1% of its weight on microcaps, against 3.6% under weighted least squares.

Terms used below: VW = value-weighted; EW = equal-weighted; NYSE-VW = NYSE breakpoints with value weights; FM-WLS = Fama-MacBeth slopes weighted by market cap. FM-WLS is the closest thing these papers offer to a cap-weighted information coefficient; few report rank ICs. "Original sample" means Hou, Xue and Zhang's NYSE-VW result over the original study's shorter period.

## 1. Asset growth and the investment factor

Asset growth predicts lower returns, but the big-stock spread is less than half the original estimate, and the large-cap evidence is disputed.

**Definitions.** Cooper, Gulen and Schill: total-asset growth at fiscal year-end t−1, used from July of year t.

```latex
AG_t = \frac{AT_{t-1}}{AT_{t-2}} - 1
```

`AG_t = \frac{AT_{t-1}}{AT_{t-2}} - 1`

Fama and French (2008): log growth in assets *per split-adjusted share*. This strips out growth paid for with new shares.

```latex
dA/A_t = \ln\left(\frac{AT_{t-1}/S_{t-1}}{AT_{t-2}/S_{t-2}}\right)
```

`dA/A_t = \ln\left(\frac{AT_{t-1}/S_{t-1}}{AT_{t-2}/S_{t-2}}\right)`

The q-factor and CMA use the same investment-to-assets idea, sorted each June.

**[Cooper, Gulen and Schill (2008)](https://onlinelibrary.wiley.com/doi/10.1111/j.1540-6261.2008.01370.x), *Journal of Finance* 63(4): 1609–1651.**

- Sample: US NYSE, Amex and Nasdaq stocks, annual sorts (the sample period is listed under Unverified).
- Effect: −1.05% a month (t = −5.04) VW and −1.73% (t = −8.45) EW, as quoted by Hou, Xue and Zhang. The abstract says asset growth keeps its forecasting power "even on large capitalization stocks".
- Replication (Hou, Xue and Zhang 2020, to 2016): NYSE-VW −0.44% (t = 2.89); all-stock VW −0.56% (t = 3.4); NYSE-EW −1.02% (t = 6.91); original sample −0.57% (t = 3.03); FM-WLS −0.18 (t = 2.91). Hou, Xue and Zhang list it among anomalies much smaller than first reported.

**[Fama and French (2008)](https://econpapers.repec.org/article/blajfinan/v_3a63_3ay_3a2008_3ai_3a4_3ap_3a1653-1678.htm), "Dissecting Anomalies", *Journal of Finance* 63(4): 1653–1678.**

- Sample: US stocks, June 1963 to 2005, run separately for micro, small and big stocks.
- Finding: an asset growth anomaly in microcaps and small stocks, "absent for big stocks". They use the per-share measure above, so part of the gap with Cooper, Gulen and Schill is a definition gap.

**[Lipson, Mortal and Schill (2011)](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/abs/on-the-scope-and-drivers-of-the-asset-growth-effect/B8CFCF68A82E273E979221EF26A77096), *JFQA* 46(6): 1651–1682.** *Corrected.*

- Finding: the effect is pervasive, and contrary evidence comes from specification choices. The plain change in total assets largely subsumes other growth measures.
- Drivers: the effect is tied to idiosyncratic volatility and absent in low-volatility firms. It is concentrated around earnings announcements. They read this as mispricing that arbitrage costs let persist.
- For you: low-volatility S&P 500 names are where the effect should be weakest, even though the authors reject a small-firm-only view.

**[Gray and Johnson (2011)](https://ideas.repec.org/a/eee/jbfina/v35y2011i3p670-680.html), *Journal of Banking & Finance* 35(3): 670–680.** *Now read.*

- Sample: Australia, 1983–2007.
- Finding: the effect is present among the largest stocks. Low-growth big stocks beat high-growth big stocks by about 1% a month, equal-weighted. They find no support for a risk explanation.

**[Hou, Xue and Zhang (2015)](https://ideas.repec.org/a/oup/rfinst/v28y2015i3p650-705..html), "Digesting Anomalies", *RFS* 28(3): 650–705.**

- Sample: January 1972 to December 2012.
- Effect: the I/A factor earns 0.45% a month (t = 4.95), per the [published paper on the authors' site](https://global-q.org/uploads/1/2/2/6/122679606/houxuezhang2015rfs.pdf). The authors note that investment and earnings effects are stronger in small firms than in big ones. The factor uses NYSE size breakpoints but is long-short and includes small stocks.

**[Fama and French (2015)](https://ideas.repec.org/a/eee/jfinec/v116y2015i1p1-22.html), "A Five-Factor Asset Pricing Model", *JFE* 116(1): 1–22.** CMA sorts on asset growth within size groups. Its record since 2007 is in "Behaviour since 2010".

**[Mortal and Schill (2015)](https://ideas.repec.org/a/cup/jfinqa/v50y2015i03p477-507_00.html), *JFQA* 50(3): 477–507.** *Now read.* Asset growth explains the poor returns after stock-financed acquisitions, glamour deals and deals in high-valuation periods.

**[Cakici and Zaremba (2021)](https://doi.org/10.3905/joi.2021.1.176), *Journal of Investing*.** *Now identified.* In 65,000 stocks from 23 countries, there are "virtually no" investment effects among big firms. [A summary](https://alphaarchitect.com/size-value-profitability-and-investment-factors-in-international-stocks/) reports monthly CMA premiums of 0.37% in small and 0.11% in large stocks; I could not confirm these from the paper (see Unverified).

**Long-only note.** None of these papers splits the spread into long and short legs. The microcap tilt of OLS short sides and the volatility link suggest much of the effect sits in high-growth names. This is my inference: a long-only portfolio gains mainly by avoiding them.

## 2. Capex growth and abnormal capital investment

Capex signals are a weaker form of asset growth. Only the two-year version and abnormal capex clear t = 1.96 value-weighted, and neither clears the multiple-testing hurdle of 3.0.

**Definitions.** Two-year capex growth (Anderson and García-Feijóo):

```latex
2Ig_t = \frac{CAPX_{t-1}}{CAPX_{t-3}} - 1
```

`2Ig_t = \frac{CAPX_{t-1}}{CAPX_{t-3}} - 1`

Abnormal capital investment (Titman, Wei and Xie), with CE = capex divided by sales:

```latex
ACI_t = \frac{CE_{t-1}}{(CE_{t-2}+CE_{t-3}+CE_{t-4})/3} - 1
```

`ACI_t = \frac{CE_{t-1}}{(CE_{t-2}+CE_{t-3}+CE_{t-4})/3} - 1`

**[Titman, Wei and Xie (2004)](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/abs/capital-investments-and-stock-returns/2C5E2AD6BEBB31D61A126FC4AB6FBFA2), "Capital Investments and Stock Returns", *JFQA* 39(4): 677–700.**

- Finding: firms that sharply raise capex earn negative benchmark-adjusted returns. The effect is stronger with high cash flow and low debt, and significant only when hostile takeovers were less common. They read it as underreaction to empire building.
- Replication (Hou, Xue and Zhang 2020): NYSE-VW −0.30% (t = 2.13); NYSE-EW −0.30% (t = 4.30); original sample −0.39% (t = 2.50); FM-WLS −0.09 (t = 2.12).
- Original estimate ([NBER WP 9951](https://www.nber.org/system/files/working_papers/w9951/w9951.pdf)): the value-weighted, characteristic-adjusted spread is 0.168% a month (t = 2.91), July 1973 to June 1996, and 0.192% (t = 3.25) after the Carhart four factors. High investors underperform by 0.105% a month, more than low investors outperform (0.062%). For a long-only model, most of the gain is from avoiding high investors.

**[Anderson and García-Feijóo (2006)](https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1540-6261.2006.00833.x), *Journal of Finance* 61(1): 171–194.**

- Finding: capex growth explains portfolio returns and the cross-section of future returns. They read it as growth options being exercised, a risk story.
- Replication: two-year growth NYSE-VW −0.33% (t = 2.52), NYSE-EW −0.46% (t = 5.17). Three-year growth NYSE-VW −0.16% (t = 1.15, fails), NYSE-EW −0.47% (t = 5.09). The equal- versus value-weighted gap points to small stocks.

**Investment growth (Ig).** Hou, Xue and Zhang report NYSE-VW −0.46% (t = 3.76). *Corrected attribution:* the first version credited this to Xie (2001), which is a paper on abnormal accruals (verified). The paper that defines investment growth is [Xing (2008)](https://global-q.org/uploads/1/2/2/6/122679606/houxuezhang2020rfs.pdf), *RFS* 21(4): 1767–1795 ([verified](https://ideas.repec.org/a/oup/rfinst/v21y2008i4p1767-1795.html)). How Hou, Xue and Zhang label the row is listed under Unverified.

**Large vs mid caps.** No paper splits capex growth by index. The weighting gap suggests it is weaker in large caps. It is highly correlated with asset growth, so it adds little once asset growth is in the model.

## 3. Net share issuance, composite issuance and payout

Net share issuance is the most robust signal in this review. It works in all size groups, holds value-weighted, and clears t = 3 after publication.

**Definitions.** Net share issuance over 12 months (Pontiff and Woodgate style). Negative values are net repurchasers.

```latex
NSI_t = \ln\left(\frac{\text{AdjShares}_t}{\text{AdjShares}_{t-12}}\right)
```

`NSI_t = \ln\left(\frac{\text{AdjShares}_t}{\text{AdjShares}_{t-12}}\right)`

Fama and French (2008) use the same log change, but between fiscal year-ends, with Compustat shares times the adjustment factor.

Composite equity issuance (Daniel and Titman) is the part of five-year market-cap growth not explained by returns. Here r is the log cumulative return over the same 60 months.

```latex
CEI_t = \ln\left(\frac{ME_t}{ME_{t-60}}\right) - r(t-60,\,t)
```

`CEI_t = \ln\left(\frac{ME_t}{ME_{t-60}}\right) - r(t-60,\,t)`

CEI captures issuance through any channel (offerings, stock mergers, employee stock) net of buybacks.

**[Pontiff and Woodgate (2008)](https://econpapers.repec.org/article/blajfinan/v_3a63_3ay_3a2008_3ai_3a2_3ap_3a921-945.htm), "Share Issuance and Cross-sectional Returns", *Journal of Finance* 63(2): 921–945.**

- Finding: after 1970, issuance predicts returns more significantly than size, book-to-market or momentum alone. It holds after excluding repurchase announcements, offerings and stock mergers. Before 1970 it shows no significant predictive power for most holding periods.
- Sample: CRSP, January 1970 to December 2003, with an out-of-sample test from September 1932 to December 1969 ([full text](https://repec.udesa.edu.ar/pub/Finanzas/Journals/Journal%20of%20Finance/63/2/12.pdf)). To be sure the data were public, they predict returns using shares outstanding lagged six months.
- Replication (Hou, Xue and Zhang 2020): NYSE-VW −0.64% (t = 4.47); NYSE-EW −0.99% (t = 6.32); original sample −0.86% (t = 4.77); FM-WLS −0.17 (t = 4.32). About a quarter of the spread has gone, but it stays well above t = 3.
- Size: Fama and French (2008) find net issues pervasive in micro, small and big stocks.

**[Daniel and Titman (2006)](https://econpapers.repec.org/RePEc:bla:jfinan:v:61:y:2006:i:4:p:1605-1643), "Market Reactions to Tangible and Intangible Information", *Journal of Finance* 61(4): 1605–1643.**

- Finding: composite equity issuance forecasts returns independently of book-to-market.
- Replication: NYSE-VW −0.57% (t = 3.32); NYSE-EW −0.67% (t = 3.67); original sample −0.69% (t = 3.13); FM-WLS −0.19 (t = 3.09). It replicates almost unchanged.

**[Loughran and Ritter (1995)](https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1540-6261.1995.tb05166.x), "The New Issues Puzzle", *Journal of Finance* 50(1): 23–51.**

- Sample: US IPOs and seasoned offerings, 1970–1990.
- Finding: over five years, issuers returned about 5% a year (IPOs) and 7% (seasoned offerings). An investor needed 44% more money in issuers than in size-matched non-issuers to end with the same wealth.
- Use: this is short-side evidence. In a long-only model it argues for penalizing heavy issuers.

**Net payout yield.** Hou, Xue and Zhang (2020) report NYSE-VW 0.64% (t = 3.40) for net payout yield ([Boudoukh, Michaely, Richardson and Roberts 2007](https://ideas.repec.org/a/bla/jfinan/v62y2007i2p877-915.html), *JF* 62(2): 877–915, who find payout and net payout yields carry more cross-sectional information than dividend yield). Dividend yield fails (0.25%, t = 1.03); gross payout yield is marginal (0.38%, t = 1.86). The predictive content is in net issuance, not dividends.

**A challenge to pooling.** [Evgeniou, Junqué de Fortuny, Nassuphis and Vermaelen (2016 draft)](http://www.dimfunds.com/wp-content/uploads/2016/03/Share-Buyback-and-Equity-Anomaly-Revisited-Feb-2016.pdf) find the post-offering anomaly disappears under the five-factor model. They argue buybacks and issues should not be pooled in one net-issuance measure, and that realized buybacks lag the announcement returns.

**Long-only note.** Fama and French (2008) say net issues are strong in sorts "at least in the extremes". With Loughran and Ritter's issuer results, much of the spread probably comes from avoiding heavy issuers. No paper I read splits the spread into long and short legs.

## 4. Buyback announcements

Post-announcement drift was large in 1980s data. Studies disagree on whether it persists in the US, and both camps agree it is mostly a small-firm effect that weakens or vanishes value-weighted.

**Signal.** An event flag for an open-market repurchase authorization, tracked one to four years after the announcement.

**[Ikenberry, Lakonishok and Vermaelen (1995)](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=226564), "Market Underreaction to Open Market Share Repurchases", *JFE* 39(2–3): 181–208.**

- Sample: US announcements, 1980–1990.
- Effect: a 12.1% average four-year buy-and-hold abnormal return; 45.3% for value stocks, and no positive drift for glamour stocks.
- Caveat: this is the buy-and-hold method Mitchell and Stafford (2000) criticize.

**[Peyer and Vermaelen (2009)](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1365688), "The Nature and Persistence of Buyback Anomalies", *RFS* 22(4): 1693–1745.** With more recent data they reject the claim that the anomaly has disappeared. They link buybacks to overreaction to bad news, such as analyst downgrades.

**[Fu and Huang (2016)](https://pubsonline.informs.org/doi/abs/10.1287/mnsc.2015.2150), "The Persistence of Long-Run Abnormal Returns Following Stock Repurchases and Offerings", *Management Science* 62(4): 964–984.** Long-run abnormal returns after buybacks and offerings disappear for 2003–2012 events. They tie this to more institutional ownership, lower trading costs and better disclosure rules. In [their own paper](http://www.mysmu.edu/faculty/fjfu/MS2016_LRR.pdf), 14,309 buybacks from 1984 to 2012, three-year abnormal returns for 1984–2002 events are significant under every method (about 7–15%). For 2003–2012 events none is significantly positive, and the IRATS estimate turns significantly negative (about −2.9%).

**[Manconi, Peyer and Vermaelen (2019)](https://doi.org/10.1017/s0022109018000984), "Are Buybacks Good for Long-Term Shareholder Value? Evidence from Buybacks around the World", *JFQA* (online September 2018).** *Corrected title and venue.*

- Published sample: over 9,000 announcements from 31 non-US countries. Long-term excess returns are positive and have not faded recently, unlike in the US.
- US re-estimate ([ECGI working paper 436/2014](https://www.ecgi.global/sites/default/files/2026-10/fin-436-2014_are_buybacks_good_for_long-term_shareholder_value_evidence_f.pdf)): for 2003–2010 announcements, four-year four-factor excess returns fall "from 25% to 8%". Only in the US are results consistent with takeover risk and improved efficiency.

**[Evgeniou, Junqué de Fortuny, Nassuphis and Vermaelen (2016)](https://flora.insead.edu/fichiersti_wp/inseadwp2016/2016-34.pdf), "Volatility and the Buyback Anomaly", INSEAD WP 2016/34.** *Corrected title, authors and figure.*

- Finding: four-year excess returns of 12.92% (t = 12.72) under the five-factor model. The anomaly persists and "does not seem to become less significant in recent years", which contradicts Fu and Huang.
- Size: the authors call it "to some extent a small cap anomaly". Value-weighted, excess returns become insignificant for the full sample, though not for high-volatility stocks.

**Practitioner evidence: the S&P 500 Buyback Index.** It equal-weights the 100 S&P 500 stocks with the highest trailing 12-month buyback ratio.

- [S&P Dow Jones Indices](https://www.spglobal.com/spdji/en/documents/research/research-sp-examining-share-repurchases-and-the-sp-buyback-indices.pdf): it beat the S&P 500 by 5.5% a year over the 20 years to 2019. The document says both 16 and 17 of 20 years; it names three losing years, which implies 17. It notes value and small-cap tilts.
- [Acropolis Investment Management](https://acrinv.com/stock-buybacks-finding-common-ground-amid-controversy/): 11.5% a year since 1994 against 9.9% for the S&P 500, but outperformance reversed around 2014.
- [Beyond Overton (18 April 2020)](https://beyondoverton.com/2020/04/18/share-buybacks-and-the-economic-cycle/): about 14% behind year to date, erasing a decade of outperformance.
- None of these isolates buyback alpha after controlling for size, value and equal-weighting.

**Large vs mid caps.** Value-weighted evidence is insignificant, so evidence for S&P 500 names is weak; for S&P 400 it is mixed. Continuous net issuance captures realized buybacks more robustly, though the INSEAD authors argue it misses the early post-announcement returns.

## 5. Dividend initiations, increases and cuts

Dividend-event drift is fragile. Initiation drift is insignificant value-weighted, and omissions are the only dividend event with robust drift.

**Signal.** Event flags for a first or resumed cash dividend, an omission or cut, and the percentage change in the regular dividend.

**[Michaely, Thaler and Womack (1995)](https://ideas.repec.org/a/bla/jfinan/v50y1995i2p573-608.html), "Price Reactions to Dividend Initiations and Omissions: Overreaction or Drift?", *Journal of Finance* 50(2): 573–608.**

- Sample: US initiations and omissions over about 25 years; the exact counts are listed under Unverified.
- Finding: prices keep drifting the same way for a year after the announcement, more strongly after omissions. A rule using both samples earned positive returns in 22 of 25 years.
- Announcement reactions: −7.0% for omissions and +3.4% for initiations over three days. Over the next 12 months, market-adjusted returns are +7.5% after initiations and −11.0% after omissions ([NBER working-paper version](https://www.nber.org/papers/w4778)).

**[Boehme and Sorescu (2002)](https://onlinelibrary.wiley.com/doi/abs/10.1111/1540-6261.00445), "The Long-run Performance Following Dividend Initiations and Resumptions: Underreaction or Product of Chance?", *Journal of Finance* 57(2): 871–900.**

- Sample: initiations and resumptions, 1927–1998.
- Finding: abnormal returns are significant in equal-weighted calendar-time portfolios but insignificant value-weighted. The equal-weighted result is not robust across subsamples, and falling risk loadings suggest the drift may be chance.
- Use: this is decisive for a cap-weighted universe. Initiation drift is a small-stock effect, and large-cap initiations are rare.

**[Grullon, Michaely and Swaminathan (2002)](https://ideas.repec.org/a/ucp/jnlbus/v75y2002i3p387-424.html), "Are Dividend Changes a Sign of Firm Maturity?", *Journal of Business* 75(3): 387–424.**

- Finding: firms that raise dividends see systematic risk fall, do not raise capex, and see profitability decline. Those with the largest risk decline have the largest price gains over three years.
- The 1.34% average announcement return cited in the first version is not confirmed and is listed under Unverified.

**[Grullon, Michaely, Benartzi and Thaler (2005)](https://ideas.repec.org/a/ucp/jnlbus/v78y2005i5p1659-1682.html), *Journal of Business 78(5)*: 1659–1682.** Dividend changes carry no information about future earnings changes, and are negatively correlated with future changes in return on assets.

**Assessment.** For a monthly S&P 500/400 model, dividend events are rare, mostly priced at announcement, and insignificant value-weighted. Use omissions and cuts only as a negative flag. I found no post-2010 academic update on dividend-event drift.

## 6. Acquirers vs non-acquirers

Acquirer underperformance is concentrated in stock-financed deals by glamour firms, largely disappears with calendar-time methods, and is explained by asset growth.

**Signal.** An event flag for completed acquisitions, split by payment (stock vs cash) and deal type (merger vs tender offer).

**[Loughran and Vijh (1997)](https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1540-6261.1997.tb02741.x), "Do Long-Term Shareholders Benefit From Corporate Acquisitions?", *Journal of Finance* 52(5): 1765–1790.**

- Sample: 947 acquisitions, 1970–1989.
- Effect: five-year excess returns of −25.0% after stock mergers and +61.7% after cash tender offers.

**[Rau and Vermaelen (1998)](https://www.sciencedirect.com/science/article/abs/pii/S0304405X98000233), "Glamour, value and the post-acquisition performance of acquiring firms", *JFE* 49(2): 223–253.** *Figures verified on the publisher page.*

- Sample: 3,169 mergers and 348 tender offers, 1980–1991.
- Finding: over three years merger bidders underperform and tender-offer bidders outperform. Glamour (low book-to-market) bidders do worst; value bidders outperform.
- Figures (published introduction): over three years, merger bidders underperform by about 4% and tender-offer bidders earn about 9%. Glamour bidders earn about −17% in mergers; value bidders earn about 8% in mergers and 16% in tender offers. The [1996 working paper](https://flora.insead.edu/fichiersti_wp/inseadwp1996/96-76.pdf) reports larger numbers against equal-weighted controls.

**[Moeller, Schlingemann and Stulz (2004)](https://www.sciencedirect.com/science/article/abs/pii/S0304405X04000327), "Firm size and the gains from acquisitions", *JFE* 73(2): 201–228.**

- Sample: 12,023 acquisitions, 1980–2001.
- Finding: announcement returns are about two percentage points higher for small acquirers, whatever the financing. This is an announcement effect, not long-run drift, but large acquirers fare worst. An [NBER working paper](https://www.nber.org/system/files/working_papers/w9523/w9523.pdf) by the same authors on the same 12,023 deals puts the gap at 2.24 percentage points.

**[Mitchell and Stafford (2000)](https://www.aqr.com/Insights/Research/Journal-Article/Managerial-Decisions-and-LongTerm-StockPrice-Performance), "Managerial Decisions and Long-Term Stock Price Performance", *Journal of Business* 73(3): 287–329.** *Quote verified.*

- Samples: mergers, seasoned equity offerings and share repurchases.
- Finding: abnormal returns of event firms are positively cross-correlated when they overlap in calendar time, so bootstrapped buy-and-hold tests overstate significance. After correcting for this, they find "virtually no evidence of reliable abnormal performance" ([published abstract](https://ideas.repec.org/a/ucp/jnlbus/v73y2000i3p287-329.html)).

**[Mortal and Schill (2015)](https://ideas.repec.org/a/cup/jfinqa/v50y2015i03p477-507_00.html)** (see Signal 1): the poor returns after stock deals, glamour deals and high-valuation deals are better explained by those firms' faster asset growth.

**Assessment.** The acquirer effect is mostly captured by asset growth and net issuance. A standalone acquirer flag adds little and needs paid M&A data for its history.

## 7. R&D intensity

R&D-to-market earns a premium value-weighted in the extended sample, but not in the original sample period, and the premium is larger in small stocks. R&D-to-sales does not survive replication.

**Definitions.**

```latex
RDM_t = \frac{XRD_{t-1}}{ME_t}
```

`RDM_t = \frac{XRD_{t-1}}{ME_t}`

```latex
RDS_t = \frac{XRD_{t-1}}{SALE_{t-1}}
```

`RDS_t = \frac{XRD_{t-1}}{SALE_{t-1}}`

**[Chan, Lakonishok and Sougiannis (2001)](https://econpapers.repec.org/RePEc:bla:jfinan:v:56:y:2001:i:6:p:2431-2456), "The Stock Market Valuation of Research and Development Expenditures", *Journal of Finance* 56(6): 2431–2456.**

- Finding: firms doing R&D earn the same average returns as firms without it. But high R&D-to-market firms, which tend to have poor past returns, earn large excess returns. R&D intensity goes with higher return volatility.
- *Corrected:* the [NBER version](https://www.nber.org/system/files/working_papers/w7223/w7223.pdf) finds little raw-return relation for R&D-to-sales, but a 3.25%-a-year spread after size and book-to-market adjustment. It also says excess returns are "notably larger for small stocks".
- Replication (Hou, Xue and Zhang 2020): R&D-to-market NYSE-VW 0.70% (t = 2.75), NYSE-EW 1.56% (t = 6.43), original sample 0.47% (t = 1.38), FM-WLS 0.37 (t = 2.32). R&D-to-sales NYSE-VW 0.09% (t = 0.35).
- Quarterly R&D-to-market (deciles from January 1990) earns 1.12% a month (t = 2.91) NYSE-VW at a one-month horizon.

**[Lev and Sougiannis (1996)](https://ideas.repec.org/a/eee/jaecon/v21y1996i1p107-138.html), "The capitalization, amortization, and value-relevance of R&D", *Journal of Accounting and Economics* 21(1): 107–138.** Over 1975–1989, estimated R&D capital is associated with subsequent stock returns. For R&D-intensive firms they put the effect at about 4.57% a year, and say it may be either mispricing or a risk premium ([full text](https://raw.rutgers.edu/docs/intangibles/Papers/the%20capitalizationamortization.pdf)).

**[Eberhart, Maxwell and Siddique (2004)](https://www.semanticscholar.org/paper/An-Examination-of-Long-Term-Abnormal-Stock-Returns-Eberhart-Maxwell/4c4f7609e66475cde278f293d3b031059bdc3690), *Journal of Finance* 59(2): 623–650.**

- Sample: 8,313 unexpected, significant R&D increases, 1951–2001.
- Finding: significantly positive abnormal stock returns and operating performance afterwards, which they call misreaction.

**[Cohen, Diether and Malloy (2013)](https://ideas.repec.org/a/oup/rfinst/v26y2013i3p635-666.html), "Misvaluing Innovation", *RFS* 26(3): 635–666.** A firm's past record of turning R&D into results predicts returns; a long-short strategy earns about 11% a year. I found no value-weighted, size-split replication.

**[Hou, Hsu, Wang, Watanabe and Xu (2022)](https://ideas.repec.org/a/cup/jfinqa/v57y2022i4p1377-1408_5.html), "Corporate R&D and Stock Returns: International Evidence", *JFQA* 57(4): 1377–1408.** *Now named.* Higher R&D intensity predicts higher returns internationally. The effect is stronger where growth-option risk is priced and unrelated to sentiment or limits to arbitrage, so they favour a risk explanation. The authors write that the effect is more pronounced among smaller firms, but also that it is not concentrated in small or large firms. In their size sorts the value-weighted spread is significant in every quintile and smallest in the largest firms: 0.41% a month (t = 2.18) ([full text](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/C40B27B31D0720C6B2BA877C5159020C/S002210902100020Xa.pdf/corporate-randd-and-stock-returns-international-evidence.pdf)).

**Assessment.** R&D-to-market is partly a value signal and sits mostly in technology and pharma, where many firms report no R&D. Use it only sector-neutralized and only for firms that report R&D. It is plausible in mid caps and weak in mega caps.

## Where studies disagree

The biggest disagreements for your universe are whether asset growth works in big stocks and whether US buyback drift survives. Replication studies agree the signs hold but the sizes shrink.

1. **Risk or mispricing behind investment effects.**
   - Risk: the q-factor model of Hou, Xue and Zhang (2015) and the growth-options reading of Anderson and García-Feijóo (2006). Grullon, Michaely and Swaminathan (2002) tie post-increase returns to falling risk. Hou et al. (2022) favour risk for the R&D premium.
   - Mispricing: Lipson, Mortal and Schill (2011) find the asset growth effect tied to idiosyncratic volatility and earnings announcements. Gray and Johnson (2011) find no priced risk factor. McLean and Pontiff (2016) say investors learn about mispricing from academic papers.
   - For you: a risk premium should persist in large caps; mispricing should shrink where arbitrage is cheap. Weak big-stock evidence and flat CMA since 2007 lean toward partly arbitraged mispricing.
2. **Does asset growth work in big stocks?**
   - Yes: Cooper, Gulen and Schill (2008); Lipson, Mortal and Schill (2011), who blame contrary results on specification; Gray and Johnson (2011) in Australia.
   - No: Fama and French (2008), using per-share growth; Cakici and Zaremba (2021) internationally.
   - In between: Hou, Xue and Zhang (2020), NYSE-VW −0.44% (t = 2.89).
   - Part of the gap is definitional: per-share growth removes issuance-financed growth, which net issuance already captures.
3. **Should buybacks and issues be pooled?** Pontiff and Woodgate (2008) and Fama and French (2008) pool them in net issuance. Evgeniou et al. (2016) argue they should be separate: issue drift vanishes under five factors, while buyback drift survives.
4. **Has US buyback drift disappeared?**
   - No: Peyer and Vermaelen (2009); Evgeniou et al. (2016).
   - Yes or mostly: Fu and Huang (2016) for 2003–2012; Manconi, Peyer and Vermaelen's US re-estimate, 25% falling to 8% for 2003–2010.
   - Both camps agree the effect is larger in small firms and weak value-weighted.
5. **Is acquirer underperformance real?** Buy-and-hold studies say yes (Loughran and Vijh 1997; Rau and Vermaelen 1998). Calendar-time portfolios give virtually no reliable evidence (Mitchell and Stafford 2000). [Fama (1998)](https://ideas.repec.org/a/eee/jfinec/v49y1998i3p283-306.html), *JFE* 49(3): 283–306, argues long-term anomalies are fragile to method and tend to weaken with value weights (now verified directly). Mortal and Schill (2015) attribute what remains to asset growth.
6. **R&D: risk or mispricing, and is it durable?** Chan, Lakonishok and Sougiannis (2001) and Eberhart, Maxwell and Siddique (2004) argue underreaction. Hou et al. (2022) argue risk. Value-weighted replication is significant in the extended sample and insignificant in the original period.
7. **How much of the literature replicates?**
   - [Hou, Xue and Zhang (2020)](https://academic.oup.com/rfs/advance-article/doi/10.1093/rfs/hhy131/5236964): 65% of 452 anomalies fail |t| ≥ 1.96 with NYSE-VW, 82% fail at 2.78. The investment category does better: 73.7% replicate with NYSE-VW, and 68.4% when microcaps are excluded from value-weighted returns.
   - [Chen and Zimmermann (2022)](https://www.emerald.com/cfr/article-abstract/11/2/207/1324917/Open-Source-Cross-Sectional-Asset-Pricing), *Critical Finance Review* 11(2): 207–264: for 161 characteristics clearly significant in the originals, 98% of reproduced portfolios have t above 1.96.
   - [Jensen, Kelly and Pedersen (2023)](https://onlinelibrary.wiley.com/doi/10.1111/jofi.13249), *Journal of Finance* 78(5): 2465–2518: replication rates of 77.3% in mega and 79.8% in large stocks. Cluster alphas are broadly similar across size groups; the mega-vs-micro Spearman correlation is 73%.
   - [Harvey, Liu and Zhu (2016)](https://academic.oup.com/rfs/article-abstract/29/1/5/1843824), *RFS* 29(1): 5–68: a new factor needs t above 3.0.
   - [Linnainmaa and Roberts (NBER WP 22894, 2016)](https://www.nber.org/papers/w22894): most accounting anomalies weaken out of sample, backward and forward in time. *Authorship now confirmed.*
   - Reconciliation: the signs replicate; magnitudes in big stocks and after publication are much smaller.

## Behaviour since 2010

The investment factor has had its weakest run on record since 2007, and US buyback signals faded after the early 2000s. No peer-reviewed study updates net issuance past 2016 with large/mid-cap splits.

- **CMA (investment).** [FinObservatory's calculation](https://finobservatory.org/factors) on French Data Library returns: +4.0% a year (t = 3.87) from July 1963 to December 2006, −0.3% a year (t = −0.07) from January 2007 to May 2026. The worst drawdown, −27.2%, ended in October 2025. This is a third-party calculation; recompute it from the French files.
- **Man Group, ["Questioning Quality"](https://www.man.com/insights/questioning-quality) (Bond and Zhao, November 2020).** *Now located.* CMA's trailing 10-year Sharpe ratio fell across regions after the financial crisis. Much of CMA's recession benefit came in the 1970s and 1980s. The post-crisis regime does not fully explain the decay: high-asset-growth US firms kept their valuations better, a 3–5% annual headwind to anti-asset-growth factors.
- **Recessions.** [Russell Investments](https://russellinvestments.com/us/blog/factor-investing-us-recessions), using French and AQR data for 16 US recessions from 1927 to 2022: CMA was the best factor in recessions (+8.5% on average) and among the weakest in the five months before (+0.6%). Expect a cyclical signal, not a steady one.
- **International size split.** Cakici and Zaremba (2021): across 23 countries, most factor returns come from the smallest firms, and big firms show virtually no investment effect (abstract). Their size-split figures are listed under Unverified.
- **Net issuance and buybacks.** US buyback-event drift fell sharply after 2003 (Fu and Huang 2016; Manconi, Peyer and Vermaelen). The S&P 500 Buyback Index beat the S&P 500 until about 2014, then lagged, and fell about 14% behind in early 2020. Hou, Xue and Zhang's sample ends in 2016. This is the main gap to fill with your own backtest.
- **General decay.** McLean and Pontiff (2016): across 97 predictors, returns are 26% lower out of sample and 58% lower after publication. Asset growth and net issuance (2008) and R&D-to-market (2001) are long published, so expect roughly half the in-sample spreads or less.
- **CFA Institute**, ["Fama and French: The Five-Factor Model Revisited"](https://rpc.cfainstitute.org/blogs/enterprising-investor/2022/fama-and-french-the-five-factor-model-revisited) (Horstmeyer, Liu and Wilkins, January 2022). Conservative investing worked for more than 40 years, but CMA has faded since 2004. Since 2013, aggressive investors have earned about 20% excess returns. This is a blog analysis of French data, not peer-reviewed.

## Point-in-time data: free vs paid

Every accounting input can be built point in time from free SEC data from April 2009. History before that, clean split adjustment, M&A deals and index membership need paid data.

**Free sources**

- **[SEC Financial Statement Data Sets](https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets):** quarterly XBRL extracts from 2009 Q1. They cover filings ["submitted from 4/15/2009"](https://www.sec.gov/files/aqfsn_1.pdf). The SUB table has `filed` and `accepted` (date and time); filings accepted after 5:30pm Eastern count as filed the next business day.
- **[SEC XBRL APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)** (`companyfacts`, plus bulk zip): each fact carries its period, form and filed date, so you can keep first-reported values. No authentication or API key is needed, and the bulk `companyfacts.zip` is rebuilt nightly. XBRL was phased in by size ([SEC final rule 33-9002](https://www.sec.gov/files/rules/final/2009/33-9002.pdf)). It covered large accelerated filers with float above $5bn for periods ending on or after 15 June 2009, other large accelerated filers from 15 June 2010, and all other filers from 15 June 2011. So many S&P 400 names have XBRL data only from mid-2010.
- **Kenneth French Data Library:** factor returns (CMA, RMW) and NYSE size breakpoints.
- **Chen–Zimmermann open-source signals:** 319 characteristics with code, built on CRSP/Compustat. Use them to benchmark your EDGAR signals.
- **Jensen–Kelly–Pedersen factor data:** factor returns by size group and region.

**Paid sources**

- **CRSP:** split-adjusted shares and adjustment factors, returns with delistings, the distributions file (initiations, omissions), market caps for composite issuance.
- **Compustat, ideally the point-in-time snapshot:** assets, capex, R&D and sales from the 1960s. Standard Compustat overwrites restated values, a look-ahead risk.
- **SDC Platinum or similar:** M&A deals (payment method, completion dates) and repurchase authorizations.
- **S&P 500 and S&P 400 membership history:** needed to avoid survivorship bias.

| Signal | Inputs | Free source (2009+) | Paid or history source | Timing |
| --- | --- | --- | --- | --- |
| Asset growth | Total assets (`us-gaap:Assets`) | EDGAR | Compustat AT | Fama–French: fiscal year t−1 used from July of t; better: filing date plus 1–2 trading days |
| Capex growth, abnormal capex | `PaymentsToAcquirePropertyPlantAndEquipment`, revenue | EDGAR (tags vary by firm) | Compustat CAPX, SALE | As above; quarterly data about 4 months after quarter end |
| Net share issuance | `dei:EntityCommonStockSharesOutstanding` (cover page); split factors | EDGAR, but split adjustment is built by hand | CRSP shares and factors | Monthly; use cover-page date |
| Composite issuance | Market cap, total return over 60 months | Free prices (quality varies) | CRSP | Monthly |
| Buyback announcements | Authorization dates and sizes | 8-K and press releases (unstructured); 10-Q/10-K monthly repurchase tables | SDC, Capital IQ | Event date |
| Realized buybacks, payout | `PaymentsForRepurchaseOfCommonStock`, `PaymentsOfDividends` | EDGAR | Compustat PRSTKC, DVC | Filing date |
| Dividend events | Declared dividend per share, declaration date | 8-K and press releases; `CommonStockDividendsPerShareDeclared` (lagged) | CRSP distributions | Declaration date |
| Acquirer status | Announcement, completion, payment method | 8-K Items 1.01 and 2.01 | SDC Platinum | Completion date |
| R&D-to-market | `ResearchAndDevelopmentExpense`, market cap | EDGAR (treat missing as missing outside R&D industries) | Compustat XRD | Filing date |

**Pitfalls**

- Restatements: use the first-filed value for each period.
- Reporting lag: the June convention is conservative; a filing-date convention is timelier but must use the `accepted` timestamp.
- Earnings releases often come before the 10-Q. Hou, Xue and Zhang cite Chen, DeFond and Park (2002): only 37% of quarterly announcements include balance-sheet data.
- Membership: score only stocks in the index on each rebalance date, and include delisted returns.

## Ranked summary

Ranked by strength of evidence for a value-weighted, non-microcap US universe. "Large caps" means big stocks above the NYSE median; "mid caps" means small (NYSE 20th–50th percentile) plus the lower part of big.

| Rank | Signal | Evidence | Works in large caps? | Works in mid caps? | Data needed |
| --- | --- | --- | --- | --- | --- |
| 1 | Net share issuance, 12 months | Strong | Yes: pervasive in big stocks (FF 2008); NYSE-VW t = 4.47 | Yes | Split-adjusted shares outstanding (EDGAR cover page; CRSP) |
| 2 | Composite equity issuance, 5 years | Strong | Likely: NYSE-VW t = 3.32, no big-only test found | Likely | Market cap and total returns over 60 months |
| 3 | Net payout yield | Mixed | Likely: NYSE-VW t = 3.40, driven by net issuance | Likely | Dividends, buybacks, issuance (cash flow statement) |
| 4 | Asset growth (I/A, CMA) | Mixed | Disputed: no (FF 2008), yes (CGS 2008; LMS 2011); flat since 2007 | Yes, modest | Total assets; shares for the per-share version |
| 5 | R&D-to-market | Mixed | Weak; insignificant in original period VW | Plausible, sector-neutral only | R&D expense, market cap |
| 6 | Buyback announcements | Mixed (disputed; faded in US after 2003) | No: insignificant value-weighted | Weak | Authorization dates (8-K, press; SDC) |
| 7 | Capex growth (2-year), abnormal capex | Weak | Weak: NYSE-VW t = 2.13–2.52 | Weak to modest | Capex, sales |
| 8 | Dividend omissions and cuts | Weak | Weak | Weak | Declaration dates (8-K; CRSP) |
| 9 | Acquirer flag | Weak (explained by asset growth) | No standalone effect | No standalone effect | Deal data (8-K Item 2.01; SDC) |
| 10 | R&D ability (Cohen, Diether and Malloy) | Weak: one study, no size-split replication | Unknown | Unknown | R&D and sales history |
| 11 | Dividend initiations and increases | Weak to none | No: insignificant value-weighted | No | Declaration dates (CRSP) |
| 12 | Three-year capex growth | None (t = 1.15) | No | No | Capex |
| 13 | R&D-to-sales | None (t = 0.35) | No | No | R&D expense, sales |

## Recommendations for the model

Build around net issuance, give asset growth a small mid-cap-leaning weight, and validate everything on your own point-in-time universe before trusting a published number.

1. **Core: 12-month net share issuance** (lower is better), ranked within sector, in both indexes. Pair it with five-year composite issuance; they capture different horizons and channels.
2. **Secondary: asset growth.** Small weight in the S&P 500, moderate in the S&P 400. Test the per-share version (Fama and French) to cut overlap with issuance. Expect little contribution in recent years.
3. **Drop capex growth** as a separate signal unless your tests show value beyond asset growth.
4. **No event flags as alpha signals.** Use dividend omissions or cuts and large stock-financed acquisitions as negative flags if you want explainability.
5. **R&D-to-market is optional:** sector-neutral, R&D reporters only, tilted to mid caps. Treat it as an intangibles-adjusted value input.
6. **Score investment with profitability.** Hou, Xue and Zhang (2020) show gross profitability scaled by current assets is confounded with the investment premium; purged of it, the premium is small and insignificant.
7. **Validate.** Build signals from EDGAR (2009+), test the S&P 500 and S&P 400 separately with historical membership, and report long-only top-quintile excess returns and monthly rank IC with Newey–West t-statistics. Require t above 3 (Harvey, Liu and Zhu 2016) and halve in-sample estimates (McLean and Pontiff 2016).

**Caveats.** Academic size groups map only roughly onto index membership, which also screens on profitability and float. Nearly all published spreads are long-short; statements about short-side concentration are inferences. The free-data window (2009+) is short and falls in a weak period for investment signals.

## References and verification status

All checked on 3 December 2026 against the linked record. "Verified" means title, first author, year and venue match. "Corrected" means the first version's metadata or reading was wrong and is fixed here.

| Reference | Status | Note |
| --- | --- | --- |
| Anderson and García-Feijóo (2006), *JF* 61(1) | Verified | [Wiley](https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1540-6261.2006.00833.x) |
| Boehme and Sorescu (2002), *JF* 57(2) | Verified | [RePEc](https://ideas.repec.org/a/bla/jfinan/v57y2002i2p871-900.html) |
| Boudoukh, Michaely, Richardson and Roberts (2007), *JF* 62(2) | Verified (second pass) | [RePEc](https://ideas.repec.org/a/bla/jfinan/v62y2007i2p877-915.html) |
| Cakici and Zaremba (2021), *Journal of Investing* | Verified; size-split figures unverified | [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3849983) |
| Chan, Lakonishok and Sougiannis (2001), *JF* 56(6) | Verified; reading corrected | [EconPapers](https://econpapers.repec.org/RePEc:bla:jfinan:v:56:y:2001:i:6:p:2431-2456), [NBER](https://www.nber.org/system/files/working_papers/w7223/w7223.pdf) |
| Chen, DeFond and Park (2002), *JAE* 33(2) | Verified record (second pass); 37% figure as cited by Hou, Xue and Zhang | [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=216469) |
| Chen and Zimmermann (2022), *CFR* 11(2) | Verified | [Emerald](https://www.emerald.com/cfr/article-abstract/11/2/207/1324917/Open-Source-Cross-Sectional-Asset-Pricing) |
| Cohen, Diether and Malloy (2013), *RFS* 26(3) | Verified | [RePEc](https://ideas.repec.org/a/oup/rfinst/v26y2013i3p635-666.html) |
| Cooper, Gulen and Schill (2008), *JF* 63(4) | Verified; sample period unverified | [Wiley](https://onlinelibrary.wiley.com/doi/10.1111/j.1540-6261.2008.01370.x), [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=760967) |
| Daniel and Titman (2006), *JF* 61(4) | Verified | [EconPapers](https://econpapers.repec.org/RePEc:bla:jfinan:v:61:y:2006:i:4:p:1605-1643) |
| Eberhart, Maxwell and Siddique (2004), *JF* 59(2) | Verified | [Semantic Scholar](https://www.semanticscholar.org/paper/An-Examination-of-Long-Term-Abnormal-Stock-Returns-Eberhart-Maxwell/4c4f7609e66475cde278f293d3b031059bdc3690) |
| Evgeniou, Junqué de Fortuny, Nassuphis and Vermaelen (2016), INSEAD WP 2016/34 | Corrected: title, authors, figure | [INSEAD PDF](https://flora.insead.edu/fichiersti_wp/inseadwp2016/2016-34.pdf) |
| Fama (1998), *JFE* 49(3) | Verified directly | [RePEc](https://ideas.repec.org/a/eee/jfinec/v49y1998i3p283-306.html) |
| Fama and French (2008), *JF* 63(4) | Verified | [EconPapers](https://econpapers.repec.org/article/blajfinan/v_3a63_3ay_3a2008_3ai_3a4_3ap_3a1653-1678.htm) |
| Fama and French (2015), *JFE* 116(1) | Verified | [RePEc](https://ideas.repec.org/a/eee/jfinec/v116y2015i1p1-22.html) |
| Fu and Huang (2016), *Management Science* 62(4) | Verified; figures from the authors' copy (second pass) | [RePEc](https://ideas.repec.org/a/inm/ormnsc/v62y2016i4p964-984.html), [author PDF](http://www.mysmu.edu/faculty/fjfu/MS2016_LRR.pdf) |
| Gray and Johnson (2011), *JBF* 35(3) | Verified; content read | [RePEc](https://ideas.repec.org/a/eee/jbfina/v35y2011i3p670-680.html) |
| Grullon, Michaely and Swaminathan (2002), *JB* 75(3) | Verified; 1.34% figure unverified | [RePEc](https://ideas.repec.org/a/ucp/jnlbus/v75y2002i3p387-424.html) |
| Grullon, Michaely, Benartzi and Thaler (2005), *JB* 78(5) | Verified | [RePEc](https://ideas.repec.org/a/ucp/jnlbus/v78y2005i5p1659-1682.html) |
| Harvey, Liu and Zhu (2016), *RFS* 29(1) | Verified | [OUP](https://academic.oup.com/rfs/article-abstract/29/1/5/1843824) |
| Hou, Hsu, Wang, Watanabe and Xu (2022), *JFQA* 57(4) | Verified; size results read (second pass) | [RePEc](https://ideas.repec.org/a/cup/jfinqa/v57y2022i4p1377-1408_5.html) |
| Hou, Xue and Zhang (2015), *RFS* 28(3) | Verified; figures from the authors' copy (second pass) | [RePEc](https://ideas.repec.org/a/oup/rfinst/v28y2015i3p650-705..html), [author PDF](https://global-q.org/uploads/1/2/2/6/122679606/houxuezhang2015rfs.pdf) |
| Hou, Xue and Zhang (2020), *RFS* 33(5) | Verified; figures checked in full text; Ig row label unverified | [RePEc](https://ideas.repec.org/a/oup/rfinst/v33y2020i5p2019-2133..html), [author PDF](https://global-q.org/uploads/1/2/2/6/122679606/houxuezhang2020rfs.pdf) |
| Ikenberry, Lakonishok and Vermaelen (1995), *JFE* 39(2–3) | Verified | [RePEc](https://ideas.repec.org/a/eee/jfinec/v39y1995i2-3p181-208.html) |
| Jensen, Kelly and Pedersen (2023), *JF* 78(5) | Verified; figures checked in full text | [RePEc](https://ideas.repec.org/a/bla/jfinan/v78y2023i5p2465-2518.html) |
| Lev and Sougiannis (1996), *JAE* 21(1) | Verified; content read (second pass) | [RePEc](https://ideas.repec.org/a/eee/jaecon/v21y1996i1p107-138.html), [full text](https://raw.rutgers.edu/docs/intangibles/Papers/the%20capitalizationamortization.pdf) |
| Linnainmaa and Roberts (2016), NBER WP 22894 | Corrected: authors confirmed | [NBER](https://www.nber.org/papers/w22894) |
| Lipson, Mortal and Schill (2011), *JFQA* 46(6) | Verified; reading corrected | [Cambridge](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/abs/on-the-scope-and-drivers-of-the-asset-growth-effect/B8CFCF68A82E273E979221EF26A77096) |
| Loughran and Ritter (1995), *JF* 50(1) | Verified | [Wiley](https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1540-6261.1995.tb05166.x) |
| Loughran and Vijh (1997), *JF* 52(5) | Verified | [Wiley](https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1540-6261.1997.tb02741.x) |
| Manconi, Peyer and Vermaelen (2019), *JFQA* | Corrected: title and venue | [DOI](https://doi.org/10.1017/s0022109018000984), [ECGI WP](https://www.ecgi.global/sites/default/files/2026-10/fin-436-2014_are_buybacks_good_for_long-term_shareholder_value_evidence_f.pdf) |
| McLean and Pontiff (2016), *JF* 71(1) | Verified; figures checked | [RePEc](https://ideas.repec.org/a/bla/jfinan/v71y2016i1p5-32.html) |
| Michaely, Thaler and Womack (1995), *JF* 50(2) | Verified; returns from the NBER version; sample counts unverified | [RePEc](https://ideas.repec.org/a/bla/jfinan/v50y1995i2p573-608.html), [NBER](https://www.nber.org/papers/w4778) |
| Mitchell and Stafford (2000), *JB* 73(3) | Verified; original quote restored (second pass) | [RePEc](https://ideas.repec.org/a/ucp/jnlbus/v73y2000i3p287-329.html) |
| Moeller, Schlingemann and Stulz (2004), *JFE* 73(2) | Verified; 2.24 points from NBER WP 9523 | [RePEc](https://ideas.repec.org/a/eee/jfinec/v73y2004i2p201-228.html), [NBER](https://www.nber.org/papers/w9523) |
| Mortal and Schill (2015), *JFQA* 50(3) | Verified; content read | [RePEc](https://ideas.repec.org/a/cup/jfinqa/v50y2015i03p477-507_00.html) |
| Peyer and Vermaelen (2009), *RFS* 22(4) | Verified | [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1365688) |
| Pontiff and Woodgate (2008), *JF* 63(2) | Verified; sample from full text (second pass) | [EconPapers](https://econpapers.repec.org/article/blajfinan/v_3a63_3ay_3a2008_3ai_3a2_3ap_3a921-945.htm) |
| Rau and Vermaelen (1998), *JFE* 49(2) | Verified; figures from the publisher page (second pass) | [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0304405X98000233), [RePEc](https://ideas.repec.org/a/eee/jfinec/v49y1998i2p223-253.html) |
| Titman, Wei and Xie (2004), *JFQA* 39(4) | Verified; 0.168% from NBER WP 9951 (second pass) | [Cambridge](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/abs/capital-investments-and-stock-returns/2C5E2AD6BEBB31D61A126FC4AB6FBFA2), [NBER](https://www.nber.org/papers/w9951) |
| Xie (2001), *Accounting Review* 76(3) | Verified record: an accruals paper, not the Ig source | [DOI](https://doi.org/10.2308/accr.2001.76.3.357) |
| Xing (2008), *RFS* 21(4) | Verified (second pass) | [RePEc](https://ideas.repec.org/a/oup/rfinst/v21y2008i4p1767-1795.html) |

**Practitioner and data sources** (pages opened, figures matched): [S&P Dow Jones Indices](https://www.spglobal.com/spdji/en/documents/research/research-sp-examining-share-repurchases-and-the-sp-buyback-indices.pdf) · [Acropolis](https://acrinv.com/stock-buybacks-finding-common-ground-amid-controversy/) · [Beyond Overton](https://beyondoverton.com/2020/04/18/share-buybacks-and-the-economic-cycle/) · [FinObservatory](https://finobservatory.org/factors) · [Man Group](https://www.man.com/insights/questioning-quality) · [Russell Investments](https://russellinvestments.com/us/blog/factor-investing-us-recessions) · [Alpha Architect](https://alphaarchitect.com/size-value-profitability-and-investment-factors-in-international-stocks/) · [SEC data sets](https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets) · [SEC readme](https://www.sec.gov/files/aqfsn_1.pdf) · [SEC APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) · [SEC final rule 33-9002](https://www.sec.gov/files/rules/final/2009/33-9002.pdf) · [CFA Institute](https://rpc.cfainstitute.org/blogs/enterprising-investor/2022/fama-and-french-the-five-factor-model-revisited)

## Unverified: do not rely on without checking

These items survived two checks without a primary source. None of the report's conclusions now depends on them; where one did, the claim above was narrowed or replaced.

| Item | What it claims | What I tried |
| --- | --- | --- |
| Cooper, Gulen and Schill (2008) sample period | US stocks, 1968–2003 | Wiley and SSRN record pages give the abstract only. The period appears only in a third-party copy of the article, which I did not count. The report now omits the period. |
| Michaely, Thaler and Womack (1995) sample counts | 561 initiations and 887 omissions, 1964–1988 | The NBER PDF had no readable text; the Wiley, NBER and SSRN abstracts give returns but no counts. The counts appear only in secondary summaries. |
| Grullon, Michaely and Swaminathan (2002) announcement return | +1.34% over three days for dividend increases (−3.71% for cuts) | The SSRN author page and journal record have no figure. Only a dissertation cites it. A 1999 draft of the paper reports 0.84% for a 1982–1993 sample, so the figure may differ by version. Not used. |
| Cakici and Zaremba (2021) size split | CMA earns 0.37% a month in small stocks and 0.11% in large stocks, 1987–2019 | The SSRN abstract and journal record give no numbers; they appear only in an Alpha Architect summary. The report keeps only the abstract's claim. |
| Hou, Xue and Zhang (2020) Ig row label | The Ig row in Table 3 cites Xie (2001) | Two reads of the full text disagree: one shows "Xie (2001)", one shows no citation. Xie (2001) is verifiably an accruals paper; Xing (2008) defines investment growth. The report credits Xing and keeps Hou, Xue and Zhang's figure. |
| Moeller, Schlingemann and Stulz, 2.24 points | Small acquirers' announcement returns are 2.24 points higher | Verified in NBER WP 9523 on the same 12,023 deals. Not confirmed in the published *JFE* text, whose abstract says "roughly two percentage points". |
| Chen, DeFond and Park (2002), 37% | Only 37% of quarterly earnings announcements include a balance sheet | The record is verified, but the 37% is not in its abstract. The report attributes it to Hou, Xue and Zhang, who cite it. |
