# ADR-001: How the Factor Lab is built

**Status:** Accepted in outline (storage, libraries, sector source and the two
locks are the owner's decisions of 4 Dec 2026). The share-count rule is still open.
**Date:** 4 Dec 2026
**Deciders:** the owner decides. The lead session proposes and builds.

## Context

Phase 1 builds the one tool every later workstream uses to test an idea. It
must give the same answer to the same question every time, and it must make
the program's rules hard to break by accident.

What shapes the design:

- **Free tiers and one PC.** The research data is on the owner's PC only (719 MB
  raw, 37 MB of panels, measured 4 Dec). Production is read-only for research.
- **Small data.** About 900 names a month for 131 months is about 120,000 rows
  per feature. Daily prices for Phase 0's 1,154 names over about 2,750 trading
  days is about 3 million rows; the names that left in 2016-2020 will add to
  that, and their number is not counted yet.
- **A library already exists.** `research/lab0/` has 21 tested modules from
  Phase 0. Every number in the Phase 0 report rebuilds from it.
- **Two locks must hold in code,** not by good behaviour: the lockbox (June
  2024 on, new features) and the pre-September-2021 lock (until the one-time
  test `WS00-H2016` has a recorded result).
- **Code lives in a working copy; data lives in the main folder.** A working
  copy has no `.env` and no raw data.

## Decision

1. **Storage: Parquet files, read with pandas and pyarrow.**
2. **`lab0` is not edited. `research/lab/` imports what it reuses.**
3. **One path setting** says where the data is. It defaults to the repo's own
   `research/data/` and can point at the main folder's from a working copy.
4. **One door for returns.** Every forward return is handed out by one
   function. Both locks and the boundary rule sit there.
5. **A feature is a pure function** `compute(panel, as_of)` with a label (id,
   workstream, inputs, lag rule, expected sign, paper). It is handed only rows
   dated at or before `as_of`.
6. **One harness,** `evaluate(feature, config)`, writes every Section 6.2
   metric as Markdown and JSON. It takes returns only through the door in 4.
7. **One sector source:** SEC industry codes, mapped once in one tested table.
   The Finnhub buckets are kept only to reproduce platform numbers.
8. **Two market caps, side by side:** Phase 0's (the engine's share count
   however old, split-corrected) for reproducing Phase 0 and for `WS00-H2016`,
   and the new one from a share count dated at the as-of date.

## Options considered

### Storage

| | Parquet + pandas (chosen) | Parquet + DuckDB | Scratch SQLite |
|---|---|---|---|
| Complexity | Low | Medium: a second query language | Medium |
| Cost | Nothing new to install | One new library | Nothing new |
| Fits the data size | Yes: a few million rows | Yes, with room to spare | Slow for whole-column maths |
| Familiarity | Phase 0's panels are already this | New to the repo | Used for the engine's caches |

Pandas is enough at this size and is already how Phase 0 worked. DuckDB earns
its place only if a real query proves slow. That is a later, measured choice.

### Where the locks live

| | In the returns function (chosen) | In the harness only | In a written rule only |
|---|---|---|---|
| Can a workstream get round it by accident? | No: there is no other way to get a return | Yes: by reading the return table directly | Yes |
| Cost | Every return goes through one function | Less code | None |

The owner asked for the harness to enforce the pre-September-2021 rule. Putting it
one level lower, where returns are handed out, enforces it for the harness and
for anything else.

### What to do with `lab0`

| | Import it, leave it alone (chosen) | Move it into `lab/` | Rewrite |
|---|---|---|---|
| Phase 0 numbers still rebuild | Yes, untouched | Only if every Phase 0 script is re-pointed | No |
| Risk | Two folders for a while | A large diff that proves nothing new | High |

### How the pre-September-2021 lock knows the test has run

It reads the `result` field of `WS00-H2016` in `research/registry/ws-00.yaml`.
"not run" means locked. A missing or unreadable entry also means locked. The
registry is the record the owner already uses, so there is no second switch that
can disagree with it.

## Trade-off analysis

- **Simple storage against speed.** Chosen: simple. The largest table fits in
  memory many times over.
- **Strict locks against convenience.** Chosen: strict. A lock that refuses on
  an unreadable registry will sometimes stop honest work. That is the cheaper
  mistake.
- **Keeping Phase 0's market cap beside the new one.** It doubles one column.
  Without it the 2016-2021 test could not run as registered.
- **One sector source.** SEC codes cover names that left before 2021, which
  Finnhub does not without new calls. The cost: SEC codes are coarser, and
  they are today's codes applied to the past (the same limit Phase 0 stated).

## Consequences

- **Easier:** a workstream cannot read the lockbox or the locked years by
  mistake; every result names its inputs; Phase 0 stays reproducible.
- **Harder:** anything that needs a return has to go through the lab. A
  quick look in a notebook is refused. That is intended.
- **To revisit:** DuckDB if a query is slow; folding `lab0` into `lab` once
  Phase 1's gate has passed; the path setting once the branch is merged and
  code and data are in one folder again.

## Still open

1. **The share-count rule** (which filing tags, and how old a count may be).
   Coverage is measured first; the owner picks.
2. **Sectors for the 2016-2021 test.** The owner's lean is Finnhub where held and
   SEC codes elsewhere. He confirms after seeing how often the two disagree.

*Note dated 14 Dec 2026 (the owner's ruling 6.15 on report 01a). This record is
of 4 Dec and is otherwise left as written. Both items above are settled:*
*1. The share-count rule was decided by the owner on 5 Dec 2026
(`research/registry/ws-00.yaml`, `phase_1_decisions`, `share_count_rule`);
when a new level is accepted is rule C (`share_count_candidates.py`). 2. The
sectors for the 2016-2021 test were confirmed by him on 4 Dec 2026, after
the numbers: exactly what the Phase 0 baseline used
(`research/registry/ws-00-archive.yaml`, `WS00-H2016`,
`sector_source_confirmed`). Also, on his ruling 6.3 of 14 Dec: this record
says the boundary rule sits at the returns door; as built it is in the
harness, and it is put at the door for a new feature in a later session
(B1 in `research/HANDOFF.md`).*

*Note dated 14 Dec 2026, session B1 (the owner's ruling 6.3 on report 01a).
The boundary rule now sits at the returns door for "new_feature":
`returns.forward_return` refuses, with the reason, a return whose hold
crosses into the next split (`calendar.crosses_into`, which
`calendar.place` uses too). For the other purposes it is the harness's, in
`calendar.place`, as before. Under "new_feature" the freeze is read from
the one place Phase 3 records it (`locks.FREEZE_RECORD`), never passed by
hand (his ruling 4.1).*

## Action items

The task list is at the end of `research/plans/phase-1-plan.md`.
