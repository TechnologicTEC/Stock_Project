# WS-18 hand-over: the final three, of which two are left, registered and built

Written 29 Dec 2026, from 10:16am NZ (from the clock). It replaces the one of 9:30am that day.

## Where it stands: registered, built, held to the measured values. Nothing is run

- **WS18-RDM, WS18-OCFP and WS18-ALL are registered** (`research/registry/ws_18.yaml`, `5186965`), in one commit, before any feature file existed. The registry check names no problem. **The program's count of tests is 65**: 41 of WS-00's, 13 of WS-06's, 8 of WS-02's and these 3.
- **Their features are built, test first** (`research/lab/features/ws_18/`, `a5efc8a`).
- **They give the values that were measured before registration.** In all 50,953 member months of the S&P 500 and 40,400 of the S&P 400, for both entries and the combination, every value is the same to the last digit. None differs (`results/features_match_sp500.json`, `_sp400.json`).
- **Enough values**: each of the three has 20 names or more in 100 of the 101 months, in both indexes (`results/enough_values_sp500.json`, `_sp400.json`). None is taken out.
- **The run scripts are written and not run**: `rdm_run.py`, `ocfp_run.py`, `all_run.py`.
- No return was read, no IC worked out, no entry or gate run, no call made, nothing pushed. `main` is at `c975192`, which the branch holds.
- The rulings F1 to F20 are in `LOG.md`, word for word. **Nothing waits for a ruling.**

## What must be said beside a result, whatever later file gives it

- **WS18-RDM (ruling F18).** It is 0.5104 alike with the site's valuation factor in the S&P 500 and 0.4561 in the S&P 400. A clear result for it is always reported with the valuation factor's own rows beside it, with its incremental row, and with the words that the factor already leaned the same way.
- **WS18-OCFP (ruling F7).** A clear result is always reported with three rows beside it, the site's valuation factor, WS02-CFOA and WS02-PACC, and with the words that two of them already leaned the same way. Its incremental row carries the words on the fourth quarter.
- The valuation factor's own rows: 2016 to 2021 +0.0113 (t 0.55) and +0.0068 (t 0.37), 2021 to 2026 +0.0218 (t 1.17) and +0.0249 (t 1.48), S&P 500 then S&P 400. The other two are in the registry entry.
- **The false-discovery step is over 65 tests** (ruling F20). Where ruling L6 says 66, it was written before WS18-NSI was dropped.
- What each result would mean was written before any is seen: the design, Section 7. "Not shown" is the likeliest for all three. After these entries the search closes, whatever they show (F3).

## What was measured of the values (`results/values_only_*.json`, before registration)

| | WS18-RDM, S&P 500 / S&P 400 | WS18-OCFP, S&P 500 / S&P 400 | WS18-ALL, S&P 500 / S&P 400 |
|---|---|---|---|
| Member months with a value | 30.2% / 26.2% | 73.0% / 68.8% | 74.0% / 70.0% |
| Names in the middle month | 149 / 101 | 381 / 281 | 384 / 285 |
| First month | February 2016 | February 2016 | February 2016 |

- WS18-RDM's values come from the first tag in 88.8% and 96.3%, and from the second in the rest. The findings report gives this.
- WS18-NSI stays dropped (ruling F19). What was measured of it is in the design's Section 12.

## How the features were tested

- One test or more for each row of the design's tables for the two (Sections 2, 4 and 5), 36 tests, and 6 for the combination. Every value goes through `tests/research/ws_18/made_up.py`. It makes the value twice, the second time with a report filed the day after the scoring day and with the market caps and codes of the scoring
  days before and after. The two must be equal, and the added rows are shown to matter: on the next scoring day every name's value is another.
- Eight faults were planted one at a time, in memory, and each made a test fail: a later day's market cap, an earlier day's, a name with no code dropped, a blank read as zero, spending below zero kept, the last SIC code left in, a blank filled by the second tag, and a figure over 200 days old. The script that did it is not kept.
- The comparison with the measured values makes them again by `values_only.py`, since the result files hold what was found of the values and not the values. It then shows that they are the ones measured: the same tables by hash, the script, the lab and the engine unchanged, and every count, share and likeness in the file given back.
  **`features_match.py` and `values_only.py` share the lab's own helpers** (`research.lab.features.filed`), so a fault in those would not be seen by it. That is what the checking session is for.

