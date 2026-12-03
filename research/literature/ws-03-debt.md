# Debt and leverage signals for US stock returns: checked literature review

*As of 3 December 2026. Final version after two rounds of citation checking.*

Written for an explainable stock-scoring model of US large caps (S&P 500) and mid caps (S&P 400): tested point in time, long-only, rebalanced monthly.

---

## How this version was checked

Every reference was looked up, and every number or quote carrying a conclusion was checked against a source page that was actually opened. A source counts as primary if it is one of these:

- the journal or publisher page
- a RePEc/IDEAS or EconPapers record
- SSRN, NBER or a Federal Reserve working-paper page
- the authors' own page, university repository or data release

Search-result snippets were not counted. References that still could not be checked this way are listed in the last section, "Unverified: do not rely on without checking". Nothing was deleted without being listed there.

"CZ" below means Chen & Zimmermann's open-source replication. Their reproduced figures come from their own data release on Hugging Face (`OpenSourceAP/CrossSection`, Results folder, `bigSignalTable*.tex`, release 2026.10). The original-paper statistics come from their `SignalDoc.csv`. CZ follow each original paper's method and sample, so most of these figures are **equal-weighted and include microcaps**. They overstate what an S&P 500 or S&P 400 portfolio would earn.

---

## Bottom line

Debt measures do predict US stock returns, but only a small part of that evidence is likely to survive in large and mid caps.

- **Give the most weight to debt and capital flows:** net debt financing, net external financing (Bradshaw, Richardson & Sloan 2006), and change in financial liabilities. They have the strongest statistics of any debt signal. CZ reproduce net debt financing at 0.73% a month (t = 7.79) and change in financial liabilities at 0.71% (t = 11.98). Two caveats apply. Cohen & Lys (2006) find the external-financing effect is not significant once total accruals are controlled for. And the evidence is mostly equal-weighted.
- **Use distress scores only as an exclusion screen.** Distressed stocks earn low returns: the "distress puzzle". But with NYSE breakpoints and value weights the spread is not significant (Hou, Xue & Zhang 2020), and CZ class CHS failure probability and Altman Z as "not predictors". The long-short trade also loses in market rebounds (Eisdorfer & Misirli 2020).
- **Treat leverage levels, debt maturity and floating-rate exposure as risk controls, not alpha.** Low leverage fails replication (Jensen, Kelly & Pedersen 2023). Short-term and floating-rate debt carry real but conditional effects that reverse with the rate cycle.
- **Little or no evidence:** interest coverage, net debt/EBITDA and cash holdings, as standalone return predictors.

---

## 1. Leverage levels (D/E, debt/assets, net debt/EBITDA)

The sign of leverage depends on how it is defined, and the theme fails modern replication. Leverage *levels* add little standalone alpha for a large-cap or mid-cap model.

