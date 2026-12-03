# Earnings Surprises and US Stock Returns: Literature Review (final, citation-checked)

As of 3 December 2026. Written for an explainable, point-in-time, long-only stock-scoring model for the S&P 500 and S&P 400, rebalanced monthly.

## How to read this report

Every number and finding in the body was checked against a primary source: the journal or publisher page, SSRN, NBER, the Federal Reserve working-paper series, an SEC page, or an author or university copy of the paper. Each was checked in one of two passes (first pass and re-check, 3 December 2026). Claims that could not be checked were removed or narrowed. Each one is listed in the final section, **"Unverified: do not rely on without checking"**, with a marker such as **[U1]** at the point in the text where it used to be. Nothing was deleted without a line in that section.

Formulas are given as plain-text LaTeX in code blocks so they can be copied.

---

## Short answer

Earnings news still moves US stock prices, but the classic SUE drift has disappeared outside microcaps since about 2006. For an S&P 500/400 long-only model, the best-supported earnings inputs are:

1. **The market's reaction in the announcement window (EAR / CAR / Abr)**, which is free to build.
2. **Earnings acceleration or change in ROE**, which is also free.
3. **Analyst forecast revisions**, which need paid consensus data.

SUE belongs only as a low-weight input. The earnings-announcement premium is a calendar tilt whose large-cap evidence conflicts across studies.

- **PEAD on SUE is mostly gone where you will trade.** For non-microcaps, analyst surprises have not predicted 60-day returns since 2006. Random-walk surprises stopped predicting before 1990 (Martineau 2022). In value-weighted, NYSE-breakpoint sorts, SUE is insignificant at 6 and 12 months (Hou, Xue and Zhang).
- **The price reaction beats the accounting surprise, including in large firms, but it is fading.**
    - In Brandt et al.'s top-1,000-firm test (1987–2004), EAR profits are reduced but not eliminated, while SUE is mostly insignificant.
    - HXZ's Abr earns 0.74% a month at a one-month horizon (t = 5.85) over 1967–2014.
    - A rebuild of an announcement-return drift factor for 2001–2024 is insignificant once microcaps are excluded (t = 1.43).
- **The announcement premium is real but contested in large caps.**
    - Frazzini and Lamont find it strong in large caps.
    - Chari et al. (1988) found no announcement abnormal returns for large firms.
    - Barber et al. (2013) find it larger in small stocks internationally.
    - Cohen et al. (2007) find it shrank after 1988 and is smaller on expected dates.
- **Most signals can be built free** from SEC EDGAR (XBRL Financial Statement Data Sets from April 2009, with acceptance timestamps) plus daily prices. Analyst surprise, revisions and guidance surprise need paid data.
- **Expect decay.** Published predictors earn 26% less out of sample and 58% less after publication (McLean and Pontiff 2016).

---

## 1. SUE and post-earnings-announcement drift (PEAD)

The drift was large in 1974–1986 data and concentrated in small, illiquid stocks. It has not been detectable in non-microcaps since about 2006.

### Foundations

- **Ball and Brown (1968),** *Journal of Accounting Research* 6(2), 159–178. First to document that abnormal returns keep drifting in the direction of annual earnings news after the release.
- **Foster, Olsen and Shevlin (1984),** "Earnings releases, anomalies, and the behavior of security returns", *The Accounting Review* 59(4), starting p. 574.
    - Sample: over 56,000 observations, 1974–1981.
    - Drift appears only for time-series earnings-expectation models, not for models based on security returns.
    - The size of the forecast error and firm size each explain much of the variation in drift (81% and 61%, 85% jointly). The two are highly collinear.
- **Bernard and Thomas (1989),** "Post-earnings-announcement drift: delayed price response or risk premium?", *JAR* 27 (Supplement), 1–36. NYSE/AMEX firms, 1974–1986, seasonal random-walk SUE deciles.
    - Fink's (2020) review (University of Graz WP 2020-04) puts the drift at about +2% for good news and −2% for bad news over 60 trading days. That is about 4% a quarter, or 18% annualized.
    - For a long-only investor, roughly half of the spread is in the long leg.
    - The paper-specific figures that circulate are listed in **[U1]**.
- **Bernard and Thomas (1990),** "Evidence that stock prices do not fully reflect the implications of current earnings for future earnings", *Journal of Accounting and Economics* 13(4), 305–340. Drift clusters around the next few announcements, as if investors treat earnings as a seasonal random walk.

### Signal definitions

**Time-series SUE (Foster–Olsen–Shevlin / HXZ convention).** Built from reported figures only; free from EDGAR XBRL quarterly EPS.

```latex
SUE_{i,q}=\frac{E_{i,q}-E_{i,q-4}}{\sigma\left(E_{i,q-k}-E_{i,q-k-4}\right)_{k=1..8}}
```

**Price-scaled variant.** Needs less history.

```latex
SUE^{RW}_{i,q}=\frac{EPS_{i,q}-EPS_{i,q-4}}{P_{i,q}}
```

**Analyst-based surprise.** Needs paid I/B/E/S or Zacks consensus and the vendor's "street" actual EPS. The consensus is the median of each analyst's latest forecast in the 90 days before the announcement.

```latex
SURP^{AF}_{i,q}=\frac{EPS_{i,q}-\mathrm{median}\left(F_{i,q}\right)_{[-90,-1]}}{P_{i,t-5}}
```

- **Livnat and Mendenhall (2006),** *JAR* 44(1), 177–205.
    - Drift is significantly larger when the surprise uses I/B/E/S forecasts and actuals than when it uses a Compustat time-series model.
    - Neither Compustat restatements nor special items explain the gap.
    - The two surprise types appear to capture partly different mispricing.
    - The sample years and an extreme-portfolio drift figure that circulate are not verified **[U2]**.

### Has PEAD faded?

- **Chordia, Goyal, Sadka, Sadka and Shivakumar (2009),** "Liquidity and the post-earnings-announcement drift", *Financial Analysts Journal* 65(4), 18–32.
    - The long-short SUE strategy earns 0.04% a month (value-weighted) in the most liquid stocks against 2.43% in the most illiquid.
    - Transaction costs take an estimated 70–100% of paper profits.
