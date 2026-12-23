# Price-Based Signals for US Large and Mid Caps: Literature Review (final, citation-checked)

As of 3 December 2026. Prepared for an explainable stock-scoring model of US large caps (S&P 500) and mid caps (S&P 400). The model is tested point in time, long-only, with monthly rebalancing.

---

## About this version

All 54 works cited in the original research report exist. One of them, arXiv 2206.15365, had the wrong authors. This version adds one source the original lacked (Guo, Kassa & Ferguson 2014), and on 23 December 2026 another (Avramov, Kaplanski & Subrahmanyam 2021, Section 8), which changed the line on moving averages for ranking stocks; one dead link came off that day. On 24 December 2026 three places were put right: whose figure −1.99% is (Section 3), the one month that Novy-Marx & Velikov's industry momentum ranks on (Section 2b), and Hou, Xue & Zhang's longer holds of the 52-week high, which were missing (Section 4).

Two rounds of checking were done:

- **Round 1.** Each work was looked up on its publisher page, DOI, RePEc, SSRN, NBER, arXiv or the authors' own PDF. Headline numbers were compared with the paper's text or tables.
- **Round 2.** Every figure still unverified after round 1 was looked up again in a primary source opened directly. Of 19 such items, 15 are now confirmed and are cited without a flag below.
    - Two did not match their source and were replaced: the BAB large-stock alpha, and the Stambaugh-Yu-Yuan ratio.
    - Two still could not be found in a primary source.
    - Everything that could not be confirmed, including figures dropped in round 1, is listed in the final section, "Unverified: do not rely on without checking".

Corrections to the original report that change a conclusion:

1. **IVOL/MAX is weak.** Bali, Cakici & Whitelaw (2011) find that controlling for MAX *reverses* the IVOL relation. Hou, Xue & Zhang (2020) find both AHXZ's IVOL and BCW's MAX fail to replicate with NYSE breakpoints and value weights.
2. **Short-term reversal in large caps is more nuanced.** de Groot, Huij & Zhou (2012) report 30–50 bps per week net of costs in large caps, using cost-aware construction. Da, Liu & Schaumburg (2014) find within-industry residual reversal works among large, analyst-covered stocks. The raw monthly signal still fails after costs.
3. **Trading-cost capacity figures were wrong.** Frazzini, Israel & Moskowitz use live trades from 1998–2011. UMD's US break-even size is $52bn and short-term reversal's is $9.5bn. Optimized momentum reaches $122bn *globally*.
4. **Volatility management helps momentum specifically, not strategies in general** (Cederburg et al. 2020).
5. **Moskowitz & Grinblatt's 1-month/1-month industry momentum** is 1.05% a month (t = 5.63), not 0.81%.
6. **The 52-week-high crash paper** is Byun & Jeon (2023, *FAJ* 79(2):120–139). It finds crashes "significantly attenuated", not eliminated.
7. **Technical rules: added evidence.** Han, Yang & Zhou find the high-minus-low timing advantage of a 200-day moving average is insignificant (2.66% a year). Sullivan, Timmermann & White's out-of-sample failure is now confirmed from the paper.
8. **Correction to round 1 itself.** Round 1 said Chen & Zimmermann's "74%" figure could not be found. It is in arXiv 2209.13623, Figure 2, and is restored below.

---

## Bottom line

Yes, but only two price signals have evidence strong enough to anchor a long-only, monthly-rebalanced model of US large and mid caps. They are 12-1 month momentum (preferably residual or risk-managed) and low volatility or low beta. Nearness to the 52-week high and industry momentum are useful only as refinements of momentum. IVOL/MAX is at most a light exclusion screen. One-month reversal and popular technical indicators (golden cross, RSI, MACD, Bollinger bands) do not survive realistic costs and data-snooping controls in liquid US stocks.

- **Include:** 12-1 momentum (or residual momentum) and low volatility/low beta. Both replicate with value weights and NYSE breakpoints and hold up in large caps.
    - Israel & Moskowitz (2013) find momentum profits "exhibit no reliable relation with size" over 86 years.
    - Baker, Bradley & Wurgler (2011) find low-volatility and low-beta quintiles beat high-risk quintiles among the top 1,000 US stocks.
- **Refinements, not core signals:** 52-week-high nearness and 6–12-month industry momentum. Their headline results rest on equal weighting and overlap heavily with stock momentum.
- **IVOL/MAX: weak; screen at most.** The effect does not replicate under NYSE breakpoints and value weights, and it reverses once MAX is controlled for.
- **Exclude:** raw 1-month reversal and technical rules.
    - In Novy-Marx & Velikov's value-weighted tests, short-term reversal turns over 90.87% a month, costs 1.65% a month, and nets −1.28% a month (t = −6.02).
    - Data-snooping-corrected studies find technical-rule profits on the DJIA and S&P 500 vanish out of sample or after low trading costs.

---

## Key findings

1. **Replication context matters more than any single paper.**
    - McLean & Pontiff (2016, *JF* 71(1):5–32) study 97 predictors. Long-short returns are 26% lower out of sample and 58% lower after publication.
    - Hou, Xue & Zhang (2020, *RFS* 33(5):2019–2133) use NYSE breakpoints and value weights. Under that method, 65% of 452 anomalies fail |t| ≥ 1.96 and 82% fail a 2.78 hurdle. That includes 96% of the trading-frictions category, which holds the volatility, MAX, reversal and liquidity signals.
    - In that study the momentum category replicates at 63.2% and "price momentum fares well". Short-term reversal earns only −0.27% a month (t = −1.4) and is "mostly driven by microcaps".
    - Jensen, Kelly & Pedersen (2023, *JF* 78(5):2465–2518) build "a new global data set of 153 factors across 93 countries". Their Bayesian model gives an 82.4% US replication rate overall, 77.3% in mega caps and 79.8% in large caps.
    - The two studies differ in their statistical approach (Bayesian vs. frequentist), sort design (terciles with capped value weights vs. deciles) and sample length.
2. **Microcaps and equal weighting are the main reasons studies disagree.** In Hou, Xue & Zhang, microcaps are 3.2% of market cap but 60.7% of stocks. Signals that rest on equal-weighted sorts of all CRSP stocks weaken sharply in a value-weighted S&P 500 universe. That covers short-term reversal, the 52-week high, BAB as originally built, and parts of the IVOL literature.
3. **Momentum is the strongest price signal for large caps.**
    - Israel & Moskowitz (2013, *JFE* 108(2):275–301) find that "long positions make up almost all of size, 60% of value, and half of momentum profits". They also find momentum profits "exhibit no reliable relation with size".
    - Asness, Frazzini, Israel & Moskowitz (2014) summarise this as momentum being "almost equally as strong among large caps as it is among small caps".
    - Jegadeesh & Titman (2001) find winners beat losers by 1.39% a month in 1990–1998. That sample excludes stocks under $5 and the smallest NYSE decile.
4. **Low risk works long-only and in large caps, mainly as better risk-adjusted return.** Since 2012, MSCI USA Minimum Volatility trailed MSCI USA in 10 of 14 calendar years (table in Section 5).
5. **Crash management works for momentum, not in general.**
    - Barroso & Santa-Clara (2015) nearly double momentum's Sharpe ratio (0.53 to 0.97).
    - Daniel & Moskowitz (2016) show crashes are partly forecastable.
    - Across 103 strategies, Cederburg et al. (2020) find volatility management wins 53 times and loses 50 times. Its significant gains are concentrated in momentum.

---

## 1. 12-1 month momentum (Jegadeesh & Titman; Fama-French UMD)

Momentum is the best-supported price signal for large caps, and roughly half its profit sits on the long side.

**Papers:** Jegadeesh & Titman (1993, *JF* 48(1):65–91); Jegadeesh & Titman (2001, *JF* 56(2):699–720); the Ken French Mom/UMD factor; Israel & Moskowitz (2013); Asness, Frazzini, Israel & Moskowitz, "Fact, Fiction, and Momentum Investing" (*Journal of Portfolio Management*, 2014).

