# Backtest Pitfalls for a Short-History, Long-Only S&P 500/400 Scoring Model

Final citation-checked version, 2 December 2026.

**How to read this file.** Every sourced claim in the main text was checked against a page I opened on 2 December 2026. The reference table says which page, and whether it was the publisher, an author or institutional copy, SSRN/NBER/arXiv, or an index record. Anything I could not confirm from an opened page has been moved to the final section, "Unverified: do not rely on without checking". Figures labelled "own calculation" were rerun in code. Statements labelled "rule of thumb" or "this report's judgment" are not sourced.

---

## Summary

With 5 to 15 years of monthly data, your own backtest cannot prove a predictor is real. The standard error of an annualized Sharpe or information ratio is about 0.45 at 5 years and still about 0.26 at 15 years (own calculation from Lo 2002). The highest-value work is preventing bias and borrowing strength from long-sample evidence, not adding tests the sample cannot support.

- **Data-construction biases are the cheapest to fix and can create a result on their own.** Omitted delisting returns average about −30% on NYSE/AMEX (Shumway 1997). A corrected return of −55% removes the bias on Nasdaq, where the size effect then disappears (Shumway and Warther 1999). Compustat's common files are re-standardized over time, which builds look-ahead into them (Lyle, Siano and Yohn 2024).
- **Selection and decay biases are the largest in expectation.** Published anomaly returns are 26% lower out of sample and 58% lower after publication (McLean and Pontiff 2016). Multiple-testing hurdles rise to a t-statistic of about 3.0 (Harvey, Liu and Zhu 2016) or 3.4 to 3.8 (Chordia, Goyal and Saretto 2020). After trading costs and decay, the average anomaly nets about 4 bps a month (Chen and Velikov 2023).
- **The literature disagrees on how many anomalies are real.** Hou, Xue and Zhang (2020) find 65% fail at |t| ≥ 1.96. Chen and Zimmermann (2022) find 98% of clearly significant predictors reproduce. Jensen, Kelly and Pedersen (2023) estimate a Bayesian replication rate of 82.4% with a posterior standard error of 2.8%. All sides find effects are smaller in large caps and after costs.
- **Priorities for your setup:** (1) point-in-time S&P 500/400 constituents and filing-date-lagged, as-first-reported fundamentals; (2) a written log of every variant tried, with the Deflated Sharpe Ratio or a Harvey-Liu haircut on the final pick; (3) a cost model with turnover controls; (4) priors from replicated factor families, shrunk for decay and for the long-only, large-cap translation.
- **Secondary for a simple explainable score:** purged or combinatorial cross-validation and PBO. Never use overlapping 12-month labels without a correction for overlap: 60 months of overlapping annual returns give about five independent observations.

## Key findings

1. **Statistical power is the binding constraint.** Under Lo's (2002) i.i.d. standard error, an annualized information ratio must be about 0.91 to reach t = 2 over 5 years, 0.64 over 10 years and 0.52 over 15 years. To reach t = 3 it must be about 1.39, 0.97 and 0.78 (own calculation). Realistic long-only active IRs are usually lower. Kidd (2011) reports that Grinold and Kahn (2000) put top-quartile active equity managers at 0.50 or higher, and that Goodwin found very few consistently outperforming long-only managers sustain 0.50 over ten years. Kidd adds, as a general consensus in the profession, that 0.20 to 0.30 is superior. A significant short backtest is therefore more likely to reflect bias or selection than skill.
2. **Bias prevention beats bias correction.** Point-in-time data errors are deterministic and often larger than any statistical adjustment. They are fixed once, cheaply, and consume no degrees of freedom.
3. **Count your trials and deflate.** Among N independent zero-skill variants, the best one has an expected annualized Sharpe ratio of about 0.84 for 20 variants over 5 years and 0.48 over 15 years (own calculation). Bailey, Borwein, López de Prado and Zhu (2014) give the same message: with 5 years of data, no more than 45 independent configurations should be tried, because at that point the expected best in-sample Sharpe ratio is already 1 with zero skill.
4. **Use the literature as your prior, but haircut it.** Factor families that replicate across decades and countries are better bets than anything found in-sample. Expect them to be roughly half as strong as published, weaker in large caps, and weaker again on the long side alone.

---

## 1. Look-ahead bias (general)

**What it is.** Using information in the backtest that was not available at the decision date. Examples: same-day closing prices used both to form and to trade a signal, fiscal-period-end dates instead of filing dates, revised macro data, analyst consensus that was later updated, future index membership, or parameters (thresholds, weights, winsorization limits, normalization statistics) estimated over the full sample.

**Typical size.** No single literature-wide number exists, because it depends on which information leaks. Any leak of the target return into the signal is unbounded in principle. The early reference is Banz and Breen (1986), which Fama and French (1995) cite for the survival bias in the way Compustat adds firms. What Banz and Breen themselves found is in the Unverified section; nothing in this report depends on it.

**How to detect.**

- Timestamp audit: for every input, record the knowledge date (when the value became public), not the as-of date (the period it describes). Assert in code that knowledge date < portfolio formation date.
- Lag-sensitivity test: rerun with every input lagged one extra month. A genuine monthly fundamental signal should degrade only modestly; a large collapse indicates leakage.
- Warning signs (rules of thumb): suspiciously high hit rates, Sharpe ratios above about 2 for a monthly fundamental equity signal, or performance concentrated in the first days after formation.
- Check that any standardization (z-scores, ranks, winsorization cut-offs, PCA, model weights) uses only cross-sectional data at date t or data up to t.

**How to fix.** Build an event-time pipeline where each record carries a knowledge timestamp. Form signals at month-end t from data stamped ≤ t. Trade at the next open or with a one-day lag. Estimate all model parameters on expanding or rolling windows only.

## 2. Survivorship bias and delisting returns

**What it is.** Two related problems. Survivorship: testing only firms that exist today excludes failures, which are disproportionately small, distressed, high book-to-market or low-momentum. Delisting returns: even in survivorship-free data such as CRSP, the final return of a stock delisted for performance reasons is often missing, so the portfolio implicitly exits at the last traded price.

**Typical size.**

- Shumway (1997) finds correct delisting returns are missing for most stocks delisted for negative reasons since 1962. Using over-the-counter prices, the omitted returns average about −30%. The bias is tied to firm size; large-stock returns are essentially unaffected.
- Shumway and Warther (1999) find the missing Nasdaq delisting returns are large and negative on average. They estimate that a corrected return of −55% for missing performance-related delisting returns removes the bias, after which there is no evidence of a size effect on Nasdaq.
- Kothari, Shanken and Sloan (1995) conjecture that past book-to-market results using Compustat are affected by a selection bias, and offer indirect evidence. Breen and Korajczyk (1995) describe that evidence as a 1.9% higher average annual return for the Compustat sample than for CRSP firms missing from Compustat, which they call marginally significant.
- The size of this bias for value was disputed. Fama and French (1996) say the direct evidence of Chan, Jegadeesh and Lakonishok (1995) "refutes this claim". Breen and Korajczyk (1995) conclude the postulated selection bias does not seem important for samples restricted to NYSE/AMEX firms.

**Relevance to S&P 500/400.** Bankruptcy delistings are rare among index constituents at selection, and Shumway's bias barely touches large stocks, so this bias is much smaller for you than in all-CRSP studies. It is not zero: firms fall from the S&P 500 to the 400 to the 600 to delisting, and the mid-cap sleeve is closer to that tail. The larger survivorship risk for you is using today's constituent list (Section 3).

**How to detect.** Compare the count of firms in your universe each month with the historical index count (500 and 400). Check whether any firm disappears with a missing final return. Compare your universe's return with the index's published return.

**How to fix.** Use a survivorship-free source: CRSP, or a vendor point-in-time security master with dead tickers. Include CRSP delisting returns. Where one is missing and the delisting is performance-related, impute −30% (NYSE/AMEX) or −55% (Nasdaq), following Shumway (1997) and Shumway and Warther (1999).

