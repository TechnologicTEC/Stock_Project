# WS-06 hand-over: price-based signals

Written 23 Dec 2026, from 11:52am NZ (from the clock), at the end of the first
session. It replaces the one written at the end of Part 1.

## Where it stands

- **The list is approved**: 13 tests, defined in `CANDIDATES.md`, all to be run
  whatever the first ones show. The owner's rulings are at its top.
- **WS06-REV1M, one-month reversal, is done: not shown.** One run in each index,
  neither stamped. It is not run again.
- **Nothing else is registered, and nothing is pushed.** The next entry waits
  for the owner to see this one, and for the lead's rulings below.
- The program's count of tests goes from 41 to 42 with it.

## WS06-REV1M's result

From `results/WS06-REV1M_sp500.md` and `WS06-REV1M_sp400.md` (and the `.json`
beside each). 99 months in each index: January and February 2016 have no month
to look back on.

| What Section 6.4 asks | It reads |
|---|---|
| The S&P 500's headline clears both bars at 5% | **Not shown**: mean rank IC +0.0152, t 0.85; Student's bar 1.98, noise bar 2.26 |
| The predicted sign in discovery | yes (+0.0222) |
| The predicted sign in validation | **no** (-0.0001) |
| The incremental IC in the predicted direction | yes (+0.0077) |
| The S&P 400 does not reverse | on the predicted side: yes (+0.0052) |
| The FDR step's input | p 0.4652; the step is the lead's |

So it does not meet the rules for promotion: the headline and the validation
sign both fail. Its top fifth is 79% new each month; the harness puts the cost
at 1.90% a year in the S&P 500 and 3.77% in the S&P 400.

**REVIND's definition was committed before this was run** (`ff94a20`), so the
sector-neutral row in these reports changes nothing about it (the owner, 23 Dec).

## What is in the folders

| File | What |
|---|---|
| `CANDIDATES.md` | The list, its definitions and the owner's rulings |
| `candidate_shapes.py`, `results/candidate_shapes_*.json` | History, overlap and turnover of the ideas. No return |
| `rev1m_run.py` | WS06-REV1M's run script. Not run again |
| `results/WS06-REV1M_*` | Its six files |
| `literature/ws-06-additions.md` | Papers beyond the literature report |
| `research/lab/features/ws_06/rev1m.py` | The feature |
| `tests/research/ws_06/` | 24 tests |
| `research/registry/ws_06.yaml` | The entry, with its result |

## What the next session needs first

1. **The owner's word that the next entry may start.**
2. **The lead's rulings on the places below.** Entries 5, 6, 11 and 13 (REVIND,
   INDMOM, LOWIVOL, RESMOM) are not built before it is ruled how a feature gets
   SIC codes and SPY's closes.
3. **The tier of every other entry called A**, checked against Chen and
   Zimmermann's list, with its name there quoted. One that is not on it is tier
   B. A first look at the 2021 paper, not a finished check: the 52-week high
   (High52, likely), return seasonality last year (MomSeasonShort, clear),
   idiosyncratic risk (IdioVol3F, clear), industry momentum (IndMom, clear).
   **Not seen there: total volatility (LOWVOL) and reversal inside an industry
   (REVIND).** Those two may become tier B. Its table comes out of the PDF with
   rows out of line, so read the page itself.

## Where the prompt, the rules, the skill and the code disagree, are unclear or slow a session down

Fixed nowhere. For the lead, with the eight places already waiting (the owner, 23
Dec 2026).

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
   that in mind (the owner, 23 Dec 2026).
3. **The sector-neutral row can show a later entry's answer.** WS06-REV1M's is
   close to what WS06-REVIND asks. Nothing says how an entry close to a row
   already seen is to be registered. Ruled for REVIND; not in general.
4. **Tier A is "published and replicated", and the replications disagree.**
   Ruled by the owner on 23 Dec (Chen and Zimmermann's list decides). It is not yet
   in `PROGRAM.md` or the skill.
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
   this needs a request is unclear. The same for SPY's closes.
8. The French factors have no "day it became public", which every table's date
   must be. A feature cannot use them honestly until that is ruled.

**Small things**

9. The research tests run by hand took 5 minutes 56 seconds with files being
   read beside them. The commit hook's runs of the same tests took 3 minutes 5
   seconds to 4 minutes 4 seconds, all under the five-minute line.
10. `CLAUDE.md` says commit only when the owner asks; `RULES.md` says commit after
    each step. `RULES.md` was followed, on this branch only.
11. The Claude app asks for a Claude line at the end of each commit. The
    project forbids it. The project was followed.
12. `research/requests/` does not exist yet. The first request makes it.
13. One link in the literature report is dead (Moskowitz and Grinblatt, the
    Wharton copy), and it says no paper bears on moving averages for ranking
    stocks. One does (`literature/ws-06-additions.md`).
14. The page reader cannot read a PDF. It saves the file, and the text has to
    be taken out with `pdftotext`. That cost one round of five subagents.

**Seen while the first entry was run**

15. The lead's hand-over says a run takes under five minutes in each index.
    These took about 6 and a half (S&P 500) and 5 and a half (S&P 400).
16. One entry takes five commits by the skill (entry, feature, each index,
    result), each with the hook's three to four minutes. With the runs that is
    about half an hour an entry, so about six hours for the other 12.
17. The skill's template has no field for the definition or the prior evidence.
    `PROGRAM.md` Section 5 asks for the second. Both were added to the entry,
    and the check accepts them.
18. The table of dates whose holds do not overlap names January 2016 as the
    fixed offset's first month. This feature has no value there: its first such
    date is April 2016 at 63 days and July 2016 at 126. The count of dates beside it is right.

## A starter prompt for the next session

```
You are the session for WS-06: price-based signals. Follow research/RULES.md.
Work only in the worktree .claude/worktrees/ws-06-price, on its branch, with
RESEARCH_DATA_ROOT set to the main folder's research/data.

Read research/RULES.md, research/HANDOFF.md, then
research/workstreams/ws_06/HANDOFF.md, the last entry of its LOG.md and
CANDIDATES.md. Read the parts of research/PROGRAM.md that prompt 11.2 lists.
If main has moved, merge main into the branch first: the lead's rulings on the
places in HANDOFF.md reach you that way.

WS06-REV1M is done (not shown) and is never run again.

FIRST, before any entry is registered: check the tier of every other entry that
CANDIDATES.md calls A against Chen and Zimmermann's list, quoting its name
there. One that is not on it is tier B. Where Hou, Xue and Zhang disagree, say
so in the prior evidence. Bring me the table, and which entries the lead's
rulings now allow. Then STOP and wait for my word.

THEN, on my word, the next entry or entries I name, one at a time, each by the
evaluate-factor skill to the letter: register and commit, feature and tests
first, the S&P 500, commit, the S&P 400, commit, the result recorded. No
definition changes. If a run stops, a report is stamped, or a rule can't be
followed as written, stop and bring it to me.

At the end bring HANDOFF.md and LOG.md up to date and stop. No push.
```