**Sample:** JT 1993 used CRSP stocks from January 1965 to December 1989 in equal-weighted deciles, microcaps included. Israel & Moskowitz used 86 years of US data split by NYSE size groups.

**Definition:** rank stocks on cumulative return over months t−12 to t−2, skipping the latest month. UMD uses value-weighted 2×3 size × prior-return sorts with NYSE breakpoints.

$$MOM_{i,t}=\prod_{k=2}^{12}(1+r_{i,t-k})-1$$

Copyable LaTeX: `MOM_{i,t}=\prod_{k=2}^{12}(1+r_{i,t-k})-1`

**Effect size:**

- JT 1993 Table I: the 6/6 strategy earns 0.95% a month (t = 3.07). The best cell, 12-month formation and 3-month holding, earns 1.31% (t = 3.74), or 1.49% (t = 4.28) with a one-week skip.
- Barroso & Santa-Clara (2015), 1927:03–2011:12: WML momentum earned 14.46% a year with 27.53% volatility. Its Sharpe ratio was 0.53, excess kurtosis 18.24, skewness −2.47, and worst month −78.96%.

**Long-only:** Israel & Moskowitz attribute half of momentum profits to the long side. No verified source reports a single top-quintile excess return over the S&P 500. Measure it in your own backtest.

**Out of sample and after publication:**

- JT 2001 report 1.39% a month in 1990–1998.
- Hou, Xue & Zhang's NYSE value-weighted 6/6 strategy earns 0.82% a month (t = 3.5), versus 1.1% in JT.
- Israel & Moskowitz find variation over time "consistent with random chance".

**Large vs. mid caps:** momentum shows no reliable relation with size. No published study found tests the S&P 400 on its own. Mid caps fall mostly in JKP's "large" bucket (50th–80th NYSE percentile) and the upper "small" bucket. That mapping is an approximation, not a published test.

**Since 2010:**

- Momentum suffered a rebound crash in 2009 (Daniel & Moskowitz 2016).
- On 9 November 2020, Bloomberg reported the momentum factor fell 3.4% in early New York trading. That was the largest intraday drop since its records began in 2000.
- MSCI reported its Barra momentum factor lost nearly 5% that day, after showing high crowding since early April 2020.
- Premialab noted the shock spilled over into low-volatility and quality factors.
- Take exact UMD returns from Ken French's library.

**Trading costs:**

- Frazzini, Israel & Moskowitz (AQR working paper, December 2012) use nearly $1 trillion of live trades across 19 developed markets from 1998–2011.
    - UMD's US break-even fund size is $52bn.
    - Optimized momentum within 1% tracking error reaches $122bn globally.
    - The authors are AQR-affiliated.
- Novy-Marx & Velikov (NBER w20721; *RFS* 29(1):104–147, 2016):
    - Table 3: value-weighted momentum earns 1.33% a month gross. It turns over 34.52% a month and costs 0.65% a month, leaving 0.68% net (t = 2.45).
    - Table 8, Panel A: a 10%/20% buy/hold spread raises the net return to 0.85% a month (t = 3.35), with turnover of 18.82%.

---

## 2. Residual momentum and industry momentum

Residual momentum improves risk-adjusted momentum returns, though the evidence comes largely from one research group. Industry momentum mostly repeats stock momentum, and its 1-month version fails after costs.

### 2a. Residual (idiosyncratic) momentum

**Papers:** Blitz, Huij & Martens (2011, *Journal of Empirical Finance* 18(3):506–521); Huij & Lansdorp (2017, SSRN 2929306); Blitz, Hanauer & Vidojevic (2020, *International Review of Economics & Finance* 69:932–957).

**Definition** (verified in the BHM accepted manuscript):

- Regress monthly excess returns on the FF3 factors over 36-month rolling windows, "from t-36 until t-1".
- Rank on the 12-1M residual return "standardized by its standard deviation over the same period".
- Only stocks with a full 36-month history qualify. The sample is CRSP stocks from 1926 to 2009, excluding stocks priced below $1.

$$r_{i,\tau}-r_{f,\tau}=\alpha_i+\beta_i MKT_\tau+s_i SMB_\tau+h_i HML_\tau+\varepsilon_{i,\tau}$$

Copyable LaTeX: `r_{i,\tau}-r_{f,\tau}=\alpha_i+\beta_i MKT_\tau+s_i SMB_\tau+h_i HML_\tau+\varepsilon_{i,\tau}`

$$RMOM_{i,t}=\frac{\sum_{k=2}^{12}\hat{\varepsilon}_{i,t-k}}{\hat{\sigma}\left(\hat{\varepsilon}_{i,t-12:t-2}\right)}$$

Copyable LaTeX: `RMOM_{i,t}=\frac{\sum_{k=2}^{12}\hat{\varepsilon}_{i,t-k}}{\hat{\sigma}\left(\hat{\varepsilon}_{i,t-12:t-2}\right)}`

**Effect size:**

- BHM find residual momentum earns risk-adjusted profits "about twice as large" as total-return momentum, and that it is "more consistent over time" and "less concentrated in the extremes".
- Blitz, Hanauer & Vidojevic describe BHM 2011 as halving volatility without a significant loss of return, which doubles the Sharpe ratio.
- BHV's own finding is that idiosyncratic momentum is not explained by conventional momentum or recent factor models, and that it works in developed and emerging markets.

**Out of sample:** Huij & Lansdorp's abstract says the results are robust across global universes and in periods after the first publication. The subperiod detail is in the Unverified section. Most of this evidence comes from Robeco-affiliated authors.

**Size:** less concentration in the extremes favours large-cap use. No S&P 500- or S&P 400-specific test exists.

### 2b. Industry momentum

**Paper:** Moskowitz & Grinblatt (1999, *JF* 54(4):1249–1290). The sample runs from July 1963 to July 1995 and uses 20 value-weighted industries, long the top 3 and short the bottom 3.

**Effect size:**

- The 6/6 strategy earns 0.43% a month (t = 4.24).
- The 1-month/1-month strategy earns 1.05% a month (t = 5.63). It falls to 0.01% when a month is skipped. The authors say its turnover "would seem to preclude profits after transaction costs".
- Adjusting individual-stock 6/6 momentum for industry cuts profits to "a marginally significant (t-statistic = 2.04) 13 basis points per month".
- The 12-month/6-month figure is in the Unverified section.

**Conflicting evidence:**

- George & Hwang (2004) find the 52-week high "dominates and improves upon" both individual and industry past returns.
- Novy-Marx & Velikov's industry momentum ranks 49 industries on the past month's return alone, not on six months'. It earns 0.93% a month gross. It turns over 90.13% and costs 1.22% a month, netting −0.29% (t = −1.20).
- With a 10%/50% buy/hold spread, turnover falls to 57.36% and net return is −0.02% (t = −0.09) (Table 8, Panel B).

**Implication:** avoid the 1-month version. A 6–12-month industry component is defensible inside momentum, but it is largely the same bet.

---

## 3. Short-term (1-month) reversal

Raw 1-month reversal fails after costs in a value-weighted, monthly-rebalanced large-cap portfolio. Residual or within-industry versions can survive among large caps, but they need weekly trading or cost-aware construction that a monthly long-only score cannot provide.

**Papers:**

- Jegadeesh (1990, *JF* 45(3):881–898).
- Lehmann (1990, *QJE* 105(1)), on weekly reversal.
- de Groot, Huij & Zhou (2012, *Journal of Banking & Finance* 36).
- Blitz, Huij, Lansdorp & Verbeek (2013, *Journal of Financial Markets* 16(3):477–504).
- Da, Liu & Schaumburg, "A Closer Look at the Short-Term Return Reversal" (*Management Science* 60(3):658–674, 2014; earlier NY Fed Staff Report 513, 2011).

$$STR_{i,t}=-\,r_{i,t-1}$$

Copyable LaTeX: `STR_{i,t}=-\,r_{i,t-1}`

**Effect size:**

