# Do Analyst Recommendations, Price Targets and Estimate Revisions Predict US Stock Returns?

*Literature review for a long-only, monthly-rebalanced S&P 500 / S&P 400 scoring model. Final verified version, 3 December 2026.*

**How this version was checked.** Every reference was looked up on a primary source: the publisher, RePEc, SSRN, NBER, or the author's own copy. Most figures were then checked against the paper's own text or tables. A few figures rest on a summary or a citing paper, and those places say so. For S&P Global's chart-only figures, I read the rendered PDF page.

Free data sources were checked by calling the Alpha Vantage and Financial Modeling Prep APIs directly.

Anything I still could not verify has been taken out of the body. Each such item is listed, with what was tried, in the final section, "Unverified: do not rely on without checking".

Labels: "practitioner" marks vendor research that is not peer-reviewed. "Working paper" marks figures taken from a working-paper draft rather than the published article.

---

## Summary

Changes in analyst views predict returns; levels mostly do not.

- **Estimate revisions are the best-replicated analyst signal.**
    - With NYSE breakpoints and value weights (Hou, Xue & Zhang 2020), the revision decile spread earns 0.75%/month at one month (t = 3.18).
    - The one-month consensus change (dEf) earns 0.94%/month (t = 4.33) and is still significant at 12 months.
- **Recommendation changes work in large caps, but the effect is small.** In S&P Global's practitioner test, the Russell 1000 long-only active return was 1.24%/yr (p = 0.023). The top-quintile return stays positive for most of the following year.
- **Target-gap changes are stronger but front-loaded.** The Russell 1000 long-only active return was 3.16%/yr (practitioner), with most of it in the first month.
- **The sign of target-price upside depends on how it is built.**
    - Within sectors it predicted positively: 203 bp/month long-short in S&P 500 stocks, 1999–2004 (Da & Schaumburg 2011).
    - A universe-wide count of optimistic targets predicted negatively over 1999–2020, more strongly in large, liquid stocks (Han, Kang & Kim 2022).
- **Consensus recommendation level, dispersion and coverage** fail as standalone large-cap signals.
- **Expect much less in practice.** Long-only, large/mid-cap, monthly alpha will be well below published long-short spreads, which sit mostly in small caps and the days around announcements. Paid, vintage-controlled data is needed for a credible backtest. EDGAR has no analyst data.

### Key findings

1. **Estimate revisions are the strongest, best-replicated analyst signal.** They overlap with price and earnings momentum.
2. **Recommendation changes beat recommendation levels.** Levels add value only among value and positive-momentum stocks (Jegadeesh, Kim, Krische & Lee 2004).
3. **Target revisions and gap changes carry information. Target levels are mixed in sign.**
4. **Dispersion and coverage effects are mostly microcap and distress phenomena.** Use them as quality tilts or conditioners.
5. **Optimism, herding and banking conflicts explain why levels fail.** They argue for change-based, within-broker, value/momentum-neutral designs.
6. **Regulation (2000–2003) and database revisions both shift the data.** Test before and after 2003 separately, and control for I/B/E/S vintages.

---

## 1. Recommendation levels vs recommendation changes

Recommendation changes predict returns. Levels do so only in narrow subsets, and their gross alpha disappears after costs.

**Womack (1996), "Do Brokerage Analysts' Recommendations Have Investment Value?", *Journal of Finance* 51(1), 137–167.**
- *Sample:* new buy and sell recommendations from major US brokers, 1989–1991.
- *Signal:* additions to and removals from buy/sell lists, studied as events.
- *Effect:* post-event drift is +2.4% after buys and short-lived. It is −9.1% after sells and lasts six months.
- *Practical read:* the durable drift is on the sell side, which a long-only model can use only as an avoid flag.

**Barber, Lehavy, McNichols & Trueman (2001), "Can Investors Profit from the Prophets?", *Journal of Finance* 56(2), 531–563.**
- *Sample:* Zacks recommendations, about 360,000 from more than 4,300 analysts, 1986–1996.
- *Signal:* consensus level, with portfolios rebalanced daily.
- *Effect:* annual abnormal gross returns above 4% long-short.
- *Costs:* abnormal net returns are not reliably above zero.
- *From the CFA Institute digest of the paper:*
    - Top and bottom portfolios earned +34 and −41 bp/month, four-factor-adjusted.
    - With a 1.31% round-trip cost (Keim & Madhavan 1998), buying the top-rated stocks netted −3.6% to −1.8% a year.
    - Abnormal returns were most favourable for small and medium-sized firms.

**Barber, Lehavy, McNichols & Trueman (2003), "Reassessing the Returns to Analysts' Stock Recommendations," *Financial Analysts Journal* 59(2), 88–96.** Working-paper title: "Prophets and Losses," Stanford GSB RP 1692.
- In 2000–2001 the least-favoured stocks earned +13.44%/yr market-adjusted, while the most-recommended trailed the market by 7.06%. The working paper, covering 2000 alone, gives +48.66% vs −31.20%.
- The reversal is linked to analysts favouring small-cap growth stocks as value took over.

**Jegadeesh, Kim, Krische & Lee (2004), "Analyzing the Analysts: When Do Recommendations Add Value?", *Journal of Finance* 59(3), 1083–1124.**
- *Sample:* Zacks recommendations, 1985–1998, about 971 firms per quarter, spread roughly evenly across NYSE size deciles.
- Analysts favour glamour stocks.
- After controlling for 12 other predictors, the consensus level adds no significant value.
- Among stocks the other signals rate poorly, favourably recommended stocks significantly *underperform*.
- The quarterly change in consensus predicts returns robustly and adds value beyond the 12 other variables.
- I did not extract exact spreads (see the final section).

**Loh & Stulz (2011), "When Are Analyst Recommendation Changes Influential?", *Review of Financial Studies* 24(2), 593–627** (NBER WP 14971).
- About 12% of changes are influential, meaning they move the stock price visibly.
- Influential changes come from leader, star and previously influential analysts.
- They are more likely when the change is away from consensus or comes with an earnings forecast.
- They are more common in growth, small, high-institutional-ownership and high-dispersion firms.
- They became more frequent after Reg FD and the Global Settlement.

**Loh & Stulz (2018), "Is Sell-Side Research More Valuable in Bad Times?", *Journal of Finance* 73(3), 959–1013.** In bad times, analyst revisions move prices more, and reports are more frequent and longer.