- **Chordia, Subrahmanyam and Tong (2014),** *JAE* 58(1), 41–58.
    - Anomaly returns roughly halved after decimalization in 2001. The February 2014 version reports the SUE effect down 55%.
    - More anomalies attenuated among NYSE/AMEX stocks (8 of 12) than among Nasdaq stocks (4 of 12).
- **Martineau (2022),** "Rest in Peace Post-Earnings Announcement Drift", *Critical Finance Review* 11(3–4), 613–646.
    - Samples: Compustat 1973–2019 (593,654 announcements) and I/B/E/S 1984–2019 (312,462), split at the NYSE 20th size percentile.
    - On the announcement day, prices responded about six times as strongly to surprises in 2016–2019 as in 1984–1990 for non-microcaps, and about three times as strongly for microcaps.
    - Analyst surprises have not predicted 60-day returns for non-microcaps since 2006, or for microcaps since 2016.
    - Random-walk surprises predicted non-microcap returns only before 1990.
- **Hou, Xue and Zhang (2020),** "Replicating anomalies", *Review of Financial Studies* 33(5), 2019–2133. Numbers from NBER WP 23394: 1967–2014, NYSE breakpoints, value weights.
    - SUE high-minus-low earns 0.47% a month at one month (t = 3.42), with a q-factor alpha of only 0.05%.
    - At 6 and 12 months it earns 0.19% (t = 1.65) and 0.11% (t = 1.00), both insignificant.
- **Richardson, Tuna and Wysocki (2010),** *JAE* 50(2–3), 410–454. A review arguing that tests of accounting anomalies, including PEAD, must address risk and trading costs. It reports no single effect size.

### Rebuttals and disagreement

- **Dickerson, Julliard and Mueller,** "The co-pricing factor zoo", *Journal of Financial Economics* 182 (2026).
    - They run 18 quadrillion model combinations for jointly pricing corporate bonds and stocks. A handful of behavioral and non-tradable factors come out as robustly priced.
    - Their equity PEAD factor is the Daniel–Hirshleifer–Sun factor (below), as Subrahmanyam's reconstruction shows.
- **Daniel, Hirshleifer and Sun (2020),** "Short- and long-horizon behavioral factors", *RFS* 33(4), 1673–1736 (NBER WP 24163).
    - The PEAD factor is built from the four-day CAR (days −2 to +1, market-adjusted) around the latest quarterly announcement.
    - Stocks are split into two size groups (NYSE median) and three CAR groups (NYSE 20/80 breakpoints). Portfolios are value-weighted and reformed monthly.
    - Microcaps are not excluded in the main construction.
- **Hirshleifer, Peng and Wang (2025),** "News diffusion in social networks and stock market reactions", *RFS* 38(3), 883–937. NBER WP 30860 version: 1996–2017, all common stocks.
    - SUE deciles follow the Foster–Olsen–Shevlin definition, estimated in a panel regression with industry and time fixed effects.
    - No microcap screen.
    - The "t-statistics exceeding 14" for PEAD is Subrahmanyam's description of this paper. The paper's own SUE coefficient sits in an internet appendix that was not opened.
- **Subrahmanyam (2025),** "Keeping it simple: how can post-earnings return drift exist and not exist simultaneously?", SSRN 5930255; also *Journal of Investment and Management* 15(1), 2026.
    - He rebuilds the Daniel–Hirshleifer–Sun factor for February 2001–December 2024.
    - With all stocks: mean 0.28% a month, t = 2.18. Without microcaps: 0.19%, t = 1.43.
    - He concludes that drift is absent in all but microcaps, and that Hirshleifer et al.'s result reflects non-standard methods.
- **Explanations remain contested:**
    - *Limited attention.* DellaVigna and Pollet (2009), *JF* 64(2), 709–749: Friday announcements get about a 15% smaller immediate response and about a 70% larger delayed response.
    - *Arbitrage risk.* Mendenhall (2004), *Journal of Business* 77(4), 875–894.
    - *Liquidity risk.* Sadka (2006), *JFE* 80(2), 309–349.
    - *Trading costs and illiquidity.* Chordia et al. (2009), and Bhushan (1994) **[U9]**.
    - Martineau argues that price discovery now happens almost entirely on the announcement day.

**Since 2010, large and mid caps:** no reliable SUE drift in either. S&P 400 names sit mostly above the NYSE 20th percentile, so the non-microcap evidence covers both of your universes. No study found splits S&P 500 from S&P 400.

---

## 2. The stock's reaction around the announcement (EAR / CAR / Abr)

This is the strongest earnings-news signal in size-robust tests through 2014, and it survived in large firms over 1987–2004. Its premium in non-microcaps after 2001 is small and statistically weak.

- **Chan, Jegadeesh and Lakonishok (1996),** "Momentum strategies", *Journal of Finance* 51(5), 1681–1713.
    - US stocks, January 1977 to January 1993, using CRSP, Compustat and I/B/E/S. Three earnings-momentum measures: SUE, abnormal return around the latest announcement, and analyst revisions.
    - Buy-and-hold spreads at 6 and 12 months, as restated in the published HXZ article: SUE 6.8% and 7.5%; announcement return 5.9% and 8.3%; revisions 7.7% and 9.7%.
    - A claim that CJL also tested large firms separately could not be checked in the paper **[U8]**.

**Signal (CJL/HXZ Abr):** four days around the latest announcement, market-adjusted. Built from reported data only and free: daily prices plus an announcement date.

```latex
Abr_{i,q}=\sum_{d=-2}^{+1}\left(r_{i,d}-r_{m,d}\right)
```

**Three-day variant** (Brandt et al. use Fama–French size/book-to-market benchmark returns; Novy-Marx uses market-adjusted CAR3):

```latex
CAR_{i}(-1,+1)=\sum_{d=-1}^{+1}\left(r_{i,d}-E[r_{i,d}]\right)
```

Date day 0 from the 8-K Item 2.02 acceptance time. If the release comes after the 4:00 pm close, day 0 is the next trading session.