- Jegadeesh (1990), 1934–1987: the extreme-decile difference in abnormal returns is 2.49% a month. Those deciles are formed from regression-based return forecasts.
- Hou, Xue & Zhang: the prior-month sort earns −0.27% a month (t = −1.4) with NYSE breakpoints and value weights. They quote −1.99% (t = −12.55) as Jegadeesh's (1990) own figure, with NYSE-Amex-NASDAQ breakpoints and equal weights. Their own run of that design gives −2.57% (t = −9.22).
- Da, Liu & Schaumburg (1982–2009, larger, analyst-covered stocks):
    - The standard strategy earns 0.67% a month (t = 2.53), with an insignificant three-factor alpha of 0.33%.
    - The within-industry residual strategy has a three-factor alpha of 1.34% a month (t = 9.28), "four times" the standard strategy's.

**Large caps and costs:**

- Novy-Marx & Velikov (value-weighted, NYSE deciles, 1963–2012):
    - gross 0.37% a month, turnover 90.87%, costs 1.65%;
    - net −1.28% a month (t = −6.02);
    - with a 10%/50% buy/hold spread, still −0.72% (t = −3.78).
- Frazzini, Israel & Moskowitz: short-term reversal's US break-even size is $9.5bn.
- de Groot, Huij & Zhou: cost drag comes mainly from trading small caps. A large-cap universe with turnover-reducing construction leaves 30–50 bps per week net of costs.
- Blitz et al. (2013, January 1929–December 2010):
    - Residual reversal earns about twice the risk-adjusted return of conventional reversal.
    - It stays significant net of costs in the 500 or 100 largest US stocks after 1990, while conventional reversal nets about zero or less.

**Implication for a monthly long-only composite:** give raw 1-month reversal zero weight. At most, use a small "don't buy right after a huge one-month spike" tie-breaker.

---

## 4. Nearness to the 52-week high

The 52-week-high effect matches momentum in equal-weighted all-stock samples but is weak on its own in value-weighted large caps. Its best use is as a secondary sort within momentum.

**Paper:** George & Hwang (2004, *JF* 59(5):2145–2176). The sample is all CRSP stocks from July 1963 to December 2001, equal-weighted. The strategy is long the top 30% and short the bottom 30% by price relative to the 12-month high, held for 6 months.

$$NH_{i,t}=\frac{P_{i,t}}{\max_{d\in[t-252,\,t]}P_{i,d}}$$

Copyable LaTeX: `NH_{i,t}=\frac{P_{i,t}}{\max_{d\in[t-252,\,t]}P_{i,d}}`

**Effect size:**

- Table I, all months: the 52-week-high strategy earns 0.45% a month (t = 2.00), against 0.48% (t = 2.35) for JT and 0.45% (t = 3.43) for MG.
- Table II, excluding January: 1.23% (t = 7.06) against 1.07% (t = 6.97) for JT. In January the 52-week-high winner-minus-loser return is −8.27%, because losers rebound (+12.11%).
- Table V, Fama-MacBeth regressions: raw returns are 0.65% a month for the 52-week high, against 0.38% for JT and 0.25% for MG. The original report wrongly called these "pairwise comparisons". Returns do not reverse in the long run.

**Conflicting evidence:**

- Barroso & Wang, "What explains price momentum and 52-week high momentum when they really work?", working paper (February 2021):
    - George & Hwang's equal-weighted setting "implicitly overweights micro- and small-cap stocks".
    - With value weights over January 1927–December 2019, the 52-week high does worse than price momentum, and "except for small caps, price momentum is a stronger anomaly than 52-week high".
    - Unconditionally, "price momentum, in fact, fully subsumes 52-week high momentum". Conditionally, the 52-week high is not subsumed after calm periods.
    - Both strategies earn no premium after bear markets or high volatility.
- Hou, Xue & Zhang (2020), Table 3, high less low decile with NYSE breakpoints and value weights, by the length of the hold:
    - one month, 0.13% a month (t = 0.38);
    - six months, George & Hwang's own hold, 0.56% a month (t = 2.01);
    - twelve months, 0.45% a month (t = 1.88).
    - So with value weights the six-month hold passes 1.96 and the one-month hold is not significant.
- Liu, Liu & Ma (2011, *JIMF* 30(1):180–204) find profits in 18 of 20 international markets, significant in 10. They are "no longer significant in most markets once transaction costs are taken into account".

**Use alongside momentum:**

- Byun & Jeon, "Momentum Crashes and the 52-Week High" (2023, *Financial Analysts Journal* 79(2):120–139):
    - A surge of speculation in stocks far from their 52-week highs partly explains momentum crashes.
    - A momentum strategy made neutral to the 52-week-high effect has "significantly attenuated" crashes and a higher Sharpe ratio across sub-periods and markets.
    - Long-only reading: prefer momentum winners that sit near their highs.
- Informed Momentum, "Buy High, Sell Higher" (2026), a practitioner note that is not peer-reviewed:
    - It covers nine universes, including US large, mid and small caps (June 1988–December 2025) and non-US and global indices (June 2006–December 2025).
    - In MSCI ACWI Small Cap, sorting the top momentum quintile on 52-week-high proximity gives a top-half minus bottom-half spread of 0.27% a month (t = 2.55). That is small caps, not your universe.

**Large and mid caps:** weak as a standalone signal; plausible as a secondary sort within momentum in both universes.

---

## 5. Low volatility, minimum volatility and betting-against-beta

Long-only low-volatility and low-beta tilts beat high-risk stocks among the 1,000 largest US stocks from 1968–2008. Frazzini-Pedersen BAB, by contrast, owes most of its performance to small stocks.

**Papers:** Baker, Bradley & Wurgler (2011, *FAJ* 67(1):40–54); Frazzini & Pedersen (2014, *JFE* 111(1):1–25); Novy-Marx & Velikov (2022, *JFE* 143(1):80–106).

**Baker, Bradley & Wurgler (2011):**

- Method: CRSP data from January 1968 to December 2008. Stocks are sorted into quintiles on trailing volatility or beta, using up to 60 months of data and at least 24 months of history. Portfolios are cap-weighted and rebalanced monthly, with no transaction costs.
- All stocks:
    - $1 in the lowest-volatility quintile grew to $59.55 ($10.12 real); $1 in the highest fell to $0.58.
    - Low beta grew to $60.46, against $3.77 for high beta.
- Top 1,000 stocks:
    - low volatility $53.81 vs. high volatility $7.35;
    - low beta $78.66 vs. high beta $4.70.
- These are long-only quintiles, the format closest to your design. The text reports cumulative wealth, not alphas.

$$\sigma_{i,t}=\sqrt{12}\;\mathrm{sd}\left(r_{i,t-60},\dots,r_{i,t-1}\right)$$

Copyable LaTeX: `\sigma_{i,t}=\sqrt{12}\;\mathrm{sd}\left(r_{i,t-60},\dots,r_{i,t-1}\right)`

**Frazzini & Pedersen (2014):**

- Sample: US CRSP common stocks, January 1926 to March 2012.
- Construction: long low-beta stocks levered to beta 1, short high-beta stocks de-levered to beta 1. Stocks are rank-weighted.
- Beta estimation:
    - "a one-year rolling standard deviation for volatilities and a five-year horizon for the correlation", using daily and overlapping three-day log returns;
    - shrinkage with "w=0.6 and βXS=1".
- Table 3:
    - excess return 0.70% a month (t = 7.12);
    - CAPM alpha 0.73% (t = 7.44) and three-factor alpha 0.73% (t = 7.39);
    - four-factor alpha 0.55% (t = 5.59);
    - Sharpe ratio 0.78.

$$\hat{\beta}^{TS}_i=\hat{\rho}_{i,m}\,\frac{\hat{\sigma}_i}{\hat{\sigma}_m},\qquad \hat{\beta}_i=0.6\,\hat{\beta}^{TS}_i+0.4$$

Copyable LaTeX: `\hat{\beta}^{TS}_i=\hat{\rho}_{i,m}\,\frac{\hat{\sigma}_i}{\hat{\sigma}_m},\qquad \hat{\beta}_i=0.6\,\hat{\beta}^{TS}_i+0.4`

**Critique, Novy-Marx & Velikov (2022):**

