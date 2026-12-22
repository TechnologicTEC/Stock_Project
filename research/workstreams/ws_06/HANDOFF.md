# WS-06 hand-over: price-based signals

Written 23 Dec 2026, 11:09am NZ (from the clock), at the end of Part 1. It is
brought up to date when Part 2 is done.

## Where it stands

- **Part 1 is done: the list of proposed tests is `CANDIDATES.md`.** 13
  proposed, in order, with the rest and why not. Nothing is registered, no
  feature is built and no return has been read.
- **Waiting on Tane**: his word on the list and on the first entry. The
  proposal is WS06-REV1M, one-month reversal.
- Then Part 2: register that one entry, build it test first, run the S&P 500,
  commit, run the S&P 400, commit, record the result. By the `evaluate-factor`
  skill.

## What is in the folder

| File | What |
|---|---|
| `CANDIDATES.md` | The list, with every definition fixed before any result |
| `candidate_shapes.py` | The months each idea has, how alike they are, how fast they turn over. No return |
| `results/candidate_shapes_sp500.json`, `_sp400.json` | Its results |
| `literature/ws-06-additions.md` | Papers beyond the literature report |

## Where the prompt, the rules, the skill and the code disagree, are unclear or slow a session down

Fixed nowhere. For Tane, with the eight places already waiting.

**Would change how a result reads**

1. **A feature with a minus sign is judged on its wrong end.** The skill and
   the registry allow a predicted sign of -1. The harness does not turn a
   feature round, so its top fifth, the figure over SPY and the turnover would
   be about the stocks predicted to do worst. The skill does not say to write
   a feature so that higher is better. This workstream does.
2. **Ties are broken by ticker.** The quintiles order equal values by name
   (`research/lab/stats.py`, `_groups_on`). For a yes-or-no feature, such as a
   golden cross, the top fifth is then the end of the alphabet. The skill does
   not warn of it. GOLDEN is a distance for this reason. INDMOM has it too: a
   whole industry has one value, so an industry at the edge of the top fifth is
   cut by ticker, and its quintile, top fifth and turnover rows are read with
   that in mind (Tane, 23 Dec 2026).
3. **The sector-neutral row can show a later entry's answer.** WS06-REV1M's
   will nearly be WS06-REVIND's. Nothing says how an entry close to a row
   already seen is to be registered. Here its definition was committed first.
4. **Tier A is "published and replicated", and the replications disagree.**
   Short-term reversal is a clear predictor in Chen and Zimmermann and fails in
   Hou, Xue and Zhang. Nothing says which counts. It is proposed as tier A.
5. **Low-risk papers are about return for the risk taken; the harness ranks
   plain returns.** Low volatility could do what its papers say and read "not
   shown".

**What a feature may read is not written down in one place**

6. A feature is handed split-adjusted closes only: no dividends, volume, or
   opening, high and low prices. The skill and the prompt do not say so. Volume
   is in the raw files and does not reach a feature.
7. The lab's source hands a feature no sector and no SIC code (the profile is
   blank). A feature that needs one has to be passed the lab's own universe
   table as a panel table. The rules speak of tables as "new data", so whether
   this needs a request is unclear. The same for SPY's closes. Entries 5, 6, 11
   and 13 turn on it.
8. The French factors have no "day it became public", which every table's date
   must be. A feature cannot use them honestly until that is ruled. This is why
   WS06-RESMOM takes out SPY alone.

**Small things**

9. The research tests run by hand took 5 minutes 56 seconds (10:51am to
   10:57am), with files being read beside them. The commit hook's run of the
   same tests took 3 minutes 24 seconds. The five-minute line is for the hook.
10. `CLAUDE.md` says commit only when Tane asks; `RULES.md` says commit after
    each step. `RULES.md` was followed, on this branch only.
11. The Claude app asks for a Claude line at the end of each commit. The
    project forbids it. The project was followed.
12. `research/requests/` does not exist yet. The first request makes it.
13. One link in the literature report is dead (Moskowitz and Grinblatt, the
    Wharton copy), and it says no paper bears on moving averages for ranking
    stocks. One does (`literature/ws-06-additions.md`).
14. The page reader cannot read a PDF. It saves the file, and the text has to
    be taken out with `pdftotext`. That cost one round of five subagents.