**Large vs mid caps, and decay (practitioner: S&P Global Quantamental Research, "Bridges for Sale", May 2019).**
- *Signal:* buy-to-sell ratio minus its 3-month exponential moving average.
- *Period and method:* July 1998–March 2019, Carhart four-factor adjusted, quintiles, monthly rebalancing.

| Universe | Long-only active return | Long-only IR | Long-short active return |
| --- | --- | --- | --- |
| Russell 1000 | 1.24%/yr (p = 0.023) | 0.50 | 2.45% |
| Russell 2000 | 5.22% | 1.68 | 8.83% |
| Russell 3000 | 3.65% | 1.55 | 5.68% |

- **Decay, read from the report's Appendix A chart (Russell 3000, top quintile, annualized).**
    - Month 1: 3.30% (t = 5.84). Month 2: 2.18% (t = 4.07). Month 3: 1.00% (t = 1.81).
    - Months 4–11: 0.93%–1.81%, mostly t > 2.
    - This signal decays slowly, which suits monthly rebalancing.
- A dependent double sort shows recommendation change adds value independent of 3-month EPS revisions.
- The authors note that large caps are widely covered, so the information may already be priced in. They also note that top-quintile returns weakened in recent years.

No study found reports S&P 400 results separately.

---

## 2. Price-target implied upside and target revisions

Target revisions predict returns in the intended direction. Target levels predict in either direction depending on how they are built, and both directions have large-cap evidence.

**Brav & Lehavy (2003), "An Empirical Analysis of Analysts' Target Prices," *Journal of Finance* 58(5), 1933–1967.**
- *Sample:* First Call target prices, 1997–1999: 223,016 targets on 6,544 firms.
- Target revisions move prices on announcement, beyond recommendations and EPS revisions.
- One-year targets average 28% above the current price, and the ratio is higher for smaller firms.
- *Drift (Table IV, six-month size/book-to-market-adjusted CAR):*
    - Upgrades with the largest target increases: +5.21% (t = 4.2).
    - Reiterations in the top target-revision decile: +6.22% (t = 11.0).
    - Downgrades: little drift.
- *Caveat:* the sample covers the late-1990s bull market, which the authors themselves call possibly unusual.

**Asquith, Mikhail & Au (2005), "Information Content of Equity Analyst Reports," *Journal of Financial Economics* 75(2), 245–282.**
- *Sample:* 1,126 reports by 56 All-American analysts from 11 investment banks, 1997–1999.
- Target revisions and the strength of the analyst's arguments carry information beyond rating changes.
- 54.3% of targets are reached within 12 months. Where a target is missed, the price peaks on average at 84% of it.

**Bradshaw, Brown & Huang (2013), "Do Sell-Side Analysts Exhibit Differential Target Price Forecasting Ability?", *Review of Accounting Studies* 18(4), 930–955.**
- *Sample:* 12-month targets, 2000–2009.
- *Findings:*
    - Implied returns exceed actual returns by 15% on average.
    - Absolute forecast errors average 45%.
    - 38% of targets are met at the 12-month horizon, and 64% at some point within it.
    - Persistent analyst skill is weak.
- On filtering: the authors use only 12-month targets. An earlier draft (Bradshaw & Brown, 2005) reports that more than 92% of First Call targets with a horizon flag were 12-month targets.

**Da & Schaumburg (2011), "Relative Valuation and Analyst Target Price Forecasts," *Journal of Financial Markets* 14(1), 161–192.**
- *Sample:* S&P 500 stocks, First Call targets from December 1996 to December 2004.
- *Signal:* consensus target / month-end price − 1, ranked within GICS sectors. Targets issued in the last five days of the month are dropped.
- *Effect:* the sector-neutral spread earns a 203 bp/month five-factor alpha (t = 5.06) over 1999–2004, with 134 bp on the long side. After estimated costs, about 148 bp/month remains.
- Within-sector relative valuation is informative; absolute upside much less so.

**Da, Hong & Lee (2016), "What Drives Target Price Forecasts and Their Investment Value?", *Journal of Business Finance & Accounting* 43(3–4), 487–510.**
- *Sample:* I/B/E/S, 1999–2011, covering about 89% of CRSP market cap. The median firm is about $1.35B.
- *Signal:* the sector-neutral upside strategy of Da & Schaumburg, held for one month and rebalanced monthly.
- *Effect:* 0.87%/month four-factor alpha (t = 2.86).
- The value comes from both the earnings and the P/E components of targets.

**Dechow & You (2020), "Understanding the Determinants of Analyst Target Price Implied Returns," *The Accounting Review* 95(6), 125–149.**
- Implied returns are driven by four things: realized returns, errors forecasting fundamentals, errors forecasting the return to risk (the largest), and incentive biases. Together they explain nearly a quarter of the variation.
- Investors do not fully back out the predictable optimism.

**Engelberg, McLean & Pontiff (2020), "Analysts and Anomalies," *Journal of Accounting and Economics* 69(1), 101249.**
- *Published version:*
    - Across an index of 125 anomalies, one-year target-based return forecasts are about 11 points higher for anomaly-shorts than for anomaly-longs (45% vs 33%).
    - The forecast error is 34% for shorts vs 18% for longs.
    - Recommendations are also more favourable for anomaly-shorts.
    - Anomaly variables predict later revisions in targets and recommendations.
    - Recommendation data start in 1994 and target data in 1999.
- *Working paper (February 2018):*
    - Target-based return forecasts "predict returns in the opposite direction intended by analysts". A one-standard-deviation increase means 0.652% lower monthly return (coefficient −0.786, t = 3.04).
    - With full controls, the change in median target is positive but *not significant* (t = 1.21).
    - Recommendation changes are significant (t = 2.06); recommendation levels are not.

**Han, Kang & Kim (2022), "Betting Against Analyst Target Price," *Journal of Financial Markets* 59, 100677.**
- *Signal:* NOA, the number of analysts whose target is above the start-of-month price minus the number below it.
- *Sample:* US stocks, 1999–2020.
- *Effect:* buying low-NOA and selling high-NOA stocks earns 0.75% one month ahead (t = 3.87) and about 10% over a year (t = 8.44). The result is robust to five factor models.
- *Size and leg:* the profit is higher with value weights and among large, liquid stocks, and comes mainly from the long leg.
- Revision-based measures predict returns *positively* in the same data.

