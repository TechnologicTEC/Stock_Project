# WS-02 hand-over: quality and profitability

Written 24 Dec 2026, from 3:40pm NZ (from the clock), at the end of part 2.

## Where it stands

- **The seven entries and `WS02-ALL` are registered** in one commit (`8d8262a`, `research/registry/ws_02.yaml`),
  before any feature was built. The program's count of tests is 62.
- **All eight features are built** (`045564b`, `research/lab/features/ws_02/`), tests first.
- **Every value is the list's own, to the last digit**, in both indexes.
- **Every entry and the combination give enough values** in both indexes: 20 names in 101 of 101 months.
- **Nothing has been through the harness and no return was read.** Nothing is pushed.
- **It stops here.** Another session checks the lab's tables and these features before the first run.

## The figures

Results are in `results/`. S&P 500 / S&P 400.

| | Names with a value, all months | Names in the middle month |
|---|---|---|
| WS02-GPA | 25,071 / 20,400 | 264 / 202 |
| WS02-NOA | 35,519 / 25,849 | 357 / 259 |
| WS02-INVCH | 28,965 / 21,240 | 287 / 210 |
| WS02-PACC | 37,649 / 27,629 | 386 / 277 |
| WS02-ACCR | 22,735 / 17,721 | 217 / 174 |
| WS02-CFOA | 38,370 / 28,242 | 393 / 283 |
| WS02-DGPA | 23,891 / 19,600 | 248 / 194 |
| WS02-ALL | 35,096 / 25,945 | 357 / 261 |

Of 50,953 and 40,400 member months (`features_match_*.json`, `enough_values_*.json`). The middle month's names are those of
`candidate_values_*.json` for each of the seven.

**How many names have four of the seven**, which is what `WS02-ALL` needs (`names_with_four_*.json`):

| Year | Names a month | The fewest in a month | % of those not financial | % of all members |
|---|---|---|---|---|
| 2016 | 328.8 / 250.4 | 308 / 239 | 80.3 / 82.6 | 65.2 / 62.6 |
| 2017 | 318.8 / 238.2 | 282 / 223 | 79.0 / 78.5 | 63.1 / 59.6 |
| 2018 | 312.5 / 229.2 | 294 / 214 | 78.1 / 76.1 | 61.9 / 57.3 |
| 2019 | 336.0 / 245.4 | 299 / 218 | 83.5 / 81.7 | 66.5 / 61.4 |
| 2020 | 361.2 / 264.3 | 346 / 252 | 88.9 / 88.6 | 71.5 / 66.1 |
| 2021 | 366.7 / 264.5 | 356 / 258 | 89.5 / 88.7 | 72.6 / 66.1 |
| 2022 | 369.3 / 273.8 | 358 / 267 | 90.9 / 89.7 | 73.3 / 68.4 |
| 2023 | 372.8 / 279.8 | 360 / 272 | 91.7 / 90.0 | 74.1 / 70.0 |
| 2024, five months | 380.4 / 279.2 | 374 / 271 | 93.4 / 90.7 | 75.6 / 69.8 |
| The window | 347.5 / 256.9 | 282 / 214 | 85.7 / 84.8 | 68.9 / 64.2 |

All seven are there for 25.0% and 29.2% of the names that are not financial.

## For the lead

1. **A rule for `RULES.md`** (project decision, 24 Dec 2026), for "How a tier is read off the list". In its own words:
   "A yearly definition read on the last twelve months, by the day they became public, keeps the list's rating: the
   formula and the span are the same, and only how soon it is read differs. A version on one quarter's flow is another
   definition. Each entry says this."
2. **NOA and INVCH are WS-02's and not WS-07's** (project decision, 24 Dec 2026): net operating assets, and the change in
   inventory. WS-07 is to be told before it draws up its list.
3. The hook's time at `045564b` was 299 seconds, under the line of five minutes by a second, with one session
   working. It ran 3,128 tests, 185 of them new.

## What the checking session may want to know

- **What the match does not show.** Both sides read the lab's helper (`research/lab/features/filed.py`), so a mistake in it, or in the
  table, would be in both. Written apart: everything after it.
- **Equal inputs, equal values.** The tests hold it to the last digit: for two equal companies, for one 3, 7 or 11 times the size with
  the same proportions, for the same total made of other parts, and for a place in the combination. On the lab's own data it was held for
  names of one company in the S&P 500 (386 cases, a case being one company in one month; GOOG and GOOGL among them). **The S&P 400 has no such pair, so there it shows nothing.**
- **ACCR has fewer values than its text might suggest.** The lab never lets a blank for long-term debt falling due be zero where the company files
  short-term borrowings (`research/lab/filed_figures.py`, line 149). The value is then blank, as the entry says.
- "Before" is the lab's: the same tag, within nine days of a year. The figures a year before are not held to one another's day.
- The entries say that the profitability factor was "not shown" in both periods, as decided. The registry records its results as figures with no verdict,
  so each entry says that too, and that they are not evidence for or against it.
- The features read `filed_figures`, `filed_for` and `sic_codes`. `market_caps` is asked for too and none reads it: the lab asks for the three
  company tables together.

## What comes after the check

1. Write and commit the run script (`research/workstreams/ws_06/run_entry.py` is the pattern), with the tables of `combined.TABLES`.
2. Run one entry at a time in the list's order, the S&P 500 before the S&P 400, each run's files committed before the next. `WS02-ALL` last.
3. If a feature is changed by the check, `features_match` and `enough_values` are run again on the new commit: rename the earlier files (`_run1`) first.
4. The findings report owes: coverage by year (GPA, DGPA), the share of `short_term_investments` from each tag (NOA), and beside each incremental row
   that the controls skip the fourth quarter and these figures do not.

`features_match` takes 2 min 17 s and 2 min 6 s, one index after the other. `enough_values` takes 7 min 48 s with both side by side, and leaves
about 3 GB of this PC's memory free: run nothing beside it.

## Starter prompt for the next session

> You check WS-02 before its first run. Follow research/RULES.md. Read research/HANDOFF.md with its section for WS-02, and
> research/workstreams/ws_02/HANDOFF.md, CANDIDATES.md and the last entry of LOG.md. Check the lab's tables the features read
> (filed_figures, filed_for, sic_codes) and the eight features on branch research/ws-02-quality against
> research/registry/ws_02.yaml. Write your own version of each definition from the registry's words, before you read the features' code, and
> compare it name by name in both indexes. Run nothing through the harness, read no return, change no feature. Report what you find. No push.
