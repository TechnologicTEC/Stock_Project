# WS-18: The final three — Findings

## Bottom line

Three signals were tested, once in each index: a company's research spending over its market value (WS18-RDM), its operating cash flow over its market value (WS18-OCFP), and the average of the two (WS18-ALL). Each test asks whether the stocks that a signal ranks high did better over the next 21 trading days than those it ranks low. **None of the {{count:entries}} is shown**, so none is put forward for promotion, and nothing here supports a change to the screener or to the bots.

- **What that means.** In the S&P 500, where the verdict is taken, no signal cleared both of the bars it was held to. How both bars are made was fixed before any run.
- **What it does not mean.** It is not proof that a signal is worth nothing. These months would mostly have missed a small effect. With a true rank IC of 0.01, the size expected for each of the two signals, they clear their bars {{file.power:each/WS18-RDM/sp500/by_formula/0.01|.1%}} and {{file.power:each/WS18-OCFP/sp500/by_formula/0.01|.1%}} of the time, and the combination {{file.power:each/WS18-ALL/sp500/by_formula/0.01|.1%}}. With a true rank IC of 0.03 an entry clears its bars {{count:chance at 0.03}} of the time. The months are consistent with a true rank IC of 0.01, 0.02 or 0.03 for all {{count:inside at 0.01, 0.02 and 0.03 everywhere}}.
- **WS18-RDM passed Student's bar and not the noise bar in the S&P 500** (t {{RDM.sp500:verdict_at_the_registered_tier/t|+.2f}}, bars {{RDM.sp500:verdict_at_the_registered_tier/students_bar|.2f}} and {{RDM.sp500:verdict_at_the_registered_tier/noise_bar|.2f}}), and an entry must clear both. In the S&P 400 its headline is on the predicted side ({{RDM.sp400:by_horizon/21/ic/mean|+.4f}}), which is all its clause asks. By Section 7 of the design, written before any run, it is treated as any other "not shown".
- **The search closes with these three**, by ruling F3. The false-discovery step and ruling L5 wait for the closing report, and neither is applied here.

## Hypotheses tested

{{count:entries}} entries, {{count:tier A}} of tier A and {{count:tier B}} of tier B, registered in one commit before any of them was built or run, and run once in each index: {{count:reports}} reports, of which {{count:stamped}} are stamped suspect. The values of the two had been made once before registration, with no return read, to measure how alike they are to rows already seen and whether they give enough values (rulings F6, F10 and F17). Months {{RDM.sp500:months/first}} to {{RDM.sp500:months/last}}: discovery and validation. The first month has no market cap, so each entry has {{RDM.sp500:by_horizon/21/ic/n_dates}} months of the {{RDM.sp500:months/n}}. The lockbox was not touched.

{{table:hypotheses}}

- Each row's figures come from its two reports, `<ID>_sp500.json` and `<ID>_sp400.json`, linked under each entry below.
- The verdict is the harness's, in the S&P 500 alone: both bars at 5% for tier A, both at 0.5% for tier B. The S&P 400 has its clause instead.
- **The incremental IC is measured beyond controls that skip the fourth quarter** on about 84% of name-dates, and these figures do not. So an entry can look new only because it repairs that. It holds for every incremental figure in this report.
- Price-only, sector-neutral, the size of the incremental IC, and the S&P 400's mean IC beyond its sign are figures with no verdict. No conclusion here rests on them.
- A higher value is always the one predicted to do better, so every predicted sign is the same.

## What worked (promote / watchlist)

Nothing. {{count:headlines that clear}} of the {{count:entries}} headlines clear both bars, which Section 6.4 asks of every entry. Nothing is put on the watchlist here: that is ruling L5's, below.

### What waits for the closing report

Two steps are still to be made, each once and over the whole program. Neither is applied here, and nothing in this report says how either would come out for an entry.

