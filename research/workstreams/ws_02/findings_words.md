# WS-02: Profitability and quality — Findings

## Bottom line

None of the {{count:entries}} quality signals tested, seven entries and their average, is shown to rank the S&P 500's stocks over the next 21 trading days, so none is put forward for promotion. None is put on the watchlist now: that is settled once, at the end of the program, by one written rule put to every entry. Nothing here supports a change to the screener or to the bots. "Not shown" is not proof of no effect, and two questions are kept apart:

- **What the tests could see.** With a true rank IC of 0.05 over these months, {{count:almost surely seen at 0.05}} would almost surely have been seen: each clears its bars 95% or more of the time. Smaller effects could easily be missed. With a true rank IC of 0.03 that is so of {{count:how many almost surely seen at 0.03}} of the {{count:entries}}, and with a true rank IC of 0.01 an entry clears its bars {{count:chance at 0.01}} of the time.
- **What the results leave possible.** Each entry is read by itself at 95%, in the S&P 500. A true rank IC of 0.05 is outside what its months are consistent with for each of the {{count:how many outside at 0.05, sp500}}, and a true rank IC of 0.03 for {{count:outside at 0.03, sp500}}. The size expected before the runs ({{registry.GPA:rough_size}} for each of the seven, {{registry.ALL:rough_size}} for WS02-ALL) is inside for {{count:the size expected inside, sp500}}, and at the edge for {{count:the size expected at the edge, sp500}}. With all eight read at once, which is stricter, a true rank IC of 0.05 is outside for {{count:how many outside at 0.05, sp500, at once}} of the {{count:entries}} and inside for {{count:inside at 0.05, sp500, at once}}; a true rank IC of 0.03 is outside for {{count:outside at 0.03, sp500, at once}}; and the size expected is inside for all {{count:how many the size expected inside, sp500, at once}}.

## Hypotheses tested

{{count:entries}} entries, {{count:tier A}} of tier A and {{count:tier B}} of tier B, registered in one commit before any of them was built or run, and run once in each index: {{count:reports}} reports, of which {{count:stamped}} are stamped suspect. Months {{GPA.sp500:months/first}} to {{GPA.sp500:months/last}}: discovery and validation. The lockbox was not touched.

{{table:hypotheses}}

- Each row's figures come from its two reports, `<ID>_sp500.json` and `<ID>_sp400.json`, linked under each entry below.
- The verdict is the harness's, in the S&P 500 alone: both bars at 5% for tier A, both at 0.5% for tier B. The S&P 400 has its clause instead.
- **WS02-DGPA's clause has a "yes" that goes against it.** The harness asks the bars of the size of t and not of its side. In the S&P 400 the entry clears both bars at 5% on the side that was not predicted.
- **The incremental IC is measured beyond controls that skip the fourth quarter** on about 84% of name-dates, and these figures do not. So an entry can look new only because it repairs that. It holds for every incremental figure in this report.
- Price-only, sector-neutral, the size of the incremental IC, and the S&P 400's mean IC beyond its sign are figures with no verdict. No conclusion here rests on them.
- A higher value is always the one predicted to do better, so every predicted sign is the same.

## What worked (promote / watchlist)

Nothing. {{count:headlines that clear}} of the {{count:entries}} headlines clear both bars, which Section 6.4 asks of every entry. None is put on the watchlist now, WS02-NOA included. That is settled once, at the end of the program, by one written rule put to every entry. What speaks for and against WS02-NOA is under its entry.

## What didn't work (rejected)

"Rejected" is Section 6.4's word for an entry that is not promoted. It does not say that the idea is worth nothing.

### Section 6.4's rules, entry by entry

{{table:promotion}}