Check which CRSP version you use. Schwarz, Walter and Weiss (2026) report that CRSP's new tape changes 9.62% of monthly returns by more than 1 bp, and that 11.43% of monthly long-short returns differ by more than 10 bp on average across sorting specifications. They note the new tape does not set missing delisting returns to −30%, though that accounts for only about 0.1% of the return differences.

## 3. Index-membership look-ahead (specific to an S&P 500/400 universe)

**What it is.** Defining the backtest universe as the current S&P 500 and S&P 400 constituents, or applying a membership date later than the public announcement. Today's members are, by construction, firms that grew or survived into the index. Firms deleted after poor performance vanish, and firms added after strong run-ups enter your history before they were members.

**Typical size.** I found no peer-reviewed estimate for an S&P 500/400 backtest, so no figure is given. The mechanism is the ex-post selection bias that Kothari, Shanken and Sloan (1995) conjecture for Compustat. It interacts directly with momentum, growth and quality signals, which favor the firms that later get added (this report's reasoning).

**How to detect.** Run the same model twice, once on current constituents and once on historical constituents, and compare. The gap is a direct measurement of this bias for your signal.

**How to fix.** Use point-in-time constituent lists with announcement and effective dates. Form the universe at t from membership known at t. Decide explicitly whether to hold names between announcement and effective date, and treat additions and deletions as trading events with their own costs.

## 4. Point-in-time fundamentals: filing dates, restatements and backfill

**What it is.** Three distinct errors. (a) Dating accounting data to the fiscal period end rather than the date the 10-K or 10-Q was filed. (b) Using restated or re-standardized values instead of the as-first-reported numbers investors saw. (c) Backfill: when a database adds a firm it adds several years of history, creating a sample of firms that survived long enough to be added.

**Typical size.**

- Backfill: Fama and French (1995) exclude firms until they have been on Compustat for two years, to reduce the survival bias in how Compustat adds firms. They also note that pre-1962 Compustat data are tilted toward big, successful firms.
- Restatements and re-standardization: Lyle, Siano and Yohn (2024, working paper) show that Compustat's re-standardization "introduces a form of look-ahead bias" and makes replication hard. Of 8.5 million quarterly datapoints, 30% show one numeric value changing to another, with a mean absolute change of about 65% when values change. This is the verified source for the size of the problem; it replaces the vendor study the original report cited.
- Reporting-lag convention: Chen and Zimmermann (2022) use a six-month lag for annual accounting data and a one-quarter lag for quarterly data.

**How to detect.** Compare a sample of your values with the original EDGAR filings. Check whether any fundamental is used before its filing date. Large accelerated filers (public float of $700 million or more) must file the 10-K within 60 days of fiscal year-end and the 10-Q within 40 days of quarter-end (SEC 2005), so a period-end timestamp leaks roughly one to three months. Run the model with as-first-reported versus restated data, and with a six-month lag versus a filing-date lag.

**How to fix.** Use a point-in-time database with filing dates and original values, such as the Compustat Snapshot product Lyle, Siano and Yohn use, or your own EDGAR/XBRL parse. Without point-in-time data, lag annual data at least four to six months and quarterly data at least one quarter, and require two years of history before a firm enters.

A self-built history from XBRL filings is feasible, but the start date depends on the firm. XBRL became mandatory for fiscal periods ending on or after 15 June 2009 only for about 500 large accelerated filers with more than $5 billion of non-affiliate equity. Other large accelerated filers followed from 15 June 2010 and all remaining filers from 15 June 2011 (SEC 2009 compliance guide). Expect most S&P 400 names to start in 2010 or 2011.

## 5. Overlapping returns, robust standard errors and effective sample size

**What it is.** If you evaluate a signal on h-month forward returns sampled monthly, consecutive observations share h−1 months of returns. Residuals become autocorrelated, ordinary standard errors are far too small, and the number of independent observations is roughly T/h, not T (rule of thumb). Cross-sectional breadth does not multiply your independent time observations either, because stock returns share common factor shocks. The relevant sample for a monthly strategy is its 60 to 180 monthly portfolio returns.

**Typical size.**

- Hodrick (1992) studies inference for long-horizon forecasting. His Monte Carlo shows the Hansen and Hodrick (1980) standard errors, which he labels 1A, are biased at long horizons: their 95th-percentile critical value rises from 1.966 at one month to 3.825 at 48 months. His alternative, labelled 1B, is computed under the null and stays near 1.9.
- Newey and West (1987) give a heteroskedasticity- and autocorrelation-consistent covariance matrix that is positive semi-definite by construction.
- Boudoukh, Richardson and Whitelaw (2008): under the null of no predictability with a persistent regressor (dividend-yield autocorrelation 0.953), estimators at different horizons are almost perfectly correlated. The correlation is 0.988 between 1- and 2-year estimators and 0.945 between 1- and 5-year estimators. Coefficients and R² rise roughly in proportion to horizon even with no predictability, so rising long-horizon R² is not independent evidence.
- Lo (2002): serial correlation in monthly returns can overstate an annual Sharpe ratio by as much as 65%.

A lower-bound benchmark (own derivation, non-persistent regressor): the correlation between j- and k-horizon estimators from overlap alone is about √(j/k), which is 0.71 for 1 versus 2 years.

**How to detect.** Plot the autocorrelation function of your strategy returns or IC series. Compare OLS, Newey-West and Hodrick standard errors; a gap above about 30% (rule of thumb) means overlap or autocorrelation matters. Count non-overlapping observations.

**How to fix.**

- Best: evaluate the monthly-rebalanced portfolio's monthly returns, which are non-overlapping by construction and match your implementation. Use 1-month-ahead returns as the label.
- If you must use h-month labels, use Hodrick (1992) 1B standard errors or a Newey-West estimator with at least h−1 lags (rule of thumb), and report non-overlapping subsample results.
- For Sharpe ratios, use Lo's autocorrelation-adjusted annualization or a block bootstrap.

The approximate effective number of independent observations with h-period overlapping returns over T periods (rule of thumb):

$$N_{\text{eff}} \approx \frac{T}{h}$$

`N_{\text{eff}} \approx \frac{T}{h}`

With T = 60 months and h = 12, the effective count is about 5; with T = 180 it is about 15. Overlapping annual labels are unusable at your sample length.

## 6. Multiple testing, data snooping and backtest overfitting

**What it is.** Testing many signals, specifications, weightings, universes, lags, winsorization rules or rebalancing dates and reporting the best inflates the apparent t-statistic and Sharpe ratio. This includes forking-path decisions that are never formally counted, and field-wide snooping when many researchers mine the same CRSP/Compustat data.

**Typical size.**

- Lo and MacKinlay (1990): sorting test portfolios on empirically motivated characteristics such as size can substantially bias asset-pricing tests.
- Harvey, Liu and Zhu (2016): from 313 papers and 316 factors, a new factor should clear a t-statistic above 3.0, and they argue most claimed findings are likely false. Their Bonferroni and Holm hurdles are 3.78 and 3.64, rising to 4.01 and 3.96 once unpublished tests are allowed for.
- Chordia, Goyal and Saretto (2020): using over 2 million randomly generated strategies, the multiple-testing thresholds are 3.8 for time-series and 3.4 for cross-sectional regressions. Without correction, about 45% of rejections would be false.
- Harvey and Liu (2015): the common 50% Sharpe-ratio haircut is "only a rule of thumb". It is too lenient for Sharpe ratios below 0.4 and too harsh above 1.0, where the haircut is at most 25%.
- Harvey and Liu (2021): a bootstrap that imposes the null of no explanatory power and so controls for multiple testing.
- White (2000): a bootstrap Reality Check of whether the best of many models beats a benchmark. In his S&P 500 application with 3,654 models, the best model by mean squared error has a Reality Check p-value of 0.3674, against a naive p-value of 0.1068.
- Hansen (2005): the SPA test is more powerful than the Reality Check and less sensitive to poor and irrelevant alternatives.
- Benjamini and Hochberg (1995) define the false-discovery-rate procedure below. Hou, Xue and Zhang (2020) apply the Benjamini-Hochberg-Yekutieli adjustment directly to their 452 anomalies and get |t| cut-offs of 3.47 at the 5% level and 4.27 at the 1% level (their footnote 9). Their headline hurdle of 2.78 is taken from Harvey, Liu and Zhu and described as heuristic.
- Bailey and López de Prado (2014): the Deflated Sharpe Ratio corrects for selection bias under multiple testing and for non-normal returns.
- Bailey, Borwein, López de Prado and Zhu (2017): the probability of backtest overfitting (PBO) is the probability that the configuration that is best in-sample ranks below the median out-of-sample. They estimate it by combinatorially symmetric cross-validation (CSCV).
- Bailey, Borwein, López de Prado and Zhu (2014): the minimum backtest length. With 5 years of data, no more than 45 independent configurations should be tried.
- Bailey and López de Prado (2012): the Probabilistic Sharpe Ratio and the track-record length needed to reject a Sharpe ratio below a threshold.

**How to detect.** Keep a research log of every variant, including discarded ones. Estimate the effective number of independent trials by clustering correlated variants. Compute the DSR, PBO via CSCV, and Harvey-Liu haircuts. Check whether performance is fragile to small specification changes.

**How to fix.**

- Pre-specify the signal set, construction rules and evaluation metric before looking at results. Freeze a final holdout (for example the last 2 to 3 years) that is touched once.
- Apply a hurdle of |t| ≥ 3 to any new signal you discover yourself. For signals with strong prior literature support, a lower bar is defensible (see the disagreement in Section 7).
- Report the DSR with N equal to your honest trial count. Report PBO if you search over a parameter grid.
- Prefer simple, economically motivated, equal-weighted composites of a few replicated factor families over fitted weights. Every fitted weight is an additional trial.

**Benjamini-Hochberg rule** (their equation 1; m tests, ordered p-values, target FDR q): reject hypotheses 1 to k for the largest k such that

$$p_{(k)} \le \frac{k}{m}\,q$$

`p_{(k)} \le \frac{k}{m}\,q`

**Deflated Sharpe Ratio.** Checked against equations 2 and 3 of Bailey, Borwein, Salehipour, López de Prado and Zhu (2015), who restate the 2014 formula. Per-period Sharpe ratio estimate, T observations, skewness γ₃, kurtosis γ₄, V the variance of trial Sharpe ratios, N independent trials, γ the Euler-Mascheroni constant:

$$\text{DSR} = \Phi\!\left(\frac{(\widehat{SR}-SR_0)\sqrt{T-1}}{\sqrt{1-\gamma_3\widehat{SR}+\frac{\gamma_4-1}{4}\widehat{SR}^2}}\right),\quad SR_0=\sqrt{V}\left[(1-\gamma)\,\Phi^{-1}\!\left(1-\tfrac{1}{N}\right)+\gamma\,\Phi^{-1}\!\left(1-\tfrac{1}{N e}\right)\right]$$

`\text{DSR} = \Phi\!\left(\frac{(\widehat{SR}-SR_0)\sqrt{T-1}}{\sqrt{1-\gamma_3\widehat{SR}+\frac{\gamma_4-1}{4}\widehat{SR}^2}}\right),\quad SR_0=\sqrt{V}\left[(1-\gamma)\,\Phi^{-1}\!\left(1-\tfrac{1}{N}\right)+\gamma\,\Phi^{-1}\!\left(1-\tfrac{1}{N e}\right)\right]`

**Minimum Track Record Length**, in per-period units, to reject SR ≤ SR* at confidence 1−α:

$$\text{MinTRL} = 1 + \left[1-\gamma_3\,\widehat{SR}+\frac{\gamma_4-1}{4}\,\widehat{SR}^2\right]\left(\frac{Z_{\alpha}}{\widehat{SR}-SR^{*}}\right)^2$$

`\text{MinTRL} = 1 + \left[1-\gamma_3\,\widehat{SR}+\frac{\gamma_4-1}{4}\,\widehat{SR}^2\right]\left(\frac{Z_{\alpha}}{\widehat{SR}-SR^{*}}\right)^2`

How this formula was checked: I could not read the equation in Bailey and López de Prado (2012) itself. It matches the transcription in a later paper that cites it (Bernardini and de Castro, arXiv 2101.07217). It also reproduces López de Prado's own worked example: an annualized Sharpe ratio of 2 needs a 2.73-year track record to be judged above 1 at 95% confidence, for daily i.i.d. normal returns (own calculation gives 2.73 years).

## 7. Post-publication decay and the replication debate

**What it is.** A published anomaly's in-sample return overstates its future return for two separate reasons: statistical bias (data mining and publication selection) and arbitrage after publication. Both matter if you choose predictors from the literature.

**Typical size.**

- McLean and Pontiff (2016): across 97 predictors, portfolio returns are 26% lower out of sample and 58% lower after publication. They treat the out-of-sample decline as an upper bound on data-mining effects and attribute the 32-point difference to publication-informed trading. Declines are larger for predictors with higher in-sample returns, and returns are higher in portfolios concentrated in high-idiosyncratic-risk, low-liquidity stocks, which is a warning for large-cap users.
- Linnainmaa and Roberts (2018): using accounting data from Moody's manuals back to 1918, they conclude most accounting-based anomalies are "most likely an artifact of data snooping". Of 36 anomalies, 28 earn statistically insignificant average returns before the original sample. Their introduction puts the out-of-sample fall in average returns, Sharpe ratios and alphas at 50% to 70%; the detailed results are less uniform, with three-factor alphas falling 36% pre-sample and 54% post-sample. The average three-factor information ratio is 0.60 in sample, 0.28 pre-sample and 0.25 post-sample.
- Chen and Zimmermann (arXiv 2209.13623, 2023 version): returns decline by about 25% three years after the sample and 40% after five years. Multiple-testing statistics imply roughly a 12% decline from publication bias; they treat the remaining 38% as a fall in expected return. Three meta-studies put publication bias at 10% to 15% of in-sample returns.
- Chen and Velikov (2023): across 204 anomalies, post-publication data still imply about 28 bps a month before costs. Net of effective spreads, decay and the post-2005 trading era, the average anomaly earns 4 bps a month, the strongest at best 10 bps, and combinations around 20 bps.

**The replication debate.**

- *Skeptical side.* Hou, Xue and Zhang (2020) use NYSE breakpoints and value-weighted returns to limit microcaps. Of 452 anomalies, 65% fail |t| ≥ 1.96, including 96% of the trading-frictions category; at a multiple-testing hurdle of 2.78 the failure rate is 82%. Harvey, Liu and Zhu (2016) and Chordia, Goyal and Saretto (2020) supply the case for higher hurdles. Linnainmaa and Roberts (2018) add out-of-period evidence.
- *Optimistic side.* Chen and Zimmermann (2022) reproduce 319 characteristics. Of the 161 that were clearly significant in the original papers, 98% have long-short t-statistics above 1.96, and a regression of reproduced on original t-statistics has slope 0.88 and R² of 82%.
- *Why the two differ, according to Chen and Zimmermann (their Section 3.2).* They attribute the gap mainly to classification, not to Hou-Xue-Zhang's liquidity adjustments. The 452 anomalies come from 240 characteristics; the rest are other rebalancing frequencies of the same strategies. Only 118 of the 240 showed clear long-short significance in the original papers, and Chen and Zimmermann reproduce 117 of those above t = 1.96.
- Jensen, Kelly and Pedersen (2023) start from Hou-Xue-Zhang's 35% replication rate and a 55.6% baseline for their own US factors. Their Bayesian model gives 82.4%, with a posterior standard error of 2.8%; for US factors with the posterior conditioned on global data it is 81.5%. They cluster 153 factors into 13 themes across 93 countries and argue the evidence is strengthened, not weakened, by the number of factors observed.
- Chen (2022, arXiv 2206.15365) derives bounds on the false discovery rate among published predictors: at most 25% in eight of nine prior studies, and 9% under a tighter bound.
- *Reconciliation (this report's synthesis).* The disagreement is mostly about what counts as an anomaly worth replicating, how microcaps are treated, and whether each anomaly is tested alone or strength is borrowed across related ones. Both sides find effects are weaker in large, liquid stocks and after costs.

**What it means for you.** Use replicated themes as priors, but haircut published magnitudes by roughly half, in line with McLean-Pontiff's 58%, Linnainmaa-Roberts' 50% to 70% and Chen-Zimmermann's 25% to 40% over three to five years. Then haircut again for large caps and the long-only leg (Section 9). Use your short sample to check that the effect is not contradicted in your universe, not to estimate its size.

## 8. Transaction costs, turnover and capacity

**What it is.** Gross backtests ignore commissions, bid-ask spreads, market impact and the cost of rebalancing. Monthly rebalancing of rank-based scores can create high turnover from noisy rank changes.

**Typical size.**

- Novy-Marx and Velikov (2016): transaction costs reduce realized spreads by more than 1% of monthly one-sided turnover, so a strategy whose long side turns over 20% a month loses at least 20 bps a month. Most anomalies with turnover below 50% a month keep significant net spreads when designed to mitigate costs; few with higher turnover do. Above 90% a month, costs exceed 1% a month for strategies built without regard to costs. A buy/hold spread is "the most effective cost mitigation technique".
- Frazzini, Israel and Moskowitz (2012, AQR working paper): using nearly $1 trillion of live trades from one institutional manager across 19 developed markets from 1998 to 2011, actual trading costs are less than a tenth of earlier estimates. Size, value and momentum survive at large scale; short-term reversal is the most constrained.
- Frazzini, Israel and Moskowitz (2018, SSRN working paper, "Trading Costs"): with $1.7 trillion of live trades across 21 developed markets over 19 years, actual costs are an order of magnitude smaller than earlier studies suggest. Neither paper shows a journal reference on its SSRN or AQR page, and the data are proprietary.
- Chen and Velikov (2023): effective-spread costs plus decay leave about 4 bps a month on average (Section 7).

**The disagreement.** Novy-Marx-Velikov and Chen-Velikov use effective-spread estimates from public data. Frazzini-Israel-Moskowitz use one large institution's executions and find much lower costs. For a long-only S&P 500/400 portfolio, per-trade costs are probably closer to the low end (this report's judgment), but the turnover discipline still applies.

**How to detect.** Report turnover each month. Compute break-even costs (gross alpha divided by annual turnover). Evaluate net-of-cost IR with a cost model that scales with spread and participation rate.

**How to fix.** Charge a realistic one-way cost per trade: a few bps plus impact for S&P 500 names and more for S&P 400 (rule of thumb). Use buy/hold bands (for example buy in the top 20%, hold until below the top 40%), score smoothing and partial rebalancing. Compare low- and high-turnover variants as a pre-registered choice.

## 9. Long-short to long-only translation, and microcap results that do not transfer

**What it is.** Almost all published anomaly numbers are long-short decile or tercile spreads, often across all CRSP stocks. A long-only S&P 500/400 portfolio captures only the long leg's return minus the benchmark, within large and mid caps.

**Typical size.**

- Hou, Xue and Zhang (2020): with microcaps limited, 65% of anomalies and 96% of trading-friction anomalies fail (Section 7).
- McLean and Pontiff (2016): returns are higher where idiosyncratic risk is high and liquidity low.
- Chen and Zimmermann (2022): value-weighting, or dropping stocks below the 20th percentile of NYSE market equity, lowers in-sample mean returns by about 30%, or 20 bps a month.
- Israel and Moskowitz (2013): long positions make up almost all of size profits, 60% of value and half of momentum. The value premium shrinks with firm size and is weak among the largest stocks; momentum shows no reliable relation with size.
- Stambaugh, Yu and Yuan (2012): anomalies are stronger after high sentiment, and the short leg is more profitable after high sentiment, while sentiment is unrelated to long-leg returns.
- Chen and Welch (July 2026 draft, not peer reviewed): about 200 published long-short portfolios had a median return of about 48 bps a month through 2005 across all stocks, but about 7 bps a month after 2005 in the top 90% of market capitalization, before costs. For about 170 anomalies in that large-cap universe from 2006, long-minus-market t-statistics average −0.31 and look like the no-skill distribution, so after selection-bias adjustment every long-only mean is zero. This is the most directly relevant evidence for your setup, and the least settled.

**How to detect.** Decompose any reference long-short return into long leg minus market and market minus short leg in your own universe. Recompute using only S&P 500/400 names with value or capped-value weights.

**How to fix.** Benchmark against the relevant index, or an equal-weighted universe if you equal-weight. Report active return, tracking error and information ratio. On Israel and Moskowitz's shares, about half of a value or momentum spread sits on the long side before any large-cap or decay haircut. As a working assumption (this report's estimate), expect a long-only, large/mid-cap implementation to capture well under half of a published all-stock long-short spread, and treat zero as a live possibility given Chen and Welch.