1. **The false-discovery step.** By ruling F20 it is {{words:log|over 65 tests}}: every registered entry of the program, the failures included. Its input from each entry here is the last column of the table under "Section 6.4's rules, entry by entry". It is a further condition beside the bars, and does not stand in for them.
2. **The watchlist's one rule, ruling L5** (word for word in `research/LOG.md`, 28 Dec 2026). "{{words:program|It is applied once, in the closing report}}", to the entries of WS-06, WS-02 and WS-18 together. The rule was written when the results of WS-06 and WS-02 were known and {{words:program|those of WS-18 were not}}.

## What didn't work (rejected)

"Rejected" is Section 6.4's word for an entry that is not promoted. It does not say that the idea is worth nothing.

### Section 6.4's rules, entry by entry

{{table:promotion}}

- {{count:every sign in the S&P 500}} has all three signs as predicted in the S&P 500. In the S&P 400 the headline of each of the {{count:on the predicted side in the S&P 400}} entries is on the predicted side, which is all Section 6.4 asks there of the {{count:tier A}} entries of tier A. Of WS18-ALL, tier B, it also asks for both bars at 5%, which it does not clear. A sign is a weak test: a signal worth nothing passes each about half the time.
- The incremental column is measured beyond controls that skip the fourth quarter on about 84% of name-dates; these figures do not.
- The last column is only copied. The step it belongs to is not made here.
- At 63 and 126 trading days the harness gives a verdict on dates whose holds do not overlap. It is no part of a tier's rule. Of {{count:longer rows}} such rows {{count:longer rows that clear}} clear both bars. Each is in its entry's table.

### What each test could see

Worked out from each entry's own recorded months: how far they spread, how many there are, and the higher of its two bars (`research/workstreams/ws_18/results/power.json`). The method and the words are WS-02's, unchanged. They were committed here after the six runs, when every report was known, and before any of the chances was looked at. Each cell is the chance that a true rank IC of that size clears both of the entry's bars in the S&P 500. The first figure is by formula, taking each month as independent of the next. The second draws the entry's own months again in blocks, which keeps their order.

{{table:power}}

- **Would almost surely have been seen**: 95% or more by both ways. {{count:how many almost surely seen at 0.05}} of the {{count:entries}} would almost surely have been seen, even with a true rank IC of 0.05.
- **Mostly missed**: under 50% by both ways. With a true rank IC of 0.01, 0.02 or 0.03 that is so of all {{count:mostly missed at 0.01, 0.02 and 0.03}}. With a true rank IC of 0.05 it is so of {{count:mostly missed at 0.05}}.
- The sizes expected in the registry were {{registry.RDM:rough_size}} for WS18-RDM and WS18-OCFP and {{registry.ALL:rough_size}} for WS18-ALL. A real effect of that size would mostly read "not shown", as the test plans of WS18-RDM and WS18-OCFP said before any run. Of WS18-ALL the design said, in its Section 6, that at {{registry.ALL:rough_size}} it clears its bars {{words:design|1% to 3.5% of the time}}.
- The chance of passing all of Section 6.4 is lower than the chance here, which leaves out the signs, the S&P 400 and the false-discovery step.

A tier B entry's clause in the S&P 400 asks for both bars at 5%. The chance of clearing those:

{{table:power in the S&P 400}}

### What each result leaves possible

The part above asks what a test could see, before its result is known. This one asks, now that the results are known, which true rank ICs an entry's months are consistent with. The answer is an interval round the mean that was measured (`research/workstreams/ws_18/results/left_possible.json`), by the method of WS-02's review, unchanged. There are three ways: by Student's t; with the report's own noise bar at 5% in place of Student's; and by drawing the months again in blocks.

A size is "outside" when it is outside all three intervals, "inside" when it is inside all three, and "at the edge" when the ways do not agree. **Each entry by itself at 95% is the main reading.** The stricter reading stands beside it: all three entries of an index read at once, with intervals wide enough that the three hold their true rank ICs together at 95%.