**Practitioner: S&P Global, May 2019.**
- *Signal:* target-price gap relative to its 6-month exponential moving average.
- *Period and method:* March 2001–March 2019, Carhart-adjusted.

| Universe | Long-only active return | Long-only IR | Long-short active return | Long-short IR |
| --- | --- | --- | --- | --- |
| Russell 1000 | 3.16% | 0.91 | 6.56% | 1.05 |
| Russell 2000 | 5.51% | 1.41 | 11.34% | 1.69 |
| Russell 3000 | 4.77% | 1.36 | 9.44% | 1.51 |

- **Decay, from Appendix A (Russell 3000, top quintile, annualized):**
    - Month 1: 5.06% (t = 4.89). Month 2: 1.99% (t = 2.38). Month 3: 0.43% (t = 0.54). Month 4: 0.39% (t = 0.47).
    - Later months: 0.2%–1.5%, mostly t < 2.
    - This signal is strongly front-loaded.
- The signal is partly short-term reversal, but not subsumed by it.
- The report concludes that neither recommendation levels nor target levels earn significant excess returns.

**Synthesis.** Target *revisions* and *gap changes* are momentum-like information signals. Compute gap changes on the rebalance date, because their value fades within two months.

Target *level* is two-sided:
- Within sectors it predicted positively in large caps through 2011.
- As a universe-wide count of optimistic targets it predicted negatively through 2020, again strongest in large stocks.
- Test both versions in your own universe before giving either a sign.

---

## 3. Earnings-estimate revisions and revision momentum

Revisions replicate in large caps at short horizons. Their payoff is smaller than first reported, overlaps with momentum, and has shrunk since about 2002.

**Givoly & Lakonishok (1979), "The Information Content of Financial Analysts' Forecasts of Earnings," *Journal of Accounting and Economics* 1(3), 165–185.**
- *Sample:* 49 firms, 1967–1974.
- *Effect:* holding a stock for the four months around an upward revision of more than 5% earned 4.7% abnormal, with 2.7% of it after the revision month.

**Stickel (1991), "Common Stock Returns Surrounding Earnings Forecast Revisions: More Puzzling Evidence," *The Accounting Review* 66(2).**
- Prices drift in the direction of a revision for about six months.
- Reaction is larger for revisions in the top or bottom 5%.

**Chan, Jegadeesh & Lakonishok (1996), "Momentum Strategies," *Journal of Finance* 51(5), 1681–1713.**
- *Signal (REV6):* 6-month sum of FY1 consensus changes / price.
- *Effect:* 7.7% (6 months) and 9.7% (12 months) top-minus-bottom buy-and-hold returns, as reported in Hou, Xue & Zhang.
- Price momentum and earnings news each predict drift after controlling for the other.

**Gleason & Lee (2003), "Analyst Forecast Revisions and Market Price Discovery," *The Accounting Review* 78(1), 193–225.**
- Drift is larger after high-innovation revisions, those that move away from consensus.
- Adjustment is faster for celebrity analysts and for firms with more coverage.
- Much of the delayed adjustment happens around later earnings news.

**Hsu & Jin (2014), "The Efficiency of Earnings Forecast Pricing," *Journal of Accounting and Public Policy* 33(5), 490–509.**
- *Sample:* I/B/E/S Detail file, October 1993–October 2008.
- The drift is concentrated in low-priced firms that receive favourable revisions.
- It is smaller after 2002.
- The authors attribute what remains to chance and transaction costs. Their estimated round-trip cost is about 6% for the low-priced portfolio.
- *Relevance:* this undercuts revision drift mainly outside the S&P 500/400 price range, but it is a caution on post-2002 magnitudes.

**Hawkins, Chamberlin & Daniel (1984), "Earnings Expectations and Security Prices," *Financial Analysts Journal* 40(5), 24–38.**
- *Sample:* 1975–1980.
- *Effect:* the 20 stocks with the largest one-month rise in consensus earned a 12-month alpha of 14.2% versus the S&P 500, net of costs.

**Hou, Xue & Zhang (2020), "Replicating Anomalies," *Review of Financial Studies* 33(5), 2019–2133.**
- *Sample:* CRSP/Compustat/I/B/E/S, 1967–2016, with analyst signals from 1976.
- *Method:* NYSE breakpoints and value-weighted returns. Microcaps are 3.2% of market cap but 60.7% of stocks.
- *Re (Chan et al. revisions):* 0.75%, 0.47% and 0.24% per month at 1, 6 and 12 months (t = 3.18, 2.24, 1.30). Equal-weighted with all-exchange breakpoints, the 1-month figure is 1.40% (t = 7.27).
- *dEf (Hawkins et al. one-month consensus change):* 0.94%, 0.56% and 0.33% (t = 4.33, 3.19, 2.38).
- Magnitudes are much smaller than originally reported.

**Breadth and dispersion-scaled revisions.**
- *Breadth:* (up revisions − down revisions) / number of estimates. The I/B/E/S Summary file carries Number Up and Number Down for each monthly statistic, so breadth can be built without the Detail file.
- No peer-reviewed large-cap test isolating breadth, or dispersion-scaled revisions, was found. Treat them as variants of the same factor.

**Practitioner check (S&P Global, May 2019).**
- A plain 3-month FY1 revision factor was not significant in the Russell 3000 over March 2001–April 2019, Carhart-adjusted. Top-quintile active return was +0.49% and bottom-quintile −0.70%.
- The Carhart model includes momentum, so this means revisions added little *beyond momentum* in that period.

**Post-publication decay.** McLean & Pontiff (2016), "Does Academic Research Destroy Stock Return Predictability?", *Journal of Finance* 71(1), 5–32. Across 97 predictors, returns are 26% lower out of sample and 58% lower after publication.

---

## 4. Analyst disagreement (dispersion) and coverage

Dispersion and coverage fail as standalone large-cap signals. They are useful as quality tilts and as conditioners.