- {{count:every sign in the S&P 500}} have all three signs as predicted in the S&P 500, and {{count:on the predicted side in the S&P 400}} of the {{count:entries}} are on the predicted side in the S&P 400. A sign is a weak test: a signal worth nothing passes each about half the time.
- The incremental column is measured beyond controls that skip the fourth quarter on about 84% of name-dates; these figures do not.
- The FDR step is made across the whole program and is not made here. Its input is the last column. The smallest is {{count:smallest p}} ({{count:smallest p's entry}}).

### What each test could see

Worked out from each entry's own recorded months and bars, by the method of WS-06's review and with its code (`research/workstreams/ws_02/results/power.json`). The method and the line at 95% below were committed after the runs and before the chances were worked out, so every report was known when the line was set. A chance here says what the test could see. It says nothing of where a result came out: that is the next part. Each cell is the chance that a true rank IC of that size clears both of the entry's bars in the S&P 500. The first figure is by formula, taking each month as independent of the next, as WS-06's report has it. The second draws the entry's own months again in blocks, which keeps their order.

{{table:power}}

- **Would almost surely have been seen**: 95% or more by both ways. With a true rank IC of 0.05, {{count:almost surely seen at 0.05}} would almost surely have been seen. With a true rank IC of 0.03 that is so of {{count:how many almost surely seen at 0.03}} of the {{count:entries}}: the highest chance there is WS02-NOA's, {{file.power:each/WS02-NOA/sp500/by_formula/0.03|.1%}} by formula, under the line. The result file calls this "ruled out" and is left as it was made: the word was changed here because it reads as if it told what a result leaves possible.
- **Mostly missed**: under 50% by both ways. With a true rank IC of 0.01 that is {{count:how many mostly missed at 0.01}} of the {{count:entries}}, and {{count:how many mostly missed at 0.02}} of them with a true rank IC of 0.02.
- The sizes expected in the registry were {{registry.GPA:rough_size}} for each of the seven and {{registry.ALL:rough_size}} for WS02-ALL. A real effect of that size would mostly read "not shown".
- The chance of passing all of Section 6.4 is lower than the chance here, which leaves out the signs, the S&P 400 and the FDR step.

A tier B entry's clause in the S&P 400 asks for both bars at 5%. The chance of clearing those:

{{table:power in the S&P 400}}

### What each result leaves possible

The part above asks what a test could see, before its result is known. This one asks, now that the results are known, which true rank ICs an entry's months are consistent with. The answer is an interval round the mean that was measured. The intervals are the review's (`research/reviews/ws_02_review.md`, issue one; `research/reviews/ws_02/results/left_possible.json`). It settled its method and its words after the results were known and before any interval was worked out. There are three ways: by Student's t; with the report's own noise bar at 5% in place of Student's; and by drawing the months again in blocks.

A size is "outside" when it is outside all three intervals, "inside" when it is inside all three, and "at the edge" when the ways do not agree. **Each entry by itself at 95% is the main reading.** Where a sentence speaks of all eight, the stricter reading stands beside it: all eight read at once, with intervals wide enough that the eight of an index hold their true rank ICs together at 95%.

{{table:left possible, S&P 500}}

{{table:left possible at once, S&P 500}}

In the S&P 500:

- **A true rank IC of 0.05.** Each by itself: outside for each of the {{count:how many outside at 0.05, sp500}}. All eight at once: outside for {{count:how many outside at 0.05, sp500, at once}}, and inside for {{count:inside at 0.05, sp500, at once}}.
- **A true rank IC of 0.03.** Each by itself: outside for {{count:outside at 0.03, sp500}}; at the edge for {{count:at the edge at 0.03, sp500}}; inside for {{count:inside at 0.03, sp500}}. WS02-GPA is outside by very little: the highest of its upper ends is {{review.left_possible:each/WS02-GPA/sp500/the_widest_of_the_three_at_95/1|+.5f}}. All eight at once: outside for {{count:outside at 0.03, sp500, at once}}; at the edge for {{count:at the edge at 0.03, sp500, at once}}; inside for the others.
- **The size expected before the runs.** Each by itself: inside for {{count:the size expected inside, sp500}}; at the edge for {{count:the size expected at the edge, sp500}}. All eight at once: inside for all {{count:how many the size expected inside, sp500, at once}}.
- **Zero.** Each by itself: at the edge for {{count:at the edge at 0.0, sp500}}, and inside for the others. All eight at once: inside for all {{count:how many inside at 0.0, sp500, at once}}.

{{table:left possible, S&P 400}}

{{table:left possible at once, S&P 400}}

In the S&P 400:

- **A true rank IC of 0.05** is outside for each of the {{count:how many outside at 0.05, sp400}}, by itself, and for {{count:how many outside at 0.05, sp400, at once}} with all eight read at once.
- **A true rank IC of 0.03.** Each by itself: outside for {{count:outside at 0.03, sp400}}. All eight at once: outside for {{count:outside at 0.03, sp400, at once}}.
- **The size expected before the runs.** Each by itself: inside for {{count:the size expected inside, sp400}}; outside for {{count:the size expected outside, sp400}}. All eight at once: outside for {{count:the size expected outside, sp400, at once}}, and inside for the others.
- **WS02-DGPA's months are not consistent with a true rank IC of zero** by any of the three ways, on the side that was not predicted: {{count:interval of DGPA, sp400}} at the widest. With all eight read at once zero is inside: {{count:interval of DGPA, sp400, at once}}.

An interval is no new test and changes no verdict: all {{count:entries}} stay "not shown". It is of a rank IC that holds on average over these months, for these definitions, over the names they cover. It says nothing of other years, other definitions or the companies with no value.

### Longer holds that clear both bars

At 63 and 126 trading days the harness gives a verdict on dates whose holds do not overlap. These verdicts are no part of a tier's rule. Of {{count:longer rows}} such rows, {{count:longer rows that clear}} clear both bars: {{count:of them on the predicted side}} on the predicted side and {{count:of them on the side not predicted}} on the side that was not predicted.

{{table:longer holds that clear}}

Of {{count:longer rows}} rows, about {{count:longer rows that clear by chance}} would clear by chance: that is the share of each row's own noise features that clear both of its bars, added up, on either side. The rows are not independent of each other: the two of WS02-DGPA are one entry in one index over the same months. They are all shown because a report that left them out would not be complete. None of these holds was the one registered. Nothing is concluded from them and nothing is proposed because of them.

### How the entries below are laid out

The first table of each entry holds the rows that are judged: by both bars, or by their sign, with the mean IC in brackets. The second holds figures with no verdict, which the template asks for. They are not evidence for or against an entry. Returns are in % a hold of 21 trading days unless the row says otherwise. The harness names a three-year block by its calendar years: the last stops at {{GPA.sp500:months/last}}, as every row does, whatever year its name ends in.

These rules are part of every definition (the registry's words are longer). The figures are the lab's filed figures, by the day each became public. A flow is twelve months, and a balance is the newest. Every figure in one value is for the day of the newest assets. "Before" is the same tag's figure a year earlier. A blank stays blank, but where a definition names a line that may be read as zero and the lab allows it. Companies with an industry code from 6000 to 6999, which are banks, insurers and property, have no value.

"The list" is that of Chen and Zimmermann (2022), {{words:notes|release v2.1.0}}. Its rating sets the tier, and its code is what a definition is compared with.

A reason why an entry may have failed is given only where a paper supports one, and the paper was opened. Where none does, the entry says so. "Not shown" needs no reason of its own: these tests would miss most effects of the size expected. One general finding bears on the {{count:tier A}} entries of tier A, whose papers all came out before the first month here. McLean and Pontiff (2016), read in abstract, find returns {{words:reopened|26% lower out of sample and 58% lower after publication}} across published predictors. So a true effect smaller than the published one is to be expected. It is not a reason for any one entry.

{{head:GPA}}

{{body:GPA}}

**Why it may have failed.** The papers read give no reason that points one way. The idea is from Novy-Marx (2013).
- *Hou, Xue and Zhang (2020)* find this entry's own measure, over today's assets, significant: {{words:reopened|0.37% a month (t 2.63)}} between the extreme tenths, and a slope of {{words:reopened|0.12 (t 2.05)}} in a regression over all companies weighted by size. Over assets of a year earlier they find {{words:reopened|0.16% a month (t 1.04)}}, which is not significant, and they say that the measure over today's assets is mixed with the investment effect.
- *Novy-Marx, Quality Investing*, a working paper, finds no significant return for it among the Russell 1000: {{words:reopened|1.95% a year (t 1.49)}} for the {{words:reopened|top less bottom 30%}}, against {{words:reopened|4.99% a year (t 4.60)}} once the market, size and value are taken out. Those returns are after estimated trading costs, and the harness ranks returns before costs. The paper finds the same among large companies for every strategy it tries, value included, and calls this measure particularly powerful among the quality measures there.

So a weak spread among large companies is no surprise, and it is not special to this measure. Neither paper finds that the measure does not work.

{{head:NOA}}

**Where it differs from the list's code.** Its equity is all of shareholders' equity, preferred stock in it; the code has common equity. The prior evidence in its entry, from Hou, Xue and Zhang (2020), is for the paper's measure, which counts debt due within a year too. The code leaves financial companies in; here they have no value. None of these changes the tier.

{{body:NOA}}

**In plain words.** WS02-NOA is not shown. Its mean rank IC is {{NOA.sp500:by_horizon/21/ic/mean|+.4f}} and its t {{NOA.sp500:verdict_at_the_registered_tier/t|+.2f}}, and it had to be above {{NOA.sp500:verdict_at_the_registered_tier/students_bar|.2f}} and {{NOA.sp500:verdict_at_the_registered_tier/noise_bar|.2f}}. It clears neither. Its input to the FDR step is {{NOA.sp500:fdr_input/p|.4f}}.
- **It meets every rule of Section 6.4 that is judged by a sign, and fails the bars.** No other entry of tier A meets all of those rules. WS02-CFOA has the same signs, but as tier B it must also clear both bars at 5% in the S&P 400, and it does not.
- **Its mean is at or above the size expected**: the registry expected {{registry.NOA:rough_size}}. With a true rank IC of 0.01 the entry clears its bars {{file.power:each/WS02-NOA/sp500/by_formula/0.01|.1%}} of the time. So "not shown" was by far the likelier result even for a real effect of the size expected.
- Its signs in the S&P 500: discovery {{NOA.sp500:by_horizon/21/by_split/discovery/mean|+.4f}}, as predicted; validation {{NOA.sp500:by_horizon/21/by_split/validation/mean|+.4f}}, as predicted.
- **In the S&P 400 its validation sign is not as predicted**: {{NOA.sp400:by_horizon/21/by_split/validation/mean|+.4f}}. The headline there, {{NOA.sp400:by_horizon/21/ic/mean|+.4f}}, and discovery, {{NOA.sp400:by_horizon/21/by_split/discovery/mean|+.4f}}, are as predicted. Section 6.4 judges the headline alone in that index.
- Its incremental IC is {{NOA.sp500:by_horizon/21/incremental/ic/mean|+.4f}} in the S&P 500, on {{NOA.sp500:by_horizon/21/incremental/measured_on/name_months|,}} of the headline's {{NOA.sp500:by_horizon/21/incremental/the_headline_is_measured_on/name_months|,}} name-months, and {{NOA.sp400:by_horizon/21/incremental/ic/mean|+.4f}} in the S&P 400. Both are on the predicted side, and that is all that is judged of them.
- What the test could see: with a true rank IC of 0.02 it would have cleared its bars {{file.power:each/WS02-NOA/sp500/by_formula/0.02|.1%}} of the time.
- What the result leaves possible, by itself at 95%: a true rank IC from {{count:interval of NOA, sp500}} in the S&P 500. Zero is at the edge there: inside by Student's t and by the noise bar's width, and outside by blocks. With all eight read at once it is {{count:interval of NOA, sp500, at once}}, and zero is inside by all three ways. So the result does not settle whether there is a small effect or none.

**It is not put on the watchlist now.** That is settled once, at the end of the program, by one written rule put to every entry. What there is to go by:
- **What speaks for it.** It meets every rule judged by a sign, and its mean is at or above the size expected. Its incremental IC is on the predicted side in both indexes. Hou, Xue and Zhang (2020) find the idea in the wider market with large companies carrying the weight.
- **What speaks against it.** It clears neither bar. Most of its mean comes from discovery: validation is {{NOA.sp500:by_horizon/21/by_split/validation/mean|+.4f}}, against {{NOA.sp500:by_horizon/21/by_split/discovery/mean|+.4f}}. In the S&P 400 the headline is small and validation is on the wrong side. A sign is a weak test. And it is singled out after the results: {{count:largest predicted t's entry}} has the largest t on the predicted side of the {{count:entries}}, and one of them had to.

**Why it may have failed.** No paper read supports a reason. The idea is from Hirshleifer, Hou, Teoh and Zhang (2004), and Hou, Xue and Zhang (2020) find that it holds with large companies carrying the weight: high less low {{words:reopened|-0.44 (t -3.25)}}, in % a month, and a slope of {{words:reopened|-0.18 (t -4.87)}} in a regression over all companies weighted by size.

{{head:INVCH}}

**Where it differs from the list's code.** The code leaves financial companies in; here they have no value.

{{body:INVCH}}

**Why it may have failed.** No paper read supports a reason. The idea is from Thomas and Zhang (2002), and Hou, Xue and Zhang (2020) find that it holds with large companies carrying the weight: high less low {{words:reopened|-0.44 (t -3.33)}}, in % a month.

{{head:PACC}}

**Where it differs from the list's code.** Where the cash flow is missing, the code falls back on the balance sheet; here there is no value. The code leaves financial companies in; here they have no value.

{{body:PACC}}

**Why it may have failed.** The idea is from Hafzalla, Lundholm and Van Winkle (2011). Hou, Xue and Zhang (2020) find it between the extreme tenths, high less low {{words:reopened|-0.39 (t -2.89)}} in % a month, but not in a regression over all companies weighted by size: a slope of {{words:reopened|-0.07 (t -1.51)}}, which is not significant. A rank IC reads the whole ranking, as a regression does, and not its two ends alone. But that regression counts each company by its market value, after its extreme values are cut, and a rank IC counts each name once. The paper's other regression counts every company alike and finds a significant slope, {{words:reopened|-0.11 (t -5.02)}}; the paper says that such a regression can be dominated by the very small companies, which neither index here holds. Neither is a clean match, so this is a possible reason and no more.

{{head:ACCR}}

**Where it differs from the list's code.** The code leaves financial companies in; here they have no value. That taxes payable are left out here is in the registry.

{{body:ACCR}}

This entry speaks of the fewest companies: it has a value for {{file.coverage_change_sp500:coverage/after/each/WS02-ACCR/of_those_not_financial|pct}} and {{file.coverage_change_sp400:coverage/after/each/WS02-ACCR/of_those_not_financial|pct}} of the member months that are not financial (see "Coverage").

**Why it may have failed.** The idea is from Sloan (1996). Green, Hand and Soliman (2011), read in abstract, find that its returns in the US have decayed until they are "no longer reliably positive" on average, and put that down in part to hedge fund money trading on it. Novy-Marx, Quality Investing, finds {{words:reopened|1.27% a year (t 1.18)}} for accruals among the Russell 1000, after estimated trading costs, which is not significant; among the smaller companies of the Russell 2000 it is {{words:reopened|2.02% a year (t 2.45)}}, which is. Hou, Xue and Zhang (2020), mostly on the version from the cash flow statement, find it between the extreme tenths, high less low {{words:reopened|-0.27 (t -2.19)}} in % a month, but not in a regression over all companies weighted by size: a slope of {{words:reopened|-0.10 (t -1.66)}}, which is not significant. The three agree that the effect is weak, in recent years or where large companies count most.

{{head:CFOA}}

{{body:CFOA}}

**Why it may have failed.** No paper read tests this measure by itself, so no reason is given. Its entry calls it a part of quality minus junk. The cash flow of Asness, Frazzini and Pedersen (2019) has capital spending taken off and this one has not, so it is near that part and not the same. Ball, Gerakos, Linnainmaa and Nikolaev (2016) find that the cash part of profit predicts, but theirs is before interest and tax and this is after both: their result is not evidence for or against this entry.

{{head:DGPA}}

{{body:DGPA}}

**In plain words.** Its clause in the S&P 400 clears both bars at 5% on the side that was not predicted: a mean rank IC of {{DGPA.sp400:the_sp400s_clause/mean|+.4f}} and a t of {{DGPA.sp400:by_horizon/21/ic/both_bars/t|+.2f}}, where the bars are {{DGPA.sp400:by_horizon/21/ic/both_bars/students_bar|.2f}} and {{DGPA.sp400:by_horizon/21/ic/both_bars/noise_bar|.2f}}. The companies whose gross profitability rose most did worse there, not better. That counts against the entry. It is not a finding for the opposite idea, which was not registered: nothing is proposed from it. The headline in the S&P 500 is on the same side and is not shown.

**Why it may have failed.** Lim, Sotes-Paladino, Wang and Yao (2024) find that growth in profitability predicts returns, and that the effect falls steadily as companies get larger: from {{words:reopened|2.10% a month (t 12.10)}} in the smallest fifth of companies to {{words:reopened|0.31% a month (t 2.14)}} in the largest, where it is still significant. Their measure is the change over a year in one quarter's operating profit over book equity, not gross profit over assets. Both indexes here leave out the small companies. Oyeniyi (2018), an industry report, ranks inside each sector and tests two measures nearer to this one. A year's change in twelve months' gross profit over assets, which is this entry's own definition, has an information coefficient over a month of {{words:reopened|0.011 in the Russell 3000}}. The same change in one quarter's has {{words:reopened|0.011 in the Russell 1000}} and {{words:reopened|0.019 in the Russell 2000}}. The report marks all three as significant. They are small: with a true rank IC of 0.01 this test clears its bars {{file.power:each/WS02-DGPA/sp500/by_formula/0.01|.1%}} of the time, and with a true rank IC of 0.02 {{file.power:each/WS02-DGPA/sp500/by_formula/0.02|.1%}}. That is a reason to expect little here. It is not a reason for the side that was not predicted, and no paper read gives one. The idea is drawn from Akbas, Jiang and Koch (2017), read in abstract, who fit a trend through several quarters where this entry takes one year's change.

{{head:ALL}}

{{body:ALL}}

**In plain words.** An average of several signals is stronger than one of them only where most of its members are real. In the words of its design (`research/plans/combination-entry-design.md`): "{{words:design|This helps only if most of them are real.}}" Members that are worth nothing pull the average down. Here none of the {{count:members}} members is shown, and their headlines do not agree on a side: {{count:members on the predicted side in the S&P 500}} of the {{count:members}} in the S&P 500 and {{count:members on the predicted side in the S&P 400}} of the {{count:members}} in the S&P 400 are on the predicted side ({{count:their names in both}} in both).

{{table:member signs}}

So this result says little about combining good signals. It does not show that averaging fails, only that this average is not shown.

**Why it may have failed.** No paper is needed for the arithmetic above, and none is offered for more.

## Data

### Sources and history

- **Filed figures.** SEC's company facts, free, in the lab's tables as made again on 24 Dec 2026, each figure by the day it became public. An item is what the company tagged, not a definition.
- **Whose filings stand for a name, and industry codes**: the lab's own tables, free.
- **Returns.** From daily closes of Alpaca's market data, free, through the lab's price door. It refused {{GPA.sp500:names_the_door_refused/no_price_file}} S&P 500 names and {{GPA.sp400:names_the_door_refused/no_price_file}} S&P 400 names, every one for want of a price file.
- **Members.** Each index's members month by month, rebuilt from its change log: {{GPA.sp500:membership_table/member_months|,}} member months in the S&P 500 and {{GPA.sp400:membership_table/member_months|,}} in the S&P 400, over {{GPA.sp500:months/n}} months. Of them {{file.coverage_change_sp500:coverage/after/not_financial|,}} and {{file.coverage_change_sp400:coverage/after/not_financial|,}} are not financial companies.
- **Known factors.** The Kenneth French Data Library, free, downloaded {{GPA.sp500:factor_exposure/source/downloaded_nz}}.

### Coverage

S&P 500 / S&P 400. "Before" is on the tables of filed figures that the entries were registered on; "as run" is on the tables made again on 24 Dec 2026, before the first run, which every report here used. The registry's words give the coverage before and are not changed. A share is of the member months that are not financial companies, unless its column says otherwise.

{{table:coverage}}

- **WS02-ACCR covers under half**: {{file.coverage_change_sp500:coverage/after/each/WS02-ACCR/of_those_not_financial|pct}} and {{file.coverage_change_sp400:coverage/after/each/WS02-ACCR/of_those_not_financial|pct}}. Half was the list of candidates' own limit for proposing an idea, and by it this one would not be proposed today. It was kept by a decision made before any result.
- WS02-GPA and WS02-DGPA leave out every company with no gross profit that can be read, a third or more of those that are not financial. An entry says nothing of a company it has no value for.
- WS02-ALL needs four of the seven. A month has {{file.names_with_four_sp500:window/with_four_a_month|.1f}} / {{file.names_with_four_sp400:window/with_four_a_month|.1f}} such names on average and {{file.names_with_four_sp500:window/fewest_in_a_month}} / {{file.names_with_four_sp400:window/fewest_in_a_month}} at the fewest. All seven are there for {{file.names_with_four_sp500:window/how_many_of_the_seven_pct_of_those_not_financial/7|pct}} / {{file.names_with_four_sp400:window/how_many_of_the_seven_pct_of_those_not_financial/7|pct}} of the names that are not financial.

### Who has no value

Counted by the review over the member months that are not financial companies (`research/reviews/ws_02/results/values_again_sp500.json` and `_sp400.json`). Size is the lab's market cap, in fifths within a month. Each cell is the share with a value, in %. A sector is listed where its share is far from the entry's own, by a line the review set before it counted.

{{table:who has no value}}

- **WS02-GPA and WS02-DGPA say next to nothing of energy, telecom and media, and utility companies**: about a third of them or fewer have a value, in both indexes. Those three sectors hold {{count:the sectors mostly left out hold, sp500}} of the member months in the S&P 500 and {{count:the sectors mostly left out hold, sp400}} in the S&P 400.
- **WS02-INVCH leaves out most of the lab's sector "General"**: {{review.values_again_sp500:who_has_no_value/WS02-INVCH/by_sector/General/pct|pct}} / {{review.values_again_sp400:who_has_no_value/WS02-INVCH/by_sector/General/pct|pct}} have a value, and {{review.values_again_sp500:who_has_no_value/WS02-INVCH/by_sector/Utilities/pct|pct}} / {{review.values_again_sp400:who_has_no_value/WS02-INVCH/by_sector/Utilities/pct|pct}} of the utilities. In the S&P 400, WS02-NOA leaves out about half of the biotech and pharma companies.
- **Size is not what separates the companies with a value from those without.** In the S&P 500 the largest and the smallest fifth are within {{count:widest size gap, sp500}} points of each other for every entry. In the S&P 400 the larger companies more often have a value for WS02-GPA, by {{review.values_again_sp400:who_has_no_value/WS02-GPA/by_size/largest_fifth_less_smallest_points|.1f}} points, and for WS02-DGPA, by {{review.values_again_sp400:who_has_no_value/WS02-DGPA/by_size/largest_fifth_less_smallest_points|.1f}}.
- About a fifth of what WS02-GPA ranks is which sector a company is in: {{review.values_again_sp500:who_has_no_value/WS02-GPA/the_ranking/share_of_the_spread_between_sectors_median_month|.1%}} / {{review.values_again_sp400:who_has_no_value/WS02-GPA/the_ranking/share_of_the_spread_between_sectors_median_month|.1%}} of the spread of its ranks lies between sectors, in the median month.
- This says who is left out. It does not say what a result would have been with them in.

### Coverage by year

The share of the member months that are not financial companies, as run, with the share before in brackets.

{{table:coverage by year, S&P 500}}

{{table:coverage by year, S&P 400}}

WS02-GPA is thinnest in the first three years, and WS02-DGPA in the first four: what they show leans on the later years' companies.

### What took the lost values

S&P 500 / S&P 400. The new tables read a blank as zero in fewer places. A line that may be zero is now held back where the company had filed a figure other than zero for it, under another tag or for last year's day, or had an interest cost and no debt. WS02-NOA lost {{file.coverage_change_sp500:values/WS02-NOA/lost|,}} / {{file.coverage_change_sp400:values/WS02-NOA/lost|,}} values and WS02-ACCR {{file.coverage_change_sp500:values/WS02-ACCR/lost|,}} / {{file.coverage_change_sp400:values/WS02-ACCR/lost|,}}; none was gained. One value can have lost two lines. Each line counts once, under the first cause that is so.

{{table:what took the lost values}}

- **Some rest only on a total, or on a tag for another part of the same thing.** Such a tag does not show that the company has the line. {{file.coverage_change_sp500:what_took_the_lost_values/WS02-NOA/rest_on_the_second_kind_alone/values}} / {{file.coverage_change_sp400:what_took_the_lost_values/WS02-NOA/rest_on_the_second_kind_alone/values}} values of WS02-NOA rest on it alone, {{file.coverage_change_sp500:what_took_the_lost_values/WS02-NOA/rest_on_the_second_kind_alone/debt_lines_only}} / {{file.coverage_change_sp400:what_took_the_lost_values/WS02-NOA/rest_on_the_second_kind_alone/debt_lines_only}} of them on debt lines only; of WS02-ACCR {{file.coverage_change_sp500:what_took_the_lost_values/WS02-ACCR/rest_on_the_second_kind_alone/values}} / {{file.coverage_change_sp400:what_took_the_lost_values/WS02-ACCR/rest_on_the_second_kind_alone/values}}, {{file.coverage_change_sp500:what_took_the_lost_values/WS02-ACCR/rest_on_the_second_kind_alone/debt_lines_only}} / {{file.coverage_change_sp400:what_took_the_lost_values/WS02-ACCR/rest_on_the_second_kind_alone/debt_lines_only}} of them on debt lines only.
- **Ten of the debt ones were read against SEC's facts** (`research/workstreams/ws_02/SECOND_KIND_TEN.md`), five of each entry. For WS02-NOA one zero had been right and four are not settled. For WS02-ACCR four had been right and one is not settled. Ten are a look and not an estimate.
- Of WS02-ACCR's, {{file.second_kind_equal:sp500/WS02-ACCR/would_come_back}} / {{file.second_kind_equal:sp400/WS02-ACCR/would_come_back}} were held back by a figure that is only the other debt line's again. With them back it would cover {{file.second_kind_equal:sp500/WS02-ACCR/and_with_them_back|pct}} / {{file.second_kind_equal:sp400/WS02-ACCR/and_with_them_back|pct}}. They were left out.

### Which tag the short-term investments came from

WS02-NOA takes off short-term investments, and companies file them under tags that do not mean the same. Of its {{file.tag_share_sp500:values|,}} values in the S&P 500, {{file.tag_share_sp500:read_as_a_figure|,}} read a figure there and {{file.tag_share_sp500:read_as_zero|,}} a zero; of {{file.tag_share_sp400:values|,}} in the S&P 400, {{file.tag_share_sp400:read_as_a_figure|,}} and {{file.tag_share_sp400:read_as_zero|,}}. The share of the figures from each tag:

{{table:tags}}

### Known limits

- **WS02-NOA's lowest ranks are not always the company's.** It divides by assets a year before. Where a new holding company's own first balance sheet stands for that year, it divides by next to nothing:

{{table:lowest ranks}}

  These {{count:name-months of the lowest ranks}} name-months are each at the bottom of its month's ranking. {{words:owes|The check found 18: FTI's one, May 2018, has no value any more.}} Nine more values over {{review.loose_ends_sp500:very_large_values/WS02-NOA/over|.0f}} in size (AMD, CHTR, INCY, LOGM) are on assets of hundreds of millions of dollars or more, and are not this fault. A rank IC reads places and not sizes, so each counts as one low rank and no more.
- **One figure at another scale.** HRC in the S&P 400's month {{review.loose_ends_sp400:very_large_values/WS02-GPA/names/HRC/months/0}} has assets of {{review.loose_ends_sp400:very_large_values/WS02-GPA/names/HRC/assets_it_was_divided_by/0|,.1f}} dollars. It is the top rank of that month in WS02-GPA ({{review.loose_ends_sp400:very_large_values/WS02-GPA/names/HRC/highest|,.0f}}), WS02-DGPA ({{review.loose_ends_sp400:very_large_values/WS02-DGPA/names/HRC/highest|,.0f}}) and WS02-CFOA ({{review.loose_ends_sp400:very_large_values/WS02-CFOA/names/HRC/highest|,.0f}}). This and the limit above are known limits of the lab's tables.
- **BKR has no value for part of a year** in the entries that divide by assets a year before: it filed assets of exactly nil for that day ({{words:log|BKR, six months of 2018}}).
- **Last year's figure is not always of the day of last year's assets.** That is so in {{review.what_is_read_sp500:a_year_before/a_before_of_another_day_than_assets_before}} of {{count:last year's figures read, sp500}} such figures in the S&P 500 and {{review.what_is_read_sp400:a_year_before/a_before_of_another_day_than_assets_before}} of {{count:last year's figures read, sp400}} in the S&P 400. The check before the runs saw two kinds. One is a year-end balance filed under two dates a few days apart, with one value. The other is a balance sheet restated on the first day of a new year, taken because it is a day nearer to a year before.
  - For assets alone, {{review.loose_ends_sp500:two_balance_sheets/with_two_balance_sheets_of_different_values}} of {{review.loose_ends_sp500:two_balance_sheets/name_months_with_assets_a_year_before|,}} name-months in the S&P 500 and {{review.loose_ends_sp400:two_balance_sheets/with_two_balance_sheets_of_different_values}} of {{review.loose_ends_sp400:two_balance_sheets/name_months_with_assets_a_year_before|,}} in the S&P 400 have two balance sheets {{words:owes|355 to 373 days before}} with different values. They are {{words:owes|over 5% apart}} in {{review.loose_ends_sp500:two_balance_sheets/apart_by_over_5_percent}} and {{review.loose_ends_sp400:two_balance_sheets/apart_by_over_5_percent}}.
  - The registry takes "before" {{words:check|as the lab hands it over}}, so the values stand as registered.
- **A zero can still be wrong** where a line was filed under a tag on none of the lab's lists. Under the tags that the check looks for, none is left (`zero_readings_*.json`), but for CTLT in {{words:owes|March to May 2024}}. There the zero is right: the other figure was filed for a day not yet over.
- **The controls skip the fourth quarter.** The lab's own words: {{GPA.sp500:the_labs_tables/1/limit}}.
- **Industry codes** (WS00-L1): {{GPA.sp500:the_labs_tables/0/limit}}. They decide here only which companies are financial. {{file.candidate_values_sp500:member_months_with_no_code}} member months in the S&P 500 and {{file.candidate_values_sp400:member_months_with_no_code}} in the S&P 400 have no code and are kept.
- **A change over a year can span two businesses** after a merger. For the five names where report 02b found it, last year's total assets still stand {{words:filed|in 47 of 57 member months}}. It touches WS02-NOA, WS02-INVCH, WS02-ACCR and WS02-DGPA.
- **A figure can be at another scale.** Where one can be shown, it touches {{words:filed|at most 0.16% of member months in any item}}: the least it can be. HRC's, above, could not be shown that way.
- **Twelve months can be put together from pieces that are on two bases.** Where a second version shows it, the figure is blank. Of the gross profit figures put together so, {{words:filed|3.1, 2.7}} in % (S&P 500, S&P 400) have no second version to be held to.
- **A wrong sign can stand** in a line that may be below zero: debt due in a year and depreciation, which WS02-ACCR reads. Its values here read {{review.what_is_read_sp500:how_accr_is_made/debt due in a year below zero}} / {{review.what_is_read_sp400:how_accr_is_made/debt due in a year below zero}} such debts and {{review.what_is_read_sp500:how_accr_is_made/depreciation below zero}} / {{review.what_is_read_sp400:how_accr_is_made/depreciation below zero}} such depreciations.
- **Known factors**: {{GPA.sp500:factor_exposure/source/known_limit}}.
- By-sector rows are in the harness's reports and are not repeated here.

### What more data would settle

- More months. They come only with time, and they are what an effect of the size expected needs.
- Prepaid costs, deferred revenue and accrued costs, for cash-based operating profit in full. Overheads would still hold its coverage under half.
- Industry codes with their dates. No free source was found.

### Papers cited

Each was looked up in public indexes on 25 Dec 2026 by its DOI or its title. "Opened" means that the passage used here was read for this report. What each says is in `research/workstreams/ws_02/literature/ws-02-papers-reopened.md`, from which the figures are copied.

| Paper | Record | Read for this report |
|---|---|---|
| Akbas, Jiang and Koch (2017), The Trend in Firm Profitability and the Cross-Section of Stock Returns, *The Accounting Review* | 10.2308/accr-51708, verified | The abstract: opened. Its results: from two summaries of drafts only |
| Asness, Frazzini and Pedersen (2019), Quality minus junk, *Review of Accounting Studies* | 10.1007/s11142-018-9470-2, verified; the index gives the year it went online, one before it was printed | Its definition of cash flow over assets: opened |
| Ball, Gerakos, Linnainmaa and Nikolaev (2016), Accruals, cash flows, and operating profitability in the cross section of stock returns, *Journal of Financial Economics* | 10.1016/j.jfineco.2016.03.002, verified | A working-paper copy, opened on 24 Dec 2026 |
| Chen and Zimmermann (2022), Open Source Cross-Sectional Asset Pricing, *Critical Finance Review* | 10.1561/104.00000112, verified; the index gives the year before | Cited for the tiers and for the list's code |
| Green, Hand and Soliman (2011), Going, Going, Gone? The Apparent Demise of the Accruals Anomaly, *Management Science* | 10.1287/mnsc.1110.1320, verified | The abstract: opened |
| Hafzalla, Lundholm and Van Winkle (2011), Percent Accruals, *The Accounting Review* | 10.2308/accr.00000011, verified; the index gives the year before | Cited as the source of an idea |
| Hirshleifer, Hou, Teoh and Zhang (2004), Do Investors Overvalue Firms with Bloated Balance Sheets?, *Journal of Accounting and Economics* | 10.1016/j.jacceco.2004.10.002, verified | Cited as the source of an idea |
| Hou, Xue and Zhang (2020), Replicating Anomalies, *Review of Financial Studies* | 10.1093/rfs/hhy131, verified; one index gives the year it went online, two before it was printed | The authors' own PDFs, of October 2018 and as published: the rows on these five ideas, the text on gross profit over assets, the way the regressions weight and the definitions, opened |
| Lim, Sotes-Paladino, Wang and Yao (2024), The value of growth: Changes in profitability and future stock returns, *Journal of Banking and Finance* | 10.1016/j.jbankfin.2023.107036, verified | The authors' draft of September 2023: its abstract, introduction, measure and table by size, opened. The printed paper was not |
| McLean and Pontiff (2016), Does Academic Research Destroy Stock Return Predictability?, *Journal of Finance* | 10.1111/jofi.12365, verified | The abstract: opened |
| Novy-Marx (2013), The Other Side of Value: The Gross Profitability Premium, *Journal of Financial Economics* | 10.1016/j.jfineco.2013.01.003, verified | Cited as the source of an idea |
| Novy-Marx, Quality Investing, a working paper with no date on its first page | In none of the indexes asked; the author's own [PDF](https://mysimon.rochester.edu/novy-marx/research/QDoVI.pdf) agrees | Its tables of strategies in the whole market, the Russell 1000 and the Russell 2000, and its text on trading costs: opened |
| Oyeniyi (2018), The (Gross Profitability) Trend is Your Friend, S&P Global Market Intelligence | An industry report with no DOI, not looked for in the indexes; its own [PDF](https://www.spglobal.com/content/dam/spglobal/mi/en/documents/general/SP-Global-Market-Intelligence-Profitability-June-2018.pdf) agrees | Its tables for the US, as a search service gives them |
| Sloan (1996), Do Stock Prices Fully Reflect Information in Accruals and Cash Flows about Future Earnings?, *The Accounting Review* | 10.2308/tar-9608042309, verified | Cited as the source of an idea |
| Thomas and Zhang (2002), Inventory Changes and Future Returns, *Review of Accounting Studies* | 10.1023/a:1020221918065, verified | Cited as the source of an idea |

### The registry's prior evidence, read again

The registry's words were written before any result and are not changed. Three of its figures of prior evidence need more said:

- **WS02-GPA.** The spread among the Russell 1000 was read in Novy-Marx's paper and is right. Its returns are after estimated trading costs, so they are not the plain returns that the entry calls them.
- **WS02-ACCR.** Hou, Xue and Zhang's spread was read in their paper and is right. The entry says that it is on the version from the cash flow statement. That is so of most of their years: the accruals are {{words:reopened|the balance sheet's before 1988 and the cash flow statement's from then on}}.
- **WS02-DGPA.** The paper was not opened. The spread that the entry gives for Akbas, Jiang and Koch was read in a summary of an early draft, which says that it is with equal weights. That the effect is stronger among small stocks was read in a summary of a later draft, and not in the abstract, which does not speak of size. Neither is confirmed.

## Ideas not tested and why

All of these were left off before any result was known. None is proposed here, and none is to be registered because of what these results show.

| Idea | Why not |
|---|---|
| Cash-based operating profit, of Ball, Gerakos, Linnainmaa and Nikolaev (2016) | {{words:candidates|What holds it back is overheads, not the missing lines.}} Gross profit and overheads are both there for {{words:candidates|48.7% and 48.5%}} of the companies, and the limit was half |
| Operating profit over assets, or over equity | Overheads again. {{words:candidates|Only about six in ten companies file overheads as a line.}} |
| Piotroski's score | Coverage under half; the list rates it for {{words:candidates|the cheapest fifth of stocks only}} |
| Return on assets; return on invested capital | Close copies of what is seen or listed: over the limit of likeness |
| Change in asset turnover; accruals from the cash flow over assets; free cash flow over assets | Each ranks the stocks too much like an entry that comes before it: DGPA, PACC and CFOA |
| Sales growth less inventory growth; sales growth less receivables growth | Both passed the limits and were left out by choice: the first is close to WS02-INVCH, and the list does not call the second a predictor |
| Return on equity and margins | Parts of the site's own profitability factor, already seen |
| Margin stability, stable earnings, quality minus junk in full | Need five years of figures, and the lab hands a signal one year back |
| Percent total accruals; total accruals; abnormal accruals | Need shares sold, which few companies file in a form that can be read, or a regression inside industries too small for it |

The full list, with each idea's coverage and likeness, is in `research/workstreams/ws_02/CANDIDATES.md`.

## Risks to these conclusions

- **Low power.** This is the main one. With a true rank IC of 0.03 the chance of clearing the bars is {{count:chance at 0.03, tier A}} for tier A and {{count:chance at 0.03, tier B}} for tier B. The table under "What each test could see" has each entry's own.
- **One stretch of time.** Every entry is measured on the same {{GPA.sp500:months/n}} months. They hold few market regimes, so the results share whatever was unusual about them.
- **The entries are not {{count:entries}} separate answers.** WS02-ALL is made of the others. Of the seven, WS02-GPA and WS02-CFOA rank the S&P 500's stocks {{file.candidate_values_sp500:alike/GPA/CFOA|+.2f}} alike and WS02-PACC and WS02-ACCR {{file.candidate_values_sp500:alike/PACC/ACCR|+.2f}}, in the median month, on the tables before.
- **Three are close to the site's own profitability factor**, which had been seen before: WS02-GPA ranks {{file.candidate_values_sp500:alike/GPA/profitability|+.2f}} like it in the S&P 500 and WS02-CFOA {{file.candidate_values_sp500:alike/CFOA/profitability|+.2f}}; WS02-PACC leans the other way, {{file.candidate_values_sp500:alike/PACC/profitability|+.2f}}. All three were allowed by a decision made before any result.
- **Missing companies are not missing at random.** They differ by industry: WS02-GPA and WS02-DGPA mostly leave out energy, telecom and media, and utility companies, and WS02-INVCH the lab's sector "General" and over half of the utilities. Size is not what separates them, but for a little in the S&P 400 (see "Who has no value"). How much it moves a result was not measured.
- **The definitions are not always the papers'.** They read fresher figures than the list does, which waits at least six months after a year's end. Ranks count every name in an index equally. A failure here is a failure of these definitions.
- **Members before the dated lists.** For the first five years there are no dated company lists to check a price series against, so identity rests on the index change log.
- **What was checked.** A second session wrote the features again from the registry's words before any run (`research/reviews/ws_02/pre_run_check.md`), and on the tables as run every value both versions have is equal. The two still differ in who has a value: {{count:in one version only, sp500}} name-months of the seven in the S&P 500 and {{count:in one version only, sp400}} in the S&P 400 have one in one version only. Each has a cause on record, written before the first run; most are the lab's newer rules for a zero and for a year before, which the second version does not follow. So it checks the arithmetic on these tables, and not today's rule for who has a value. It did not check the papers or the lab's tables. A red team then reviewed this report (`research/reviews/ws_02_review.md`): the {{count:entries}} verdicts stood, and the report was corrected as it asked.

## Recommendation for production

| Part | Change supported by this evidence | Expected effect | Uncertainty |
|---|---|---|---|
| Screener | None: no quality signal to add, no weight to change | None | An effect of the size expected before the runs is left possible for most. In the S&P 500, each entry by itself at 95%, that size is inside for {{count:the size expected inside, sp500}}, and at the edge for {{count:the size expected at the edge, sp500}}. With all eight read at once it is inside for all {{count:how many the size expected inside, sp500, at once}} |
| Bots | None | None | As above |

The site's own profitability factor is not one of these entries. Nothing here speaks for or against it.
