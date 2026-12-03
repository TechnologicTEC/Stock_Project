# Long-Only Score Portfolios and Track Record Length — Literature Review (citation-checked)

Dec 4, 2026 · prepared for Delta

## Citation check

None of the papers the report names looks invented. After two passes on primary sources, 58 of 60 references are verified and all but five specific claims are confirmed from the sources' own text. Those five are listed in the final section, *Unverified: do not rely on without checking*. No conclusion rests on them alone.

**Second pass (4 Dec 2026).** I tried every item I had left as *not checked* once more, on a primary page: the journal, SSRN, NBER, the author's page, or the paper PDF. Most are now confirmed, and their flags are gone. One was wrong: Frazzini et al. put the permanent share of price impact at about 70%, not 85%. Two claims I still couldn't confirm were narrowed or given a verified source instead.

**How I checked.** No reference-lookup tool was available, and the shell couldn't reach Crossref or OpenAlex. So I used Exa search and page fetches, and looked each entry up on a record page: RePEc/IDEAS, EconPapers, SSRN, NBER, a DOI landing page, or the publisher (Wiley, Elsevier, OUP, Cambridge, T&F, Risk.net, AMS). An entry counts as **verified** only when its title, first author and year match a record I opened in this session. A claim counts as **supported** only when I saw its words or numbers in the source's own text (abstract, paper PDF or author page). Anything still unconfirmed after a second try on a primary page is listed in the final section.

**Result.** 60 references in all, including five added in the second pass: Constantinides (1986), Ernst & Spatt (2022), Chen & Zimmermann's 2022 review, the Library of Congress record of Siegel's book, and DALBAR's study. 58 are verified against a record I opened, none were found to be invented, and 2 remain unverified (Mertens 2002 and DALBAR). Full table: the *References and verification status* section at the end.

**What I fixed, most important first**

1. **Misread worked example (mismatch).** The report says Bailey & López de Prado (2012) need 2.73 years to show Sharpe 2 beats 1 "with monthly skew −0.72 and kurtosis 5.78". The paper gives 2.73 years for **daily IID normal** returns. It needs 3.24 years for monthly normal returns and 4.99 years for monthly returns with hedge-fund-index skew and kurtosis. Corrected in §10.
2. **Numbers or quotes not in their sources, now fixed:**
   - Chen & Velikov: "many anomalies net −50 to −300 bps per month" isn't in the paper. Removed. I added the paper's own headline: 4 bps per month on average.
   - Frazzini–Israel–Moskowitz: "MI 8.81 / IS 9.13" isn't in the version I opened, so it is replaced with the 2015 draft's Table II. "85% of impact is permanent" is wrong: the paper says about 70%.
   - Chen & Zimmermann: the "10% to 15%" figure is now verified in their 2022 review (arXiv 2209.13623). The RAPS paper's own figure, 12.3%, is given alongside.
   - Barroso & Detzel: "profitable after transaction costs" isn't their wording. The abstract says "robust to transaction costs".
   - Clarke, de Silva & Thorley: "0.3 to 0.8" is in the paper's author digest, not its abstract.
   - LeBaron: the quoted words aren't the abstract's. Now paraphrased.
   - Restored after the second pass: Gârleanu & Pedersen's "performs the best net of transaction costs" and "about 20% better" net Sharpe. Both are in the NBER paper's text, though not its abstract.
3. **Out-of-date citations.** DeMiguel, Martín-Utrera & Uppal is now published in *Journal of Finance* 79(6), 2024, pp. 3859–3891, not as a "conference version 2022". Zakamulin & Giner (SSRN 4282126) is now in *International Review of Financial Analysis*, 2023. The Finance Research Letters critique of Dichev had no authors named: it is Keswani & Stolin (2008).
4. **Factual errors in the report's own reasoning.**
   - S&P 400 stocks are not in SPY at all. Their benchmark weight is zero, not "tiny", so they can only be overweighted (§1).
   - A 5-year Sharpe of 0.6 has a 95% band of about −0.3 to 1.5, not "0 to 1.5" (§8).
   - The table's flat "haircut by roughly 50%" conflicts with Harvey & Liu (2015). They show the right haircut is non-linear: more than 50% when Sharpe is below 0.4, at most 25% above 1.0 (§9, ranked table).
5. **Verified counter-evidence the report left out:**
   - Glabadanidis (2015) finds moving-average timing earns 3–7% a year risk-adjusted after costs.
   - Liu, Tang & Zhou (2019) find market volatility timing suffers from look-ahead bias.
   - Faber's 2013 update reports out-of-sample results.
   - Harvey et al. (2018) find volatility scaling raised the US equity Sharpe ratio from 0.40 to about 0.5.
   - Ernst & Spatt (2022) find that payment for order flow is small for stocks.
6. **Narrowed or re-sourced in the second pass.**
   - The claim that linear costs imply a no-trade band is no longer stated as theory. It now cites Constantinides (1986) for the narrower point that proportional costs make investors trade far less often.
   - The non-normal Sharpe standard error is now sourced to Bailey & López de Prado (2012) rather than Mertens (2002).
   - Siegel's findings, DALBAR, Hou–Xue–Zhang's "which themes survive" and Faber's volume and pages are moved to the final section.

Claims I couldn't confirm no longer appear in the body as facts. Each is narrowed, re-sourced, or listed in the final section. Every formula and worked example was recomputed. Apart from the Sharpe band above, they all hold.

## TL;DR

For a long-only, monthly-rebalanced S&P 500/400 score strategy, most of the gain comes from how it is implemented, not from cleverer weighting. Keep turnover down with buy/hold bands, charge realistic costs, and deflate the backtest for every variant tried. Don't expect to tell a good strategy apart from SPY in less than a decade or more. At an information ratio of 0.5, reaching t = 2 takes about 16 years. Months of paper trading can show that the strategy is built correctly, not that it has skill.

- **Portfolio construction.** The long-only constraint alone throws away much of a score's information. Constrained managers typically reach only 0.3–0.8 of the unconstrained information ratio (Clarke, de Silva & Thorley 2002). In an S&P 500 example, relaxing long-only lifted the transfer coefficient from 0.33 to 0.68 (Clarke, de Silva & Sapra 2004). Buy/hold spreads are the single most effective cost-mitigation technique (Novy-Marx & Velikov 2016). Few anomalies with one-sided monthly turnover above 50% survive costs.
- **Overlays.** Volatility targeting and moving-average timing of the index mainly cut drawdowns and tail risk. Whether they raise after-cost returns is contested:
  - Moreira & Muir's (2017) gains from volatility management mostly fail in real time (Cederburg et al. 2020) and after costs (Barroso & Detzel 2021), except for the market itself and for momentum.
  - For trend rules on the S&P 500, Zakamulin finds a Sharpe ratio of 0.60 against 0.50 for buy-and-hold, not statistically significant, with slightly lower cumulative return.
  - Glabadanidis (2015) and Faber's out-of-sample update report gains.

  Treat these overlays as risk controls, not sources of alpha.
- **Evaluation.** Sharpe ratios are noisy. Five years of monthly data give an annualized Sharpe a standard error of about 0.45. To show outperformance against SPY at t = 2 takes about (2/IR)² years: 16 at IR 0.5 and 44 at IR 0.3. After trying N variants, judge the best one against the expected maximum of N lucky Sharpe ratios (Bailey & López de Prado 2014). Published predictors earn 26% less out of sample and 58% less after publication (McLean & Pontiff 2016).

## 1. Top-N versus score-weighted portfolios, and the cost of being long-only

A long-only book captures only part of a score's information, and the constraint itself is the main cause.

**Clarke, de Silva & Thorley (2002)**, "Portfolio Constraints and the Fundamental Law of Active Management", *Financial Analysts Journal* 58(5), 48–66.

They extend Grinold's fundamental law with a transfer coefficient (TC): the correlation between risk-adjusted forecasts and risk-adjusted active weights.

```latex
IR = TC \cdot IC \cdot \sqrt{BR}
```

```
IR = TC \cdot IC \cdot \sqrt{BR}
```

- **Sample and method.** Monte Carlo simulation, plus S&P 500 case studies using the Barra optimizer and synthetic forecasts with IC = 0.067.
- **Findings.**
  - The author digest says constrained managers typically see TC of 0.3 to 0.8, so performance is only that fraction of what the original law predicts.
  - Table 1, at 5% tracking error: TC is 0.98 unconstrained, 0.58 long-only, and 0.47 long-only plus cap-neutral. At 8% tracking error those fall to 0.48 and 0.37; at 2% they are 0.73 and 0.67.
  - Long-only lowers TC more than any other single constraint, except possibly tight turnover limits (a 25% turnover cap gives 0.49). Only 89 of the 500 stocks are held in the long-only case.
  - Long-only creates an unintended small-cap bias. Adding market-cap neutrality to fix it pushes the active bets into large caps.
  - With TC = 0.3, only 9% of the variation in realized active return comes from the signal. The other 91% is noise from the constraints.