**Diether, Malloy & Scherbina (2002), "Differences of Opinion and the Cross Section of Stock Returns," *Journal of Finance* 57(5), 2113–2141.**
- *Signal:* standard deviation of FY1 forecasts / |mean|.
- *Sample and method:* February 1983–December 2000, equal-weighted quintiles, $5 price screen.
- *Effect:* low-minus-high dispersion earns 9.48%/yr. It is strongest in small stocks and past losers, and 68% of the spread comes from the short side.
- *Replication:* Hou, Xue & Zhang find −0.19%, −0.18% and −0.08% per month with NYSE breakpoints and value weights, all within one standard error of zero. Equal-weighted, the figure is −0.69% (t = −3.14): a microcap effect.

**Johnson (2004), "Forecast Dispersion and the Cross Section of Expected Returns," *Journal of Finance* 59(5), 1957–1978.** A model in which dispersion proxies for unpriced idiosyncratic risk. In levered firms, expected returns fall as that risk rises.

**Avramov, Chordia, Jostova & Philipov (2009), "Dispersion in Analysts' Earnings Forecasts and Credit Rating," *Journal of Financial Economics* 91(1), 83–101.**
- *Sample:* S&P-rated firms, July 1985–December 2003.
- *Finding:* the dispersion effect is concentrated in a few of the worst-rated firms, and appears only when credit conditions are deteriorating. Controlling for downgrades and rating level removes it.
- *From the authors' October 2007 conference slides:*
    - Dispersion strategies earn an insignificant 31 bp/month for investment-grade firms (t = 1.41), against 101 bp/month for non-investment-grade firms (t = 3.64).
    - For AAA to BB+ firms, 95.6% of rated market cap, the spread is insignificant: 0.32%, t = 1.58.

**Practitioner (S&P Global, May 2019): one-month revenue-estimate dispersion, February 2000–March 2019.**
- Russell 1000: long-only 1.19%/yr (p = 0.061); long-short 3.92% (p = 0.009).
- Russell 2000: long-short 9.40%.
- Low dispersion correlates with quality and low volatility.
- In the decay chart, top-quintile returns of about 3–4% stay significant for 12 months.

**Hong, Lim & Stein (2000), "Bad News Travels Slowly," *Journal of Finance* 55(1), 265–295.**
- *Effect:* momentum earns 1.13%/month in low-residual-coverage stocks vs 0.72% in high-coverage ones. The gap has t = 3.50.
- The gap is driven by losers.
- Past the smallest stocks, momentum profits fall with size.

**Coverage as a standalone signal.**
- Hou, Xue & Zhang's coverage quintile spread (Ana, after Elgers, Lo & Pfeiffer 2001) is −0.13%/month (t = 0.82) at 1 month with NYSE breakpoints and value weights. It fails.
- Elgers et al. (2001), *The Accounting Review* 76(4), 613–632, find the delayed response to forecasts is stronger where coverage is low.
- For S&P 500 stocks coverage is near-universal. In the S&P 400, use residual coverage as a conditioner.

---

## 5. Known biases: optimism, herding, conflicts of interest

The biases are well documented, and they are the main reason level-based signals fail.

**Investment-banking conflicts.**
- **Lin & McNichols (1998), "Underwriting Relationships, Analysts' Earnings Forecasts and Investment Recommendations," *Journal of Accounting and Economics* 25(1), 101–127.**
    - *Sample:* 2,400 seasoned offerings, 1989–1994.
    - Affiliated analysts give more favourable growth forecasts and recommendations, but not more optimistic EPS forecasts.
    - Affiliated holds get more negative *announcement* returns.
    - *Post-announcement* returns did not differ between affiliated and unaffiliated recommendations.
- **Michaely & Womack (1999), "Conflict of Interest and the Credibility of Underwriter Analyst Recommendations," *Review of Financial Studies* 12(4), 653–686.**
    - *Sample:* 391 IPOs from 1990–1991.
    - Stocks that underwriter analysts recommend do worse than unaffiliated buys before, at and after the recommendation.
    - The market does not fully adjust for this.

**Herding.**
- **Hong, Kubik & Solomon (2000), *RAND Journal of Economics* 31(1), 121–144.** Inexperienced analysts are more likely to be fired for inaccurate or bold forecasts, so they deviate less from consensus.
- **Welch (2000), "Herding Among Security Analysts," *Journal of Financial Economics* 58(3), 369–396.** In 1989–1994 Zacks data, recommendations are pulled toward the consensus and the two latest revisions. Consensus herding is stronger in bull markets.
- **Jegadeesh & Kim (2010), "Do Analysts Herd?", *Review of Financial Studies* 23(2), 901–937.**
    - *Sample:* November 1993–December 2005.
    - Price reactions are stronger for revisions away from consensus.
    - Herding is greater for analysts at large brokers, for stocks with low recommendation dispersion, and for analysts who revise less often.
    - The deviation-from-consensus information is fully priced on the revision day.

**Optimism and glamour bias.**
- Jegadeesh et al. (2004) show a glamour tilt.
- Engelberg et al. (2020) show forecasts lean against anomalies.
- Bradshaw et al. (2013) find implied returns exceed realized returns by 15%.
- Dechow & You (2020) find optimism is predictably larger for risky stocks.

**Implications for signal design.**
1. Use changes, which difference out persistent optimism.
2. Compute changes within each broker before aggregating.
3. Up-weight revisions that move away from consensus, but expect that value to be priced within days.
4. Neutralize toward value and momentum.
5. Barber, Lehavy, McNichols & Trueman (2006), *Journal of Accounting and Economics* 41, 87–117, find upgrades from brokers issuing the fewest buys beat those from the most-buy brokers by about 50 bp/month. The difference became insignificant after NASD Rule 2711, so do not rely on it for post-2002 data.

---

## 6. Regulatory regime changes

Analyst information is priced differently before and after 2000–2003, so test those periods separately.

- **Regulation FD (October 2000).**
    - Gintschel & Markov (2004), "The Effectiveness of Regulation FD," *Journal of Accounting and Economics* 37(3), 293–314: the absolute price impact of analyst outputs fell 28%.
    - Bailey, Li, Mao & Zhong (2003), *Journal of Finance* 58(6), 2487–2514: forecast dispersion rose, and firms disclosed more about the current quarter only.
    - Mohanram & Sunder (2006), *Contemporary Accounting Research* 23(2), 491–525: analysts put more effort into finding their own information, cut coverage of well-followed firms, and added less-followed ones. Large-broker analysts lost their accuracy edge.
    - Loh & Stulz (2011): influential recommendation changes became more frequent after Reg FD and the Settlement.