- **Brandt, Kishore, Santa-Clara and Venkatachalam,** "Earnings announcements are full of surprises", SSRN 909563 (January 2008 version; unpublished).
    - Sample: January 1987 to December 2004, Compustat and CRSP. Financials, utilities and stocks under $5 are excluded.
    - EAR is the three-day abnormal return against a Fama–French size/book-to-market benchmark, sorted into quintiles on prior-quarter breakpoints.
    - Over 240 trading days, EAR quintile spreads earn 7.55% against 6.18% for SUE. EAR does not reverse after three quarters, SUE does. The two are close to independent, and combining them earns about 12.5% a year.
    - **Large firms:** among the 1,000 largest CRSP firms, EAR profits are considerably reduced but far from eliminated, while the SUE spread is insignificant in most cases.
- **HXZ value-weighted replication** (NBER WP 23394, 1967–2014):
    - Abr high-minus-low earns 0.74%, 0.30% and 0.22% a month at 1, 6 and 12 months (t = 5.85, 3.24, 2.84).
    - The q-factor alphas are 0.66%, 0.27% and 0.23%.
    - Because the one-month spread dominates, refresh the signal each quarter and let it decay.
- **Chen and Zimmermann (2022) library:**
    - AnnouncementReturn (from CJL 1996) is a "clear" predictor, reproduced at 1.20% a month with t = 13.34, using the original paper's method rather than value-weighted, microcap-free sorts.
    - EarningsSurprise (from Foster et al. 1984) is reproduced at 1.16% a month, t = 4.94.
- **Out of sample after 2001:** Subrahmanyam's announcement-return factor is insignificant without microcaps (t = 1.43, 2001–2024). Treat the evidence as strong over long samples and weak recently in large and mid caps.

**Large vs mid caps:** the evidence points to large caps (Brandt et al., top 1,000; HXZ value-weighted). No S&P 500 vs S&P 400 split was found.

---

## 3. Revenue surprises vs earnings surprises

Revenue surprises add information when they agree with earnings surprises. On its own, the revenue-surprise signal fails the value-weighted replication.

- **Ertimur, Livnat and Martikainen (2003),** "Differential market reactions to revenue and expense surprises", *Review of Accounting Studies* 8, 185–211.
    - Around preliminary announcements, investors value a dollar of revenue surprise more than a dollar of expense surprise.
    - The gap differs between growth and value firms and with cost structure.
    - Short-window magnitudes: **[U3]**.
- **Jegadeesh and Livnat (2006a),** "Revenue surprises and stock returns", *JAE* 41(1–2), 147–171. Numbers below are from the authors' JAE submission version on Livnat's NYU page.
    - Sample: January 1987 to December 2003, 165,708 firm-quarters.
    - Over six months starting at day +2, the top SURGE quintile earns 1.82% and the bottom −2.63% (size and book-to-market adjusted). That is a spread of about 4.45%.
    - A value-weighted check found no significant difference between the extreme SURGE portfolios.
    - SURGE uses a seasonal random walk with drift: the drift is the mean of the past eight seasonal differences, scaled by their standard deviation. It needs at least 12 quarters of data.
    - This replaces a 4.42% figure attributed to HXZ that could not be found there **[U11]**.

```latex
SURGE_{i,q}=\frac{Rev_{i,q}-Rev_{i,q-4}-\mu_{i}}{\sigma_{i}}
```

- **Jegadeesh and Livnat (2006b),** "Post-earnings-announcement drift: the role of revenue surprises", *FAJ* 62(2), 22–34. Drift is larger when revenue and earnings surprises point the same way, across time-series and analyst-based measures.
- **Livnat (2003 draft),** "Post-Earnings-Announcement Drift: The Role of Revenue Surprises" (NYU, single author).
    - Analyst-forecast subsample, 1998Q3–2002Q3, top and bottom 30% cells.
    - Drift to the next announcement: "both high" +4.48%, "both low" −1.67%.
    - This is a small early draft; do not cite it as the FAJ result.
- **HXZ replication:** revenue surprise (Rs) at six months earns 0.14% a month (t = 1.01) with NYSE breakpoints and value weights, so it fails.
- **Chiu and Haight (October 2014 working paper),** "Gross profit surprises and future stock returns". Gross-profit surprises largely subsume revenue surprises over the three months starting in the next fiscal quarter. No journal version was found.
- **Data:** time-series SURGE is built from reported figures only and is free from XBRL revenue tags; watch for tag changes around ASC 606 in 2018. Analyst-based revenue surprise needs paid consensus.

**Verdict:** use revenue surprise as an agreement modifier on earnings news (SUE × SURGE or EAR × SURGE pointing the same way), not as a standalone factor.

---

## 4. Earnings growth acceleration

The evidence is promising but rests on one main paper. Its size robustness is only partial, and no post-2015 test was found.

- **He and Narayanamoorthy (2020),** "Earnings acceleration and stock returns", *JAE* 69(1), 101238. The SSRN 3057632 abstract and a March 2018 author draft were read.
    - Sample: 1972–2015; 377,907 firm-quarters, 8,824 firms, 176 fiscal quarters.
    - Signal: this quarter's seasonally differenced earnings growth minus last quarter's, each scaled by price.
    - Top-minus-bottom decile market-adjusted returns are 1.8% over a month and 3.4% over a quarter, which the authors annualize to more than 23% and 14%.
    - This is comparable to the book-to-market, PEAD and gross-profitability anomalies, and robust to known anomalies and risk factors.
    - Targeting specific acceleration patterns raises the return by nearly 45% (1.8% to 2.6% a month). Separately, the published abstract says the effect is larger for profitable and low-earnings-volatility firms.
    - **Size and implementation (2018 draft):**
        - Excluding stocks under $5 and/or under $0.5 billion in market cap still leaves 0.9–1.5% a month.
        - A calendar-month rebalanced version still earns about 0.9% a month.
        - No large-firm-only test is reported.
    - The proposed mechanism: investors treat earnings as a seasonal random walk and miss what acceleration implies two to three quarters ahead.