## 10. Machine-learning leakage: purged, embargoed and combinatorial cross-validation

**What it is.** Standard k-fold cross-validation assumes i.i.d. observations. In finance, labels span time, features are serially correlated, and random folds put future observations in training. This leaks information and overstates out-of-sample accuracy.

**Source.** López de Prado, *Advances in Financial Machine Learning* (Wiley, May 2018), checked against the publisher's page and the table of contents. Chapter 7, "Cross-Validation in Finance", covers purged k-fold CV (section 7.4), purging the training set (7.4.1) and the embargo (7.4.2). Chapter 12, "Backtesting through Cross-Validation", covers the Combinatorial Purged Cross-Validation method (12.4). Purging drops training observations whose labels overlap the test labels; the embargo drops a buffer of training observations right after each test set; CPCV yields multiple backtest paths rather than one (descriptions from a reader's notes on the book, not the book's text).

**Typical size.** No literature-wide figure is available for this leakage. It depends on label horizon and feature persistence.

**How to detect.** Compare random-fold CV performance with walk-forward performance; a large gap indicates leakage. Check that no training observation's label window overlaps any test observation.

**How to fix.** Use walk-forward (expanding window) as the primary evaluation for an explainable score. If you tune hyperparameters, use purged k-fold with an embargo at least as long as the label horizon: 1 month for 1-month labels, 12 months for 12-month labels. Use CPCV or CSCV mainly to produce a PBO estimate for the parameter grid you actually searched.

