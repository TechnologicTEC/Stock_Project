# News Sentiment, Investor Attention and Social Media as Predictors of US Stock Returns

**A literature review for a point-in-time, long-only, monthly S&P 500 / S&P 400 scoring model**

Final version, 4 December 2026.

## How this report was checked

Every reference was looked up on its primary record: the journal or publisher page, SSRN, NBER, arXiv, or the author's own page. The numbers quoted here were checked in the paper's own text. Search snippets alone were not accepted.

Anything that could not be confirmed that way has been moved out of the body. It is listed in the last section, "Unverified: do not rely on without checking". The body relies only on verified material.

---

## Bottom line

For a long-only S&P 500 and S&P 400 model rebalanced monthly, none of these signals is a strong standalone alpha factor.

News tone and social-media signals do predict returns, but most published effects:

- last only days;
- sit in small and illiquid stocks;
- are stronger on the short side;
- have shrunk since publication.

The one route with direct evidence at a monthly horizon is news tone aggregated over a week or a month and read with a modern scorer (Heston & Sinha). Use it mainly to penalize names with persistently negative tone. Treat spikes in retail attention as contrarian "avoid" flags, not buy signals.

## Key findings

1. **Most of the link is same-day.** Ke, Kelly & Xiu's tradable next-day news strategy has an equal-weighted Sharpe ratio of 4.29. Heston & Sinha find daily news "predicts stock returns for only 1 to 2 days."
2. **Aggregation reaches monthly horizons.** In Heston & Sinha, weekly news tone predicts returns for 13 weeks. The authors also report "similar results with biweekly and monthly aggregation" (Thomson Reuters news, 2003–2010).
3. **Size matters for every signal.** Value-weighted Sharpe ratios are about a quarter to a third of equal-weighted ones:
   - Ke, Kelly & Xiu: 1.33 vs 4.29.
   - Chen, Kelly & Xiu (LLaMA2): 0.98 vs 4.16.
   - Day-1 returns after news are 29.06 bps for small stocks and 5.66 bps for large stocks.
   - In Lopez-Lira & Tang, the top size tercile's drift strategy has a Sharpe ratio of 0.06.
4. **The long side in large stocks.** In Ke, Kelly & Xiu's value-weighted strategy, the long leg's Sharpe ratio is 1.06 and the short leg's is 0.04. That helps a long-only book, but it is still a one-day holding. For slower drift, most studies point to *negative* news (Heston & Sinha; Lopez-Lira & Tang; Tetlock et al.). A long-only book uses that by underweighting or excluding names.
5. **Decay is the norm.**
   - WallStreetBets predictability was "eliminated post-GME."
   - Lopez-Lira & Tang's GPT strategy Sharpe ratio fell from 6.54 (2021Q4) to 1.22 (Jan–May 2024).
   - Loughran–McDonald tone stopped explaining 10-K filing returns once the sample ran to 2019 (Frankel, Jennings & Lee).
   - Across 97 anomalies, returns are 26% lower out of sample and 58% lower after publication (McLean & Pontiff).
6. **Attention is not sentiment.** Social-media sentiment predicts *higher* next-day returns; attention predicts *lower* ones (Cookson, Lu, Mullins & Niessner). Attention is correlated across platforms (0.595 between StockTwits and Twitter); sentiment is not (0.125). Combining both in one score cancels signal.

---

## 1. News sentiment: dictionaries, FinBERT, ML and LLMs

Text sentiment carries real information, but almost all of it is priced within one or two days. The exception is tone aggregated over weeks.

### Tetlock (2007), *Journal of Finance* 62(3): 1139–1168

- **Sample:** the WSJ "Abreast of the Market" column, 1984–1999. This is a market-level (Dow index) time series.
- **Signal:** a pessimism factor from the 77 General Inquirer categories. It loads mainly on Negative, Weak, Fail and Fall.
- **Effect:**
  - 1 SD more pessimism lowers next-day Dow returns by 8.1 bps (t = 3.94).
  - There is a 6.8 bps reversal over days 2–5.
  - The effect on small stocks (SMB) "appears to be longer lasting."
- **Use:** market-level only. It cannot rank stocks.

### Tetlock, Saar-Tsechansky & Macskassy (2008), *Journal of Finance* 63(3): 1437–1467

- **Sample:** Dow Jones News Service (DJNS) and WSJ stories on S&P 500 firms, 1980–2004.
- **Signal:** fraction of negative words, standardized on the prior year.
- **Effect:**
  - Next-day abnormal returns are 3.20 bps lower per 1 SD of negative words (DJNS).
  - For stories about earnings, the total underreaction is −11.97 bps; for other stories it is −1.61 bps.
- **Trading:** a daily long-short strategy earns 21.1% a year before costs. Published Table IV:

  | Round-trip cost | Abnormal return | Raw return |
  | --- | --- | --- |
  | 8 bps | 1.99% | 0.25% |
  | 10 bps | −2.71% | −4.37% |

  The authors say it is "no longer profitable after accounting for reasonable levels of transaction costs."
- **Use:** this is the clearest large-cap evidence. The information is real but priced within about a day.

