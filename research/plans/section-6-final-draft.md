# PROGRAM.md Section 6, its final text: a DRAFT for the owner

Written 14 Dec 2026 by the lead session, session C2. THIS IS A DRAFT.
`PROGRAM.md` is not changed, and Section 6 is not frozen. Section 6 says
changes to it "need Delta's written approval and a note in
`research/CHANGELOG.md`". His words for session C2: "Section 6's final text
written as a draft in research/plans/ and NOT saved into PROGRAM.md".

**APPROVED AS WRITTEN AND SAVED** (the owner, 14 Dec 2026, session C3, his
words: "Section 6's draft (research/plans/section-6-final-draft.md):
approved as written, with the five places in the lead's words kept. This
is my written approval, 14 Dec 2026. Save it into PROGRAM.md in one commit
with a changelog note. Section 6 is frozen at Gate 1, at the merge."). The
quoted words below are in `PROGRAM.md` Section 6 as written; the commits
named beside them ("Built in ...") stay here. This file is now a record.

What it adds: his rulings of 14 Dec 2026 on the audit (report 01a) that
belong in the protocol, and what sessions B1, B2 and C1 built from them, so
that the frozen text is the rule the harness enforces. His words of 13 Dec
on the 6.4 sentence: "It is written after the audit, with the audit's
fixes, before the freeze."

How to read it: as the draft of 12 Dec he approved
(`research/plans/section-6-frozen-draft.md`). Each block names the
subsection, says what the text reads today, and gives the words proposed.
Every proposed line names his ruling, in his words, and the commit that
built it. Proposed text uses "Delta", as `PROGRAM.md` does. Where a line goes
beyond a ruling's words, it is marked **(the lead's words)** and listed at
the end, each his to strike. On his approval the lead makes the edits in one
commit with a changelog note. Nothing else of Section 6 changes.

His rulings are in `research/CHANGELOG.md`, 2026-12-14: "SESSION A, 9:07am"
(the rulings), "SESSION B1, 10:05am" (his answers), "SESSION B2, 10:53am",
"SESSION C1, 12:04pm" and "SESSION C2, 3:02pm" (his word on each session's
readings).

## The section's opening line

Today: "Amended on 12 Dec 2026 with what Phase 1 decided ... The section is
frozen at Gate 1, after the audit has checked it. It is not frozen yet."
Proposed, added after it:

> **Amended again with Delta's rulings of 14 Dec 2026 on the audit of
> Phase 1 (report 01a), on his written approval** (`research/CHANGELOG.md`;
> the date of the approval is written when he gives it). Each line added
> names the ruling it comes from.

## 6.1 Setup

No change.

## 6.2 Metrics every report must include

**Item 1, the 7.25%.** Today: "On the real returns of the 31 validation
months, 7.25% of 4,000 sticky noise features clear the Student's bar alone".
Proposed:

> On the real returns of the 31 validation months in the S&P 500, 7.25% of
> 4,000 sticky noise features clear the Student's bar alone ...