---

## What matters most when history is short (60 to 180 monthly observations)

### Statistical power

Lo (2002, equation 9) gives the i.i.d. asymptotic standard error of a per-period Sharpe ratio estimated from T observations:

$$SE(\widehat{SR}) = \sqrt{\frac{1+\tfrac{1}{2}SR^2}{T}}$$

`SE(\widehat{SR}) = \sqrt{\frac{1+\tfrac{1}{2}SR^2}{T}}`

Converted to an annualized Sharpe ratio estimated from Y years of monthly data (own algebra, assuming no autocorrelation):

$$SE(\widehat{SR}_a) \approx \sqrt{\frac{1+SR_a^2/24}{Y}}$$

`SE(\widehat{SR}_a) \approx \sqrt{\frac{1+SR_a^2/24}{Y}}`

| History | Monthly obs. | SE of annualized SR or IR (at 0.5) | IR needed for t = 2 | IR needed for t = 3 |
| --- | --- | --- | --- | --- |
| 5 years | 60 | 0.45 | 0.91 | 1.39 |
| 10 years | 120 | 0.32 | 0.64 | 0.97 |
| 15 years | 180 | 0.26 | 0.52 | 0.78 |

All values are own calculations from Lo's formula.

A 95% confidence interval for a 10-year backtest IR of 0.5 runs from about −0.1 to 1.1. Suppose the true IR of a good long-only factor tilt is 0.3 to 0.5. Kidd (2011) cites 0.50 as Grinold and Kahn's (2000) top-quartile mark and gives 0.20 to 0.30 as what the profession generally regards as superior. You would then need about 11 years (IR 0.5) to 30 years (IR 0.3) just to reject zero at one-sided 95% (own calculation, (1.645/IR)²). You cannot validate such a strategy on your own data; you can only fail to falsify it.