{{table:left possible, S&P 500}}

{{table:left possible at once, S&P 500}}

{{table:left possible, S&P 400}}

{{table:left possible at once, S&P 400}}

- **A true rank IC of 0.01, 0.02 or 0.03 is inside for all {{count:inside at 0.01, 0.02 and 0.03 everywhere}}, in both indexes**, each by itself and all three at once. The size expected before the runs lies there. So does the papers' own: the design says of both signals, "{{words:design|As large as in the source it would be 0.025.}}"
- **A true rank IC of 0.05**, each by itself: in the S&P 500 inside for {{count:inside at 0.05, sp500}}, and outside for {{count:outside at 0.05, sp500}}; in the S&P 400 outside for {{count:outside at 0.05, sp400}}.
- **Zero is at the edge for {{count:at the edge at 0.0, sp500}} in the S&P 500**, by itself: inside by the noise bar's width, and outside by the other two ways. The first two ways are its two bars, told another way. With all three read at once it is still at the edge, outside by blocks alone. It is inside for {{count:inside at 0.0, sp500}} there, and for {{count:inside at 0.0, sp400}} in the S&P 400.

An interval is no new test and changes no verdict: all {{count:entries}} stay "not shown". It is of a rank IC that holds on average over these months, for these definitions, over the names they cover. It says nothing of other years, other definitions or the companies with no value.

### How the entries below are laid out

The first table of each entry holds the rows that are judged: by both bars, or by their sign, with the mean IC in brackets. The second holds figures with no verdict, which the template asks for. They are not evidence for or against an entry. Returns are in % a hold of 21 trading days unless the row says otherwise. The harness names a three-year block by its calendar years: the last stops at {{RDM.sp500:months/last}}, as every row does, whatever year its name ends in.

The figures are the lab's filed figures, by the day each became public. The market value is the lab's, for the whole company, at the scoring day's close. "The list" is that of Chen and Zimmermann (2022), {{words:design|Release v2.1.0}}. Its rating sets the tier, and its code is what a definition is compared with.

A note on why an entry may have failed is given only as far as a paper that was opened supports one. "Not shown" needs no reason of its own: these tests would mostly miss an effect of the size expected. One general finding bears on the {{count:tier A}} entries of tier A, whose papers came out before the first month here. McLean and Pontiff (2016), read in abstract for WS-02's report, find returns {{words:reopened|26% lower out of sample and 58% lower after publication}} across published predictors. So a true effect smaller than the published one is to be expected.

{{head:RDM}}

**Where it differs from the list's code.** A figure below zero is blank here. The list reads the last full year, at least six months old; here it is the last twelve months, as soon as they are public. Neither changes the tier.

{{body:RDM}}

