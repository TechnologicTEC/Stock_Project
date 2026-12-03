# Can Macro Conditions Time Stock Factors or Signal When to Hold Cash?

**A literature review for a long-only S&P 500 / S&P 400 scoring model (final, after two rounds of citation checks)**

Date: 4 December 2026

Every reference in the main text was checked against a primary source: the journal page, the published or working-paper PDF, SSRN, NBER, RePEc, or the author's or publisher's own page. Claims that still could not be confirmed are not used in the body; they are listed in the final section, "Unverified: do not rely on without checking".

---

## Bottom line

For a long-only, monthly-rebalanced S&P 500 / S&P 400 model, the evidence does not support using macro variables (term spread, credit spreads, inflation, rate changes, regime models) to switch factor weights or move to cash. Two timing ideas have reasonable support:

1. factor momentum as a modest tilt between factor sleeves, and
2. volatility-based de-risking of total equity exposure.

Both look weaker after costs, out of sample, and in long-only large-cap form than the headline papers suggest.

## TL;DR

- **Macro timing mostly fails out of sample.** Goyal, Welch & Zafirov (RFS 2024) tested four timing strategies for each of 46 variables. Only three variables beat holding equities all the time with statistical significance, and only weakly (t = 1.31, 1.54 and 1.35). Another 16% of strategies beat it insignificantly, and the remaining 84% underperformed. Ilmanen et al. (JOIM 2021) find factor premia vary over time in ways unrelated to macro risks, and the predictability they do find is too modest to survive implementation costs.
- **Two signals are worth testing:** time-series factor momentum (Gupta & Kelly 2019; Ehsani & Linnainmaa 2022) and volatility management of the overall equity sleeve (Moreira & Muir 2017; Barroso & Detzel 2021). Caveats: look-ahead in the scaling constant and very large real-time drawdowns (Liu, Tang & Zhou 2019), and no systematic gain in real-time head-to-head comparisons (Cederburg et al. 2020).
- **Valuation spreads are the best of the weak timing signals.** Ilmanen et al. find them the most consistent timing signal, but the economic gain is modest after costs. Term spread, credit spreads, VIX, inflation and Markov regime models have weak or no evidence of improving a long-only large/mid-cap factor portfolio. Almost no paper splits results by large vs mid caps, and since 1990 there have been only four US recessions to learn from.

## Key findings

1. **The case for factor timing is contested, and the split follows method.** The supportive paper (Haddad, Kozak, Santosh & Van Nieuwerburgh 2020) times long-short principal-component portfolios built from 50 anomalies. Its pure factor-timing portfolio has a Sharpe ratio of 0.71 in the working-paper version. The skeptical papers (Asness 2016; Asness, Chandra, Ilmanen & Israel 2017; Ilmanen et al. 2021) time a few style factors inside a diversified multi-style portfolio and find little incremental value.
2. **Factor momentum is the most replicated timing effect, but its interpretation is disputed.**
   - Gupta & Kelly report an annual Sharpe ratio of 0.84 for combined time-series factor momentum across 65 factors (1-month lookback), 0.70 with 12 months.
   - Ehsani & Linnainmaa find the average factor earns 6 bp/month after a losing year vs 51 bp after a winning year.
   - Leippold & Yang (working paper) find the buy-and-hold component dominates factor momentum's return.
   - Cakici et al. (JBF 2025) find factor momentum across 51 countries but reject the view that stock momentum is merely factor timing.
3. **Volatility management works best for momentum and for the market itself.** Barroso & Santa-Clara (2015) raise momentum's Sharpe ratio from 0.53 to 0.97. Barroso & Detzel (2021) find that after costs, volatility-managing factors other than the market generally gives zero abnormal returns and lower Sharpe ratios, while the managed market survives costs.
4. **"When to hold cash" has a mostly negative answer.** Welch & Goyal (2008) and the 2024 update show most published predictors fail out of sample. Combination forecasts (Rapach, Strauss & Zhou 2010) worked through the early 1990s. Denk & Löffler (RAPS 2024) find no method with significant forecasting gains over 1993–2020.
5. **The fragility is structural.** Few independent regimes; persistent predictors (Stambaugh 1999 shows the bias can be a third of the estimated coefficient); heavy multiple testing (Harvey, Liu & Zhu 2016 recommend t > 3.0); and post-publication decay (McLean & Pontiff 2016: returns 26% lower out of sample, 58% lower after publication).

---

## Details by topic

### 1. Factor timing in general: for and against

**Haddad, Kozak, Santosh & Van Nieuwerburgh, "Factor Timing," *Review of Financial Studies* 33(5), 2020, pp. 1980–2018.** The earlier NBER WP 26708 (2020) lists the first three authors.
- *Sample:* monthly returns, January 1974 – December 2017, on all NYSE/AMEX/NASDAQ stocks in CRSP/Compustat. Stocks are sorted into value-weighted deciles on each of 50 anomaly characteristics using NYSE breakpoints; each anomaly is decile 10 minus decile 1.
- *Signal:* the 50 anomalies are reduced to their five largest principal components (PCs), which explain about 60% of return variation. Each PC is predicted by its own book-to-market spread. Weights, betas and variances are estimated on the first half only, so second-half tests are out of sample.
- *Effect:* PC1 and PC4 have out-of-sample monthly R² of 4.82% and 3.52%. That is about four times the R² for the aggregate market, whose own coefficient is insignificant and carries a Stambaugh bias almost as large as the estimate. A pure factor-timing portfolio reaches a Sharpe ratio of 0.71 (NBER version), and the estimated SDF variance rises from 1.66 to 2.96 once timing is allowed.
- *After publication:* no independent post-2020 replication found.
- *Size split:* none. NYSE breakpoints and value weighting tilt the deciles toward larger firms, but the portfolios are long-short.
- *Relevance:* low for your setup, because the portfolios are long-short and PCs are not explainable sleeves.

**Asness, "The Siren Song of Factor Timing aka 'Smart Beta Timing' aka 'Style Timing'," *Journal of Portfolio Management* 42(5), 2016, starting p. 1 (DOI 10.3905/jpm.2016.42.5.001).**
- An invited editorial, not a refereed empirical study.
- Asness finds timing factors on their own valuation quite weak historically, with whatever power it has too correlated with the plain value factor.
- He recommends diversifying across factors you believe in long-term, and timing only a little if at all.

**Asness, Chandra, Ilmanen & Israel, "Contrarian Factor Timing is Deceptively Difficult," *Journal of Portfolio Management* 43(5), 2017, pp. 72–87.**
- *Factors:* value, momentum and defensive styles, long-short.
- *Signal:* each factor's value spread relative to its own history.
- *Finding:* value-timing of styles is correlated with the value factor, so it adds an intermittent, sub-optimal dose of value compared with a deliberate strategic allocation. AQR's own summary says the authors found no robust evidence that value-based factor timing delivers meaningful outperformance.
- *Size split:* none.

