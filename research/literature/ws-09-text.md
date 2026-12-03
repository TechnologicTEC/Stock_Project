# Text Signals from Filings and Earnings Calls — Corrected Literature Review

Dec 3, 2026 · @delta

## Correction notice

This is the research report after two citation checks on 3 December 2026. The second pass took every item still marked unverified back to a primary page (journal, SSRN, NBER, arXiv, or the author's own page). Items that still could not be confirmed are now in the last section, "Unverified: do not rely on without checking". Nothing in the main conclusions changes, but one more LLM paper turned out to be withdrawn, one venue and one attribution were wrong, and one statistic has no source. Every reference was looked up by web search and page fetch. No reference-lookup tool was available.

Tags used below: **\[V\]** title, authors and year match a record I opened; **\[P\]** partly checked (the paper exists, but part of the claim is listed in the Unverified section); **\[W\]** withdrawn by its authors; **\[C\]** corrected in this version.

What changed:

1. **\[W\]\[C\] Kim, Muhn & Nikolaev, "Bloated Disclosures"** was withdrawn by its authors on 9 October 2025 (arXiv 2306.10224 v5), after a co-author tried to replicate key results. The original report treated it as a live working paper.
2. **\[C\] Kim, Muhn & Nikolaev, "Financial Statement Analysis with LLMs"**: the 20 February 2025 withdrawal is described by the authors as temporary, pending a review of the findings.
3. **\[C\] Lee (2012)** is in *Contemporary Accounting Research* 29(4): 1137–1170, not *The Accounting Review*.
4. **\[C\] Removed**: the "over 25% of calls mention COVID-19, the pandemic or supply chains" figure. Its cited source, arXiv 2412.07031, is Ludwig, Mullainathan & Rambachan's econometric-framework paper and does not contain it.
5. **\[C\] Sarkar & Vafa**: the 6.8% COVID-19 figure and the 70% firm re-identification figure both come from the paper itself, not from a poster or course page. Both are now verified.
6. **\[C\] Lopez-Lira & Tang** is *JFE* 184, article 104335 (2026).
7. **\[C\]** The complexity paper the report listed with an unknown venue is Davis, Lawson & Nicholls, *Review of Quantitative Finance and Accounting* (2026). "Diaz (2025)" is Diaz, Njoroge & Shane, and its finding is restated below.
8. **\[C\] Chen, Nagar & Schoenfeld (2018)** is *Review of Accounting Studies* 23(4): 1315–1354, and its finding is restated below.
9. **\[C\]** The lookahead-propensity paper (arXiv 2512.23847) is by Gao, Jiang & Yan. DatedGPT is by Yan, Tang, Gao, Jiang & Lu.
10. Quotes not found in the abstracts I could open are listed in the Unverified section: Chen, Kelly & Xiu ("not driven by look-ahead bias", "dissipates quickly for large stocks") and Jegadeesh & Wu ("corrected fairly quickly").
11. **Added**: another informal Lazy Prices replication on the S&P 500 using historical index membership, which found no return predictability. Also added: Glasserman & Lin's finding that the distraction effect is strongest for larger firms, which matters for an S&P 500 model.

Second pass: more than 20 items moved from unverified or partial to verified. Four corrections came out of it: the 8-K drift items, the Mayew & Venkatachalam sample, the LM filing-return result (it holds only with tf-idf weights), and the Druz, Wagner & Zeckhauser working paper, which turns out to be an S&P 500-only sample. Twelve claims or references remain unverified. No conclusion rests on them: each one was narrowed or replaced with a verified source. The full reference list, with the record used for each entry, is near the end.

## Bottom line

Only a few text signals predict US stock returns at a monthly horizon, and the best of them is weak in large caps. The strongest is the year-over-year change in 10-K/10-Q wording ("Lazy Prices"), especially in Risk Factors. Its alpha sits mostly in the short leg, so a long-only S&P 500/400 book can use it mainly to avoid or underweight big changers.

- **Filing similarity** (Cohen, Malloy & Nguyen, *JF* 2020) \[V\]: value-weighted long-short alpha up to 58 bps/month (t = 3.59) over 1995–2014, and up to 188 bps/month (t = 2.76) for Risk Factors changes. The long side's alpha "quickly reverts to zero". After publication, two informal S&P 500 tests find little or nothing, and one of them uses historical index membership. A broad-universe replication said to confirm the effect could not be opened.
- **Loughran-McDonald tone, readability and 8-K items** mainly explain returns around the filing, not the next month. The LM negative-word trading strategy earned 0.173%/month (t = 0.87) over July 1997–June 2007 \[V\].
- **Earnings-call text** is the best text family after 2010. Tone changes earned about 0.3%/month risk-adjusted over 2003–2016, with returns falling as market cap rises (Druz et al., *FAJ* 2020) \[V\]. A text-based earnings surprise produced 8.01% one-year drift over 2010–2019, against 4.63% for classic PEAD (PEAD.txt, *JFQA* 2023) \[V\]. Both need paid transcripts.
- **LLM signals** are mostly daily-horizon news signals that are strongest in small stocks. **Two prominent Kim, Muhn & Nikolaev LLM papers are now withdrawn** \[W\].
- **Look-ahead leakage** is documented in published work. Prompting a model to ignore the future and masking firm names do not reliably fix it. Point-in-time models (ChronoBERT/ChronoGPT, *JFE* 2026) \[V\] and post-cutoff test windows do.

## 1. Year-over-year 10-K and 10-Q text changes ("Lazy Prices")

The peer-reviewed evidence is strong in sample and the post-publication evidence is mixed. **Cohen, Malloy & Nguyen, "Lazy Prices," *Journal of Finance* 75(3): 1371–1415 (2020); NBER WP 25084; SSRN 1658471** \[V\]. The figures below were checked against NBER WP 25084.

- **Sample** \[V\]: every 10-K and 10-Q on EDGAR, 1995–2014, with no size screen.
- **Signal** \[V\]: four similarity measures (cosine, Jaccard, minimum edit distance, "simple") against the same filing type a year earlier. Stocks enter the portfolio the month after the filing is released and are held for 3 months.
- **Effect** \[V\]: equal-weighted long-short 18–45 bps/month. Value-weighted up to 58 bps/month (t = 3.59). Risk Factors changes up to 188 bps/month (t = 2.76), which the authors call "suggestive but not definitive". Changes about litigation underperform non-changers by over 71 bps/month (t = 3.29). 86% of changes are negative in sentiment.
- **Also checked** \[V\]: in Fama-MacBeth tests, a one-standard-deviation fall in similarity means returns 36 bps/month lower. MD&A changes earn 11–22 bps/month in the text; Table VII shows 12–20 bps equal-weighted and 22–33 bps value-weighted. The headlines are "up to 7% per year" value-weighted and over 22% per year for Risk Factors.
- **Size and long-only** \[V\]: the average changer is larger than the average non-changer ($3.5B vs. $2.5B market cap). Any positive alpha on the long side "quickly reverts to zero". The paper has no S&P 500 vs. S&P 400 split.

**Predecessors.**

- Brown & Tucker, *Journal of Accounting Research* 49(2): 309–346 (2011) \[V\]: price reactions to MD&A modifications weakened over time.
- Feldman, Govindaraj, Livnat & Segal, *Review of Accounting Studies* 15(4): 915–953 (2010) \[V\]: MD&A tone change adds to drift from 2 days after the filing until the next quarter's earnings announcement. The effect is larger when the firm's information environment is weaker.

**Out of sample and after publication.** No peer-reviewed post-publication replication was found. The tests below are informal and unreviewed.

- **Shardul-Pandit, GitHub (2026)** \[V as a record\]: 9,553 10-Ks from 495 *current* S&P 500 firms, monthly returns March 2006–September 2026.
  - Full-document cosine similarity: −10 bps/month (t = −1.19); six-factor alpha −6 bps (t = −0.81).
  - Item 1A cosine similarity: +21 bps/month (t = 2.08); six-factor alpha +15 bps (t = 1.74, p = 0.08). The author says this misses his pre-registered p < 0.025 bar.
  - The Item 1A spread is 31 bps after 2015 (t = 2.11) and 7 bps before (t = 0.59).
  - Embedding similarity of Item 1A: −1 bps (t = −0.07), with a 0.73 correlation to cosine.
  - Using current constituents builds in survivorship bias.
- **Kovalchuk (2026),** an OSF replication package: moved to the Unverified section. The OSF pages would not load, so its broad-universe result is not used for any conclusion here.
- **Added — Giana0412/quant\_auto, GitHub pull request #18 (November 2026)** \[V: page opened; merged 27 November 2026\]: S&P 500 with historical index membership, 2014–2026. Long-short |t| ≤ 2.0, information coefficient ≤ 0.008, Holm-adjusted p = 1.00 for all 31 variants, best deflated Sharpe ratio 0.36. Unreviewed.
- Factor-zoo replications \[P\]: the Chen & Zimmermann October 2025 release notes mention no text-based predictor, and none of the 13 themes in Jensen, Kelly & Pedersen (Journal of Finance 78(5), 2023) is text-based. Neither full signal list was opened, so this item is also in the Unverified section.

**Data (point in time).** EDGAR filings and quarterly indexes are free. Notre Dame SRAF's parsed 10-X files and the LM dictionary are free (check the licence for commercial use). Item 1A and Item 7 need your own parser. EDGAR log files are public.

## 2. Loughran-McDonald tone and uncertainty

Tone levels show up in filing-window returns but not in monthly alpha. Frankel, Jennings & Lee (Management Science 68(7): 5514–5532, 2022) \[V\] find that the LM dictionary explains 10-K filing returns only within LM's original sample period, while machine-learning sentiment measures keep working.

**Loughran & McDonald, "When Is a Liability Not a Liability?", *Journal of Finance* 66(1): 35–65 (2011); SSRN 1331573** \[V\].

- Six finance-specific word lists: negative, positive, uncertainty, litigious, strong modal, weak modal.
- Internet Appendix trading strategy, July 1997–June 2007 \[V\]:
  - Fin-Neg alpha 0.173%/month (t = 0.87).
  - With tf-idf weights, 0.099% (t = 0.48).
  - In the authors' words, "The results for the trading strategy are not significant."
- Also checked \[V\]: the sample is 50,115 firm-year 10-Ks from 8,341 firms, 1994–2008, with a $3 price filter. 73.8% of Harvard negative words are not negative in financial text. In the Internet Appendix, the normalized-difference Fin-Neg coefficient on filing-period returns is −0.078 (t = −2.16). \[C\] Every word list except litigious is significant for filing-period returns only with tf-idf weights. With proportional weights, only Fin-Neg, uncertainty, strong modal and weak modal are.

**Jegadeesh & Wu, "Word Power," *Journal of Financial Economics* 110(3): 712–729 (2013)** \[V\].

- Words are weighted by the market's reaction rather than by a fixed list. The tone measure relates significantly to 10-K market reactions for both negative and positive words.
- Term weighting matters at least as much as the word list.
- The authors' own conference slides say the market is slow to react to 10-K tone \[V\]. How long the underreaction lasts could not be confirmed, so that claim is in the Unverified section.

**Tone changes vs. levels.** Lazy Prices finds its effect concentrated in filings whose changes are about litigation (over 71 bps/month, t = 3.29) \[V\]. Appendix Table A-2 gives Jaccard long-short alphas of 72 bps/month (t = 3.51) in the High Uncertainty subsample and 54 bps (t = 2.41) in Low Sentiment \[V\]. The practical reading is unchanged: use LM uncertainty and litigious counts as *interactions* with document change.

**Context.**

- Tetlock, *Journal of Finance* 62(3): 1139–1168 (2007) \[V\].
- Tetlock, Saar-Tsechansky & Macskassy, *Journal of Finance* 63(3): 1437–1467 (2008) \[V\]: negative words in firm-specific news forecast low earnings, and prices briefly underreact.
- Loughran & McDonald, "Textual Analysis in Accounting and Finance: A Survey," *Journal of Accounting Research* 54(4): 1187–1230 (2016) \[V\].

**Data.** The LM Master Dictionary (free, from SRAF), EDGAR filings, and EDGAR index dates or acceptance timestamps (free).

## 3. Risk-factor (Item 1A) sections

Risk-factor text tracks risk well, and *changes* to it are the only part tied to returns.

- **Campbell, Chen, Dhaliwal, Lu & Steele, *Review of Accounting Studies* 19(1): 396–455 (2014)** \[V\]. The disclosures "meaningfully reflect the risks" firms face, and show up in systematic risk, idiosyncratic risk, information asymmetry and firm value. This is not a long-short alpha study.
- **Kravet & Muslu, *Review of Accounting Studies* 18(4): 1088–1122 (2013)** \[V\]. Covers 10-Ks filed 1994–2007. Risk disclosures raise investors' risk perceptions (volatility, volume, forecast dispersion). The effect is less pronounced for firm-level disclosures that differ from other companies'.
- **Lyle, Riedl & Siano, *The Accounting Review* (2023), pp. 327–352, DOI 10.2308/TAR-2021-0174** \[V; volume not confirmed\]. They measure changes as year-over-year additions and removals of individual risk factors and relate them to the variance risk premium from options, not to equity returns.
- **Hanley & Hoberg, *Review of Financial Studies* 23(7): 2821–2864 (2010)** \[V\]. IPO prospectus content analysis, a methodological ancestor.
- **Returns** come only from the Lazy Prices Item 1A change signal: up to 188 bps/month in the original \[V\], and +21 bps raw and +15 bps six-factor in the S&P 500 replication \[V as a record\].

**Data.** Free EDGAR 10-K/10-Q text plus an Item 1A parser. 10-Q Item 1A reports only material changes, so compare same-quarter 10-Qs a year apart.

## 4. Readability and complexity

Complexity is useful as a modifier of drift after a filing, not as a standalone score.

- **Li, *Journal of Accounting and Economics* 45(2–3): 221–247 (2008)** \[V\]. Firms with lower earnings write harder-to-read reports (higher Fog, longer). Easier-to-read reports go with more persistent positive earnings. The tests are about earnings, not returns.
- **Loughran & McDonald, *Journal of Finance* 69(4): 1643–1671 (2014)** \[V\]. Fog is poorly specified for financial text. 10-K file size is a simple proxy that outperforms Fog. In the authors' own summary, larger file sizes go with higher post-filing return volatility, larger absolute SUE and higher analyst dispersion \[V\].
- **You & Zhang, *Review of Accounting Studies* 14(4): 559–586 (2009)** \[V\]. Prices drift for 12 months after the 10-K in the direction of the filing reaction, and the underreaction is stronger for more complex (longer) 10-Ks. The sample size could not be confirmed from a primary page and is in the Unverified section.
- **\[C\] Lee, "The Effect of Quarterly Report Readability on Information Efficiency of Stock Prices," *Contemporary Accounting Research* 29(4): 1137–1170 (2012)** \[V\]. Covers 10-Qs, 2001–2007. Less earnings information enters prices in the 3-day filing window, and more in the post-filing drift, for unexpectedly longer and more complex 10-Qs.
- **Bonsall, Leone, Miller & Rennekamp, *Journal of Accounting and Economics* 63(2–3): 329–357 (2017)** \[V\]. The Bog index. They warn that much of the change in 10-K file size over time comes from non-text content (HTML, XML, PDFs).
- **Loughran & McDonald, "Measuring Firm Complexity," *JFQA* 59(6): 2487–2514 (2024)** \[V\]. A text-based complexity measure. SRAF posts it free for academic use for 10-Ks filed 1996–2021, with a commercial licence on request.
- **\[C\] Diaz, Njoroge & Shane, *Accounting and Finance* 65(2): 1159–1187 (2025)** \[V\]. Analyst underreaction is 52% greater for top- vs. bottom-tercile complexity 10-Ks. For low-complexity filings, analyst underreaction offsets a market *over*reaction. For high-complexity filings it overwhelms it, so prices underreact.
- **\[C\] Davis, Lawson & Nicholls, "Does Annual Report Complexity Really Impair a Firm's Information Environment?", *Review of Quantitative Finance and Accounting* (2026), DOI 10.1007/s11156-026-01529-2** \[V\]. Firms with complex 10-Ks have *lower* information asymmetry at later earnings announcements.

**Disagreement.** Complexity can mean obfuscation (Li; You & Zhang) or more information (Loughran & McDonald; Davis et al.). Detrend length by year and industry, and strip exhibits and graphics first.

**Data.** EDGAR file sizes and word counts (free); the SRAF complexity file (free for academic use).

## 5. 8-K event types

The evidence rests on one old study. **Lerman & Livnat, "The New Form 8-K Disclosures," *Review of Accounting Studies* 15(4): 752–778 (2010); SSRN 1126816** \[V\].

- The study covers the 8-K regime that took effect on 23 August 2004 \[V\].
- Newly required items make up over half of all filings, and most firms meet the four-business-day deadline \[V\].
- All items, old and new, come with abnormal volume and volatility around both the event and the filing dates. Some items have significant return drifts after the filing \[V\].
- Good news reported in 8-Ks moves prices more on the event date than bad news does \[V\].
- The 10-K/10-Q filings did not lose information content under the new rules \[V\].
- **\[C\] Item-level detail**, from the 2008 SSRN working-paper version \[V\]:
  - 346,646 8-Ks over 1994–2007; the item-level analysis uses about 127,273 filings from 2005–2006.
  - Drift is measured from the day after filing to 30, 60 and 90 calendar days.
  - Negative drift at all three horizons: Bankruptcy or Receivership (1.03, the largest), Creation of a Direct Obligation (2.03), Increase/Acceleration of a Direct Obligation (2.04), Material Impairments (2.06), Changes in Control (5.01), Departure/Election of Directors or Officers (5.02), and Other Events (8.01). Exit or Disposal Costs (2.05) is negative at 30 and 60 days.
  - Positive drift at all three horizons: Results of Operations (2.02) and Regulation FD Disclosure (7.01). Material Modifications to Rights of Security Holders (3.03) is significant only at 60 days, at the 10% level. The original report had this item wrong.
  - The published version's tables were not opened.
- **He & Plumlee, "Measuring Disclosure Using 8-K Filings," *Review of Accounting Studies* 25(3): 903–962 (2020)** \[V\]. 8-K-based disclosure measures for 260,880 firm-quarters, 2005–2016. The paper has no return tests.
- "Zhao (8-K)" is in the Unverified section.

**Data.** 8-K item codes are in the EDGAR filing header and the free submissions files. Key the signal to the acceptance timestamp, because the event date can be up to four business days earlier.

## 6. Earnings-call tone and Q&A

Call text has the best post-2010 evidence of any text family, but it needs paid transcripts and the effect weakens as firm size grows.

- **Druz, Petzev, Wagner & Zeckhauser, "When Managers Change Their Tone, Analysts and Investors Change Their Tune," *Financial Analysts Journal* 76(2): 47–69 (2020); SSRN 2559157** \[V\]. All details below were checked in the paper.
  - About 100,000 calls, 2003–2016. Transcripts from StreetEvents, plus I/B/E/S, Compustat, CRSP, and 8-K press releases from EDGAR.
  - The strategy earned "around 0.3% per month" risk-adjusted. Carhart alphas were 0.31% for presentations and 0.26% for answers, before trading costs.
  - Footnote 27: returns to negativity changes "decreased with" market capitalization, institutional ownership and analyst coverage.
  - The authors call the result "mostly relevant for portfolios that are able to underweight" stocks with bleak tone changes.
- **Druz, Wagner & Zeckhauser, NBER WP 20991 (February 2015)** \[V\], "Tips and Tells from Managers: How Analysts and the Market Read Between the Lines of Conference Calls". \[C\] The sample is S&P 500 firms' calls, 2004–2012, with about 450 firms in most regressions. Post-call price drift follows managerial tone surprises. Of the call-text studies here, this is the only one run on an S&P 500-only sample.
- **Meursault, Liang, Routledge & Scanlon, "PEAD.txt," *JFQA* 58(6): 2299–2326 (2023)** \[V\]. The abstract says PEAD.txt is "considerable even in recent years when the classic PEAD is close to 0". The Philadelphia Fed WP 21-07 version gives these figures:
  - drift sample 2010–2019;
  - 8.01% cumulative abnormal return at 252 trading days, vs. 4.63% for classic PEAD;
  - a 63-day quintile spread earning a daily FF5 + momentum alpha of 3.9 bps, vs. 2.6 bps for SUE and 4.2 bps for an equal mix;
  - no size split.
- **Martineau, "Rest in Peace Post-Earnings Announcement Drift," *Critical Finance Review* 11(3–4): 613–646 (2022)** \[V\]: "For large stocks, PEAD have been non-existent since 2006."
- **Price, Doran, Peterson & Bliss, *Journal of Banking & Finance* 36(4): 992–1011 (2012)** \[V\]. Call tone predicts abnormal returns and volume, and dominates earnings surprises over the 60 trading days after the call. Q&A tone adds explanatory power for post-earnings drift, mainly in non-dividend payers. A context-specific dictionary beats Harvard IV-4. The sample years could not be confirmed and are in the Unverified section.
- **Matsumoto, Pronk & Roelofsen, *The Accounting Review* 86(4): 1383–1414 (2011)** \[V\]. More than 10,000 transcripts. Both call segments add information beyond the press release. The discussion segment is more informative, especially when performance is poor.
- **Mayew & Venkatachalam, "The Power of Voice," *Journal of Finance* 67(1): 1–43 (2012)** \[V; pages corrected from 1–44\]. Uses vocal-emotion software on call audio, and negative affect predicts lower future returns. \[C\] A working-paper version gives the sample as 615 calls held January–March 2007 \[V\]. Negative affect implies a hedge return of about 9.0% over 180 trading days, and the authors say markets are slow to price it. A Duke press summary's figure of 1,647 calls does not match; the published version's count was not opened. **Added:** Lacerda (Stockholm University, PERILUS 2012) argues the voice software used cannot measure emotion \[V as a record; unreviewed\].
- **Larcker & Zakolyukina, *Journal of Accounting Research* 50(2): 495–540 (2012)** \[V\]. A portfolio of the firms with the highest CFO deception scores earns an annualized alpha of −4% to −11%. Calls run from September 2003 to May 2007, and the CEO-based models produce no significant alpha \[V\].
- **\[C\] Chen, Nagar & Schoenfeld, "Manager-Analyst Conversations in Earnings Conference Calls," *Review of Accounting Studies* 23(4): 1315–1354 (2018)** \[V\]. Analysts, not managers, are the participants whose comments move intraday prices during the discussion.
- **Borochin, Cicon, DeLisle & Price, *Journal of Financial Markets* 40: 75–91 (2018)** \[V\]. Covers calls from 2002–2012. Option-implied value uncertainty is more sensitive to analyst tone than to manager tone, and gaps between the two raise uncertainty.
- **Hollander, Pronk & Roelofsen (2010), "Does Silence Speak?", *Journal of Accounting Research* 48(3): 531–563** \[V\]: managers regularly leave questions unanswered, and investors read silence as bad news. Gow, Larcker & Zakolyukina, Journal of Accounting Research 59(4): 1349–1384 (2021) \[V\]: about 11% of analyst questions get non-answers; no return tests. Bochkay, Hales & Chava, The Accounting Review 95(2) (2020) \[V\]: extreme language in 60,940 calls (2006–2015) moves volume and prices at the call, with no significant drift or reversal over the next 60 trading days. Frankel, Jennings & Lee (2022) \[V\]: machine-learning sentiment beats the LM dictionary at call dates.

**Data.** Transcripts with timestamps from StreetEvents/Refinitiv, S&P Capital IQ or FactSet (paid). Free IR pages are incomplete historically. Treat a signal as available the next trading day, and watch for transcripts corrected after the event.

## 7. LLM-based signals

The usable LLM evidence is about daily news returns in small stocks, and two of the most-cited filing-analysis papers are withdrawn.

- **\[C\] Lopez-Lira & Tang, "Can ChatGPT Forecast Stock Price Movements?", *Journal of Financial Economics* 184: 104335 (2026); arXiv 2304.07619** \[V\].
  - Using headlines published after the knowledge cutoff, GPT-4 gets about 90% portfolio-day hit rates on the initial reaction.
  - Scores predict the following drift, especially for small stocks and negative news.
  - Ability rises with model size, and strategy returns decline as LLM adoption rises.
  - Checked in arXiv v6 (October 2025, the post-referee version) \[V\]: 4,123 stocks over October 2021–May 2024, after a September 2021 training cutoff; 34 bps/day before costs on overnight news; hit rates of 93.3% overnight and 88.8% intraday.
- **Chen, Kelly & Xiu, "Expected Returns and Large Language Models," SSRN 4416687 (WP, revised August 2024)** \[V\].
  - LLM news embeddings in 16 markets and 13 languages beat past-return signals and simpler NLP.
  - The quotes "not driven by look-ahead bias" and "dissipates quickly for large stocks" are not in the SSRN abstract and are now in the Unverified section. The point that LLM news predictability is concentrated in small stocks rests on Lopez-Lira & Tang instead \[V\].
  - Discussant slides suggesting lower returns for large firms are a secondary source and are not relied on.
- **\[W\] Kim, Muhn & Nikolaev, "Financial Statement Analysis with Large Language Models," arXiv 2407.17866** \[V\]. Withdrawn on 20 February 2025, "temporarily" in the authors' words, while they review the findings, after a co-author found inconsistencies in the data and analyses. Do not rely on it.
- **\[W\]\[C\] Kim, Muhn & Nikolaev, "Bloated Disclosures: Can ChatGPT Help Investors Process Information?", arXiv 2306.10224** \[V\]. Withdrawn on 9 October 2025 (v5) after a co-author tried to replicate key results independently. Earlier versions reported GPT summaries more than 70% shorter that explained market reactions better. Do not rely on it. SSRN 4425527 is the same paper \[V\]. Its SSRN page (last revised February 2024) shows no withdrawal notice, so check arXiv.
- **Huang, Wang & Yang, "FinBERT," *Contemporary Accounting Research* 40(2): 806–841 (2023)** \[V\]. On analyst-report sentences, FinBERT beats the LM dictionary and naive Bayes, SVM, random forest, CNN and LSTM classifiers. The abstract adds that other approaches underestimate the informativeness of earnings calls by at least 18% \[V\].
- **Bybee, Kelly, Manela & Xiu, "Business News and Business Cycles," *Journal of Finance* 79(5): 3105–3147 (2024)** \[V\]. Macro topic model, not a firm-level signal.
- **Added — Brini, "Point-in-Time Encoders for Earnings Calls," arXiv 2611.14325 (2026)** \[V\]. Yearly point-in-time encoders retrieve call answers better than general retrievers, but show no gain for return forecasts.
- Jha, Qian, Weber & Yang, "ChatGPT and Corporate Policies," arXiv 2409.17933 \[V\]: a ChatGPT capex score from call transcripts predicts investment, with positive returns at disclosure and negative long-run abnormal returns. "Cong et al." is in the Unverified section.

**Embedding similarity of filings.** The evidence is mixed and unreviewed. The S&P 500 replication finds no spread for Item 1A embedding similarity (−1 bps, t = −0.07). Kovalchuk finds that substantive edits predict lower returns and earnings.

## 8. Look-ahead leakage in LLM backtests

A model pretrained on text from after the test date can recall what happened, so the backtest measures memory rather than skill.

- **\[C\] Sarkar & Vafa, "Lookahead Bias in Pretrained Language Models"** \[V\]. NBER conference version June 2024; ICML 2025 workshop; SSRN 4754678 \[V\].
  - Llama 2-70B shows lookahead bias in predicting risk factors from earnings calls.
  - Asked about 2019 calls, 6.8% of outputs include "COVID-19" (8.0% including "pandemic" or "disease outbreak").
  - The firm name can be reconstructed with 70% accuracy from a call segment with the name masked, and 61% with name and products masked.
  - Prompting alone does not fix it.
- **\[C\] Removed:** the "over 25%" COVID/pandemic/supply-chain figure. Its cited source, arXiv 2412.07031, is Ludwig, Mullainathan & Rambachan, "Large Language Models: An Applied Econometric Framework" \[V\], which does not contain it. That paper argues prediction results are valid only with "no training leakage" between the model's training data and the sample.
- **Glasserman & Lin, arXiv 2309.17322 (2023)** \[V\]; ***Journal of Financial Data Science* 6(1): 25–42 (2024)**, DOI 10.3905/jfds.2023.1.143 \[journal version in the Unverified section; the publisher page would not open\].
  - In sample, anonymized headlines outperformed the originals: the distraction effect outweighed look-ahead bias.
  - **Added:** the distraction effect was strongest for larger companies, which the model knows more about. That is directly relevant to an S&P 500 universe.
  - Out of sample, look-ahead bias is not a concern but distraction still is.
- **Lopez-Lira, Tang & Zhu, "The Memorization Problem," arXiv 2504.14765 (v2, December 2025)** \[V\]. The quotes check out: "Instructions to respect historical boundaries fail to prevent recall-level accuracy"; "masking fails as LLMs reconstruct entities and dates from minimal context"; "Memorization extends to embeddings." Tang's website lists it as revise-and-resubmit at *Management Science* \[V\].
- **Levy, "Caution Ahead: Numerical Reasoning and Look-Ahead Bias in AI Models"** \[V as a Chicago Booth WP, December 2024\]. Commercial LLMs show poor numerical reasoning and significant look-ahead bias. Published in *Journal of Accounting Research* 64(3): 1139–1188 (2026) \[V, EconPapers\]. \[C\] The earlier claim that it ranks time-indexed LLMs as the strongest fix is not on the paper's Booth page and has been dropped. The case for point-in-time models rests on Sarkar & Vafa and He, Lv, Manela & Wu.
- **He, Lv, Manela & Wu, "Chronologically Consistent Large Language Models," *Journal of Financial Economics* 185: 104374 (November 2026); arXiv 2502.21206** \[V\]. ChronoBERT and ChronoGPT, with knowledge cutoffs from 1999 to 2024. Their real-time outputs reach Sharpe ratios comparable to state-of-the-art models, so lookahead bias in news-return prediction is modest. Replication code and data are on Mendeley Data \[V\].
- **Follow-ups (preprints)**, all \[V\]:
  - He, Lv, Manela & Wu, instruction-tuned chronologically consistent models, arXiv 2510.11677.
  - **\[C\]** Yan, Tang, Gao, Jiang & Lu, "DatedGPT": twelve 1.3B-parameter models with annual cutoffs 2013–2024, arXiv 2603.11838.
  - Kelly, Malamud, Schwab & Xu, "Scaling Point-in-Time Language Models," arXiv 2607.11889.
  - **\[C\]** Gao, Jiang & Yan, "Detecting Lookahead Bias in LLM Forecasts" (the Lookahead Propensity test), arXiv 2512.23847.

**Mitigations, strongest first.**

1. Use point-in-time models with cutoffs before each test date, and re-score history with the model vintage of the time.
2. Count only results after the model's cutoff, with a pre-registered holdout.
3. Anonymize firm names, tickers, dates and products. This is necessary but not enough: re-identification reaches 61–70%.
4. Prefer frozen open-weight models with documented cutoffs over APIs that change.
5. Test for memorization by asking the model to recall realized returns or EPS. If it can, that period is contaminated.

## Disagreements, post-2010 behaviour and recommendations

**Where studies disagree.**

- **Does the filing-change effect come at the announcement or later?** Brown & Tucker find weakening price reactions to MD&A changes. Cohen et al. find the announcement effect near zero and the delayed effect large. Both can hold.
- **Does Lazy Prices work in large caps?** Value-weighted results in the original are larger than equal-weighted. But two informal S&P 500 tests after 2006 find nothing for the full document, and one of them avoids survivorship bias. A broad-universe test said to confirm the effect could not be opened, so it is an open question whether the decay is specific to large caps.
- **Dictionary vs. ML tone:** better classifiers (word power, FinBERT, LLMs) fit filing-window returns better. None has shown monthly large-cap alpha from filing *tone*. Frankel, Jennings & Lee find that the LM dictionary stopped explaining 10-K filing returns after LM's sample period.
- **Readability:** obfuscation (Li; You & Zhang; Lee) vs. informative length (Loughran & McDonald; Davis et al.).
- **Anonymization:** it helps in sample by removing distraction, most of all for large firms (Glasserman & Lin). But models re-identify masked firms 61–70% of the time (Sarkar & Vafa) and reconstruct entities from minimal context (Lopez-Lira, Tang & Zhu).
- **Vocal cues:** Mayew & Venkatachalam's results depend on voice-analysis software that Lacerda argues is invalid.

**Since 2010.**

- Lazy Prices: the original sample ends in 2014, and there is no peer-reviewed evidence after that. The informal evidence says the full-document signal has faded in the S&P 500, with Item 1A weak at best.
- Tone levels: not significant monthly even in 1997–2007.
- Call text: PEAD.txt (2010–2019) and Druz et al. (through 2016) show drift while numeric PEAD had vanished for large stocks after 2006 (Martineau).
- LLM news: strategy returns decline as LLM adoption rises (Lopez-Lira & Tang).

**Recommendations for a long-only, monthly, S&P 500/400 model.** These are unchanged, except that nothing should rest on the withdrawn Kim, Muhn & Nikolaev papers.

1. Build the Item 1A year-over-year change score first, with MD&A second. Use it as an underweight or exclusion screen for the biggest changers. Validate on 2015 onward, with historical index membership.
2. Weight the change score up when the changed text is high in LM uncertainty, litigious or negative words.
3. If you can license transcripts, add a manager-tone-change feature and/or a PEAD.txt-style text surprise, mainly to underweight bleak changes. Expect a weaker effect in the S&P 500 than in the S&P 400, though post-call tone drift has been documented in an S&P 500-only sample (2004–2012).
4. Treat tone levels, readability and 8-K items as filters or modifiers. Exclude or underweight stocks for 1–3 months after 8-K items with negative drift in Lerman & Livnat (1.03, 2.03, 2.04, 2.06, 5.01, 5.02), but re-test those items on post-2006 data first.
5. For any LLM part, use date-stamped open-weight models, anonymize inputs, and report pre- and post-cutoff results separately. Because the distraction effect is largest for big firms, test anonymized and raw inputs side by side in the S&P 500.
6. Point-in-time hygiene: key signals to EDGAR acceptance timestamps; use original filings, not 10-K/A; use historical index membership; keep versioned parses.

**Caveats.**

- No study reports separate S&P 500 vs. S&P 400 results for any text signal. The size verdicts are inferred.
- The Lazy Prices replications are unreviewed, and the 8-K item-level drifts come from the 2008 working-paper version.
- Chen–Zimmermann and JKP coverage of text signals is only partly checked.
- Many 2025–2026 LLM items are preprints.

## Ranked summary table

The ranking is unchanged. Row 3 drops further now that the main filing-analysis LLM papers are withdrawn.

| Rank | Signal | Strength of evidence | Works in large caps? | Works in mid caps? | Data needed (free/paid) |
| --- | --- | --- | --- | --- | --- |
| 1 | YoY 10-K/10-Q similarity, esp. Item 1A (Lazy Prices) | Mixed: strong in sample 1995–2014; weak and disputed after publication | Weak: full document fails in two informal S&P 500 tests; Item 1A about +15–21 bps/month, marginal; alpha mostly in the short leg | Probably (value-weighted universe results, 1995–2014), not tested separately | EDGAR filings and index (free); SRAF files and LM dictionary (free); own Item parser; historical index membership (paid) |
| 2 | Earnings-call tone change / text-based surprise (Druz et al.; PEAD.txt; Price et al.) | Mixed: several peer-reviewed studies incl. post-2010; few replications | Weaker: returns fall with market cap (Druz et al. 2020), but post-call drift appears in an S&P 500-only sample, 2004–2012 (Druz et al. NBER WP) | Plausible: stronger in smaller, less-covered firms; not tested separately | Timestamped transcripts (paid: StreetEvents, Capital IQ, FactSet); LM dictionary (free) |
| 3 | LLM/embedding signals on filings, calls or news | Weak at a monthly horizon: strong at daily horizon for news; leakage risk; two key filing papers withdrawn | Mostly no at monthly horizon; distraction effect largest in big firms | Unclear; strongest results in small stocks | Text as above; point-in-time models (ChronoBERT/ChronoGPT, open); compute |
| 4 | 10-K complexity/readability as a modifier of drift (You & Zhang; Lee; Diaz et al.) | Weak alone; mixed as an interaction | No standalone evidence | No standalone evidence | EDGAR file size and word counts (free); SRAF complexity file (free for academic use) |
| 5 | 8-K item-type event flags | Weak: one 2005–2006 sample; no later replication found | Unknown | Unknown | EDGAR 8-K headers with item codes and acceptance times (free) |
| 6 | CFO deception scores / vocal affect | Weak: single studies, short leg only, method disputed for voice | Unknown | Unknown | Transcripts (paid); call audio (hard to get) |
| 7 | LM tone level in 10-Ks | None for monthly returns (0.173%/month, t = 0.87) | No | No | LM dictionary and EDGAR (free) |
| 8 | Risk-factor section level or length | None for returns (predicts risk and volatility) | No (use in risk models) | No | EDGAR Item 1A text (free) |

## References with verification status

All 60 sources below match a record I opened, and 2 of them are withdrawn papers. Where a specific claim or detail could not be confirmed, the row says so and points to the Unverified section. "Supported" says whether the record I opened backs the sentence that cites it.

| Reference | Where | Real | Supported | Record |
| --- | --- | --- | --- | --- |
| Cohen, Malloy & Nguyen 2020, JF 75(3) | §1 | verified | supported | [NBER w25084](https://www.nber.org/system/files/working_papers/w25084/w25084.pdf) |
| Brown & Tucker 2011, JAR 49(2) | §1 | verified | supported | [IDEAS](https://ideas.repec.org/a/bla/joares/v49y2011i2p309-346.html) |
| Feldman, Govindaraj, Livnat & Segal 2010, RAST 15(4) | §1 | verified | supported | [IDEAS](https://ideas.repec.org/a/spr/reaccs/v15y2010i4d10.1007_s11142-009-9111-x.html) |
| Shardul-Pandit, Lazy Prices (GitHub) | §1 | verified | supported; unreviewed | [GitHub](https://github.com/Shardul-Pandit/Lazy-Prices) |
| Giana0412/quant\_auto PR #18 | §1 | verified | supported; unreviewed | [GitHub PR](https://github.com/Giana0412/quant_auto/pull/18) |
| Chen & Zimmermann 2022, CFR 11(2) | §1 | verified | partial: coverage in Unverified | [Fed FEDS page](https://www.federalreserve.gov/econres/feds/open-source-cross-sectional-asset-pricing.htm) |
| Jensen, Kelly & Pedersen 2023, JF 78(5) | §1 | verified | partial: coverage in Unverified | [CBS](https://research-api.cbs.dk/ws/portalfiles/portal/95651880/theis_ingerslev_jensen_et_al_is_there_a_replication_crisis_in_finance_publishersversion.pdf) |
| Loughran & McDonald 2011, JF 66(1) | §2 | verified | supported (tf-idf caveat corrected) | [Paper](https://www.uts.edu.au/globalassets/sites/default/files/adg_cons2015_loughran-mcdonald-je-2011.pdf); [Internet Appendix](https://afajof.org/wp-content/uploads/files/supplements/Internet_Appendix_for_When_I.pdf) |
| Jegadeesh & Wu 2013, JFE 110(3) | §2 | verified | partial: drift length in Unverified | [EconPapers](https://econpapers.repec.org/RePEc:eee:jfinec:v:110:y:2013:i:3:p:712-729); [slides](https://www.nomura.com/events/global-quantitative-equity-conference/resources/upload/Word%20Power.pdf) |
| Frankel, Jennings & Lee 2022, MS 68(7) | §2, §6 | verified | supported | [BYU](https://scholarsarchive.byu.edu/facpub/8488) |
| Tetlock 2007, JF 62(3) | §2 | verified | supported | [EconPapers](https://econpapers.repec.org/RePEc:bla:jfinan:v:62:y:2007:i:3:p:1139-1168) |
| Tetlock, Saar-Tsechansky & Macskassy 2008, JF 63(3) | §2 | verified | supported | [EconPapers](https://econpapers.repec.org/RePEc:bla:jfinan:v:63:y:2008:i:3:p:1437-1467) |
| Loughran & McDonald 2016, JAR 54(4) | §2 | verified | supported | [EconPapers](https://econpapers.repec.org/RePEc:bla:joares:v:54:y:2016:i:4:p:1187-1230) |
| Campbell et al. 2014, RAST 19(1) | §3 | verified | supported | [Springer](https://dx.doi.org/10.1007/s11142-013-9258-3) |
| Kravet & Muslu 2013, RAST 18(4) | §3 | verified | supported | [IDEAS](https://ideas.repec.org/a/spr/reaccs/v18y2013i4d10.1007_s11142-013-9228-9.html) |
| Lyle, Riedl & Siano 2023, TAR 98(6): 327–352 | §3 | verified | supported | [BU](https://www.bu.edu/questrom/blog/lyle-matt-edward-riedl-federico-siano-2023-changes-in-risk-factor-disclosures-and-the-variance-risk-premium) |
| Hanley & Hoberg 2010, RFS 23(7) | §3 | verified | supported | [EconPapers](https://econpapers.repec.org/RePEc:oup:rfinst:v:23:y:2010:i:7:p:2821-2864) |
| Li 2008, JAE 45(2–3) | §4 | verified | supported | [EconPapers](https://econpapers.repec.org/RePEc:eee:jaecon:v:45:y:2008:i:2-3:p:221-247) |
| Loughran & McDonald 2014, JF 69(4) | §4 | verified | supported | [EconPapers](https://econpapers.repec.org/RePEc:bla:jfinan:v:69:y:2014:i:4:p:1643-1671); [authors' summary](https://corpgov.law.harvard.edu/2014/06/24/measuring-readability-in-financial-disclosures/) |
| You & Zhang 2009, RAST 14(4) | §4 | verified | supported; sample size in Unverified | [Springer](https://link.springer.com/doi/10.1007/s11142-008-9083-2) |
| Lee 2012, CAR 29(4) (venue corrected) | §4 | verified | supported | [EconPapers](https://econpapers.repec.org/RePEc:wly:coacre:v:29:y:2012:i:4:p:1137-1170) |
| Bonsall et al. 2017, JAE 63(2–3) | §4 | verified | supported | [EconPapers](https://econpapers.repec.org/RePEc:eee:jaecon:v:63:y:2017:i:2:p:329-357) |
| Loughran & McDonald 2024, JFQA 59(6) | §4 | verified | supported | [IDEAS](https://ideas.repec.org/a/cup/jfinqa/v59y2024i6p2487-2514_1.html) |
| Diaz, Njoroge & Shane 2025, A&F 65(2) (authors corrected) | §4 | verified | supported (restated) | [EconPapers](https://econpapers.repec.org/RePEc:bla:acctfi:v:65:y:2025:i:2:p:1159-1187) |
| Davis, Lawson & Nicholls 2026, RQFA (venue added) | §4 | verified | supported | [ResearchGate](https://www.researchgate.net/publication/404862947_Does_annual_report_complexity_really_impair_a_firm's_information_environment) |
| Lerman & Livnat 2010, RAST 15(4) | §5 | verified | supported (item detail corrected, WP version) | [NYU WP](https://archive.nyu.edu/bitstream/2451/27579/2/SSRN-id1126816.pdf) |
| He & Plumlee 2020, RAST 25(3) | §5 | verified | supported | [IDEAS](https://ideas.repec.org/a/spr/reaccs/v25y2020i3d10.1007_s11142-020-09551-y.html) |
| Druz, Petzev, Wagner & Zeckhauser 2020, FAJ 76(2) | §6 | verified | supported | [HKS PDF](https://www.hks.harvard.edu/sites/default/files/HKSEE/HKSEE%20PDFs/DruzPetzevWagnerZeckhauser_Tone_2020.pdf) |
| Druz, Wagner & Zeckhauser, NBER WP 20991 | §6 | verified | supported (sample corrected) | [NBER](https://www.nber.org/papers/w20991.pdf) |
| Meursault et al. 2023, JFQA 58(6) | §6 | verified | supported | [Cambridge](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/peadtxt-postearningsannouncement-drift-using-text/5EB217BB68B5FB054FE38541BAAC4679); [Phila. Fed WP](https://www.philadelphiafed.org/-/media/frbp/assets/working-papers/2021/wp21-07.pdf) |
| Martineau 2022, CFR 11(3–4) | §6 | verified | supported | [EconPapers](https://econpapers.repec.org/article/nowjnlcfr/104.00000122.htm) |
| Price, Doran, Peterson & Bliss 2012, JBF 36(4) | §6 | verified | supported; sample years in Unverified | [EconPapers](https://econpapers.repec.org/RePEc:eee:jbfina:v:36:y:2012:i:4:p:992-1011) |
| Matsumoto, Pronk & Roelofsen 2011, TAR 86(4) | §6 | verified | supported | [EUR](https://repub.eur.nl/pub/25721) |
| Mayew & Venkatachalam 2012, JF 67(1): 1–43 | §6 | verified | supported (sample corrected, WP version) | [WP](https://web-docs.stern.nyu.edu/old_web/emplibrary/thepowerofvoice.pdf); [Duke](https://scholars.duke.edu/publication/803848) |
| Lacerda 2012, PERILUS | §6 | verified | supported | [Stockholm Univ.](https://www.ling.su.se/perilus/perilus-2012) |
| Larcker & Zakolyukina 2012, JAR 50(2) | §6 | verified | supported | [Paper](https://uts.edu.au/sites/default/files/ADG_Cons2015_Larcker%20Zakolyukina%20JAR%202012.pdf) |
| Chen, Nagar & Schoenfeld 2018, RAST 23(4) (venue added) | §6 | verified | supported (restated) | [SUFE record](https://academicnewsletter.sufe.edu.cn/info/414210) |
| Borochin et al. 2018, JFM 40 | §6 | verified | supported | [EconPapers](https://econpapers.repec.org/RePEc:eee:finmar:v:40:y:2018:i:c:p:75-91) |
| Hollander, Pronk & Roelofsen 2010, JAR 48(3) | §6 | verified | supported | [EconPapers](https://econpapers.repec.org/RePEc:bla:joares:v:48:y:2010:i:3:p:531-563) |
| Gow, Larcker & Zakolyukina 2021, JAR 59(4) | §6 | verified | supported | [EconPapers](https://econpapers.repec.org/RePEc:bla:joares:v:59:y:2021:i:4:p:1349-1384) |
| Bochkay, Hales & Chava 2020, TAR 95(2) | §6 | verified | supported | [AAA PDF](https://aaahq.org/portals/0/newsroom/2020/hyperbole%20or%20reality%20article.pdf) |
| Lopez-Lira & Tang 2026, JFE 184: 104335 | §7 | verified | supported | [IDEAS](https://ideas.repec.org/a/eee/jfinec/v184y2026ics0304405x26001066.html); [arXiv v6](https://arxiv.org/html/2304.07619v6) |
| Chen, Kelly & Xiu, SSRN 4416687 | §7 | verified | partial: two quotes in Unverified | [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4416687) |
| Kim, Muhn & Nikolaev, arXiv 2407.17866 | §7 | verified, **withdrawn** | supported | [arXiv](https://arxiv.org/abs/2407.17866) |
| Kim, Muhn & Nikolaev, "Bloated Disclosures," arXiv 2306.10224 / SSRN 4425527 | §7 | verified, **withdrawn** | supported | [arXiv](https://arxiv.org/abs/2306.10224); [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4425527) |
| Huang, Wang & Yang 2023, CAR 40(2) | §7 | verified | supported | [HKUST](https://acct.hkust.edu.hk/about-department/news-highlights/congratulations-prof-allen-huang-paper-contemporary-accounting) |
| Bybee, Kelly, Manela & Xiu 2024, JF 79(5) | §7 | verified | supported | [WashU](https://profiles.wustl.edu/en/publications/business-news-and-business-cycles/) |
| Brini 2026, arXiv 2611.14325 | §7 | verified | supported | [arXiv](https://arxiv.org/abs/2611.14325) |
| Jha, Qian, Weber & Yang, arXiv 2409.17933 | §7 | verified | supported | [arXiv](https://arxiv.org/abs/2409.17933) |
| Sarkar & Vafa 2024, SSRN 4754678 | §8 | verified | supported | [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4754678); [NBER conf. paper](https://conference.nber.org/conf_papers/f205530/f205530.pdf) |
| Ludwig, Mullainathan & Rambachan, arXiv 2412.07031 | §8 | verified | the "over 25%" claim was not found and is now in Unverified | [arXiv](https://arxiv.org/abs/2412.07031) |
| Glasserman & Lin, arXiv 2309.17322 | §8 | verified | supported; journal version in Unverified | [arXiv](https://arxiv.org/abs/2309.17322) |
| Lopez-Lira, Tang & Zhu, arXiv 2504.14765 | §8 | verified | supported | [arXiv](https://arxiv.org/abs/2504.14765); [Tang's site](https://sites.google.com/site/yuehuatang) |
| Levy 2026, JAR 64(3): 1139–1188 | §8 | verified | supported; one claim dropped (Unverified) | [EconPapers](https://econpapers.repec.org/article/blajoares/); [Chicago Booth](https://www.chicagobooth.edu/research/fama-miller/finance-research/working-papers/2025/caution-ahead) |
| He, Lv, Manela & Wu 2026, JFE 185: 104374 | §8 | verified | supported | [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0304405X26001455) |
| He et al., replication data (Mendeley) | §8 | verified | supported | [Mendeley Data](https://data.mendeley.com/datasets/s6yt64mrwb/2) |
| He et al., arXiv 2510.11677 | §8 | verified | supported | [arXiv](https://arxiv.org/html/2510.11677v1) |
| Yan, Tang, Gao, Jiang & Lu, DatedGPT, arXiv 2603.11838 | §8 | verified | supported | [arXiv](https://arxiv.org/abs/2603.11838) |
| Kelly, Malamud, Schwab & Xu, arXiv 2607.11889 | §8 | verified | supported | [arXiv](https://arxiv.org/abs/2607.11889) |
| Gao, Jiang & Yan, arXiv 2512.23847 | §8 | verified | supported | [arXiv](https://arxiv.org/abs/2512.23847) |

## Unverified: do not rely on without checking

These twelve items could not be confirmed from a primary page in either pass. None of the report's conclusions rests on them.

1. **Kovalchuk (2026), OSF replication package "Semantic similarity of textual edits and the Lazy Prices effect"** (osf.io/v9h56). *Claims:* 443,838 firm-months, 2007–2026, confirming Lazy Prices, with substantive edits predicting lower returns. *Tried:* the OSF overview and wiki pages (both load empty without JavaScript) and the OSF API (blocked by robots.txt). Only a search snippet carried these figures.
2. **Whether Chen & Zimmermann's Open Source Asset Pricing data or the Jensen–Kelly–Pedersen factor set include a text-similarity signal.** *Claim:* neither does. *Tried:* the October 2025 Chen–Zimmermann release notes (no text-based predictor mentioned) and the published JKP paper (13 themes, none text-based). Neither full signal list (SignalDoc.csv; JKP Internet Appendix Table IA.II) was opened.
3. **Jegadeesh & Wu (2013): how long the underreaction to 10-K tone lasts.** *Claim:* it "is corrected fairly quickly", within about two weeks. *Tried:* the UPenn repository copy (would not load), the EconPapers abstract, and the authors' conference slides, which say only that the market is slow to react.
4. **You & Zhang (2009) sample size.** *Claim:* 24,269 10-Ks, 1995–2005. *Tried:* the Springer article page (no sample details shown). The figure appears only in an HKUST summary.
5. **Price, Doran, Peterson & Bliss (2012) sample years.** *Claim:* 2004–2007. *Tried:* the SSRN 1625863 page and the EconPapers abstract; neither gives the years.
6. **Chen, Kelly & Xiu, two quotes.** *Claims:* results "not driven by look-ahead bias", and predictability "dissipates quickly for large stocks". *Tried:* the SSRN 4416687 abstract (revised August 2024), which contains neither. A search for other versions found none.
7. **Glasserman & Lin, journal version.** *Claim:* Journal of Financial Data Science 6(1): 25–42 (2024), DOI 10.3905/jfds.2023.1.143. *Tried:* the DOI link (robots.txt error). The arXiv version is verified; the journal details come only from citing papers.
8. **"Zhao" (8-K event types).** *Claim:* listed in the original request as an 8-K study. *Tried:* no title, year or venue was given, so the paper could not be identified.
9. **"Cong et al." (LLM signals).** *Claim:* listed in the original request. *Tried:* no title or year was given, so the paper could not be identified.
10. **Levy (2026): the claim that time-indexed LLMs are the strongest fix.** *Tried:* the Chicago Booth paper page, which says only that LLMs are poor at numerical reasoning and that commercial models have significant look-ahead bias. Dropped from the text; the point now rests on Sarkar & Vafa and He et al.
11. **Discussant slides on Chen, Kelly & Xiu (Wharton)** suggesting lower returns for large firms. *Tried:* seen only in a search result; it is a secondary source and is not relied on.
12. **"Over 25% of earnings calls mention COVID-19, the pandemic or supply chains."** *Tried:* the cited source, arXiv 2412.07031 (Ludwig, Mullainathan & Rambachan), does not contain it. Removed from the text in the first pass.