Construction, per the draft's definition (growth for quarter q−1 is scaled by the price at the end of quarter q−2):

```latex
ACC_{i,q}=\frac{EPS_{i,q}-EPS_{i,q-4}}{P_{i,q-1}}-\frac{EPS_{i,q-1}-EPS_{i,q-5}}{P_{i,q-2}}
```

- **Corroboration:** HXZ's dRoe (four-quarter change in ROE) earns 0.76% a month at one month (t = 5.43) in value-weighted NYSE-breakpoint sorts, with a q-alpha of 0.34% (t = 2.29).
- **American Century, "An Empirical Analysis: Revisiting Earnings Acceleration as a Source of Diversifying Excess Returns"** (firm research; ©2025). This is practitioner marketing material. Its model uses future reported earnings (perfect foresight), which the authors say must be relaxed for real use. Do not treat it as evidence.
- **Data:** built from reported figures only and free (XBRL EPS or ROE plus prices).

---

## 5. Management guidance raises and cuts

Prices underreact to good-news management forecasts. The evidence is mostly from 1995–2008 and needs paid guidance plus consensus data.

- **Kasznik and Lev (1995),** "To warn or not to warn: management disclosures in the face of an earnings surprise", *The Accounting Review* 70(1), 113–134.
    - Among firms facing large surprises, fewer than 10% issued quantitative forecasts and about half stayed silent.
    - **Tucker (2007),** *TAR* 82(4), 1055–1087, shows that the apparent penalty for warning reflects self-selection: after a Heckman correction, warners and non-warners earn similar returns over three months.
- **Soffer, Thiagarajan and Walther (2000),** "Earnings preannouncement strategies", *RAS* 5(1), 5–26. Bad-news preannouncers release essentially all their news, good-news ones about half.
- **Rogers and Stocken (2005),** "Credibility of management forecasts", *TAR* 80(4), 1233–1260. Managers bias forecasts more when bias is harder to detect, and the market partly adjusts for it.
- **Anilowski, Feng and Skinner (2007),** *JAE* 44(1–2), 36–63. Aggregate downward guidance tracks aggregate earnings news. The link to market returns is modest, concentrated late in each quarter, with some short-window firm-level effects **[U4]**.
- **Ng, Tuna and Verdi (2013),** "Management forecast credibility and underreaction to news", *RAS* 18(4), 956–986. Read from the authors' SMU repository postprint.
    - Sample: First Call guidance, 23,822 forecasts, 1996–2008, size-adjusted buy-and-hold returns.
    - Three months after the forecast: extreme good-news quintile +3.65%, extreme bad-news quintile −0.95%, hedge 4.60%. Over 12 months the hedge is 7.29%.
    - Underreaction to bad news is statistically insignificant; the drift is a good-news effect, which suits a long-only book.
    - More credible forecasts get bigger immediate reactions and less drift.
- **Das, Kim and Patro (2012),** "On the anomalous stock price response to management earnings forecasts", *Journal of Business Finance & Accounting* 39(7–8), 905–935.
    - Prices drift upward after both good-news and bad-news quarterly forecasts. The authors read this as a reversal of overreaction to bad news and a continuation of underreaction to good news.
    - Trading on it appears profitable net of estimated costs.
    - Magnitudes and the firm-size result: **[U5]**.
    - Signal used in this literature:

```latex
GS_{i,q}=\frac{MF_{i,q}-\mathrm{Consensus}_{i,q}}{P_{i}}
```

- **Fewer firms guide quarterly.** **Chen, Matsumoto and Rajgopal (2011),** "Is silence golden?", *JAE* 51(1–2), 134–150. Their author preprint cites NIRI surveys:
    - The share of responding firms giving quarterly guidance fell from 75% to 61%. Annual-only guidance rose from 16% to 28%. The exact survey years are not stated.
    - Separately, 71% gave some guidance in March 2005, down from 77% in December 2003.

**Verdict:** weak to mixed for a modern large-cap model. The useful part is good-news drift (Ng et al.), but coverage is thinning and the data are paid. Free text-mining of 8-K Item 2.02/7.01 exhibits is possible but noisy.

---

## 6. The earnings-announcement premium

Stocks expected to announce earn more. The large-cap evidence conflicts, and the premium is smaller when dated by expected rather than actual announcement dates.

- **Beaver (1968),** *JAR* 6 (Supplement), 67–92. Abnormal volume and price variability in announcement weeks.
- **Chari, Jagannathan and Ofer (1988),** *JFE* 21(1), 101–121. Small firms earn large positive abnormal returns around quarterly announcements. **Large firms show none**, and a much smaller jump in variability.
- **Frazzini and Lamont (2007),** "The earnings announcement premium and trading volume", NBER WP 13090 (unpublished).
    - Main sample: CRSP common stocks, 1972–2004. A fiscal-year-end method extends the test back to 1927, with a 0.52% monthly premium over 1927–2004.
    - Signal: whether a firm is expected to announce this month, based on its announcement month a year earlier.
    - The paper states the premium is strong in large-capitalization stocks; its size analysis finds a large and significant premium for large caps.
    - The baseline long-short earns 61 bp a month (about 7% a year) with an annualized Sharpe ratio of about 0.94. The quoted upper figure of 18% a year applies only to the high-volume-concentration subset.
    - The premium is highest for stocks with heavy past announcement volume, consistent with attention-driven buying by small investors.
- **Cohen, Dey, Lys and Sunder (2007),** *JAE* 43(2–3), 153–180.
    - Premia persist after 1988 but shrink.
    - They are lower on expected than on actual dates, and lower where voluntary disclosure (such as preannouncement) is higher.
    - Limits to arbitrage keep them alive.
- **Barber, De George, Lehavy and Trueman (2013),** "The earnings announcement premium around the globe", *JFE* 108(1), 118–138. Read from the author copy of the published article.
    - Sample: about 200,000 annual announcements, 46 countries outside the US, 1991–2010. Expected announcement month = last year's month.
    - Raw long-short premium: 59.7 bp a month (7.16% a year).
    - Fama–MacBeth premium with size, book-to-market, momentum and country fixed effects: 95.5 bp a month (11.46% a year), positive in every year and significant in 16 of 20.
    - Significant in 9 of the 20 countries with enough data.
    - **Stronger in the smallest stocks** (coefficient 1.139 against 0.412 for large firms), which the authors note contrasts with Frazzini and Lamont.
    - Capturing it requires 100% monthly turnover.