**Ilmanen, Israel, Lee, Moskowitz & Thapar, "How Do Factor Premia Vary Over Time? A Century of Evidence," *Journal of Investment Management* 19(4), 2021, pp. 15–57 (SSRN 3400998).**
- *Sample:* value, momentum, carry and defensive, long-short, across six asset classes, from 1926 to November 2020. The individual-stock universes cover 90% of each market's capitalization, so the smallest stocks are excluded.
- *Effect sizes:* Sharpe ratios across all asset classes are 0.53 (value), 0.64 (momentum), 0.57 (carry) and 0.68 (defensive). In US stocks alone: value 0.26, momentum 0.52, defensive 0.72. Estimated premia fall about 30% out of sample, which the authors attribute mainly to overfitting.
- *Macro link:* factor returns show no significant exposure to macro activity or news, though risk and correlations vary with the environment.
- *Timing:* the evidence for factor timing is fairly weak and inconsistent. Valuation spreads give the most consistent results, and theory-based restrictions help out of sample. Even the best significant strategies have modest economic impact after implementation costs.
- *Relevance:* high. This is the most directly applicable negative result for timing style sleeves.

### 2. Factor momentum (time-series and cross-sectional)

**Gupta & Kelly, "Factor Momentum Everywhere," *Journal of Portfolio Management* 45(3), 2019, pp. 13–36.**
- *Sample:* 65 US characteristic-based long-short factors, constructible from the 1960s and extended through 2017, plus international versions.
- *Factor construction (size matters for you):* each factor is 0.5 × (large high + small high) − 0.5 × (large low + small low), with large and small split at the NYSE median. Half of each factor's weight therefore sits in stocks below the NYSE median, far smaller than a typical S&P 500 name.
- *Effect:*
  - The average monthly AR(1) coefficient is 0.11; it is positive for 59 of 65 factors and significant for 49.
  - Timing each factor on its own 1-month return adds positive alpha for 61 factors (significant for 47), with an average information ratio of 0.33.
  - The combined time-series factor momentum portfolio has an annual Sharpe ratio of 0.84 (1-month lookback), 0.70 (12-month) and 0.72 (5-year).
  - Conclusions hold net of transaction costs.
- *Size split:* none reported separately.

**Ehsani & Linnainmaa, "Factor Momentum and the Momentum Factor," *Journal of Finance* 77(3), 2022, pp. 1877–1919 (NBER WP 25551, 2019).**
- *Signal:* hold a factor if its prior 12-month return is positive, exit or short if negative.
- *Effect:* the average factor earns 6 bp/month after a losing year vs 51 bp after a winning year; the 2019 working paper reported 1 bp vs 53 bp. Factor momentum concentrates in factors that explain more of the cross-section, momentum-neutral factors show more of it, and momentum in high-eigenvalue PC factors subsumes most forms of stock momentum. The authors conclude momentum is a way of timing other factors.
- *Size split:* not reported.

**Arnott, Kalesnik & Linnainmaa, "Factor Momentum," *Review of Financial Studies* 36(8), 2023, pp. 3034–3070.** Cross-sectional factor momentum: momentum in industry-neutral factors explains industry momentum, but not the reverse. It concentrates in the first few highest-eigenvalue factors and is distinct from time-series factor momentum.

**Leippold & Yang, "The Anatomy of Factor Momentum,"** SSRN 3517888 (working paper, revised June 2021; no journal version found). This is the key skeptical paper.
- Splits factor momentum into a buy-and-hold part and a pure timing part across 210 US factors.
- Factor premia account for most of factor momentum's return. Because predictability is weak, buy-and-hold beats factor momentum and survives post-publication decay.

**Yan & Yu, "Cross-stock momentum and factor momentum," *Journal of Financial Economics* 150(2), 2023, article 103716.** Cross-stock lead-lag links earn a monthly alpha of 1.62% (t = 10.03). They find factor momentum profit comes mostly from high cross-stock links, and that industry momentum is *not* subsumed by factor momentum, contrary to Arnott, Kalesnik & Linnainmaa.

**Cakici, Fieberg, Metko & Zaremba, "Factor momentum versus price momentum: Insights from international markets," *Journal of Banking & Finance* 170, 2025 (DOI 10.1016/j.jbankfin.2024.107332).**
- *Sample:* 145 anomalies in 51 markets.
- *Effect:* PC time-series factor momentum, the version Ehsani & Linnainmaa favor, averages 0.10% a month and is significant in 23 of 51 markets. Empirical (non-PC) factor momentum is significant in only 16 (time-series) or 12 (cross-sectional) markets and fails in France, Germany and Japan.
- *Interpretation:* factor momentum does not fully explain stock or industry momentum internationally, so momentum is not simply a way of timing other factors. PC factor momentum does subsume price momentum in large markets such as the United States.
- *Correction note:* the earlier draft attributed this 51-country result to Ehsani & Linnainmaa. It belongs to this paper.

*(The originally requested "Leippold & Yu" paper does not exist; Leippold & Yang and Yan & Yu are the likely intended papers.)*