**In plain words.** WS18-RDM is not shown.
- **It passed Student's bar and not the noise bar in the S&P 500.** Its mean rank IC is {{RDM.sp500:by_horizon/21/ic/mean|+.4f}} and its t {{RDM.sp500:verdict_at_the_registered_tier/t|+.2f}}. Student's bar is {{RDM.sp500:verdict_at_the_registered_tier/students_bar|.2f}} and the noise bar {{RDM.sp500:verdict_at_the_registered_tier/noise_bar|.2f}}, and a tier A entry must clear both.
- **Why there are two.** Student's bar takes the months as independent of each other and normal. The noise bar is measured: {{RDM.sp500:verdict_at_the_registered_tier/noise_features_with_a_t|,}} made-up signals with nothing in them are put through the same names, months and returns, and the bar is the size of t that {{RDM.sp500:by_horizon/21/ic/both_bars/share_of_noise_beyond|.0%}} of them go beyond. Of the {{RDM.sp500:verdict_at_the_registered_tier/noise_features_with_a_t|,}}, {{RDM.sp500:by_horizon/21/ic/both_bars/share_of_noise_beyond_the_t|.1%}} have a t as large as this entry's, on either side ({{RDM.sp500:fdr_input/p|.1%}} of all {{RDM.sp500:fdr_input/noise_features_with_a_t|,}} that the run made, which is the last column of the rules table).
- **In the S&P 400 its headline is on the predicted side**: {{RDM.sp400:by_horizon/21/ic/mean|+.4f}}. That is all its clause asks, and the size of that figure has no verdict.
- Its signs in the S&P 500 are as predicted: discovery {{RDM.sp500:by_horizon/21/by_split/discovery/mean|+.4f}}, validation {{RDM.sp500:by_horizon/21/by_split/validation/mean|+.4f}}, incremental {{RDM.sp500:by_horizon/21/incremental/ic/mean|+.4f}}. In the S&P 400 the incremental row is not on the predicted side ({{RDM.sp400:by_horizon/21/incremental/ic/mean|+.4f}}); Section 6.4 judges the headline alone in that index.
- **How it is treated was settled beforehand.** Section 7 of the design, written before any run, speaks of a result that is on the predicted side with a t at or above {{words:design|the one-sided 5% value of Student's t (about 1.66)}}. This is one. Such a result "{{words:design|is treated in every way as any other "not shown"}}": "{{words:design|no second look, no other window, no other universe, no sector version}}". It is said there to be {{words:design|what luck gives about one time in twenty}} for an entry worth nothing, and also {{words:design|what a true effect of 0.01 to 0.02 often gives}}. "{{words:design|The months cannot tell the two apart.}}"
- **It speaks only for companies that file research spending**: {{RDM.sp500:coverage/all/pct|pct}} of the S&P 500's member months and {{RDM.sp400:coverage/all/pct|pct}} of the S&P 400's. A company that files none has no value, and is not read as zero. So "low" means a company that spends little, and nothing is said of the rest. The lab's sectors for technology, health care and industry hold {{count:where the spending is, sp500}} of its values in the S&P 500 and {{count:where the spending is, sp400}} in the S&P 400.

**Why it may have failed.** The papers read give no reason that points one way. The idea is from Chan, Lakonishok and Sougiannis (2001). Hou, Xue and Zhang (2020) find it between the extreme tenths with large companies carrying the weight, {{words:design|0.70 (t 2.75)}} in % a month, and in a regression that weights companies by size, a slope of {{words:design|0.37 (t 2.32)}}. In the first paper's own years the same table has {{words:design|0.47 (t 1.38)}}, which is not significant. The same row has more on both sides: {{paper:Rdm/NYSE-EW}} with every company counted equally, and in the first paper's years a size-weighted slope of {{paper:Rdm/FM-WLS-SS}}. The list's own evidence for both signals is an equal-weighted sort.

{{head:OCFP}}

**Where it differs from the list's code.** Where no cash flow was filed, the code takes income less accruals; here the value is blank. The code keeps banks and insurers; here they have no value, as in the paper. The figures are read as soon as they are public. None of these changes the tier.

{{body:OCFP}}

**In plain words.** WS18-OCFP is not shown. In the S&P 500 its mean rank IC is {{OCFP.sp500:by_horizon/21/ic/mean|+.4f}} and its t {{OCFP.sp500:verdict_at_the_registered_tier/t|+.2f}}, against bars of {{OCFP.sp500:verdict_at_the_registered_tier/students_bar|.2f}} and {{OCFP.sp500:verdict_at_the_registered_tier/noise_bar|.2f}}. In the S&P 400 its mean is {{OCFP.sp400:by_horizon/21/ic/mean|+.4f}}, on the predicted side.
- Of the rows judged by their sign, discovery and the incremental row are not on the predicted side, in both indexes. Validation is, in both.
- The controls skip the fourth quarter on about 84% of name-dates and this entry does not. So its incremental row does not measure the signal alone.
- What this says of the site, in the design's words from before any run: "{{words:design|a null for WS18-OCFP says that a fuller price ratio did not do visibly better than the site's own three. It does not say that the site's factor fails.}}"

**Why it may have failed.** The papers read give no reason that points one way. The idea is from Desai, Rajgopal and Venkatachalam (2004). Hou, Xue and Zhang (2020) find it between the extreme tenths with large companies carrying the weight, {{words:design|0.70 (t 3.14)}} in % a month, and {{words:design|0.57 (t 2.11)}} in the first paper's own years. In a regression that weights companies by size the slope is {{words:design|0.27 (t 2.63)}}. The design found no figure for large stocks alone. It also says, from the program's notes and not from a paper opened for it: "{{words:design|Value measures as a group have been weak since 2007}}". That is a possible reason and no more.

{{head:ALL}}

{{body:ALL}}

**In plain words.** WS18-ALL is not shown. In the S&P 500 its mean rank IC is {{ALL.sp500:by_horizon/21/ic/mean|+.4f}} and its t {{ALL.sp500:verdict_at_the_registered_tier/t|+.2f}}, against tier B's bars of {{ALL.sp500:verdict_at_the_registered_tier/students_bar|.2f}} and {{ALL.sp500:verdict_at_the_registered_tier/noise_bar|.2f}}. In the S&P 400 it is on the predicted side and does not clear both bars at 5%, which a tier B entry must.
- **For most names it is one entry and not the average of two.** A name needs a rank in one of the two to have a value, and most companies file no research spending:

{{table:made of}}

- **Companies that file research spending are over-represented in its top and bottom fifths.** A name with two ranks can reach either end of the scale, and a name with one can reach only half as far, since a blank adds nothing. That follows from the program's one fixed way of averaging. It was not counted here.
- Of the rows judged by their sign, discovery and the incremental row are not on the predicted side, in both indexes. Validation is, in both.
- An average gains only where its members are real, and neither member is shown. So this result says little about combining good signals.

**Why it may have failed.** No paper is needed for the arithmetic above, and none is offered for more.

## Data

### Sources and history

- **Filed figures.** SEC's company facts, free, in the lab's tables of filed figures, each figure by the day it became public. An item is what the company tagged, not a definition.
- **Market values, whose filings stand for a name, and industry codes**: the lab's own tables, free.
- **Returns.** From daily closes of Alpaca's market data, free, through the lab's price door. It refused {{RDM.sp500:names_the_door_refused/no_price_file}} S&P 500 names, each for want of a price file, and {{RDM.sp400:names_the_door_refused/no_price_file}} S&P 400 names.
- **Members.** Each index's members month by month, rebuilt from its change log: {{RDM.sp500:membership_table/member_months|,}} member months in the S&P 500 and {{RDM.sp400:membership_table/member_months|,}} in the S&P 400, over {{RDM.sp500:months/n}} months.
- **Known factors.** The Kenneth French Data Library, free, downloaded {{RDM.sp500:factor_exposure/source/downloaded_nz}}.
- **The tables are the ones in use since 28 Dec 2026**: the six runs were made on 29 Dec 2026, after the returns and the market caps were put right. WS-06 and WS-02 ran before that.

### Coverage by year

A share is of all member months, banks and property companies included (`research/workstreams/ws_18/results/values_only_sp500.json` and `values_only_sp400.json`).

{{table:coverage by year, S&P 500}}

{{table:coverage by year, S&P 400}}

WS18-RDM is thinnest in the first year in both indexes.

### Which sectors file research spending

The share of each sector's member months for which WS18-RDM has a value.

{{table:by sector}}

### Which tag the research spending came from

The first tag is taken where it has a figure in date, and the second only where the first has none. The second leaves out research bought with another company, so the two do not mean quite the same. The share of WS18-RDM's values from each:

{{table:tags}}

### The site's valuation factor: which record

The registry's entries quote report 00's rows of the site's valuation factor for 2021 to 2026, as their drafts did. The lab's own baseline has been made again since, on prices and market caps put right. Both records are given, by ruling F21. They are figures with no verdict, and are not evidence for or against any entry here.

{{table:which record}}

Report 00's are in `research/workstreams/ws-00/results/factor_tables.json`, and the baseline's in `research/workstreams/phase_2/results/returns_baseline_compare.json`. Rulings F7 and F18 ask for certain rows and words to stand beside a clear result. None is clear, so they are not used.

### Known limits

**Five from the review before the runs** (`research/reviews/ws_18/before_the_runs.md`, Section 6). None changes a value against its registered definition.

1. **The first tag is taken even where the second has a newer figure.** WS18-RDM: {{review.first_tag_older_sp500:each/WS18-RDM/values_on_a_figure_older_than_the_second_tags}} of {{review.first_tag_older_sp500:each/WS18-RDM/of_values|,}} values in the S&P 500 and {{review.first_tag_older_sp400:each/WS18-RDM/values_on_a_figure_older_than_the_second_tags}} of {{review.first_tag_older_sp400:each/WS18-RDM/of_values|,}} in the S&P 400. WS18-OCFP: {{review.first_tag_older_sp500:each/WS18-OCFP/values_on_a_figure_older_than_the_second_tags}} of {{review.first_tag_older_sp500:each/WS18-OCFP/of_values|,}} and {{review.first_tag_older_sp400:each/WS18-OCFP/values_on_a_figure_older_than_the_second_tags}} of {{review.first_tag_older_sp400:each/WS18-OCFP/of_values|,}}. It is the registered rule.
2. **A year as filed and twelve months put together can end on the same day**, and the registry's words do not say which is taken. The other reading would change {{review.own_values_sp500:each/WS18-OCFP/values_the_other_reading_of_one_day_two_rows_would_change}} values of WS18-OCFP in the S&P 500 and {{review.own_values_sp400:each/WS18-OCFP/values_the_other_reading_of_one_day_two_rows_would_change}} in the S&P 400, and none of WS18-RDM. Through the ranks it would change {{review.own_values_sp500:each/WS18-ALL/values_the_other_reading_of_one_day_two_rows_would_change|,}} values of WS18-ALL in the S&P 500 and {{review.own_values_sp400:each/WS18-ALL/values_the_other_reading_of_one_day_two_rows_would_change|,}} in the S&P 400. The features and the review's second version read it the same way.
3. **Pieces as first filed.** Twelve months can be a year, a part and an earlier part, each as first filed. So a later restatement of one piece is not in the sum, unless the lab's own check of the pieces blanks it.
4. **A report filed on the scoring day is used**, whatever the hour.
5. **{{count:dated late}} of {{count:figures behind a value}} figures behind a value are dated after their filing day**: {{review.days_sp500:days_from_the_filing_day_to_the_labs_day/1}} in the S&P 500 and {{review.days_sp400:days_from_the_filing_day_to_the_labs_day/1}} in the S&P 400 by one day, one by {{words:check|eight days}} and one by {{words:check|111 days}}. Late, never early.

**The lab's own that touch these entries.** The longer lists are in reports 02b, 02c and 02d.

- **Industry codes** (WS00-L1): {{RDM.sp500:the_labs_tables/0/limit}}. They decide here who is a property trust, a bank or an insurer.
- **The controls skip the fourth quarter.** The lab's own words: {{RDM.sp500:the_labs_tables/1/limit}}.
- **Whose filings a name is handed.** The lab's own words: {{RDM.sp500:the_labs_tables/2/limit}}.
- **Market caps.** The lab's own words: {{RDM.sp500:the_labs_tables/3/limit}}. That is why January 2016 has no value. Over the whole table, both indexes and all its years, {{words:caps|a count filed on the as-of day is used even after the close (1,210 months)}}, and {{words:caps|38,839 months}} on a cover's count have no second count to hold it to.
- **A market value can hold a company just bought** while the twelve months of spending or cash flow do not. The value then reads low for up to a year.
- **A company that gives its research spending once a year** has a figure for part of the year and then none: the lab hands over nothing whose period ended {{words:design|more than 200 days}} before.
- **Twelve months can be put together from pieces that are on two bases.** Where a second version shows it, the figure is blank. Often there is no second version to be held to: for research spending {{words:design|1.6% and 2.5% of the figures put together from pieces}}, and for the cash flow {{words:design|3.6% and 4.3% of the figures put together}} (S&P 500, S&P 400).
- **A figure can be at another scale.** Where one can be shown, it touches {{words:filed|at most 0.16% of member months in any item}}. None was found in research spending; for the cash flow it is {{words:design|10 member months at another scale in the S&P 500, none found in the S&P 400}}.
- **Transition reports are not read** for the filed figures: {{words:filed|0.1% of member months or less for every item}}.
- **Three events stay out of the returns**, Occidental's warrants among them {{words:returns|(3 Aug 2020, about 3.8%)}}, which crosses member holds.
- **{{RDM.sp500:names_the_door_refused/no_price_file}} S&P 500 names have no price file**, so they have no return.
- **Whose prices a series holds is checked less firmly before January 2021**: there are no dated company lists for those years, so it rests on the index change log.
- **Known factors**: {{RDM.sp500:factor_exposure/source/known_limit}}.
- By-sector rows are in the harness's reports and are not repeated here.

### What more data would settle

- More months. They come only with time, and they are what an effect of the size expected needs.
- Industry codes with their dates. No free source was found.

Neither is a proposal. When the search may open again is ruling F3's, quoted below.

### Papers cited

No call was made for this report, so no record was looked up for it. "Opened" says what was read, when and for what.

| Paper | Record | What was read |
|---|---|---|
| Chan, Lakonishok and Sougiannis (2001), The Stock Market Valuation of Research and Development Expenditures, *Journal of Finance* | As the registry gives it; not looked up in an index | The full text: opened for the design, 27 Dec 2026 |
| Chen and Zimmermann (2022), Open Source Cross-Sectional Asset Pricing, *Critical Finance Review* | 10.1561/104.00000112, looked up for WS-02's report | The list's table and its code for the signals: opened for the design, at commit `9f05339` |
| Desai, Rajgopal and Venkatachalam (2004), Value-Glamour and Accruals Mispricing: One Anomaly or Two?, *The Accounting Review* | As the registry gives it; not looked up in an index | A text copy, not the published pages: opened for the design |
| Hou, Xue and Zhang (2020), Replicating Anomalies, *Review of Financial Studies* | 10.1093/rfs/hhy131, looked up for WS-02's report | The full text, its tables of anomalies and its definitions: opened for the design |
| McLean and Pontiff (2016), Does Academic Research Destroy Stock Return Predictability?, *Journal of Finance* | 10.1111/jofi.12365, looked up for WS-02's report | The abstract: opened for WS-02's report |

## Ideas not tested and why

None was added, swapped or varied, by ruling F2. One of the three ideas that the search ended with was dropped before registration.

| Idea | Why not |
|---|---|
| WS18-NSI, little net issue of shares over a year | It was never registered. Rulings F15 and F19 dropped it, before any return was read for it. Its value needs two share counts a year apart, and a check of those counts against filings had found {{words:design|four of the S&P 500's ten largest falls}} wrong. Ruling F15 allowed one repair, in two versions, held to the values already checked against filings: {{words:log|version 1 keeps one of the five wrong values and 35 of the 55 right; version 2 keeps the same one and 48}}. The one is FFIN's: its report had already put a later split into its count, and the lab puts that split in again. Under the ruling a version counted only if it blanked all five, so the entry was dropped, and by ruling F2 it was not replaced |
| Another version of an entry: on one quarter's flow, inside sectors, or with a missing figure read as zero | Each is another definition, and ruling F2 allows none |

The ideas weighed before these three were chosen are in `research/plans/next-workstream.md`. None is taken up here.

**The search closes.** Ruling F3: "{{words:log|After these entries the search closes, whatever they show. It opens again only for a new source of data or a longer history, by a new ruling.}}"

## Risks to these conclusions

- **Low power.** This is the main one. With a true rank IC of 0.03 an entry clears its bars {{count:chance at 0.03}} of the time. The table under "What each test could see" has each entry's own.
- **WS18-RDM is singled out after the results.** It has the largest t of the {{count:entries}}, and one of them had to. It is told at more length because it passed one bar of two, and that gives it no standing the others lack.
- **WS18-RDM ranks the stocks partly as the site's valuation factor does**, and that factor had been seen before. The two are {{file.values_only_sp500:alike/WS18-RDM/valuation|+.2f}} alike in the S&P 500 and {{file.values_only_sp400:alike/WS18-RDM/valuation|+.2f}} in the S&P 400, in the median month. The first is over the line that sends an entry back for a ruling. Ruling F18 allowed it, made before any return of it was read.
- **WS18-OCFP is close to rows already seen.** It ranks the stocks {{file.values_only_sp500:alike/WS18-OCFP/valuation|+.2f}} and {{file.values_only_sp400:alike/WS18-OCFP/valuation|+.2f}} like that factor, and {{file.values_only_sp500:alike/WS18-OCFP/SALES_TO_PRICE|+.2f}} like sales to price in the S&P 500, the nearest row. It shares its cash flow with WS02-CFOA and WS02-PACC. Ruling F6 allowed it, made before any value of it was seen.
- **The choice of the ideas.** They were chosen when every row of WS-06 and WS-02 was known. The design says that this could have moved the choice (its Section 9).
- **The entries are not {{count:entries}} separate answers.** WS18-ALL is made of the other two, and both of those have the market value underneath. They rank the S&P 500's stocks {{file.values_only_sp500:alike_among_themselves/WS18-RDM/WS18-OCFP|+.2f}} alike and the S&P 400's {{file.values_only_sp400:alike_among_themselves/WS18-RDM/WS18-OCFP|+.2f}}, in the median month.
- **One stretch of time.** Every entry is measured on the same {{RDM.sp500:by_horizon/21/ic/n_dates}} months, so the results share whatever was unusual about them.
- **Few names.** WS18-RDM ranks {{file.values_only_sp500:coverage/WS18-RDM/names_in_the_middle_month}} names in the S&P 500's middle month and {{file.values_only_sp400:coverage/WS18-RDM/names_in_the_middle_month}} in the S&P 400's. Fewer names make a noisier month.
- **The definitions are not always the papers'.** They read fresher figures than the list does, and ranks count every name in an index equally. A failure here is a failure of these definitions.
- **What was checked.** Before the runs, a session that did not build the features wrote the three signals again from the registry's words (`research/reviews/ws_18/before_the_runs.md`). Every value was the same, {{review.compare_values_sp500:each/WS18-ALL/with_a_value_in_both|,}} of WS18-ALL's in the S&P 500 and {{review.compare_values_sp400:each/WS18-ALL/with_a_value_in_both|,}} in the S&P 400 among them. That review did not check the market values beyond the lab's own table, whose filings a name is handed, or the tier. A red team has read this report: `research/reviews/ws_18_review.md`. What it found is settled where the workstream's log says. The two files on size were made by the session that wrote it.

## Recommendation for production

| Part | Change supported by this evidence | Expected effect | Uncertainty |
|---|---|---|---|
| Screener | None: no signal to add, no weight to change | None | An effect of the size expected before the runs is left possible for all {{count:inside at 0.01, 0.02 and 0.03 everywhere}} |
| Bots | None | None | As above |

Nothing here speaks for or against the site's own valuation factor.