- **Savor and Wilson (2016),** "Earnings announcements and systematic risk", *JF* 71(1), 83–138.
    - Scheduled announcers earn an annualized abnormal return of 9.9%.
    - The premium is persistent across stocks, and early announcers earn more.
    - The authors explain it as compensation for announcement-driven systematic risk.

**Signal:** expected announcer next month, from last year's announcement month (or the last quarter's).

```latex
EAP_{i,t+1}=\mathbf{1}\left[\text{firm } i \text{ announced in month } t-11 \text{ (or } t-2\text{)}\right]
```

- **Data:** free (announcement-date history from 8-K Item 2.02).
- **Since 2010:** no verified US update found.
- **Long-only fit:** it is a long-side tilt, but it lasts only one to three weeks. Month-end rebalancing captures it only when the expected date falls in the holding month, and it raises exposure to announcement-day variance.
- **Size:** contested (Frazzini–Lamont versus Chari et al. and Barber et al.). Test it separately in the S&P 500 and the S&P 400.

---

## 7. Revisions, fundamental momentum, and replication

Analyst revisions and announcement returns survive value-weighted replication; SUE and revenue surprise do not. Expect roughly half of a published return to disappear after publication.

**Analyst forecast revisions** need paid I/B/E/S or Zacks data with as-of dates. CJL-style six-month cumulative revision in consensus FY1 EPS, scaled by price:

```latex
RE_{i,t}=\sum_{j=1}^{6}\frac{f_{i,t-j}-f_{i,t-j-1}}{P_{i,t-j-1}}
```

- **HXZ:**
    - Re earns 0.81% a month at 1 month (t = 3.28), 0.54% at 6 months (t = 2.49), and 0.28% at 12 months (insignificant).
    - dEf (change in analyst forecasts) leaves a one-month q-alpha of 0.64% (t = 2.81).
- **Novy-Marx (2015a),** "Fundamentally, momentum is fundamental momentum", NBER WP 20984 (no journal version found).
    - Earnings momentum explains price momentum's performance.
    - Controlling for past returns in earnings-momentum strategies lowers their volatility and removes momentum crashes without lowering returns.
    - He measures surprises with SUE and three-day CAR.
- **Novy-Marx (2015b),** "How can a q-theoretic model price momentum?", NBER WP 20985. A PEAD factor subsumes the role of HXZ's ROE factor in pricing momentum portfolios. (The original report also quoted a practitioner critique of these papers that could not be found **[U10]**.)
- **Design implication:** residualize earnings signals on 12-1 price momentum, or the reverse, to avoid counting the same effect twice.

### Replication and decay

- **McLean and Pontiff (2016),** "Does academic research destroy stock return predictability?", *JF* 71(1), 5–32.
    - 97 predictors earn 26% less out of sample and 58% less after publication.
    - Declines are larger for predictors with higher in-sample returns.
    - Returns are higher in high idiosyncratic-risk, low-liquidity stocks.
- **Hou, Xue and Zhang (2020):**
    - NBER 2017 version: of 447 anomalies, 286 (64%) are insignificant at 5% and 380 (85%) have t below 3.
    - Published version: 65% of 452 fail |t| ≥ 1.96. The momentum category replicates at 63.2%.
    - Microcaps are about 61% of firms but 3.28% of market cap.
- **Chen and Zimmermann (2022),** "Open source cross-sectional asset pricing", *Critical Finance Review* 11(2), 207–264 (Fed FEDS 2021-037 version read).
    - 319 characteristics from 153 papers; 98% of the 161 clearly significant predictors reproduce with t above 1.96.
    - Value-weighting or dropping stocks below the NYSE 20th percentile cuts mean returns by about a third, from about 60 to about 40 bp a month.
- **Chen and Velikov (2023),** "Zeroing in on the expected returns of anomalies", *JFQA* 58(3), 968–1004. Across 204 anomalies, after effective spreads, post-publication decay and the modern trading era, the average anomaly nets about 4 bp a month and the strongest about 10 bp.
- **Jensen, Kelly and Pedersen (2023),** "Is there a replication crisis in finance?", *JF* 78(5), 2465–2518.
    - 153 factors, 93 countries, 13 themes; 11 themes replicate at over 50%.
    - US replication rates by size group: mega 77.3%, large 79.8%, small 85.7%, micro 85.7%, nano 68.1%.

---

## 8. Long-only, turnover, and building signals point in time

A long-only investor gets at most about half of the published long-short spreads, and only if each signal is dated to the announcement rather than the 10-Q filing.

### Long leg, horizon, turnover

- Classic PEAD was roughly symmetric (about ±2% over 60 days; Fink 2020), so the long leg is about half the spread. Guidance drift is mainly a good-news effect (Ng et al. 2013).
- HXZ spreads are much larger at 1 month than at 6–12 months (Abr 0.74% vs 0.22%; SUE 0.47% vs 0.11%). Use the latest announcement and decay older news.
- Quarterly signals refresh for about a third of the universe each month, so turnover is high. Barber et al. note that the announcement premium alone needs 100% monthly turnover. Blend with slower signals and use rank buffers.

### Free data

- **SEC Financial Statement Data Sets:**
    - They cover filings submitted from 15 April 2009 and hold numeric data "as filed".
    - The SUB table's `accepted` field gives the acceptance date-time. Filings accepted after 5:30 pm Eastern count as filed the next business day.
    - These sets come from 10-Q/10-K XBRL, not the 8-K press release.
- **XBRL phase-in:**
    - Periods ending on or after 15 June 2009 for large accelerated filers with over $5 billion float (about 500 companies).
    - 15 June 2010 for all other large accelerated filers.
    - 15 June 2011 for all other US GAAP filers.
    - So an eight-quarter XBRL-only SUE history starts around 2011–2013 for some firms.
