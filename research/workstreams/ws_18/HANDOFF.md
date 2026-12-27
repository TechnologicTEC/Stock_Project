# WS-18 hand-over: the final three

Written 27 Dec 2026, from 3:52pm NZ, and brought up to date from 4:00pm (from the clock), after rulings F6 to F11. It replaces the one of 3:45pm.

## Where it stands

- **The design is written, reviewed, and in line with rulings F1 to F11**: `design.md`. The rulings are in `LOG.md`, word for word.
- **No ruling is waited for.** WS18-OCFP may be registered (F6).
- **Nothing is registered, built or run.** `registry/ws_18.yaml` does not exist: the draft entries are text inside the design. No return was worked out, the data folder was not opened, and nothing
  in `research/lab` was changed.
- Branch `research/ws-18-final-three`, from `4d43c77`. Nothing is pushed.

## The three, in short

| Entry | Value, so that higher is predicted to do better | Tier | Who has no value |
|---|---|---|---|
| WS18-NSI | The fall in the filed share count over a year, splits taken out | A | Property trusts; a count that more than doubled or halved; everything before about March 2017 |
| WS18-RDM | Twelve months of research spending over the market value | A | The 68.6% and 73.3% of member months with no such line; property trusts |
| WS18-OCFP | Twelve months of operating cash flow over the market value | A | Banks, insurers and property companies |
| WS18-ALL | The average of the three's ranks | B | A name with fewer than two of the three |

- Expected size 0.01 each, 0.015 for the combination. **"Not shown" is the likeliest result for all four.**
- Research spending's figure, which the planning note could not confirm, is confirmed: 0.70% a month, t 2.75 (Hou, Xue and Zhang 2020, Table 3).

## What comes next, in order

1. **Wait for `main`** (F4): the returns' second half, with the seventh build of the market caps and the control table. The split list with stock dividends comes with it, and WS18-NSI needs it. Then merge `main` here.
2. **The check of the change in a share count** (F9): the twenty values farthest from zero that pass the size rule, in each index, held to the filings on disk, by a rule committed first. The size rule is not moved. More than five wrong in either index: back for a ruling.
   **It counts only if at least fifteen of the twenty in each index can be held to a filing** (F11). If fewer can, the missing filings go in a request with their exact count, and nothing is registered until they are read or a ruling is given. The twenty drawn do not change.
3. **The measures from values alone**, by a rule committed first: coverage, and how like each entry is to every row already seen, the sign left out, in each index.

   | Entry | The line | At or over it, with any row, in either index |
   |---|---|---|
   | WS18-NSI, WS18-RDM | 0.50 (F10) | Goes to the owner before registration |
   | WS18-OCFP | 0.80 (F6) | Dropped, and not replaced. Under it with every row: goes ahead without another ruling |

4. Registration of all four in one commit; the features, test first; `enough_values` in both indexes; the runs, one at a time, the combination last.
5. **A clear result for WS18-OCFP is always reported with the site's valuation factor, WS02-CFOA and WS02-PACC beside it, and with the words that two of them already leaned the same way** (F7).
6. **After these entries the search closes, whatever they show** (F3).

## For the lead

- **The lab's split list starts in January 2016**, so a change in a share count over a year that reaches before it is not safe. The splits of 2014 and 2015 are not pulled or read (F8). WS18-NSI is blank there and has about 87 months.
- The rulings on wrong cover counts reach the market caps and not the filed counts: a known limit of WS18-NSI.
- `PROGRAM.md` Section 7 has no WS-18.
- `RULES.md` on `lead/returns` is newer than this branch's.

## Starter prompt for the next session

> You are a workstream session: WS-18, the final three. Follow research/RULES.md. Read research/HANDOFF.md, then this workstream's HANDOFF.md, its LOG.md and its design.md whole. Start only when the returns are on main with the last tables. Merge main.
> Then do Section 8 of the design in its order, the check of the share counts first, up to the registration commit, and stop. Change no definition and no line. Read no return.