### Trial counting: the best of N by luck alone

Bailey, Borwein, López de Prado and Zhu (2014, proposition 2.1 and equation 3.1) approximate the expected best Sharpe ratio among N independent zero-skill trials over Y years as:

$$E[\max_N \widehat{SR}_a] \approx \frac{(1-\gamma)\,\Phi^{-1}\!\left(1-\tfrac{1}{N}\right)+\gamma\,\Phi^{-1}\!\left(1-\tfrac{1}{N e}\right)}{\sqrt{Y}}$$

`E[\max_N \widehat{SR}_a] \approx \frac{(1-\gamma)\,\Phi^{-1}\!\left(1-\tfrac{1}{N}\right)+\gamma\,\Phi^{-1}\!\left(1-\tfrac{1}{N e}\right)}{\sqrt{Y}}`

They state that √(2 ln N) is an upper bound on the numerator, which gives their minimum-backtest-length inequality:

$$E[\max_N \widehat{SR}_a] < \sqrt{\frac{2\ln N}{Y}}$$

`E[\max_N \widehat{SR}_a] < \sqrt{\frac{2\ln N}{Y}}`

| Trials N | 5 years | 10 years | 15 years | Upper bound (5 / 10 / 15 years) |
| --- | --- | --- | --- | --- |
| 20 | 0.84 | 0.59 | 0.48 | 1.09 / 0.77 / 0.63 |
| 100 | 1.12 | 0.79 | 0.65 | 1.36 / 0.96 / 0.78 |

The first three columns are expected values by numerical integration (own calculation); the approximation above agrees to within 0.01. The paper's own example fits: 45 independent configurations over 5 years give an expected best in-sample Sharpe ratio of 1.

A best backtest IR of 0.8 over 10 years is what luck alone delivers on average from about 100 independent zero-skill variants. It is about 1.3 standard deviations above the lucky best of 20 (own calculation). Count trials honestly: every factor added or dropped, every weighting scheme, lag, winsorization threshold, sector-neutralization choice, universe filter and rebalancing date is a trial. Correlated variants count for less than one each. A practical approach is to cluster variant return series, for example at correlation above 0.8, and count clusters (rule of thumb).

### Fixes ranked by value for your setup

**Cheap and highest value (do first):**

1. Point-in-time S&P 500/400 constituents with announcement and effective dates.
2. Point-in-time, as-first-reported fundamentals keyed to filing timestamps, with a conservative fallback lag.
3. Monthly non-overlapping portfolio returns as the evaluation unit, with 1-month labels.
4. A research log and a frozen, touch-once holdout. Deflate the final pick with the DSR or a Harvey-Liu haircut using the honest trial count.
5. Restrict candidate signals to factor families with long-sample, multi-country replication, equal-weighted within families, and fix the construction before testing. This imports decades of evidence your sample lacks.
6. Net-of-cost results with turnover controls such as buy/hold bands.

**Useful, moderate cost:**

7. Autocorrelation-robust standard errors and block-bootstrap confidence intervals for IR.
8. Lag-sensitivity, current-versus-historical-constituent and restated-versus-original comparisons, as measurements of your own bias.
9. Subperiod and sub-universe stability (S&P 500 versus S&P 400; sector-neutral versus not), read as consistency checks, not tests.
10. White's Reality Check or Hansen's SPA test if you compare many candidate models against a benchmark.

**Low value or impractical with short history:**

- Fine-grained hyperparameter tuning or ML models with many parameters. The data cannot discriminate among them, and every tuned parameter consumes scarce degrees of freedom.
- PBO via CSCV on a large grid. It is computable, but with 60 to 180 months each block is tiny and the estimate is noisy. Use it as a red-flag detector, not a certificate.
- Estimating your own post-publication decay or factor timing.
- Treating a t-statistic of 2 from your own backtest as confirmation.

### A Bayesian framing

Rather than asking whether your backtest is significant, ask whether it moves the prior. Start from a factor family's published long-short return, multiply by 0.4 to 0.5 for decay and discount again for long-only large caps (this report's rule of thumb), then update with your 60 to 180 months. This mirrors Jensen, Kelly and Pedersen's (2023) approach of borrowing strength across related factors.

---

## Ranked summary table

Ranked by expected damage to a short-history, long-only S&P 500/400 monthly backtest. The ranking is this report's judgment.

| Rank | Pitfall | Typical size of the bias (source) | How to detect it | How to fix it |
| --- | --- | --- | --- | --- |
| 1 | Multiple testing, selection, overfitting | t-hurdle about 3.0 (Harvey-Liu-Zhu 2016) or 3.4 to 3.8 (Chordia-Goyal-Saretto 2020). A flat 50% haircut is wrong in both directions (Harvey-Liu 2015). Lucky best of 20 zero-skill variants over 10 years: Sharpe 0.59 expected (own calculation). No more than 45 configurations with 5 years of data (Bailey et al. 2014) | Research log; DSR; PBO via CSCV; fragility to small specification changes | Pre-register; frozen holdout; DSR or Harvey-Liu haircut with honest N; few literature-backed factor families |
| 2 | Index-membership look-ahead | No peer-reviewed estimate found for S&P 500/400 | Rerun on current versus historical constituents | Point-in-time constituent lists with announcement and effective dates |
| 3 | Non-point-in-time fundamentals | 30% of quarterly Compustat datapoints later change value, by about 65% on average when they do (Lyle-Siano-Yohn 2024). Fama-French (1995) two-year Compustat rule for backfill. Period-end dating leaks 1 to 3 months (SEC deadlines) | Filing-date audit; restated versus as-first-reported comparison; extra-lag test | Point-in-time database or EDGAR/XBRL timestamps; 4 to 6 month fallback lag; two-year history requirement |
| 4 | Post-publication decay | −26% out of sample, −58% post-publication (McLean-Pontiff 2016); −50% to −70% out of sample (Linnainmaa-Roberts 2018); −25% and −40% at 3 and 5 years (Chen-Zimmermann) | Compare in-sample and post-sample returns of each chosen factor | Haircut priors by about half; prefer factors replicated across eras and countries |
| 5 | Transaction costs and turnover | Costs above 1% of monthly one-sided turnover; strategies under 50% monthly turnover mostly survive (Novy-Marx-Velikov 2016). Average anomaly about 4 bps a month net (Chen-Velikov 2023). Live institutional costs an order of magnitude lower (Frazzini-Israel-Moskowitz, working papers) | Report turnover, break-even cost, net IR | Spread and impact cost model; buy/hold bands; smoothing |
| 6 | Long-short and microcap evidence applied to long-only large caps | 65% of 452 anomalies fail with microcaps limited (Hou-Xue-Zhang 2020). Liquidity screens cut returns about 30% (Chen-Zimmermann 2022). Long side is 60% of value and half of momentum profits; value is weak in the largest stocks (Israel-Moskowitz 2013). Large-cap long-only returns of published anomalies near zero after 2005 (Chen-Welch, 2026 draft) | Long-leg and short-leg decomposition in your universe | Benchmark-relative IR; expect well under half the published spread (own estimate) |
| 7 | Overlapping returns, wrong standard errors | Effective observations about T/h. Horizon estimators correlated 0.99 for 1 versus 2 years under the null (Boudoukh-Richardson-Whitelaw 2008). Hansen-Hodrick critical values drift from 1.97 to 3.83 at 48 months (Hodrick 1992). Annual Sharpe overstated by up to 65% under autocorrelation (Lo 2002) | ACF of returns; OLS versus robust standard errors | Non-overlapping monthly returns; Hodrick 1B or HAC with at least h−1 lags; block bootstrap |
| 8 | General look-ahead | Potentially unbounded; no single literature figure | Timestamp assertions; one-month extra-lag test | Event-time pipeline; trade after the signal; expanding-window estimation |
| 9 | ML leakage in cross-validation | No general figure (López de Prado 2018) | Random-fold versus walk-forward gap | Walk-forward as primary; purged k-fold with embargo at least the label horizon; CPCV for PBO |
| 10 | Survivorship and missing delisting returns | Omitted delisting returns about −30% on NYSE/AMEX (Shumway 1997); −55% correction on Nasdaq, where the size effect then vanishes (Shumway-Warther 1999). Smaller for index constituents | Universe count versus index count; missing final returns | Survivorship-free data; CRSP delisting returns; impute −30% or −55% when performance-related and missing |

