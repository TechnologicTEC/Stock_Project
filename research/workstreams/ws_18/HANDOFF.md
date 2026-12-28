# WS-18 hand-over: the final three, of which two are left

Written 29 Dec 2026, from 9:30am NZ (from the clock). It replaces the one of 10:35pm on 28 Dec.

## Where it stands: stopped before registration, by ruling F10

- **WS18-NSI is dropped, by ruling F15.** Neither version of the condition blanks all five wrong values: both keep FFIN. It is not replaced (F2), and the second check was not made again, since F16 asks for it with the version chosen and there is none.
- **WS18-RDM is over its line.** It and the site's valuation factor rank the S&P 500 **0.5104** alike in the middle month, where the line is 0.50. In the S&P 400 it is 0.4561. By ruling F10 it goes to the owner before registration.
- **WS18-OCFP is under its line of 0.80 with all 28 rows already seen, in both indexes.** The nearest is price to sales, 0.6344 and 0.5607.
- Both have enough values: 20 names or more in 100 of the 101 months, in both indexes.
- **Nothing is registered, built or run.** `registry/ws_18.yaml` does not exist, and the program's count of tests is still 62. No return was read, no IC worked out, no call made, nothing pushed.
- `main` is still at `c975192`, which the branch holds. The rulings F1 to F17 are in `LOG.md`, the design in `design.md`.

## The ruling that is waited for

**May WS18-RDM be registered, at 0.5104 with the site's valuation factor in the S&P 500?** What bears on it:

- The line was set before the figure was seen, and is over by 0.0104. It was read before rounding.
- Every other row is far under it. The next in the S&P 500 is WS06-STEADY at -0.237, and in the S&P 400 WS02-PACC at 0.271. The factor's own three ratios are at 0.155 to 0.214 and 0.039 to 0.247. Why the factor is so much nearer than its parts was not measured. One difference is known: the site
  scores a ratio on its sector's own scale, and the parts here are plain ratios.
- WS18-OCFP is 0.527 and 0.477 alike with the same factor, and goes ahead under the line that ruling F6 gave it.
- That factor's row has been seen, and leans the predicted way in both periods and both indexes, with no verdict (the design, Section 5). So a clear result for WS18-RDM could be partly one already glimpsed.
- **If it is dropped, one entry is left, and ruling F17 says to stop.** Then WS18-OCFP needs a word of its own, and there is nothing to combine.

**One reading to strike if it is wrong.** WS18-NSI's drop turns on FFIN alone. Its report of 30 April 2019 had already restated the count and the average for a two for one split that took effect on 4 June, so the report bears its count out, and the lab then puts the split in again. The rule, committed before anything
was measured, takes the average as the report gives it and puts in only splits in effect by the count's day. **The ruling does not say what is done where the average already holds a later split.** Were it taken out, FFIN's value would be blank. That was not measured on the sixty. Nothing is changed without a ruling.

## What was measured of WS18-NSI (rulings F15, 29 Dec 2026)

| | Of the five wrong, kept | Of the fifty-five right, kept | Of all its values, blanked: S&P 500, S&P 400 |
|---|---|---|---|
| Version 1 | 1 (FFIN) | 35 | 2.30%, 3.19% |
| Version 2 | 1 (FFIN) | 48 | 1.26%, 1.96% |

- By name, year and sign: the design's Section 12, `results/count_averages_sixty.json` and `results/count_averages_blanks_*.json`.
- Of 48,213 cover counts and 32,738 balance sheet counts, 1,851 and 1,243 have no average in their report, and stand (`results/count_averages.json`; a count is there once for each key).
- The tables are in the data folder, `panels/ws_18/`: `count_averages.parquet` and `nsi_rows_<index>.parquet`, each held to its hash by a result. No entry that is left reads them.

## What was measured of the two (`results/values_only_sp500.json`, `_sp400.json`, `_follows.json`)

| | WS18-RDM, S&P 500 / S&P 400 | WS18-OCFP, S&P 500 / S&P 400 |
|---|---|---|
| Member months with a value | 30.2% / 26.2% | 73.0% / 68.8% |
| In 2016, and in 2024 | 25.3%, 36.0% / 22.5%, 29.7% | 66.7%, 78.4% / 62.4%, 73.5% |
| Names in the middle month | 149 / 101 | 381 / 281 |
| First month | February 2016 | February 2016 |

- The two rank the stocks 0.265 and 0.205 alike. That decides nothing.
- WS18-RDM's values come from the first tag in 88.8% and 96.3%, and from the second in the rest. The findings report gives this.
- WS18-ALL, of the two, has a value in 74.0% and 70.0% of member months.
- The draft of WS18-RDM says that 31.4% and 26.7% "have a figure". That is before property trusts and names with no market cap are left out. Its place for coverage takes the 30.2% and 26.2%.
- The tables were those now on `main`, named by their hashes in each file.

## What comes next, in order

1. **The ruling on WS18-RDM**, recorded word for word before anything is done under it.
2. **If it may be registered**: the registration, in one commit, from the drafts of the design's Section 6, which are of WS18-RDM, WS18-OCFP and WS18-ALL. Only the date, the session and the places marked `<...>` are filled in, from the result files above, with the ruling given for WS18-RDM. The seeds stay 18000002 to
   18000004. The count of tests becomes 65.
3. **Then a session of its own builds the features, test first, and runs nothing.** After it: `enough_values` in both indexes, and the runs one at a time, the combination last.
4. A clear result for WS18-OCFP is always reported with its three rows beside it, and with the words that two of them already leaned the same way (F7). After these entries the search closes, whatever they show (F3).

## For the lead

- The ruling, above.
- `PROGRAM.md` Section 7 has no WS-18.
- The branch holds one file outside a workstream's own paths, the pull's manifest under `research/data/raw/`. Ruling F14 allows it.
- **The lab's table of filed figures dates one report by a list that has changed since.** The table was made on 24 Dec 2026 and the older filing lists were fetched on 25 Dec. They give Salesforce's report filed on 1 June 2020 (0001108524-22-000007) an acceptance day of 24 February 2022, so a table made again today would date its
  figures 20 months later. It is the only such report among the share counts from 2016 on. Other items were not looked at, and nothing was changed.
- FFIN's fault, a count restated before its split took effect and scaled once more by the lab, is as it was. It touches the filed counts of any entry that reads a change in them.

## Starter prompt for the next session

> You are a workstream session: WS-18, the final three. Follow research/RULES.md. Work in the worktree of branch research/ws-18-final-three; its working copy should be clean. Start only when a ruling on WS18-RDM is given with this prompt; if there is none, stop and say so. Set RESEARCH_DATA_ROOT to the main folder's research/data.
> Merge main if it has moved. Read research/HANDOFF.md, then this workstream's HANDOFF.md, LOG.md and design.md whole. Record the ruling first, word for word, in this workstream's log.
> If WS18-RDM may be registered: do step 2 of "What comes next" in this hand-over. Copy the draft entries into research/registry/ws_18.yaml, fill in only the date, the session and the places marked <...>, each figure copied from its result file, and commit all three together. Show that the registry check passes and that the count of tests is 65.
> If it may not: one entry is left. Stop, unless the ruling says what is done with it.
> Then bring the records up to date, with a starter prompt for the session after, which builds the features test first and runs nothing. Read no return and work out no IC. Make no call, build no feature file, run no entry and push nothing.
