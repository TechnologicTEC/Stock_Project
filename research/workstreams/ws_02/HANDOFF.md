# WS-02 hand-over: quality and profitability

Written 24 Dec 2026, from 1:30pm NZ (from the clock), at the end of part 1.

## Where it stands

- **The list of candidates is drawn up and waits for rulings**: `CANDIDATES.md`. Seven ideas are
  proposed, with `WS02-ALL`.
- **Nothing is registered, no feature is built, nothing has been through the harness and no return was read.** No
  data source was called for data. Nothing is pushed.
- Branch `research/ws-02-quality`, from GitHub's `main` at `b012b87`.

## What waits for a ruling

`CANDIDATES.md`, "Open questions", has eight, each with a proposed answer. Two decide whether anything else can start:
- **Number 4**, whether to wait for cash-based operating profit. A yes means the lead adds lines to the lab's
  table first, and the list is then drawn up again: it would push CFOA out.
- **Number 2**, the three close relatives of the seen factor.

## What the next session does, once the list is ruled on

1. Write the rulings into `CANDIDATES.md` under a dated heading. No definition is reworded.
2. Register every approved entry and `WS02-ALL` in one commit, `research/registry/ws_02.yaml`, seeds from 2,000,001.
3. Build the features in `research/lab/features/ws_02/`, tests first, and `combined.py`. Hold each feature's values to `candidate_values.py`'s,
   as WS-06 did (`features_match.py`): the two are written apart and must agree.
4. Each reads `filed_figures`, `filed_for` and `sic_codes`. None of the seven reads `market_caps`, but
   the skill says to ask for the three company tables together.
5. Show enough values in both indexes, commit, then run one entry at a time.

## Good to know

- `candidate_values.py` took 2 min 49 s and 3 min 8 s, `facts_on_disk.py` 1 min 15 s. The slow step is the lab's helper sorting the whole table each
  month. A worker is handed only the rows it can use, and its first month is made from the whole table too, to show that nothing changes.
- A blank's zero is for the cash flow's own period end. The year before is then read as zero too: a choice of this list.
- The list's code and its words differ in several places that matter here: `literature/ws-02-additions.md`.
- `NOA`'s minority interest is not added where the equity is already the whole group's.

## Starter prompt for the next session

> You are the session for WS-02: quality and profitability, part 2. Follow research/RULES.md. Read
> research/HANDOFF.md with its section for WS-02, research/workstreams/ws_02/HANDOFF.md,
> CANDIDATES.md and the last entry of LOG.md there, and the evaluate-factor skill. Work in the
> worktree .claude/worktrees/ws-02-quality on branch research/ws-02-quality. The rulings on the list
> are: (the owner's words). Write them into CANDIDATES.md, register the approved entries and WS02-ALL in
> one commit, build the features tests first, hold their values to candidate_values.py's, and show
> enough values in both indexes. Then stop before the first run. No push.