$$neg_{i,t} = \frac{Neg_{i,t} - \mu_{t-1}}{\sigma_{t-1}}, \quad Neg_{i,t} = \frac{\#\text{negative words}}{\#\text{total words}}$$

```
neg_{i,t} = \frac{Neg_{i,t} - \mu_{t-1}}{\sigma_{t-1}}, \quad Neg_{i,t} = \frac{\#\text{negative words}}{\#\text{total words}}
```

### Loughran & McDonald (2011), *Journal of Finance* 66(1): 35–65

- Finance-specific word lists built from 10-Ks (1994–2008). They are linked to filing returns, volume, volatility, fraud, material weakness and unexpected earnings.
- **Decay:** Frankel, Jennings & Lee (2022, *Management Science* 68(7): 5514–5532) find that LM measures "only explain returns at 10-K filing dates during the time period of their study." Extended to 2019, LM tone no longer explains 10-K filing returns, while machine-learning measures still do.

### FinBERT: two different models

- **Huang, Wang & Yang (2023), *Contemporary Accounting Research* 40(2): 806–841.**
  - Pre-trained on three corpora (4.9bn tokens in total, per the authors' model card and their companion arXiv paper 2006.08097):
    - 10-Ks and 10-Qs, 1994–2019: 2.5bn tokens.
    - Earnings-call transcripts, 2004–2019: 1.3bn tokens.
    - Analyst reports: 1.1bn tokens.
  - Sentence-classification accuracy is 88.2%, versus 62.1% for the LM dictionary.
  - This is a measurement result. It does not establish a monthly return premium.
- **Araci (2019), arXiv:1908.10063.**
  - A separate model, from a University of Amsterdam MSc thesis.
  - Further pre-trained on Reuters TRC2-financial; fine-tuned on Financial PhraseBank and FiQA.
- **FinBERT vs LM in returns.** Sidhu, Fan & Pishgar (2026, arXiv:2604.13260, a preprint, not peer-reviewed) study 16,428 S&P 500 earnings calls from 2015–2025. They find FinBERT tone "entirely subsumes" LM tone: in the joint regression FinBERT has t = 5.90 and LM t = 0.86.

### Ke, Kelly & Xiu (2019), "Predicting Returns with Text Data", NBER WP 26186

- **Method:** SESTM, a supervised sentiment model trained on Dow Jones Newswires and tested out of sample. It is a daily strategy with turnover of about 92–95%.
- **Sharpe ratios:**
  - Equal-weighted: 4.29 (long leg 2.12, short leg 1.21).
  - Value-weighted: 1.33 (long leg 1.06, short leg 0.04).
- **Comparison:** value-weighted SESTM 1.33 vs RavenPack 1.14 vs LM 0.73. Equal-weighted: 4.29 vs 3.24 vs 1.71.
- In the authors' words, "news article sentiment is a stronger predictor of future returns to small stocks."

### Chen, Kelly & Xiu, "Expected Returns and Large Language Models" (SSRN 4416687, working paper)

- **Signal:** LLM embeddings of news. Equal-weighted long-short Sharpe ratios:

  | Model | EW Sharpe |
  | --- | --- |
  | LLaMA2 | 4.16 |
  | SESTM | 3.43 |
  | Word2vec | 3.06 |
  | LM dictionary | 2.29 |

- **Value-weighted:** LLaMA2 drops to 0.98.
- **Size:** day-1 returns after news are 29.06 bps for small stocks and 5.66 bps for big stocks. For big stocks the effect is near zero from day 2.

### Lopez-Lira & Tang (2026), *Journal of Financial Economics* 184: 104335

- **Sample:** headlines on 4,123 US stocks, October 2021–May 2024. This is after the GPT training cutoff.
- **Signal:** GPT-4 classifies each headline as good, bad or neutral.
- **Initial reaction:** about a 90% hit rate on the non-tradable initial reaction. Average reactions:
  - Overnight news: +1.27% (positive) and −1.79% (negative).
  - Intraday news: +1.33% and −3.11%.
- **Drift:** lasts one to two days. The strategy Sharpe ratio is 2.97 equal-weighted vs 0.56 value-weighted (overnight news, before costs).
- **By size tercile** (online appendix, Tables OA9 and OA10):

  | Size tercile | Drift after negative news | Drift-strategy Sharpe |
  | --- | --- | --- |
  | Small | −0.70% | 3.09 |
  | Medium | −0.18% | 2.09 |
  | Large | +0.06% | 0.06 |

- **Decay:** the Sharpe ratio fell from 6.54 (2021Q4) to 3.68 (2022), 2.33 (2023) and 1.22 (Jan–May 2024).

### Look-ahead bias in LLM backtests

- **Glasserman & Lin (2024), *Journal of Financial Data Science* 6(1): 25–42.**
  - They separate look-ahead bias from a "distraction effect": the model's general knowledge of the company interfering with reading the text.
  - In sample (2015–Sep 2021), anonymized headlines did *better* for GPT-3.5.
  - Their Thomson Reuters set covers S&P 500 firms, with a median market cap of $56.7bn.
- **He, Lv, Manela & Wu (2026), "Chronologically Consistent Large Language Models", *Journal of Financial Economics* 185: 104374.**
  - They train ChronoBERT and ChronoGPT only on text available at each date.
  - For next-day news returns, and at horizons up to one quarter, real-time models match models with look-ahead. They call look-ahead bias "relatively modest" in this setting.

### Heston & Sinha (2017), *Financial Analysts Journal* 73(3): 67–83

- **Sample:** 900,754 Thomson Reuters news stories, 2003–2010, scored by Reuters' neural-network sentiment engine.
- **Findings:**
  - Daily news predicts returns for one to two days.
  - Weekly news predicts returns for 13 weeks, with "similar results with biweekly and monthly aggregation."
  - Positive news is absorbed quickly. Negative news predicts low returns for up to a quarter, and much of the delayed response comes around the next earnings announcement.
  - Firms with neutral news outperform firms with no news.
- **Use:** this is the most relevant paper for monthly rebalancing. No size split was found.

*Not relevant here:* Jiang, Kelly & Xiu (2023, *Journal of Finance* 78(6): 3193–3249), "(Re-)Imag(in)ing Price Trends", is a price-chart image model, not a text model.

---

## 2. News volume and media coverage

The no-media premium is real but lives in small, little-covered stocks, which barely exist in the S&P 500.

### Fang & Peress (2009), *Journal of Finance* 64(5): 2023–2052

- **Sample:** all NYSE stocks plus 500 random Nasdaq stocks, 1993–2002, priced at $5 or more. Coverage is counted monthly in the NYT, USA Today, WSJ and Washington Post.
- **Effect:**
  - No-coverage stocks beat high-coverage stocks by about 3% per year after risk adjustment (0.65–1% per month in the conclusion).
  - The gap is 8–12% per year among small stocks and stocks with low analyst coverage, high individual ownership or high idiosyncratic volatility.
  - The premium is "remarkably stable for at least 12 months."
- **Fit:** almost every S&P 500 name is heavily covered, so the no-coverage bucket hardly exists there. No post-2010 US replication was found.

**Rating:** weak for the S&P 500, weak to mixed for the S&P 400.

---

## 3. Attention measures

Retail attention (Google, Wikipedia) predicts short-lived price pressure that later reverses, and only in smaller stocks. Institutional attention is useful as a conditioning variable.

### Da, Engelberg & Gao (2011), *Journal of Finance* 66(5): 1461–1499

- **Sample:** 3,606 stocks ever in the Russell 3000, January 2004–June 2008. Stock-weeks priced under $3 are excluded.
- **Signal:** weekly abnormal Google search volume for the ticker:

$$ASVI_{t} = \log(SVI_{t}) - \log\left[\operatorname{Med}(SVI_{t-1}, \ldots, SVI_{t-8})\right]$$

```
ASVI_{t} = \log(SVI_{t}) - \log\left[\operatorname{Med}(SVI_{t-1}, \ldots, SVI_{t-8})\right]
```

- **Effect** (per 1 SD of ASVI, DGTW-adjusted):

  | Window | Return |
  | --- | --- |
  | Week 1 | +18.7 bps |
  | Week 2 | +14.9 bps |
  | Week 3 | +3.85 bps |
  | Week 4 | −1.6 bps |
  | Weeks 5–52 | −28.9 bps (t = 1.69) |

- **Size:** "the positive price pressure is only present among the smaller half" of the Russell 3000. That larger half contains essentially all of the S&P 500 and most of the S&P 400.
- **Robustness:** results are similar before and after Google Trends went public in May 2006.

### Bijl, Kringhaug, Molnár & Sandvik (2016), *International Review of Financial Analysis* 45: 150–156

- **Sample:** S&P 500 companies (a panel of 431 firms). Search data cover 2008–2013; stock data start in 2007.
- **Effect:** high search volume is followed by *negative* returns.
- **Trading:** selling high-search stocks and buying low-search stocks is profitable only before transaction costs.

### Da, Engelberg & Gao (2015), "The Sum of All FEARS", *Review of Financial Studies* 28(1): 1–32

A market-level sentiment index built from household searches. It is time-series only and cannot rank stocks.

### Ben-Rephael, Da & Israelsen (2017), "It Depends on Where You Search", *Review of Financial Studies* 30(9): 3009–3047

The full subtitle is "Institutional Investor Attention and Underreaction to News".

- **Signal:** abnormal institutional attention (AIA), measured from news searching and reading on Bloomberg terminals.
- **Findings:**
  - AIA responds faster than Google attention and leads it.
  - AIA "facilitates permanent price adjustment."
  - Post-earnings and post-recommendation drift come "almost exclusively from announcements with limited institutional investor attention."
- **Use:** an interaction term with an earnings-surprise signal. The data are available only inside Bloomberg (paid).

### Wikipedia page views

- **Moat et al. (2013), *Scientific Reports* 3: 1801.** Wikipedia views before Dow moves; index-level only.
- **Ungeheuer, "Stock Returns and the Cross-Section of Investor Attention"** (2017 working paper; chapter of a University of Mannheim dissertation).
  - Stocks ranked as daily winners or losers get large spikes in attention. Non-ranked stocks with extreme returns do not.
  - This is a reverse-causality warning for any page-view signal.
- **Kumar, Ruenzi & Ungeheuer, "Daily Winners and Losers"** (working paper, AFA 2018).
  - Sample: US stocks priced at $5 or more, 1963–2015.
  - Stocks ranked as daily winners or losers underperform unranked stocks by 1.60% in the following month.
- **Pyun (2024), "The Wikipedia Effect", *Economics Letters* 241: 111836.**
  - Firms with rising page views have higher returns.
  - A high-minus-low portfolio earns significant alphas.

**Rating:** weak. The evidence is thin and the sign varies with horizon.

---

## 4. Retail attention and trading

Spikes in retail buying predict losses over about a month. Aggregate retail holdings did not underperform in the one short sample studied.

### Barber & Odean (2008), "All That Glitters", *Review of Financial Studies* 21(2): 785–818

Individual investors are net buyers of attention-grabbing stocks: stocks in the news, with abnormal volume, or with extreme returns. This is the basis for treating attention as a contrarian signal.

### Barber, Huang, Odean & Schwarz (2022), *Journal of Finance* 77(6): 3141–3190

- **Sample:** Robinhood holder counts from Robintrack, 2018–2020.
- **Effect:** "Average 20-day abnormal returns are −4.7% for the top stocks purchased each day."
- **Size:** no large-cap split was found.
- **Data:** Robintrack stopped updating in August 2020, when Robinhood shut the API it used. The archive can still be downloaded.

### Welch (2022), "The Wisdom of the Robinhood Crowd", *Journal of Finance* 77(3): 1489–1527

- **Sample:** June 2018–August 2020. The portfolio weights each stock by its number of Robinhood holders.
- **Effect:**
  - With monthly rebalancing, six-factor alpha is 1.29% per month (t = 2.46).
  - CAPM alpha is not significant (0.61%, t = 1.13).
  - A trading-volume factor explains about half of the alpha.
- **Tilt:** the portfolio loads positively on SMB (0.45 with daily rebalancing, 0.89 with monthly), so it tilts toward *smaller* stocks.

**Where they disagree.** Barber et al. study *flows into* attention-grabbing names, which lose money. Welch studies the *stock of holdings*, which did fine. For a monthly model, the usable side is Barber et al.: treat buying spikes as an avoid flag. Welch does not show that retail holdings of large caps are safe, because his portfolio tilts small.

---

## 5. Social media: message boards, StockTwits, Seeking Alpha, Reddit

Seeking Alpha long-form tone is the only crowd source with multi-month predictability and a link to earnings. StockTwits and Reddit signals are next-day effects in smaller stocks, or they died after publicity.

### Antweiler & Frank (2004), "Is All That Talk Just Noise?", *Journal of Finance* 59(3): 1259–1294

- **Sample:** more than 1.5 million Yahoo! Finance and Raging Bull messages on the 45 firms in the Dow Jones Industrial Average and the Dow Jones Internet Index, 2000.
- **Findings:**
  - Message volume predicts volatility.
  - The return effect is "statistically significant but economically small."
  - Disagreement goes with higher trading volume.

### Chen, De, Hu & Hwang (2014), "Wisdom of Crowds", *Review of Financial Studies* 27(5): 1367–1403

- **Sample:** 97,070 single-ticker Seeking Alpha articles, plus their comments, 2005–2012.
- **Effect:**
  - 1% more negative words in articles means abnormal returns 0.379% lower over days t+3 to t+60 (t = −2.24).
  - For comments the figure is 0.194% (t = −3.44).
  - Predictability shows at one month, three months, six months, one year and three years.
  - Article tone also predicts earnings surprises.
- **Size:** sample firms average $10.3bn in market cap, versus $3.3bn for the average CRSP/Compustat firm. That is a better fit for an S&P 500/400 universe than StockTwits-based signals.
- **Limit:** not replicated at a monthly horizon after 2012.

### Cookson, Lu, Mullins & Niessner (2024), "The Social Signal", *Journal of Financial Economics* 158: 103870

- **Sample:** firm-day data from StockTwits, Twitter and Seeking Alpha, 2012–2021.
- **Effect:**
  - Sentiment predicts higher next-day returns: from +2.2 bps (Twitter) to +7.8 bps (Seeking Alpha).
  - The common attention component predicts lower next-day returns: −13 bps per SD.
- **Size:**
  - StockTwits leans toward small caps; Twitter and Seeking Alpha toward large caps.
  - The attention effect is "most evident for StockTwits for small- and mid-cap firms."
  - Sentiment is more informative in small and mid caps.
- **Platform change:** after StockTwits raised its character limit from 140 to 1,000 on 8 May 2019, its sentiment coefficient rose by 7 bps.
- **Data:** free firm-day download, 2012–2021, on Mendeley Data (linked from Runjing Lu's site).

### Cookson & Niessner (2020), "Why Don't We Agree?", *Journal of Finance* 75(1): 173–228

This paper studies StockTwits disagreement and trading volume: within-group disagreement relates more tightly to volume. It is not a return-prediction paper.

### Renault (2017), *Journal of Banking & Finance* 84: 25–40

The change in StockTwits market sentiment in the first half-hour predicts the S&P 500 ETF's last half-hour return, driven by novice traders. It is market-level and intraday, so it is not usable for monthly stock ranking.

### Engelberg, Hwang, Lu & Mullins, "Giving Users What They Want: Social Media and Anomalies" (SSRN 6908458, June 2026)

- **Sample:** StockTwits, August 2010–December 2024, 1,796 stocks.
- **Finding:** stocks in the short leg of more than 200 anomalies attract more posts and more bullish sentiment than long-leg stocks.
- **Use:** this supports StockTwits bullishness as a *negative* signal. It is a working paper.

### Bradley, Hanousek, Jame & Xiao (2024), "Place Your Bets?", *Review of Financial Studies* 37(5): 1409–1459

- **Signal:** moderator-verified "Due Diligence" buy and sell posts on WallStreetBets.
- **Before GameStop:**
  - Buy recommendations earn 1.1% two-day announcement returns.
  - The authors' 2021 working paper abstract reports drift of +2% over the next month and "nearly 5%" over the quarter. Its body gives a 13-week DGTW-adjusted return of 6.17%.
  - The October 2021 draft reports +6.04% one-month returns per extra buy report, or +2.32% excluding GME and AMC.
- **After GameStop:** "This predictability is eliminated post-GME." Reports shift toward price-pressure and attention plays.
- **Coverage:** WSB reports tilt toward young, volatile stocks with low institutional ownership and high short interest. Coverage rises with firm size.

---

## 6. Finfluencers and YouTube stock picks

No credible evidence shows influencer picks beating the market over a month in US large or mid caps. The evidence points to short pumps followed by reversals, and to most finfluencers having negative skill.

### Kakhbod, Kazempour, Livdan & Schürhoff, "Finfluencers"

Available as SSRN 4428232, Swiss Finance Institute RP 23-30 and CEPR DP 20204 (2025).

- **Sample** (March 2025 version, author's site): 72 million StockTwits tweets by more than 29,000 finfluencers.
- **Skill split:**
  - 28% are skilled, earning up to +2.6% per month in abnormal returns.
  - 17% are unskilled.
  - 55% are "antiskilled", earning −2.3% per month. (The August 2023 draft reports 28/16/56.)
- **Following:** antiskilled finfluencers have more followers, and their optimistic tweets precede price reversals.
- **Data:** building the skill sort needs message-level history with user IDs, which StockTwits no longer gives new developers.

### Black (2026), "YouTube Finfluencers and Retail Investor Stock Trading" (SSRN 6451318)

- **Method:** an LLM extracts stock mentions and stances from video transcripts.
- **Findings:**
  - Finfluencers cover high-attention stocks with extreme recent returns.
  - Picks show "modest short-run returns, but do not generate abnormal performance over longer horizons."
  - Retail buys are about 3.4% higher one hour after a mention.

### Leite, Moraes & Moura (2025), "Pay to Pump", *Applied Economics Letters* 33(21): 4220–4224

- **Sample:** sponsored YouTube videos, 2022–2024.
- **Effect:** promoted stocks rise 7.9% on release day and 11.8% within 5 days, then "revert to pre-promotion levels within 30 days."
- **Other findings:** the sponsorship amount is linked to higher returns; subscriber count is not.

### Non-US evidence

- **Lalwani (2025), *Economics Letters* 255: 112511.** Indian YouTubers' recommendation counts predict returns.
- **Jang & Jun (2025), *International Review of Financial Analysis* 97: 103782.** South Korean YouTube view counts act as an investor-attention proxy linked to returns.
- Both have limited relevance to US large caps.

---

## 7. How the effects have behaved since 2010

- **News text:** next-day predictability survived past 2010 but is shrinking. Lopez-Lira & Tang's Sharpe ratio fell from 6.54 in 2021Q4 to 1.22 in Jan–May 2024.
- **Dictionaries:** LM tone lost its link to 10-K filing returns over 1996–2019 (Frankel, Jennings & Lee).
- **Crowd signals:**
  - WallStreetBets due-diligence posts lost their predictive power after January 2021.
  - Robintrack ended in August 2020.
  - StockTwits sentiment got *more* informative after its 2019 format change (Cookson et al.).
- **Google search:** the sign turned negative in 2008–2013 for S&P 500 firms (Bijl et al.).
- **Base rates:**
  - McLean & Pontiff (2016, *Journal of Finance* 71(1): 5–32): across 97 predictors, returns are 26% lower out of sample and 58% lower after publication.
  - Hou, Xue & Zhang (2020, *Review of Financial Studies* 33(5): 2019–2133): with NYSE breakpoints and value-weighting, 65% of 452 anomalies fail |t| ≥ 1.96, and 82% fail at 2.78.

## 8. Where studies disagree

- **Sign of attention.**
  - Retail attention predicts lower returns (Barber et al.; Cookson et al.; Kakhbod et al.; Kumar, Ruenzi & Ungeheuer).
  - Google search predicted short-run gains in 2004–2008 (Da et al.) but losses in 2008–2013 (Bijl et al.).
  - Wikipedia view growth predicts gains (Pyun).
  - Short-run price pressure followed by reversal reconciles most of this, so the sign depends on horizon.
- **Robinhood.** Herding flows lose money (Barber et al.). Aggregate holdings earned alpha with a small-stock tilt (Welch).
- **Seeking Alpha horizon.** Chen et al. find predictability from one month to three years over 2005–2012. Cookson et al. measure next-day effects over 2012–2021.
- **Good or bad news.**
  - At a one-day horizon, Ke, Kelly & Xiu and Chen, Kelly & Xiu find the long leg stronger.
  - Heston & Sinha and Lopez-Lira & Tang find that slower drift sits in negative news. Lopez-Lira & Tang's overnight-news short leg has a Sharpe ratio of 2.01 against 0.78 for the long leg.

## 9. Recommendations for an explainable, point-in-time, long-only, monthly S&P 500/400 model

1. **Build one news-tone feature.**
   - Score every firm-tagged article with FinBERT, or with an LLM on anonymized text dated after its training cutoff (or a chronologically consistent model).
   - Aggregate over the trailing four weeks, following Heston & Sinha's weekly-to-monthly design.
   - Use the share of negative stories and the change in tone.
   - Keep the weight small and use it mainly as a penalty.

   The monthly tone score below is my construction, not taken from a paper:

$$Tone_{i,m} = \frac{\sum_{d \in m} w_d (Pos_{i,d} - Neg_{i,d})}{\sum_{d \in m} w_d (Pos_{i,d} + Neg_{i,d}) + c}$$

```
Tone_{i,m} = \frac{\sum_{d \in m} w_d (Pos_{i,d} - Neg_{i,d})}{\sum_{d \in m} w_d (Pos_{i,d} + Neg_{i,d}) + c}
```

2. **Use attention spikes as avoid flags.** Candidates are abnormal social-media mentions, abnormal Wikipedia views, and appearances on daily winner and loser lists. Flag names whose surges coincide with extreme past returns.
3. **Seeking Alpha tone, if you can license it.** Validate it out of sample after 2012 before using it.
4. **Institutional attention as an interaction term.** If you have Bloomberg, missing AIA at an earnings announcement predicts stronger drift.
5. **Leave out of the ranking:** Google search volume, media-coverage counts, WallStreetBets, YouTube and finfluencer picks, and market-level sentiment indices.
6. **Calibrate expectations.** No study reports a monthly information coefficient for the S&P 500 or S&P 400.
   - Value-weighted Sharpe ratios are a quarter to a third of equal-weighted ones, and large-cap drift is near zero.
   - So expect small incremental ICs, showing up in the 400 before the 500.
   - Test each index separately with point-in-time constituents.

## 10. Data needed and point-in-time availability (checked December 2026)

| Source | What it provides | Cost / access | Point-in-time pitfalls |
| --- | --- | --- | --- |
| SEC EDGAR | 8-K, 10-K and 10-Q text with acceptance timestamps | Free | Use the acceptance time; after-hours filings belong to the next trading day |
| Loughran–McDonald word lists | Dictionary tone | Free (Notre Dame) | Lists are revised; freeze the version |
| FinBERT (Huang–Wang–Yang) | Sentence tone | Free model | Pre-trained on text through 2019 |
| GPT-class LLMs | Headline and article scoring | Paid API | Look-ahead and distraction; anonymize, test after the cutoff, or use chronologically consistent models |
| GDELT | News events (from 1979) and Global Knowledge Graph (from April 2013) | Free ("100% free and open") | Source mix changes; noisy entity-to-ticker mapping |
| Google Trends | Search volume index | Free | Resampled and rescaled for each pull, so not point-in-time; archive your own pulls |
| Wikimedia page views | Daily and hourly article views | Free; API data from 1 July 2015, "Pageview complete" dumps from December 2007 | Renames, redirects, bots; the bot filter changes over time |
| StockTwits | Messages with bull/bear labels | Developer page is not accepting new registrations; enterprise feeds by arrangement | History mainly via vendors or academic agreements |
| Reddit | Posts and comments | Free use at 100 queries per minute per OAuth client; $0.24 per 1,000 calls for higher use (2023 rate); commercial use needs an agreement. Pushshift public access ended 2 May 2023 | Deleted or edited posts |
| Cookson et al. data | Firm-day attention and sentiment, 2012–2021 | Free (Mendeley Data) | Ends 2021 |
| Robintrack | Robinhood holder counts | Free archive; stopped in August 2020 | Cannot be updated |
| RavenPack, LSEG MarketPsych, Bloomberg (AIA) | Entity-tagged news analytics, attention | Paid | Vendor back-fills and algorithm changes; ask for point-in-time snapshots |

General pitfalls:

- Align news to the next tradable open, never the same-day close.
- Use point-in-time index membership.
- A scorer that fits day-0 returns says little about its power one month ahead.

---

## Ranked summary

No study splits results by S&P 500 vs S&P 400. The large-cap and mid-cap columns are inferred from value-weighted vs equal-weighted results, size terciles and platform coverage.

| Rank | Signal | Evidence (1 month, cross-section) | Large caps? | Mid caps? | Data needed |
| --- | --- | --- | --- | --- | --- |
| 1 | Firm news tone aggregated weekly or monthly (FinBERT, ML or LLM), mainly negative tone | Mixed: strong at 1–2 days; weekly-to-monthly tone predicts up to 13 weeks (Heston & Sinha) | Weak: large-tercile drift near zero | Mixed: middle tercile still drifts −0.18% after negative news | Timestamped news (RavenPack, LSEG or Dow Jones; or free EDGAR 8-Ks plus GDELT) and FinBERT or an LLM |
| 2 | Seeking Alpha article and comment negativity | Mixed: one 2005–2012 study at 1–3 months; next-day only in 2012–2021 | Plausible: sample firms average $10.3bn; not tested separately | Plausible; not tested separately | Seeking Alpha text (licensed) or Cookson et al. data to 2021 |
| 3 | Retail buying spikes and attention surges (avoid list) | Mixed: −4.7% over 20 days (Robinhood); ranked winners and losers −1.60% next month | Not tested separately | Mixed: StockTwits attention effect strongest in small and mid caps | Social mention counts, retail flow from TAQ, Wikipedia views |
| 4 | Abnormal institutional attention (condition earnings drift on it) | Mixed: strong as an interaction, not a factor | Not tested separately | Not tested separately | Bloomberg AIA (paid) |
| 5 | StockTwits user skill and bullishness (contrarian) | Weak to mixed: working papers; antiskilled −2.3% per month | Weak: platform leans small-cap | Weak | Message-level StockTwits with user IDs (closed to new developers) |
| 6 | Media coverage count (no-media premium) | Weak for this universe: 1993–2002, concentrated in small stocks | Weak or none | Weak | News archives (Factiva or ProQuest, paid; GDELT free) |
| 7 | Wikipedia page-view growth | Weak: one study; sign varies with horizon | Not tested | Not tested | Wikimedia page views (free) |
| 8 | Google abnormal search volume | Weak or none: "only present among the smaller half"; negative in S&P 500 for 2008–2013 | None | None to weak | Google Trends (free, not point-in-time) |
| 9 | Daily social-media sentiment (StockTwits, Twitter) | Weak at 1 month: next-day only | Weak | Weak | Vendor feeds; X/Twitter API (paid) |
| 10 | WallStreetBets due-diligence posts | None after January 2021 | None | None | Reddit dumps or paid API |
| 11 | YouTube and finfluencer picks, incl. paid promotions | None: no long-horizon abnormal returns; promotions revert within 30 days | None | None | Transcripts plus LLM stance extraction |
| 12 | Market-level sentiment (Tetlock pessimism, FEARS, intraday StockTwits) | None for stock ranking: time series only, reverses within a week | n/a | n/a | WSJ text, Google Trends, StockTwits |

---

## References (all verified on a primary record, 3–4 December 2026)

1. Antweiler, W. & Frank, M. Z. (2004). Is All That Talk Just Noise? The Information Content of Internet Stock Message Boards. *Journal of Finance* 59(3): 1259–1294. https://doi.org/10.1111/j.1540-6261.2004.00662.x
2. Araci, D. (2019). FinBERT: Financial Sentiment Analysis with Pre-trained Language Models. arXiv:1908.10063. https://arxiv.org/abs/1908.10063
3. Barber, B. M. & Odean, T. (2008). All That Glitters: The Effect of Attention and News on the Buying Behavior of Individual and Institutional Investors. *Review of Financial Studies* 21(2): 785–818. https://doi.org/10.1093/rfs/hhm079
4. Barber, B. M., Huang, X., Odean, T. & Schwarz, C. (2022). Attention-Induced Trading and Returns: Evidence from Robinhood Users. *Journal of Finance* 77(6): 3141–3190. https://doi.org/10.1111/jofi.13183
5. Ben-Rephael, A., Da, Z. & Israelsen, R. D. (2017). It Depends on Where You Search: Institutional Investor Attention and Underreaction to News. *Review of Financial Studies* 30(9): 3009–3047. https://doi.org/10.1093/rfs/hhx031
6. Bijl, L., Kringhaug, G., Molnár, P. & Sandvik, E. (2016). Google Searches and Stock Returns. *International Review of Financial Analysis* 45: 150–156. https://doi.org/10.1016/j.irfa.2016.03.015
7. Black, A. J. (2026). YouTube Finfluencers and Retail Investor Stock Trading. SSRN 6451318. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6451318
8. Bradley, D., Hanousek, J., Jame, R. & Xiao, Z. (2024). Place Your Bets? The Value of Investment Research on Reddit's Wallstreetbets. *Review of Financial Studies* 37(5): 1409–1459. https://doi.org/10.1093/rfs/hhad098. Earlier drafts: http://ftp.mendelu.cz/RePEc/men/wpaper/76_2021.pdf and http://russelljame.com/wsb_10_25_2021.pdf
9. Chen, H., De, P., Hu, Y. & Hwang, B.-H. (2014). Wisdom of Crowds: The Value of Stock Opinions Transmitted Through Social Media. *Review of Financial Studies* 27(5): 1367–1403. https://doi.org/10.1093/rfs/hhu001
10. Chen, Y., Kelly, B. T. & Xiu, D. Expected Returns and Large Language Models. Working paper, SSRN 4416687. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4416687
11. Cookson, J. A. & Niessner, M. (2020). Why Don't We Agree? Evidence from a Social Network of Investors. *Journal of Finance* 75(1): 173–228. https://doi.org/10.1111/jofi.12852
12. Cookson, J. A., Lu, R., Mullins, W. & Niessner, M. (2024). The Social Signal. *Journal of Financial Economics* 158: 103870. https://doi.org/10.1016/j.jfineco.2024.103870
13. Da, Z., Engelberg, J. & Gao, P. (2011). In Search of Attention. *Journal of Finance* 66(5): 1461–1499. https://doi.org/10.1111/j.1540-6261.2011.01679.x
14. Da, Z., Engelberg, J. & Gao, P. (2015). The Sum of All FEARS: Investor Sentiment and Asset Prices. *Review of Financial Studies* 28(1): 1–32. https://doi.org/10.1093/rfs/hhu072
15. Engelberg, J., Hwang, B.-H., Lu, R. & Mullins, W. (2026). Giving Users What They Want: Social Media and Anomalies. SSRN 6908458. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6908458
16. Fang, L. & Peress, J. (2009). Media Coverage and the Cross-Section of Stock Returns. *Journal of Finance* 64(5): 2023–2052. https://doi.org/10.1111/j.1540-6261.2009.01493.x
17. Frankel, R., Jennings, J. & Lee, J. (2022). Disclosure Sentiment: Machine Learning vs. Dictionary Methods. *Management Science* 68(7): 5514–5532. https://doi.org/10.1287/mnsc.2021.4156
18. Glasserman, P. & Lin, C. (2024). Assessing Look-Ahead Bias in Stock Return Predictions Generated by GPT Sentiment Analysis. *Journal of Financial Data Science* 6(1): 25–42. https://doi.org/10.3905/jfds.2023.1.143
19. He, S., Lv, L., Manela, A. & Wu, J. (2026). Chronologically Consistent Large Language Models. *Journal of Financial Economics* 185: 104374. https://doi.org/10.1016/j.jfineco.2026.104374
20. Heston, S. L. & Sinha, N. R. (2017). News vs. Sentiment: Predicting Stock Returns from News Stories. *Financial Analysts Journal* 73(3): 67–83. https://doi.org/10.2469/faj.v73.n3.3. Working-paper version: FEDS 2016-048, https://www.federalreserve.gov/econresdata/feds/2016/files/2016048pap.pdf
21. Hou, K., Xue, C. & Zhang, L. (2020). Replicating Anomalies. *Review of Financial Studies* 33(5): 2019–2133. https://doi.org/10.1093/rfs/hhy131
22. Huang, A. H., Wang, H. & Yang, Y. (2023). FinBERT: A Large Language Model for Extracting Information from Financial Text. *Contemporary Accounting Research* 40(2): 806–841. https://doi.org/10.1111/1911-3846.12832. Token counts: https://huggingface.co/yiyanghkust/finbert-pretrain
23. Jang, J. & Jun, S.-G. (2025). YouTube View Count, Investor Attention and Stock Returns. *International Review of Financial Analysis* 97: 103782. https://doi.org/10.1016/j.irfa.2024.103782
24. Jiang, J., Kelly, B. & Xiu, D. (2023). (Re-)Imag(in)ing Price Trends. *Journal of Finance* 78(6): 3193–3249. https://doi.org/10.1111/jofi.13268
25. Kakhbod, A., Kazempour, S., Livdan, D. & Schürhoff, N. Finfluencers. SSRN 4428232; CEPR DP 20204 (2025). https://cepr.org/publications/dp20204. March 2025 version: https://www.akakhbod.com/uploads/1/3/9/6/13965273/finfluencers.pdf
26. Ke, Z. T., Kelly, B. T. & Xiu, D. (2019). Predicting Returns with Text Data. NBER WP 26186. https://www.nber.org/papers/w26186
27. Kumar, A., Ruenzi, S. & Ungeheuer, M. Daily Winners and Losers. Working paper (AFA 2018). https://www.aeaweb.org/conference/2018/preliminary/paper/RZYD3E7K
28. Lalwani, V. (2025). Finfluencer Recommendations. *Economics Letters* 255: 112511. https://doi.org/10.1016/j.econlet.2025.112511
29. Leite, R. de O., Moraes, F. & Moura, M. (2025). Pay to Pump: Financial Influencers and Stock Returns. *Applied Economics Letters* 33(21): 4220–4224. https://doi.org/10.1080/13504851.2025.2546061
30. Lopez-Lira, A. & Tang, Y. (2026). Can ChatGPT Forecast Stock Price Movements? Return Predictability and Large Language Models. *Journal of Financial Economics* 184: 104335. https://doi.org/10.1016/j.jfineco.2026.104335. Online appendix in arXiv v6: https://arxiv.org/html/2304.07619v6
31. Loughran, T. & McDonald, B. (2011). When Is a Liability Not a Liability? Textual Analysis, Dictionaries, and 10-Ks. *Journal of Finance* 66(1): 35–65. https://doi.org/10.1111/j.1540-6261.2010.01625.x
32. McLean, R. D. & Pontiff, J. (2016). Does Academic Research Destroy Stock Return Predictability? *Journal of Finance* 71(1): 5–32. https://doi.org/10.1111/jofi.12365
33. Moat, H. S. et al. (2013). Quantifying Wikipedia Usage Patterns Before Stock Market Moves. *Scientific Reports* 3: 1801. https://doi.org/10.1038/srep01801
34. Pyun, C. (2024). The Wikipedia Effect: Analyzing Investor Attention for Strategic Investment Decisions. *Economics Letters* 241: 111836. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5172055
35. Renault, T. (2017). Intraday Online Investor Sentiment and Return Patterns in the U.S. Stock Market. *Journal of Banking & Finance* 84: 25–40. https://doi.org/10.1016/j.jbankfin.2017.07.002
36. Sidhu, K. S., Fan, J. & Pishgar, M. (2026). Which Voices Move Markets? Speaker Identity and the Cross-Section of Post-Earnings Returns. arXiv:2604.13260 (preprint, not peer-reviewed). https://arxiv.org/abs/2604.13260
37. Tetlock, P. C. (2007). Giving Content to Investor Sentiment: The Role of Media in the Stock Market. *Journal of Finance* 62(3): 1139–1168. https://doi.org/10.1111/j.1540-6261.2007.01232.x
38. Tetlock, P. C., Saar-Tsechansky, M. & Macskassy, S. (2008). More Than Words: Quantifying Language to Measure Firms' Fundamentals. *Journal of Finance* 63(3): 1437–1467. https://doi.org/10.1111/j.1540-6261.2008.01362.x
39. Ungeheuer, M. (2017). Stock Returns and the Cross-Section of Investor Attention. Working paper; chapter of "Essays on investor behavior and financial markets", University of Mannheim. http://ub-madoc.bib.uni-mannheim.de/47506
40. Welch, I. (2022). The Wisdom of the Robinhood Crowd. *Journal of Finance* 77(3): 1489–1527. https://doi.org/10.1111/jofi.13128

Data-source pages checked:

- Wikimedia Analytics API: https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/reference/page-views.html
- Wikimedia Pageview complete dumps: https://dumps.wikimedia.org/other/pageview_complete/readme.html
- StockTwits developers: https://api.stocktwits.com/developers
- Reddit Data API Wiki: https://support.reddithelp.com/hc/en-us/articles/16160319875092-Reddit-Data-API-Wiki
- Reddit Pushshift access: https://mods.reddithelp.com/hc/en-us/articles/16678106585741-Pushshift-Access-Request
- GDELT: https://www.gdeltproject.org/data.html
- Robintrack: https://www.robintrack.net/
- Cookson et al. data: https://www.runjinglu.com/research

---

## Unverified: do not rely on without checking

None of the claims below supports a conclusion in the report. Where an earlier draft leaned on one, the body now uses a verified source or a narrower claim instead.

| Claim (where it came from) | What I tried | Status in the body |
| --- | --- | --- |
| Barber et al. (2022): 5-day abnormal returns of about −3% (−6% for the most extreme herding), and about two-thirds of herding stocks negative by day 20 | The SSRN abstract and the journal abstract give only the 20-day −4.7%. The figures appear only in copies of the draft hosted by third parties (smallake.kr, iimb.ac.in), not on SSRN, the journal or the authors' site. Barber's site links only to SSRN | Removed; the body uses the verified −4.7% at 20 days |
| Kakhbod et al.: a contrarian strategy earns 1.2% a month out of sample | Found in an August 2023 draft hosted on a UNC conference page. Not reported in the authors' March 2025 version on Kakhbod's site, and not in the SSRN or CEPR abstracts | Removed from the body and the ranked table |
| Heston & Sinha (2017): simpler dictionary methods predict short-term returns that reverse, while sophisticated methods predict larger, persistent returns (original report) | Read the FAJ abstract (Taylor & Francis page) and the FEDS 2016-048 working paper. The FEDS version makes no such head-to-head comparison. The FAJ full text is paywalled | Removed; the body keeps only the verified daily vs weekly vs monthly results |
| Pay to Pump (2025): the promoted stocks are mostly micro caps | The journal abstract gives no firm size; the Taylor & Francis full text is paywalled. A co-author's op-ed (Investing.com) calls them US- and Canada-listed small caps, and the lead author's LinkedIn post says 89% have negative net income. Neither is a primary source | Size claim removed; the body reports only the abstract's returns |
| Bradley et al.: WallStreetBets covers *unprofitable* stocks (original report) | The October 2021 draft on Jame's site does not test profitability. It reports a tilt to young, volatile, low-institutional-ownership, high-short-interest stocks, with coverage rising in firm size | Replaced in the body with the verified traits |
| Pyun (2024): uses NYSE/Nasdaq stocks with data from Quiver Quantitative; weekly rebalancing beats monthly; any size split | Read the SSRN abstract and the ScienceDirect record; neither states these. The SSRN PDF download timed out | Removed; the body keeps the abstract's findings and rates Wikipedia evidence weak |
| Ungeheuer (2017): uses *hourly* Wikipedia page views | The dissertation abstract mentions Wikipedia and Google attention but not hourly data. The Mannheim repository page returned a bot-check, and no PDF was reachable | "Hourly" removed; the verified winner/loser attention-spike finding stays |
| Sidhu, Fan & Pishgar (2026): FinBERT earnings-call IC decays from 0.119 at 1 day to 0.032 at 21 days (S&P 500) | Seen in search-tool extraction of the arXiv HTML, but two direct fetches of that page were rate-limited, so I could not open it myself. The arXiv abstract page (opened) confirms the paper, the sample and the FinBERT-subsumes-LM result | Not used; only the abstract-level result is cited, flagged as a preprint |
| "Downstream work finds FinBERT tone subsumes LM tone in horse races (e.g., post-earnings-call studies)" (original report, no citation given) | Searched for a primary source. The only one found is the Sidhu, Fan & Pishgar preprint above | Replaced by that preprint, labelled as not peer-reviewed |
