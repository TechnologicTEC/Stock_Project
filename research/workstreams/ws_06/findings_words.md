# WS-06: Price-based signals — Findings

## Bottom line

None of the {{count:entries}} price signals tested is shown to rank the S&P 500's stocks over the next 21 trading days, so none is put forward for promotion or for the watchlist. The largest t on the predicted side is {{count:largest predicted t}} ({{count:largest predicted t's entry}}), where the lower of its two bars is {{count:its lowest bar}}. "Not shown" means that no effect large enough to be seen was found. It is not proof of no effect: on {{count:fewest months}} to {{count:most months}} months a signal of the size the papers find would mostly read "not shown" here. If its true rank IC were 0.03, an entry would clear its own tier's bars {{power:chance_at_its_own_tier_if_the_true_ic_is_0.03|all|lowest|share}} to {{power:chance_at_its_own_tier_if_the_true_ic_is_0.03|all|highest|share}} of the time (see "Risks to these conclusions"). Nothing here supports a change to the screener or to the bots.

## Hypotheses tested

{{count:entries}} entries, {{count:tier A}} of tier A and {{count:tier B}} of tier B, each registered before its run and run once in each index: {{count:reports}} reports, of which {{count:stamped}} are stamped suspect. Months {{REV1M.sp500:months/first}} to {{REV1M.sp500:months/last}}: discovery and validation. The lockbox was not touched.

{{table:hypotheses}}

- Each row's figures come from its two reports, `<ID>_sp500.json` and `<ID>_sp400.json`, linked under each entry below.
- The verdict is the harness's, in the S&P 500 alone: both bars at 5% for tier A, both at 0.5% for tier B. The S&P 400 has its clause instead.
- Price-only, sector-neutral, the size of the incremental IC, and the S&P 400's mean IC beyond its sign are figures with no verdict. No conclusion here rests on them.
- A higher value is always the one predicted to do better, so every predicted sign is the same.
- The clause is a sign and no more. WS06-REVIND reads "on the predicted side: yes" in the S&P 400 on a mean rank IC of {{REVIND.sp400:the_sp400s_clause/mean|+.5f}}. In effect that figure is zero.

## What worked (promote / watchlist)

Nothing. {{count:headlines that clear}} of the {{count:entries}} headlines clear both bars, which Section 6.4 asks of every entry. None is put forward for the watchlist, which is for a result that is promising.

## What didn't work (rejected)

"Rejected" is Section 6.4's word for an entry that is not promoted. It does not say that the idea is worth nothing.

### Section 6.4's rules, entry by entry

{{table:promotion}}

