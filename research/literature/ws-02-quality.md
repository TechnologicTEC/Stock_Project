# Do Profitability and Earnings-Quality Measures Predict US Stock Returns?

*A literature review for a point-in-time, long-only, monthly-rebalanced S&P 500 / S&P 400 scoring model. As of 2 December 2026.*

> **How to read this version.** Every paper below was matched to a journal, RePEc, NBER, SSRN or arXiv record. Every figure was checked against the source text, or recomputed from the primary dataset (Ken French's data library, AQR's QMJ file, SEC EDGAR, ETF prices). Anything I could not verify is **not** used in the body. It is listed in the final section, *Unverified: do not rely on without checking*.

---

## Bottom line

**Profitability predicts US stock returns.** Most "earnings quality" signals add little once profitability is in the model.

- **Build the quality core on asset-scaled profitability.**
  - Use cash-based operating profitability or operating profitability.
  - Gross profits-to-assets (GP/A) is the simplest version.
  - In Novy-Marx's Russell 1000 tests (1963–2013), GP/A earns a three-factor alpha of 4.99%/yr (t=4.60).
  - Long-only, it is the only one of seven quality measures with a significant CAPM alpha.
- **Treat the other signals as secondary.** This covers accruals, the F-score, ROIC, margin stability and earnings volatility. They are absorbed by profitability, concentrated in small stocks, or not return predictors at all.
- **Expect much less after publication.**
  - Published predictors earn 58% less post-publication on average (McLean & Pontiff 2016).
  - The Fama-French profitability factor (RMW) is still positive since 2010, but only 1.7%/yr (t=0.89), recomputed from Ken French's data.
  - US quality-minus-junk (QMJ) has averaged 0.12%/month since 2017 (t=0.39), recomputed from AQR's data.

### Key findings

1. **In large caps, profitability pays mostly as alpha, not raw return.**
   - Russell 1000 GP/A long/short: 1.95%/yr excess (t=1.49), but 4.99%/yr three-factor alpha (t=4.60).
   - Profitable firms tilt toward growth, so profitability works best alongside value.
2. **The measure matters.**
   - Operating profitability beats gross profitability, and cash-based beats operating (Ball et al. 2015, 2016).
   - Gross margin alone earns 0.02%/month (t=0.15).
3. **Earnings-quality signals are largely absorbed by profitability.**
   - Cash-based operating profitability subsumes accruals.
   - In the Russell 1000, the F-score's alpha becomes insignificant once gross profitability is controlled for.
4. **Size dependence is moderate for profitability.**
   - In Ball et al. (2015), the raw operating-profitability spread is insignificant in the largest size quintile.
   - Its alpha there is still 49 bp/month (t=4.04).
5. **No study tests the S&P 400 directly.** Mid-cap conclusions here come from Russell 2000 or NYSE "small" (20th–50th percentile) splits.

---

## Signal 1: Gross profitability (Novy-Marx)

**Papers**
- Novy-Marx (2013), "The other side of value: The gross profitability premium," *Journal of Financial Economics* 108(1), 1–28.
  - Sample: US stocks, July 1963–December 2010, excluding financials.
- Novy-Marx, "Quality Investing" (working paper, University of Rochester).
  - Sample: July 1963–December 2013.
  - Portfolios: value-weighted top/bottom 30% with NYSE breakpoints.

**Signal:** (revenue − COGS) / total assets.

**Effect size: 2013 paper** (all figures confirmed in the published JFE version)

- GP/A has roughly the same predictive power as book-to-market.
- Among the largest stocks, the profitability spread is 26 bp/month (t=1.88), versus 14 bp (t=0.95) for value.
- Large-cap profitability and value strategies correlate at −0.58.
  - Their Sharpe ratios are 0.27 and 0.14; a 50/50 mix reaches 0.44.
- Conditioning on book-to-market raises the large-cap spread from 0.29% to 0.45%/month. These figures were read from the 2012 working-paper appendix.
- A gross-margin sort earns 0.02%/month (t=0.15).

**Effect size: "Quality Investing" (%/yr, t)**

| Universe | Excess return | 3-factor alpha |
|---|---|---|
| All stocks | 2.70 (2.15) | 5.21 (4.65) |
| Russell 1000 | 1.95 (1.49) | 4.99 (4.60) |
| Russell 2000 | 3.32 (2.99) | 3.85 (3.53) |

- **Long-only, whole market:** 7.10%/yr excess.
  - CAPM alpha 1.44%/yr (t=2.03).
  - Three-factor alpha 2.74%/yr (t=4.17).
- **Trading costs:** about 0.5%/yr for large-cap strategies and 1.5%/yr for small-cap.
- **The paper's own conclusion:** GP/A is especially powerful among large caps and for long-only investors.
  - It favours "the integrated solution of buying only reasonably priced high quality stocks" over running value and quality side by side.

**Out of sample.** Hou, Xue & Zhang (2020) say profitability anomalies "replicate well" with NYSE breakpoints and value weights. The category's overall replication rate is only a "moderate" 44.3%.

---

## Signal 2: Operating profitability (Fama-French RMW; Ball et al. 2015)

**Papers**
- Fama & French (2006), *JFE* 82(3), 491–518.
- Fama & French (2008), "Dissecting anomalies," *Journal of Finance* 63(4), 1653–1678.
- Fama & French (2015), "A five-factor asset pricing model," *JFE* 116(1), 1–22.
- Ball, Gerakos, Linnainmaa & Nikolaev (2015), "Deflating profitability," *JFE* 117(2), 225–248.

**Definitions**
- **Fama-French RMW:** (revenue − COGS − SG&A − interest expense) / book equity, from 2×3 size × profitability sorts.
- **Ball et al. (2015):** (revenue − COGS − (SG&A − R&D)) / total assets.

**Effect size: Ball et al. (2015)**