- **Effect on after-cost returns.** This is not a cost study. Before costs, a long-only portfolio keeps only a fraction of the score's potential IR.
- **Out of sample.** This is a mathematical identity, not an anomaly, so it does not decay.

**Clarke, de Silva & Sapra (2004)**, "Toward More Information-Efficient Portfolios", *Journal of Portfolio Management* 31(1), 54–63.

- **Sample and method.** S&P 500 stocks, a value signal, 4% ex-ante tracking error, beta-neutral. Constraints are removed one at a time.
- **Findings** (from the CFA Institute digest of the paper):
  - TC is 0.332 with all constraints in place.
  - Removing cap neutrality lifts TC to 0.471. Removing long-only lifts it to 0.678.
  - Relaxing position limits slightly *lowered* TC, to 0.298.
  - Even modest shorting (110/10 at low tracking error, 150/50 above 3%) captures most of the gain.

**What this means for this setup.**

- S&P 400 names have zero weight in SPY. They can only be overweighted, so negative information about them is unusable.
- For S&P 500 names, the largest possible underweight is the stock's own SPY weight, which is small for most of them.
- The practical lever is breadth: many names with moderate tilts rather than a few large bets.
- An equal-weight top decile is a crude long-only tilt. It works reasonably when the score is roughly linear in expected return. It wastes information when the score's power sits in the tails or differs by sector.

**Top-N, score-tilted and optimized portfolios compared.**

- **Top-N equal-weight.** Simple, transparent and robust to estimation error. The costs are cliff effects at the cutoff, which raise turnover; a size bet against SPY; and high tracking error.
- **Score-tilted** (for example benchmark weight × (1 + k·z), floored at zero). Keeps a higher TC at a given tracking error, and weights move smoothly instead of jumping at a cutoff.
- **Fully optimized (Grinold–Kahn).** Best in theory, but only as good as the risk model. The no-short constraint itself helps regularize the optimizer (§5).
- **Evidence gap.** I found no peer-reviewed study that races top-N against score-tilted weighting on S&P 500/400 after costs. The ranking above is inferred. Treat it as **mixed** evidence and test it in your own backtest.

## 2. Matching rebalancing frequency to signal decay

Trade each part of the score only as fast as its information decays.

**Jegadeesh & Titman (1993)**, "Returns to Buying Winners and Selling Losers", *Journal of Finance* 48(1), 65–91.

- **Sample and method.** NYSE and AMEX stocks, 1965–1989; formation and holding periods of 3–12 months; overlapping monthly cohorts.
- **Findings.**
  - Momentum strategies earn significant returns over 3- to 12-month holding periods.
  - The 6-month/6-month strategy "realizes a compounded excess return of 12.01% per year on average" (Conclusions).
  - Part of the first-year return dissipates over the next two years.
- **Out of sample.** Momentum is among the themes that replicate (Jensen, Kelly & Pedersen 2023).
- **Lesson.** Overlapping cohorts are a turnover-control device as much as a research design.

**Gârleanu & Pedersen (2013)**, "Dynamic Trading with Predictable Returns and Transaction Costs", *Journal of Finance* 68(6), 2309–2340 (NBER WP 15205, 2009).

- **Model.** The optimal policy is to "aim in front of the target and trade partially toward the current aim". Signals that decay more slowly get more weight in the aim portfolio.
- **Rule.** Equation 10 of the NBER version, where a/λ is the trading rate: the fraction of the gap closed each period.

```latex
x_t = x_{t-1} + \frac{a}{\lambda}\left(\text{aim}_t - x_{t-1}\right)
```

```
x_t = x_{t-1} + \frac{a}{\lambda}\left(\text{aim}_t - x_{t-1}\right)
```

- **Application and effect.** 15 liquid commodity futures, predicted by returns over the past five days, 12 months and five years.
  - The optimal portfolio "performs the best net of transaction costs among all the strategies that we consider".
  - Its net Sharpe ratio is "about 20% better" than that of the best static strategy (NBER paper text).
- **For a monthly stock score.** Give fast-decaying parts (short-term reversal, revision momentum) little weight unless they are cheap to trade. Slow parts (value, profitability, quality, investment) can be traded slowly with little lost alpha.

**Turnover by style.**

- Frazzini, Israel & Moskowitz (2012 version, in sample 1998–2011):
  - Momentum (UMD) has "an annual drag of 3.51 percent per year from trading costs, due to its 127% turnover".
  - Short-term reversal has "the largest trading costs of 6.75 percent per year, due to its 305% turnover per month". Turnover units are as the paper states them.
  - Value and momentum are more scalable than size, and short-term reversal is the most constrained by trading costs.
- **Rule of thumb.** A value/quality-dominated blend is well served by monthly scoring with banded trading. A momentum-heavy score re-sorted every month is where costs bite.

## 3. Realistic transaction costs in US large and mid caps

For S&P 500/400 names traded today, realistic one-way costs are around 5–20 bps. Turnover decides whether that matters.

**Frazzini, Israel & Moskowitz.** "Trading Costs of Asset Pricing Anomalies" (SSRN 2294498, 2012; draft of Oct 2015) and "Trading Costs" (SSRN 3229719, 2018).

- **Sample.**
  - 2012 version: about $1 trillion of live trades in 19 developed markets, 1998–2011.
  - 2015 draft: August 1998 to September 2013.
  - 2018 version: $1.7 trillion, 21 markets, 19 years.
- **Method.** Market impact (MI) measured from the arrival price, and implementation shortfall (IS).
- **Findings** (2015 draft, Table II, unless noted):
  - Mean MI is 11.25 bps and mean IS 11.89 bps. Medians are 7.36 and 9.42 bps.
  - Dollar-weighted means are 17.06 (MI) and 18.34 (IS) bps.
  - Large-cap trades average 10.25 bps, small-cap trades 21 bps.
  - Long-only trades average about 15.5 bps against 9.3 bps for long-short. On a dollar-weighted basis, long-short costs about the same or slightly more.
  - "Most (around 70%) of the initial price impact" is permanent (2012 version). The report's 85% was wrong.
- **Effect.**
  - Real costs are "an order of magnitude smaller than previous studies suggest" (2018 abstract).
  - A cost-optimized SMB portfolio incurs 21 bps of trading costs a year against 99 bps for the standard one. It beats the standard SMB by 128 bps a year after costs (2012 version, Table VIII; $100 million starting NAV, 1980–2011).
- **Caveat.**
  - These are costs for a patient, algorithmic institutional trader.
  - A small retail account has negligible market impact but still pays part of the spread.
  - For US stocks, payment for order flow is small and retail trades get meaningful price improvement (Ernst & Spatt 2022, "Payment for Order Flow and Asset Choice", NBER WP 29883).

**Novy-Marx & Velikov (2016)**, "A Taxonomy of Anomalies and Their Trading Costs", *Review of Financial Studies* 29(1), 104–147 (NBER WP 20721).

- **Sample.** Twenty-three anomalies, July 1963 to December 2012 (NBER version, Appendix A.1). Some use July 1973 onward.
- **Findings** (from the abstract):
  - A buy/hold spread is "the most effective cost mitigation technique".
  - Most anomalies with less than 50% one-sided monthly turnover keep significant net spreads when designed to mitigate costs. Few with higher turnover do.
  - Size, value and profitability have the greatest capacity.
  - "Transaction costs always reduce strategy profitability, increasing data-snooping concerns."

**Chen & Velikov (2023)**, "Zeroing In on the Expected Returns of Anomalies", *Journal of Financial and Quantitative Analysis* 58(3), 968–1004.

- **Sample and method.** 204 long-short anomalies, with effective spreads, post-publication decay and the post-2005 trading era.
- **Findings.**
  - The average anomaly's expected return, net of all three effects, is 4 bps a month.
  - The strongest net at best 10 bps after controlling for data mining. Combinations net about 20 bps.
  - Post-publication gross returns of about 28 bps a month are wiped out by spreads. Two-sided turnover is about 40% and the average spread paid about 85 bps.
  - Cost mitigation cut turnover 59% in sample but leaves only 9 bps a month after publication.
  - Price impact is not even included.
- **Interpretation.** The most pessimistic credible prior for a new score.

**Korajczyk & Sadka (2004)**, "Are Momentum Profits Robust to Trading Costs?", *Journal of Finance* 59(3), 1039–1082.

- Equal-weighted momentum performs best before costs and worst after.
- Value- and liquidity-weighted versions survive until roughly $4.5–5 billion is invested.

**Estimators.** Hasbrouck (2009), *Journal of Finance* 64(3), 1445–1477, estimates effective costs from daily closes with a Gibbs sampler. It correlates 0.965 with the transaction-level estimate. Lesmond, Ogden & Trzcinka (1999), *Review of Financial Studies* 12(5), 1113–1141, estimate costs from the frequency of zero returns.

**Why the estimates disagree.**

- Universe: academic samples include small and micro caps.
- Execution: patient algorithms versus crossing the spread.
- Era: spreads collapsed after decimalization and electronic market-making. Chen & Velikov's post-2005 split shows this directly.