- {{count:every sign in the S&P 500}} of the {{count:entries}} entries have all three signs as predicted in the S&P 500, and {{count:on the predicted side in the S&P 400}} are on the predicted side in the S&P 400. A sign is a weak test: a signal worth nothing passes each about half the time.
- The FDR step is made across the whole program and is not made here. Its input is the last column. The smallest is {{count:smallest p}} ({{count:smallest p's entry}}).

### Longer holds that clear both bars

At 63 and 126 trading days the harness gives a verdict on dates whose holds do not overlap. These verdicts are no part of a tier's rule. Of {{count:longer rows}} such rows, {{count:longer rows that clear}} clear both bars, {{count:of them on the wrong side}} of them on the side opposite to the prediction:

{{table:longer holds that clear}}

They are shown because a report that left them out would not be complete. With {{count:longer rows}} rows held to bars at 5%, a few clear by chance alone, and none of these holds was the one registered. Nothing is concluded from them and nothing is proposed because of them.

### How the entries below are laid out

The first table of each entry holds the rows that are judged: by both bars, or by their sign, with the mean IC in brackets. The second holds figures with no verdict, which the template asks for. They are not evidence for or against an entry. Returns are in % a hold of 21 trading days unless the row says otherwise. The harness names a three-year block by its calendar years: every entry's last block stops at {{REV1M.sp500:months/last}}, as every row does, whatever year its name ends in. In every definition C is the split-adjusted close.

A reason why an entry may have failed is given only where a paper supports one. Where none does, the entry says so. "Not shown" needs no reason of its own here: these tests would miss most real signals of the size the papers find (see "Risks to these conclusions").

{{entry:REV1M}}

**Why it may have failed.** The idea is from Jegadeesh (1990). Hou, Xue and Zhang (2020) find it weak where large companies carry the weight: the stocks that rose most last month less those that fell most earn {{paper:Last month's return (Srev)|1}}% a month (t {{paper:Last month's return (Srev)|2}} in size), and they put the stronger published figure down mostly to microcaps. Neither index here holds microcaps.

{{entry:LOWVOL}}

**Why it may have failed.** The idea is from Baker, Bradley and Wurgler (2011). Novy-Marx (2016), on a year of days as here, finds the effect explained once size, valuation and profitability are all accounted for. Low less high volatility earns {{words:reopened|0.35% a month (t 1.25)}} before the market's part is taken out, which is not significant, and {{words:reopened|0.80% (t 3.70)}} after. The harness ranks plain returns. Hou, Xue and Zhang (2020), on one month of days where this entry reads a year, find {{paper:Total volatility, last month (Tv)|1}}% a month for high less low (t {{paper:Total volatility, last month (Tv)|2}} in size), which is not significant.

{{entry:SEASON}}

**Figures with no verdict that the tables leave out.** The headline's t in the S&P 400 is {{unjudged.SEASON.sp400:by_horizon/21/ic/t|+.2f}} (bars {{unjudged.SEASON.sp400:by_horizon/21/ic/both_bars/students_bar|.2f}} and {{unjudged.SEASON.sp400:by_horizon/21/ic/both_bars/noise_bar|.2f}}); discovery's is {{unjudged.SEASON.sp500:by_horizon/21/by_split/discovery/t|+.2f}} in the S&P 500 and {{unjudged.SEASON.sp400:by_horizon/21/by_split/discovery/t|+.2f}} in the S&P 400; validation's is {{unjudged.SEASON.sp500:by_horizon/21/by_split/validation/t|+.2f}} and {{unjudged.SEASON.sp400:by_horizon/21/by_split/validation/t|+.2f}}; the incremental IC's in the S&P 400 is {{unjudged.SEASON.sp400:by_horizon/21/incremental/ic/t|+.2f}}, the largest in size of {{count:rows of a month}} headline, split and incremental rows in the {{count:reports}} reports. Nothing is concluded from them.

**Why it may have failed.** No paper read supports a reason. The idea is from Heston and Sadka (2008), and Hou, Xue and Zhang (2020) find that it holds with large companies carrying the weight ({{paper:Same month last year (Ra1)|1}}% a month, t {{paper:Same month last year (Ra1)|2}}).

{{entry:HIGH52}}

**Why it may have failed.** The idea is from George and Hwang (2004), who weight every stock equally and hold for six months. This entry is judged on a hold of one month, which is not their design. Hou, Xue and Zhang (2020), with large companies carrying the weight, find {{words:reopened|0.13% a month (t 0.38)}} on a hold of one month, which is not significant, and {{words:reopened|0.56% a month (t 2.01)}} on one of six, which is. Barroso and Wang (2021), a working paper, find price momentum the stronger of the two except among small companies. Over the whole of their sample it takes in the 52-week high's effect, but not completely after calm months.

{{entry:REVIND}}

In the S&P 400 the headline is {{REVIND.sp400:the_sp400s_clause/mean|+.5f}}, which four decimals print as zero. Its "yes" is, in effect, zero: it is not support from a second index.

**Why it may have failed.** No paper read supports a reason. Hameed and Mian (2015), read in abstract, find reversal inside industries among large and liquid stocks too. Da, Liu and Schaumburg (2014), read as the 2011 staff report, find it across stocks they call relatively large and liquid: {{words:reopened|1.20% a month (t 5.87)}} between the extreme tenths. In {{words:reopened|the largest 30% of that sample}} it is smaller, {{words:reopened|0.46% a month (t 3.40)}}. What they stress there is the part left once news about cash flows is taken out, {{words:reopened|0.67% a month (t 4.83)}}, which this entry does not separate. Neither tests this exact definition: the two-digit industry groups are this entry's own choice.

{{entry:INDMOM}}

A whole industry has one value, so the top fifth's edge often falls inside an industry and is then cut by ticker (see "Data"). The rank IC is not affected.

**Why it may have failed.** No paper read supports a reason. The idea is from Moskowitz and Grinblatt (1999), and Hou, Xue and Zhang (2020) find it significant ({{paper:Industry momentum, 6 months|1}}% a month, t {{paper:Industry momentum, 6 months|2}}) in a design that is not this one. Their companies are weighted by size inside an industry only; a portfolio is then the simple average of its industries, and financial firms are left out. This entry weighs an industry's members equally and leaves no industry out for its kind.

{{entry:GOLDEN}}

**What this entry does not test.** It ranks an index's stocks against each other, by how far each one's 50-day average stands above its 200-day average. It does not test the live golden-cross bot's own rule, which holds SPY while SPY's 50-day average is above its 200-day average and holds cash otherwise. That is a question of when to be in the market, not of which stock to hold. This result is no evidence for or against that rule.

**Why it may have failed.** No paper read supports a reason. Avramov, Kaplanski and Subrahmanyam (2021), read in a 2018 draft, find that a related distance, on other averages, predicts returns across US stocks in general.

{{entry:RSI}}

**Why it may have failed.** No paper read tests this rule across large US stocks, so no reason is given.

{{entry:MACD}}

**Why it may have failed.** No paper read tests this rule, so no reason is given.

{{entry:BOLL}}

**Why it may have failed.** No paper read tests this rule across large US stocks, so no reason is given.

{{entry:LOWIVOL}}

**Why it may have failed.** The idea is from Ang, Hodrick, Xing and Zhang (2006). Bali and Cakici (2008) find no robust relation between this kind of volatility and returns: it comes and goes with the weights, the breakpoints and the sample. Hou, Xue and Zhang (2020), taking out the market alone as here, find {{paper:Volatility from CAPM residuals, last month (Ivc)|1}}% a month for high less low (t {{paper:Volatility from CAPM residuals, last month (Ivc)|2}} in size), which is not significant.

{{entry:STEADY}}

Some of this entry's figures partly follow rounding. The verdict cannot change for it. Which figures, and by how much, is under "Known limits".

**Why it may have failed.** The idea is drawn from Da, Gurun and Warachka (2014). They find that momentum is stronger where the past return came in many small steps: the steps are tested together with the past return, not by themselves. This entry uses the share of up and down days alone, which their paper does not claim to work.

{{entry:RESMOM}}

This entry has the fewest months of the list, {{RESMOM.sp500:by_horizon/21/ic/n_dates}}, so only a large effect could have been seen.

**Why it may have failed.** No paper read supports a reason. The idea is from Blitz, Huij and Martens (2011), and Hou, Xue and Zhang (2020) find that it holds with three factors taken out ({{paper:Residual momentum, 11 months|1}}% a month, t {{paper:Residual momentum, 11 months|2}}). This entry takes out SPY alone, a change of its own that neither paper tests.

## Data

### Sources and history

- **Prices.** Daily closes from Alpaca's market data, free, through the lab's price door. {{words:program|The free price history starts on 4 January 2016.}} A signal that needs a year of prices therefore loses its first year.
- **Members.** Each index's members month by month, rebuilt from its change log: {{REV1M.sp500:membership_table/member_months}} member months in the S&P 500 and {{REV1M.sp400:membership_table/member_months}} in the S&P 400, over {{REV1M.sp500:months/n}} months.
- **Industry codes** (WS06-REVIND, WS06-INDMOM) and **SPY's closes** (WS06-LOWIVOL, WS06-RESMOM): the lab's two ready-made tables, free.
- **Known factors.** The Kenneth French Data Library, free, downloaded {{REV1M.sp500:factor_exposure/source/downloaded_nz}}.

### Coverage

{{table:coverage}}

The share is of every member month, the months lost to history included. The price door refused {{REV1M.sp500:names_the_door_refused/no_price_file}} S&P 500 names and {{REV1M.sp400:names_the_door_refused/no_price_file}} S&P 400 names, every one for want of a price file.

### Known limits

- **Low-risk features are judged on plain returns**, not on return for the risk taken, which is what their papers are mostly about: WS06-LOWVOL and WS06-LOWIVOL.
- **Industry codes** (WS00-L1): {{REVIND.sp500:the_labs_tables/0/limit}}. It touches WS06-REVIND and WS06-INDMOM. In the months each can be measured, WS06-REVIND has a value for {{shapes.sp500:history/REVIND/of_members_in_those_months|share}} of the S&P 500's members and {{shapes.sp400:history/REVIND/of_members_in_those_months|share}} of the S&P 400's, and WS06-INDMOM for {{shapes.sp500:history/INDMOM/of_members_in_those_months|share}} and {{shapes.sp400:history/INDMOM/of_members_in_those_months|share}}.
- **The market's series.** {{LOWIVOL.sp500:the_labs_tables/0/limit}}. It touches WS06-LOWIVOL and WS06-RESMOM.
- **No dividends in the signals.** A signal is read from split-adjusted closes. The papers' past returns have dividends in them. The returns predicted here have them too.
- **Equal values are cut by ticker in WS06-INDMOM.** It gives a whole industry one value, so its fifths, top fifth and turnover partly follow the alphabet. Its rank IC does not: equal values share their average rank. The table above counts the months.
- **The order of WS06-STEADY partly follows rounding.** By its definition many names share a value. The code takes the share of down days from the share of up days, and a computer can give two such names numbers that differ in about the seventeenth digit. The harness then ranks them apart. The feature is left as it ran. The review measured the effect on closes, with no return read (`research/reviews/ws_06/results/`, `steady_ties_*.json` and `tie_to_reports_*.json`):
  - The rank differs from the definition's for {{review.steady_ties_sp500:share_of_name_months_whose_rank_differs|share}} of the S&P 500's name-months and {{review.steady_ties_sp400:share_of_name_months_whose_rank_differs|share}} of the S&P 400's.
  - The most the mean rank IC could differ, whatever the returns were, is {{review.steady_ties_sp500:most_the_mean_rank_ic_could_differ|.3f}} in the S&P 500 and {{review.steady_ties_sp400:most_the_mean_rank_ic_could_differ|.3f}} in the S&P 400. That is a ceiling, not an estimate. It is for the hold of 21 trading days: none was worked out for the longer ones.
  - The verdict cannot change. The headline is {{STEADY.sp500:by_horizon/21/ic/mean|+.4f}} and would have to be {{review.power_check:each/WS06-STEADY/ws06s_words/mean_ic_at_which_t_is_its_own_tiers_bar|.3f}} to reach its bars. Nor can the S&P 400's "clears both bars at 5%: no": {{STEADY.sp400:by_horizon/21/ic/mean|+.4f}} there, where {{count:what STEADY needs in the S&P 400}} is needed.
  - The signs could. In size, every row judged by its sign is smaller than the ceiling, but validation in the S&P 400. So the yes or no of each of the others can't be vouched for.
  - The fifths, the top fifth, the turnover, the cost drag and the known factors' rows are worked out on that order too. The top fifth's turnover differs from the definition's in {{review.tie_to_reports_sp500:each/WS06-STEADY/turnover_months_apart}} of {{review.tie_to_reports_sp500:each/WS06-STEADY/turnover_months/mine}} months in the S&P 500 and {{review.tie_to_reports_sp400:each/WS06-STEADY/turnover_months_apart}} of {{review.tie_to_reports_sp400:each/WS06-STEADY/turnover_months/mine}} in the S&P 400.
- **Two counts of equal values are the review's** (`tie_to_reports_*.json`). WS06-STEADY's by the definition is on the names with a value; the count as run is on those that also have a return, and without that condition it is {{STEADY.sp500:turnover/ties/top_edge}} and {{STEADY.sp400:turnover/ties/top_edge}}. WS06-REV1M's reports were made before the harness had the count.
- **Known factors**: {{REV1M.sp500:factor_exposure/source/known_limit}}.
- By-sector rows are in the harness's reports and are not repeated here.
- This workstream recorded no data fault of its own.

### What more data would settle

- More months. They come only with time, and they are what an effect of the size the papers find needs.
- Industry codes with their dates, for the two industry signals. No free source was found.
- The day each value of the French factors became public, to take out three factors where WS06-RESMOM takes out one.

### Papers cited

Each was looked up in public indexes on 23 Dec 2026 by its DOI or its title. "Opened" means that the passage used here was read again that day. The figures quoted from papers are copied from `research/literature/ws-06-additions.md` and from `research/workstreams/ws_06/literature/ws-06-papers-reopened.md`, which holds what the papers opened after the review say. What is said of Barroso and Wang (2021) is in the second and in `research/literature/ws-06-price.md`.

| Paper | Record | Read for this report |
|---|---|---|
| Ang, Hodrick, Xing and Zhang (2006), The Cross-Section of Volatility and Expected Returns, *Journal of Finance* | 10.1111/j.1540-6261.2006.00836.x, verified | Cited as the source of an idea |
| Avramov, Kaplanski and Subrahmanyam (2021), Moving average distance as a predictor of equity returns, *Review of Financial Economics* | 10.1002/rfe.1118, verified | The 2018 draft, under an earlier title: opened. The published version was not |
| Baker, Bradley and Wurgler (2011), Benchmarks as Limits to Arbitrage: Understanding the Low-Volatility Anomaly, *Financial Analysts Journal* | 10.2469/faj.v67.n1.4, verified | The author's PDF: its window for volatility, opened |
| Bali and Cakici (2008), Idiosyncratic Volatility and the Cross Section of Expected Returns, *Journal of Financial and Quantitative Analysis* | 10.1017/s002210900000274x, verified | The abstract: opened |
| Barroso and Wang (2021), What explains price momentum and 52-week high momentum when they really work? | A working paper with no DOI, in none of the indexes asked; its own [PDF](https://acfr.aut.ac.nz/__data/assets/pdf_file/0005/576995/Haoxu-Wang-paper_NZFM.pdf) agrees | Opened. Not peer-reviewed |
| Blitz, Huij and Martens (2011), Residual Momentum, *Journal of Empirical Finance* | 10.1016/j.jempfin.2011.01.003, verified | Cited as the source of an idea |
| Chen and Zimmermann (2022), Open Source Cross-Sectional Asset Pricing, *Critical Finance Review* | 10.1561/104.00000112, verified | Cited for what tier A means |
| Da, Gurun and Warachka (2014), Frog in the Pan: Continuous Information and Momentum, *Review of Financial Studies* | 10.1093/rfs/hhu003, verified | The abstract: opened |
| Da, Liu and Schaumburg (2014), A Closer Look at the Short-Term Return Reversal, *Management Science* | 10.1287/mnsc.2013.1766, verified | The New York Fed's 2011 staff report, under an earlier title: opened. The published version was not |
| George and Hwang (2004), The 52-Week High and Momentum Investing, *Journal of Finance* | 10.1111/j.1540-6261.2004.00695.x, verified | The author's PDF: its weights and its hold, opened |
| Hameed and Mian (2015), Industries and Stock Return Reversals, *Journal of Financial and Quantitative Analysis* | 10.1017/s0022109014000404, verified | The abstract: opened |
| Han, Zhou and Zhu (2016), A trend factor: Any economic gains from using information over investment horizons?, *Journal of Financial Economics* | 10.1016/j.jfineco.2016.01.029, verified | Cited for an idea not tested |
| Heston and Sadka (2008), Seasonality in the Cross-Section of Stock Returns, *Journal of Financial Economics* | 10.1016/j.jfineco.2007.02.003, verified | Cited as the source of an idea |
| Hou, Xue and Zhang (2020), Replicating Anomalies, *Review of Financial Studies* | 10.1093/rfs/hhy131, verified; one index gives the year it went online, two years before it was printed | The authors' own PDF of October 2018: the rows on reversal, volatility, the 52-week high and industry momentum, and how the last two are built, opened again |
| Jegadeesh (1990), Evidence of Predictable Behavior of Security Returns, *Journal of Finance* | 10.1111/j.1540-6261.1990.tb05110.x, verified | Cited as the source of an idea |
| Moskowitz and Grinblatt (1999), Do Industries Explain Momentum?, *Journal of Finance* | 10.1111/0022-1082.00146, verified | Cited as the source of an idea |
| Novy-Marx (2016), Understanding Defensive Equity | A working paper, NBER w20591, verified; the version read is dated March 2016 | Its table of volatility portfolios and its conclusion: opened |

## Ideas not tested and why

All of these were left off before any result was known. None is proposed here.

| Idea | Why not |
|---|---|
| 12-1 month momentum | It is one of the four controls and has been measured before |
| Low beta, betting against beta | Hou, Xue and Zhang (2020) find no gap in plain returns: {{paper:Market beta, 60 months|1}}% a month (t {{paper:Market beta, 60 months|2}}) for beta. Its ranks agree {{shapes.sp500:alike/LOWVOL/LOWBETA|+.2f}} with WS06-LOWVOL's |
| Momentum crashes | Turning momentum up or down over time changes no ranking inside a month, so the harness cannot see it |
| The distance between shorter and longer averages of Avramov, Kaplanski and Subrahmanyam (2021) | It ranks the S&P 500's names {{shapes.sp500:alike/GOLDEN/MAD|+.2f}} alike with WS06-GOLDEN, above the limit set before the measurement |
| The trend factor of Han, Zhou and Zhu (2016) | {{words:candidates|Needs 1,000 days and fitted weights}} |
| Long-term reversal | {{words:candidates|Loses 37 to 61 months}} of the {{REV1M.sp500:months/n}} |
| The largest daily return of the month | Weak in Hou, Xue and Zhang (2020), t {{paper:Largest daily return (Mdr)|2}} in size, and close to WS06-LOWIVOL |
| Downside beta, coskewness, skewness, share price | Weak in Hou, Xue and Zhang (2020): t {{paper:Downside beta|2}}, {{paper:Coskewness|2}}, {{paper:Total skewness|2}} and {{paper:Share price|2}} in size |
| Overnight against daytime returns | Needs opening prices, which the lab does not hand a signal |
| Short-term momentum in heavily traded stocks | Needs daily volume, which the lab does not hand a signal |

The full list, with the smaller variants, is in `research/workstreams/ws_06/CANDIDATES.md`.

## Risks to these conclusions

- **Low power.** This is the main one. The review worked these figures out from each entry's own recorded months and bars, taking each month as independent of the next (`research/reviews/ws_06/results/power_check.json`). From the lowest of the {{count:entries}} entries to the highest:
  - A t of 2 needs a mean rank IC of {{power:mean_ic_at_which_t_is_2|all|lowest|.3f}} ({{power:mean_ic_at_which_t_is_2|all|lowest|entry}}) to {{power:mean_ic_at_which_t_is_2|all|highest|.3f}} ({{power:mean_ic_at_which_t_is_2|all|highest|entry}}). An entry's own bars need {{power:mean_ic_at_which_t_is_its_own_tiers_bar|all|lowest|.3f}} ({{power:mean_ic_at_which_t_is_its_own_tiers_bar|all|lowest|entry}}) to {{power:mean_ic_at_which_t_is_its_own_tiers_bar|all|highest|.3f}} ({{power:mean_ic_at_which_t_is_its_own_tiers_bar|all|highest|entry}}).
  - An 80% chance of clearing those bars needs a true rank IC of {{power:true_ic_for_an_80%_chance_at_its_own_tier|all|lowest|.3f}} ({{power:true_ic_for_an_80%_chance_at_its_own_tier|all|lowest|entry}}) to {{power:true_ic_for_an_80%_chance_at_its_own_tier|all|highest|.3f}} ({{power:true_ic_for_an_80%_chance_at_its_own_tier|all|highest|entry}}).
  - With a true rank IC of 0.03 the chance is {{power:chance_at_its_own_tier_if_the_true_ic_is_0.03|A|lowest|share}} to {{power:chance_at_its_own_tier_if_the_true_ic_is_0.03|A|highest|share}} for the five of tier A and {{power:chance_at_its_own_tier_if_the_true_ic_is_0.03|B|lowest|share}} to {{power:chance_at_its_own_tier_if_the_true_ic_is_0.03|B|highest|share}} for the eight of tier B.
  - With a true rank IC of 0.05 it is {{power:chance_at_its_own_tier_if_the_true_ic_is_0.05|A|lowest|share}} to {{power:chance_at_its_own_tier_if_the_true_ic_is_0.05|A|highest|share}} for the five of tier A and {{power:chance_at_its_own_tier_if_the_true_ic_is_0.05|B|lowest|share}} to {{power:chance_at_its_own_tier_if_the_true_ic_is_0.05|B|highest|share}} for the eight of tier B.
  - The sizes expected in the registry, written before each entry's run, are {{count:smallest rough size}} to {{count:largest rough size}}. So a real effect of that size, and even one twice as large, would mostly read "not shown".
- **One stretch of time.** Every entry is measured on the same {{REV1M.sp500:months/n}} months at most. They hold few market regimes, so the results share whatever was unusual about them.
- **The entries are not {{count:entries}} separate answers.** Several read nearly the same thing. In the S&P 500 the median rank correlation is {{shapes.sp500:alike/REV1M/RSI|+.2f}} between WS06-REV1M and WS06-RSI, {{shapes.sp500:alike/REV1M/REVIND|+.2f}} between WS06-REV1M and WS06-REVIND, and {{shapes.sp500:alike/RSI/BOLL|+.2f}} between WS06-RSI and WS06-BOLL.
- **The definitions are not always the papers'.** Weights are equal by rank inside an index, and dividends are not in the signals. WS06-REVIND, WS06-STEADY and WS06-RESMOM differ from their papers in ways given above. WS06-LOWVOL reads a year of days, as Novy-Marx (2016) does; Baker, Bradley and Wurgler (2011), its source, read {{words:reopened|up to 60 months of returns}}, and Hou, Xue and Zhang (2020) one month of days. WS06-INDMOM weighs an industry's members equally, where the papers weigh them by size. WS06-HIGH52 is held for one month, where its paper holds for six. A failure here is a failure of these definitions.
- **A day passes between the signal and the hold.** A signal is read at the close of a month's last market day, and the hold is entered at the close of the next market day (Section 6.1). Hou, Xue and Zhang (2020) hold from the month's start. For the fast signals, WS06-REV1M, WS06-REVIND, WS06-RSI, WS06-BOLL and WS06-MACD, that day may carry part of a published effect. How much was not measured.
- **Members before the dated lists.** Until January {{words:price|2021}} there are no dated company lists to check a price series against, so identity rests on the index change log.
- **What a red team found.** Its review is `research/reviews/ws_06_review.md`. It wrote the features again from the registry's words and found nothing that changes a verdict. What it asked to be put right in this report is put right above. One of its places stays open: today's industry codes in WS06-REVIND and WS06-INDMOM, since no free source has their dates. The tier of WS06-LOWVOL, which reads a year of days where the clear predictor in Chen and Zimmermann (2022) reads a month, is settled as A (`research/RULES.md`). Its headline would not clear at either tier.

## Recommendation for production

| Part | Change supported by this evidence | Expected effect | Uncertainty |
|---|---|---|---|
| Screener | None: no price signal to add, no weight to change | None | Effects of the size the papers find cannot be ruled out |
| Bots | None | None | As above |
| Golden-cross bot | None: its own rule was not tested | Not known from this work | The whole question is open |

The momentum factor already in the score is not one of these entries. Nothing here speaks for or against it.