---

## References (verified)

All pages were opened on 2 December 2026. "Record" means title, first author and year match the page. Wiley, Project Euclid and the University of Chicago Press block automated access, so for some *Journal of Finance* and older papers the record is a RePEc index page and the content was read in an author or third-party copy of the article, as noted.

| # | Reference | Page opened | What was read |
| --- | --- | --- | --- |
| 1 | Bailey, D.H. and López de Prado, M. (2012). The Sharpe Ratio Efficient Frontier. *Journal of Risk* 15(2), December 2012 | [SSRN 1821643](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1821643); [publisher issue page](https://www.risk.net/journal-of-risk/volume-15-number-2-december-2012) | Record and abstract. Page range not shown (see Unverified) |
| 2 | Bailey, D.H. and López de Prado, M. (2014). The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting and Non-Normality. *Journal of Portfolio Management* 40(5): 94-107 | [SSRN 2460551](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551) | Record and abstract |
| 3 | Bailey, D.H., Borwein, J.M., López de Prado, M. and Zhu, Q.J. (2014). Pseudo-Mathematics and Financial Charlatanism: The Effects of Backtest Overfitting on Out-of-Sample Performance. *Notices of the AMS* 61(5): 458 | [Author-hosted preprint](https://carmamaths.org/jon/backtest.pdf); [repository record](https://scholarworks.wmich.edu/math_pubs/40/) | Proposition 2.1, theorem 3.1, the 45-configuration example |
| 4 | Bailey, D.H., Borwein, J.M., López de Prado, M. and Zhu, Q.J. (2017). The Probability of Backtest Overfitting. *Journal of Computational Finance* 20(4) | [eScholarship (authors' institution)](https://escholarship.org/content/qt4w1110bb/qt4w1110bb.pdf) | Definition 2.2 of PBO |
| 5 | Bailey, D.H., Borwein, J.M., Salehipour, A., López de Prado, M. and Zhu, Q.J. (2015). Online Tools for Demonstration of Backtest Overfitting. Working paper | [eScholarship](https://escholarship.org/content/qt2329p290/qt2329p290.pdf) | Equations 2 and 3 (DSR). Added in this version |
| 6 | Banz, R.W. and Breen, W.J. (1986). Sample-Dependent Results Using Accounting and Market Data: Some Evidence. *Journal of Finance* 41(4): 779-793 | [RePEc record](https://econpapers.repec.org/RePEc:bla:jfinan:v:41:y:1986:i:4:p:779-93) | Record only; no abstract shown. Findings are in Unverified |
| 7 | Benjamini, Y. and Hochberg, Y. (1995). Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing. *Journal of the Royal Statistical Society B* 57(1): 289-300 | [Third-party copy of the article](https://www.dcscience.net/Benjamini-Hochberg-1995-FDR.pdf) | Equation 1 |
| 8 | Boudoukh, J., Richardson, M. and Whitelaw, R.F. (2008). The Myth of Long-Horizon Predictability. *Review of Financial Studies* 21(4): 1577-1605 | [Author's page](https://pages.stern.nyu.edu/~rwhitela/papers/mlhp%20rfs08.pdf) | Abstract and equation 5 |
| 9 | Breen, W.J. and Korajczyk, R.A. (1995). On Selection Biases in Book-to-Market Based Tests of Asset Pricing Models. Kellogg working paper 167 | [Author's page](https://www.kellogg.northwestern.edu/faculty/korajczy/htm/wp167.pdf) | Account of Kothari-Shanken-Sloan; conclusion. Added in this version |
| 10 | Chan, L.K.C., Jegadeesh, N. and Lakonishok, J. (1995). Evaluating the Performance of Value versus Glamour Stocks: The Impact of Selection Bias. *Journal of Financial Economics* 38(3): 269-296 | [RePEc record](https://ideas.repec.org/a/eee/jfinec/v38y1995i3p269-296.html) | Record only. Cited here only through Fama-French (1996) |
| 11 | Chen, A.Y. (2022). Most Claimed Statistical Findings in Cross-Sectional Return Predictability Are Likely True. arXiv 2206.15365 | [arXiv](https://arxiv.org/abs/2206.15365) | Abstract |
| 12 | Chen, A.Y. and Velikov, M. (2023). Zeroing In on the Expected Returns of Anomalies. *Journal of Financial and Quantitative Analysis* 58(3): 968-1004 | [Publisher PDF](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/945133D5A3ECEEAF466AEE91551FD225/S0022109022000874a.pdf/zeroing-in-on-the-expected-returns-of-anomalies.pdf) | Abstract; section III |
| 13 | Chen, A.Y. and Welch, I. (2026). What Useful Alphas? Draft of 8 July 2026, arXiv 2607.06502 | [arXiv](https://arxiv.org/pdf/2607.06502) | Summary results, figure 1, table 2. Not peer reviewed |
| 14 | Chen, A.Y. and Zimmermann, T. (2022). Open Source Cross-Sectional Asset Pricing. *Critical Finance Review* 11(2): 207-264 | [Publisher page](https://www.emerald.com/cfr/article-abstract/11/2/207/1324917/Open-Source-Cross-Sectional-Asset-Pricing); [journal's accepted version](https://cfr.ivo-welch.org/forthcoming/papers/chen2021open.pdf) | Abstract; lags; liquidity; section 3.2 |
| 15 | Chen, A.Y. and Zimmermann, T. (2022, revised 2023). Publication Bias in Asset Pricing Research. arXiv 2209.13623 | [arXiv](https://arxiv.org/abs/2209.13623) | Abstract; section 4.2 |
| 16 | Chordia, T., Goyal, A. and Saretto, A. (2020). Anomalies and False Rejections. *Review of Financial Studies* 33(5): 2134-2179 | [Publisher page](https://academic.oup.com/rfs/article-abstract/33/5/2134/5739455); [RePEc](https://econpapers.repec.org/RePEc:oup:rfinst:v:33:y:2020:i:5:p:2134-2179.) | Abstract |
| 17 | Fama, E.F. and French, K.R. (1995). Size and Book-to-Market Factors in Earnings and Returns. *Journal of Finance* 50(1): 131-155 | [University-hosted copy of the article](https://www.ivey.uwo.ca/media/3775516/size_and_book-to-market_factors.pdf) | Section I |
| 18 | Fama, E.F. and French, K.R. (1996). Multifactor Explanations of Asset Pricing Anomalies. *Journal of Finance* 51(1): 55-84 | [RePEc record](https://econpapers.repec.org/RePEc:bla:jfinan:v:51:y:1996:i:1:p:55-84); [course-hosted copy](https://www3.nd.edu/~nmark/FinancialEconometrics/2022Course/CourseNotes/THE_Fama_French_3FactorPaper.pdf) | Section VI.C |
| 19 | Frazzini, A., Israel, R. and Moskowitz, T.J. (2012). Trading Costs of Asset Pricing Anomalies. AQR working paper, draft of 5 December 2012 | [AQR page](https://www.aqr.com/Insights/Research/Working-Paper/Trading-Costs-of-Asset-Pricing-Anomalies); [NBER conference draft](https://conference.nber.org/conf_papers/f68262/f68262.pdf) | Abstract |
| 20 | Frazzini, A., Israel, R. and Moskowitz, T.J. (2018). Trading Costs. SSRN working paper 3229719 | [SSRN](https://papers.ssrn.com/abstract=3229719) | Abstract |
| 21 | Goodwin, T.H. (1998). The Information Ratio. *Financial Analysts Journal* 54(4): 34-43 | [Publisher page](https://rpc.cfainstitute.org/research/financial-analysts-journal/1998/the-information-ratio) | Record. Kidd cites its 2009 reprint |
| 22 | Grinold, R.C. and Kahn, R.N. (2000). *Active Portfolio Management*, 2nd edition. McGraw-Hill | [Publisher page](https://www.mheducation.com/highered/mhp/product/active-portfolio-management-quantitative-approach-producing-superior-returns-selecting-superior-returns-controlling-risk.html) | Record (published October 1999, copyright 2000). Its IR benchmark is taken from Kidd |
| 23 | Hansen, L.P. and Hodrick, R.J. (1980). Forward Exchange Rates as Optimal Predictors of Future Spot Rates: An Econometric Analysis. *Journal of Political Economy* 88(5): 829-853 | [Author's page](https://larspeterhansen.org/?p=1541) | Record only. Its role is described through Hodrick (1992) |
| 24 | Hansen, P.R. (2005). A Test for Superior Predictive Ability. *Journal of Business & Economic Statistics* 23(4): 365-380 | [Index record](https://scilit.com/publications/3acb201045eb64ffec5aeeb2043454cc) | Abstract (truncated) |
| 25 | Harvey, C.R. and Liu, Y. (2015). Backtesting. *Journal of Portfolio Management*, Fall 2015: 12-28 | [Author's copy of the published article](https://people.duke.edu/~charvey/Research/Published_Papers/P120_Backtesting.PDF); [July 2015 version](https://www.cmegroup.com/education/files/backtesting.pdf) | Haircut passage. Volume 42(1) is from the original report |
| 26 | Harvey, C.R. and Liu, Y. (2021). Lucky Factors. *Journal of Financial Economics* 141(2): 413-435 | [RePEc record](https://ideas.repec.org/a/eee/jfinec/v141y2021i2p413-435.html) | Abstract |
| 27 | Harvey, C.R., Liu, Y. and Zhu, H. (2016). ... and the Cross-Section of Expected Returns. *Review of Financial Studies* 29(1): 5-68. NBER working paper 20592 | [Author's copy](https://people.duke.edu/~charvey/Research/Published_Papers/P118_and_the_cross.PDF); [NBER](https://www.nber.org/papers/w20592) | Abstract; hurdle tables |
| 28 | Hodrick, R.J. (1992). Dividend Yields and Expected Stock Returns: Alternative Procedures for Inference and Measurement. *Review of Financial Studies* 5(3): 357-386 | [Author's institution copy](https://business.columbia.edu/sites/default/files-efs/citation_file_upload/Dividend%20Yields%20Hodrick.pdf) | Standard errors 1A and 1B; Monte Carlo |
| 29 | Hou, K., Xue, C. and Zhang, L. (2020). Replicating Anomalies. *Review of Financial Studies* 33(5): 2019-2133 | [Publisher page](https://academic.oup.com/rfs/article-abstract/33/5/2019/5236964); [authors' PDF](http://global-q.org/uploads/1/2/2/6/122679606/houxuezhang2019rfs.pdf) | Abstract; section 2.1; footnote 9 |
| 30 | Israel, R. and Moskowitz, T.J. (2013). The Role of Shorting, Firm Size, and Time on Market Anomalies. *Journal of Financial Economics* 108(2): 275-301 | [RePEc record](https://econpapers.repec.org/RePEc:eee:jfinec:v:108:y:2013:i:2:p:275-301) | Abstract |
| 31 | Jensen, T.I., Kelly, B. and Pedersen, L.H. (2023). Is There a Replication Crisis in Finance? *Journal of Finance* 78(5): 2465-2518 | [Publisher's version, university repository](https://research-api.cbs.dk/ws/portalfiles/portal/95651880/theis_ingerslev_jensen_et_al_is_there_a_replication_crisis_in_finance_publishersversion.pdf) | Abstract; figure 1 discussion |
| 32 | Kidd, D. (2011). The Sharpe Ratio and the Information Ratio. CFA Institute, Investment Performance Measurement | [Publisher PDF](https://rpc.cfainstitute.org/-/media/documents/code/gips/sharpe-ratio-and-the-information-ratio.pdf) | Information-ratio section; reference list |
| 33 | Kothari, S.P., Shanken, J. and Sloan, R.G. (1995). Another Look at the Cross-Section of Expected Stock Returns. *Journal of Finance* 50(1): 185-224 | [RePEc record](https://ideas.repec.org/a/bla/jfinan/v50y1995i1p185-224.html) | Abstract |
| 34 | Linnainmaa, J.T. and Roberts, M.R. (2018). The History of the Cross-Section of Stock Returns. *Review of Financial Studies* 31(7): 2606-2649 | [Author's copy of the journal version](https://finance.wharton.upenn.edu/~mrrobert/resources/Publications/anomaliesRFS2017.pdf); [RePEc](https://ideas.repec.org/a/oup/rfinst/v31y2018i7p2606-2649..html) | Introduction; sections 3 and 5 |
| 35 | Lo, A.W. (2002). The Statistics of Sharpe Ratios. *Financial Analysts Journal* 58(4): 36-52 | [Publisher page](https://rpc.cfainstitute.org/research/financial-analysts-journal/2002/the-statistics-of-sharpe-ratios); [copy of the article](https://traders.studentorg.berkeley.edu/papers/The-Statistics-of-Sharpe-Ratios.pdf) | Abstract; equations 8 and 9 |
| 36 | Lo, A.W. and MacKinlay, A.C. (1990). Data-Snooping Biases in Tests of Financial Asset Pricing Models. *Review of Financial Studies* 3(3): 431-467 | [NBER w3001](https://www.nber.org/papers/w3001); [author's page](https://web.mit.edu/Alo/www/Papers/lo-mackinlay-90c.html) | Abstract. NBER gives pages 431-467; Lo's page says 431-468 |
| 37 | López de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley, 1st edition, May 2018 | [Publisher page](https://www.wiley-vch.de/en/areas-interest/finance-economics-law/advances-in-financial-machine-learning-978-1-119-48208-6); [table of contents](https://digitale-objekte.hbz-nrw.de/storage2/2018/06/01/file_11/7840509.pdf) | Chapter and section titles |
| 38 | Lyle, M., Siano, F. and Yohn, T.L. (2024). Re-Standardized Financial Statement Data. Working paper, July 2024 | [Conference copy](https://som.yale.edu/sites/default/files/2024-07/Re-Standardized%20Financial%20Statement%20Data.pdf) | Abstract; tables 2 and 8 |
| 39 | McLean, R.D. and Pontiff, J. (2016). Does Academic Research Destroy Stock Return Predictability? *Journal of Finance* 71(1): 5-32 | [RePEc record](https://econpapers.repec.org/RePEc:bla:jfinan:v:71:y:2016:i:1:p:5-32); [third-party copy of the article](https://www.gwern.net/doc/economics/2016-mclean.pdf) | Abstract |
| 40 | Newey, W.K. and West, K.D. (1987). A Simple, Positive Semi-Definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix. *Econometrica* 55(3): 703-708 | [NBER technical working paper 55](https://www.nber.org/papers/t0055) | Abstract; published-version citation |
| 41 | Novy-Marx, R. and Velikov, M. (2016). A Taxonomy of Anomalies and Their Trading Costs. *Review of Financial Studies* 29(1): 104-147 | [RePEc record](https://econpapers.repec.org/RePEc:oup:rfinst:v:29:y:2016:i:1:p:104-147.); [author's copy, August 2015](https://mysimon.rochester.edu/novy-marx/research/ToAatTC.pdf) | Abstract; introduction |
| 42 | Schwarz, P., Walter, D. and Weiss, P. (2026). Rewriting CRSP's History: Impact of Altered Monthly Returns on Asset Pricing. *Journal of Financial and Quantitative Analysis* 61(7): 3243-3279 | [Publisher page](https://www.cambridge.org/core/product/FBA15C0054A0B4A27D983E307A64149F/core-reader) | Abstract; introduction |
| 43 | Securities and Exchange Commission (2005). Revisions to Accelerated Filer Definition and Accelerated Deadlines for Filing Periodic Reports. Final rule, 27 December 2005 | [Federal Register](https://www.federalregister.gov/documents/2005/12/27/05-24479/revisions-to-accelerated-filer-definition-and-accelerated-deadlines-for-filing-periodic-reports) | Deadlines and float threshold. Added in this version |
| 44 | Shumway, T. (1997). The Delisting Bias in CRSP Data. *Journal of Finance* 52(1): 327-340 | [Author's page](https://www.tylergshumway.org/Shumway-DelistingBiasCRSP-1997.pdf) | Abstract; conclusion; table VII |
| 45 | Shumway, T. and Warther, V.A. (1999). The Delisting Bias in CRSP's Nasdaq Data and Its Implications for the Size Effect. *Journal of Finance* 54(6): 2361-2379 | [Author's institutional repository](https://scholarsarchive.byu.edu/facpub/9279) | Abstract only |
| 46 | Stambaugh, R.F., Yu, J. and Yuan, Y. (2012). The Short of It: Investor Sentiment and Anomalies. *Journal of Financial Economics* 104(2): 288-302 | [RePEc record](https://econpapers.repec.org/RePEc:eee:jfinec:v:104:y:2012:i:2:p:288-302) | Abstract |
| 47 | White, H. (2000). A Reality Check for Data Snooping. *Econometrica* 68(5): 1097-1126 | [Course-hosted copy of the article](https://users.ssc.wisc.edu/~behansen/718/White2000.pdf) | Tables I and II |
| 48 | Securities and Exchange Commission (2009). Interactive Data for Financial Reporting: compliance guide to the XBRL rules | [SEC](https://www.sec.gov/files/interactivedata-secg.htm) | Phase-in schedule. Added in this version; title as shown in search listings |

Supporting pages that are not references in their own right: [López de Prado's Minimum Track Record Length slides](http://boston.qwafafew.org/wp-content/uploads/sites/4/2017/01/Lopez_de_Prado_Sharpe.pdf); [Bernardini and de Castro, arXiv 2101.07217](https://arxiv.org/pdf/2101.07217) (transcribes the MinTRL formula); [a reader's notes on López de Prado's book](https://reasonabledeviations.com/notes/adv_fin_ml/); [a law-firm summary of the SEC's XBRL phase-in](https://www.cooley.com/news/insight/2009/sec-posts-mandatory-xbrl-release), which matches the SEC guide.

---

## Unverified: do not rely on without checking

Nothing in the main text depends on the items below. Each line says what the item claims and what I tried.

**References**

1. **Benjamini, Y. and Yekutieli, D. (2001). The Control of the False Discovery Rate in Multiple Testing under Dependency. *Annals of Statistics* 29(4): 1165-1188.** Claims: a conservative modification of the Benjamini-Hochberg rule that holds under any dependence. Tried: the Project Euclid article page and PDF (both return a bot-check page) and a Scilit record (failed). The citation appears in search results and is cited by Hou, Xue and Zhang, but I never opened a record of it.
2. **Charter Oak Investment Systems (2001), vendor study.** Claims: backtests on restated Compustat data "dramatically overstate" results compared with as-first-reported data. Tried: two searches for the study and the one URL the original report listed (blocked by robots.txt). I confirmed only that the firm supplied as-first-reported Compustat data to academic studies. Replaced in Section 4 by Lyle, Siano and Yohn (2024).

**Claims**

3. **Banz and Breen (1986): portfolio returns differ significantly between the standard Compustat file and a bias-free file, imply different conclusions, and the P/E effect is significant only in the biased file.** Tried: the Wiley abstract page three times (blocked), the RePEc record (no abstract) and Breen and Korajczyk's working paper (cites it without describing it). Search-result text of the abstract mentions look-ahead and ex-post-selection bias, but I could not open the page. The P/E detail has no source I could open at all.
4. **Shumway and Warther (1999): the Nasdaq delisting bias is "4.7 times larger" than on NYSE/AMEX.** Tried: the abstract on the author's institutional repository (does not contain it), the repository's PDF and the author's own site (both failed to load).
5. **Kothari, Shanken and Sloan (1995): CRSP firms missing from Compustat earn returns 9 to 10 percentage points lower.** Tried: the abstract (not there) and a third-party copy of the article (unreachable). Breen and Korajczyk (1995) describe the same comparison as a 1.9% a year difference, so this figure may refer to a subsample or may be wrong.
6. **Web figures: "23% of quarterly earnings restated" and "60 to 110 bps annualized" inflation of value-factor returns from restated data.** The original report already found no traceable source. I found none either.
7. **Chen and Zimmermann: an SSRN version reporting slope 0.90 and R² 83%.** Tried: the SSRN page for the May 2020 version; its abstract reports no slope. The accepted and published versions both give 0.88 and 82%.
8. **Hansen and Hodrick (1980) itself introduces the correction for overlapping forecast errors.** Tried: the University of Chicago Press page (blocked) and the author's page (its abstract does not mention overlap). The main text relies on Hodrick (1992) instead.

**Formulas not checked against the original article**

9. **Newey-West estimator with Bartlett weights:** `\hat{\Omega}_{NW} = \hat{\Gamma}_0 + \sum_{j=1}^{L}\left(1-\frac{j}{L+1}\right)\left(\hat{\Gamma}_j + \hat{\Gamma}_j^{\top}\right)`. Tried: the NBER working-paper PDF, which is a scan with no readable text. This is the standard textbook form.
10. **Benjamini-Yekutieli adjustment:** replace q with `q' = \frac{q}{\sum_{i=1}^{m} 1/i}`. Tried: the article PDF (blocked) and a 2026 arXiv survey (the relevant section was beyond what loaded). This is the standard textbook form.

**Bibliographic details**

11. **Bailey and López de Prado (2012), pages 3-44.** The SSRN page and the publisher's issue page confirm volume 15, number 2, but neither shows a page range.
12. **Bailey, Borwein, López de Prado and Zhu (2014), end page 471.** The repository record shows only the first page, 458.
13. **Harvey and Liu (2015), volume 42, issue 1.** The published PDF shows "Fall 2015" and pages 12-28 but no volume number.

---

## Caveats

- **Depth of reading.** For most papers I read the abstract plus the specific passage or table a claim rests on, through an automated page reader. I did not read any paper in full.
- **Copies.** Where a publisher blocks automated access, the content was read in an author, university or third-party copy of the article. The reference table says which.
- **Own calculations versus sourced figures.** The Sharpe-ratio standard errors by horizon, the t-hurdle and best-of-N tables, the years needed to reject zero, the √(j/k) overlap correlation, the effective-sample examples, the "well under half" long-only translation, the cost rules of thumb and the pitfall ranking are this report's own estimates or judgments.
- **Working papers.** Lyle-Siano-Yohn (2024), both Frazzini-Israel-Moskowitz papers, Chen (2022), Chen-Zimmermann's publication-bias paper and Chen-Welch (2026) are not journal publications as far as I could see.
- **Disagreement is real, not resolved.** Whether most anomalies are false depends on what is counted as an anomaly and on frequentist hurdles versus Bayesian pooling. The practical agreement is that effects are smaller in large caps, after publication and after costs.
- This is informational research on methodology, not personalized investment advice.