**Post-2010 behavior and practical read:** 12-month factor momentum is slow at turning points, such as value's 2020 trough and rebound. For your model, the implementable version is a tilt across your own long-only sleeves using each sleeve's trailing 12-month active return vs the S&P 500 or S&P 400. Expect a much smaller effect than the long-short estimates: those factors carry half their weight in below-median-size stocks (Gupta & Kelly's construction) and much of their return comes from short legs.

### 3. Valuation-spread timing

**Cohen, Polk & Vuolteenaho, "The Value Spread," *Journal of Finance* 58(2), 2003, pp. 609–641 (NBER WP 8242, 2001).**
- *Sample:* a long US panel (1937–1997) and an international panel (1982–1998, 23 countries).
- *Effect:* in the US panel, transitory variation in expected 15-year returns explains about 20% of the cross-sectional variance of book-to-market (20–25% in the published abstract). The rest reflects expected profitability and persistent valuation levels. The expected return on value-minus-growth is unusually high when the value spread is wide.
- *Size split:* the fraction looks stable across stock types; the portfolios are long-short.

**Arnott, Harvey, Kalesnik & Linnainmaa, "Reports of Value's Death May Be Greatly Exaggerated," *Financial Analysts Journal* 77(1), 2021, pp. 44–67.**
- HML had a 55% drawdown from 2007 to mid-2020. Changes in the valuation spread explain the entire drawdown, with room to spare.
- Value's relative valuation fell from the top quartile of its history in early 2007 to the bottom percentile by June 2020. Capitalizing intangibles produces a value measure that beats the traditional one by a wide margin.
- The paper's view that value should then do well was a forecast. Value did rebound from late 2020, but that is one episode after years of looking cheap.

**Haddad et al. (Section 1)** is the strongest pro-valuation-spread result, but it is long-short and PC-based. **Ilmanen et al. (2021)** also find valuation spreads the most consistent timing signal across asset classes, with modest economic gains after costs.

**Disagreement:** Arnott et al. and Haddad et al. find valuation spreads informative. Asness et al. (2017) and Ilmanen et al. (2021) find the signal real but too weak, and too correlated with value, to add much to a diversified portfolio after costs. Much of the disagreement is about the benchmark: a static factor (Haddad et al.) or a portfolio that already holds value (AQR).

### 4. Yield-curve slope (term spread)

- **Equity vs cash:** the term spread (tms) is one of the original Welch & Goyal (2008) variables. In Goyal, Welch & Zafirov (2024):
  - The pre-2008 variables that performed well in-sample and out of sample were the T-bill rate (tby), the investment-capital ratio (i/k) and equity issuance (eqis).
  - In a later summary, the authors count 13 of 46 variables that held up forward without negative out-of-sample R². They add that the Treasury-yield variables tby, and possibly lty and tms, also did well.
  - None produced a statistically significant timing strategy.
  - So the T-bill rate has the better case, and the term spread a weaker one.
- **Factor returns:** no robust, peer-reviewed evidence that the term spread times value, momentum, quality or low-volatility out of sample. Ilmanen et al. find no significant macro exposures over a century.
  - Đikanović (2026) is an unrefereed paper submitted to the EFMA 2026 Merton H. Miller Doctoral Student Seminar (University of Belgrade). On US data from August 1964 to February 2026, it reports that betting-against-beta earns significant returns only when the term spread is high, and that momentum does badly when inflation is near zero or negative. Treat as weak evidence.
- **Since 2010:** the 10y-2y curve inverted in mid-2022 and stayed inverted into 2024 without a recession in 2023–2024.
- **Verdict:** weak for factor timing; weak for equity vs cash (weaker than the T-bill rate).

### 5. Credit spreads (BAA-AAA, HY OAS, excess bond premium, bank credit standards)

**Gilchrist & Zakrajšek, "Credit Spreads and Business Cycle Fluctuations," *American Economic Review* 102(4), 2012, pp. 1692–1720.**
- *Signal:* the "GZ credit spread," built from secondary-market prices of individual corporate bonds, with strong predictive power for economic activity over 1973–2010. It is split into an expected-default component and the excess bond premium (EBP).
- *Effect:* shocks to the EBP orthogonal to the current state of the economy are followed by significant declines in consumption, investment and output, and a sharp fall in the stock market.
- Favara, Gilchrist, Lewis & Zakrajšek (FEDS Notes, Federal Reserve Board, 8 April 2016) use the EBP to predict NBER recessions 12 months ahead. They find the predictive power of credit spreads for downturns over four decades comes entirely from the EBP.
- *Caveat:* forecasting recessions is not forecasting excess equity returns.

**Default yield spread (BAA-AAA, "dfy")** is a Welch-Goyal variable that is not among the survivors in the 2024 update.

**Bank credit standards (crdstd).** Chava, Gallmeyer & Park, "Credit conditions and stock return predictability," *Journal of Monetary Economics* 74, 2015, pp. 117–132, build the measure from the Fed's Senior Loan Officer Survey; tighter standards predict lower stock returns.
- In Goyal-Welch-Zafirov the original-sample t-statistic of −2.45 falls to −1.47 (not significant) when extended to 2021.
- Even so, in the authors' utility-based check crdstd was one of the variables that did well in economic terms, though not statistically.

**Factor timing:** Chen, Petkova & Zhang, "The Expected Value Premium," *Journal of Financial Economics* 87(2), 2008, pp. 269–280.
- They estimate an ex-ante value premium of about 6% a year.
- The premium is countercyclical: in the working paper, over 1941–2005, its correlation with the default spread is 0.41.
- This is evidence about the expected value premium, not a tested timing strategy.

**Verdict:** weak for return timing. Credit spreads are better used as a risk dashboard than as a return predictor.

### 6. VIX / implied volatility

**Equity premium (Goyal, Welch & Zafirov 2024):**
- The authors note that VIX-based predictors performed extremely well in the most recent ten years.
- Bollerslev, Tauchen & Zhou's variance risk premium (vrp; "Expected Stock Returns and Variance Risk Premia," RFS 22(11), 2009, pp. 4463–4492):
  - its t-statistic falls to 0.72 when the sample runs to 2021;
  - it is insignificant in GWZ's common specification;
  - its out-of-sample R² is positive but small (0.21%) and not significant;
  - as a timing strategy it trailed all-equity by 2.6–7.0% a year.
- Martin's SVIX (rsvix; "What is the Expected Return on the Market?," QJE 132(1), 2017, pp. 367–433):
  - t = 2.31 in a near-replication of the original specification;
  - t = 0.33 with out-of-sample R² of −3.27% in GWZ's common specification.
- Bekaert & Hoerova ("The VIX, the variance premium and stock market volatility," *Journal of Econometrics* 183(2), 2014, pp. 181–192) also loses significance in that specification.

**As a de-risking trigger:** the VIX enters mainly through volatility targeting (Section 9). Implied volatility predicts future volatility far more reliably than it predicts low returns.

**Since 2010:** VIX spikes in 2011, 2015, Feb 2018, March 2020 and 2022. Several were followed by fast recoveries, which penalizes rules that cut exposure after the spike.

**Verdict:** weak for equity vs cash, despite the strong recent decade; weak for factor timing.

### 7. Inflation and interest-rate changes

- **Equity premium:** inflation (infl; Fama & Schwert, "Asset returns and inflation," JFE 5(2), 1977, pp. 115–146) is a Welch-Goyal variable that does not hold up; in one GWZ strategy it beat all-equity by an insignificant margin. The T-bill rate is one of the three pre-2008 variables that still performed well. That is the most notable positive macro finding in the update, but it comes from a 46-variable search.
- **Regimes:** Kritzman, Page & Turkington fit Markov-switching models to inflation, growth and turbulence (Section 8).
- **Factor timing:** no robust out-of-sample evidence that inflation or rate changes time US style factors. Đikanović (2026, unrefereed) reports momentum suffers in near-zero or negative inflation.
- **2022 rate shock:** value beat growth as rates rose, but value spreads were also at record lows, so the two explanations cannot be separated.
- **Verdict:** weak.

### 8. Regime-switching models

- **Ang & Bekaert, "International Asset Allocation with Regime Shifts," *Review of Financial Studies* 15(4), 2002, pp. 1137–1187.** International equity correlations rise in volatile bear markets. International diversification still pays under regimes. The cost of ignoring regimes is small for all-equity portfolios but grows when a conditionally risk-free asset (cash) can be held.
- **Guidolin & Timmermann, "Asset Allocation under Multivariate Regime Switching," *Journal of Economic Dynamics and Control* 31(11), 2007, pp. 3503–3544.**
  - *Sample:* monthly CRSP data, January 1954 – December 1999, with 2000–2003 held out.
  - *Size split:* one of the few studies that splits by size. Small stocks are CRSP deciles 1–2, large stocks deciles 9–10, alongside 10-year bonds and T-bills.
  - *Regimes:* four (crash, slow growth, bull, recovery). Large stocks beat small by about 7% a year in the slow-growth state; the reverse holds in the bull state.
  - *Effect:* ignoring regimes can be costly even after parameter uncertainty, and out-of-sample forecasts support the model.
- **Kritzman, Page & Turkington, "Regime Shifts: Implications for Dynamic Strategies," *Financial Analysts Journal* 68(3), 2012, pp. 22–39.** Markov-switching models on turbulence, inflation and growth. A dynamic process beat static allocation in out-of-sample backtests, especially for investors trying to avoid large losses.
- **Practical problems:** regime probabilities must be filtered in real time, not smoothed over the full sample; macro inputs are revised; and the US has had about five distinct bear regimes since 1990.
- **Verdict:** weak to mixed. Gains concentrate in avoiding a few crashes, which is where overfitting is easiest.

### 9. Volatility targeting / volatility-managed portfolios

**Moreira & Muir, "Volatility-Managed Portfolios," *Journal of Finance* 72(4), 2017, pp. 1611–1644 (NBER WP 22208).**
- *Signal:* scale each factor's monthly return by the inverse of the previous month's realized variance:

$$f^{\sigma}_{t+1} = \frac{c}{\hat{\sigma}^2_t(f)}\, f_{t+1}$$

`f^{\sigma}_{t+1} = \frac{c}{\hat{\sigma}^2_t(f)}\, f_{t+1}`

- Here c is a constant chosen so the managed and unmanaged series have equal full-sample volatility; that choice is the source of the look-ahead critique.
- *Effect:* for the market, an annualized alpha of 4.9%, an appraisal ratio of 0.33, and a 25% increase in the buy-and-hold Sharpe ratio. Gains are documented for the market, value, momentum, profitability, return on equity, investment and betting-against-beta factors, plus the currency carry trade. In autumn 2008 the managed market strategy cashed out almost entirely and re-entered only as volatility receded.
- *Sample:* CRSP from 1926, value-weighted, so large-cap dominated.

**Cederburg, O'Doherty, Wang & Yan, "On the performance of volatility-managed portfolios," *Journal of Financial Economics* 138(1), 2020, pp. 95–117.**
- Across 103 equity strategies, managed portfolios do not systematically beat unmanaged ones in direct comparisons.
- Spanning-regression alphas are often positive, as in Moreira & Muir, but the implied strategies cannot be built in real time. Realistic out-of-sample versions generally earn lower certainty-equivalent returns and Sharpe ratios than the unmanaged portfolios, which the authors trace to structural instability in the spanning regressions.

**Liu, Tang & Zhou, "Volatility-Managed Portfolio: Does It Really Work?" *Journal of Portfolio Management* 46(1), 2019, pp. 38–51.**
- The standard application to the stock market has look-ahead bias.
- After correcting it, the strategy's maximum drawdown is 68–93% in almost all cases, and it beats the market only during the financial crisis.
- Three alternative volatility-timing strategies also fail to beat the market.

A real-time version of the scaling constant uses only data up to month t:

$$c_t = \frac{\operatorname{Var}_{\le t}(f)}{\operatorname{Var}_{\le t}\!\left(f/\hat{\sigma}^2_{t-1}\right)}$$

`c_t = \frac{\operatorname{Var}_{\le t}(f)}{\operatorname{Var}_{\le t}\!\left(f/\hat{\sigma}^2_{t-1}\right)}`

(Illustrative construction, mine, consistent with the expanding-window fix; not a formula from any of the papers.)

**Barroso & Detzel, "Do limits to arbitrage explain the benefits of volatility-managed portfolios?" *Journal of Financial Economics* 140(3), 2021, pp. 744–767.**
- Even with six cost-mitigation strategies, volatility management of factors other than the market generally produces zero abnormal returns after costs and significantly lowers Sharpe ratios.
- The managed *market* is robust to costs, concentrated in the most easily arbitraged stocks (a large-cap tilt), and outperforms only when investor sentiment is high.

**Barroso & Santa-Clara, "Momentum has its moments," *Journal of Financial Economics* 116(1), 2015, pp. 111–120.**
- *Signal:* scale winners-minus-losers to a constant 12% annualized volatility using realized volatility over the prior six months of daily returns:

$$w_t = \frac{\sigma_{\text{target}}}{\hat{\sigma}_{t,\,6m}}$$

`w_t = \frac{\sigma_{\text{target}}}{\hat{\sigma}_{t,\,6m}}`

- *Effect, July 1926 – December 2011:*
  - the Sharpe ratio rises from 0.53 to 0.97;
  - excess kurtosis falls from 18.24 to 2.68;
  - skew improves from −2.47 to −0.42;
  - maximum drawdown shrinks from −96.69% to −45.20%.
- The improvement holds in France, Germany, Japan and the UK, and turnover is close to plain momentum's.
- *Caveat:* long-short momentum on all stocks.

**Harvey, Hoyle, Korgaonkar, Rattray, Sargaison & Van Hemert, "The Impact of Volatility Targeting," *Journal of Portfolio Management* 45(1), 2018, pp. 14–33.**
- *Sample:* more than 60 assets, daily data from as early as 1926 through 2017.
- *Effect:* volatility scaling raises Sharpe ratios for risk assets (equities, credit) and for balanced and risk-parity portfolios, with negligible effect for bonds, currencies and commodities. It consistently reduces extreme returns and the volatility of volatility. For US equities over 1927–2017 the Sharpe ratio rises from 0.40 to 0.48–0.51 and is not very sensitive to the volatility estimate.
- *Look-ahead caveat:* the authors scale with a constant chosen ex post so the full-sample volatility hits the 10% target. Bongaerts et al. (below) cite this ex post scaling as a possible reason their results differ.

**Bongaerts, Kang & van Dijk, "Conditional Volatility Targeting," *Financial Analysts Journal* 76(4), 2020, pp. 54–71.**
- Conventional volatility targeting fails to improve performance consistently across global equity markets and can lead to markedly larger drawdowns; it raised expected shortfall in 8 of 10 markets, including the US.
- Adjusting exposure only in extreme high- and low-volatility states consistently raises Sharpe ratios and lowers drawdowns and tail risk, with low turnover and leverage, for major equity markets and momentum factors.

**Mylnikov, "Volatility Targeting: It's Complicated!" *Journal of Portfolio Management* 47(8), 2021, pp. 57–74.** After correcting two biases in earlier studies (future information in the benchmark, and judging by risk-adjusted measures), volatility targeting of US equities gives a more stable risk profile and marginally better returns but does not reduce tail loss.

**Implications for a long-only, unlevered model:**
- You cannot lever up in calm periods, so the strategy becomes de-risk-only.
- Monthly rebalancing on last month's volatility cuts exposure *after* a crash such as March 2020 and misses part of the rebound (my inference from the mechanics, not a published figure).
- The most defensible design is the Bongaerts-style conditional rule: de-risk only when volatility is in an extreme top bucket, with the threshold fixed in advance.

### 10. Market timing / equity-premium predictability ("when to hold cash")

The standard predictive regression and out-of-sample R² (as defined in Denk & Löffler and Goyal-Welch-Zafirov) are:

$$r_{t+1} = \alpha + \beta x_t + \varepsilon_{t+1}$$

`r_{t+1} = \alpha + \beta x_t + \varepsilon_{t+1}`

$$R^2_{OOS} = 1 - \frac{\sum_t (r_t - \hat{r}_{t-1})^2}{\sum_t (r_t - \bar{r}_{t-1})^2}$$

`R^2_{OOS} = 1 - \frac{\sum_t (r_t - \hat{r}_{t-1})^2}{\sum_t (r_t - \bar{r}_{t-1})^2}`

**Welch & Goyal, "A Comprehensive Look at the Empirical Performance of Equity Premium Prediction," *Review of Financial Studies* 21(4), 2008, pp. 1455–1508.** The classic predictors did poorly in-sample and out of sample for 30 years, looked unstable, and would not have helped a real-time investor time the market.

**Goyal, Welch & Zafirov, "A Comprehensive 2022 Look at the Empirical Performance of Equity Premium Prediction," *Review of Financial Studies* 37(11), 2024, pp. 3490–3557.**
- *Coverage:* 29 variables from 26 papers published after 2008, plus the original 17, extended to December 2021.
- *Decay:* 13 of the new variables had no in-sample predictive ability once extended. Only 9 of 29 (31%) improved their t-statistic with more data; among variables with original t above 3.0, 40% improved.
- *Survivors:* in a common specification, 4 new variables also predicted well out of sample (tchi, shtint, accrul, gpce), plus 3 pre-2008 variables (tby, i/k, eqis). Three more (ogap, tail, avgcor) did well if extended only forward. Accruals' performance comes entirely from the dot-com episode; the output gap does well if the sample starts after WWII.
- *Investment strategies:* only accrul, gpce and gip beat all-equity with statistical significance, and only weakly (t = 1.31, 1.54, 1.35). Another 16% of strategies beat it insignificantly; the remaining 84% underperformed, and about a third of those lost money outright.
- *Combination forecasts:* a t-weighted "smart consensus" performed well from the mid-1940s to the mid-1970s and has been nondescript since; no strategy built on it beat all-equity.
- *Data timing:* many financial-statement and macro variables are not available in time, and macro data are revised for years.

**Campbell & Thompson, "Predicting Excess Stock Returns Out of Sample: Can Anything Beat the Historical Average?" *Review of Financial Studies* 21(4), 2008, pp. 1509–1531.** With weak sign restrictions on coefficients and forecasts, many predictive regressions beat the historical average out of sample. The R² is small but economically meaningful for mean-variance investors.

**Rapach, Strauss & Zhou, "Out-of-Sample Equity Premium Prediction: Combination Forecasts and Links to the Real Economy," *Review of Financial Studies* 23(2), 2010, pp. 821–862.** Combining single-variable forecasts gives consistent out-of-sample gains. As reported by Neely, Rapach, Tu & Zhou (2014), the mean of 15 forecasts gives a quarterly out-of-sample R² of 3.58% over 1965:1–2005:4.
- Neely et al., "Forecasting the Equity Risk Premium: The Role of Technical Indicators," *Management Science* 60(7), 2014, pp. 1772–1791, report 0.63% monthly for a 14-variable combination over 1966–2008.
- Löffler (Ulm University working paper, 2021) shows the original paper's utility gains roughly vanish against a buy-and-hold benchmark.

**Denk & Löffler, "Predicting the Equity Premium with Combination Forecasts: A Reappraisal," *Review of Asset Pricing Studies* 14(4), 2024, pp. 545–577 (EFMA 2022 working-paper version).**
- *Design:* they split the 1965–2020 out-of-sample period into 1965–1992 and 1993–2020.
- *Effect:* most methods beat the historical mean in the first half. Since the early 1990s none of the methods (combinations, penalized regressions, dimension reduction) shows significant forecasting gains, on either accuracy or utility.

**Verdict for cash timing:** none of these papers studies the S&P 400 separately; the targets are the S&P 500 or the CRSP index. The evidence supports small, sign-restricted tilts at most, not binary moves to cash.

### 11. Why timing evidence is fragile

- **Few independent regimes.** Since 1990, when VIX data begins, the US has had four NBER recessions (1990–91, 2001, 2008–09, 2020). A macro signal tested since 1990 has about four independent observations of the event it is meant to anticipate.
- **Persistent-regressor (Stambaugh) bias.** Stambaugh, "Predictive Regressions," *Journal of Financial Economics* 54(3), 1999, pp. 375–421 (NBER TWP 240): when returns are regressed on a lagged, persistent regressor whose shocks correlate with return shocks, OLS is biased in finite samples. For the dividend-yield regression over 1927–96, the bias is one-third of the OLS estimate and the correct p-value is roughly three times the usual one. Valuation ratios, term spreads and credit spreads are all highly persistent; Haddad et al. find the bias almost as large as the coefficient when predicting the market with its own B/M.
- **Multiple testing.** Harvey, Liu & Zhu, "…and the Cross-Section of Expected Returns," *Review of Financial Studies* 29(1), 2016, pp. 5–68: a new factor needs t > 3.0, and most claimed findings in financial economics are likely false. GWZ find modest support: variables with higher original t-statistics were somewhat more likely to improve.
- **Post-publication decay.** McLean & Pontiff, "Does Academic Research Destroy Stock Return Predictability?" *Journal of Finance* 71(1), 2016, pp. 5–32: across 97 predictors, returns are 26% lower out of sample and 58% lower after publication, implying about 32% from publication-informed trading.
- **Limits of in-sample R².** Monthly predictive R² is typically below 1%, and single episodes can decide a result; in GWZ, accruals' predictive power comes from one episode.

---

## Where studies disagree, and why

| Source of disagreement | Pro-timing side | Skeptical side |
|---|---|---|
| Benchmark | vs static single factor (Haddad et al.; Moreira-Muir spanning alphas) | vs diversified multi-factor portfolio (Asness et al. 2017); vs unmanaged head-to-head (Cederburg et al.) |
| Long-short vs long-only | Most positive results are long-short, often all-CRSP, with half the weight in below-median-size stocks | Long-only large-cap capture is smaller; Barroso-Detzel show costs remove non-market alphas |
| Sample period | Pre-1993 or pre-2005 samples (Rapach et al.; Moreira-Muir from 1926) | Post-1993 extensions (Goyal-Welch-Zafirov; Denk-Löffler) |
| Real-time construction | Full-sample scaling constants, smoothed regimes, revised macro data | Rolling constants (Liu-Tang-Zhou), data lags (Ilmanen et al.), benchmark biases (Mylnikov) |
| Cash-timing benchmark | Optimized trailing-mean benchmark (Rapach et al.) | Buy-and-hold benchmark (Löffler 2021) |
| What drives momentum | Factor momentum subsumes stock and industry momentum (Ehsani-Linnainmaa; Arnott-Kalesnik-Linnainmaa) | Industry momentum not subsumed (Yan-Yu); internationally factor momentum does not explain stock momentum (Cakici et al. 2025) |
| Statistical restrictions | Economic restrictions help (Haddad et al.; Campbell-Thompson) | They help statistically but gains are modest after costs (Ilmanen et al.) |

## Data needed and point-in-time pitfalls

| Signal | Series (source) | Availability | Look-ahead risks |
|---|---|---|---|
| Term spread | FRED T10Y2Y, T10Y3M (daily) | Free; market data, not revised | Use the month-end value known at rebalance |
| T-bill rate | FRED TB3MS / DGS3MO | Free | Minimal |
| Credit spread | FRED BAA10Y; Moody's BAA and AAA for BAA-AAA | Free | Low revision risk |
| HY OAS | FRED BAMLH0A0HYM2 (ICE BofA) | FRED has kept only 3 years of observations since April 2026; full history must come from ICE | Splice risk if you mix sources |
| Excess bond premium | Federal Reserve Board EBP file | Free | Re-estimated each release; archive vintages yourself |
| Bank credit standards | FRED DRTSCILM (SLOOS, quarterly, from 1990 Q2) | Free | Use the survey release date, not the survey quarter |
| VIX | FRED VIXCLS (daily from January 1990); CBOE history | Free | Use the close on the rebalance date |
| Realized volatility | Daily S&P 500/400 index returns | Price levels free; total-return series may need a vendor | Estimate scaling constants and thresholds on expanding windows only |
| Inflation | FRED CPIAUCSL (SA) / CPIAUCNS (NSA) | Free | CPI for month m is released mid-month m+1; seasonal factors are revised, so use ALFRED vintages or NSA YoY with a 1–2 month lag |
| GDP, unemployment, output gap | FRED / ALFRED vintages | Free | Revised for years; use first-release vintages; never use NBER recession dates as a signal |
| Factor returns (factor momentum) | Ken French Data Library; AQR datasets | Free | Library values change across vintages; better to compute sleeve returns from your own point-in-time S&P 500/400 constituents |
| Valuation spreads | Your own fundamentals (B/M, E/P of top vs bottom score quintile) | Needs point-in-time fundamentals (vendor) | Apply 3–6 month reporting lags; use point-in-time index membership |
| Equity-premium predictor panel | Amit Goyal's website (GWZ data) | Free | GWZ note many variables are not available in time |

## Recommendations for your model

1. **Do not build macro switches.** Don't use term spread, credit spreads/EBP, CPI, rate changes or Markov regimes to trigger factor-weight changes or cash. The strongest evidence (Goyal-Welch-Zafirov; Ilmanen et al.) says they fail after lags and costs, and your backtest will contain at most four or five independent regime episodes.
2. **If you time anything, use these two:**
   - *Factor-momentum tilt:* compute each long-only sleeve's trailing 12-month active return vs its benchmark (S&P 500 or S&P 400 separately). Shift weight modestly, for example ±25% of the sleeve's static weight, toward positive-momentum sleeves. Cap turnover.
   - *Conditional de-risking overlay:* cut equity from 100% to, say, 50–75% only when trailing 1-month realized volatility (or VIX) is in its top decile on an expanding-window percentile. Return to full exposure when it normalizes. Do not lever up in calm periods.
3. **Treat valuation spreads as a diagnostic** or a small, slow weight. They are the most consistent of the weak timing signals, but they pay off over years and are highly correlated with your value sleeve.
4. **Testing protocol:**
   - Use ALFRED vintages and publication lags.
   - Estimate all constants and thresholds on expanding windows.
   - Report 2010–present separately.
   - Compare against a static equal-weight factor blend and against buy-and-hold.
   - Require t > 3 or a deflated-Sharpe adjustment.
   - Count the independent episodes driving any gain.
   - Run large caps and mid caps separately, because almost no published paper does.

## Caveats

- **Size splits are almost absent.** Only Guidolin & Timmermann (CRSP deciles 1–2 vs 9–10) and Barroso & Detzel (gains concentrated in easily arbitraged stocks) speak directly to size. Gupta & Kelly's factors put half their weight below the NYSE median, and Ilmanen et al.'s stock universe excludes the smallest stocks. Market-level results (Moreira-Muir, Harvey et al., Bongaerts et al.) are effectively large-cap. No paper reviewed tests S&P 400 mid caps specifically.
- **Post-2010 evidence is thin by construction.** Most papers end between 2015 and 2021. COVID (2020) and the 2022 rate shock are single episodes.
- **Working-paper versions.** A few figures come from the working-paper version of a published paper: Haddad et al.'s 0.71 Sharpe ratio (NBER), Chen-Petkova-Zhang's 0.41 correlation, and Denk-Löffler's split-sample design (EFMA 2022). Published versions may differ slightly.

## Ranked summary table (long-only, monthly, S&P 500 / S&P 400)

| Rank | Signal | Strength of evidence | Works in large caps? | Works in mid caps? | Data needed (free?) |
|---|---|---|---|---|---|
| 1 | Volatility management of total equity exposure (de-risk only, conditional / extreme-state) | Mixed (market-level survives costs per Barroso-Detzel; real-time drawdown and head-to-head critiques) | Likely yes: index-level, value-weighted tests are large-cap dominated | Not tested separately | Daily index returns; VIXCLS (free: FRED/CBOE) |
| 2 | Factor momentum (12-month, time-series) across factor sleeves | Mixed (strong in long-short across 65+ factors; timing component disputed by Leippold & Yang; weaker internationally per Cakici et al.) | Not split by size; plausible but unverified | Not tested separately | Factor returns (free: Ken French/AQR; better self-built point-in-time) |
| 3 | Volatility scaling of the momentum sleeve | Mixed (strong, Barroso & Santa-Clara; long-short, all stocks) | Not split by size | Not tested separately | Daily sleeve returns (self-built) |
| 4 | Valuation spreads (value spread / factor B/M spreads) | Weak to mixed (most consistent timing signal in Ilmanen et al., but modest after costs and correlated with value) | Not split by size | Not tested separately | Point-in-time fundamentals (vendor) |
| 5 | T-bill rate (and, more weakly, term spread) for equity vs cash | Weak (held up in GWZ 2024, but no significant timing strategy; chosen from a 46-variable search) | S&P 500 / CRSP index only | Not tested | TB3MS, T10Y2Y, T10Y3M (free: FRED) |
| 6 | Regime-switching (Markov) on growth/inflation/turbulence | Weak (gains hinge on a few crashes; smoothed-probability look-ahead) | Guidolin-Timmermann model large stocks separately | Not tested | FRED/ALFRED vintages (free) |
| 7 | Credit conditions (BAA-AAA, HY OAS, EBP, bank credit standards) | Weak for returns (strong for recession forecasting; crdstd economically but not statistically useful) | Not split | Not tested | BAA10Y, DRTSCILM (free: FRED); HY OAS (FRED keeps 3 years; full history from ICE); EBP (free: Fed, revised) |
| 8 | VIX level / variance risk premium for equity vs cash | Weak (vrp t = 0.72 to 2021 and lost 2.6–7.0% a year as a timing rule; SVIX insignificant in GWZ's common specification; strong last decade per GWZ) | Index-level, so S&P 500 | Not tested | VIXCLS (free: FRED) |
| 9 | Term spread for factor timing | Weak (one unrefereed doctoral paper, for BAB) | Not split | Not tested | T10Y2Y, T10Y3M (free: FRED) |
| 10 | Inflation / rate changes for factor timing | Weak to none | Not split | Not tested | CPIAUCSL via ALFRED vintages (free; publication lag and revisions) |
| 11 | Combination macro forecasts (Rapach-Strauss-Zhou style) | Weak in recent decades (no significant gains 1993–2020 per Denk & Löffler; GWZ consensus nondescript since the mid-1970s) | S&P 500 / CRSP index only | Not tested | Goyal predictor dataset (free) |

---

## References (all checked against a primary source)

- Ang, A. & Bekaert, G. (2002). International Asset Allocation with Regime Shifts. *Review of Financial Studies* 15(4), 1137–1187.
- Arnott, R., Harvey, C., Kalesnik, V. & Linnainmaa, J. (2021). Reports of Value's Death May Be Greatly Exaggerated. *Financial Analysts Journal* 77(1), 44–67.
- Arnott, R., Kalesnik, V. & Linnainmaa, J. (2023). Factor Momentum. *Review of Financial Studies* 36(8), 3034–3070.
- Asness, C. (2016). The Siren Song of Factor Timing aka "Smart Beta Timing" aka "Style Timing". *Journal of Portfolio Management* 42(5), from p. 1. Plus the author's AQR post "Resisting the Siren Song of Factor Timing" (15 April 2016).
- Asness, C., Chandra, S., Ilmanen, A. & Israel, R. (2017). Contrarian Factor Timing is Deceptively Difficult. *Journal of Portfolio Management* 43(5), 72–87.
- Barroso, P. & Detzel, A. (2021). Do limits to arbitrage explain the benefits of volatility-managed portfolios? *Journal of Financial Economics* 140(3), 744–767.
- Barroso, P. & Santa-Clara, P. (2015). Momentum has its moments. *Journal of Financial Economics* 116(1), 111–120.
- Bekaert, G. & Hoerova, M. (2014). The VIX, the variance premium and stock market volatility. *Journal of Econometrics* 183(2), 181–192.
- Bollerslev, T., Tauchen, G. & Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. *Review of Financial Studies* 22(11), 4463–4492.
- Bongaerts, D., Kang, X. & van Dijk, M. (2020). Conditional Volatility Targeting. *Financial Analysts Journal* 76(4), 54–71.
- Cakici, N., Fieberg, C., Metko, D. & Zaremba, A. (2025). Factor momentum versus price momentum: Insights from international markets. *Journal of Banking & Finance* 170.
- Campbell, J. & Thompson, S. (2008). Predicting Excess Stock Returns Out of Sample: Can Anything Beat the Historical Average? *Review of Financial Studies* 21(4), 1509–1531.
- Cederburg, S., O'Doherty, M., Wang, F. & Yan, X. (2020). On the performance of volatility-managed portfolios. *Journal of Financial Economics* 138(1), 95–117.
- Chava, S., Gallmeyer, M. & Park, H. (2015). Credit conditions and stock return predictability. *Journal of Monetary Economics* 74, 117–132.
- Chen, L., Petkova, R. & Zhang, L. (2008). The expected value premium. *Journal of Financial Economics* 87(2), 269–280.
- Cohen, R., Polk, C. & Vuolteenaho, T. (2003). The Value Spread. *Journal of Finance* 58(2), 609–641.
- Denk, S. & Löffler, G. (2024). Predicting the Equity Premium with Combination Forecasts: A Reappraisal. *Review of Asset Pricing Studies* 14(4), 545–577.
- Đikanović, K. (2026). Conditional Performance of Factor Portfolios – Factor Decomposition and Regime-Dependent Return Dynamics. EFMA 2026 Merton H. Miller Doctoral Student Seminar submission (unrefereed).
- Ehsani, S. & Linnainmaa, J. (2022). Factor Momentum and the Momentum Factor. *Journal of Finance* 77(3), 1877–1919.
- Fama, E. & Schwert, G. W. (1977). Asset returns and inflation. *Journal of Financial Economics* 5(2), 115–146.
- Favara, G., Gilchrist, S., Lewis, K. & Zakrajšek, E. (2016). Recession Risk and the Excess Bond Premium. FEDS Notes, Federal Reserve Board, 8 April.
- Gilchrist, S. & Zakrajšek, E. (2012). Credit Spreads and Business Cycle Fluctuations. *American Economic Review* 102(4), 1692–1720.
- Goyal, A., Welch, I. & Zafirov, A. (2024). A Comprehensive 2022 Look at the Empirical Performance of Equity Premium Prediction. *Review of Financial Studies* 37(11), 3490–3557.
- Guidolin, M. & Timmermann, A. (2007). Asset allocation under multivariate regime switching. *Journal of Economic Dynamics and Control* 31(11), 3503–3544.
- Gupta, T. & Kelly, B. (2019). Factor Momentum Everywhere. *Journal of Portfolio Management* 45(3), 13–36.
- Haddad, V., Kozak, S., Santosh, S. & Van Nieuwerburgh, S. (2020). Factor Timing. *Review of Financial Studies* 33(5), 1980–2018.
- Harvey, C., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M. & Van Hemert, O. (2018). The Impact of Volatility Targeting. *Journal of Portfolio Management* 45(1), 14–33.
- Harvey, C., Liu, Y. & Zhu, H. (2016). …and the Cross-Section of Expected Returns. *Review of Financial Studies* 29(1), 5–68.
- Ilmanen, A., Israel, R., Lee, R., Moskowitz, T. & Thapar, A. (2021). How Do Factor Premia Vary Over Time? A Century of Evidence. *Journal of Investment Management* 19(4), 15–57.
- Kritzman, M., Page, S. & Turkington, D. (2012). Regime Shifts: Implications for Dynamic Strategies. *Financial Analysts Journal* 68(3), 22–39.
- Leippold, M. & Yang, H. (2021). The Anatomy of Factor Momentum. SSRN working paper 3517888.
- Liu, F., Tang, X. & Zhou, G. (2019). Volatility-Managed Portfolio: Does It Really Work? *Journal of Portfolio Management* 46(1), 38–51.
- Löffler, G. (2021). Equity Premium Forecasts Tend to Perform Worse Against a Buy-and-Hold Benchmark. Ulm University working paper.
- Martin, I. (2017). What is the Expected Return on the Market? *Quarterly Journal of Economics* 132(1), 367–433.
- McLean, R. D. & Pontiff, J. (2016). Does Academic Research Destroy Stock Return Predictability? *Journal of Finance* 71(1), 5–32.
- Moreira, A. & Muir, T. (2017). Volatility-Managed Portfolios. *Journal of Finance* 72(4), 1611–1644.
- Mylnikov, G. (2021). Volatility Targeting: It's Complicated! *Journal of Portfolio Management* 47(8), 57–74.
- Neely, C., Rapach, D., Tu, J. & Zhou, G. (2014). Forecasting the Equity Risk Premium: The Role of Technical Indicators. *Management Science* 60(7), 1772–1791.
- Rapach, D., Strauss, J. & Zhou, G. (2010). Out-of-Sample Equity Premium Prediction: Combination Forecasts and Links to the Real Economy. *Review of Financial Studies* 23(2), 821–862.
- Stambaugh, R. (1999). Predictive Regressions. *Journal of Financial Economics* 54(3), 375–421.
- Welch, I. & Goyal, A. (2008). A Comprehensive Look at the Empirical Performance of Equity Premium Prediction. *Review of Financial Studies* 21(4), 1455–1508.
- Yan, J. & Yu, J. (2023). Cross-stock momentum and factor momentum. *Journal of Financial Economics* 150(2), 103716.

---

## Unverified: do not rely on without checking

Each item was in an earlier draft of this report and was removed from the body or narrowed there because it could not be confirmed from a primary source.

- **Asness (2016), end page "6".** Claim: the editorial runs pp. 1–6. Tried: the DOI landing page (shows start page 1 only) and AQR's pages; no end page shown.
- **Asness et al. (2017), "At first glance, valuation-based timing of styles appears promising."** Claim: a direct quote from the paper. Tried: AQR article and supplement pages and the Loughborough library record; the quote did not appear in the text I could open.
- **Ilmanen et al. (2021), "inverse volatility" as one of the two best timing signals.** Claim: alongside valuation spreads. Tried: the JOIM PDF (first ~22,000 characters); the opened text names valuation spreads as most consistent but does not rank inverse volatility.
- **Leippold & Yang, pure-timing t-statistics "below 2".** Claim: the timing component is statistically insignificant at that threshold. Tried: SSRN abstract page and the OSF data deposit; the full paper text was not accessible.
- **Liu, Tang & Zhou (2019), drawdowns of 56% (uncorrected) and ~50% (market), and 5–20-year estimation windows.** Claim: comparison figures and method detail. Tried: the publisher's full-text PDF (timed out), ProQuest (redirect), SSRN and WashU abstract pages (abstract only).
- **Harvey et al. (2018), US equity volatility of volatility falling from 4.6% to 1.8%.** Claim: the specific numbers. Tried: the authors' published PDF at Duke; the figures sit in a table that came through unreadable, and the readable text gives only the direction. Previously sourced to an Alpha Architect summary.
- **Stambaugh bias formula.** Claim: `E[\hat{\beta} - \beta] = \frac{\sigma_{uv}}{\sigma_v^2} E[\hat{\rho} - \rho], \; E[\hat{\rho} - \rho] \approx -\frac{1 + 3\rho}{T}`. Tried: NBER TWP 240 PDF; the text extraction stopped before the derivation in Section 2. Replaced in the body by Stambaugh's own reported magnitudes.
- **Denk & Löffler, "each" Rapach-Strauss-Zhou combination forecast has a negative out-of-sample R² over 1993–2020.** Claim: the stronger wording. Tried: the EFMA 2022 working-paper PDF (first ~20,000 characters, which confirm the 1965–1992 / 1993–2020 split and that no method has significant gains after 1993); the sentence itself appeared only in a search-tool excerpt of Section 4.2. Narrowed to "no significant gains".
- **Goyal-Welch-Zafirov on Martin's SVIX: "dismissed" as a predictor, trading 1.1–10.4% a year below all-equity, and doing "too well" relative to Martin's hypothesis in the last decade.** Claim: the paper's per-variable discussion of rsvix. Tried: the published PDF (first 30,000 characters) and the OUP article page (first 100,000 characters); the rsvix discussion section was beyond both portions. Replaced in the body by the verified table values (t = 0.33, out-of-sample R² −3.27%).
- **Cederburg et al. (2020), momentum having the largest volatility-managed alpha, with market, profitability, BAB and ROE "standing out".** Claim: from an Alpha Architect summary, not the paper. Tried: the paper's abstract on RePEc and the University of Arizona page; neither ranks factors.
- **GitHub replication of Moreira & Muir (market alpha concentrated in 1926–1965).** Claim: alpha insignificant in later windows. Not a scholarly or primary source; not checked.