- BAB's rank weighting "effectively, but non-transparently" equal-weights stocks. For each dollar invested, BAB commits on average $1.05 to stocks in the bottom 1% of market cap.
- Its non-standard beta estimator creates predictable biases.
- Value-weighted BAB earns 0.55% a month (t = 3.47), with a Sharpe ratio less than half of BAB's. Its five-factor alpha is only 0.24% a month and insignificant, because it loads on profitability and investment.
- In the 2018 working-paper version, BAB built without the smallest NYSE decile has a five-factor generalized alpha of 15 bps a month (t = 1.23). This replaces the original report's "largest-decile" figure, which is not in the paper (see the Unverified section).

**Implication:** in S&P 500/400 stocks, use a cap-aware, standard low-volatility or low-beta score, not FP-style rank-weighted leverage.

**Since 2010:** low volatility protected in 2022 but lagged badly in the rallies of 2013, 2020 and 2023–2025.

| Year | MSCI USA Min Vol (net, %) | MSCI USA (net, %) | Difference (pts) |
| --- | --- | --- | --- |
| 2025 | 7.31 | 17.31 | −10.0 |
| 2024 | 15.38 | 24.58 | −9.2 |
| 2023 | 9.14 | 26.49 | −17.4 |
| 2022 | −9.67 | −19.85 | +10.2 |
| 2021 | 20.43 | 26.45 | −6.0 |
| 2020 | 5.09 | 20.73 | −15.6 |
| 2019 | 27.09 | 30.88 | −3.8 |
| 2018 | 0.87 | −5.04 | +5.9 |
| 2017 | 18.41 | 21.19 | −2.8 |
| 2016 | 9.84 | 10.89 | −1.1 |
| 2015 | 4.92 | 0.69 | +4.2 |
| 2014 | 15.76 | 12.69 | +3.1 |
| 2013 | 24.37 | 31.79 | −7.4 |
| 2012 | 10.20 | 15.33 | −5.1 |

Source: MSCI USA Minimum Volatility (USD) net-return factsheet, 30 October 2026. The gross factsheet confirms the original report's gross figures (e.g. 5.76% vs. 21.37% in 2020). These are long-only index returns; the Min Vol index is optimized on the MSCI USA large and mid-cap universe.

---

## 6. Idiosyncratic volatility (IVOL) and MAX

The IVOL anomaly is fragile. It fails to replicate under NYSE breakpoints and value weights, disappears in equal-weighted portfolios, and reverses once MAX is controlled for. For a long-only S&P 500/400 model it supports at most a light exclusion of extreme lottery-like names.

**Ang, Hodrick, Xing & Zhang (2006, *JF* 61(1):259–299):**

- Sample: July 1963 to December 2000.
- Definition: IVOL is the standard deviation of daily FF3 residuals over the past month. Stocks are sorted into value-weighted quintiles and held for 1 month.
- Table VI: the top-minus-bottom quintile return is −1.06% a month (t = −3.10), with a three-factor alpha of −1.31% (t = −7.00).
- The top IVOL quintile earns −0.02% a month and holds 1.9% of market value.
- Controlling for size, the 5−1 FF3 alpha is −1.04% (t = −5.69). This is from the working-paper version, where the table is numbered 9.
- AHXZ (2009, *JFE* 91(1):1–23) find −1.31% a month across 23 developed markets.

$$IVOL_{i,t}=\mathrm{sd}\left(\hat{\varepsilon}_{i,d}\right),\quad d\in\text{month }t-1,\;\; r_{i,d}-r_{f,d}=a_i+b_iMKT_d+s_iSMB_d+h_iHML_d+\varepsilon_{i,d}$$

Copyable LaTeX: `IVOL_{i,t}=\mathrm{sd}\left(\hat{\varepsilon}_{i,d}\right),\quad d\in\text{month }t-1,\;\; r_{i,d}-r_{f,d}=a_i+b_iMKT_d+s_iSMB_d+h_iHML_d+\varepsilon_{i,d}`

**Critiques:**

- **Bali & Cakici (2008, *JFQA* 43(1):29–58):** across data frequencies, weighting schemes, breakpoints and samples, there is "no robustly significant relation" between IVOL and expected returns.
- **Fu (2009, *JFE* 91(1):24–37):** finds a positive relation using EGARCH-estimated expected IVOL, and attributes AHXZ's result to reversal in small high-IVOL stocks.
    - Guo, Kassa & Ferguson (*JFQA*, 2014) show the positive EGARCH relation is spurious when the month-t return enters the estimation. It becomes negligible using returns only up to t−1.
- **Bali, Cakici & Whitelaw (2011, *JFE* 99(2):427–446), "Maxing out":**
    - The low-minus-high MAX difference exceeds 1% a month.
    - In value-weighted IVOL deciles, deciles 1–7 earn about 1% a month. Low-minus-high IVOL earns 0.93% (four-factor alpha difference 1.33%). There is no effect in equal-weighted portfolios.
    - After controlling for MAX in equal-weighted portfolios, high-IVOL stocks earn about 0.98% a month *more* (t = 4.88). The authors conclude "there is no idiosyncratic volatility puzzle".
- **Hou, Xue & Zhang (2020):** AHXZ's idiosyncratic, total and systematic volatility and BCW's MAX all fail to replicate with NYSE breakpoints and value weights. Equal-weighted sorts do not revive IVOL.
- **Stambaugh, Yu & Yuan (2015, *JF* 70(5):1903–1948):**
    - The IVOL–return relation is negative among overpriced stocks and positive among underpriced ones; the negative side is stronger, especially for stocks that are hard to short.
    - In the NBER working paper (w18560, November 2012), the high-minus-low IVOL difference is −1.77% a month among the most overpriced stocks and +0.52% among the most underpriced, a ratio of 3.4 times.
    - An October 2013 draft reports 3.2 times. The original report's "3.7 times" is in the Unverified section.

$$MAX_{i,t}=\max_{d\in\text{month }t-1} r_{i,d}$$

Copyable LaTeX: `MAX_{i,t}=\max_{d\in\text{month }t-1} r_{i,d}`

**Implication:** treat IVOL/MAX as a short-side, small-stock, hard-to-short phenomenon. In a long-only S&P 500/400 model, at most exclude the extreme top decile of MAX. Never reward low IVOL linearly. With a low-volatility pillar in place, the screen adds little.

---

## 7. Momentum crashes: prediction and management

Momentum crashes are partly predictable, and scaling momentum by its own recent volatility nearly doubles its Sharpe ratio. Volatility management does not help strategies in general.

**Daniel & Moskowitz (2016, *JFE* 122(2):221–247):**

- The US sample runs from 1927:01 to 2013:03 (NBER w20439).
- Crashes are "partly forecastable". They occur in panic states, after market declines and when volatility is high, at the same time as market rebounds.
- A dynamic strategy based on forecast mean and variance "approximately doubles the alpha and Sharpe ratio" of static momentum.

**Barroso & Santa-Clara (2015, *JFE*), "Momentum has its moments":**

- Method: scale WML by a variance forecast built from the previous 126 daily returns, targeting 12% annualized volatility.
- Over 1927:03–2011:12, the Sharpe ratio rises from 0.53 to 0.97.
- Excess kurtosis falls from 18.24 to 2.68, and skewness improves from −2.47 to −0.42.
- Turnover is 74% a month for plain momentum and 75% for the managed version (1951–2010).
- The round-trip cost that would remove significance is 1.75 percentage points, against 1.27 for plain momentum (38% higher).

$$WML^{*}_{t}=\frac{\sigma_{\text{target}}}{\hat{\sigma}_{WML,t}}\,WML_t,\qquad \hat{\sigma}^2_{WML,t}=21\sum_{j=0}^{125}\frac{r^2_{WML,d_{t-1}-j}}{126}$$

Copyable LaTeX: `WML^{*}_{t}=\frac{\sigma_{\text{target}}}{\hat{\sigma}_{WML,t}}\,WML_t,\qquad \hat{\sigma}^2_{WML,t}=21\sum_{j=0}^{125}\frac{r^2_{WML,d_{t-1}-j}}{126}`