| Paper | Sample | Signal | Original result | CZ reproduction (mean %/month, t) | Source |
|---|---|---|---|---|---|
| Bhandari (1988), *JF* 43(2), 507-528 | 1948-81 (per Penman et al.); CZ code 1952-81 | Debt / market equity (market leverage) | Positive; regression t = 3.9 | 0.36, t = 2.67. Quarterly HXZ variant 0.25, t = 0.77 | [CZ release](https://huggingface.co/datasets/OpenSourceAP/CrossSection/tree/main/Results); [Penman et al. WP, fn. 14](https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2014/04/0505.pdf) |
| Fama & French (1992), *JF* 47(2), 427-465 | NYSE/AMEX/NASDAQ non-financials, Jul 1963-Dec 1990 | Book and market leverage | Opposite signs, similar size (slopes 0.50 and -0.57); the difference is B/M | Book leverage 0.25, t = 2.99. Quarterly HXZ variant -0.13, t = -1.09 | [paper PDF](https://people.hec.edu/rosu/wp-content/uploads/sites/43/2023/09/Fama-French-Cross-section-of-expected-stock-returns-1992.pdf) |
| Penman, Richardson & Tuna (2007), *JAR* 45(2), 427-467 | US, 1963-2001 | B/P split into enterprise B/P and a net-debt leverage component | Enterprise B/P positive. Given enterprise B/P, leverage is **negative**. Survives FF factors, size, beta, volatility, momentum and default risk | Net debt/price 0.52, t = 3.65. Leverage component 0.22, t = 2.78. Enterprise B/M 0.30, t = 4.06 | [EconPapers](https://econpapers.repec.org/RePEc:bla:joares:v:45:y:2007:i:2:p:427-467) |
| Caskey, Hughes & Liu (2012), *RAST* 17(2), 443-471 | US | Leverage split into target and excess | Excess leverage drives the negative relation; slow investor reaction | n/a | [IDEAS](https://ideas.repec.org/a/spr/reaccs/v17y2012i2d10.1007_s11142-011-9176-1.html) |
| George & Hwang (2010), *JFE* 96(1), 56-79 | CRSP NYSE/AMEX/NASDAQ 1965-2003, financials excluded | Leverage, distress | Low-leverage and low-distress premiums; small or insignificant before 1980, significant after | n/a | [author PDF](https://www.bauer.uh.edu/tgeorge/papers/leverage.pdf) |
| Doshi, Jacobs, Kumar & Rabinovitch (2019), *JF* 74(3), 1431-1471 | US | Unlevered returns | Value premium and volatility puzzle almost vanish on unlevered returns | n/a | [EconPapers](https://econpapers.repec.org/RePEc:bla:jfinan:v:74:y:2019:i:3:p:1431-1471) |
| Gomes & Schmid (2010), *JF* 65(2), 467-494 | Model plus US data | Leverage with investment | The leverage-return link depends on growth options. Highly levered firms tend to be mature, with safer tangible assets | n/a | [IDEAS](https://ideas.repec.org/a/bla/jfinan/v65y2010i2p467-494.html) |
| Obreja (2013), *RFS* 26(5), 1146-1189 | Model | Operating vs financial leverage | With significant operating leverage, the book-leverage premium is negative | n/a | [IDEAS](https://ideas.repec.org/a/oup/rfinst/v26y2013i5p1146-1189.html) |
| Jensen, Kelly & Pedersen (2023), *JF* 78(5), 2465-2518 | 153 factors, 93 countries; capped value weights | "Low leverage" theme | One of only two themes (with size) below a 50% replication rate; CAPM alphas insignificant. Heavily weighted in the multi-factor tangency portfolio because it hedges value and low-risk factors | n/a | [paper PDF](https://research-api.cbs.dk/ws/portalfiles/portal/95651880/theis_ingerslev_jensen_et_al_is_there_a_replication_crisis_in_finance_publishersversion.pdf) |
| Blitz (2023), SSRN 4441376 | JKP library, 150+ factors | Factor themes | Themes with a clear positive beta, including low leverage, have no alpha after controlling for beta | n/a | [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4441376) |

Penman et al. also note that Bhandari's positive link appears mainly before 1966.

**Net debt/EBITDA.** No paper tests it as a standalone cross-sectional predictor. Its nearest relative is the enterprise multiple, EV/EBITDA. Loughran & Wellman (2011, *JFQA* 46(6), 1629-1650) build an EM factor that earns 5.28% a year ([EconPapers](https://econpapers.repec.org/RePEc:cup:jfinqa:v:46:y:2012:i:06:p:1629-1650_00)); CZ reproduce it at 0.85%/month, t = 5.55. That is a valuation signal, not a leverage signal.

---

## 2. Interest coverage

No peer-reviewed US study found here tests interest coverage as a standalone return predictor. Use it only as an exclusion flag.

- **Academic.** Avramov, Chordia, Jostova & Philipov define interest coverage as EBIT over interest expense. They use it only to show that low-rated firms' fundamentals deteriorate around downgrades ([working-paper version, FDIC CFR 2011-02](https://www.fdic.gov/analysis/cfr/working-papers/2011/2011-02.pdf); published *JFE* 108(1), 2013).
- **Indirect.** Leverage and the O- and Z-scores enter the "safety" part of Quality Minus Junk (Asness, Frazzini & Pedersen 2019, *RAST* 24(1), 34-112; [publisher version](https://research-api.cbs.dk/ws/portalfiles/portal/60211462/lasse_heje_pedersen_et_al_quality_minus_junk_publishersversion.pdf)).
- **Practitioner, unrefereed.** [Stanley, QuantRocket blog, 6 Sep 2023](https://www.quantrocket.com/blog/financial-distress-factors/). Sharadar data, Feb 1999 to Jun 2023.
  - A "zombie" has interest coverage below 1 and debt/equity above the median; "distressed" means Altman Z below 0.
  - Distressed stocks lag in every market-cap quartile, most cleanly among low-volatility stocks.
  - Median coverage fell from about 7x to about 4x over the 2010s.
  - No t-statistics or alphas are given.

---

## 3. Changes in leverage and net debt issuance

This is the strongest family: firms that raise debt or equity earn lower future returns. The evidence is mostly equal-weighted, though, and it overlaps with accrual and investment signals.

| Paper | Sample | Signal | Original result | CZ reproduction (mean %/month, t) | Source |
|---|---|---|---|---|---|
| Bradshaw, Richardson & Sloan (2006), *JAE* 42(1-2), 53-85 | US, 1971-2000 | Net debt financing, net equity financing, their sum XFIN, scaled by average assets | Negative. Portfolio-sort t: debt 6.9, equity 3.8, XFIN 5.7. Interpreted as misvaluation | Debt 0.73, t = 7.79. Equity 0.68, t = 2.85. XFIN 1.07, t = 4.66 | [IDEAS](https://ideas.repec.org/a/eee/jaecon/v42y2006i1-2p53-85.html); [CZ release](https://huggingface.co/datasets/OpenSourceAP/CrossSection/resolve/main/Results/bigSignalTableClear.tex) |
| Cohen & Lys (2006), *JAE* 42(1-2), 87-105 | Same as BRS | XFIN plus total accruals | After controlling for total accruals, XFIN is **not statistically significant** | n/a | [Kellogg page](https://www.kellogg.northwestern.edu/academics-research/research/detail/2006/weighing-the-evidence-on-the-relation-between-external-corporate/) |
| Richardson, Sloan, Soliman & Tuna (2005), *JAE* 39(3), 437-485 | US, 1962-2001 | Change in financial liabilities; change in net financial assets | Regression t = 8 and 6 | 0.71, t = 11.98; 0.54, t = 8.78 | [IDEAS](https://ideas.repec.org/a/eee/jaecon/v39y2005i3p437-485.html) |
| Lyandres, Sun & Zhang (2008), *RFS* 21(6), 2825-2855 | US, 1970-2005 | Composite debt issuance | CAPM-alpha t = 8.6. An investment factor cuts SEO underperformance by about 75%, IPO by 80% and convertible-debt by 50% | 0.31, t = 5.17 | [EconPapers](https://econpapers.repec.org/RePEc:oup:rfinst:v:21:y:2008:i:6:p:2825-2855) |
| Spiess & Affleck-Graves (1999), *JFE* 54(1), 45-73 | Straight and convertible debt offerings, 1975-1989 | Post-issue drift | Long-run underperformance, worse for smaller, younger, NASDAQ-listed and speculative-grade issuers | 0.16, t = 2.79 | [paper PDF](https://www.econ.sdu.edu.cn/__local/B/EB/7F/7445F8EF8E971A82502709634E5_42038444_2CD8F.pdf?e=.pdf); [IDEAS](https://ideas.repec.org/a/eee/jfinec/v54y1999i1p45-73.html) |
| Pontiff & Woodgate (2008), *JF* 63(2), 921-945 | US | One-year share issuance | Strong after 1970; not significant before 1970 for most holding periods | 0.69, t = 4.21 | [EconPapers](https://econpapers.repec.org/RePEc:bla:jfinan:v:63:y:2008:i:2:p:921-945) |
| McLean, Pontiff & Watanabe (2009), *JFE* 94(1), 1-17 | Non-US stocks, 41 countries | Share issuance | Robust across both small and large firms | n/a | [EconPapers](https://econpapers.repec.org/RePEc:eee:jfinec:v:94:y:2009:i:1:p:1-17) |

**Size.** None of these papers reports S&P 500 or S&P 400 results separately. The two clues point in different directions. Spiess & Affleck-Graves find weaker issuers underperform more. McLean, Pontiff & Watanabe find the share-issuance effect in large non-US firms too.

**Long-only.** None of the papers splits the spread into long and short legs. *Inference, not sourced:* penalize heavy issuers rather than expect net repayers to outperform strongly.

**Removed from this family: Valta (2016).** The report originally grouped Valta's convertible-debt signal with the issuance anomalies. Valta's abstract says expected returns are **higher** for firms with more secured or convertible debt ([Cambridge page](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/strategic-default-debt-structure-and-stock-returns/E68AD030B31B9D4E20BDA3B7EA881040)). CZ code the indicator with a negative sign and reproduce 0.38%/month (t = 4.28). The direction is unresolved (see the last section).

---

## 4. Distress scores and the distress puzzle

Distressed stocks earn low returns, but the effect sits in small, illiquid, hard-to-short names. It is not significant in value-weighted tests that use NYSE breakpoints.

| Paper | Sample | Signal | Result | Source |
|---|---|---|---|---|
| Campbell, Hilscher & Szilagyi (2008), *JF* 63(6), 2899-2939 | Failure model 1963-2003; return tests 1981-2003 | Dynamic logit failure probability (leverage, profitability, past returns, volatility, cash, M/B, size, price) | Returns fall almost monotonically with failure risk. Riskiest 1%: -17.0% a year excess return. Portfolios past the 60th percentile have significant negative alphas. Average 12-month failure probability is about 1 bp for the safest 5%, 34 bp for the riskiest 5% and 80 bp for the riskiest 1%. Holds in all size quintiles, strongest in small stocks | [NBER WP 12362](https://www.nber.org/system/files/working_papers/w12362/w12362.pdf) |
| CZ replication | Original methods | CHS failure probability; Altman Z; Ohlson O-score | Failure probability 0.56%/month, t = 1.25, "not predictor". Z-score -0.32, t = -1.09, "not predictor". O-score 1.03, t = 3.44 (original t = 3.36) | [CZ release](https://huggingface.co/datasets/OpenSourceAP/CrossSection/tree/main/Results) |
| Hou, Xue & Zhang (2020), *RFS* 33(5), 2019-2133 | Jul 1976-Dec 2016 for this anomaly | CHS failure probability | NYSE breakpoints, value-weighted: **-0.39%/month (t = -1.35)**. All-stock breakpoints, value-weighted: **-0.55% (t = -1.5)**. Z- and O-score have even weaker forecasting power | [paper PDF](https://theinvestmentcapm.com/uploads/1/2/2/6/122679606/houxuezhang2019rfs.pdf) |
| Griffin & Lemmon (2002), *JF* 57(5), 2317-2336 | Jul 1965-Jun 1996 | O-score x B/M | In the top O-score quintile, the low-B/M firms earn returns close to (slightly below) the risk-free rate; high-B/M firms there earn about 20.8% a year. Low returns come from distressed growth firms, consistent with mispricing | [paper PDF](https://www.sem.tsinghua.edu.cn/__local/6/35/EB/0C52485F4E857DCEA13F0D538F5_C4BD3E8B_25DAC.pdf?e=.pdf) |
| Kim (2013), *RAST* 18(2), 291-323 | US | The nine O-score components | Only funds from operations predicts returns, through operating cash flows. The anomaly may reflect mispricing of the cash-flow versus accrual parts of earnings | [Springer](https://link.springer.com/article/10.1007/s11142-012-9206-7) |
| Avramov, Chordia, Jostova & Philipov (2009), *JFM* 12(3), 469-499 | S&P-rated firms | Credit rating | Low-rated stocks (4.2% of total market cap) underperform during financial distress | [HUJI record](https://cris.huji.ac.il/en/publications/credit-ratings-and-the-cross-section-of-stock-returns/) |
| Avramov et al. (2013), *JFE* 108(1), 139-159 | Rated firms | Anomalies by credit risk | Momentum, credit risk, dispersion, idiosyncratic volatility and investment strategies profit from **shorting** high-credit-risk firms. The **value** strategy profits from **long** positions in high-risk firms that survive | [HUJI record](https://cris.huji.ac.il/en/publications/anomalies-and-financial-distress/) |
| Avramov et al. (2022), *Review of Finance* 26(2), 355-405 | Stocks and corporate bonds | Credit risk | The distress anomaly extends to corporate bonds; called an unresolved puzzle | [RoF page](https://revfin.org/the-distress-anomaly-is-deeper-than-you-think-evidence-from-stocks-and-bonds/) |
| Eisdorfer & Misirli (2020), *Management Science* 66(6), 2452-2473 | US | CHS and other measures | The anomaly does not hold in downturns. Distressed stocks' betas jump in bear markets, so healthy-minus-distressed loses significantly in rebounds | [EconPapers](https://econpapers.repec.org/RePEc:inm:ormnsc:v:66:y:2020:i:6:p:2452-2473) |

**Explanations offered for the puzzle:**

- **Shareholder advantage.** Garlappi, Shu & Yan (2008, *RFS* 21(6), 2743-2778) use Moody's KMV EDFs. Default probability and returns are upward-sloping where shareholders gain little in renegotiation, and humped then downward-sloping where they gain a lot ([IDEAS](https://ideas.repec.org/a/oup/rfinst/v21y2008i6p2743-2778.html)). Garlappi & Yan (2011, *JF* 66(3), 789-822) extend this idea; only its bibliographic record was confirmed ([IDEAS](https://ideas.repec.org/a/bla/jfinan/v66y2011i3p789-822.html)).
- **Endogenous leverage.** George & Hwang (2010), section 1.
- **Credit-risk premia.** Friewald, Wagner & Zechner (2014, *JF* 69(6), 2419-2469): stock returns *rise* with credit-risk premia estimated from CDS spreads, information that physical or risk-neutral default probabilities miss ([EconPapers](https://econpapers.repec.org/RePEc:bla:jfinan:v:69:y:2014:i:6:p:2419-2469)).
- **Ex-ante expected returns.** Chava & Purnanandam (2010, *RFS* 23(6), 2523-2559) use the implied cost of capital and find a *positive* link with default risk. Investors were negatively surprised by high-default-risk stocks in the 1980s, and the realized-return evidence is much weaker in 1952-1980 ([IDEAS](https://ideas.repec.org/a/oup/rfinst/v23y2010i6p2523-2559.html)).

**Long-only.** Inside the S&P 500 and 400, use CHS failure probability or the O-score to *exclude* a small worst tail. Eisdorfer & Misirli's result argues for a hard exclusion rather than a graded tilt, because the tilt gives back its gains in rebounds.

---

## 5. Debt maturity and refinancing risk

Short-term debt carries a positive return premium. It reflects systematic risk, not mispricing, so treat it as a risk control.

- Friewald, Nagler & Wagner (2022, *JF* 77(4), 2287-2329) find that short-term leverage carries a positive premium and long-term leverage does not. The difference reflects higher equity exposure to systematic risk, and a model of debt-rollover risk reproduces it ([authors' department page](https://finance.unibocconi.eu/news/debt-refinancing-and-equity-returns-florian-nagler-accepted-journal-finance-july-2021)).
- Bocconi University's article on the paper adds two details ([Bocconi page](https://www.unibocconi.it/en/news/short-term-debt-comes-penalty-cost-equity)). Short-term debt means maturity under three years, and "refinancing intensity" is short-term over total leverage. High-intensity firms earn about 2% a year more. These two details were not checked against the paper text (see the last section).
- **Implication.** A high short-term-debt tilt raises expected return and tail risk together. Use it as a risk control, or as an interaction with distress, not as a positive score. The evidence is mixed, because it rests on one major paper.

---

## 6. Interest-rate changes and leveraged firms

Floating-rate and short-maturity debt make a stock more sensitive to rate surprises. That is a conditional rate beta, not an unconditional alpha.

| Paper | Sample | Finding | Source |
|---|---|---|---|
| Gürkaynak, Karasoy-Can & Lee (2022), *JF* 77(4), 2375-2421 | Firm stock moves around FOMC announcements; holds for S&P 500 firms | Price reactions depend on the type and maturity of firms' debt and on forward guidance, at and away from the zero lower bound. Cash-flow exposure predicts later investment, assets and net worth | [EconPapers (JF)](https://econpapers.repec.org/RePEc:bla:jfinan:v:77:y:2022:i:4:p:2375-2421); [CESifo WP](https://econpapers.repec.org/RePEc:ces:ceswps:_7898) |
| Ippolito, Ozdagli & Perez-Orive (2018), *J. Monetary Econ.* 95, 49-71 | US firms | Firms with more unhedged floating-rate bank debt show stronger stock-price sensitivity to policy; the effect disappears at the zero lower bound | [EconPapers](https://econpapers.repec.org/RePEc:eee:moneco:v:95:y:2018:i:c:p:49-71) |
| Ozdagli (2018), *RFS* 31(10), 3895-3936 | US | Firms with greater information frictions react **less** to monetary policy | [EconPapers](https://econpapers.repec.org/RePEc:oup:rfinst:v:31:y:2018:i:10:p:3895-3936.) |
| Ozdagli & Velikov (2020), *JFE* 135(2), 320-339 | US | Stocks that react more positively to easing earn **lower** average returns; a long-short strategy has an annualized Sharpe ratio of 0.77 | [EconPapers](https://econpapers.repec.org/RePEc:eee:jfinec:v:135:y:2020:i:2:p:320-339) |
| Chava & Hsu (2020), *RFS* 33(9), 4367-4402 | US | After surprise hikes, financially constrained firms earn lower returns than unconstrained firms (higher after cuts), with a lag of about three to four days | [IDEAS](https://ideas.repec.org/a/oup/rfinst/v33y2020i9p4367-4402..html) |
| Ottonello & Winberry (2020), *Econometrica* 88(6), 2473-2502 | US firms | Low-default-risk firms' **investment** responds most to monetary shocks (real activity, not returns) | [IDEAS](https://ideas.repec.org/a/wly/emetrp/v88y2020i6p2473-2502.html) |
| Fang & Nini, "Go with the Flow" (AEA 2026 program; Dec 2025 draft) | US speculative-grade public firms | Floating-rate exposure accounts for about $1 trillion less capex in the 2022-23 tightening. Firms with more floating-rate debt have worse stock returns after tightening surprises | [AEA page](https://www.aeaweb.org/conference/2026/program/paper/th52b3br) |
| Kerola, Laine & Paavola, Bank of Finland DP 7/2025 | Euro area, AnaCredit, 2022 tightening | Firms with a high floating-rate share cut investment-related borrowing by about 4-5% more | [SUERF brief](https://www.suerf.org/publications/suerf-policy-notes-and-briefs/when-rates-rise-fast-borrowing-falls-unevenly-why-floating-rate-corporate-loans-matter-for-monetary-transmission/) |

**Gap.** No peer-reviewed paper found here reports US cross-sectional return *spreads* sorted on leverage for 2022-2023. The US event-response evidence (Fang & Nini; Ippolito et al.; Gürkaynak et al.) points the same way.

---

## 7. Net cash and cash holdings

High-cash firms have earned more on average, but the effect is a regime-dependent risk premium and has been unstable recently. Do not reward cash for its own sake.

| Paper | Sample | Finding | Source |
|---|---|---|---|
| Palazzo (2012), *JFE* 104(1), 162-185 | US public firms; CZ sample 1972-2009 | Precautionary cash implies a positive cash-return link, stronger for firms with fewer growth options. Original sort t = 2.14; CZ reproduce 0.69%/month, t = 2.95 | [EconPapers](https://econpapers.repec.org/RePEc:eee:jfinec:v:104:y:2012:i:1:p:162-185) |
| Simutin (2010), *Financial Management* 39(3), 1197-1222 | US | High-minus-low excess cash earns about 5% a year (6% after three-factor adjustment). High-cash firms have higher betas and do worse in downturns | [EconPapers](https://econpapers.repec.org/RePEc:bla:finmgt:v:39:y:2010:i:3:p:1197-1222) |
| Jensen, T.K. (2022), *JFQA* 57(3), 1174-1203 | US | The positive cash-return link exists only in constrained funding environments and is stronger in R&D firms | [EconPapers](https://econpapers.repec.org/RePEc:cup:jfinqa:v:57:y:2022:i:3:p:1174-1203_12) |
| Cleary & Sonmez (2019), *J. Accounting and Finance* 16(8) | US, three decades | Excess returns peak in the 1980s and early 2000s, fade when cash is scaled by sales or EBITDA, and appear to vanish in the latest period | [journal page](https://articlegateway.com/index.php/JAF/article/view/1084) |

**Net cash** is the negative of net debt. Its cleanest verified use is Penman, Richardson & Tuna's net debt-to-price, taken given enterprise B/P (section 1).

---

## 8. Disagreements, behaviour since 2010, long-only use

Weighting and microcaps explain most of the disagreement. No paper found here gives post-2010 S&P 500 or S&P 400 numbers for these signals.

**Why studies disagree**

- **Weighting and microcaps.** Chen & Zimmermann (2022, *Critical Finance Review* 11(2), 207-264; [EconPapers](https://econpapers.repec.org/RePEc:now:jnlcfr:104.00000112)):
  - Value-weighting, or dropping stocks below the NYSE 20th percentile, cuts the typical mean return from about 60 to about 40 bps a month. That is roughly a one-third cut.
  - They argue much of HXZ's failure rate comes from "anomalies" that were never significant in the original papers ([FEDS version](https://www.federalreserve.gov/econres/feds/files/2021-037pap.pdf)).
- **Definition.** Market leverage is priced positively. Book leverage, and net debt given enterprise B/P, are priced negatively.
- **Risk vs mispricing.** Maturity and cash are framed as risk premia; issuance and distress as mispricing. Risk premia bring drawdowns in bad states; mispricing tends to decay after publication.
- **Distress measure.** Different measures give different shapes:
  - Accounting scores and the CHS logit: returns fall as distress rises.
  - KMV EDFs with shareholder advantage: hump-shaped.
  - Ex-ante implied cost of capital, and CDS-implied premia: positive.
- **Period.** George & Hwang find the leverage and distress premia small before 1980. Pontiff & Woodgate find issuance insignificant before 1970. Chava & Purnanandam find realized-return evidence weaker in 1952-1980.

**Decay after publication**

- McLean & Pontiff (*JF*, 2016): across 97 predictors, returns are 26% lower out of sample and 58% lower after publication ([paper PDF](https://tevgeniou.github.io/EquityRiskFactors/bibliography/AcademicReviewFactor.pdf)).
- Jensen, Kelly & Pedersen:
  - Average in-sample alpha is 0.49% a month against 0.26% out of sample, a 47% decline.
  - Replication rates are 77.3% in mega caps, 79.8% in large, and 85.7% in small and micro.
  - Cross-cluster alpha dispersion is 0.26% in mega caps against 0.48% in micro caps (Table I).
- Green, Hand & Zhang (2017, *RFS* 30(12), 4389-4436): outside microcaps, predictability "sharply fell in 2003". Only two characteristics stayed independent predictors after that, and characteristic-based hedge returns have been insignificant since 2003 ([EconPapers](https://econpapers.repec.org/RePEc:oup:rfinst:v:30:y:2017:i:12:p:4389-4436.)).
- **Planning number:** expect at most one-third to one-half of published magnitudes, and weaker signals in the S&P 500 than in the S&P 400.

**Since 2010**

- The "Debt Issuance" theme is not one of the two themes that fail JKP's replication. *That is an inference: JKP name only low leverage and size as failing.*
- HXZ's sample runs to 2016 and shows no significant value-weighted distress spread.
- The cash effect looks unstable (Cleary & Sonmez).
- ASC 842 brought operating leases onto balance sheets in 2019Q1. Reported leverage spiked, but adjusted leverage rose only 0.3pp (aggregate) and 0.8pp (median) ([Palazzo & Yang, FEDS Note, 13 Dec 2019](https://www.federalreserve.gov/econres/notes/feds-notes/spike-in-2019Q1-leverage-ratios-20191213.htm)). Neutralize this break in any signal based on changes in leverage.

**Long-only**

- Distress and credit-risk spreads come mainly from a short leg of a small, illiquid tail, so use them to *exclude*.
- One exception favours the long side: Avramov et al. (2013) trace the value effect to long positions in high-risk firms that survive.
- The papers do not split issuance spreads by leg; penalize heavy issuers.
- Leverage levels, debt maturity and cash are risk exposures: keep them as controls.

---

## 9. Data, point-in-time construction, and financials

From about 2011, when XBRL covered every filer, all of these signals can be built from free SEC EDGAR XBRL data. Pre-2011 history, clean maturity buckets and delisting returns need paid data (Compustat, CRSP).

**Fields** (Compustat names in brackets):

- **Balance sheet:** assets [AT], long-term debt [DLTT], debt in current liabilities [DLC], cash and short-term investments [CHE], book equity [CEQ, PSTK], total liabilities [LT].
- **Income statement:** operating income [OIADP], interest expense [XINT], depreciation [DP], pretax income [PI].
- **Cash-flow statement:** debt issued [DLTIS], debt repaid [DLTR], change in current debt [DLCCH], stock sold [SSTK], buybacks [PRSTKC], dividends [DV].
- **Maturity:** Compustat DD1-DD5; coverage of the XBRL debt-maturity tags is uneven.
- **Market and rates:** price, shares and daily returns (for market leverage and the CHS inputs); FRED for rates and spreads.

**XBRL coverage.** The SEC phased XBRL in over three years ([SEC compliance guide](https://www.sec.gov/files/interactivedata-secg.htm)):

1. Large accelerated filers with over $5 billion of public float (about 500 companies): periods ending on or after 15 June 2009.
2. All other large accelerated filers: from 15 June 2010.
3. All remaining filers: from 15 June 2011.

**Point-in-time rules**

- Use each fact's filing date (EDGAR Financial Statement Data Sets or the companyfacts API) and take the first-reported value at each rebalance.
- If no filing date is available, lag the data. JKP assume accounting data become public 4 months after the fiscal period ends ([JKP documentation](https://jkpfactors.s3.amazonaws.com/documents/Documentation.pdf)). CZ's code sets availability at the report month plus six months (their GitHub repository, `Docs/CRSP-v2-Migration.md`, `time_avail_m`).
- Use point-in-time index membership to avoid survivorship bias.
- Validate your constructions against the free CZ data and the JKP factors.

**Banks, insurers and REITs**

- The core studies exclude financials. Fama & French (1992) do so because high leverage is normal for these firms and means something different. George & Hwang also exclude them.
- **Banks.** Venmans (2021, *JIFMIM* 75, 101425) studies US banks over 1973-2019. Low-capital banks earn *lower* returns than mid-capital banks, with negative alphas ([LSE record](https://researchonline.lse.ac.uk/id/eprint/111907)).
- **REITs in 2022.** The FTSE Nareit All Equity REITs index returned -24.95%, against -18.11% for the S&P 500 ([Nareit fact sheet, Dec 2022](https://www.reit.com/sites/default/files/2023-01/MediaFactSheet_Dec-2022.pdf)).
- **For the model.** Set debt signals to neutral for financials and real estate, or build sector-specific versions (bank capital ratios; REIT debt/EBITDA and fixed-charge coverage). Rank leverage within industry.

---

## 10. Ranked summary

The large-cap and mid-cap columns are judgments from the weighting and size evidence. None of the papers measures the S&P 500 or S&P 400 directly.

| Rank | Signal | Evidence | Large caps? | Mid caps? | Data (free source) |
|---|---|---|---|---|---|
| 1 | Net debt financing / net external financing, scaled by assets | Strong, but overlaps with accruals (Cohen & Lys) | Probably, at smaller size | Yes, likely stronger | Cash-flow issuance and repayment, buybacks, assets (EDGAR XBRL) |
| 2 | Change in financial liabilities / net financial assets | Strong in sample, less tested out of sample | Probably, at smaller size | Yes | Debt, cash and investments in two periods (EDGAR XBRL) |
| 3 | Distress probability (CHS, O-score), as an exclusion screen | Mixed: strong equal-weighted, not significant value-weighted, loses in rebounds | Weak; drop only the extreme tail | Mixed; more distressed names | Fundamentals plus daily prices (EDGAR + prices; CRSP, paid, for delisting returns) |
| 4 | Net debt-to-price, given enterprise B/P | Mixed | Unclear | Unclear | Debt, cash, preferred, book equity, market cap (EDGAR + prices) |
| 5 | Short-term debt share (refinancing intensity) | Mixed: one JF paper; a risk premium | Risk control | Risk control | Current debt, total debt, maturity tags (XBRL, uneven; Compustat DD1-DD3, paid) |
| 6 | Floating-rate or short-maturity exposure x rate shocks | Strong as a sensitivity; none as alpha | Yes, as risk (S&P 500 evidence) | Likely, as risk | 10-K debt notes, FOMC surprises, FRED |
| 7 | Leverage level: D/E, debt/assets | Weak: fails JKP replication; sign flips by definition | Hedge in a composite only | Same | Debt, assets, book and market equity (EDGAR + prices) |
| 8 | Cash holdings / excess cash / net cash | Weak: regime-dependent, unstable lately | No | Weak | Cash, assets (EDGAR XBRL) |
| 9 | Altman Z alone | Weak: "not predictor" in CZ (t about -1.1) | No | No | Working capital, retained earnings, EBIT, sales, assets, market cap |
| 10 | Interest coverage | None (practitioner evidence only) | Zombie flag only | Zombie flag only | Operating income, interest expense (EDGAR XBRL) |
| 11 | Net debt/EBITDA | None | No evidence | No evidence | Debt, cash, operating income, D&A (EDGAR XBRL) |

*Not ranked:* Valta's convertible or secured debt share. Its direction is unresolved (see the next section).

---

## Unverified: do not rely on without checking

Each line gives what was claimed and what was tried. The report above does not depend on any of these. Where a conclusion leaned on one of them, it was replaced with a verified source or narrowed.

1. **Bhandari (1988), the paper's own record and sample.** Claimed: a NYSE-only sample. Tried: the Wiley abstract page and the JSTOR page (both blocked). The sample years now come from Penman et al.'s working paper; the "NYSE-only" claim was dropped.
2. **Dichev (1998), the paper's own record.** Claimed: high bankruptcy-risk firms earn lower returns since 1980. Tried: the Wiley abstract, the IDEAS and EconPapers records (all blocked) and EconBiz (bot block). The distress conclusions now rest on Campbell, Hilscher & Szilagyi, Hou, Xue & Zhang, and the CZ reproduction.
3. **Friewald, Nagler & Wagner (2022): maturity cutoff and premium size.** Claimed: short-term debt is maturity under three years, and the premium is about 2% a year. These come only from Bocconi University's article. Tried: SSRN, the Wiley full text and abstract, and the CBS repository PDF (all failed to load). The main finding is verified from the authors' department page.
4. **Blitz (2023), journal publication.** Claimed: *Journal of Portfolio Management* 50(3), 74-89, 2024. Tried: the pm-research page and the DOI resolver (both unreachable). The SSRN paper is verified and is what the report cites.
5. **Blitz, low-leverage detail.** Claimed: 5 of 11 low-leverage factors had negative average returns, with an average premium of about 0.4% a year. This comes only from a secondary summary (Alpha Architect). Tried: the SSRN page, whose abstract does not give it. Removed from the report.
6. **Simutin (2010), size and value-weighted figures.** Claimed: 0.81% a month in the smallest size group, and about 0.4% a month value-weighted. Tried: the EconPapers abstract, which has neither; the 0.4% came from a CXO Advisory summary. Narrowed to the abstract's 5-6% a year.
7. **Valta (2016), empirical direction.** The abstract says expected returns are higher with more convertible or secured debt. CZ code the indicator with a negative sign (0.38%/month, t = 4.28). Tried: the Bern and Cambridge full texts (robots-blocked or abstract only). Kept out of the ranking.
8. **Bradshaw, Richardson & Sloan (2006), analyst over-optimism.** Claimed: net external financing goes with over-optimistic analyst forecasts. Tried: the ScienceDirect abstract (blocked) and IDEAS (no abstract). The misvaluation reading is confirmed only through Cohen & Lys's description of BRS.
9. **Garlappi & Yan (2011), content.** Claimed: shareholder recovery makes expected returns hump-shaped in default risk. Tried: IDEAS (record only, no abstract). The point now rests on Garlappi, Shu & Yan (2008).
10. **CZ reproduction tables, column labels.** The `.tex` tables have no header row. The two numeric columns were read as the long-short mean return (% a month) and its t-statistic. That reading fits the values and the CZ paper, but the labels themselves were not seen.
11. **Interest-coverage evidence in the published Avramov et al. (2013).** The definition and its use around downgrades were confirmed only in the FDIC working-paper version, not the published *JFE* article.

---

## Citation check summary

| Reference | Status | How checked |
|---|---|---|
| Asness, Frazzini & Pedersen 2019 | Verified | Publisher PDF |
| Avramov et al. 2007, 2009, 2013, 2022 | Verified | HUJI records; RoF page |
| Bhandari 1988 | Partial (item 1) | Via Penman et al. WP and CZ release |
| Blitz 2023 | SSRN verified; journal unverified (items 4-5) | SSRN |
| Bradshaw, Richardson & Sloan 2006 | Verified; one claim unverified (item 8) | IDEAS; CZ release |
| Campbell, Hilscher & Szilagyi 2008 | Verified | NBER WP text |
| Caskey, Hughes & Liu 2012 | Verified | IDEAS |
| Chava & Hsu 2020 | Verified | IDEAS |
| Chava & Purnanandam 2010 | Verified (was unchecked) | IDEAS |
| Chen & Zimmermann 2022 and data release | Verified; column labels inferred (item 10) | EconPapers; FEDS PDF; Hugging Face; GitHub |
| Cleary & Sonmez 2019 | Verified | Journal page |
| Cohen & Lys 2006 | Verified | Kellogg page |
| Dichev 1998 | Unverified record (item 2) | Blocked |
| Doshi et al. 2019 | Verified | EconPapers |
| Eisdorfer & Misirli 2020 | Verified | EconPapers |
| Fama & French 1992 | Verified | Paper PDF |
| Fang & Nini 2025 | Verified (working paper) | AEA page |
| Friewald, Nagler & Wagner 2022 | Main finding verified; details unverified (item 3) | Authors' department page; Bocconi article |
| Friewald, Wagner & Zechner 2014 | Verified | EconPapers |
| Garlappi, Shu & Yan 2008 | Verified | IDEAS |
| Garlappi & Yan 2011 | Record verified; content unverified (item 9) | IDEAS |
| George & Hwang 2010 | Verified | Author PDF |
| Gomes & Schmid 2010 | Verified (was unchecked) | IDEAS |
| Green, Hand & Zhang 2017 | Verified (was unchecked) | EconPapers |
| Griffin & Lemmon 2002 | Verified; claim corrected | Paper PDF |
| Gürkaynak et al. 2022 | Verified | EconPapers (JF and CESifo) |
| Hou, Xue & Zhang 2020 | Verified | Paper PDF |
| Ippolito, Ozdagli & Perez-Orive 2018 | Verified | EconPapers |
| Jensen, Kelly & Pedersen 2023 | Verified | Publisher PDF |
| Jensen, T.K. 2022 | Verified | EconPapers |
| Kerola, Laine & Paavola 2025 | Verified | SUERF |
| Kim 2013 | Verified | Springer |
| Loughran & Wellman 2011 | Verified | EconPapers |
| Lyandres, Sun & Zhang 2008 | Verified | EconPapers |
| McLean & Pontiff 2016 | Verified | Paper PDF |
| McLean, Pontiff & Watanabe 2009 | Verified | EconPapers |
| Nareit fact sheet Dec 2022 | Verified | Nareit PDF |
| Obreja 2013 | Verified (was unchecked) | IDEAS |
| Ottonello & Winberry 2020 | Verified (was unchecked) | IDEAS |
| Ozdagli 2018 | Verified | EconPapers |
| Ozdagli & Velikov 2020 | Verified | EconPapers |
| Palazzo 2012 | Verified | EconPapers |
| Palazzo & Yang 2019 | Verified | Federal Reserve page |
| Penman, Richardson & Tuna 2007 | Verified | EconPapers; WP |
| Pontiff & Woodgate 2008 | Verified | EconPapers |
| QuantRocket (Stanley 2023) | Verified (unrefereed blog) | Blog page |
| Richardson et al. 2005 | Verified | IDEAS; CZ release |
| SEC XBRL phase-in | Verified | SEC page |
| Simutin 2010 | Verified; details unverified (item 6) | EconPapers |
| Spiess & Affleck-Graves 1999 | Verified | Paper PDF; IDEAS |
| Valta 2016 | Verified; direction unresolved (item 7) | Cambridge page |
| Venmans 2021 | Verified | LSE record |