## What comes next, in order

1. **A checking session**, by the prompt below. It reads no return, runs no entry and fixes nothing.
2. What it finds is ruled on, and put right before any run.
3. **The runs, in a session of their own, one at a time**, by the skill's steps 6 to 13: `rdm_run sp500`, its four files committed, `rdm_run sp400`, committed, the result recorded; the same for `ocfp_run`; and `all_run` last, whatever the two show. A report stamped "suspect" stops the work.
4. The findings report, the red team, and the lead's check.

## For the lead

- **The date of Salesforce's report.** The lab's table of filed figures was made on 24 Dec 2026 and the older filing lists were fetched on 25 Dec. They give Salesforce's report filed on 1 June 2020 (0001108524-22-000007) an acceptance day of 24 February 2022, so a table made again today would date its figures 20 months later.
  It is the only such report among the share counts from 2016 on. Other items were not looked at, and nothing was changed.
- **FFIN's fault** (ruling F19): a later split already in a report's count and put in again by the lab. A known limit of the filed share counts. It touches any entry that reads a change in them. Neither entry here reads one.
- **The filed-figures helper stops with a KeyError in one odd month** (`research/lab/features/filed.py`, line 225, in `_with_the_year_before`): one where no name has a figure a year before and some figure had been filed again. An empty list of flags is read there as a choice of no columns. It gives no wrong value, it stops, and no month
  of either index is like that: all 101 went through. Met on made-up filings. Nothing was changed.
- `research/HANDOFF.md` says that the count of tests is 62. It is 65 since `5186965`, and the closing report's false-discovery step takes 65 (F20).
- `PROGRAM.md` Section 7 has no WS-18.
- The branch started from `lead/next-workstream`, so it carries that branch's files: `research/plans/next-workstream*.md`, `next_workstream_*` in `research/workstreams/phase_2/` with their results, one test file, and its lines in `research/LOG.md` and `CHANGELOG.md`. The pull's manifest under `research/data/raw/` is here by ruling F14.
- `enough_values` took 6 minutes 11 seconds and 4 minutes 59 seconds, side by side.

## Starter prompt for the checking session

> You are a checking session for WS-18, the final three. You did not build its features. Follow research/RULES.md. Work in the worktree of branch research/ws-18-final-three; its working copy should be clean. If it is not, stop and say so. Set RESEARCH_DATA_ROOT to the main folder's research/data; no other session may use the data folder meanwhile.
> Read no return, work out no IC, run no entry and no gate, make no call, push nothing and FIX NOTHING: what is wrong is written down and brought for a ruling. Write neutrally, with no names.
> Merge main if it has moved. Read research/HANDOFF.md, then research/workstreams/ws_18/design.md whole, the rulings F1 to F20 in its LOG.md, its HANDOFF.md, and the three entries of research/registry/ws_18.yaml.
> 1. The values, your own way, before you open research/lab/features/ws_18/, research/lab/features/filed.py, or values_only.py and features_match.py of the workstream. From the definitions in the registry and the lab's tables themselves (filed_figures, filed_for, market_caps, sic_codes, as run_settings hands them over), with code that shares nothing with those files, make WS18-RDM, WS18-OCFP and WS18-ALL
> for every member month of both indexes, January 2016 to May 2024. Write down first, and commit, what counts as the same value. Then compare with the features' own values, and name each one that differs, and why.
> 2. The registry entries: held to the design's Section 6 word for word but for the marked places; each figure filled in held to its result file; ruling F18 in WS18-RDM; the seeds, tiers and signs; the count of tests, 65.
> 3. The code: does each feature do what its definition says, and nothing more? Can anything dated after the as-of day reach a value? Is there a row of the design's tables that no test holds, or a test that could not fail? Do the three run scripts hand on only what the skill's lines make?
> 4. By hand: ten values in each index, five of each entry, drawn by a rule committed before the draw, followed from the filed figure and the market cap to the value.
> Write research/reviews/ws_18/before_the_runs.md, with your scripts and results beside it in research/reviews/ws_18/, and tests for the scripts in tests/research/ws_18/. Say what you could not check. Bring WS-18's LOG.md and HANDOFF.md up to date with what you found, and a starter prompt for the session that makes the runs, to be used only when the findings are ruled on. Then stop.