**Moreira & Muir (2017, *JF* 72(4):1611–1644)** extend volatility management to the market, value, momentum, profitability, ROE, investment and currency-carry factors.

**Critique, Cederburg, O'Doherty, Wang & Yan (2020, *JFE* 138(1):95–117):**

- Across 103 strategies, managed versions have the higher Sharpe ratio in 53 cases and the originals in 50. Only 8 of the managed wins are significant.
- All 9 momentum strategies improve, 5 of them significantly. Profitability, trading and value each have one significant gain.
- Real-time combination strategies beat the originals on Sharpe ratio in only 45 of 103 cases, because the in-sample spanning regressions are structurally unstable.

**Long-only translation:**

- A long-only composite cannot short losers, which is where crash losses concentrate. It is still exposed: after a bear market its winners tend to be low-beta defensives, so it is underweight the high-beta stocks that lead the rebound.
- Options with evidence behind them:
    1. Cut momentum's weight when the momentum factor's recent volatility is high.
    2. Cut it after bear markets with high market volatility.
    3. Use residual momentum.
    4. Prefer winners near their 52-week highs.

---

## 8. Technical indicators and data-snooping tests

Once corrected for data snooping, simple technical rules show no exploitable profit on the DJIA or S&P 500. The positive evidence that remains concerns market timing or small, high-volatility stocks, not ranking large caps against each other.

**Baseline:** Brock, Lakonishok & LeBaron (1992, *JF* 47(5):1731–1764) tested moving-average and trading-range-break rules on the DJIA from 1897–1986 and found "strong support for the technical strategies".

**Data-snooping corrections:**

- **Sullivan, Timmermann & White (1999, *JF* 54(5):1647–1691):** White's Reality Check on an expanded rule universe and 100 years of daily DJIA data.
    - Over the full sample, the best rules survive the adjustment: "the results of BLL appear to be robust to data-snooping".
    - But "the superior performance of the best technical trading rule is not repeated in the out-of-sample experiment" (1987–1996). The best full-universe rule's adjusted p-value there is 0.341.
    - On S&P 500 futures (1984–1996), the best rule's adjusted p-value is about 0.90.
- **Hsu & Kuan (2005), "Reexamining the Profitability of Technical Analysis with Data Snooping Checks"** (*Journal of Financial Econometrics* 3(4):606–628). The original report used the working-paper title.
    - Using White's Reality Check and Hansen's SPA test, they find significantly profitable rules for the NASDAQ Composite and Russell 2000 but not for the DJIA or S&P 500.
- **Bajgrowicz & Scaillet (2012, *JFE* 106(3):473–491):** false-discovery-rate control on DJIA data from 1897–2011.
    - "An investor would never have been able to select ex ante the future best-performing rules."
    - Even in-sample, "the performance is completely offset by the introduction of low transaction costs."
- **Hansen (2005, *Journal of Business & Economic Statistics* 23(4))** proposes the SPA test, which is more powerful than the Reality Check and less sensitive to poor and irrelevant alternatives.
- **Park & Irwin (2007, *Journal of Economic Surveys* 21(4):786–826):**
    - Early studies found technical rules profitable in foreign-exchange and futures markets but not in stocks.
    - Of 95 modern studies, 56 are positive, 20 negative and 19 mixed, with profits "at least until the early 1990s".
    - Most studies suffer from data snooping, ex post rule selection and weak handling of risk and costs.

**Han, Yang & Zhou (2013, *JFQA* 48(5):1433–1461):**

- They apply 10-, 20-, 50-, 100- and 200-day moving-average timing to equal-weighted NYSE/AMEX volatility-decile portfolios, from 1 July 1963 to 31 December 2009. The rule holds the portfolio above its moving average, otherwise T-bills.
- High-volatility portfolios earn large abnormal returns, more than momentum.
- The advantage shrinks with lag length: the high-minus-low difference is "only 2.66% and insignificant when L = 200".
- This is portfolio-level timing concentrated in high-volatility stocks. It is not evidence that a 50/200-day golden cross ranks S&P 500 stocks.

$$S_{i,t}=\mathbf{1}\left[MA^{50}_{i,t}>MA^{200}_{i,t}\right],\qquad MA^{L}_{i,t}=\frac{1}{L}\sum_{j=0}^{L-1}P_{i,t-j}$$

Copyable LaTeX: `S_{i,t}=\mathbf{1}\left[MA^{50}_{i,t}>MA^{200}_{i,t}\right],\qquad MA^{L}_{i,t}=\frac{1}{L}\sum_{j=0}^{L-1}P_{i,t-j}`

**Avramov, Kaplanski & Subrahmanyam (2021, *Review of Financial Economics* 39(2):127–145)** (added 23 Dec 2026; found by WS-06):

- They rank US stocks by the distance between a 21-day and a 200-day moving average, June 1977 to October 2015, and find that it predicts next month's return, beyond momentum too.
- Read in the October 2018 draft only. No result for large stocks alone was found in the parts searched, so it bears on US stocks in general and not on large caps.
- Its figures are in `ws-06-additions.md`, beside this file.

**Other technical papers** (none ranks large caps against each other):

- Lo, Mamaysky & Wang (2000, *JF* 55(4):1705–1765): several chart patterns "provide incremental information" for US stocks from 1962–1996, especially Nasdaq stocks.
- Neely, Rapach, Tu & Zhou (2014, *Management Science* 60(7):1772–1791): technical indicators help forecast the aggregate equity risk premium.
- Zhu & Zhou (2009, *JFE* 92(3):519–544): moving-average rules add value for asset allocation.

**RSI, MACD, Bollinger bands:** no peer-reviewed, data-snooping-controlled evidence was found that these predict the cross-section of US large-cap returns at a monthly horizon. Rated "none".

**Interpretation:** a 50/200-day crossover on one stock is mostly a noisy, lagged proxy for 6–12-month momentum. Monthly RSI and Bollinger readings mostly proxy for 1-month reversal.

---

## Where studies disagree, trading costs, and data

### Where studies disagree, and why

| Dispute | Optimistic side | Skeptical side | Main driver |
| --- | --- | --- | --- |
| Replication overall | Jensen, Kelly & Pedersen: 82.4% of US factors replicate (mega 77.3%, large 79.8%) | Hou, Xue & Zhang: 65% fail at \|t\| ≥ 1.96 | Bayesian vs. frequentist; terciles with capped value weights vs. deciles |
| 52-week high | George & Hwang: dominates momentum | Barroso & Wang (working paper): value-weighted, price momentum subsumes it except in small caps | Equal weighting overweights microcaps |
| IVOL | Ang et al.: −1.31% a month alpha | Bali & Cakici; Hou, Xue & Zhang; Bali, Cakici & Whitelaw: not robust, fails value-weighted replication, reverses after controlling for MAX | Weighting, breakpoints, lottery stocks |
| BAB | Frazzini & Pedersen: 0.70% a month, t = 7.12 | Novy-Marx & Velikov: $1.05 per dollar in the bottom 1% of stocks; value-weighted five-factor alpha insignificant | Rank (effectively equal) weighting; non-standard beta |
| Short-term reversal | Jegadeesh: 2.49% a month; residual and within-industry versions survive in large caps | Hou, Xue & Zhang and Novy-Marx & Velikov: microcap-driven; net −1.28% a month | Microcaps, about 90% monthly turnover |
| Volatility management | Moreira & Muir; Barroso & Santa-Clara | Cederburg et al.: no systematic gain outside momentum | In-sample spanning regressions vs. real-time use |
| Technical rules | Brock, Lakonishok & LeBaron; Han, Yang & Zhou | Sullivan, Timmermann & White; Bajgrowicz & Scaillet; Hsu & Kuan for DJIA and S&P 500 | Data snooping, costs, small/high-volatility samples |

**Multiple testing:**

- Harvey, Liu & Zhu (2016, *RFS* 29(1):5–68) argue a new factor needs t > 3.0. Hou, Xue & Zhang use 2.78.
- Chen (arXiv 2206.15365, sole author) bounds the false discovery rate at 25% or less in eight of nine prior studies, and 9% or less with a refined bound.
- Chen & Zimmermann (arXiv 2209.13623):
    - Publication-bias shrinkage is "only 10 to 15 percent of in-sample mean returns".
    - In the first three years after the original samples end, "74% of returns persist".
    - Returns far from the original samples decay by about 50%.