Use institutional-style numbers for S&P 500/400 today, and higher, era-specific costs for backtest years before about 2005.

**Cost arithmetic.** With one-sided monthly turnover τ and one-way cost c:

```latex
\text{Annual drag} \approx 12 \times 2 \times \tau \times c
```

```
\text{Annual drag} \approx 12 \times 2 \times \tau \times c
```

| One-sided monthly turnover τ | One-way cost c | Annual drag |
| --- | --- | --- |
| 30% | 10 bps | 72 bps |
| 60% (re-sorted, momentum-heavy top decile) | 15 bps | 216 bps |

## 4. Turnover control: buffering, partial rebalancing, composite scores

Banding and trading several signals as one score are the cheapest, most robust savings available.

- **Buy/hold spreads (banding).** For example, buy on entering the top 10% but sell only on leaving the top 20%. This is the most effective simple technique in Novy-Marx & Velikov (2016). Stocks just outside the buy line still have above-average expected returns.
- **Partial trading toward a target.**
  - It is optimal under quadratic impact costs (Gârleanu & Pedersen 2013).
  - With proportional costs, investors "accommodate large transaction costs by drastically reducing the frequency and volume of trade" (Constantinides 1986, "Capital Market Equilibrium with Transaction Costs", *Journal of Political Economy* 94(4), 842–862).
  - Banding is one practical way to do that. Its value is shown empirically by Novy-Marx & Velikov.
- **Composite scores net out trades.** DeMiguel, Martín-Utrera, Nogales & Uppal (2020), "A Transaction-Cost Perspective on the Multitude of Firm Characteristics", *Review of Financial Studies* 33(5), 2180–2222.
  - Transaction costs *raise* the number of jointly significant characteristics from 6 to 15, because the trades needed by different characteristics often cancel out.
  - So one composite score is cheaper to trade than separate single-factor bots.
- **Out of sample.** These are mechanical cost savings. The best band width is sample-specific: choose it by cross-validation, not by maximizing backtest Sharpe.

## 5. Position and sector limits

Use moderate caps rather than strict neutrality. They protect against estimation error at a small cost in transfer coefficient.

**Jagannathan & Ma (2003)**, "Risk Reduction in Large Portfolios: Why Imposing the Wrong Constraints Helps", *Journal of Finance* 58(4), 1651–1683.

- **Sample and method.** US stocks; minimum-variance portfolios built from different covariance estimators.
- **Findings.** Banning short sales can reduce the risk of estimated optimal portfolios even when the constraint is "wrong". With the ban in place, the plain sample covariance matrix does as well as factor-model, shrinkage and daily-data estimators.
- **Implication.** If you optimize, long-only plus caps protects against estimation error, even though it lowers TC (§1).

**Sector-neutral versus unconstrained.**

- Sector bands remove unintended industry bets and lower tracking error against SPY.
- They also lower TC whenever part of the score's skill lies *between* sectors. In Clarke, de Silva & Sapra (2004), removing both industry and sector constraints lifted TC from 0.332 to 0.422, much less than removing long-only did.
- I found no peer-reviewed head-to-head on S&P 500/400, so the evidence is **mixed / practitioner-based**.
- **Suggested starting point** (judgement, not from a paper): sector bands of ±5–10 points against SPY and a 2–5% single-name cap. Report results with and without, as a robustness check rather than a tuning knob.

**Concentration.** The fundamental law favours breadth. For an explainable score with modest IC, 50–100 names from about 900 candidates is a reasonable range to test.

## 6. Volatility targeting and volatility-managed portfolios

Volatility targeting reliably cuts tail risk. Its effect on after-cost returns is genuinely contested, and for single factors it mostly fails out of sample.

**Moreira & Muir (2017)**, "Volatility-Managed Portfolios", *Journal of Finance* 72(4), 1611–1644 (NBER WP 22208).

- **Method.** Returns are scaled by the inverse of last month's realized variance.

```latex
f^{\sigma}_{t+1} = \frac{c}{\hat{\sigma}^2_t} f_{t+1}
```

```
f^{\sigma}_{t+1} = \frac{c}{\hat{\sigma}^2_t} f_{t+1}
```

- **Findings.** For the market, value, momentum, profitability, ROE and investment factors and the currency carry trade, the managed versions produce "large alphas" and "substantially increase factor Sharpe ratios" (NBER abstract). The published version's nine factors also include BAB (per DeMiguel et al. 2024).

**Cederburg, O'Doherty, Wang & Yan (2020)**, "On the Performance of Volatility-Managed Portfolios", *Journal of Financial Economics* 138(1), 95–117.

- **Sample and method.** 103 equity strategies (9 factors and 94 anomalies), tested as real-time investments.
- **Findings.**
  - The managed versions win in 53 cases and the originals in 50. Only 8 differences favouring management are significant, mostly momentum.
  - Out-of-sample versions of the spanning-regression strategies "generally earn lower certainty equivalent returns and Sharpe ratios" than the unmanaged portfolios. The cause is structural instability.
  - For the market factor, the real-time combination strategy's out-of-sample Sharpe ratio is 0.42 against 0.46 unmanaged (Table 5, Panel A).

**Barroso & Detzel (2021)**, "Do Limits to Arbitrage Explain the Benefits of Volatility-Managed Portfolios?", *Journal of Financial Economics* 140(3), 744–767.

- After costs, managing factors other than the market "generally produces zero abnormal returns and significantly reduces Sharpe ratios", even with six cost-mitigation methods.
- The managed *market* portfolio's abnormal returns are "robust to transaction costs", but appear only when sentiment is high.

**Liu, Tang & Zhou (2019)**, "Volatility-Managed Portfolio: Does It Really Work?", *Journal of Portfolio Management* 46(1), 38–51.

- Timing volatility for the aggregate market suffers from look-ahead bias.
- After correcting it, maximum drawdowns are 68–93% in almost all cases, and the strategy beats the market only during the financial crisis.

**DeMiguel, Martín-Utrera & Uppal (2024)**, "A Multifactor Perspective on Volatility-Managed Portfolios", *Journal of Finance* 79(6), 3859–3891.

- They agree single-factor versions fail out of sample and after costs.
- A conditional multifactor portfolio, whose factor weights fall as market volatility rises, has an out-of-sample net Sharpe ratio of 1.062 against 0.940 for the unconditional version (1977–2020, p = 0.006).
- This is a long-short factor result, not a long-only stock book.

**Harvey, Hoyle, Korgaonkar, Rattray, Sargaison & Van Hemert (2018)**, "The Impact of Volatility Targeting", *Journal of Portfolio Management* 45(1), 14–33.

- **Sample.** 60+ assets, daily data from as early as 1926, 10% volatility target.
- **Findings.**
  - Sharpe ratios improve only for risk assets (equities, credit), which they link to the leverage effect. US equities rose from 0.40 to 0.48–0.51 over 1927–2017.
  - The effect is negligible for bonds, currencies and commodities.
  - Volatility targeting "consistently reduces the likelihood of extreme returns" and the volatility of volatility. For US equities vol of vol falls from 4.6% to 1.8% (Exhibit 6).

**Barroso & Santa-Clara (2015)**, "Momentum Has Its Moments", *Journal of Financial Economics* 116(1), 111–120.

- **Method.** Momentum scaled to a 12% volatility target using six months of daily realized variance, 1927–2011.
- **Findings.**
  - Sharpe ratio rises from 0.53 to 0.97.
  - Excess kurtosis falls from 18.24 to 2.68.
  - The worst month improves from −78.96% to −28.40%, and maximum drawdown from −96.69% to −45.20%.
  - The result holds in subsamples and international data.
- **Relevance.** The most robust volatility-management result, but it concerns a long-short momentum factor's crashes, not a long-only stock book.

**Where they disagree.** Two questions are split:

- In-sample spanning alphas (Moreira–Muir) against real-time, after-cost tests (Cederburg et al.; Barroso–Detzel).
- For the market itself: modest Sharpe gains (Harvey et al.; Barroso–Detzel) against look-ahead and drawdown problems (Liu–Tang–Zhou).

Both sides agree that volatility targeting smooths risk, and that it helps most for crash-prone momentum. For a long-only book judged against SPY, cutting exposure in high volatility mainly adds benchmark-relative timing risk. It gives up return in the sharp rebounds that often follow volatility spikes.

## 7. Trend-following at the index level (50/200-day, 10-month SMA)

Single-index moving-average rules reliably cut drawdowns. Evidence that they raise after-cost, after-tax return against buy-and-hold is mixed at best.

**Brock, Lakonishok & LeBaron (1992)**, "Simple Technical Trading Rules and the Stochastic Properties of Stock Returns", *Journal of Finance* 47(5), 1731–1764.

- **Sample and method.** Dow Jones index 1897–1986; moving-average and trading-range-break rules; bootstrap tests against four null models.
- **Findings.**
  - "Strong support for the technical strategies".
  - With the variable-length moving-average rules, the market rose at about 12% a year after buy signals and fell about 7% a year after sell signals.
- **Limits.** In sample and with no transaction costs. The Dow series excludes dividends.

