# Combining Stock-Return Signals into One Score — Literature Review (citation-checked)

Dec 4, 2026 · @delta

## Citation-check note

All 42 references in the original report exist, and none is invented. The first check (4 Dec 2026) corrected five claims. A second check, also on 4 Dec 2026, re-opened every item still flagged at a primary source: the journal's page, SSRN, NBER, arXiv or the authors' own pages. Most flags are now cleared. Anything still unverified has been narrowed or replaced in the text and is listed in the final section, "Unverified: do not rely on without checking".

What changed from the original report:

- **Hou, Xue & Zhang (2020)**: the figures came from the working paper. The published RFS version has 447 anomalies, of which 64% are insignificant (85% at t = 3), including 93% of the liquidity variables. The original said 452 anomalies, 65%, 82% and 96%. **\[corrected\]**
- **Chen, Pelger & Zhu (2024)**: the original used the drop to a Sharpe of 0.9 in the 550 largest stocks as evidence against deep learning. The paper says the GAN is "still larger than for the other models" there, and that "the linear models collapse" in large caps. **\[corrected\]**
- **Azevedo, Hoegner & Velikov**: the "13–40%" cost figure is not in the paper; costs lower the Sharpe ratio by about 15% on average. The original also left out that, after costs and from 2005 on, most of their ML strategies fail to beat the market's Sharpe ratio. **\[corrected\]**
- **Denk & Löffler (2022)**: the source does not say that every combination forecast has a negative out-of-sample R² for 1993–2020. It says none of them shows a significant gain. **\[corrected\]**
- **Ghayur, Heaney & Platt (2018)**: this paper favours portfolio blending at low-to-moderate tracking error, which is where most long-only mandates run. That cuts against the original's "integrate, don't sleeve" advice, so the advice is now qualified. **\[corrected\]**
- **Verified in the first check** (flagged as unverified in the original): Smith & Wallis (2009); Chen & Zimmermann's Critical Finance Review paper; Chen & Welch as the authors of "What Useful Alphas?"; Hiraki & Shino as the authors of the BoJ SHAP slides.

What the second check changed:

- **Now verified at the primary source**:
  - All of Gu, Kelly & Xiu's portfolio figures, variable-importance finding, characteristic lags and no-cross-validation statement (NBER w25398).
  - All of Avramov, Cheng & Metzker's table figures, break-even and estimated costs (0.64% for non-microcaps, from the Brandt et al. 2009 cost model), long-leg alphas, retraining result and IPCA figures (authors' PDF).
  - Leippold et al.'s 2.58% R² (paper).
  - Chen & Zimmermann's 25%/40% decay figures (arXiv full text).
  - Jensen, Kelly & Pedersen's quote on post-publication results (publisher's version).
  - The Probability of Backtest Overfitting's volume and pages (journal page).
  - Clarke et al.'s pages (journal page).
  - Green, Hand & Zhang's 94 characteristics (abstract).
  - Han et al.'s value-weighted R² (authors' appendix).
  - Ghayur et al.'s Table 3 (the FAJ's In Practice page on the CFA Institute site).
  - Chen, Pelger & Zhu's and Azevedo et al.'s figures (full texts on arXiv and the AEA site).