- **EDGAR 8-K Item 2.02** (earnings release, usually Exhibit 99.1) with its acceptance timestamp is the best free announcement date.
- **Daily prices** for EAR, market adjustment and scaling.

### Paid data

I/B/E/S, Zacks or FactSet for consensus, revisions, street actuals and guidance. Compustat RDQ announcement dates (Compustat values are restated). Point-in-time S&P 500/400 membership.

### Pitfalls

1. **Announcement date vs filing date.** Form 10-Q is due 40 days after quarter-end for large accelerated and accelerated filers and 45 days for others, so it usually arrives weeks after the earnings release. Dating EPS at the 10-Q acceptance time is safe but late; parse the 8-K exhibit to get the release EPS on time. (This replaces older lag figures **[U6]**.) Some firms include balance sheets in the release (Chen, DeFond and Park 2002, *JAE* 33(2), 229–251); more often when earnings are less informative **[U7]**.
2. **Restatements and look-ahead.** Use as-filed XBRL values by accession number.
3. **Q4 values.** Derive Q4 as the full year minus the nine-month year-to-date, and handle split adjustments.
4. **After-hours releases.** Shift day 0 to the next session when the 8-K is accepted after the 4:00 pm close.
5. **Index membership.** Score the constituents as of each rebalance date.
6. **Analyst timing.** Use I/B/E/S announcement and activation dates; street EPS is not GAAP.
7. **Benchmarks.** Compare your results with value-weighted, NYSE-breakpoint results (HXZ, Chen–Zimmermann).

---

## Recommendations and ranked summary

Build the earnings block around announcement-window returns and earnings acceleration, both free. Add revisions if you buy consensus data. Test the announcement-premium tilt by size before relying on it.

1. **Core signal: EAR** (CAR(−1,+1) or (−2,+1), market- or benchmark-adjusted), using the latest announcement and decaying it over one to three months. It is the only earnings signal with direct top-1,000-firm evidence of surviving (Brandt et al.).
2. **Accounting signal: earnings acceleration or dRoe** in place of plain SUE. Validate it on 2011–2025 S&P 500/400 data.
3. **SUE only as a low-weight input or interaction** (SUE × EAR or SUE × SURGE pointing the same way).
4. **If budget allows, analyst revisions.**
5. **Announcement premium as a calendar tilt, tested by size first.**
6. **Guidance: only good-news raises, and only if you already have the data.** Skip standalone revenue surprise.
7. **Residualize against 12-1 momentum, budget for about 50% post-publication decay, and judge results value-weighted, long-only versus the benchmark, after costs.**

| Rank | Signal | Strength of evidence | Works in large caps? | Works in mid caps? | Data needed |
| --- | --- | --- | --- | --- | --- |
| 1 | Announcement return (EAR / CAR / Abr) | Strong to 2014; mixed after 2001 | Yes: reduced but present in top 1,000 firms 1987–2004 (Brandt et al.); HXZ value-weighted to 2014; weak without microcaps 2001–2024 (Subrahmanyam) | Likely (non-microcap evidence); no separate test | **Free**; prices + 8-K Item 2.02 timestamps |
| 2 | Analyst forecast revisions (Re / dEf) | Strong to mixed | Yes (HXZ value-weighted, 6-month t = 2.49) | Likely; no separate test | **Paid**; consensus (I/B/E/S, Zacks) |
| 3 | Earnings acceleration / dRoe | Mixed (one main paper; dRoe strong in HXZ) | Partial: survives excluding firms under $0.5bn (2018 draft); dRoe yes in value-weighted sorts | Partial (same $0.5bn screen) | **Free**; reported figures only (XBRL EPS/ROE + prices) |
| 4 | Earnings-announcement premium | Mixed (strong overall; conflicting on size; smaller on expected dates) | Contested: Frazzini–Lamont yes; Chari et al. none; Barber et al. smaller | Likely, given small-firm evidence; not tested | **Free**; announcement-date history |
| 5 | Revenue + earnings agreement | Mixed (FAJ 2006; no value-weighted test) | Unknown | Unknown | Free (time series) or paid (consensus) |
| 6 | Guidance raises (vs consensus) | Weak to mixed (1996–2008 good-news drift; bad news insignificant) | Unknown; guidance coverage thinning | Unknown | **Paid** guidance + consensus |
| 7 | Time-series SUE | Mixed: strong before 2000, none since | No (Martineau; HXZ 6–12 months; insignificant in top 1,000 firms) | No | **Free**; reported figures only (XBRL EPS) |
| 8 | Analyst-based SUE | Mixed: strong before 2006, none since outside microcaps | No (since 2006) | No (since 2006) | **Paid**; consensus |
| 9 | Standalone revenue surprise (SURGE) | Weak (fails HXZ, t = 1.01) | No | No evidence | Free (time series) or paid (consensus) |

---

## Sources