(Delta, 14 Dec 2026, 4.11: "the report's sentence names the 7.25% as the S&P
500's measurement"; built for the report's sentence in `6beaf4a`. Carrying
it into this item is **the lead's words**: his ruling named the report.)

**Item 1, the price-only figure.** Proposed, added at the end of item 1:

> Beside the headline every report gives a price-only figure: the rank IC
> at 21 trading days on the same months, names and values, with each return
> read from the split-adjusted closes. A figure, with no bar and no verdict.
> The names its door refused are listed beside it and stop nothing. (Delta,
> 14 Dec 2026, 1.2: "Every report gives a price-only headline beside the
> total-return one: a figure, no verdict. One line in Section 6.2."; his word
> on session C1's reading: "the price-only figure from the split-adjusted
> closes, no bar, the names its door refused listed and stopping nothing:
> stands".)

Built in `e6e905b`.

**Item 9, coverage.** Proposed, added at the end of item 9:

> A feature whose data starts late still runs on every month; months with
> too few names drop out and its coverage says so. Every report also lists
> the names the price door refused, with the reasons. (Delta, 14 Dec 2026,
> 6.2 and 4.6.)

Built in `f53740a` (the months with too few names) and `dd7e7c3` (the names
refused).

## 6.3 Time splits

**Boundaries.** Today the rule ("A month counts in a split only if its
whole holding period ends before the next split starts ...") is read in
`research/lab/calendar.py`. Proposed, added at the end of that bullet:

> For a new feature the rule also sits at the returns door: a return whose
> hold crosses into the next split is refused, with the reason. (Delta, 14
> Dec 2026, 6.3: "The boundary rule sits at the returns door for
> "new_feature": a return whose hold crosses into the next split is
> refused, with the reason.")

Built in `c0530e2`.

**The lockbox.** Proposed, added after the bullet "Lockbox (new features
only)":

> Under "new_feature" any freeze is refused, at the returns door and in the
> harness, until Phase 3 records one in one place, read as the 2016-2021
> lock reads its result. That place is `research/registry/phase-3.yaml`,
> entry `P3-FREEZE`, field `freeze`; nothing is written there before Phase
> 3, and no file under `research/workstreams/` names it. (Delta, 14 Dec
> 2026, 4.1 and 6.7; his word on session B1's first reading: "The freeze's
> one place, research/registry/phase-3.yaml, entry P3-FREEZE, field freeze:
> stands. Add to session C's scans: a scan fails if any file under
> research/workstreams/ names phase-3.yaml or P3-FREEZE.") Recorded for
> Phase 3: the lockbox run needs a code change first (6.10).

Built in `789eecd` (the refusal) and `d558393` (the scan).

## 6.4 Promotion thresholds

**"What the harness refuses, so that no new feature skips the registry".**
Today one sentence of it reads: "A noise seed is refused if the number is
written anywhere else in the registry files, in another entry, in any other
words or in a comment." That rule was changed on 14 Dec. Proposed in that
sentence's place:

> A noise seed is refused if another entry's seed field, or a gate's
> recorded seed, holds the same number; numbers in words, comments, hashes
> and results do not block a seed. A workstream's seed is in its own range:
> `ws_XX.yaml` gives XX,000,001 to XX,999,999, and an entry in a registry
> file whose name gives no range is refused; the lead's files keep their
> seeds as registered. (Delta, 14 Dec 2026: "The seed rule, changed: a
> noise seed is refused if another entry's seed field, or a gate's recorded
> seed, holds the same number. Numbers in words, comments, hashes and
> results no longer block a seed."; 6.15: "The harness refuses a seed
> outside the workstream's range (the file's name gives it)"; his word on
> session B1's third reading: "A registry file named ws_XX.yaml,
> phase-N.yaml or ws-00.yaml, and no other: stands.")

Built in `420af63` and `56bddd0`.

**New bullet, after "What the harness refuses ...": a new feature's run.**
Proposed:

> - **A new feature's run** (Delta, 14 Dec 2026; added on his written
>   approval). Under "new_feature":
>   - its Config is exactly what `research.lab.run_settings` makes: the
>     protocol's months, the four holds, a step of 21, the default minimum
>     of names, and the working copy's own registry folder, control result,
>     SPY closes, factor table, sectors, market caps and loader. Anything
>     else is refused, not stamped (6.2, 4.3, 4.2, 1.3, 6.7);
>   - it runs from a clean working copy, and its report and the report's
>     Markdown name the commit; a run's stamp is not passed by hand (4.4);
>   - one report per entry and index: the harness names the report
>     `<ENTRY-ID>_<index>` and refuses a second run of an entry that has
>     one. A run again is made only on the lead's recorded word, a
>     `runs_again_<date>` line in a lead's registry file (4.5; his choice A).
>     A report stamped "suspect" is recorded as "suspect: with the lead" and
>     cannot be recorded as tested (6.9);
>   - any reason the price door gives for refusing a name, but "no price
>     file", stops the run (4.6);
>   - a value that is not a number, an infinite value or a repeated key is
>     refused (4.12).

Built in `f53740a` (the Config), `7b19d2d` (the clean working copy),
`5dd5c74` and `437878b` (one report per entry), `dd7e7c3` (the names
refused), `49eb3ce` (a value that is not a number).

**"What the incremental IC is measured beyond".** Proposed, added at the end
of that bullet:

> Each report prints the incremental row's coverage (names and months)
> beside the headline's. (Delta, 12 Dec 2026, session 4: "Each report
> prints the incremental row's coverage (names and months) beside the
> headline's"; 13 Dec: "It is written after the audit, with the audit's
> fixes, before the freeze.")

Built on 12 Dec, session 4 (`research/lab/harness.py`, the incremental
row's `measured_on`); the S&P 500 report of `P1-KNOWN-NULL-3` holds it (99
months and 36,230 name-months beside the headline's 101 and 50,493). That
run stopped before the S&P 400 (`research/CHANGELOG.md`, 14 Dec 2026,
session C2, step 7).

**Not in this draft, because it is not settled:** the run of
`P1-KNOWN-NULL-3` found that a new feature's run of the skill, index after
index, is refused at the second index: the first report, written into the
same working copy, leaves it unclean (4.4). Whatever he rules on it may
change the 6.4 bullet "A new feature's run" above.

## 6.5 Data, identity and a result that looks too good

**New bullet, after "The identity rule": the returns door's closes.**
Proposed:

> - **The returns door stays on the fully adjusted closes with the ruled
>   fixes; the events stay the check** (Delta, 14 Dec 2026, 1.1; registry
>   `ws-00.yaml`, a dated line under the decision of 4 Dec). Recorded for
>   Phase 3: a new pull re-bases every adjusted close, so before the
>   lockbox run either the door moves to events or every ruled table is
>   checked again on the new pull.

**"One door".** Today: "Prices come through `research.lab.prices`, returns
through `research.lab.returns`, a run's months, members, sectors and market
caps through `research.lab.run_settings`, and a feature reads only what the
feature interface hands it, cut off at its as-of day." Proposed, added at
the end of that bullet:

> New data comes in as a panel table with a "date" column, the day it
> became public, and a feature reads it only through `view.table`. A
> table's date is a plain calendar date. A feature module never opens a
> file, and a workstream's feature reaches the lab only through
> `research.lab.features`, never Phase 0's code, the engine, `db` or the
> workstreams' scripts. (Delta, 14 Dec 2026, 6.1: "New data comes in as a
> panel table with a "date" column, the day it became public, and a
> feature reads it only through view.table. A feature module never opens a
> file; a scan test fails one that does."; his word on session C1's
> reading 2: "a plain datetime.date; a workstream's feature reaches the lab
> only through research.lab.features, never Phase 0's code, the engine, db
> or the workstreams' scripts: stands".)

Built in `7a05dbf`.

**New bullet, at the end of 6.5: the scans.** Proposed:

> - **Scans in the research tests hold the workstreams' code to these
>   rules,** and the pre-commit hook runs them at every commit. They fail:
>   a feature module that opens a file (6.1); a write into a results folder
>   not through the results door, and a script under
>   `research/workstreams/` with neither the scratch start nor
>   `no_network` (4.7, 1.4); a script that asks the engine for bars outside
>   `no_network` (3.3: "Any script that asks the engine for bars runs
>   inside no_network"); a setting passed by hand in a workstream's own
>   files, `run=`, `settings=` and `dataclasses.replace` among them (6.7,
>   with session B2's additions); a file under `research/workstreams/` that
>   names the freeze. A false alarm is never an exemption: the workstream
>   renames its own code, or brings it to the lead. The scripts that ran
>   before the scans are listed as records as they ran, on lists that only
>   shrink. (Delta, 14 Dec 2026, and his word on session C1's readings 3
>   and 5.)

Built in `7a05dbf`, `63ffd27`, `e0d39ec` and `d558393`.

## The lead's words, each his to strike

1. **6.2, item 1:** "in the S&P 500" after "the 31 validation months". His
   ruling 4.11 named the report's sentence, not Section 6.
2. **The opening line:** the words of the amendment line.
3. **6.3, the lockbox:** "nothing is written there before Phase 3, and no
   file under `research/workstreams/` names it" joins his two words of 14
   Dec into one sentence.
4. **6.4, a new feature's run:** the five points gathered under one bullet;
   each is his ruling, the grouping is the lead's.
5. **6.5, the scans:** a bullet of its own. His rulings name the scans; that
   they belong in Section 6 is the lead's reading, as with "A rule,
   tolerance or sample is written down ..." (from `RULES.md`), which 6.5
   already holds.
6. **Not proposed** (his rulings that are not protocol, left where they
   are): the hook and its four workers (`RULES.md`); one list of where a
   workstream writes (Section 9, 6.5); the skill (6.4, 6.6); the records of
   the gates (3.1 to 3.5); Tier B's registered reason read at promotion
   (the Phase 3 list).