- Working rule: expect roughly half of a published spread to remain once you move to recent data and large caps.

### Trading costs and turnover at monthly rebalancing

- **Novy-Marx & Velikov (*RFS* 2016):**
    - Most anomalies with one-sided monthly turnover under 50% keep significant net spreads when designed to cut costs; few with higher turnover do.
    - Short-term reversal turns over "almost three times" as much as momentum: 90.87% vs. 34.52% a month.
    - A buy/hold spread is "the single most effective" cost fix. "The average reduction in the turnover for the twenty-three anomalies is 41%."
- **Frazzini, Israel & Moskowitz:**
    - US break-even sizes are $103bn for size, $83bn for value, $52bn for momentum and $9.5bn for short-term reversal.
    - Value plus momentum reaches about $98bn because opposing trades net out.
- **Practical rules for your model:**
    - Use rank bands, e.g. buy in the top 20% and hold until a stock drops below the top 40%.
    - Use slow inputs: 12-1 momentum, and 1-year daily or 60-month volatility.
    - Keep composite turnover well under 50% a month.

### Data needed to build each signal point in time

Every signal here can be built from prices alone. The binding constraints are survivorship-free price history that includes delisted names, delisting returns, and historical index membership. These rows are general practitioner knowledge, not claims from the cited papers.

| Need | Used by | Paid sources | Free sources | Pitfalls of free sources |
| --- | --- | --- | --- | --- |
| Daily and monthly total returns, split- and dividend-adjusted | All signals | CRSP (via WRDS), Bloomberg, Norgate, FactSet | Yahoo/Stooq-type APIs; Ken French library (factor and portfolio returns only) | Delisted stocks usually missing; "adjusted close" restated retroactively; ticker reuse; dividend errors |
| Delisting returns | Momentum, reversal, low volatility | CRSP | Essentially none | Ignoring them flatters high-volatility and short-side results and biases long-only backtests slightly upward |
| Historical S&P 500/400 membership by date | Universe definition | CRSP/Compustat index files, Norgate, Bloomberg | Partial public change lists | Using today's constituents is the largest survivorship bias in an S&P 500 backtest |
| Industry classification history (GICS/SIC) | Industry momentum, industry-neutral ranking | Compustat historical GICS | SEC EDGAR SIC codes in filing headers | EDGAR's company page shows the current SIC only; rebuild history from filing headers; free GICS history is generally unavailable |
| Market and factor returns (MKT, SMB, HML, Mom, ST_Rev, RF) | Beta, residual momentum, IVOL, evaluation | Bloomberg, MSCI Barra | Ken French data library; JKP global factor data; Chen-Zimmermann Open Source Asset Pricing | French factors are all-cap long-short: use them for residuals, not as your benchmark |
| Market cap and NYSE size breakpoints | Size buckets, value weights | CRSP, Compustat | Ken French ME breakpoints | Free shares-outstanding data is often current, not historical |

---

## Recommendations and ranked summary

Build the composite on two price pillars, momentum and low risk. Add a 52-week-high tie-breaker and volatility-based crash control on top. Leave out reversal and technical oscillators.

1. **Momentum pillar (largest price weight).** Use 12-1 total-return momentum, or residual momentum: 36-month rolling FF3 regressions, residuals summed over t−12 to t−2 and scaled by their standard deviation. Rank within sector if the model must be explainable. Use 52-week-high nearness only as a secondary sort among top momentum names.
2. **Low-risk pillar.** Use trailing 1-year daily volatility, 60-month monthly volatility or a shrunk standard beta. Expect lags in strong rallies (2020, 2023–2025) and protection in drawdowns (2022).
3. **Lottery screen (optional, light).** At most, exclude the extreme top decile of MAX. Do not reward low IVOL linearly.
4. **Crash control.** Cut momentum's weight when its trailing 6-month realized volatility is high, or after a bear market with high market volatility.
5. **Exclude** 1-month reversal as a ranking signal, along with the golden cross, RSI, MACD and Bollinger bands. The exception is a rule that passes your own out-of-sample test with an SPA or FDR adjustment across every variant you tried.
6. **Validation:**
    - Test the S&P 500 and S&P 400 separately, with point-in-time membership, both cap- and equal-weighted.
    - Report returns net of realistic costs.
    - Hold out post-2010 data as a pseudo out-of-sample period.
    - Haircut in-sample spreads by about half.

| Rank | Signal | Strength of evidence | Works in large caps? | Works in mid caps? | Data needed (free or paid) |
| --- | --- | --- | --- | --- | --- |
| 1 | 12-1 momentum | Strong | Yes: no reliable relation with size (Israel & Moskowitz); replicates value-weighted (Hou, Xue & Zhang) | Yes, by inference (no S&P 400-specific study) | Monthly total returns with delistings and point-in-time constituents (clean data paid; free APIs carry survivorship bias) |
| 2 | Low volatility / low beta (long-only, cap-aware) | Strong for risk-adjusted return; mixed for raw return | Yes: top 1,000 stocks (Baker, Bradley & Wurgler) | Likely yes | Daily or monthly returns plus market returns (Ken French MKT free; clean stock data paid) |
| 3 | Residual momentum | Strong-to-mixed: fewer independent replications | Likely yes | Likely yes | Monthly returns plus Ken French FF3 factors (factors free) |
| 4 | Momentum crash management (vol-scaling, dynamic) | Strong for momentum; none in general (Cederburg et al.) | Yes, at factor level | Yes, at factor level | Daily returns of your momentum portfolio, or Ken French daily Mom (free) |
| 5 | 52-week-high nearness | Mixed | Weak standalone (subsumed by momentum outside small caps); useful inside momentum (Byun & Jeon) | Mixed | Daily split-adjusted prices with point-in-time constituents (clean data paid) |
| 6 | Industry momentum (6–12 month) | Mixed: largely overlaps stock momentum; 1-month version fails after costs | Yes, but redundant | Yes, but redundant | Historical GICS/SIC (GICS history paid; EDGAR SIC free but needs rebuilding) plus returns |
| 7 | BAB (Frazzini-Pedersen construction) | Mixed: value-weighted five-factor alpha insignificant | Weak | Mixed | Daily returns, market returns |
| 8 | IVOL / MAX as a negative screen | Weak: fails value-weighted replication; reverses after controlling for MAX | Weak | Weak | Daily returns plus Ken French daily factors (factors free; clean stock data paid) |
| 9 | 1-month short-term reversal (raw, monthly) | Weak for a long-only monthly model | No after costs (residual weekly versions survive) | No after costs | Monthly returns (free or paid) |
| 10 | Moving-average crossovers / golden cross | Weak: fails data-snooping and cost controls on the DJIA and S&P 500; 200-day timing edge insignificant (Han, Yang & Zhou). For ranking US stocks in general, one paper finds a 21/200-day distance predicts (Avramov, Kaplanski & Subrahmanyam 2021) | None found for large caps alone | None found for mid caps alone | Daily prices |
| 11 | RSI, MACD, Bollinger bands | None found | None found | None found | Daily prices |

**How the signals interact in a long-only monthly composite:**

- **Momentum and low volatility:** after calm bull markets, winners tend to be high-beta, so the two conflict. After bear markets, winners are defensive, so they overlap, which is when momentum is most exposed to a rebound crash. Compute their correlation on your own universe; no verified figure was found.
- **Momentum and 52-week high:** largely the same bet outside small caps (Barroso & Wang). Use nearness as a tie-breaker, not as a pillar.
- **Momentum and short-term reversal:** these pull in opposite directions over the latest month, which is why momentum skips month t−1.
- **IVOL and low volatility:** these overlap heavily. With a low-volatility pillar in place, an IVOL/MAX screen adds little beyond removing extreme lottery names.

---

## Caveats