- **Two first-check corrections reversed**: the Chen & Zimmermann sentence on the remaining decay being a fall in expected returns is in the paper, so it is restored. The original's citation for the Probability of Backtest Overfitting (2017, 20(4), 39–69) was right.
- **Narrowed or replaced**: the Timmermann quote (replaced by Smith & Wallis's abstract); Rapach et al.'s 3.58% and 2.34% figures (replaced by their abstract); Freyberger et al.'s Sharpe figures (narrowed to the NBER abstract); Haugen & Baker's characteristic count; Han et al.'s dispersion claim; Avramov et al.'s non-microcap VIX split (replaced by the full-universe split); Lewellen's ResearchGate figures.
- **New evidence added**: Green, Hand & Zhang (2017) and Leippold et al. (2022) both report weak predictability in larger stocks.

Inline markers: **\[secondary\]** means a figure was confirmed only through another source that quotes it. Unmarked figures were checked against the paper, its abstract or its publisher's page. No **\[unverified\]** markers remain in the body; those items are in the final section.

## TL;DR

For a long-only, monthly S&P 500/400 model with 5–15 years of point-in-time history, the best-supported approach is an equal-weighted (or theme-equal-weighted) z-score composite of signals that the literature has already validated. Data-driven weights should only nudge it, shrunk hard toward equal weights. A Grinold-style IC scaling then turns the score into an expected return. Machine learning gains are real in broad samples. Most studies find they shrink sharply in large caps, after costs and under economic restrictions, but one deep-learning paper (Chen, Pelger & Zhu) finds the opposite pattern in large caps.

- **Equal weights are the default.** In DeMiguel, Garlappi & Uppal (2009), none of 14 optimised models consistently beats 1/N out of sample. Beating it needs about 3,000 months of data with 25 assets. Simple forecast averaging works as shrinkage (Rapach, Strauss & Zhou 2010). With 60–180 months, shrink estimated weights toward equal weights or toward priors from long academic histories.
- **ML's edge is mostly where you will not trade.** Gu, Kelly & Xiu (2020) report top-1,000-stock R² of 0.52–0.70% for trees and neural nets, against 0.31% for a 3-variable OLS. In Avramov, Cheng & Metzker (2023), the NN signal's value-weighted FF6 alpha falls by 66% to an insignificant 0.31%/month once microcaps are excluded. Its break-even cost (0.36%) is then below the paper's estimated 0.64% trading cost for non-microcaps. Blitz et al. (2023) find that one-month ML strategies earn close to zero net of costs after 2004.
- **Where studies disagree.** Chen, Pelger & Zhu (2024) find their GAN model still beats linear models in the 550 largest stocks, where linear SDF models collapse. Azevedo, Hoegner & Velikov (working paper) find LSTM strategies stay profitable net of costs. Neither is a long-only large-cap test.
- **Explainability and calibration are cheap if the model is linear in standardised signals.** Each stock's score is a sum of signal contributions. It maps to an expected return through α = IC × σ × z, checked with a Lewellen-style predictive-slope regression. Use SHAP and monotone constraints only if you move to gradient boosting. Judge backtests with deflated Sharpe ratios and purged, embargoed walk-forward tests.

## Key findings

1. **Simple beats estimated when estimation error dominates.** None of 14 optimised portfolio models consistently beat 1/N on Sharpe ratio, certainty-equivalent return or turnover across seven datasets (DeMiguel et al. 2009). The same logic applies to signal weights: weights estimated from 5–15 years of noisy IC are mostly noise.
2. **Fama-MacBeth composites work but overstate dispersion.** Lewellen (2015) finds that 15-characteristic rolling FM forecasts have a predictive slope of 0.74 (SE 0.07). The forecasts need shrinking by about a quarter to be calibrated.
3. **ML gains are real but fragile in your setting.** The gains over linear models are largest in equal-weighted, all-stock, long-short tests. Value weighting, dropping microcaps or distressed firms, and costs remove most of the gap in most studies (Avramov et al.; Blitz et al.; Chen & Welch; Green, Hand & Zhang 2017). Chen, Pelger & Zhu are the exception noted above.
4. **Costs favour combining signals into one score** (DeMiguel, Martín-Utrera, Nogales & Uppal 2020). Costs raise the number of jointly significant characteristics from 6 to 15, because trades for different characteristics cancel out. Ghayur, Heaney & Platt (2018) qualify this for long-only portfolios (finding 6).
5. **Expect decay.** Published predictors earn 26% less out of sample and 58% less after publication (McLean & Pontiff 2016). With NYSE breakpoints and value weighting, 64% of 447 anomalies are insignificant (Hou, Xue & Zhang 2020, published version) **\[corrected\]**. Against that, Jensen, Kelly & Pedersen (2023) find a Bayesian replication rate of 82.4%, with factors grouping into 13 themes. That supports priors set at theme level.
6. **In long-only portfolios, the blending method depends on active risk.** In an equal-weighted Russell 1000 test (1979–2016), blending separate factor portfolios gives a higher information ratio at low exposure: 0.89 against 0.59 for one composite signal. Signal blending wins only at high exposure, 0.61 against 0.54 (Ghayur et al. 2018) (their Table 3, as reported on the FAJ's In Practice page). The authors note that most investors do not run multifactor strategies at high exposure.

## 1. Equal-weighted vs signal-weighted vs regression vs ML composites

The case for equal weights comes from portfolio theory and forecast combination, not from any single stock-selection paper.

### Equal-weighted z-score composites

- **DeMiguel, Garlappi & Uppal (2009), RFS 22(5), 1915–1953.** Sample: seven empirical datasets. Method: 14 sample-based mean-variance models and estimation-error-robust versions, each against 1/N. Result: none is consistently better than 1/N on Sharpe ratio, certainty-equivalent return or turnover. Calibrated to US equities, beating 1/N needs about 3,000 months of data with 25 assets and about 6,000 with 50. Relevance: high. Weighting K signals by estimated mean-variance or Sharpe weights is the same problem with K "assets", and you have 60–180 months.
- **Rapach, Strauss & Zhou (2010), RFS 23(2), 821–862.** Sample: the US equity premium, as a time series. Method: mean and other combinations of single-predictor forecasts. Result (abstract): combining "delivers statistically and economically significant out-of-sample gains relative to the historical average" consistently over time, partly by "substantially reducing forecast volatility". Out of sample: Denk & Löffler (2022, EFMA working paper) find that from 1993 to 2020 none of the combination or penalised-regression methods shows a significant gain over the historical mean. Relevance: indirect, since this is market timing rather than the cross-section, but the averaging-as-shrinkage mechanism carries over.
- **The forecast-combination puzzle.** Smith & Wallis (2009), "A Simple Explanation of the Forecast Combination Puzzle", *Oxford Bulletin of Economics and Statistics* 71(3), 331–355. Their abstract describes simple combinations as repeatedly outperforming sophisticated weighted ones in empirical work. It attributes this to "finite-sample error in estimating the combining weights", the same estimation-error argument as DeMiguel et al. Background survey: Timmermann (2006), "Forecast Combinations", *Handbook of Economic Forecasting* vol. 1, ch. 4, 135–196.

### Signal-weighted composites (IC, IC-IR, Sharpe, inverse-volatility, mean-variance, factor timing)

I found no high-quality evidence that IC- or Sharpe-weighted composites reliably beat equal weights out of sample in large caps after costs. DeMiguel et al. (2009) predict they will not with short windows. Inverse-volatility weighting has the least estimation error, because volatilities are estimated far more precisely than means. Mean-variance and factor-timing weights carry the most risk. Conclusion (my inference): use estimated weights only as a small tilt away from equal weights.

### Regression-based combination (Fama-MacBeth / cross-sectional OLS)

- **Lewellen (2015), "The Cross-section of Expected Stock Returns", Critical Finance Review 4(1), 1–44.** Sample: US stocks, with results for all stocks and for large stocks (above the NYSE median) throughout. Method: 10-year rolling FM slopes on up to 15 characteristics, forecasting next-month returns. Result (abstract): forecasts have a cross-sectional SD of 0.87% a month and a predictive slope of 0.74 (SE 0.07). Relevance: high. It is the closest analogue to a regression composite, and a slope below 1 is a direct calibration warning.
- **Green, Hand & Zhang (2017), RFS 30(12), 4389–4436.** Method: 94 characteristics in Fama-MacBeth regressions that avoid overweighting microcaps. Result (abstract): 12 characteristics are reliably independent in non-microcaps over 1980–2014, but only two since 2003. Outside microcaps, hedge returns from characteristic-based predictability have been insignificant since 2003. Relevance: high. It is direct evidence that multi-characteristic composites weakened sharply in larger stocks after 2003.
- **Haugen & Baker (1996), "Commonality in the determinants of expected stock returns", JFE 41(3), 401–439.** An early out-of-sample, many-factor cross-sectional regression model.
- **Han, He, Rapach & Zhou (2024), "Cross-sectional expected returns: new Fama–MacBeth regressions in the era of machine learning", Review of Finance 28(6), 1807–1831.** Method: FM regressions with regularisation and predictor selection, plus forecast combination and encompassing, on over 200 characteristics. It extends out-of-sample R² to the cross-section, including a value-weighted version (authors' Internet Appendix, Eq. A.44). Result (abstract): significantly better out-of-sample accuracy and substantial economic value; "a relatively large number of characteristics matter".

### Machine learning

- **Gu, Kelly & Xiu (2020), "Empirical Asset Pricing via Machine Learning", RFS 33(5), 2223–2273.** Sample: about 30,000 US stocks, March 1957–Dec 2016, with 94 characteristics, macro interactions and industry dummies. Training ran 1957–1974, validation 1975–1986 and testing 1987–2016, refit yearly with an expanding window. Monthly out-of-sample R², % (Table 1, checked against NBER w25398):

| Model | All stocks | Top 1,000 | Bottom 1,000 |
| --- | --- | --- | --- |
| OLS (all predictors) +H | −3.46 | −11.28 | −1.30 |
| OLS-3 (size, B/M, momentum) +H | 0.16 | 0.31 | 0.17 |
| PLS | 0.27 | −0.14 | 0.42 |
| PCR | 0.26 | 0.06 | 0.34 |
| Elastic net +H | 0.11 | 0.25 | 0.20 |
| GLM +H | 0.19 | 0.14 | 0.30 |
| Random forest | 0.33 | 0.63 | 0.35 |
| GBRT +H | 0.34 | 0.52 | 0.32 |
| NN1 / NN2 / NN3 / NN4 / NN5 | 0.33 / 0.39 / 0.40 / 0.39 / 0.36 | 0.49 / 0.62 / 0.70 / 0.67 / 0.64 | 0.38 / 0.46 / 0.45 / 0.47 / 0.42 |

The authors write that trees and neural nets are "especially successful among large stocks". They read that as ML not merely picking up illiquidity. The large-cap rows come from a model trained on all stocks. Portfolio results (NBER w25398 rev1):

- A neural-net long-short decile strategy earns an annualised Sharpe of 1.35 value-weighted and 2.45 equal-weighted, against 0.61 and 0.83 for OLS.
- The NN4 value-weighted spread has an FF5+Mom alpha of 1.76%/month (t = 6.00), against 0.39% (t = 2.76) for OLS-3 (Table 8). Its monthly turnover is 126.81%, against 58.20%.
- Excluding stocks below the NYSE 20th percentile, the equal-weighted NN4 spread still earns a Sharpe of 1.69.

The paper says all methods "agree on the same small set of dominant predictive signals": price trends (momentum, industry momentum, short-term reversal), liquidity and volatility. Caveat: penalised linear models are weak in the top 1,000 (PLS −0.14, ENet 0.25), while a 3-variable OLS already gets 0.31.

- **Freyberger, Neuhierl & Weber (2020), "Dissecting Characteristics Nonparametrically", RFS 33(5), 2326–2377.** Method: adaptive group LASSO with spline effects. Result: many previously identified predictors add no incremental information, and nonlinearities matter (published abstract). The NBER working-paper abstract (w23227) adds that the method has higher out-of-sample explanatory power than linear panel regressions and "increases Sharpe ratios by 50%". The published abstract states no Sharpe figure.
- **Kozak, Nagel & Santosh (2020), "Shrinking the Cross-Section", JFE 135(2), 271–292.** Method: a Bayesian prior that shrinks SDF coefficients on low-variance principal components (ridge-like), with optional L1 sparsity, tuned by cross-validated out-of-sample R². Result: sparse models built on a few characteristics cannot summarise the cross-section, but a few principal components can. It won first place in the 2020 Fama-DFA Prize (JFE prize page).
- **DeMiguel, Martín-Utrera, Nogales & Uppal (2020), "A Transaction-Cost Perspective on the Multitude of Firm Characteristics", RFS 33(5), 2180–2222.** Result (abstract): costs raise the number of significant characteristics from 6 to 15, because combining characteristics cuts costs when rebalancing trades cancel.
- **Chen, Pelger & Zhu (2024), "Deep Learning in Asset Pricing", Management Science 70(2), 714–750.** Sample: US stocks 1967–2016, 46 characteristics and 178 macro series. Result: annual out-of-sample SDF Sharpe of 2.6, against 1.7 for the linear special case, 1.5 for a deep forecasting network and 0.8 for FF5. On large caps (arXiv v6), "GAN still achieves an annual out-of-sample Sharpe ratio of 1.4 using only the 1,500 largest stocks. In contrast, the linear models collapse." In the 550 largest, its Sharpe "falls to 0.9, but is still larger than for the other models". These are long-short SDF Sharpe ratios, gross of costs.
- **Leippold, Wang & Zhou (2022), "Machine learning in the Chinese stock market", JFE 145(2), 64–82.** Sample: Chinese A-shares, test period 2012–2020. Result: liquidity is the top predictor, and full-sample monthly R² reaches 2.71% (GBRT) and 2.58% (NN5). For the largest 70% of stocks, every model's R² falls below 1% and GBRT's turns negative (−0.38%). The abstract says out-of-sample performance stays economically significant after costs. Relevance to US large caps: low, but it repeats the pattern that ML gains are concentrated in smaller stocks.
- **Kelly, Malamud & Zhou (2024), "The Virtue of Complexity in Return Prediction", JF 79(1), 459–503.** It claims heavily over-parameterised models improve market-timing Sharpe ratios. Contested by **Nagel (2025), "Seemingly Virtuous Complexity in Return Prediction", NBER WP 34104**. Nagel shows that with training windows as short as 12 months, the forecast reduces to a volatility-timed momentum strategy rather than learned predictability. Reply: **Kelly & Malamud (2025), "Understanding the Virtue of Complexity", Swiss Finance Institute RP 25-96 / SSRN 5346842**. Relevance: low, since this is time-series timing, not stock selection.
- **Chen & Zimmermann (2022), "Open Source Cross-Sectional Asset Pricing", Critical Finance Review 11(2), 207–264**: the open anomaly dataset, useful for long-history priors. **Chen & Zimmermann (2023), "Publication Bias in Asset Pricing Research"**, *Oxford Research Encyclopedia of Economics and Finance* (arXiv 2209.13623). Across three meta-studies, publication-bias shrinkage is only 10–15% of in-sample mean returns, with a false discovery rate below 10%. Returns are 30–50% weaker in alternative portfolio tests. From the full text: returns "decline by about 25% three years post-sample, and drop by 40% five years post-sample". They attribute the remaining decay to "changes in expected returns", such as mispricing traded away after publication, rather than to publication bias.

## 2. How much does ML beat linear composites in large caps, net of costs?

In large and mid caps, long-only and net of costs, most evidence puts ML's gain over a sensible linear composite as small, unstable and often statistically indistinguishable from zero. Two papers dissent, Chen-Pelger-Zhu and Azevedo et al., and neither tests your setting directly.

- **Gu, Kelly & Xiu (2020)**: the most favourable to ML. Large-cap R² roughly doubles, from 0.31% for OLS-3 to 0.52–0.70% for trees and neural nets. That is a prediction metric, gross of costs, from a model trained on all stocks.
- **Avramov, Cheng & Metzker (2023), "Machine Learning vs. Economic Restrictions: Evidence from Stock Return Predictability", Management Science 69(5), 2587–2619.** Sample: US stocks, tested 1987–2017, replicating GKX (NN), Chen-Pelger-Zhu, IPCA and conditional-autoencoder signals. Abstract: profitability comes from hard-to-arbitrage stocks and high limits-to-arbitrage periods. Excluding microcaps, distressed stocks or high-volatility episodes considerably attenuates it, and reasonable trading costs make it worse.

| GKX NN signal, value-weighted long-short decile (Table 1) | FF6 alpha (%/month) | t-stat |
| --- | --- | --- |
| Full sample | 0.916 | 4.08 |
| Excluding microcaps (below NYSE 20th percentile) | 0.312 (insignificant) | 1.51 |
| Rated firms only | 0.433 | 2.05 |
| Excluding distressed firms | 0.204 (insignificant) | 0.92 |
| Long leg only, full sample | 0.770 | 5.01 |
| Long leg only, excluding microcaps | 0.234 | 2.02 |

All figures are from the authors' PDF. For the GKX (CPZ, CA) signals, the FF6 alpha is 66% (71%, 48%) lower without microcaps. It is 53% (77%, 75%) lower without non-rated firms, and 78% (69%, 94%) lower without distressed firms. "None of the deep learning methods generates significant value-weighted FF6-adjusted returns at the 5% level after excluding distressed firms."

The GKX signal's break-even cost is 0.94% in the full sample and 0.36% without microcaps. The paper estimates average costs, using the Brandt et al. (2009) model, at 0.67% for the full sample and 0.64% without microcaps. It concludes that reasonable costs "would make it difficult for most machine learning signals to leave alpha on the table". Across all stocks, the alpha is an insignificant 0.22% in low-VIX periods and 1.66% in high-VIX periods. Retraining on non-microcaps only gives a modest improvement, to an FF6 alpha of 0.486% (t = 2.96).

Applying the same restrictions to traditional methods gives "a similar proportional magnitude of performance deterioration". Notably, the linear IPCA signal barely changes without microcaps, from 0.624 to 0.613 (Table 4).

- **Blitz, Hanauer, Hoogteijling & Howard (2023), "The Term Structure of Machine Learning Alpha", Journal of Financial Data Science 5(4), DOI 10.3905/jfds.2023.1.135.** Abstract: one-month models show impressive full-sample gross alphas, but net of costs their performance after 2004 is close to zero. Training on longer horizons and using efficient portfolio rules restores significant positive net returns. The authors' Robeco summary adds that this uses value-weighted top-minus-bottom deciles and horizons of 3, 6 and 12 months over 2004–2021. The sample details (stocks above the NYSE 20th percentile, 206 characteristics) and the 1.6%-a-year gain from a 3-month horizon are **\[secondary\]**; see the final section. Relevance: very high. This is the published setting closest to yours.
- **Azevedo, Hoegner & Velikov, "The Expected Returns on Machine-Learning Strategies", SSRN 4702406 (working paper; AEA 2025 version).** Method: nine ML models on up to 320 anomalies from the Chen-Zimmermann data, value-weighted long-short deciles. Result: transaction costs, post-publication decay and the post-decimalisation period together cut performance by about 57%. An LSTM strategy keeps an expected gross (net) Sharpe of 0.94 (0.84). Costs lower the Sharpe ratio by about 15% on average. After costs, from 2005 on, "most machine learning strategies yield Sharpe ratios that fail to surpass the market Sharpe ratio". Only the LSTMs stand out.
- **Chen & Welch (2026), "What Useful Alphas?", arXiv 2607.06502 (preprint, targeted at the FAJ).** Sample: about 200 published long-short anomaly portfolios from Chen & Zimmermann (2022). Result: the median earned 48 bp/month across all stocks through 2005. It earned 19 bp after 2005, 26 bp in non-micro stocks (the top 3,000 within the top 90% of market cap), and 7 bp after 2005 in non-micro stocks. The authors conclude that even modest allowances for luck or costs erase the 7 bp. Unrefereed.

**Where studies disagree.** GKX read their large-cap R² as proof that ML is not just exploiting illiquidity. Avramov et al., using the same model, show that the tradable non-microcap alpha is insignificant and below break-even cost. Both can hold: a model can rank large caps somewhat better in R² terms while the cost-adjusted spread is too small to matter. Chen-Pelger-Zhu find the gap between their GAN and linear SDFs widens in large caps. Azevedo et al. are more optimistic net of costs. All of these are long-short, broad-universe tests.

## 3. Shrinkage and regularisation

In large caps, choosing a few strong signals in advance beat letting regularisation choose among hundreds (GKX Table 1). Shrinking weights toward equal weights or toward literature priors is the safest form of regularisation for short histories.

- **Penalised linear and dimension reduction.** With 920 predictors, GKX's OLS collapses: R² of −3.46% for all stocks and −11.28% in the top 1,000. Elastic net (0.11%), PCR (0.26%) and PLS (0.27%) recover positive R² across all stocks. In the top 1,000 they trail a 3-variable OLS: PLS −0.14, PCR 0.06, ENet 0.25, against 0.31.
- **Economically motivated shrinkage (Kozak, Nagel & Santosh 2020).** Shrinking low-variance principal components is ridge with a theory-based penalty. It argues against sparse "pick five factors" models and for a dense, heavily shrunk combination.
- **Shrinking IC weights toward equal weights.** No paper I verified tests this exact rule in large caps; it follows from DeMiguel et al. (2009) and the forecast-combination evidence. A practical form:

```latex
w_k = \lambda \cdot \frac{1}{K} + (1-\lambda)\,\hat{w}_k^{\text{IC}}, \qquad S_i = \sum_{k=1}^{K} w_k\, z_{ik}
```

Plain-text LaTeX: `w_k = \lambda \cdot \frac{1}{K} + (1-\lambda)\,\hat{w}_k^{\text{IC}}, \qquad S_i = \sum_{k=1}^{K} w_k\, z_{ik}`

With 5–15 years, λ of about 0.7–0.9 is a reasonable start. That range is a judgement, not a published estimate. Choose λ by walk-forward validation, not in-sample fit.

- **Bayesian shrinkage with literature priors.** Jensen, Kelly & Pedersen (2023), "Is There a Replication Crisis in Finance?", JF 78(5), 2465–2518. A hierarchical Bayesian model gives an 82.4% replication rate (posterior SE 2.8%) and a posterior false discovery rate of 0.1%. Factors cluster into 13 themes and work out of sample in a 93-country dataset. The authors note that "postpublication results (as also studied by McLean and Pontiff (2016)) have tended to confirm the Bayesian's beliefs". Practical use: set each signal's prior premium from long academic histories (Chen-Zimmermann or JKP data). Discount it for decay: McLean & Pontiff find 58% lower returns after publication; Chen & Zimmermann (2023) find returns 30–50% weaker in alternative portfolio tests. Pool within themes, and let your 5–15 years move the prior only modestly.
- **Forecast combination of single-signal predictions** (Rapach et al. 2010; Han, He, Rapach & Zhou 2024) is another route to shrinkage. Average the forecasts from many one-signal regressions instead of fitting one multivariate regression.

## 4. Avoiding overfitting

Count every variant you try, deflate the winning Sharpe ratio for that count, and keep each test fold free of overlap with its training data.

- **Multiple testing.** Harvey, Liu & Zhu (2016), "…and the Cross-Section of Expected Returns", RFS 29(1), 5–68: after allowing for how many factors have been tried, a new factor needs t > 3.0. Hou, Xue & Zhang (2020), "Replicating Anomalies", RFS 33(5), 2019–2133, published abstract: with NYSE breakpoints and value-weighted returns, 286 of 447 anomalies (64%) are insignificant at 5%. That includes 95 of 102 liquidity variables (93%), and the share rises to 380 (85%) at t = 3. Relevance: very high. The trading-friction signals that dominate ML variable importance mostly fail in value-weighted tests that mitigate microcaps.
- **Post-publication decay.** McLean & Pontiff (2016), "Does Academic Research Destroy Stock Return Predictability?", JF 71(1), 5–32. Across 97 predictors, returns are 26% lower out of sample and 58% lower after publication, implying 32% from publication-informed trading.
- **Backtest-overfitting statistics.** Bailey & López de Prado (2014), "The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting and Non-Normality", JPM 40(5), 94–107. The DSR corrects for the number of trials and non-normal returns. Bailey, Borwein, López de Prado & Zhu (2017), "The Probability of Backtest Overfitting", Journal of Computational Finance 20(4), 39–69 (April 2017; online September 2016). It estimates PBO by combinatorially symmetric cross-validation (CSCV). The probabilistic Sharpe ratio behind the DSR:

```latex
\widehat{\mathrm{PSR}}(SR^*) = \Phi\!\left(\frac{(\widehat{SR}-SR^*)\sqrt{T-1}}{\sqrt{1-\hat{\gamma}_3\,\widehat{SR}+\frac{\hat{\gamma}_4-1}{4}\,\widehat{SR}^2}}\right)
```

Plain-text LaTeX: `\widehat{\mathrm{PSR}}(SR^*) = \Phi\!\left(\frac{(\widehat{SR}-SR^*)\sqrt{T-1}}{\sqrt{1-\hat{\gamma}_3\,\widehat{SR}+\frac{\hat{\gamma}_4-1}{4}\,\widehat{SR}^2}}\right)`

The DSR sets SR\* to the expected maximum Sharpe ratio across the N variants you tried, so log every variant. This is the standard PSR form; I did not recheck it symbol by symbol against the PDF.

- **Purged, embargoed and combinatorial purged CV.** López de Prado, *Advances in Financial Machine Learning* (Wiley, 2018). Chapter 7 covers purged k-fold CV with an embargo; chapter 12 covers combinatorial purged CV for backtests. With one-month targets, label overlap is small. It matters if you train on 3–12-month targets, as Blitz et al. recommend, or use annual accounting data with reporting lags. GKX write: "we do not use cross-validation in order to maintain the temporal ordering of the data". They use a rolling 12-year validation window, refit yearly.
- **Point-in-time discipline.** GKX delay monthly characteristics by at most 1 month, quarterly by at least 4 months and annual by at least 6 months. Adopt at least this conservatism, plus point-in-time index membership to avoid survivorship bias.

## 5. Keeping the model explainable

A linear composite explains itself exactly. SHAP only approximates that for non-linear models, and it will just as readily "explain" a model that is leaking the target.

- **Linear composites.** A stock's score is Σ wₖ zᵢₖ. Each signal's contribution is exact and additive.
- **SHAP.** Lundberg & Lee (2017), "A Unified Approach to Interpreting Model Predictions", NeurIPS (arXiv 1705.07874), define SHAP values as Shapley-value-based additive feature attributions. TreeSHAP makes them fast for boosted trees. Finance applications, mostly unrefereed:
  - Hiraki & Shino (2025), "Explaining Cross-Sectional Stock Returns Using SHAP and Other Machine Learning Interpretation", Bank of Japan IMES Finance Workshop slides, 28 Nov 2025. They compare SHAP with alternative additive attribution methods on cross-sectional returns.
  - Han, Xiao, Zhang & Zheng (2026), arXiv 2606.12843: XGBoost with TreeSHAP on 3,632 Chinese A-shares, 2009–2019. Behavioural signals (turnover, momentum) take 58.2% of attribution against 10.7% for valuation ratios. Preprint.
  - Yuan, Leng & Zhang (2026), "When SHAP explains a leaked target", *Scientific Reports*. In daily S&P 500 index-direction prediction, forward-filled rows in a public data file created label leakage. The SHAP pipeline faithfully explained that leakage rather than any market mechanism. Correlated features also left SHAP credits unidentified: the individual credits summed to 2.64× the cluster's joint contribution. Lesson: attribution is not validation, and correlated signals make per-signal SHAP credit unreliable.
- **Variable importance in asset pricing.** GKX measure importance by R² reduction and by sums of squared partial derivatives. They find the models "generally in close agreement" that price trends, liquidity and volatility dominate. Those signal groups are among the weakest in value-weighted, microcap-mitigated tests (Hou-Xue-Zhang; Avramov et al.).
- **Monotone constraints.** XGBoost and LightGBM can force, for example, predicted return to be non-decreasing in a value score. I found no refereed finance paper testing monotone-constrained boosting for US stock selection. Treat it as an engineering control that rules out implausible wiggles, not as an evidence-backed performance gain.

## 6. From score to calibrated expected return

Scale the standardised score by a shrunk IC and each stock's residual volatility. Then check calibration each month with a predictive-slope regression and rescale by the average slope.

- **Grinold's rule.** Grinold (1994), "Alpha is Volatility Times IC Times Score", JPM 20(4), 9–16; also Grinold & Kahn, *Active Portfolio Management*, 2nd ed. (McGraw-Hill, 2000).

```latex
\alpha_i = \mathrm{IC} \times \sigma_i \times z_i
```

Plain-text LaTeX: `\alpha_i = \mathrm{IC} \times \sigma_i \times z_i`

Here zᵢ is the cross-sectionally standardised composite score, σᵢ the stock's residual volatility, and IC the shrunk expected information coefficient.

- **Fundamental Law of Active Management.** Grinold (1989), "The Fundamental Law of Active Management", JPM 15(3), 30–37. Extended with the transfer coefficient by Clarke, de Silva & Thorley (2002), "Portfolio Constraints and the Fundamental Law of Active Management", FAJ 58(5), 48–66.

```latex
\mathrm{IR} \approx \mathrm{TC} \times \mathrm{IC} \times \sqrt{\mathrm{BR}}
```

Plain-text LaTeX: `\mathrm{IR} \approx \mathrm{TC} \times \mathrm{IC} \times \sqrt{\mathrm{BR}}`

Clarke et al. write that constraints in practice produce transfer coefficients of 0.3 to 0.8 (now confirmed from the published abstract, not only a secondary copy). Raising tracking error in a long-only portfolio typically lowers the TC. In their 500-stock long-only case at 5% active risk, the TC is 0.58: 42% of the unconstrained value added is lost. So a given composite IC delivers a smaller IR long-only than in long-short academic tests. That is a second structural reason academic ML gains overstate what you can capture.

- **Calibration check (Lewellen-style).** Each month, regress realised returns on forecasts:

```latex
r_{i,t+1} = a_t + b_t\,\hat{\mu}_{i,t} + e_{i,t+1}
```

Plain-text LaTeX: `r_{i,t+1} = a_t + b_t\,\hat{\mu}_{i,t} + e_{i,t+1}`

The time-series average of bₜ should be near 1. Lewellen's 0.74 means raw FM forecasts should be scaled down by about a quarter. Han, He, Rapach & Zhou (2024) give cross-sectional performance measures for such forecasts, including a value-weighted out-of-sample R². Use the average slope as a direct multiplier on your expected returns.

- **Rank-to-return mapping and isotonic regression.** One common approach: rank the score, map ranks to normal scores, then fit a monotone (isotonic) map from score buckets to later average excess returns. I found no refereed finance paper that benchmarks isotonic calibration for stock-return forecasts, so treat it as practice, not evidence. Reliability checks: decile plots of predicted against realised average return, bₜ stability, and out-of-sample R² measured against a zero forecast. GKX note that benchmarking against historical means raises R² by about three percentage points.

## What works when history is short (5–15 years)

Borrow what you can from long academic histories, estimate as little as possible, and use your own sample to validate rather than to select.

1. **Don't estimate what you can borrow.** Take signals and their signs from the literature, which has long histories across many markets (JKP covers 93 countries), not from your own sample.
2. **Group signals into themes and equal-weight across themes.** JKP's 13 themes are a good template. Equal-weight within themes too. This keeps the effective parameters to a handful.
3. **Shrink any estimated weights hard** toward equal weights or toward priors (λ ≈ 0.7–0.9 to start; a judgement). An illustration, not a published estimate: suppose a signal's monthly IC has a time-series SD of 0.10. Over 120 months its mean IC then has a standard error of about 0.10/√120 ≈ 0.009. That is similar to the typical gap in mean IC between signals, so ranking signals by sample IC is close to noise.
4. **Pool the cross-section.** Fit one model across S&P 500 and 400 stocks rather than separate models by sector or size. Where possible, train on a broader liquid universe over a longer history, such as stocks above the NYSE 20th percentile, then apply the model to your universe.
5. **Use longer target horizons and control turnover** (Blitz et al. 2023). Targets of 3–12 months and buy/sell bands keep net alpha that one-month targets lose.
6. **Discount literature premiums for decay.** McLean & Pontiff measure 58% after publication; Chen & Zimmermann find 30–50% weaker returns in alternative portfolio tests; Chen & Welch find 7 bp/month for the median anomaly in non-micro stocks after 2005. A discount of 50% or more is defensible.
7. **Report deflated Sharpe ratios and PBO** across every variant you tried. Keep a final untouched holdout, such as the last 2–3 years.

## Recommendations

1. **Build the baseline first.** Use cross-sectionally winsorised z-scores of about 10–20 well-replicated signals (value, profitability/quality, investment, momentum, earnings revisions, low risk), optionally sector-neutral. Group them into themes and equal-weight across themes. Everything else is measured against this benchmark.
2. **Allow at most a shrunk tilt.** Use Bayesian or ridge weights with literature priors, shrunk at least 70% toward the baseline. Accept the tilt only if it improves the walk-forward, net-of-cost, long-only information ratio and passes a deflated-Sharpe test.
3. **Calibrate.** Use α = IC × σ × z, with IC shrunk (prior from long histories, discounted for decay). Then rescale by the realised Lewellen slope.
4. **If you test ML, test it fairly.** Use shallow gradient boosting (depth 3–4 at most), monotone constraints on signals with known signs, and 3–12-month targets. Train on a broad liquid universe, and evaluate long-only in S&P 500/400 net of realistic costs, with SHAP for explanations. Adopt it only if it beats the shrunk linear composite net of costs over several walk-forward folds. Most of the literature gives no strong reason to expect it will. Chen-Pelger-Zhu are the main counter-example, in a long-short SDF setting.
5. **Integrate or sleeve: test both** **\[revised\]**. DeMiguel et al. (2020) favour one integrated composite because trades net out. Ghayur et al. (2018) find that blending separate factor portfolios gives higher information ratios at low-to-moderate tracking error in long-only Russell 1000 tests. Signal blending wins only at high tracking error. Pick by your target tracking error, and use turnover penalties or buffers either way.

## Ranked methods table

Ranked by suitability for S&P 500/400, long-only, monthly rebalancing, 5–15 years of history and explainability. The gains are judgements drawn from the evidence above, not measured figures for your universe.

| Rank | Method | Strength of evidence | Gain over equal-weighted composite | Overfitting risk | Explainability |
| --- | --- | --- | --- | --- | --- |
| 1 | Theme-grouped equal-weighted z-score composite of literature-backed signals | Strong (1/N and forecast-combination literature; trading diversification) | Baseline (0) | Low | Very high |
| 2 | EW composite with Bayesian/IC weights shrunk heavily toward EW, priors from long academic histories (JKP, Chen-Zimmermann) | Mixed (strong theory; little direct large-cap long-only test) | Small; likely 0 to modestly positive | Low–moderate | Very high |
| 3 | Pooled ridge/PCA-shrunk linear regression (KNS-style), or averaged single-signal FM forecasts (Rapach et al.; Han et al.) | Mixed (works in broad samples; PCR/PLS weak in GKX top 1,000) | Uncertain; possibly small | Moderate | High |
| 4 | Rolling Fama-MacBeth / cross-sectional OLS on a few characteristics (Lewellen 2015) | Strong for prediction in broad samples; needs slope shrinkage (0.74) | Unclear vs EW in large caps | Moderate | High |
| 5 | Shallow gradient boosting with monotone constraints, longer-horizon targets, SHAP | Mixed (GKX large-cap R² gains; Blitz et al. net gains only with longer horizons) | Small and unstable net of costs in large caps | High | Medium |
| 6 | Neural networks / deep-learning SDFs (GKX NN, Chen-Pelger-Zhu) | Mixed to weak for this setting **\[revised\]**: Avramov et al. find insignificant non-microcap alpha and break-even below cost; Chen-Pelger-Zhu find the GAN still beats linear models in the 550 largest stocks (Sharpe 0.9, gross, long-short) | Likely ≈0 net of costs long-only; not tested in your setting | Very high | Low |
| 7 | Unshrunk IC/Sharpe/mean-variance or factor-timing weights | None to negative (DeMiguel et al. 2009) | Likely negative out of sample | Very high | Medium |
| 8 | Very high-complexity "virtue of complexity" models (KMZ 2024) | Weak / contested (Nagel 2025; reply Kelly & Malamud 2025); time-series only | Not shown for cross-sectional large-cap selection | Very high | Very low |

## References and verification ledger

All 42 references exist: 42 verified, 0 not found, 0 mismatched. "Claims" means how well the figures this review takes from each reference are supported; detail is inline above.

| Reference | Real | Claims | Record |
| --- | --- | --- | --- |
| Avramov, Cheng & Metzker (2023) MS 69(5) 2587–2619 | verified | supported (authors' PDF); VIX split narrowed to full universe | [doi](https://doi.org/10.1287/mnsc.2022.4449) · [pdf](https://si-cheng.net/wp-content/uploads/2023/05/2023-ms-avramov_cheng_metzker-machine-learning-vs.-economic-restrictions.pdf) |
| Azevedo, Hoegner & Velikov, SSRN 4702406 (WP) | verified | supported (AEA 2025 full text) | [doi](https://doi.org/10.2139/ssrn.4702406) · [AEA](https://www.aeaweb.org/conference/2025/program/paper/TihddefB) |
| Bailey & López de Prado (2014) JPM 40(5) 94–107 | verified | supported | [doi](https://doi.org/10.3905/jpm.2014.40.5.094) |
| Bailey, Borwein, López de Prado & Zhu (2017) J. Computational Finance 20(4) 39–69 | verified | supported | [journal](https://www.risk.net/journal-of-computational-finance/2471206/the-probability-of-backtest-overfitting) |
| Blitz, Hanauer, Hoogteijling & Howard (2023) JFDS 5(4) | verified | abstract supported; sample details secondary (final section) | [doi](https://doi.org/10.3905/jfds.2023.1.135) |
| Brandt, Santa-Clara & Valkanov (2009) RFS 22(9) 3411–3447 | verified | cost model used by Avramov et al. (confirmed in their PDF) | [doi](https://doi.org/10.1093/rfs/hhp003) |
| Chen & Welch (2026) "What Useful Alphas?" arXiv 2607.06502 | verified (preprint) | supported | [arXiv](https://arxiv.org/abs/2607.06502) |
| Chen & Zimmermann (2022) CFR 11(2) 207–264 | verified | dataset reference only | [doi](https://doi.org/10.1561/104.00000112) |
| Chen & Zimmermann (2023) Publication Bias…, Oxford Res. Encyclopedia | verified | supported (arXiv full text) | [doi](https://doi.org/10.1093/acrefore/9780190625979.013.888) · [arXiv](https://arxiv.org/pdf/2209.13623.pdf) |
| Chen, Pelger & Zhu (2024) MS 70(2) 714–750 | verified | supported (arXiv v6) | [doi](https://doi.org/10.1287/mnsc.2023.4695) · [arXiv](https://arxiv.org/html/1904.00745v6) |
| Clarke, de Silva & Thorley (2002) FAJ 58(5) 48–66 | verified | supported | [journal](https://www.tandfonline.com/doi/abs/10.2469/faj.v58.n5.2468) |
| DeMiguel, Garlappi & Uppal (2009) RFS 22(5) 1915–1953 | verified | supported | [doi](https://doi.org/10.1093/rfs/hhm075) |
| DeMiguel, Martín-Utrera, Nogales & Uppal (2020) RFS 33(5) 2180–2222 | verified | supported | [doi](https://doi.org/10.1093/rfs/hhz085) |
| Denk & Löffler (2022) EFMA WP | verified | supported | [pdf](https://www.efmaefm.org/0EFMAMEETINGS/EFMA%20ANNUAL%20MEETINGS/2022-Rome/papers/EFMA%202022_stage-3032_question-Full%20Paper_id-465.pdf) |
| Freyberger, Neuhierl & Weber (2020) RFS 33(5) 2326–2377 | verified | narrowed to abstracts; WP figures in final section | [doi](https://doi.org/10.1093/rfs/hhz123) · [NBER](https://www.nber.org/papers/w23227) |
| Ghayur, Heaney & Platt (2018) FAJ 74(3) 70–85 | verified | supported (abstract; Table 3 via FAJ In Practice page) | [journal](https://www.tandfonline.com/doi/full/10.2469/faj.v74.n3.5) · [FAJ](https://rpc.cfainstitute.org/research/financial-analysts-journal/2018/ip-v3-n1-11-comparing-portfolio-blending) |
| Green, Hand & Zhang (2017) RFS 30(12) 4389–4436 | verified | supported (abstract) | [doi](https://doi.org/10.1093/rfs/hhx019) |
| Grinold (1989) JPM 15(3) 30–37 | verified | supported | [doi](https://doi.org/10.3905/jpm.1989.409211) |
| Grinold (1994) JPM 20(4) 9–16 | verified | supported | [doi](https://doi.org/10.3905/jpm.1994.409482) |
| Grinold & Kahn (2000) Active Portfolio Management, 2nd ed., McGraw-Hill | verified (library record) | supported | [record](https://library.strathmore.edu/Record/159585) |
| Gu, Kelly & Xiu (2020) RFS 33(5) 2223–2273 | verified | supported (NBER w25398 rev1) | [doi](https://doi.org/10.1093/rfs/hhaa009) · [NBER](https://www.nber.org/system/files/working_papers/w25398/revisions/w25398.rev1.pdf) |
| Han, He, Rapach & Zhou (2024) RoF 28(6) 1807–1831 | verified | supported (abstract; appendix); dispersion claim removed | [doi](https://doi.org/10.1093/rof/rfae027) · [appendix](https://guofuzhou.github.io/FM_Appendix.pdf) |
| Han, Xiao, Zhang & Zheng (2026) arXiv 2606.12843 | verified (preprint) | supported | [arXiv](https://arxiv.org/abs/2606.12843) |
| Harvey, Liu & Zhu (2016) RFS 29(1) 5–68 | verified | supported | [doi](https://doi.org/10.1093/rfs/hhv059) |
| Haugen & Baker (1996) JFE 41(3) 401–439 | verified | characteristic count removed (final section) | [doi](<https://doi.org/10.1016/0304-405x(95)00868-f>) |
| Hiraki & Shino (2025) BoJ IMES workshop slides | verified | supported | [pdf](https://www.imes.boj.or.jp/jp/conference/finance/2025_slides/fws2025-2.pdf) |
| Hou, Xue & Zhang (2020) RFS 33(5) 2019–2133 | verified | supported (published abstract) | [doi](https://doi.org/10.1093/rfs/hhy131) |
| Jensen, Kelly & Pedersen (2023) JF 78(5) 2465–2518 | verified | supported (publisher's version) | [doi](https://doi.org/10.1111/jofi.13249) |
| Kelly & Malamud (2025) Understanding the Virtue of Complexity, SFI RP 25-96 | verified | supported | [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5346842) |
| Kelly, Malamud & Zhou (2024) JF 79(1) 459–503 | verified | supported | [doi](https://doi.org/10.1111/jofi.13298) |
| Kozak, Nagel & Santosh (2020) JFE 135(2) 271–292 | verified | supported; prize verified | [doi](https://doi.org/10.1016/j.jfineco.2019.06.008) · [prize](https://www.jfinec.com/fama-dfa-prize) |
| Leippold, Wang & Zhou (2022) JFE 145(2) 64–82 | verified | supported (paper Table 1) | [doi](https://doi.org/10.1016/j.jfineco.2021.08.017) |
| Lewellen (2015) CFR 4(1) 1–44 | verified | supported (published PDF) | [doi](https://doi.org/10.1561/104.00000024) |
| López de Prado (2018) Advances in Financial ML, Wiley | verified | supported (table of contents) | [Wiley](https://www.wiley.com/en-us/Advances+in+Financial+Machine+Learning-p-9781119482086) |
| Lundberg & Lee (2017) NeurIPS | verified | supported | [arXiv](https://arxiv.org/abs/1705.07874) |
| McLean & Pontiff (2016) JF 71(1) 5–32 | verified | supported | [doi](https://doi.org/10.1111/jofi.12365) |
| Nagel (2025) NBER WP 34104 | verified | supported | [doi](https://doi.org/10.3386/w34104) |
| Neely, Rapach, Tu & Zhou (2014) MS 60(7) 1772–1791 | verified | no longer cited for figures (final section) | [doi](https://doi.org/10.1287/mnsc.2013.1838) |
| Rapach, Strauss & Zhou (2010) RFS 23(2) 821–862 | verified | narrowed to abstract; figures in final section | [doi](https://doi.org/10.1093/rfs/hhp063) |
| Smith & Wallis (2009) OBES 71(3) 331–355 | verified | supported (abstract) | [doi](https://doi.org/10.1111/j.1468-0084.2008.00541.x) |
| Timmermann (2006) Handbook of Economic Forecasting vol. 1, 135–196 | verified | background only; quote moved to final section | [doi](<https://doi.org/10.1016/s1574-0706(05)01004-9>) |
| Yuan, Leng & Zhang (2026) Scientific Reports | verified | supported | [article](https://www.nature.com/articles/s41598-026-72509-8) |

Secondary sources still relied on: [CXO Advisory on Blitz et al.](https://www.cxoadvisory.com/investing-expertise/best-stock-return-horizon-for-machine-learning-models/) (sample details only). The authors' [Robeco summary](https://www.robeco.com/en-us/insights/2023/07/the-term-structure-of-machine-learning-alpha) was also opened.

## Unverified: do not rely on without checking

None of these items carries a conclusion in the report. Each was narrowed or replaced above with a verified source.

- **Timmermann (2006), the quoted conclusion that combinations "produce better forecasts on average than methods based on the ex ante best individual forecasting model".** Tried: the DOI and Elsevier's page (blank or paywalled). Replaced by Smith & Wallis's (2009) abstract.
- **Rapach, Strauss & Zhou (2010), quarterly out-of-sample R² of 3.58% and utility gain of 2.34% for 1965:1–2005:4.** Tried: the RFS abstract (no figures), the core.ac.uk PDF (unreachable), Rapach's publications page (links to the journal only), and Neely et al.'s ResearchGate copy (blocked). It was seen earlier only in a search excerpt of Neely, Rapach, Tu & Zhou (2014), footnote 14. Replaced by the RFS abstract.
- **Freyberger, Neuhierl & Weber, out-of-sample Sharpe 2.83 vs 0.75, "70% higher", and in-sample 2.37 (or 1.81) for large stocks.** Tried: the published RFS abstract (no Sharpe figures) and the NBER page (says only "increases Sharpe ratios by 50%"). Narrowed to the NBER abstract.
- **Han, He, Rapach & Zhou (2024), that smoothed WLS forecasts overstate dispersion (overfit).** Tried: the OUP article and PDF (paywalled), the SSRN abstract and the authors' Internet Appendix. None says this. Removed.
- **Haugen & Baker (1996), "40 characteristics".** Tried: the DOI record (no abstract shown). It was seen only as quoted by Han et al. Count removed.
- **Avramov, Cheng & Metzker, non-microcap FF6 alpha of −0.05% at low VIX and 0.747% at high VIX.** Tried: the authors' PDF, which gives the VIX split only for all stocks (0.22% and 1.66%). Replaced by the full-universe figures.
- **Lewellen (2015), a ResearchGate version with an SD of 0.90% and a slope of 0.77 (t = 10.17).** Tried: the published CFR PDF. 0.77 appears only in Table 3 with t = 8.63, and t = 10.17 does not appear. Removed; the abstract's 0.87% and 0.74 are used.
- **Blitz et al. (2023), sample details: stocks above the NYSE 20th percentile, 206 characteristics, and a 3-month horizon beating 1-month by about 1.6% a year net of costs.** Tried: the SSRN abstract and the JFDS DOI page (neither states them), the pm-research page (redirect failed) and the SSRN PDF (timed out). Confirmed only by CXO Advisory \[secondary\]. The report's conclusion rests on the verified abstract.