- **Abstract:** operating profitability predicts returns up to ten years ahead, "seemingly inconsistent with irrational pricing explanations."
- **Fama-MacBeth t-statistics** (May 2014 working paper; see the final section for the published-version figures):
  - all-but-microcaps: 5.20 for GP/A versus 9.05 for operating profitability;
  - microcaps: 5.60 versus 6.98.
- **Decile long/short three-factor alphas:** 55 bp/month (t=4.10) for GP/A versus 75 bp/month (t=6.25) for operating profitability.
  - The Sharpe ratio rises by over 50%.
- **Size × operating-profitability sorts:**
  - The excess-return spread is significant in every size quintile except the largest, where it is 20 bp/month (t=1.48).
  - The three-factor alpha in the largest quintile is 49 bp/month (t=4.04).
- **RMW's long-run average** is 2.96%/yr arithmetic (t=2.97) over July 1963–September 2026, recomputed from Ken French's data.

**Size dependence: Fama & French (2008)**

- Sample: July 1963–December 2005.
- Size groups by NYSE market cap: micro below the 20th percentile; small 20th–50th; big above the median.
- The asset-growth and profitability anomalies are "less robust" than accruals, net issues and momentum.
- Among profitable firms, higher profitability goes with abnormally high returns. There is little evidence that unprofitable firms have unusually low returns.
- For a long-only book, the payoff is in ranking profitable firms.

**Verdict:** works in large caps as alpha; the raw spread at the very top is weak. Likely somewhat stronger in mid caps.

---

## Signal 3: ROE and ROIC

**ROE**

- **Hou, Xue & Zhang (2015)**, "Digesting Anomalies: An Investment Approach," *Review of Financial Studies* 28(3), 650–705.
  - Sample: January 1972–December 2012.
  - ROE: quarterly income before extraordinary items / 1-quarter-lagged book equity.
  - The ROE factor earns 0.58%/month (t=4.81) and correlates 0.50 with momentum (UMD).
- **Hou, Xue & Zhang (2020)**, "Replicating Anomalies," *RFS* 33(5), 2019–2133.
  - ROE is significant mostly at short horizons.
  - High-minus-low (NYSE breakpoints, value weights): 0.68%, 0.42% and 0.23%/month at 1, 6 and 12 months (t=3.12, 1.98, 1.18).

**ROIC (Greenblatt-style).** No peer-reviewed paper isolating ROIC was found. Novy-Marx's "Quality Investing" tests EBIT / (net PP&E + net working capital), in %/yr (t):

| Universe | Excess return | 3-factor alpha |
|---|---|---|
| All stocks | 2.17 (1.16) | 4.66 (2.78) |
| Russell 1000 | 0.66 (0.52) | 2.62 (2.17) |
| Russell 2000 | 1.81 (1.35) | 2.73 (2.08) |

- **Long-only:** CAPM alpha 0.26%/yr (t=0.49); three-factor alpha 1.53%/yr (t=3.32).
- **Controlling for gross profitability,** ROIC's alpha becomes:
  - −0.70%/yr (t=−0.50) across all stocks;
  - −0.83%/yr (t=−0.89) in the Russell 1000.

**Verdict:** ROIC is easy to explain but redundant given GP/A. Use quarterly ROE only as a fast-updating overlay.

---

## Signal 4: Margin level and stability

**Margin level.** A gross-margin sort earns 0.02%/month (t=0.15) in Novy-Marx (2013, Table 10). The premium comes from margin × asset turnover, which is GP/A.

**Stability: Kalesnik & Kose (June 2014)**

- "The Moneyball of Quality Investing" (Research Affiliates; US CRSP/Compustat data, July 1965–January 2014).
- Tests 40 quality measures and concludes that quality does not reliably earn a premium in its own right.
- Reported results:
  - Stability of Margins: 0.0% (t=0.00);
  - Stability of Gross Profitability: 0.7% (t=0.36);
  - Stability of Cash Flow Profitability: 0.0% (t=0.02).

**Grantham "high return, stable return, low debt" composite** (Novy-Marx, "Quality Investing"):

- Raw spread: −0.55%/yr in the whole market and −0.75%/yr in the Russell 1000.
- Russell 1000 three-factor alpha: 3.29%/yr (t=3.78).
- Controlling for gross profitability, that alpha falls to 1.09%/yr (t=1.36).

**Verdict:** no evidence that margin or earnings stability earns a premium on its own.

---

## Signal 5: Accruals and cash-based profitability

**Sloan (1996)**, *The Accounting Review* 71(3), 289–315

- Sample: NYSE/AMEX firms, 1962–1991; 40,679 firm-years.
- Accruals: Δ non-cash current assets − Δ current liabilities (excluding short-term debt and taxes payable) − depreciation, divided by average total assets.
- Long the lowest-accrual decile, short the highest: 10.4% size-adjusted in year one (t=4.71).

**Richardson, Sloan, Soliman & Tuna (2005)**, *Journal of Accounting and Economics* 39(3), 437–485

- Uses a comprehensive balance-sheet definition of accruals.
- Less reliable accruals mean lower earnings persistence and greater mispricing.

**Decay: Green, Hand & Soliman (2011)**, *Management Science* 57(5), 797–816

- US hedge returns are "no longer reliably positive."
- The authors attribute this partly to hedge-fund capital chasing the signal.

**Subsumption: Ball, Gerakos, Linnainmaa & Nikolaev (2016)**, *JFE* 121(1), 28–45

- **Signal:** start from operating profitability, then:
  - subtract Δ receivables (RECT), Δ inventory (INVT) and Δ prepaid expenses (XPP);
  - add Δ deferred revenue (DRC+DRLT), Δ trade payables (AP) and Δ accrued expenses (XACC);
  - divide by lagged total assets.
  - Operating profitability itself uses REVT − COGS − (XSGA − XRD).