- **NASD 2711 / NYSE 472 (2002) and the Global Settlement (2003).** Barber et al. (2006) report how rating shares moved:

| Date | Buys | Holds | Sells |
| --- | --- | --- | --- |
| End of Q2 2000 (peak) | 74% | 24% | 2% |
| End of June 2003 | 42% | 41% | 17% |

- **Kadan, Madureira, Wang & Zach (2009), "Conflicts of Interest and Stock Recommendations," *Review of Financial Studies* 22(10), 4189–4217.**
    - Many brokers moved from 5-tier to 3-tier rating scales.
    - Optimistic ratings became rarer and more informative, while neutral and pessimistic ones became less informative.
    - Overall informativeness declined.
- **MiFID II (2018).** No US return evidence was found.
- **Design:** use a rating mapping that stays stable across the 5-tier to 3-tier switch, and split tests at 2003.

---

## Where studies disagree, and why

Most disagreements come down to how microcaps are weighted, which years are sampled, and when the signal is measured.

- **Size weighting.** Equal-weighted, all-exchange sorts inflate analyst anomalies.
    - At end-2016, the NYSE 20th percentile was $724M and the median $2.6B (Hou, Xue & Zhang).
    - Essentially all S&P 500 and most S&P 400 stocks are therefore above the microcap cutoff.
    - NYSE-breakpoint, value-weighted results are your benchmark.
- **Sample period.**
    - Recommendation levels worked in 1986–1999 and reversed in 2000–2001.
    - Revision drift shrank after 2002 (Hsu & Jin 2014).
- **Measure construction.** Target upside predicts positively within sectors and negatively as a universe-wide optimistic count. Han et al. trace part of the gap to measuring against the start- vs end-of-month price.
- **Event windows vs monthly portfolios.** Much of the recommendation and target evidence is 2- to 3-day reactions.
- **Risk adjustment.** Carhart-adjusted tests find EPS revisions insignificant; tests without a momentum control find them significant.
- **Data vintages.** Hou, Xue & Zhang suggest I/B/E/S revisions may explain part of their failure to replicate La Porta (1996). Their long-term-growth spread is 0.13%/month (t = 0.38).

## Post-2010 behaviour

Analyst signals still work after 2010 but are weaker, especially in large caps.

- **Academic.**
    - Hou, Xue & Zhang (through 2016): Re and dEf are still significant at 1 month.
    - Han et al. (through 2020): the contrarian target-count effect holds and is stronger in large caps.
    - Loh & Stulz (2018): research matters more in bad times.
    - McLean & Pontiff: 58% average post-publication decay.
- **Practitioner (S&P Global).**
    - Top-quintile recommendation-change returns weakened in recent years.
    - Target-gap change had negative top-quintile years in 2007, 2008 and 2014.
    - Revenue-dispersion strength is concentrated after 2009.
    - The September 2018 report finds its sentiment-confirmation strategies, which combine analyst and other sentiment signals, "much weaker" in the Russell 1000 than the Russell 2000.
- **Net read.** Assume post-2010 large-cap long-only alpha from analyst-change signals is in the low single digits per year before costs, and correlated with momentum.

## Replication scorecard

| Signal | Original | Hou, Xue & Zhang (2020), NYSE-VW | Chen & Zimmermann (2022) | Jensen, Kelly & Pedersen (2023) |
| --- | --- | --- | --- | --- |
| EPS revisions (Re, dEf) | Chan et al. 1996; Hawkins et al. 1984 | Replicates. Re 0.75% (t = 3.18); dEf 0.94% (t = 4.33), still significant at 12 months | Included | Not tested (I/B/E/S factors excluded) |
| Recommendation change | Jegadeesh et al. 2004 | Not reported in the parts read | Included | Not tested |
| Consensus recommendation level | Barber et al. 2001 | Not reported in the parts read | Included | Not tested |
| Forecast dispersion | Diether et al. 2002 | Fails. −0.19%, within one standard error | Included | Not tested |
| Coverage | Elgers et al. 2001 | Fails. −0.13% (t = 0.82), quintiles | Included (change in coverage) | Not tested |
| Long-term growth forecast | La Porta 1996 | Fails. 0.13% (t = 0.38) | — | Not tested |
| Target upside | Brav & Lehavy 2003; Da & Schaumburg 2011 | Not tested | Not checked | Not tested |

Chen & Zimmermann reproduce 98% of the 161 originally clearly significant predictors (t > 1.96), using the original papers' methods. Per-signal t-statistics for the analyst signals were not extracted.

---

## Point-in-time data requirements

A credible historical backtest needs paid, vintage-controlled analyst history. SEC EDGAR has none.

**What each signal needs.**
- **Revision magnitude and breadth:** the I/B/E/S *Summary* file. Monthly statistics include number of estimates, Number Up, Number Down, mean, median, standard deviation, high and low.
- **Away-from-consensus and within-analyst measures:** the *Detail* file, with announcement and activation dates.
- **Recommendations:** the I/B/E/S Recommendations detail file, plus a mapping across 3-tier and 5-tier scales.
- **Targets:** the Price Target detail file, filtered to 12-month horizons.
- **Shared:** CRSP or equivalent prices, plus historical S&P 500/400 membership.

**Timing.**
- I/B/E/S Summary statistics are snapshots taken on the Thursday before the third Friday of each month. That comes from the Thomson Reuters *I/B/E/S Summary History User Guide* (2013) and LSEG's I/B/E/S History catalogue.
- For month-end rebalancing, rebuild consensus from the Detail file as of the rebalance date, or accept a two-week lag.
- Use the announcement date for when information became available, and the activation date as the earliest safe date.
- Drop stale estimates older than about 90–180 days.

**Vintages and survivorship.**
- **Recommendations:** Ljungqvist, Malloy & Marston (2009), "Rewriting History," *Journal of Finance* 64(4), 1935–1960. Across seven downloads from 2000–2007, 1.6% to 21.7% of matched recommendation records differed. The changes were non-random and altered backtests.
- **EPS Detail file:** Call, Hewitt, Watkins & Yohn (2021), *Review of Accounting Studies*. The 2009 and 2015 versions differ substantially, and differences are ongoing. The *Summary* file changed only slightly.
- **Older reassurance superseded:** an earlier claim that EPS data were unaffected came from a footnote in Wu & Zang (2009), *Journal of Accounting and Economics* 47(1–2), 59–86, citing a phone conversation. Call et al. supersede it.
- **WRDS (August 2026 webinar Q&A):** I/B/E/S history files are monthly snapshots. Later vintages differ because of corporate actions, permission changes and anonymization, and corrections. Archive the vintage you use.
- **Practical upshot:** build revision signals from the Summary file where possible, and archive every download.