**Sullivan, Timmermann & White (1999)**, "Data-Snooping, Technical Trading Rule Performance, and the Bootstrap", *Journal of Finance* 54(5), 1647–1691.

- They expand BLL's 26 rules to 7,846 and apply White's Reality Check to 100 years of Dow data.
- In the 1987–1996 out-of-sample period, "the superior performance of the best technical trading rule is not repeated".
  - Reality Check p-values are 0.341 for the full universe and 0.154 for BLL's 26 rules.
  - The best rule chosen at the end of 1986 earned 2.8% a year (nominal p = 0.322).
- LeBaron's working paper "The Stability of Moving Average Technical Trading Rules on the Dow Jones Index" (1999) finds the gap between buy-period and sell-period mean returns changed dramatically in the last 10 years of the sample.

**Zakamulin** forward tests (author's Alpha Architect series, Part 7, 2017; a secondary summary by the author).

- **Sample and method.** S&P 500 monthly 1926–2015, out of sample from 1950, 0.25% one-way costs.
- **Findings.**
  - Standard deviation falls by about 1/3 and maximum drawdown by about 1/2.
  - Over the 65-year out-of-sample period, "the cumulative return to the trend following strategy is slightly less than that of the buy-and-hold strategy".
  - The crossover rule's Sharpe ratio is 0.60 against 0.50 for buy-and-hold. No rule is significantly better; the median p-value is about 25%.
  - The p-value swings from about 0% to almost 100% depending on the in-sample/out-of-sample split.
- **Theory.** Zakamulin & Giner, "Optimal Trend-Following With Transaction Costs" (SSRN 4282126, 2022; *International Review of Financial Analysis*, 2023), show the optimal rule under costs resembles the simple moving-average crossover.

**Glabadanidis (2015)**, "Market Timing With Moving Averages", *International Review of Finance* 15(3), 387–425 (counter-evidence).

- **Sample.** US decile portfolios, seven international markets and about 18,000 US stocks, monthly.
- **Findings.** Moving-average timing earns risk-adjusted returns of 3–7% a year after costs, with payoffs resembling a protective put.
- **Caveat.** The abstract says performance is driven largely by return volatility, so expect less on a low-volatility large-cap index (my inference).

**Faber (2007)**, "A Quantitative Approach to Tactical Asset Allocation", *Journal of Wealth Management* (Spring 2007; SSRN 962461).

- **Rule.** A 10-month SMA on US equities from 1900 and on five asset classes from 1973.
- **Findings.** "Equity-like returns with bond-like volatility and drawdown".
- **Out of sample.** The 2013 update reports the five-asset model beat buy-and-hold by over 2 points a year in 2006–2012, though it outperformed in only three of the seven years. The tests exclude taxes, commissions and slippage.

**Diversified futures trend-following is a different animal.**

- Moskowitz, Ooi & Pedersen (2012), "Time Series Momentum", *Journal of Financial Economics* 104(2), 228–250: significant time-series momentum in all 58 liquid futures, persisting 1–12 months and performing best in extreme markets.
- Hurst, Ooi & Pedersen (2017), "A Century of Evidence on Trend-Following Investing", *Journal of Portfolio Management* 44(1), 15–29: 67 markets, 1880–2016, consistently profitable after simulated costs and 2/20 fees.
- In the 10 largest drawdowns of a 60/40 portfolio, the strategy had positive returns in 8 (Hurst et al., Exhibit 6).
- Their Sharpe ratios come from diversifying across dozens of markets and from going short. A single long/flat equity filter has neither.

**Siegel.** Jeremy Siegel's *Stocks for the Long Run* has a chapter on technical analysis and trend investing (ch. 17, per its Library of Congress record). I couldn't confirm its results from a legitimate primary source, so none are used here (see the final section). In taxable accounts every exit realizes gains, a drag none of these studies capture.

**Where they disagree.** Diversified trend-following has strong century-long evidence. Single-index rules have strong evidence for smaller drawdowns, but mixed evidence for higher risk-adjusted return:

- Zakamulin finds the gain not significant and dependent on the sample split.
- Glabadanidis and Faber's update are positive.
- None of the evidence accounts for taxes.

## 8. Standard errors of Sharpe ratios

Five years of monthly data can't tell a Sharpe of 0.6 from zero, or from SPY.

**Lo (2002)**, "The Statistics of Sharpe Ratios", *Financial Analysts Journal* 58(4), 36–52.

Under IID normal returns, the standard error of the per-period Sharpe estimate is:

```latex
SE(\widehat{SR}) \approx \sqrt{\frac{1 + \tfrac{1}{2}\widehat{SR}^2}{T}}
```

```
SE(\widehat{SR}) \approx \sqrt{\frac{1 + \tfrac{1}{2}\widehat{SR}^2}{T}}
```

With serial correlation, a monthly Sharpe can't simply be multiplied by √12. The q-period scale factor is:

```latex
SR(q) = \eta(q)\,SR, \qquad \eta(q) = \frac{q}{\sqrt{q + 2\sum_{k=1}^{q-1}(q-k)\rho_k}}
```

```
SR(q) = \eta(q)\,SR, \qquad \eta(q) = \frac{q}{\sqrt{q + 2\sum_{k=1}^{q-1}(q-k)\rho_k}}
```

- **Finding.** Serial correlation can overstate a hedge fund's annual Sharpe "by as much as 65 percent", and rankings "can change dramatically".
- **Worked example (recomputed).**
  - An annualized Sharpe of 0.6 is 0.173 a month.
  - With T = 60, SE ≈ √(1.015/60) ≈ 0.130 a month, about 0.45 annualized.
  - The 95% band is 0.6 ± 1.96 × 0.45, about **−0.3 to 1.5** (corrected from "0 to 1.5").
  - Buy-and-hold Sharpe ratios of about 0.40–0.50 (Harvey et al. 2018; Zakamulin) sit well inside it.

**Non-normal returns.** Adding skewness γ₃ and raw kurtosis γ₄ widens the band when skew is negative and tails are fat:

```latex
SE(\widehat{SR}) \approx \sqrt{\frac{1 - \gamma_3 \widehat{SR} + \frac{\gamma_4 - 1}{4}\widehat{SR}^2}{T}}
```

```
SE(\widehat{SR}) \approx \sqrt{\frac{1 - \gamma_3 \widehat{SR} + \frac{\gamma_4 - 1}{4}\widehat{SR}^2}{T}}
```

- **Source.** Bailey & López de Prado (2012), Eq. 8 and the code in their Appendix A.3, which give this as the asymptotic variance of the estimated Sharpe ratio under non-normal IID returns. It is the same expression as the denominator of their PSR (§9).
- **Attribution.** They attribute the result to Mertens (2002), a University of Basel working paper that I couldn't open (see the final section).
- **General version.** Opdyke (2007), "Comparing Sharpe Ratios: So Where Are the p-Values?", *Journal of Asset Management* 8(5), 308–336. Ledoit & Wolf (2008) note that Opdyke's time-series formula reduces to the IID one.

**Comparing two Sharpe ratios (bot against SPY).**

- Jobson & Korkie (1981), "Performance Hypothesis Testing with the Sharpe and Treynor Measures", *Journal of Finance* 36(4), 889–908, give the classic test.
- Memmel (2003), "Performance Hypothesis Testing with the Sharpe Ratio", *Finance Letters* (SSRN 412588), corrects a typo in it and simplifies it.
- Ledoit & Wolf (2008), "Robust Performance Hypothesis Testing with the Sharpe Ratio", *Journal of Empirical Finance* 15(5), 850–859, show that test fails with heavy tails or time-series dependence. They propose a studentized time-series bootstrap confidence interval for the difference.
- **Use the Ledoit–Wolf test.** The strategy and SPY are highly correlated, and a paired test uses that correlation. That is far more powerful than comparing two separate confidence intervals.
- **Code.** Ledoit's research page lists "programming code" for the paper.

## 9. Deflated Sharpe ratio and multiple testing

The best of 20 skill-less variants will show an annualized Sharpe of about 0.6 over 10 years by luck alone.

**Bailey & López de Prado (2014)**, "The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting, and Non-Normality", *Journal of Portfolio Management* 40(5), 94–107.

The probabilistic Sharpe ratio against a benchmark SR₀:

```latex
\widehat{PSR}(SR_0) = \Phi\!\left(\frac{(\widehat{SR} - SR_0)\sqrt{T-1}}{\sqrt{1 - \hat\gamma_3 \widehat{SR} + \frac{\hat\gamma_4 - 1}{4}\widehat{SR}^2}}\right)
```

```
\widehat{PSR}(SR_0) = \Phi\!\left(\frac{(\widehat{SR} - SR_0)\sqrt{T-1}}{\sqrt{1 - \hat\gamma_3 \widehat{SR} + \frac{\hat\gamma_4 - 1}{4}\widehat{SR}^2}}\right)
```

The DSR sets SR₀ to the expected maximum Sharpe among N skill-less trials. Here V is the variance of Sharpe ratios across trials and γ ≈ 0.5772 is the Euler–Mascheroni constant. The bracket matches Proposition 1 of Bailey et al. (2014, *Notices of the AMS*).

```latex
SR_0 = \sqrt{V}\left[(1-\gamma)\,\Phi^{-1}\!\left(1-\frac{1}{N}\right) + \gamma\,\Phi^{-1}\!\left(1-\frac{1}{N e}\right)\right]
```

```
SR_0 = \sqrt{V}\left[(1-\gamma)\,\Phi^{-1}\!\left(1-\frac{1}{N}\right) + \gamma\,\Phi^{-1}\!\left(1-\frac{1}{N e}\right)\right]
```

**Worked example (recomputed).**

- N = 20 gives a bracket of 0.423 × 1.645 + 0.577 × 2.09 ≈ 1.90.
- With 10 years of monthly data, the cross-trial standard deviation of annualized Sharpe under the null is about 1/√10 ≈ 0.32.
- So the expected best is about 0.60.
- Correlated variants count as fewer trials: cluster them before counting N.

**Bailey, Borwein, López de Prado & Zhu.**

- "The Probability of Backtest Overfitting", *Journal of Computational Finance* 20(4), 39–69 (April 2017; first published September 2016). Combinatorially symmetric cross-validation (CSCV) estimates the probability that the in-sample winner is overfit.
- "Pseudo-Mathematics and Financial Charlatanism", *Notices of the AMS* 61(5), 458–471 (2014). With five years of data, testing more than about 45 independent configurations almost guarantees finding an in-sample annualized Sharpe of 1 with an expected out-of-sample Sharpe of zero. With memory in returns, overfitting can make out-of-sample returns *negative*.

**Harvey, Liu & Zhu (2016)**, "…and the Cross-Section of Expected Returns", *Review of Financial Studies* 29(1), 5–68.

- At least 316 factors had been tested (as summarized in Harvey & Liu 2015).
- "A new factor needs to clear a much higher hurdle, with a t-statistic greater than 3.0." The authors argue "most claimed research findings in financial economics are likely false."

**Harvey & Liu (2015)**, "Backtesting", *Journal of Portfolio Management* 42(1), 13–28. This changes the ranked table.

- The common 50% Sharpe haircut is wrong. The right haircut is non-linear: almost always more than 50% when annualized Sharpe is below 0.4, at most 25% when it is above 1.0.
- Example: 20 years of data, Sharpe 0.75 and 200 tests cut the Sharpe by about 60%, to 0.32.

**Harvey & Liu (2020)**, "False (and Missed) Discoveries in Financial Economics", *Journal of Finance* 75(5), 2503–2553. A double bootstrap balances false discoveries against missed ones. They find current methods lack power to detect outperforming managers.

**Bootstrap tests for "is the best of many rules better than a benchmark?"**

- White (2000), "A Reality Check for Data Snooping", *Econometrica* 68(5), 1097–1126.
- Hansen (2005), "A Test for Superior Predictive Ability", *Journal of Business & Economic Statistics* 23(4), 365–380. It is more powerful and less sensitive to poor alternatives.

**Post-publication decay versus replication.**

- **McLean & Pontiff (2016)**, "Does Academic Research Destroy Stock Return Predictability?", *Journal of Finance* 71(1), 5–32.
  - 97 predictors earn 26% less out of sample and 58% less after publication.
  - The 26% is an upper bound on data mining. The other 32% comes from publication-informed trading.
  - Declines are larger for predictors with higher in-sample returns.
- **Hou, Xue & Zhang (2020)**, "Replicating Anomalies", *Review of Financial Studies* 33(5), 2019–2133.
  - With NYSE breakpoints and value weights, 65% of 452 anomalies fail |t| ≥ 1.96, including 96% of trading-frictions anomalies. 82% fail t ≥ 2.78.
  - Replicated anomalies are much smaller than originally reported.
  - Which themes survive is taken from Jensen, Kelly & Pedersen below. The report's claim that HXZ name the survivors is in the final section.
- **Jensen, Kelly & Pedersen (2023)**, "Is There a Replication Crisis in Finance?", *Journal of Finance* 78(5), 2465–2518 (counterpoint).
  - A Bayesian model gives a replication rate of 82.4% (posterior SE 2.8%), based on CAPM alphas rather than raw returns.
  - Factors cluster into 13 themes and work out of sample in 93 countries.
- **Chen & Zimmermann (2020)**, "Publication Bias and the Cross-Section of Stock Returns", *Review of Asset Pricing Studies* 10(2), 249–289.
  - Across 156 published long-short portfolios, bias-adjusted returns are only 12.3% smaller than in-sample returns (SE 1.7 points).
  - That is much smaller than post-publication decay, which suggests mispricing matters.
  - Their review, "Publication Bias in Asset Pricing Research" (arXiv 2209.13623, 2022; Oxford Research Encyclopedia of Economics and Finance, 2023), finds that across three meta-studies the average correction is 10–15% of in-sample returns. It puts the false discovery rate below 10%.
- **Reconciling them.**
  - Most well-known factor themes are real (JKP).
  - They shrink out of sample and after publication (McLean–Pontiff).
  - Many obscure or microcap-driven signals fail value-weighting (HXZ).
  - After costs, little may be left (Chen–Velikov).
  - The S&P 500/400 universe excludes microcaps. That helps robust themes and hurts exotic signals.

## 10. How many years of returns are needed?

At realistic information ratios, telling a strategy apart from SPY takes decades, not months.

**Information-ratio rule of thumb.** The t-statistic of mean active return over Y years is about IR × √Y, so:

```latex
Y \approx \left(\frac{t}{IR}\right)^2
```

```
Y \approx \left(\frac{t}{IR}\right)^2
```

| Annualized IR vs SPY | Years for t = 2 | Years for t = 3 |
| --- | --- | --- |
| 1.0 (exceptional) | 4 | 9 |
| 0.5 (top-quartile manager) | 16 | 36 |
| 0.3 (realistic long-only score after costs) | 44 | 100 |
| 0.2 | 100 | 225 |

**Minimum Track Record Length.** Bailey & López de Prado (2012), "The Sharpe Ratio Efficient Frontier", *Journal of Risk* 15(2), 3–44. MinTRL is the number of observations needed to reject "true Sharpe ≤ SR\*" at confidence 1 − α, with SR in per-observation units:

```latex
\text{MinTRL} = 1 + \left[1 - \hat\gamma_3\,\widehat{SR} + \frac{\hat\gamma_4 - 1}{4}\widehat{SR}^2\right]\left(\frac{Z_{\alpha}}{\widehat{SR} - SR^*}\right)^2
```

```
\text{MinTRL} = 1 + \left[1 - \hat\gamma_3\,\widehat{SR} + \frac{\hat\gamma_4 - 1}{4}\widehat{SR}^2\right]\left(\frac{Z_{\alpha}}{\widehat{SR} - SR^*}\right)^2
```

- **The paper's worked example (corrected).** To show an annualized Sharpe of 2 beats 1 at 95% confidence takes:
  - 2.73 years with daily IID normal returns;
  - 2.83 years with weekly returns;
  - 3.24 years with monthly returns;
  - 4.99 years with monthly returns carrying the HFR hedge-fund index's skew and kurtosis.

  The report had attached the skew/kurtosis case to the 2.73-year figure.
- **For this setup (recomputed).** Take an annualized Sharpe of 0.5 (0.144 a month), normal returns, SR\* = 0 and one-sided 95% (Z = 1.645). Then MinTRL ≈ 1 + 1.010 × (1.645/0.144)² ≈ 132 months, about 11 years. That only shows the Sharpe is positive.
- **Beating SPY is harder.** Showing the strategy beats SPY (SR\* ≈ SPY's Sharpe) is much harder, which is why the IR view (active return over tracking error) is the right lens.

**Power, not just significance.** The formulas above give the horizon at which a true IR would produce t = 2 *on average*. To detect a true IR of 0.5 with 80% power at a two-sided 5% level needs (1.96 + 0.84)² / 0.25 ≈ 31 years. So 16 years is optimistic.

## 11. Why retail trading strategies tend to underperform

Turnover, overconfidence and badly timed flows cost individual investors several percentage points a year.

**Barber & Odean (2000)**, "Trading Is Hazardous to Your Wealth", *Journal of Finance* 55(2), 773–806.

- **Sample.** 66,465 households at a US discount broker, 1991–1996.
- **Findings.**
  - The average household earned 18.7% gross and 16.4% net, against 17.9% for the market, and turned over 75% of its portfolio a year.
  - The highest-turnover quintile (about 21.5% a month) earned 11.4% net. The lowest-turnover quintile earned 18.5%.
- **Mechanism.** Overconfidence.

**Barber & Odean (2001)**, "Boys Will Be Boys: Gender, Overconfidence, and Common Stock Investment", *Quarterly Journal of Economics* 116(1), 261–292. Men traded 45% more than women, and trading cut men's net returns by 2.65 points a year against 1.72 for women.

**Barber, Lee, Liu & Odean (2009)**, "Just How Much Do Individual Investors Lose by Trading?", *Review of Financial Studies* 22(2), 609–632.

- Using all Taiwanese trades, individuals' aggregate portfolio loses 3.8 points a year, almost all from aggressive orders.
- Institutions gain 1.5 points a year.

**Odean (1998)**, "Are Investors Reluctant to Realize Their Losses?", *Journal of Finance* 53(5), 1775–1798.

- 10,000 discount-broker accounts, 1987–1993, show the disposition effect: investors sell winners and hold losers.
- For taxable investments this is suboptimal and lowers after-tax returns.

**Barber, Huang, Odean & Schwarz (2022)**, "Attention-Induced Trading and Returns: Evidence from Robinhood Users", *Journal of Finance* 77(6), 3141–3190. Intense Robinhood buying forecasts negative returns: −4.7% average 20-day abnormal return for the day's top stocks.

**Dichev (2007)**, "What Are Stock Investors' Actual Historical Returns?", *American Economic Review* 97(1), 386–401. Dollar-weighted investor returns are systematically lower than buy-and-hold returns in nearly all major markets, because of the timing of flows.

**Keswani & Stolin (2008)**, "Dollar-Weighted Returns to Stock Investors: A New Look at the Evidence", *Finance Research Letters* 5(4), 228–235 (critique).

- The NYSE/AMEX gap is negative in the last two-thirds of Dichev's period.
- With better data, the UK gap flips from 1.1 to −1.3 points.
- They conclude "Dichev's findings are not robust."

**Ernst & Spatt (2022)**, "Payment for Order Flow and Asset Choice", NBER WP 29883.

- For stocks, payment for order flow is small, and retail trades get meaningful price improvement.
- For single-name options it is large, and retail traders get less price improvement.

DALBAR's investor-return-gap figures are listed in the final section as unverified.

**For this setup.** A rules-based bot avoids overconfidence and the disposition effect only if no human overrides it. The main risks are:

- abandoning or tweaking the strategy after short-run underperformance against SPY, which is a dollar-weighted timing loss;
- trading too often;
- short-term gains taxes in taxable accounts.

## Where the literature disagrees

| Debate | Side A | Side B | Best reading for this setup |
| --- | --- | --- | --- |
| Volatility management of factors | Moreira & Muir 2017: large alphas; DeMiguel et al. 2024: conditional multifactor survives out of sample, net | Cederburg et al. 2020: 53 wins vs 50 losses, fails in real time; Barroso & Detzel 2021: zero after costs | Risk control only; little expected gain for a long-only equity book |
| Volatility timing of the market | Harvey et al. 2018: Sharpe 0.40 to about 0.5; Barroso & Detzel: robust to costs | Liu, Tang & Zhou 2019: look-ahead bias, 68–93% drawdowns | Genuinely unresolved; don't build it into the core strategy |
| Index trend timing | BLL 1992; Glabadanidis 2015 (3–7% risk-adjusted after costs); Faber 2013 update | Sullivan–Timmermann–White 1999; Zakamulin (0.60 vs 0.50 Sharpe, p about 25%, lower cumulative return) | Drawdown cut is real; extra return on SPY alone is not established, and taxes are ignored everywhere |
| Trading costs | Frazzini–Israel–Moskowitz: about 10–11 bps large-cap institutional impact | Novy-Marx–Velikov; Chen–Velikov: spreads eat most anomaly profits | Low costs are realistic for S&P 500/400 today; use academic levels for pre-2005 years and high turnover |
| Anomaly robustness | Jensen–Kelly–Pedersen: 82.4% replicate; Chen–Zimmermann: bias only 12.3% | Hou–Xue–Zhang: 65–82% fail; McLean–Pontiff: −58% after publication | Robust themes exist, but expect live alpha well below backtest |

## Ranked practices for this setup

Ranked by how much each should matter for a long-only, monthly-rebalanced S&P 500 + S&P 400 strategy benchmarked to SPY.

| Rank | Practice | Strength of evidence | Effect on after-cost returns | When it matters |
| --- | --- | --- | --- | --- |
| 1 | Count every variant tried; deflate the winner (DSR, PBO, t ≥ 3 hurdle); haircut by Sharpe level, not a flat 50% | Strong | Avoids deploying a zero-alpha strategy. Haircut is >50% for Sharpe <0.4 and ≤25% above 1.0 (Harvey & Liu 2015); post-publication decay about 58% (McLean & Pontiff) | Always; more as variants pass about 10 |
| 2 | Realistic evaluation horizon (IR-based years; Ledoit–Wolf paired test against SPY) | Strong (mathematical) | No direct return effect; prevents false conclusions from 1–3 years | Every bot-vs-SPY comparison |
| 3 | Turnover control: buy/hold bands, partial trading toward target, one composite score | Strong | Tens to hundreds of bps a year when one-sided monthly turnover is above about 30% | Momentum- or revision-heavy scores; less for value/quality |
| 4 | Realistic, era-dependent cost model | Strong | 72–216+ bps a year in the §3 examples | High turnover, S&P 400 names, pre-2005 backtest years |
| 5 | Match rebalance and holding period to signal decay (overlapping cohorts, slow trading of slow signals) | Strong for the momentum/value contrast; mixed for specific half-lives | Less cost drag with little lost alpha for slow signals | Scores mixing fast and slow parts |
| 6 | Broad score-tilted portfolio rather than narrow top-N | Mixed (theory strong, direct tests sparse) | Higher TC and IR at the same tracking error; smoother turnover | Small N, equal-weighted S&P 400 names, tail-concentrated scores |
| 7 | Position caps and sector bands, not strict neutrality | Mixed | Lower tracking error and estimation risk; small expected-return cost | Scores with strong sector loadings |
| 8 | Volatility targeting of the whole book | Mixed (contested out of sample) | About zero to slightly negative after costs for factors; disputed for the market; lower tail risk | Only if drawdown control is an explicit goal |
| 9 | 50/200-day or 10-month SMA index filter | Mixed for risk-adjusted return, strong for drawdowns | Cumulative return slightly below buy-and-hold in Zakamulin's test; tax drag in taxable accounts | Investors who would otherwise panic-sell; not a source of alpha against SPY |
| 10 | Behavioural discipline (no overrides, low trading, tax awareness) | Strong (retail evidence) | Avoids gaps of 1.5–6.5 points a year (Barber & Odean 2000; Barber et al. 2009) | Live deployment and paper-trading review |

## What this implies for the backtest and the paper-trading bots

The first four items below are judgement calls anchored on the studies above, not results from a single paper.

**1. Cost assumptions.**

- Base case: 5–10 bps one-way for S&P 500 names and 10–20 bps for S&P 400 names from about 2005.
- Double these for 1995–2004, and more before decimalization. Stress-test at 2× base.
- Report gross return, net return and one-sided monthly turnover.
- Above 50% turnover a month you are where Novy-Marx & Velikov find few anomalies survive.

**2. Construction defaults to test.** Pre-register a small grid:

- A score-tilted or top-quintile book of 50–100 names.
- Buy/hold bands, for example buy in the top 15% and hold until a stock leaves the top 30%.
- A 3–5% single-name cap and sector bands of ±5–10 points against SPY.
- Size-aware weights, so the S&P 400 sleeve is not an unintended small-cap bet against SPY.
- Leave volatility targeting and SMA timing out of the core strategy. If you want them, test them as a separate, pre-declared overlay.

**3. Statistical evaluation of the backtest.**

- Use the longest point-in-time history available (ideally 20+ years), with a final untouched holdout.
- Report:
  - the IR against SPY with its t-statistic;
  - the Ledoit–Wolf p-value for Sharpe(strategy) − Sharpe(SPY);
  - the DSR, with N = the effective number of variants tried.
- Log every variant, including abandoned ones. With N about 20 over about 10 years, a backtest Sharpe below roughly 0.6–0.7 is consistent with luck.

**4. How long the paper-trading bots must run.**

- **Paper trading can't validate alpha on any practical horizon.** At IR 0.3–0.5, separating a bot from SPY at t = 2 takes 16–44 years (about 31 years for 80% power at IR 0.5).
- **Run them for 6–12 months as an implementation test.** Check that live holdings and trades match the backtest engine for the same dates. Measure realized slippage against the cost model, and confirm turnover and tracking error are as predicted.
- **Pre-register kill rules based on tracking error, not returns.** For example, investigate if cumulative active return falls below −2 × TE × √(years). At 5% tracking error that is about −10% after one year or −14% after two. Don't stop a bot just for lagging SPY by less than that.

**5. Adjust expectations for the number of bots.**

- With many bots in parallel, the best one after a year is mostly the luckiest. Apply the same expected-maximum SR₀ logic to them as to backtests.
- Prefer one composite score to many single-factor bots. Trades net out, which lowers costs (DeMiguel et al. 2020), and N is smaller.

## Caveats

- **Unverified items.** Five remain, listed in the final section. No conclusion in this report rests on them alone.
- **Mostly long-short evidence.** Most anomaly and cost evidence comes from long-short, all-cap US portfolios. Long-only large/mid-cap books capture less of the gross premium (lower TC) but pay less per trade. Measure the net effect in your own backtest.
- **Stationarity.** The years-needed and MinTRL formulas assume stationary returns. Crowding and post-publication decay make historical IRs upward-biased estimates of future IRs, which lengthens the required horizon further.

## References and verification status

58 of 60 references are verified against a record opened on 4 Dec 2026, and none were found to be invented. *Real* means the title, first author and year match the linked record. *Supported* means the report's claims match the source text I saw. "Was UNVERIFIED" marks entries the original report couldn't check. "Added" marks sources added during checking.

| # | Reference (linked to record) | Used in | Real | Supported | Note |
| --- | --- | --- | --- | --- | --- |
| 1 | [Clarke, de Silva & Thorley 2002, FAJ 58(5) 48–66](https://ideas.repec.org/a/taf/ufajxx/v58y2002i5p48-66.html); [paper](https://www.researchgate.net/publication/228182902_Portfolio_Constraints_and_the_Fundamental_Law_of_Active_Management) | §1 | verified | supported | TC values confirmed in Table 1; "0.3 to 0.8" is in the author digest |
| 2 | [Clarke, de Silva & Sapra 2004, JPM 31(1) 54–63](https://www.hillsdaleinv.com/research/toward-more-information-efficient-portfolios) | §1, §5 | verified | supported | Contents checked via the CFA Digest summary |
| 3 | [Jegadeesh & Titman 1993, JF 48(1) 65–91](https://ideas.repec.org/a/bla/jfinan/v48y1993i1p65-91.html); [paper](https://www.bauer.uh.edu/rsusmel/phd/jegadeesh-titman93.pdf) | §2 | verified | supported | 12.01% confirmed in the Conclusions |
| 4 | [Gârleanu & Pedersen 2013, JF 68(6) 2309–2340](https://ideas.repec.org/a/bla/jfinan/v68y2013i6p2309-2340.html); [NBER w15205](https://www.nber.org/system/files/working_papers/w15205/w15205.pdf) | §2, §4 | verified | supported | Eq. 10, 15 futures, "best net" and "about 20% better" confirmed in the paper text |
| 5 | [Frazzini, Israel & Moskowitz, Trading Costs of Asset Pricing Anomalies (2012)](https://pages.stern.nyu.edu/~afrazzin/pdf/Trading%20Cost%20of%20Asset%20Pricing%20Anomalies%20-%20Frazzini,%20Israel%20and%20Moskowitz.pdf); [2015 draft](https://spinup-000d1a-wp-offload-media.s3.amazonaws.com/faculty/wp-content/uploads/sites/3/2021/08/Trading-Cost-of-Asset-Pricing-Anomalies.pdf) | §2, §3 | verified | supported after correction | "85% permanent" corrected to about 70%; drags and 128 bps confirmed |
| 6 | [Frazzini, Israel & Moskowitz, Trading Costs, SSRN 3229719 (2018)](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3229719) | §3 | verified | supported |  |
| 7 | [Novy-Marx & Velikov 2016, RFS 29(1) 104–147](https://ideas.repec.org/a/oup/rfinst/v29y2016i1p104-147..html); [NBER w20721](https://www.nber.org/system/files/working_papers/w20721/w20721.pdf) | §3, §4 | verified | supported | 23 anomalies, 1963–2012 (NBER version) |
| 8 | [Chen & Velikov 2023, JFQA 58(3) 968–1004](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/945133D5A3ECEEAF466AEE91551FD225/S0022109022000874a.pdf/zeroing-in-on-the-expected-returns-of-anomalies.pdf) | §3 | verified | supported after correction | "−50 to −300 bps" removed |
| 9 | [DeMiguel, Martín-Utrera, Nogales & Uppal 2020, RFS 33(5) 2180–2222](https://ideas.repec.org/a/oup/rfinst/v33y2020i5p2180-2222..html) | §4 | verified | supported |  |
| 10 | [Constantinides 1986, JPE 94(4) 842–862](https://ideas.repec.org/a/ucp/jpolec/v94y1986i4p842-62.html) | §4 | verified (added) | supported | Replaces an unsourced no-trade-band claim |
| 11 | [Jagannathan & Ma 2003, JF 58(4) 1651–1683](https://ideas.repec.org/a/bla/jfinan/v58y2003i4p1651-1683.html) | §5 | verified | supported |  |
| 12 | [Moreira & Muir 2017, JF 72(4) 1611–1644](https://ideas.repec.org/a/bla/jfinan/v72y2017i4p1611-1644.html); [NBER w22208](https://www.nber.org/papers/w22208) | §6 | verified | supported |  |
| 13 | [Cederburg, O'Doherty, Wang & Yan 2020, JFE 138(1) 95–117](https://www.lehigh.edu/~xuy219/research/COWY.pdf) | §6 | verified | supported | Market 0.42 vs 0.46 confirmed in Table 5 |
| 14 | [Barroso & Detzel 2021, JFE 140(3) 744–767](https://ideas.repec.org/a/eee/jfinec/v140y2021i3p744-767.html) | §6 | verified | supported after correction | Wording corrected |
| 15 | [DeMiguel, Martín-Utrera & Uppal 2024, JF 79(6) 3859–3891](https://onlinelibrary.wiley.com/doi/full/10.1111/jofi.13395) | §6 | verified | supported | Updated from the 2022 conference version |
| 16 | [Harvey et al. 2018, JPM 45(1) 14–33](https://people.duke.edu/~charvey/Research/Published_Papers/P135_The_impact_of.pdf) | §6 | verified | supported | Vol of vol 4.6% → 1.8% confirmed (Exhibit 6) |
| 17 | [Barroso & Santa-Clara 2015, JFE 116(1) 111–120](https://ideas.repec.org/a/eee/jfinec/v116y2015i1p111-120.html) | §6 | verified | supported |  |
| 18 | [Liu, Tang & Zhou 2019, JPM 46(1) 38–51](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3283395) | §6 | verified (was UNVERIFIED) | supported |  |
| 19 | [Brock, Lakonishok & LeBaron 1992, JF 47(5) 1731–1764](https://repec.udesa.edu.ar/pub/Finanzas/Journals/Journal%20of%20Finance/47/5/2328994.pdf) | §7 | verified | supported | 12% / −7% confirmed |
| 20 | [Sullivan, Timmermann & White 1999, JF 54(5) 1647–1691](https://repec.udesa.edu.ar/pub/Finanzas/Journals/Journal%20of%20Finance/54/5/222500.pdf) | §7 | verified | supported | Out-of-sample quote and p-values confirmed |
| 21 | [LeBaron 1999, working paper](https://www.researchgate.net/publication/228316669_The_Stability_of_Moving_Average_Technical_Trading_Rules_on_the_Dow_Jones_Index) | §7 | verified (preprint) | supported | Paraphrased |
| 22 | [Zakamulin 2017, Alpha Architect, Part 7](https://alphaarchitect.com/trend-following-valeriy-zakamulin-trading-sp-500-index-part-7/) | §7 | verified (author's blog) | supported |  |
| 23 | [Zakamulin & Giner, SSRN 4282126](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4282126); [IRFA 2023](https://doi.org/10.1016/j.irfa.2023.102928) | §7 | verified | supported |  |
| 24 | [Faber 2007, J. Wealth Management, Spring 2007](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=962461); [2013 update](https://mebfaber.com/wp-content/uploads/2016/05/SSRN-id962461.pdf) | §7 | verified | supported | Volume and pages (9(4) 69–79) unverified: see final section |
| 25 | [Glabadanidis 2015, IRF 15(3) 387–425](https://ideas.repec.org/a/bla/irvfin/v15y2015i3p387-425.html) | §7 | verified (was UNVERIFIED) | supported |  |
| 26 | [Moskowitz, Ooi & Pedersen 2012, JFE 104(2) 228–250](https://ideas.repec.org/a/eee/jfinec/v104y2012i2p228-250.html) | §7 | verified | supported |  |
| 27 | [Hurst, Ooi & Pedersen 2017, JPM 44(1) 15–29](https://www.aqr.com/-/media/AQR/Documents/Insights/Journal-Article/AQR-JPM-Fall-2017.pdf) | §7 | verified | supported | 8 of 10 drawdowns confirmed (Exhibit 6) |
| 28 | [Siegel, Stocks for the Long Run (LoC record)](https://catdir.loc.gov/catdir/toc/ecip082/2007042478.html) | §7 | verified (book exists; was UNVERIFIED) | **unverified** | Results not confirmed: see final section |
| 29 | [Lo 2002, FAJ 58(4) 36–52](https://ideas.repec.org/a/taf/ufajxx/v58y2002i4p36-52.html) | §8 | verified | supported |  |
| 30 | Mertens 2002, University of Basel working paper | §8 | **unverified** | — | See final section; formula sourced to Bailey & López de Prado 2012 instead |
| 31 | [Opdyke 2007, J. Asset Management 8(5) 308–336](https://ideas.repec.org/a/pal/assmgt/v8y2007i5d10.1057_palgrave.jam.2250084.html) | §8 | verified (was UNVERIFIED) | supported |  |
| 32 | [Jobson & Korkie 1981, JF 36(4) 889–908](https://ideas.repec.org/a/bla/jfinan/v36y1981i4p889-908.html) | §8 | verified | supported |  |
| 33 | [Memmel 2003, Finance Letters (SSRN 412588)](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=412588) | §8 | verified (was UNVERIFIED) | supported |  |
| 34 | [Ledoit & Wolf 2008, J. Empirical Finance 15(5) 850–859](https://ideas.repec.org/a/eee/empfin/v15y2008i5p850-859.html); [code listing](http://ledoit.net/research.htm) | §8 | verified | supported | Code listed on Ledoit's page |
| 35 | [Bailey & López de Prado 2014, JPM 40(5) 94–107](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551) | §9 | verified | supported |  |
| 36 | [Bailey, Borwein, López de Prado & Zhu, J. Computational Finance 20(4) 39–69](https://www.risk.net/journal-of-computational-finance/2471206/the-probability-of-backtest-overfitting) | §9 | verified | supported | April 2017 issue, online Sept 2016 |
| 37 | [Bailey, Borwein, López de Prado & Zhu 2014, Notices AMS 61(5) 458–471](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2308659) | §9 | verified (was UNVERIFIED) | supported |  |
| 38 | [Harvey, Liu & Zhu 2016, RFS 29(1) 5–68](https://ideas.repec.org/a/oup/rfinst/v29y2016i1p5-68..html) | §9 | verified | supported |  |
| 39 | [Harvey & Liu 2020, JF 75(5) 2503–2553](https://ideas.repec.org/a/bla/jfinan/v75y2020i5p2503-2553.html) | §9 | verified | supported |  |
| 40 | [Harvey & Liu 2015, Backtesting, JPM 42(1) 13–28](https://people.duke.edu/~charvey/Research/Published_Papers/P120_Backtesting.PDF) | §9, ranked table | verified (was UNVERIFIED) | supported |  |
| 41 | [White 2000, Econometrica 68(5) 1097–1126](https://ideas.repec.org/a/ecm/emetrp/v68y2000i5p1097-1126.html) | §9 | verified (was UNVERIFIED) | supported |  |
| 42 | [Hansen 2005, JBES 23(4) 365–380](https://www.tandfonline.com/doi/abs/10.1198/073500105000000063) | §9 | verified (was UNVERIFIED) | supported |  |
| 43 | [McLean & Pontiff 2016, JF 71(1) 5–32](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2156623) | §9 | verified | supported |  |
| 44 | [Hou, Xue & Zhang 2020, RFS 33(5) 2019–2133](https://ideas.repec.org/a/oup/rfinst/v33y2020i5p2019-2133..html); [NBER w23394](https://www.nber.org/papers/w23394) | §9 | verified | partial | "Which themes survive" claim moved to final section |
| 45 | [Jensen, Kelly & Pedersen 2023, JF 78(5) 2465–2518](https://onlinelibrary.wiley.com/doi/full/10.1111/jofi.13249) | §9 | verified | supported |  |
| 46 | [Chen & Zimmermann 2020, RAPS 10(2) 249–289](https://academic.oup.com/raps/article/10/2/249/5714525) | §9 | verified | supported after correction | Byline confirmed as Chen & Zimmermann (OUP) |
| 47 | [Bailey & López de Prado 2012, J. Risk 15(2) 3–44](https://davidhbailey.com/dhbpapers/sharpe-frontier.pdf) | §8, §10 | verified | supported after correction | 2.73-year example corrected; Eq. 8 now sources the non-normal SE |
| 48 | [Barber & Odean 2000, JF 55(2) 773–806](https://static1.squarespace.com/static/5c64407877b903bc8cbe88f7/t/5d1a0b46f5cd480001a776bd/1561987912089/2000-BarberAndOdean-Trading.pdf) | §11 | verified | supported | 18.7% gross and 18.5% confirmed |
| 49 | [Barber & Odean 2001, QJE 116(1) 261–292](https://ideas.repec.org/a/oup/qjecon/v116y2001i1p261-292..html) | §11 | verified (was UNVERIFIED) | supported |  |
| 50 | [Barber, Lee, Liu & Odean 2009, RFS 22(2) 609–632](https://ideas.repec.org/a/oup/rfinst/v22y2009i2p609-632.html) | §11 | verified (was UNVERIFIED) | supported |  |
| 51 | [Odean 1998, JF 53(5) 1775–1798](https://onlinelibrary.wiley.com/doi/full/10.1111/0022-1082.00072) | §11 | verified | supported |  |
| 52 | [Barber, Huang, Odean & Schwarz 2022, JF 77(6) 3141–3190](https://econpapers.repec.org/RePEc:bla:jfinan:v:77:y:2022:i:6:p:3141-3190) | §11 | verified | supported |  |
| 53 | [Dichev 2007, AER 97(1) 386–401](https://ideas.repec.org/a/aea/aecrev/v97y2007i1p386-401.html) | §11 | verified | supported |  |
| 54 | [Keswani & Stolin 2008, FRL 5(4) 228–235](https://ideas.repec.org/a/eee/finlet/v5y2008i4p228-235.html) | §11 | verified | supported |  |
| 55 | [Ernst & Spatt 2022, NBER WP 29883](https://www.nber.org/papers/w29883) | §3, §11 | verified (added) | supported | Replaces unnamed "payment-for-order-flow studies" |
| 56 | DALBAR, Quantitative Analysis of Investor Behavior | §11 | **unverified** | — | See final section |
| 57 | [Korajczyk & Sadka 2004, JF 59(3) 1039–1082](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=545162) | §3 | verified (was UNVERIFIED) | supported |  |
| 58 | [Hasbrouck 2009, JF 64(3) 1445–1477](https://ideas.repec.org/a/bla/jfinan/v64y2009i3p1445-1477.html) | §3 | verified (was UNVERIFIED) | supported |  |
| 59 | [Lesmond, Ogden & Trzcinka 1999, RFS 12(5) 1113–1141](https://ideas.repec.org/a/oup/rfinst/v12y1999i5p1113-41.html) | §3 | verified (was UNVERIFIED) | supported |  |
| 60 | Chen & Zimmermann 2022, Publication Bias in Asset Pricing Research (arXiv 2209.13623; Oxford Research Encyclopedia 2023) | §9 | verified (was unchecked) | supported | 10–15% confirmed in the abstract; record: https://arxiv.org/abs/2209.13623 |

**Sources in the original report that aren't records.** Its source list also includes a GitHub issue, practitioner blogs, aggregator pages and several arXiv preprints its text never cites. None were used to verify anything here.

## Unverified: do not rely on without checking

These five items are the only ones left that I couldn't confirm from a primary source after two tries. None is load-bearing: where a conclusion touched one, it now rests on the verified source named below.

1. **Mertens (2002), "Comments on Variance of the IID Estimator in Lo (2002)", University of Basel working paper.**
   - *Claims:* the Sharpe-ratio standard error for non-normal IID returns, using skewness and kurtosis.
   - *Tried:* the author's PDF link (elmarmertens.com), which failed to load. I found only citations to it (Bailey & López de Prado 2012; Google Scholar).
   - *Instead:* the formula is verified in Bailey & López de Prado (2012), Eq. 8 and Appendix A.3.
2. **DALBAR, Quantitative Analysis of Investor Behavior.**
   - *Claims (in the original report):* investors' dollar-weighted returns trail the index, and critics say the method manufactures part of the gap.
   - *Tried:* dalbar.com's QAIB page, which is navigation only; the study sits behind qaib.com.
   - *Instead:* Dichev (2007) for the gap and Keswani & Stolin (2008) for the critique, both verified.
3. **Siegel, *Stocks for the Long Run*, ch. 17 ("Technical Analysis and Investing with the Trend").**
   - *Claims (in the original report):* "Siegel's moving-average studies" of index timing.
   - *Tried:* the Library of Congress catalogue record, which confirms the book and the chapter title but not the results. The full-text copies I found online don't appear to be authorized, so I didn't use them.
   - *Instead:* Zakamulin, Sullivan–Timmermann–White, Faber and Glabadanidis for single-index trend rules.
4. **Hou, Xue & Zhang (2020): "value, momentum, investment and profitability survive".**
   - *Claims (in the original report):* which anomaly themes survive their replication.
   - *Tried:* the RFS abstract (RePEc) and the NBER WP 23394 page. Neither breaks results down by theme.
   - *Instead:* Jensen, Kelly & Pedersen (2023) for which themes replicate. HXZ is cited only for its failure rates, which are verified.
5. **Faber (2007): volume, issue and pages, given as 9(4) 69–79.**
   - *Claims:* bibliographic detail only. Title, author, journal and year (Spring 2007) are verified on SSRN.
   - *Tried:* the DOI landing page (failed), the publisher pages on pm-research and iijournals (redirect and robots block), and SSRN, which shows "Spring 2007" only.