- **Sample:** monthly regressions, July 1963–December 2014, all-but-microcaps.
- **Main result:** cash-based operating profitability outperforms profitability measures that include accruals, and subsumes accruals.
- **Supporting figures (authors' slides):**
  - The cash-based factor's Sharpe ratio beats operating profitability's in 99.4% of bootstrap replications.
  - Annualized factor returns: 4.88% (t=6.29) for cash-based OP versus 2.70% (t=3.42) for accruals.
- **Horizon:**
  - Accruals "predict returns only one year ahead, and even then the statistical significance is marginal."
  - Operating and cash-based operating profitability predict returns over at least ten years.

**Large caps**

- Fama & French (2008) found accruals pervasive across micro, small and big stocks over 1963–2005.
- Novy-Marx's longer sample finds the signal weak in large caps:
  - Russell 1000: 1.27%/yr (t=1.18); three-factor alpha 1.85%/yr (t=1.72).
  - Russell 2000: 2.02%/yr (t=2.45).
- Novy-Marx notes the strategy is weakly or negatively correlated with the other quality measures: −0.26 with GP/A and −0.27 with ROIC. In his words, it "should not, despite its name, be classified as a quality strategy."

---

## Signal 6: Piotroski F-score

**Piotroski (2000)**, *Journal of Accounting Research* 38 (Supplement), 1–41

- Sample: 14,043 high book-to-market firm-years, 1976–1996.
- The score sums nine binary signals: four on profitability, three on leverage/liquidity and two on operating efficiency.
- Screening value stocks on the F-score raises returns by at least 7.5% a year.
- Long high-score, short low-score earns 23% a year.
- The gains concentrate in small and medium-sized firms, firms with low share turnover and firms with no analyst following.

**Piotroski & So (2012)**, *RFS* 25(9), 2841–2875

- Sample: 1972–2010.
- Value/glamour returns concentrate where the F-score disagrees with the valuation multiple.

**Replication: Hou, Xue & Zhang**

Quarterly F-score, NYSE breakpoints, value weights, high-minus-low in %/month (t):

| Version | 1 month | 6 months | 12 months |
|---|---|---|---|
| NBER WP 23394, May 2017 | 0.58 (2.47) | 0.53 (2.52) | 0.42 (2.22) |
| NBER WP: q-factor alpha | 0.13 (0.58) | 0.15 (0.86) | 0.07 (0.49) |
| Published *RFS* 2020 | 0.52 (2.32) | 0.48 (2.39) | 0.38 (2.05) |

- The q-factor alphas come from the NBER version only.
- The published text reports the annual F-score decile spread at 0.29%/month (t=1.11).
- Reading: the raw signal survives, but it is explained by the investment and ROE factors.

**Large caps: Novy-Marx, "Quality Investing"**

- Russell 1000: 1.36%/yr (t=1.18); three-factor alpha 2.67%/yr (t=2.36).
  - Controlling for gross profitability, the alpha falls to 1.29%/yr (t=1.12).
- Russell 2000: 2.11%/yr (t=1.72); three-factor alpha 3.68%/yr (t=3.38).
- Long-only, whole market: CAPM alpha 0.77%/yr (t=1.74).

**Verdict:** use the F-score as a junk filter or tiebreaker inside value, mainly in mid caps. Do not use it as a standalone large-cap signal.

---

## Signal 7: Quality minus junk (QMJ)

**Paper:** Asness, Frazzini & Pedersen (2019), "Quality minus junk," *Review of Accounting Studies* 24(1), 34–112.

**Definition (published version)**

- Quality = profitability + growth + safety. Payout is not part of the published score.
  - AQR's public dataset, an "updated and extended" version, does include payout.
- **Profitability:**
  - gross profits / assets (GPOA), ROE, ROA;
  - cash flow / assets (CFOA), gross margin (GMAR);
  - low accruals.
- **Growth:** five-year changes in the profitability measures.
- **Safety:**
  - low beta and low leverage;
  - low bankruptcy risk (O-score, Z-score);
  - low ROE volatility.
- **Construction:**
  - Two size groups (NYSE median in the US), then the top and bottom 30% on quality.
  - QMJ = ½(Small Quality + Big Quality) − ½(Small Junk + Big Junk), value-weighted.

**Effect size (published, %/month, t)**

| Sample | Excess return | CAPM alpha | 3-factor alpha | 4-factor alpha |
|---|---|---|---|---|
| US, July 1957–December 2016 | 0.29 (3.62) | 0.39 (5.43) | 0.51 (8.90) | 0.60 (9.95) |
| Global (June 1989–December 2016) | 0.38 (3.33) | 0.51 (5.76) | 0.61 (8.75) | 0.61 (8.07) |

**By country and size.** The paper reports QMJ positive in 23 of 24 countries. Its Table 16 (Panel B) splits large and small stocks by country. My own tally of that table:

- the large-cap four-factor alpha is positive in 20 of the 23 countries listed;
- the small-cap one is positive in 22 of 23.

**After publication** (recomputed from AQR's file; see *Behaviour since 2010*): US QMJ averages 0.12%/month (t=0.39) from January 2017 to September 2026. It lost 11.3% in calendar 2025.

**Index evidence**

- The S&P MidCap 400 Quality Index scores stocks on ROE, accruals ratio and financial leverage.
- Invesco's XMHQ tracks it.
  - XMHQ followed a different index (Russell Midcap Equal Weight) before 24 June 2019, so only 2020 onward is a clean test.
- Calendar total returns, from adjusted monthly prices. IJH (iShares Core S&P Mid-Cap) is the S&P 400 proxy.

| Year | XMHQ % | IJH % |
|---|---|---|
| 2020 | 26.63 | 13.58 |
| 2021 | 20.99 | 24.71 |
| 2022 | −12.42 | −13.10 |
| 2023 | 29.50 | 16.42 |
| 2024 | 16.78 | 13.93 |
| 2025 | 4.70 | 7.42 |
| 2020–2025 CAGR | 13.38 | 9.82 |

- These are ETF returns net of fees, not index returns.
- Six years of one product is an illustration, not evidence.
- S&P DJI (Edwards & Issifu, 2021) notes that the profitability requirement for index entry gives its US indices "a persistent tilt" toward quality. So the quality spread *within* the S&P 400 should be smaller than in an unscreened mid-cap universe.

---

## Signal 8: Earnings volatility and predictability

- **Dichev & Tang (2009)**, "Earnings volatility and earnings predictability," *JAE* 47(1–2), 160–181.
  - Accounting for volatility substantially improves short- and long-term earnings forecasts.
  - Analysts do not fully incorporate it.
- **Frankel & Litov (2009)**, "Earnings persistence," *JAE* 47(1–2), 182–190.
  - The volatility–persistence link is robust.
  - But earnings volatility "does not predict stock returns."
- **Francis, LaFond, Olsson & Schipper (2004)**, "Costs of Equity and Earnings Attributes," *The Accounting Review* 79(4), 967–1010.
  - The largest cost-of-equity effects come from accounting-based attributes, especially accrual quality.
  - It is a cost-of-capital study, not a stock-selection backtest.
- **Hou, Xue & Zhang (2020):** 15 of 16 volatility measures give insignificant high-minus-low returns with NYSE breakpoints and value weights. These are mostly return-volatility measures.

**Verdict:** use earnings stability for confidence-weighting and risk control, not as an alpha signal.

---

## Where studies disagree

- **Which measure, and why it works.**
  - Novy-Marx: gross profit is the cleanest measure of economic profitability.
  - Ball et al. (2015): much of GP/A's power comes from scaling by assets; subtracting SG&A improves it.
  - Ball et al. (2016): the cash component is what matters.
  - Scaling differs: Fama-French use book equity, the others total assets.
  - The asset-scaled, cash-based version has the best head-to-head record.
- **Risk versus mispricing.**
  - Ball et al. (2015): ten-year predictability is "seemingly inconsistent" with mispricing.
  - Asness, Frazzini & Pedersen and Piotroski & So frame their signals as mispricing.
  - This matters for decay: mispricing should be arbitraged away, but a risk premium should persist.
- **Size dependence.**
  - Fama & French (2008), 1963–2005: profitability is less robust across size groups, while accruals are pervasive.
  - Novy-Marx (1963–2013, Russell 1000/2000) finds the reverse: GP/A is strong in large caps and accruals weak.
  - Jensen, Kelly & Pedersen (2023), "Is There a Replication Crisis in Finance?," *JF* 78(5), 2465–2518 (153 factors, 93 countries):
    - US replication rates are 77.3% (mega), 79.8% (large), 85.7% (small), 85.7% (micro) and 68.1% (nano);
    - "the ordering and magnitude of alphas is broadly similar across size groups," except nano caps.
- **Replication pessimists versus optimists.**
  - Hou, Xue & Zhang (2020; 452 anomalies, 1967–2016): 65% fail |t| ≥ 1.96 with NYSE breakpoints and value weights.
    - Profitability's category rate is a "moderate" 44.3%.
    - Yet value, momentum, investment and profitability anomalies "replicate well."
  - Jensen, Kelly & Pedersen conclude most factors replicate. In their tangency portfolio, "profitability," "investment" and "size" are the three "displaced" themes.
  - Harvey, Liu & Zhu (2016), "…and the Cross-Section of Expected Returns," *RFS* 29(1), 5–68:
    - New factors should clear t > 3.0.
    - Operating profitability clears this in full-sample tests (Fama-MacBeth t ≈ 9).
    - Large-cap accruals, F-score and ROIC do not.
- **Accruals: alive or dead?** Sloan (1996) and Richardson et al. (2005) versus Green, Hand & Soliman (2011). The best reading is arbitrage capital plus subsumption by cash-based profitability.

---

## Behaviour since 2010

**General decay.** McLean & Pontiff (2016), "Does Academic Research Destroy Stock Return Predictability?," *JF* 71(1), 5–32, studies 97 predictors.

- Returns are 26% lower out of sample and 58% lower after publication, implying a 32% drop from publication-informed trading.
- Chen & Zimmermann, "Publication Bias in Asset Pricing Research" (arXiv 2209.13623), take a more optimistic view:
  - publication-bias shrinkage removes only 10–15% of in-sample mean returns;
  - but returns are 30–50% weaker in alternative portfolio tests.

**RMW, recomputed** from Ken French's 5-factor (2×3) monthly file, downloaded 2 December 2026, data to September 2026:

| Period | Mean %/yr | Vol %/yr | t | CAGR % |
|---|---|---|---|---|
| Jul 1963–Sep 2026 | 2.96 | 7.93 | 2.97 | 2.68 |
| Jul 1963–Dec 2009 | 3.41 | 7.97 | 2.92 | 3.14 |
| Jul 1963–Dec 2006 | 3.01 | 8.08 | 2.46 | 2.71 |
| Jan 2007–Sep 2026 | 2.86 | 7.60 | 1.67 | 2.60 |
| Jan 2010–Sep 2026 | 1.71 | 7.82 | 0.89 | 1.42 |
| 2010–2019 | 1.35 | 5.13 | 0.83 | 1.23 |
| Jan 2020–Sep 2026 | 2.24 | 10.66 | 0.54 | 1.69 |

- Worst drawdown: −41.8%, from an August 1998 peak to a February 2000 trough.
- In September 2026, RMW was 23.6% below its October 2023 peak.

**US QMJ, recomputed** from AQR's "QMJ Factors, Monthly" file (dated 30 September 2026). AQR reconstructs the full history at each update, so its 1957–2016 figure differs from the paper's 0.29%.

| Period | Mean %/month | Mean %/yr | Vol %/yr | t | CAGR % |
|---|---|---|---|---|---|
| Jul 1957–Sep 2026 | 0.325 | 3.90 | 8.10 | 4.01 | 3.63 |
| Jul 1957–Dec 2016 (paper window) | 0.359 | 4.31 | 7.45 | 4.46 | 4.11 |
| Jul 1964–Dec 2019 | 0.381 | 4.57 | 7.67 | 4.44 | 4.36 |
| Jan 2010–Sep 2026 | 0.213 | 2.56 | 10.08 | 1.04 | 2.08 |
| Jan 2017–Sep 2026 | 0.116 | 1.40 | 11.32 | 0.39 | 0.77 |
| Jan 2020–Sep 2026 | 0.001 | 0.01 | 13.07 | 0.00 | −0.83 |
| Calendar 2025 | −0.947 | — | — | — | −11.29 |

- Worst drawdown: −36.3%, from an October 2023 peak to a June 2026 trough.

**2018–2020 quant crisis.** Robeco (Blitz, February 2021) studies June 2018–August 2020.

- Value had a severe drawdown, and size and investment were also negative.
- Profitability and momentum "fared relatively well."
- In mega caps, though, those two were growth exposure in disguise.

**Accruals:** not reliably positive in US data since the mid-2000s (Green, Hand & Soliman 2011). No verified revival.

### Implication for testing

RMW's full-sample Sharpe ratio is 0.37. At that Sharpe ratio, a 17-year EDGAR-era backtest (2009–2026) has an expected t-statistic of only about 1.5:

$$t \approx \mathrm{SR}\sqrt{T} = 0.37\sqrt{17} \approx 1.5$$

```latex
t \approx \mathrm{SR}\sqrt{T} = 0.37\sqrt{17} \approx 1.5
```

- RMW's realized post-2010 t of 0.89 shows the problem.
- Set priors from the long pre-2009 literature.
- Use the EDGAR-era backtest to check implementation (signs, lags, turnover, sector bets), not to prove significance.

---

## Information coefficients and long-only evidence

**Information coefficients.** No verified source reports information coefficients by size for these signals. Compute monthly rank ICs yourself, within the S&P 500 and S&P 400, sector-neutralized.

**Long-only.** Novy-Marx, "Quality Investing," Table 6: whole market, value-weighted top 30%, July 1963–December 2013, %/yr (t).

| Signal | Excess return | CAPM alpha | 3-factor alpha |
|---|---|---|---|
| Gross profitability | 7.10 (3.11) | 1.44 (2.03) | 2.74 (4.17) |
| Piotroski F-score | 6.22 (2.91) | 0.77 (1.74) | 1.34 (3.15) |
| Earnings quality (accruals) | 6.13 (2.57) | 0.22 (0.30) | 0.78 (1.06) |
| ROIC | 6.11 (2.65) | 0.26 (0.49) | 1.53 (3.32) |
| Grantham quality | 5.74 (2.67) | 0.25 (0.57) | 1.39 (4.02) |
| Book-to-price (value) | 8.70 (3.77) | 3.36 (3.15) | −0.72 (−1.34) |

Among the quality signals, only gross profitability has a CAPM alpha significant at 5%.

---

## Data and point-in-time construction

**Inputs by signal**

| Signal | Inputs |
|---|---|
| GP/A | Revenue, COGS, total assets |
| Operating profitability (Ball et al.) | + SG&A, R&D (added back) |
| Fama-French OP | + interest expense, book equity |
| Cash-based OP | + Δ receivables, inventory, prepaid, deferred revenue, payables, accrued expenses; lagged assets |
| Accruals | Working-capital items and depreciation (Sloan), or net operating assets (Richardson et al.) |
| F-score | Net income, CFO, ROA change, leverage change, current-ratio change, share issuance, gross-margin change, asset-turnover change |
| QMJ | Profitability items, 5-year histories, leverage, beta, O/Z-score inputs |
| Earnings volatility | 5–10 years of quarterly or annual earnings |

**Point-in-time rules**

- **Date each signal by its filing, not by fiscal period end.**
  - Academic convention: fiscal year t−1 data is used from the end of June of year t.
  - Hou, Xue & Zhang use quarterly data from the month after the announcement.
  - With EDGAR acceptance times, act on the first trading day after acceptance.
- **Filing deadlines** (SEC):

  | Filer type | Form 10-K | Form 10-Q |
  |---|---|---|
  | Large accelerated | 60 days | 40 days |
  | Accelerated | 75 days | 40 days |
  | Non-accelerated | 90 days | 45 days |

  - The 60-day 10-K deadline for large accelerated filers applies to fiscal years ending on or after 15 December 2006. Earlier years had longer deadlines.
- **Restatements:** standard Compustat overwrites history with restated values, which creates look-ahead bias. Use as-first-reported values.
- **Survivorship:** include delisted firms and delisting returns.
- **Index membership:** use historical S&P 500 and S&P 400 constituents with add and drop dates.

**Free source: SEC EDGAR**

- **XBRL phase-in**, for fiscal periods ending on or after:
  - 15 June 2009: filers with more than $5bn public float (about 500 companies);
  - 15 June 2010: all other large accelerated filers;
  - 15 June 2011: everyone else.
- So S&P 500 coverage starts around mid-2009, and many S&P 400 names in 2010–2011.
- **Financial Statement Data Sets:**
  - Quarterly files from 2009 Q1.
  - The SUB file carries `filed` (filing date) and `accepted` (acceptance date-time). Filings accepted after 5:30 pm Eastern are treated as filed the next business day.
- **companyfacts / companyconcept APIs:**
  - Every reported value carries `end`, `val`, `accn`, `fy`, `fp`, `form` and `filed`. I checked this on Apple's live response.
  - The same period appears in several filings (originals and later comparatives). Keep the earliest `filed` per period to rebuild as-first-reported histories.
- **frames API:** aggregates one fact per entity that is "last filed." It returns latest, possibly restated, values, so using it naively introduces look-ahead bias.
- **Practical issues:**
  - inconsistent revenue and COGS tags;
  - company-specific extension tags;
  - year-to-date values in 10-Qs (Q4 must be derived);
  - sign errors.
  - Exclude financials, or model them separately, for GP/A and accruals.

**Paid sources**

- **Compustat (via WRDS):** standardized items and point-in-time snapshots.
  - Ball et al. use REVT, COGS, XSGA, XRD, RECT, INVT, XPP, DRC/DRLT, AP and XACC.
- **CRSP:** returns and delisting returns. It also carries S&P 500 historical membership (MSP500LIST).
- **S&P 400 membership history:** S&P DJI constituent data was removed from Compustat in mid-July 2020. Historical S&P 400 membership therefore needs a direct S&P DJI licence, or a vendor that sells index-change histories.

---

## Recommendations for the S&P 500/400 model

1. **Core signal: cash-based operating profitability / lagged assets.**
   - Fall back to (GP − SG&A excluding R&D) / assets when cash-flow items are missing.
   - Rank within sector.
   - Exclude or separately model financials and REITs.
2. **Second signal: GP/A.** It has the best confirmed large-cap long-only record, but overlaps heavily with signal 1. Blend the two; don't add both at full weight.
3. **Combine with value in one integrated score.**
   - The −0.58 large-cap correlation between profitability and value is the main source of benefit.
   - Novy-Marx explicitly favours buying "reasonably priced high quality" stocks.
4. **Use quarterly ROE only as a fast-updating overlay.** Its spread is significant at 1 month, marginal at 6 and gone by 12.
5. **Use accruals and the F-score as small-weight junk filters,** mainly in the S&P 400. Give them no standalone weight in the S&P 500.
6. **Don't score margin stability or earnings volatility as alpha.** Use them for confidence-weighting or risk control.
7. **Set expectations.**
   - Since 2010, RMW has earned about 1.7%/yr and US QMJ about 2.6%/yr, neither significant.
   - Both had drawdowns of 36–42%.
   - Expect EDGAR-era tests to be inconclusive on significance.
   - Validate on pre-2009 Compustat/CRSP data if budget allows.

---

## Ranked summary table

| Rank | Signal | Strength of evidence | Works in large caps? | Works in mid caps? | Data needed |
|---|---|---|---|---|---|
| 1 | Cash-based operating profitability / assets (Ball et al. 2016) | Strong | Likely yes (all-but-microcaps, 1963–2014; no large-only test) | Likely yes | Revenue, COGS, SG&A, R&D, working-capital changes or CFO, lagged assets; filing dates |
| 2 | Operating profitability / assets or book equity (Ball et al. 2015; FF RMW) | Strong in sample; RMW t=0.89 since 2010 | Yes as alpha (largest quintile 49 bp/mo, t=4.04); raw spread insignificant (t=1.48) | Yes | Revenue, COGS, SG&A, R&D, interest expense, assets or book equity |
| 3 | Gross profitability / assets (Novy-Marx 2013) | Strong | Yes as alpha and long-only (R1000 alpha 4.99%/yr, t=4.60; raw t=1.49) | Yes (R2000 3.32%/yr, t=2.99) | Revenue, COGS, total assets |
| 4 | QMJ composite (Asness, Frazzini & Pedersen 2019) | Mixed: strong in sample (US 4-factor alpha 0.60%/mo, t=9.95); weak since 2017 (0.12%/mo, t=0.39) | Yes in sample (large-cap alpha positive in 20 of 23 countries) | Yes in sample (small-cap 22 of 23) | Profitability items, 5-year histories, leverage, beta, O/Z-score inputs |
| 5 | Quarterly ROE (Hou, Xue & Zhang 2015) | Mixed: strong at 1 month, gone by 12 | Partly (short horizon) | Partly | Quarterly income before extraordinary items, book equity, announcement dates |
| 6 | Piotroski F-score (2000; Piotroski & So 2012) | Mixed: strongest in small and medium firms; absorbed by GP/A in R1000 | Weak (R1000 1.36%/yr, t=1.18) | Moderate (R2000 alpha 3.68%/yr, t=3.38) | Net income, CFO, assets, long-term debt, current ratio, shares, gross margin, turnover (two years) |
| 7 | Accruals (Sloan 1996; Richardson et al. 2005) | Weak since the mid-2000s; subsumed by cash-based OP | No (R1000 1.27%/yr, t=1.18) | Weak to moderate (R2000 2.02%/yr, t=2.45) | Working-capital items, depreciation or CFO, net operating assets |
| 8 | ROIC (Greenblatt-style) | Weak: subsumed by GP/A | Weak (raw t=0.52; −0.83%/yr after GP/A control) | Weak (R2000 alpha t=2.08) | EBIT, net PP&E, working capital |
| 9 | Gross margin level | None standalone (0.02%/mo, t=0.15) | No | No | Revenue, COGS |
| 10 | Margin / earnings stability | None or weak (Kalesnik & Kose: all t ≤ 0.36) | No | No (no mid-cap test found) | 5–10 years of margin and earnings history |
| 11 | Earnings volatility / predictability (Dichev & Tang 2009) | None as a return predictor (Frankel & Litov 2009) | No | No | 5–10 years of quarterly or annual earnings |

---

## Verification log

All references below were checked against a primary record in this session.

| Reference | Record | What was checked |
|---|---|---|
| Novy-Marx (2013) JFE 108(1) 1–28 | [RePEc](https://econpapers.repec.org/RePEc:eee:jfinec:v:108:y:2013:i:1:p:1-28); [NBER w15940](https://nber.org/papers/w15940) | Sample, large-cap spreads, −0.58 correlation, gross-margin 0.02% (published version) |
| Novy-Marx, "Quality Investing" (WP) | [author's page](https://mysimon.rochester.edu/novy-marx/research/QDoVI.pdf) | Tables 2–6 figures, spanning tests, costs, integrated-screen quote |
| Fama & French (2006) JFE 82(3) | [RePEc](https://ideas.repec.org/a/eee/jfinec/v82y2006i3p491-518.html) | Bibliographic record |
| Fama & French (2008) JF 63(4) | [RePEc](https://ideas.repec.org/a/bla/jfinan/v63y2008i4p1653-1678.html) | Quotes, sample 1963–2005, size groups |
| Fama & French (2015) JFE 116(1) | [RePEc](https://econpapers.repec.org/RePEc:eee:jfinec:v:116:y:2015:i:1:p:1-22) | Bibliographic record |
| Ball et al. (2015) JFE 117(2) | [RePEc](https://econpapers.repec.org/RePEc:eee:jfinec:v:117:y:2015:i:2:p:225-248); [WP](https://www.ivey.uwo.ca/media/3775544/linnainmaa.pdf) | Abstract; working-paper t-stats, alphas, size sorts |
| Ball et al. (2016) JFE 121(1) | [published PDF, author's page](https://faculty.tuck.dartmouth.edu/images/uploads/faculty/joseph-gerakos/Ball,_Gerakos,_Linnainmaa,_et_al._2016.pdf); [slides](https://www.anderson.ucla.edu/documents/sites/about/clubs/asam/6-Accruals-cash-flows-and-operating-profitability.pdf) | Sample, Compustat items, horizons, 4.88%/2.70%, 99.4% |
| Hou, Xue & Zhang (2015) RFS 28(3) | [PDF](https://global-q.org/uploads/1/2/2/6/122679606/houxuezhang2015rfs.pdf) | 0.58% (t=4.81); 0.50 correlation |
| Hou, Xue & Zhang (2020) RFS 33(5) | [published PDF](https://global-q.org/uploads/1/2/2/6/122679606/houxuezhang2020rfs.pdf); [NBER w23394](https://www.nber.org/system/files/working_papers/w23394/w23394.pdf) | 65%, 44.3%, "replicate well," ROE, F-score (both versions), 15 of 16 |
| Sloan (1996) TAR 71(3) | [PDF](https://www.cuhk.edu.hk/acy2/workshop/June2009Wasley/1996TAR).pdf) | Sample, definition, 10.4% (t=4.71) |
| Richardson et al. (2005) JAE 39(3) | [RePEc](https://ideas.repec.org/a/eee/jaecon/v39y2005i3p437-485.html) | Abstract |
| Green, Hand & Soliman (2011) MS 57(5) | [RePEc](https://econpapers.repec.org/RePEc:inm:ormnsc:v:57:y:2011:i:5:p:797-816) | Abstract |
| Piotroski (2000) JAR 38 | [RePEc](https://econpapers.repec.org/RePEc:bla:joares:v:38:y:2000:i::p:1-41); [full text](https://test2.ivey.uwo.ca/media/3775523/value_investing_the_use_of_historical_financial_statement_information.pdf) | 14,043; 7.5%; 23%; size quote |
| Piotroski & So (2012) RFS 25(9) | [RePEc](https://ideas.repec.org/a/oup/rfinst/v25y2012i9p2841-2875.html) | Abstract, sample |
| Asness, Frazzini & Pedersen (2019) RAST 24(1) | [published PDF](https://research-api.cbs.dk/ws/portalfiles/portal/60211462/lasse_heje_pedersen_et_al_quality_minus_junk_publishersversion.pdf) | Definition, Table 4, Table 16 tally |
| Kalesnik & Kose (2014) | [PDF](https://www.researchaffiliates.com/documents/259-the-moneyball-of-quality-investing.pdf) | Stability figures, sample |
| Dichev & Tang (2009); Frankel & Litov (2009) JAE 47 | [RePEc](https://econpapers.repec.org/RePEc:eee:jaecon:v:47:y:2009:i:1-2:p:160-181); [Arizona](https://experts.arizona.edu/en/publications/earnings-persistence/) | Abstracts |
| Francis et al. (2004) TAR 79(4) | [Duke](https://scholars.duke.edu/publication/771714) | Abstract |
| Harvey, Liu & Zhu (2016) RFS 29(1) | [RePEc](https://econpapers.repec.org/RePEc:oup:rfinst:v:29:y:2016:i:1:p:5-68.) | t > 3.0 |
| McLean & Pontiff (2016) JF 71(1) | [record](https://academicnewsletter.sufe.edu.cn/info/359722) | 26/58/32%, 97 predictors |
| Chen & Zimmermann (arXiv 2209.13623) | [arXiv](https://arxiv.org/abs/2209.13623) | 10–15% shrinkage; 30–50% weaker |
| Jensen, Kelly & Pedersen (2023) JF 78(5) | [published PDF](https://research-api.cbs.dk/ws/portalfiles/portal/95651880/theis_ingerslev_jensen_et_al_is_there_a_replication_crisis_in_finance_publishersversion.pdf) | Replication rates, "broadly similar," displaced themes |
| Blitz (2021), Robeco | [Robeco](https://www.robeco.com/jp-jp/insights/2021/02/the-quant-equity-crisis-of-2018-2020-cornered-by-big-growth) | Factor performance June 2018–August 2020 |
| Edwards & Issifu (2021), S&P DJI | [PDF](https://www.spglobal.com/spdji/en/documents/research/research-hidden-in-plain-sight-us-equities-beyond-the-sp-500.pdf) | Quality-tilt quote |

---

## Sources (data and other pages used)

- [Ken French data library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html): 5 factors (2×3) monthly. RMW statistics recomputed from it.
- [AQR, Quality Minus Junk: Factors, Monthly](https://www.aqr.com/Insights/Datasets/Quality-Minus-Junk-Factors-Monthly): QMJ statistics recomputed from it.
- [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) and a live [companyfacts response](https://data.sec.gov/api/xbrl/companyfacts/CIK0000320193.json).
- [SEC Financial Statement Data Sets](https://www.sec.gov/dera/data/financial-statement-data-sets.html) and their [documentation](https://www.sec.gov/files/aqfs.pdf).
- [SEC Form 10-Q / 10-K deadlines](https://www.sec.gov/answers/form10q.htm); [2005 final rule on the 60-day deadline](https://www.govinfo.gov/content/pkg/FR-2005-12-27/pdf/05-24479.pdf).
- [XBRL phase-in summary (Cooley, 2009)](https://www.cooley.com/news/insight/2009/sec-posts-mandatory-xbrl-release).
- [S&P MidCap 400 Quality Index](https://www.spglobal.com/spdji/en/indices/dividends-factors/sp-midcap-400-quality-index/); [XMHQ index history (TradingView)](https://www.tradingview.com/symbols/XMHQ/).
- XMHQ and IJH monthly adjusted prices from Alpha Vantage. ETF calendar returns were computed from these.
- [S&P Global Market Intelligence: SPDJI constituent removal from Compustat](https://pages.marketintelligence.spglobal.com/SP-Dow-Jones-Indices-Constituent-Removal.html); [Manchester library guide to CRSP MSP500LIST](https://manchester-uk.libanswers.com/teaching-and-learning/faq/193109).

---

## Unverified: do not rely on without checking

None of these items is used in the body above.

1. **"Kaplan" gross-margin-stability paper.**
   - *Claimed:* a peer-reviewed paper showing gross-margin stability predicts returns.
   - *Tried:* web searches for the title and author; no journal, SSRN, NBER or arXiv record found.
   - Margin-stability conclusions rest instead on Kalesnik & Kose (2014) and Novy-Marx's Grantham tests.
2. **Ball et al. (2015), published-version figures.**
   - *Claimed:* Fama-MacBeth t of 5.46 (GP/A) and 8.92 (OP) in all-but-microcaps; 6.57 and 6.96 in microcaps; GP/A decile alpha t=4.18; OP alpha 74 bp.
   - *Tried:* the publisher version (paywalled); a Chicago Booth copy (blocked by robots.txt); SSRN.
   - Only the May 2014 working paper could be opened. The body uses its figures (5.20/9.05; 5.60/6.98; 55 bp t=4.10; 75 bp t=6.25).
3. **Piotroski & So (2012): 20.8% vs 10.5% annual return.**
   - *Claimed:* the incongruent strategy earns 20.8%/yr versus 10.5% for plain value/glamour.
   - *Tried:* the SSRN download failed; the JSTOR and Oxford pages are paywalled.
   - An unofficial copy of the published article (gritcap.com) shows 20.76% vs 10.54%. That is not one of the accepted primary sources.
   - No conclusion depends on it.
4. **Jensen, Kelly & Pedersen (2023): per-size US alphas of 0.26 / 0.31 / 0.44%/month.**
   - *Claimed:* average alphas for mega, large and small caps.
   - *Tried:* the published PDF. The values sit only in Figure 12's chart and are not stated in the text.
   - The body uses the paper's stated "broadly similar across size groups."
5. **QMJ "large- and small-cap halves each positive in 23 of 24 countries."**
   - *Claimed:* as stated.
   - *Tried:* the published PDF. The paper gives no such count.
   - My tally of its Table 16 is in the body: 20 of 23 large, 22 of 23 small, by four-factor alpha.
6. **QMJ "0.14%/month (t=0.45), Jan 2017–mid-2026" (blog).**
   - *Claimed:* as stated.
   - *Tried:* recomputed from AQR's file, which gives 0.014%/month (t=0.05) to June 2026 and 0.116%/month (t=0.39) to September 2026.
   - The body uses the recomputed figures.
7. **"A secondary paper reports QMJ 0.39%/month, July 1964–December 2019."**
   - *Claimed:* as stated.
   - *Tried:* the two arXiv papers cited for it (2611.03985, 2501.19213); neither mentions QMJ.
   - AQR's own file gives 0.381%/month for that window, which is what the body uses.
8. **Secondary-site RMW figures.**
   - *Claimed:* CAGR +1.2% in the 2010s and +2.0% in the 2020s; "3.4% for 2010–2019"; t=1.82 for 2007–May 2026; 22.5% below the October 2023 peak.
   - *Tried:* recomputed from Ken French's file (data to September 2026).
     - 1.23% CAGR for the 2010s matches.
     - 3.4% is **contradicted** (actual 1.23% CAGR, 1.35% arithmetic).
     - The others differ only because of end dates.
   - The body uses the recomputed table.
9. **Rule of thumb: Sharpe 0.3–0.5 implies monthly rank IC of 0.01–0.03.**
   - *Claimed:* an inference in the original report, with no source.
   - *Tried:* no paper reporting size-specific ICs for these signals was found.
   - The body now only says to compute ICs yourself.
10. **CFA Institute digest: the profitability slope appears "only in the small-stock group."**
    - *Claimed:* as stated.
    - *Tried:* the CFA digest page, which says only that profitability is not pervasive across size groups.
    - The body uses Fama & French's own wording.
11. **Robeco: profitability "was not the driver" of growth stocks' outperformance.**
    - *Claimed:* a quote.
    - *Tried:* Robeco's article pages (the PDF loaded empty); the phrase was not found.
    - The body uses Robeco's verified wording ("fared relatively well"; mega-cap profitability was growth "in disguise").
12. **Accrual attenuation "after roughly 2003–2004."**
    - *Claimed:* related work dates the decline to then.
    - *Tried:* the Green, Hand & Soliman abstract, which gives no date.
    - The body says "since the mid-2000s" and cites only Green, Hand & Soliman for the decay itself.