**Free and low-cost sources.**
- **SEC EDGAR:** financial statements and 8-K earnings releases only. No estimates, targets or ratings.
- **Alpha Vantage `EARNINGS_ESTIMATES`** (checked by calling the API for IBM on 3 December 2026):
    - Returns current EPS and revenue consensus per fiscal period.
    - Includes the average 7, 30, 60 and 90 days ago, and trailing 7- and 30-day up/down revision counts.
    - Past periods show only their final values, so it cannot rebuild as-of history.
- **Financial Modeling Prep `analyst` endpoints** (checked for AAPL):
    - `historical-grades` gives monthly counts of strong buy, buy, hold, sell and strong sell ratings.
    - `grades` gives dated broker-level events with previous and new grade, back to February 2012 for AAPL (1,820 events).
    - These can approximately rebuild recommendation-change signals from 2012, subject to the vendor's own coverage and survivorship.
- **Finnhub and Yahoo Finance (yfinance):** not verified. See the final section.
- **Conclusion:** no free source checked here provides point-in-time consensus *history*. Snapshot free APIs from now on, or buy history: I/B/E/S via WRDS or LSEG, FactSet, S&P Capital IQ, or Zacks. Pricing was not researched.

---

## Recommendations for your model

Build the analyst sleeve around revisions. Add changes in recommendations and targets as secondary inputs, and test target level in both directions before giving it any weight.

1. **Core: FY1/FY2 EPS revisions.**
    - Use magnitude (consensus change / price over 1–3 months) and breadth (Number Up/Down from the Summary file).
    - Rank within sector.
    - Size the sleeve together with price momentum, which it overlaps.
2. **Secondary: recommendation change and target-gap change.**
    - Recommendation change decays slowly and suits monthly rebalancing.
    - Target-gap change must be computed on the rebalance date. Its month-one return (5.06% annualized) is more than twice month two's, and month three is insignificant.
3. **Target level:** do not give raw upside a positive weight. Test two versions in S&P 500 and S&P 400 data after 2012:
    - within-sector upside, with a positive sign;
    - optimistic-target count, with a negative sign.
4. **Conditioners:**
    - Low dispersion, especially revenue dispersion, works as a quality / low-risk tilt.
    - Low residual coverage can up-weight revisions in the S&P 400.
5. **Testing:**
    - NYSE-style value weighting.
    - S&P 500 and S&P 400 reported separately.
    - Splits before and after 2003.
    - Costs at your actual turnover.
    - Robustness across I/B/E/S vintages, with archived downloads.

## Ranked signal table

Ranked from most to least useful for a long-only, monthly S&P 500 / S&P 400 model. No study reports S&P 400 results directly; the mid-cap column is inferred from Russell 1000/2000 splits and NYSE size breakpoints.

| Rank | Signal | Strength of evidence | Works in large caps? | Works in mid caps? | Data needed |
| --- | --- | --- | --- | --- | --- |
| 1 | EPS revisions / breadth (FY1/FY2, 1–3 months) | **Strong.** Replicates NYSE-VW: Re 0.75%/mo, dEf 0.94%/mo at 1 month. Smaller after 2002; mixed beyond momentum | Yes, modest | Yes, likely stronger | I/B/E/S Summary (mean, Number Up/Down); vintage archive; prices |
| 2 | Recommendation changes (net up/down, within-broker, vs moving average) | **Strong.** Jegadeesh et al. 2004; practitioner-confirmed after 2002; slow decay | Yes, small: Russell 1000 1.24%/yr long-only, p = 0.023 (practitioner) | Yes: Russell 2000 5.22%/yr long-only (practitioner) | I/B/E/S Recommendations detail; scale mapping; vintage control. FMP grades approximate from 2012 |
| 3 | Price-target revisions / target-gap change | **Mixed to strong.** Brav & Lehavy 2003; Han et al. 2022 revision measures; Russell 1000 3.16%/yr long-only, p < 0.01 (practitioner). Fast decay | Yes | Yes, stronger | I/B/E/S Price Target detail (12-month); prices |
| 4 | Revision variants (dispersion-scaled, high-innovation) | **Mixed.** Mechanism from Gleason & Lee 2003; no large-cap effect size found | Probably, as a variant of #1 | Probably | I/B/E/S Detail |
| 5 | Target-price level / implied upside | **Mixed; sign depends on construction.** Within-sector positive (Da & Schaumburg 2011, S&P 500; Da, Hong & Lee 2016). Universe-wide optimistic count negative (Han et al. 2022). Raw level insignificant in practitioner tests | Yes, but test the sign; contrarian count stronger in large, liquid stocks | Untested | I/B/E/S Price Target detail; start- and end-of-month prices; GICS |
| 6 | Bias-adjusted variants (away-from-consensus, influential, star, low-buy-share brokers) | **Weak to mixed.** Strong event evidence but priced on the day (Jegadeesh & Kim 2010); broker buy-share effect insignificant after 2002 (Barber et al. 2006) | Uncertain | Uncertain | I/B/E/S Detail with broker/analyst IDs; broker rating distributions |
| 7 | Forecast dispersion (low = good) | **Weak as alpha.** Fails NYSE-VW; insignificant for investment-grade firms (Avramov et al.) | No as alpha; yes as quality tilt | Weak | I/B/E/S Summary (standard deviation, number of estimates); vendor revenue dispersion |
| 8 | Coverage / residual coverage | **Weak standalone** (−0.13%, t = 0.82); useful as a conditioner (Hong, Lim & Stein 2000) | No | Weak; conditioner | I/B/E/S number of estimates; market cap |
| 9 | Consensus recommendation level | **Weak / none.** Net negative after costs (Barber et al. 2001); reversed 2000–01; insignificant after controls (Jegadeesh et al. 2004) | No | No | I/B/E/S Recommendations summary |

---

## References (all verified on a primary record)