- **No universe-specific studies.** None of the studies found tests these signals on S&P 400 constituents specifically. Mid-cap conclusions are inferred from size-split studies that use NYSE breakpoints.
- **Long-only evidence is thin.** Most effect sizes are long-short; your own point-in-time backtest is essential.
- **Industry-authored research.** Work by AQR (Frazzini-Israel-Moskowitz; Asness et al.) and Robeco (residual momentum and reversal) comes from managers who run these strategies.
- **Post-2010 figures.** These are long-only index returns or press-reported factor moves. Download Ken French's UMD and ST_Rev series before quoting factor returns.

---

## References (all verified against the record linked)

| Reference | Record | Notes |
| --- | --- | --- |
| Asness, Frazzini, Israel & Moskowitz (2014), "Fact, Fiction, and Momentum Investing", *JPM* | [AQR PDF](https://www.aqr.com/-/media/AQR/Documents/Journal-Articles/JPM-Fact-Fiction-and-Momentum-Investing.pdf?sc_lang=en) | "almost equally as strong among large caps" confirmed |
| Avramov, Kaplanski & Subrahmanyam (2021), "Moving average distance as a predictor of equity returns", *Review of Financial Economics* 39(2):127–145 | [DOI](https://doi.org/10.1002/rfe.1118) | Added 23 Dec 2026; the record checked at Crossref; the 2018 draft read, not the published version |
| Baker, Bradley & Wurgler (2011), *FAJ* 67(1) | [Author PDF](https://pages.stern.nyu.edu/~jwurgler/papers/faj-benchmarks.pdf) | Wealth figures confirmed |
| Bajgrowicz & Scaillet (2012), *JFE* 106(3):473–491 | [EconPapers](https://econpapers.repec.org/article/eeejfinec/v_3a106_3ay_3a2012_3ai_3a3_3ap_3a473-491.htm) | |
| Bali & Cakici (2008), *JFQA* 43(1) | [DOI](https://doi.org/10.1017/s002210900000274x) | |
| Bali, Cakici & Whitelaw (2011), *JFE* 99(2):427–446 | [Author PDF](https://pages.stern.nyu.edu/~rwhitela/papers/max%20jfe11.pdf) | |
| Barroso & Santa-Clara (2015), *JFE* | [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0304405X14002566) · [PDF](https://thetabruv.com/risorse/cta/32-barroso-momentum-has-its-moments.pdf) | |
| Barroso & Wang (2021), working paper | [AUT PDF](https://acfr.aut.ac.nz/__data/assets/pdf_file/0005/576995/Haoxu-Wang-paper_NZFM.pdf) | Not peer-reviewed |
| Blitz, Hanauer & Vidojevic (2020), *IREF* 69:932–957 | [RePEc](https://ideas.repec.org/a/eee/reveco/v69y2020icp932-957.html) | |
| Blitz, Huij & Martens (2011), *JEF* 18(3):506–521 | [EconPapers](https://econpapers.repec.org/RePEc:eee:empfin:v:18:y:2011:i:3:p:506-521) · [Manuscript](https://repub.eur.nl/pub/22252/ResidualMomentum-2011.pdf) | 36-month window confirmed |
| Blitz, Huij, Lansdorp & Verbeek (2013), *JFM* 16(3):477–504 | [EUR RePub](https://repub.eur.nl/pub/40707) | |
| Brock, Lakonishok & LeBaron (1992), *JF* 47(5):1731–1764 | [RePEc](https://ideas.repec.org/a/bla/jfinan/v47y1992i5p1731-64.html) | |
| Byun & Jeon (2023), *FAJ* 79(2):120–139 | [T&F](https://www.tandfonline.com/doi/abs/10.1080/0015198X.2023.2183706) | |
| Cederburg, O'Doherty, Wang & Yan (2020), *JFE* 138(1):95–117 | [Author PDF](https://www.lehigh.edu/~xuy219/research/COWY.pdf) | |
| Chen (arXiv 2206.15365) | [arXiv](https://arxiv.org/abs/2206.15365) | Sole author; original report named Chen & Zimmermann |
| Chen & Zimmermann (arXiv 2209.13623), "Publication Bias in Asset Pricing Research" | [arXiv](https://arxiv.org/pdf/2209.13623) | 74% and 10–15% confirmed |
| Da, Liu & Schaumburg (2014), *Management Science* 60(3):658–674; NY Fed SR 513 | [INFORMS](https://pubsonline.informs.org/doi/10.1287/mnsc.2013.1766) · [SR 513](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr513.pdf) | |
| Daniel & Moskowitz (2016), *JFE* 122(2):221–247 | [EconPapers](https://econpapers.repec.org/RePEc:eee:jfinec:v:122:y:2016:i:2:p:221-247) · [NBER w20439](https://www.nber.org/system/files/working_papers/w20439/w20439.pdf) | Sample 1927:01–2013:03 confirmed |
| de Groot, Huij & Zhou (2012), *JBF* 36 | [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0378426611002263) | |
| Frazzini, Israel & Moskowitz (2012), AQR working paper | [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2294498) · [PDF](https://pages.stern.nyu.edu/~afrazzin/pdf/Trading%20Cost%20of%20Asset%20Pricing%20Anomalies%20-%20Frazzini,%20Israel%20and%20Moskowitz.pdf) | |
| Frazzini & Pedersen (2014), *JFE* 111(1) | [Author PDF](https://pages.stern.nyu.edu/~afrazzin/pdf/Betting%20Against%20Beta%20-%20Frazzini%20and%20Pedersen.pdf) | Shrinkage 0.6 confirmed |
| Fu (2009), *JFE* 91(1):24–37 | [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=676828) | |
| George & Hwang (2004), *JF* 59(5) | [Author PDF](https://www.bauer.uh.edu/tgeorge/papers/gh4-paper.pdf) | Tables I, II, V confirmed |
| Guo, Kassa & Ferguson (2014), *JFQA* | [DOI](https://doi.org/10.1017/s0022109014000027) | |
| Han, Yang & Zhou (2013), *JFQA* 48(5):1433–1461 | [RePEc](https://ideas.repec.org/a/cup/jfinqa/v48y2013i05p1433-1461_00.html) · [PDF](https://www.kevinsheppard.com/files/teaching/mfe/advanced-econometrics/Han_Yang_Zhou.pdf) | Lags and universe confirmed |
| Hansen (2005), *JBES* 23(4) | [T&F](https://www.tandfonline.com/doi/abs/10.1198/073500105000000063) | |
| Harvey, Liu & Zhu (2016), *RFS* 29(1):5–68 | [OUP](https://academic.oup.com/rfs/article-abstract/29/1/5/1843824) | |
| Hou, Xue & Zhang (2020), *RFS* 33(5):2019–2133 | [RePEc](https://ideas.repec.org/a/oup/rfinst/v33y2020i5p2019-2133..html) · [PDF](https://theinvestmentcapm.com/uploads/1/2/2/6/122679606/replication2018oct.pdf) | |
| Hsu & Kuan (2005), *J. Financial Econometrics* 3(4):606–628 | [OUP](https://academic.oup.com/jfec/article-abstract/3/4/606/907780) | Title corrected |
| Huij & Lansdorp (2017), SSRN 2929306 | [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2929306) | Abstract only (see Unverified) |
| Informed Momentum (2026), practitioner note | [PDF](https://www.informedmomentum.com/wp-content/uploads/2026/04/IMC-Buy-High-Sell-Higher-Evaluating-the-52-week-high-signal-1.pdf) | Not peer-reviewed |
| Israel & Moskowitz (2013), *JFE* 108(2):275–301 | [EconPapers](https://econpapers.repec.org/RePEc:eee:jfinec:v:108:y:2013:i:2:p:275-301) | |
| Ang, Hodrick, Xing & Zhang (2006), *JF* 61(1) | [Wiley](https://onlinelibrary.wiley.com/doi/10.1111/j.1540-6261.2006.00836.x) · [WP](http://www.ruf.rice.edu/~yxing/vol.pdf) | Size-control row confirmed in WP |
| Ang, Hodrick, Xing & Zhang (2009), *JFE* 91(1):1–23 | [RePEc](https://ideas.repec.org/a/eee/jfinec/v91y2009i1p1-23.html) | |
| Jegadeesh (1990), *JF* 45(3) | [Wiley](https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1540-6261.1990.tb05110.x) | |
| Jegadeesh & Titman (1993), *JF* 48(1):65–91 | [RePEc](https://ideas.repec.org/a/bla/jfinan/v48y1993i1p65-91.html) | |
| Jegadeesh & Titman (2001), *JF* 56(2):699–720 | [RePEc](https://ideas.repec.org/a/bla/jfinan/v56y2001i2p699-720.html) | |
| Jensen, Kelly & Pedersen (2023), *JF* 78(5):2465–2518 | [Wiley](https://onlinelibrary.wiley.com/doi/10.1111/jofi.13249) | 153 factors, 93 countries confirmed |
| Lehmann (1990), *QJE* 105(1) | [OUP](https://academic.oup.com/qje/article-abstract/105/1/1/1928416) | |
| Liu, Liu & Ma (2011), *JIMF* 30(1):180–204 | [RePEc](https://ideas.repec.org/a/eee/jimfin/v30y2011i1p180-204.html) | |
| Lo, Mamaysky & Wang (2000), *JF* 55(4):1705–1765 | [Wiley](https://onlinelibrary.wiley.com/doi/abs/10.1111/0022-1082.00265) | |
| McLean & Pontiff (2016), *JF* 71(1):5–32 | [Wiley](https://onlinelibrary.wiley.com/doi/10.1111/jofi.12365) | |
| Moreira & Muir (2017), *JF* 72(4):1611–1644 | [Wiley](https://onlinelibrary.wiley.com/doi/full/10.1111/jofi.12513) | |
| Moskowitz & Grinblatt (1999), *JF* 54(4) | [Wiley](https://onlinelibrary.wiley.com/doi/10.1111/0022-1082.00146) | The Wharton copy of the PDF is gone (404 on 23 Dec 2026) |
| Neely, Rapach, Tu & Zhou (2014), *Management Science* 60(7):1772–1791 | [INFORMS](https://pubsonline.informs.org/doi/10.1287/mnsc.2013.1838) | |
| Novy-Marx & Velikov (2016), *RFS* 29(1):104–147; NBER w20721 | [OUP](https://academic.oup.com/rfs/article-abstract/29/1/104/1844518) · [NBER](https://www.nber.org/system/files/working_papers/w20721/w20721.pdf) | Tables 3 and 8 confirmed |
| Novy-Marx & Velikov (2022), *JFE* 143(1):80–106 | [EconPapers](https://econpapers.repec.org/RePEc:eee:jfinec:v:143:y:2022:i:1:p:80-106) · [WP](https://mysimon.rochester.edu/novy-marx/research/BABAB.pdf) | |
| Park & Irwin (2007), *J. Economic Surveys* 21(4):786–826 | [RePEc](https://ideas.repec.org/a/bla/jecsur/v21y2007i4p786-826.html) | |
| Stambaugh, Yu & Yuan (2015), *JF* 70(5) | [Wiley](https://onlinelibrary.wiley.com/doi/abs/10.1111/jofi.12286) · [NBER w18560](https://www.nber.org/system/files/working_papers/w18560/w18560.pdf) | 3.4× is the WP figure |
| Sullivan, Timmermann & White (1999), *JF* 54(5):1647–1691 | [EconPapers](https://econpapers.repec.org/article/blajfinan/v_3a54_3ay_3a1999_3ai_3a5_3ap_3a1647-1691.htm) · [PDF](https://www.kevinsheppard.com/files/teaching/mfe/advanced-econometrics/Sullivan_Timmermann_White.pdf) | |
| Zhu & Zhou (2009), *JFE* 92(3):519–544 | [RePEc](https://ideas.repec.org/a/eee/jfinec/v92y2009i3p519-544.html) | |
| MSCI USA Minimum Volatility (USD) factsheets, 30 Oct 2026 | [Net](https://www.msci.com/documents/10199/255599/msci-usa-minimum-volatility-index-usd-net.pdf) · [Gross](https://www.msci.com/documents/10199/255599/msci-usa-minimum-volatility-index-gross.pdf) | |
| Bloomberg, 9 Nov 2020, "Momentum Trade Plunges the Most on Record" | [Bloomberg](https://www.bloomberg.com/news/articles/2020-11-09/momentum-trade-plunges-the-most-on-record-in-rotation-frenzy) | Paywalled; opening paragraph confirms 3.4% |
| MSCI blog, 13 Nov 2020, "Are Momentum's Wings Finally Starting to Melt?" | [MSCI](https://www.msci.com/research-and-insights/blog-post/are-momentum-wings-finally-starting-to-melt) | |
| Premialab, 16 Nov 2020, "Momentum: Crushed by the Vaccine" | [Premialab](https://premialab.com/news/Article_Momentum_Crushed_by_the_Vaccine/) | |

---

## Unverified: do not rely on without checking

Each item below was in the original report or an earlier version of this one. None is used to support a conclusion above. Where a conclusion had depended on one of them, it now rests on the verified replacement noted.

1. **Moskowitz & Grinblatt (1999), 12-month/6-month industry momentum = 0.53% a month.**
    - Tried: the Wiley article page and the Wharton-hosted PDF (Table III text came out garbled).
    - Not used; Section 2b relies on the verified 6/6 and 1/1 figures.
2. **Huij & Lansdorp (2017): out-of-sample subperiod 2009–2015.**
    - Tried: the SSRN abstract page and the EUR RePub record; the full text is not openly available.
    - The only source for the dates is a secondary summary (CXO Advisory, April 2017). That summary also says both residual and conventional momentum were "unattractive for U.S. stocks" in 2009–2015. Check this before relying on residual momentum's recent US record.
    - Section 2a now cites only the abstract's general robustness claim.
3. **Novy-Marx & Velikov (2022): BAB alpha "in the largest size decile" of 0.15% (t = 1.24).**
    - Tried: the JFE abstract and the 2018 working-paper PDF. That figure is not reported.
    - Replaced with the verified result that BAB excluding the smallest NYSE decile has a five-factor generalized alpha of 15 bps (t = 1.23), plus the value-weighted BAB result.
4. **Stambaugh, Yu & Yuan (2015): overpriced IVOL effect "about 3.7 times" the underpriced one.**
    - Tried: the Wiley abstract (full text paywalled), NBER w18560 (3.4×) and the October 2013 conference draft (3.2×).
    - Replaced with the working-paper figure; the published-version ratio is unconfirmed.
5. **Frazzini, Israel & Moskowitz: a "$66bn" momentum break-even and "~$160bn in US stocks" for optimized momentum.**
    - Tried: the AQR page, SSRN abstract, December 2012 PDF and NBER conference version. Neither figure appears.
    - Replaced with $52bn (US UMD) and $122bn (optimized, global).
6. **"−19% worst single-day reversal" in a Morgan Stanley momentum basket (November 2020).**
    - Flagged unverified in the original report. The only source cited was an X post; no primary source was found.
    - Not used.
7. **Fu (2009) critique "per a dissertation"** (OhioLINK thesis cited in the original sources).
    - Not opened.
    - Replaced with the peer-reviewed Guo, Kassa & Ferguson (2014).
8. **AI-generated BAB replication (dmurav.com, 2026): 0.77% a month (t = 3.77) for April 2012–December 2024.**
    - The report exists, but it is AI-generated, not peer-reviewed, and its numbers cannot be checked independently.
    - Removed from Section 5. Do not treat it as out-of-sample evidence for BAB.
9. **Secondary summaries used in the original report.** Alpha Architect and Larry Swedroe (etf.com) summaries, GitHub literature-note issues, and an X post.
    - Wherever these supported a claim, the primary paper is now cited instead.
    - Where the summary disagreed with the paper (e.g. Cederburg et al.'s "momentum, profitability and BAB"), the paper's version is used.
10. **arXiv 2608.05755** (an LSTM sector-embedding paper) was listed among the original sources but never cited in the text. Removed as irrelevant.
