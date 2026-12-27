# WS-18 hand-over: the final three

Written 27 Dec 2026, from 3:45pm NZ (from the clock), at the end of the design session.

## Where it stands

- **The design is written, reviewed and corrected**: `design.md`. The rulings it follows, F1 to F5, are in `LOG.md`, word for word.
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

## What waits, in order

1. **A ruling: may WS18-OCFP be registered?** It is close to three rows already seen: the site's valuation factor, WS02-CFOA and WS02-PACC. If not, it is dropped and not replaced.
2. The returns' second half on `main`, with the seventh build of the market caps and the control table (ruling F4). The split list with stock dividends comes with it, and WS18-NSI needs it.
3. The measures from values alone, by a script whose rule is committed first (design, Section 8): coverage, and how like each entry is to every row already seen. At 0.50 or more an entry goes to the owner.
4. Registration of all four in one commit; the features, test first; `enough_values` in both indexes; the runs, one at a time, the combination last.
5. **After these entries the search closes, whatever they show** (ruling F3).

## For the lead

- **The lab's split list starts in January 2016.** A change in a share count over a year that reaches before it is not safe. WS18-NSI is blank there, which costs about 14 months. Reading the splits of mid-2014 to 2015 from the filings would give
  them back: the lead's choice, before registration only.
- No standing check looks at the change in a share count over a year. The design asks for a short one (Section 8).
- The rulings on wrong cover counts reach the market caps and not the filed counts: a known limit of WS18-NSI.
- `PROGRAM.md` Section 7 has no WS-18.
- `RULES.md` on `lead/returns` is newer than this branch's. Merge `main` once it is there, before anything else is done here.

## Starter prompt for the next session

> You are a workstream session: WS-18, the final three. Follow research/RULES.md. Read research/HANDOFF.md, then this workstream's HANDOFF.md, the last entry of its LOG.md, and its design.md whole. Start only when the returns are on main with the last tables,
> and the ruling on WS18-OCFP is given: record it word for word first. Merge main. Then do Section 8 of the design in its order, up to the registration commit, and stop. Change no definition.