| Reference | Record |
| --- | --- |
| Asquith, Mikhail & Au (2005), JFE 75(2), 245–282; NBER WP 9246 | [RePEc](https://ideas.repec.org/a/eee/jfinec/v75y2005i2p245-282.html) · [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0304405X04001369) |
| Avramov, Chordia, Jostova & Philipov (2009), JFE 91(1), 83–101; 2007 CFEA slides | [RePEc](https://ideas.repec.org/a/eee/jfinec/v91y2009i1p83-101.html) · [slides](https://web-docs.stern.nyu.edu/salomon/docs/conferences/Jostova_CFEA.pdf) |
| Bailey, Li, Mao & Zhong (2003), JF 58(6), 2487–2514 | [RePEc](https://ideas.repec.org/a/bla/jfinan/v58y2003i6p2487-2514.html) |
| Barber, Lehavy, McNichols & Trueman (2001), JF 56(2), 531–563 | [Wiley](https://onlinelibrary.wiley.com/doi/abs/10.1111/0022-1082.00336) |
| Barber et al. (2001 WP), "Prophets and Losses," Stanford GSB RP 1692 | [Stanford GSB](https://www.gsb.stanford.edu/faculty-research/working-papers/prophets-losses-reassessing-returns-analysts-stock-recommendations) |
| Barber et al. (2003), FAJ 59(2), 88–96 | [RePEc](https://ideas.repec.org/a/taf/ufajxx/v59y2003i2p88-96.html) |
| Barber et al. (2006), JAE 41, 87–117 | [Author copy](https://www.anderson.ucla.edu/documents/areas/fac/accounting/Trueman_BuysHoldsSells.pdf) |
| Bradshaw, Brown & Huang (2013), RAST 18(4), 930–955; Bradshaw & Brown (2005) draft | [RePEc](https://ideas.repec.org/a/spr/reaccs/v18y2013i4d10.1007_s11142-012-9216-5.html) · [2005 draft](http://assets.csom.umn.edu/assets/37727.pdf) |
| Brav & Lehavy (2003), JF 58(5), 1933–1967 | [Author copy](https://webuser.bus.umich.edu/rlehavy/BL.pdf) |
| Call, Hewitt, Watkins & Yohn (2021), RAST | [Springer](https://doi.org/10.1007/s11142-020-09560-x) · [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2788140) |
| Chan, Jegadeesh & Lakonishok (1996), JF 51(5), 1681–1713 | [Wiley](https://onlinelibrary.wiley.com/doi/10.1111/j.1540-6261.1996.tb05222.x) |
| Chen & Zimmermann (2022), Critical Finance Review 11(2) | [Emerald](https://www.emerald.com/cfr/article-abstract/11/2/207/1324917/Open-Source-Cross-Sectional-Asset-Pricing) |
| CFA Institute digest of Barber et al. (2001) | [CFA Institute](https://rpc.cfainstitute.org/research/cfa-digest/2001/11/can-investors-profit-from-the-prophets-security-analyst-recommendations-and-stock-returns-dig) |
| Da & Schaumburg (2011), JFM 14(1), 161–192 | [Author copy](https://academicweb.nd.edu/~zda/TargetPrice.pdf) |
| Da, Hong & Lee (2016), JBFA 43(3–4), 487–510 | [Author copy](https://academicweb.nd.edu/~zda/JBFA.pdf) |
| Dechow & You (2020), TAR 95(6), 125–149 | [DOI](https://doi.org/10.2308/tar-2015-0265) |
| Diether, Malloy & Scherbina (2002), JF 57(5), 2113–2141 | [Author copy](https://diether.org/papers/dms.pdf) |
| Elgers, Lo & Pfeiffer (2001), TAR 76(4), 613–632 | [DOI](https://doi.org/10.2308/accr.2001.76.4.613) |
| Engelberg, McLean & Pontiff (2020), JAE 69(1), 101249; working paper February 2018 | [RePEc](https://ideas.repec.org/a/eee/jaecon/v69y2020i1s0165410119300448.html) · [WP](https://www.villanova.edu/content/dam/villanova/VSB/faculty-and-research/academic-departments/finance-and-real-estate/the-robert-t--leclair-finance-department-seminar-series/past-seminars/Engelberg-Analysts-and-Anomalies.pdf) |
| Gintschel & Markov (2004), JAE 37(3), 293–314 | [RePEc](https://ideas.repec.org/a/eee/jaecon/v37y2004i3p293-314.html) |
| Givoly & Lakonishok (1979), JAE 1(3), 165–185 | [RePEc](https://ideas.repec.org/a/eee/jaecon/v1y1979i3p165-185.html) |
| Gleason & Lee (2003), TAR 78(1), 193–225 | [DOI](https://doi.org/10.2308/accr.2003.78.1.193) |
| Han, Kang & Kim (2022), JFM 59, 100677 | [RePEc](https://ideas.repec.org/a/eee/finmar/v59y2022ipbs1386418121000562.html) · [accepted version](https://durham-repository.worktribe.com/OutputFile/1239036) |
| Hawkins, Chamberlin & Daniel (1984), FAJ 40(5), 24–38 | [CFA Institute](https://rpc.cfainstitute.org/research/financial-analysts-journal/1984/earnings-expectations-and-security-prices) |
| Hong, Kubik & Solomon (2000), RAND JE 31(1), 121–144 | [Author copy](http://www.columbia.edu/~hh2679/rje-analyst.pdf) |
| Hong, Lim & Stein (2000), JF 55(1), 265–295 | [Author copy](https://www.columbia.edu/~hh2679/jf-badnews.pdf) |
| Hou, Xue & Zhang (2020), RFS 33(5), 2019–2133 | [OUP](https://academic.oup.com/rfs/article-abstract/33/5/2019/5236964) · [author version](https://theinvestmentcapm.com/uploads/1/2/2/6/122679606/replication2018oct.pdf) |
| Hsu & Jin (2014), J. Accounting and Public Policy 33(5), 490–509 | [HKUST](https://researchportal.hkust.edu.hk/en/publications/the-efficiency-of-earnings-forecast-pricing/) |
| Jegadeesh, Kim, Krische & Lee (2004), JF 59(3), 1083–1124 | [Wiley](https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1540-6261.2004.00657.x) |
| Jegadeesh & Kim (2010), RFS 23(2), 901–937 | [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1544189) |
| Jensen, Kelly & Pedersen (2023), JF 78(5), 2465–2518 | [Wiley](https://onlinelibrary.wiley.com/doi/full/10.1111/jofi.13249) |
| Johnson (2004), JF 59(5), 1957–1978 | [Wiley](https://onlinelibrary.wiley.com/doi/10.1111/j.1540-6261.2004.00688.x) |
| Kadan, Madureira, Wang & Zach (2009), RFS 22(10), 4189–4217 | [OUP](https://academic.oup.com/rfs/article-abstract/22/10/4189/1589715) |
| Keim & Madhavan (1998), FAJ 54(4), 50–69 | [T&F](https://www.tandfonline.com/doi/abs/10.2469/faj.v54.n4.2198) |
| La Porta (1996), JF 51(5), 1715–1742 | [RePEc](https://ideas.repec.org/a/bla/jfinan/v51y1996i5p1715-42.html) |
| Lin & McNichols (1998), JAE 25(1), 101–127 | [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0165410198000160) |
| Ljungqvist, Malloy & Marston (2009), JF 64(4), 1935–1960 | [RePEc](https://ideas.repec.org/a/bla/jfinan/v64y2009i4p1935-1960.html) |
| Loh & Stulz (2011), RFS 24(2), 593–627 | [ECGI](https://www.ecgi.global/publications/paper-publications/when-are-analyst-recommendation-changes-influential) |
| Loh & Stulz (2018), JF 73(3), 959–1013 | [RePEc](https://ideas.repec.org/a/bla/jfinan/v73y2018i3p959-1013.html) |
| McLean & Pontiff (2016), JF 71(1), 5–32 | [Wiley](https://onlinelibrary.wiley.com/doi/10.1111/jofi.12365) |
| Michaely & Womack (1999), RFS 12(4), 653–686 | [RePEc](https://ideas.repec.org/a/oup/rfinst/v12y1999i4p653-86.html) |
| Mohanram & Sunder (2006), CAR 23(2), 491–525 | [Wiley](https://onlinelibrary.wiley.com/doi/10.1506/7H81-8J8X-C6RT-UVJP) |
| S&P Global Quantamental, "Bridges for Sale," May 2019 (practitioner) | [PDF](https://www.spglobal.com/content/dam/spglobal/mi/en/documents/general/01-S-P-Global-Market-Intelligence---Estimates---May-2019.pdf) |
| S&P Global Quantamental, "Their Sentiments Exactly," September 2018 (practitioner) | [PDF](https://www.spglobal.com/content/dam/spglobal/mi/en/documents/general/SP-Global-Market-Intelligence-Sentiment-Signal-September-2018.pdf) |
| Stickel (1991), TAR 66(2) | [DOI](https://doi.org/10.2308/tar-9605070389) |
| Thomson Reuters (2013), *I/B/E/S Summary History User Guide* | [PDF](https://www.unisg.ch/fileadmin/user_upload/HSG_ROOT/_Kernauftritt_HSG/Universitaet/Bibliothek/Suchen_und_Nutzen/Datenbanken/Datenbankseiten/A-Z/IBES_Summary_History_User_Guide.pdf) |
| WRDS (2026), "I/B/E/S Unpacked: Brief Q&A" | [PDF](https://wrds-www.wharton.upenn.edu/documents/2250/IBES_Webinar_Brief_QA_Clean_Final.pdf) |
| Welch (2000), JFE 58(3), 369–396 | [Author copy](https://www.ivo-welch.org/research/journalcopy/welch2000herding.pdf) |
| Womack (1996), JF 51(1), 137–167 | [Wiley](https://onlinelibrary.wiley.com/doi/10.1111/j.1540-6261.1996.tb05205.x) |
| Wu & Zang (2009), JAE 47(1–2), 59–86 | [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0165410108000748) |

---

## Unverified: do not rely on without checking

Each item below appeared in an earlier version of this report. None is used in the body above; where a conclusion needed it, a verified source or a narrower claim took its place.

- **"24% vs 14%" one-year forecast returns for anomaly-shorts vs longs (attributed to an Engelberg et al. working paper).**
    - *Tried:* the published abstract (45% vs 33%) and the December 2017 and February 2018 working papers (44% vs 31%). None gives 24% vs 14%.
    - *Replaced by:* the published and working-paper figures.
- **Brav & Lehavy's buy-and-hold range of −3.96% to +3.21% (from a secondary source).**
    - *Tried:* the authors' copy of the paper and SSRN. Neither contains these numbers.
    - *Replaced by:* the paper's Table IV six-month CARs.
- **"About 2.3% of targets have non-12-month horizons" (Bradshaw, Brown & Huang 2013).**
    - *Tried:* the RAST record, the SSRN abstract and the 2005 Bradshaw & Brown draft. The draft instead says more than 92% of horizon-flagged targets are 12-month.
    - *Narrowed to:* "filter to 12-month targets".
- **"Return predictability from target upside is mainly at the 1-month horizon" (attributed to Da, Hong & Lee 2016).**
    - *Tried:* the authors' full copy of the paper. It holds portfolios for one month but makes no claim that predictability is concentrated there.
    - *Removed.*
- **Finnhub plan details:** free monthly recommendation trends; premium price-target consensus history, broker upgrade/downgrade events "20 years on top plans", and EPS/revenue estimates with "20+ years historical".
    - *Tried:* Finnhub's API documentation pages. They render only with JavaScript, and the fetch returned no content.
    - *Not used.* Check finnhub.io/docs before relying on Finnhub.
- **Yahoo Finance / yfinance:** current targets and estimates, plus a dated upgrade/downgrade log that includes prior and current targets.
    - *Not re-opened in this pass. Not used.*
- **Stickel (1991) page range 402–416.**
    - *Tried:* the DOI record and the AAA issue page. Both confirm the article in volume 66, issue 2, but neither shows page numbers. JSTOR did not load.
    - *Body cites the volume and issue only.*
- **Exact long-short spreads in Jegadeesh, Kim, Krische & Lee (2004).**
    - *Tried:* the journal PDF. The extracted text covered the introduction and sample but not the return tables.
    - *Body states the direction and significance only.* This is a gap, not a disputed claim.
- **Per-signal post-publication decay for analyst signals (McLean & Pontiff 2016), and per-signal t-statistics in Chen & Zimmermann.**
    - *Not extracted.* Both papers' downloadable data files give them.