| Source | Page opened or record checked |
| --- | --- |
| Ball & Brown (1968), JAR 6(2) 159–178 | [EconPapers](https://econpapers.repec.org/RePEc:bla:joares:v:6:y:1968:i:2:p:159-178) |
| Foster, Olsen & Shevlin (1984), TAR 59(4) | [AAA](https://publications.aaahq.org/accounting-review/article-abstract/59/4/574/17857/Earnings-Releases-Anomalies-and-the-Behavior-of) |
| Bernard & Thomas (1989), JAR 27 Suppl. 1–36 | [IDEAS](https://ideas.repec.org/a/bla/joares/v27y1989ip1-36.html) |
| Bernard & Thomas (1990), JAE 13(4) 305–340 | [EconBiz](https://www.econbiz.de/Record/evidence-that-stock-prices-do-not-fully-reflect-the-implications-of-current-earnings-for-future-earnings-bernard-victor/10005492575/Description) |
| Fink (2020), Univ. of Graz WP 2020-04 | [Graz](https://static.uni-graz.at/fileadmin/sowi/Working_Paper/2020-04_Fink.pdf) |
| Livnat & Mendenhall (2006), JAR 44(1) 177–205 | [EconPapers](https://econpapers.repec.org/RePEc:bla:joares:v:44:y:2006:i:1:p:177-205) |
| Chordia, Goyal, Sadka, Sadka & Shivakumar (2009), FAJ 65(4) | [IDEAS](https://ideas.repec.org/a/taf/ufajxx/v65y2009i4p18-32.html) |
| Chordia, Subrahmanyam & Tong (2014), JAE 58(1) | [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0165410114000275), [Feb 2014 version](https://warwick.ac.uk/fac/soc/wbs/subjects/finance/events/seminars/cst.pdf) |
| Martineau (2022), CFR 11(3–4) 613–646 | [EconPapers](https://econpapers.repec.org/article/nowjnlcfr/104.00000122.htm) |
| Hou, Xue & Zhang (2020), RFS 33(5); NBER WP 23394 | [Published article (author site)](https://theinvestmentcapm.com/uploads/1/2/2/6/122679606/houxuezhang2019rfs.pdf), [NBER](https://www.nber.org/papers/w23394) |
| Richardson, Tuna & Wysocki (2010), JAE 50(2–3) | [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0165410110000406) |
| Dickerson, Julliard & Mueller, JFE 182 (2026) | [EconPapers](https://econpapers.repec.org/RePEc:ehl:lserod:138476) |
| Daniel, Hirshleifer & Sun (2020), RFS 33(4) | [EconPapers](https://econpapers.repec.org/RePEc:oup:rfinst:v:33:y:2020:i:4:p:1673-1736.), [NBER WP 24163](https://www.nber.org/papers/w24163.pdf) |
| Hirshleifer, Peng & Wang (2025), RFS 38(3) | [NBER WP 30860](https://www.nber.org/system/files/working_papers/w30860/w30860.pdf) |
| Subrahmanyam (2025), SSRN 5930255 | [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5930255) |
| DellaVigna & Pollet (2009), JF 64(2) 709–749 | [EconPapers](https://econpapers.repec.org/RePEc:bla:jfinan:v:64:y:2009:i:2:p:709-749) |
| Mendenhall (2004), J. Business 77(4) | [IDEAS](https://ideas.repec.org/a/ucp/jnlbus/v77y2004i4p875-894.html) |
| Sadka (2006), JFE 80(2) | [EconBiz](https://econbiz.de/Record/momentum-and-post-earnings-announcement-drift-anomalies-the-role-of-liquidity-risk-sadka-ronnie/10005376580) |
| Chan, Jegadeesh & Lakonishok (1996), JF 51(5) | [EconPapers](https://econpapers.repec.org/RePEc:bla:jfinan:v:51:y:1996:i:5:p:1681-1713) |
| Brandt, Kishore, Santa-Clara & Venkatachalam (2008 version) | [UCLA author copy](https://www.anderson.ucla.edu/documents/areas/fac/finance/santa_clara_surprises.pdf), [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=909563) |
| Chen & Zimmermann (2022), CFR 11(2) | [now publishers](https://nowpublishers.com/article/Details/CFR-0112), [FEDS 2021-037](https://www.federalreserve.gov/econres/feds/files/2021-037pap.pdf) |
| Ertimur, Livnat & Martikainen (2003), RAS 8 | [Springer](https://link.springer.com/article/10.1023/A:1024409311267) |
| Jegadeesh & Livnat (2006a), JAE 41(1–2) | [IDEAS](https://ideas.repec.org/a/eee/jaecon/v41y2006i1-2p147-171.html), [author submission](https://pages.stern.nyu.edu/~jlivnat/JAE%20submission.pdf) |
| Jegadeesh & Livnat (2006b), FAJ 62(2) | [IDEAS](https://ideas.repec.org/a/taf/ufajxx/v62y2006i2p22-34.html) |
| Livnat (2003 draft) | [NYU](https://pages.stern.nyu.edu/~jlivnat/drift%20revenue%20and%20earnings.pdf) |
| Chiu & Haight (2014 WP) | [LMU](https://cba.lmu.edu/media/lmucollegeofbusinessadministration/undergrad/Gross%20Profit%20Surprises.pdf) |
| He & Narayanamoorthy (2020), JAE 69(1) | [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0165410119300333), [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3057632), [2018 draft](https://www.naaim.org/wp-content/uploads/2018/05/2018_00M_Earnings-Acceleration-and-Stock-Returns_NAAIM-Submission-with-title-page.pdf) |
| American Century (marketing note) | [PDF](https://res.americancentury.com/docs/revisiting-earnings-acceleration.pdf) |
| Kasznik & Lev (1995), TAR 70(1) | [Library index](https://acnpsearch.tweb-dev.unibo.it/singlejournalindex/60511100) |
| Tucker (2007), TAR 82(4) | [Author's list](https://bear.warrington.ufl.edu/tucker/Publications.pdf) |
| Soffer, Thiagarajan & Walther (2000), RAS 5(1) | [IDEAS](https://ideas.repec.org/a/spr/reaccs/v5y2000i1d10.1023_a1009643517840.html) |
| Rogers & Stocken (2005), TAR 80(4) | [CU Experts](https://experts.colorado.edu/display/pubid_54733) |
| Anilowski, Feng & Skinner (2007), JAE 44(1–2) | [IDEAS](https://ideas.repec.org/a/eee/jaecon/v44y2007i1-2p36-63.html) |
| Ng, Tuna & Verdi (2013), RAS 18(4) | [SMU postprint](https://core.ac.uk/download/13249539.pdf) |
| Das, Kim & Patro (2012), JBFA 39(7–8) | [Wiley](https://onlinelibrary.wiley.com/doi/10.1111/j.1468-5957.2012.02298.x) |
| Chen, Matsumoto & Rajgopal (2011), JAE 51(1–2) | [Author preprint](https://business.columbia.edu/sites/default/files-efs/pubfiles/12918/Rajgopal_is_silence.pdf) |
| Beaver (1968), JAR 6 Suppl. | [EconPapers](https://econpapers.repec.org/RePEc:bla:joares:v:6:y:1968:i::p:67-92) |
| Chari, Jagannathan & Ofer (1988), JFE 21(1) | [Kellogg](https://www.kellogg.northwestern.edu/academics-research/research/detail/1988/seasonalities-in-security-returns-the-case-of-earnings-announcements/?p=1) |
| Frazzini & Lamont (2007), NBER WP 13090 | [NBER paper](https://www.nber.org/system/files/working_papers/w13090/w13090.pdf) |
| Cohen, Dey, Lys & Sunder (2007), JAE 43(2–3) | [UMN Experts](https://experts.umn.edu/en/publications/earnings-announcement-premia-and-the-limits-to-arbitrage/) |
| Barber, De George, Lehavy & Trueman (2013), JFE 108(1) | [Author copy of published article](https://webuser.bus.umich.edu/rlehavy/BDLT.pdf) |
| Savor & Wilson (2016), JF 71(1) | [Wiley](https://onlinelibrary.wiley.com/doi/10.1111/jofi.12361) |
| Novy-Marx (2015a), NBER WP 20984 | [EconPapers](https://econpapers.repec.org/paper/nbrnberwo/20984.htm) |
| Novy-Marx (2015b), NBER WP 20985 | [NBER](https://www.nber.org/papers/w20985) |
| McLean & Pontiff (2016), JF 71(1) | [Article PDF](https://www.gwern.net/doc/economics/2016-mclean.pdf) |
| Chen & Velikov (2023), JFQA 58(3) | [EconPapers](https://econpapers.repec.org/RePEc:cup:jfinqa:v:58:y:2023:i:3:p:968-1004_2) |
| Jensen, Kelly & Pedersen (2023), JF 78(5) | [Published version (CBS)](https://research-api.cbs.dk/ws/portalfiles/portal/95651880/theis_ingerslev_jensen_et_al_is_there_a_replication_crisis_in_finance_publishersversion.pdf) |
| Chen, DeFond & Park (2002), JAE 33(2) | [HKU Hub](https://hub.hku.hk/handle/10722/177896) |
| Bhushan (1994), JAE 18(1) | [KB library record](https://ibl.kb.nl/article/0000000010348/18/1/2/lang/uk) |
| SEC Financial Statement Data Sets documentation | [SEC](https://www.sec.gov/dera/data/fsds.pdf) |
| SEC Form 10-Q general instructions | [SEC](https://www.sec.gov/files/form10-q.pdf) |
| SEC interactive data (XBRL) compliance guide | [SEC](https://www.sec.gov/info/smallbus/secg/interactivedata-secg.htm) |

---

## Unverified: do not rely on without checking

Each item was tried twice. None of the report's conclusions depends on it any more; each was replaced or narrowed as noted.

- **[U1] Bernard & Thomas (1989) specific figures:** a 4.2% decile hedge return over 60 days, 5.3% for small firms, positive in 41 of 48 quarters, and a large share of the drift within 5 days. *Tried:* IDEAS/DOI records (no abstract), JSTOR (blocked), full-text search (only Scribd/Studypool copies, which are not primary sources). *Replaced by:* Fink (2020), about ±2% over 60 days (≈4% a quarter).
- **[U2] Livnat & Mendenhall (2006) sample years (~1987–2003) and a ~6.9% combined extreme-portfolio drift.** *Tried:* Wiley page (fetch failed), IDEAS and EconPapers (abstract only), search for an author or SSRN full text (none found). *Narrowed to:* the abstract's verified claim that analyst-based drift is significantly larger.
- **[U3] Ertimur, Livnat & Martikainen (2003) short-window return magnitudes.** *Tried:* Springer page (abstract only). *Narrowed to:* the abstract's qualitative findings.
- **[U4] Anilowski, Feng & Skinner (2007): "about 50% of firms (value-weighted) were guiding by 2004".** *Tried:* IDEAS (no abstract), journal abstract text, search for the working paper (none found). *Replaced by:* Chen, Matsumoto & Rajgopal (2011), NIRI survey figures on quarterly guidance (75% → 61%; survey years not stated).
- **[U5] Das, Kim & Patro (2012) magnitudes and size result:** −5.03% on day 0 and then +3.90% over days +2 to +30 for cuts; +1.07% and then +5.45% for raises; 30-day Carhart alphas of 2.89% and 2.13%; drift weaker in larger firms. These came from 2007 conference slides. *Tried:* Wiley page (abstract only), SSRN 1965692 record (no text). *Narrowed to:* the published abstract.
- **[U6] Easton & Zmijewski (1993): median 10-Q lags of 46 days (NYSE/AMEX) and 52 days (Nasdaq).** *Tried:* EconPapers/IDEAS (no abstract), JSTOR (blocked). *Replaced by:* SEC Form 10-Q deadlines (40 and 45 days).
- **[U7] Chen, DeFond & Park (2002): "about 37% of earnings releases include balance sheets".** *Tried:* HKU Hub abstract (no percentage), ScienceDirect (link pointed to a different article). *Narrowed to:* the abstract's finding that balance sheets are disclosed more often when earnings are less informative.
- **[U8] Chan, Jegadeesh & Lakonishok (1996) large-company-only tests.** Only a CFA Digest summary says these exist. *Tried:* NBER w5375 PDF (unreadable encoding in two tools), JSTOR (blocked). *Replaced by:* Brandt et al.'s top-1,000-firm test.
- **[U9] Bhushan (1994), "An informational efficiency perspective on the post-earnings announcement drift", JAE 18(1).** The record exists (KB library), but the paper's argument linking drift to trading costs was not read. *Tried:* library record; publisher abstract not opened. Cited only as a pointer.
- **[U10] Alpha Architect calling Novy-Marx's claim "highly debatable".** *Tried:* the cited Alpha Architect page (Larry Swedroe). The phrase is not there; the page presents Novy-Marx's findings favourably. *Removed.*
- **[U11] Hou, Xue & Zhang quoting Jegadeesh & Livnat's revenue-surprise spread as 4.42% over six months.** *Tried:* HXZ NBER PDF and the published version on the author site (the visible text does not contain it). *Replaced by:* the J&L JAE submission's own figures (+1.82% / −2.63%, spread ≈4.45%).
