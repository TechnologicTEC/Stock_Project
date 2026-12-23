# Plan for the Phase 1 report

Written 11 Dec 2026 by the lead session, for the owner's go. This is the PLAN, not
the report. Nothing in it is new: every figure is copied from a record that is
already committed, and names it. The report itself is written only after his
go, and after his answers to the open points in `research/HANDOFF.md`.

## The bottom line the report must say plainly

1. **The Factor Lab is built.** One shared tool: who was in each index each
   month, one door for prices, one door for returns (with the locks in code),
   the feature interface, the harness with its two bars, the registry and the
   gate checks.
2. **The existing composite score is not shown to predict returns. Not in
   2016-2021, and not in 2021-26.**
   - 2016-2021, the one-time test `WS00-H2016` (registry `ws-00.yaml`;
     `results/ws00_h2016.json`): S&P 500 mean rank IC -0.0066, t -0.44, 68
     months; S&P 400 -0.0192, t -1.34, 66 months. Neither clears the
     Student's bar or the noise bar. The registered reading for both: "not
     shown in 2016-2021".
   - 2021-26, the Phase 0 baseline on true members and total returns: S&P
     500 +0.0274, t 1.80; S&P 400 +0.0226, t 1.66 (Phase 0's report); the
     bar is 2.00. No correction measured since moves either across the bar:
     with the fixes of 10 and 11 Dec put on Phase 0's saved panels the
     figures are +0.0275, t 1.81 and +0.0200, t 1.48 (the S&P 400 on 59
     months, one being dropped as the panel is read; without those fixes it
     reads +0.0200, t 1.47 there)
     (`results/spin_off_days_baseline_effect.json`); the corrections of 5 to
     7 Dec, measured then, gave +0.0268, t 1.78 and +0.0207, t 1.53
     (`results/corrections_together_effect.json`).
   - Said with it: the S&P 400's sector-neutral figure of 2016-2021 (t
     -2.06) is a secondary figure with no verdict and gets no follow-up.
3. **What that means for Phase 2.** The workstreams do not start from a
   score that works. They start from a tool that is hard to fool, and from a
   null result that was registered before it was run.
4. **The site should stop calling the score validated** (added 12 Dec 2026,
   the owner's word). It is a production change, and it is his: it is on the
   Phase 4 list (`ws-00.yaml`, `phase_4_list`,
   `the_site_calls_the_score_validated`). The report says it and changes
   nothing of production.

## The owner's go, with three additions (12 Dec 2026)

His words: "The plan: go, with three additions: a plain-language summary at
the top; a section "What the process caught" (the fresh reviewers' two
finds, the single-process smoke, P1-G7 and the noise bar) with the practices
Phase 2 keeps; and in the bottom line, that the site should stop calling the
score validated (a production change for me; on the Phase 4 list)."

1. **A plain-language summary at the top of the report,** before the bottom
   line: what was built, what was found, what it means, in short sentences
   with no jargon, for a reader who will read nothing else.
2. **A section "What the process caught",** between the gate checks and the
   one-time test. Four things, each with what it would have cost and the
   record it is in:
   - the first fresh reviewer's find: the comparability check counted "no
     momentum score at all" where the registered words meant "no
     twelve-month momentum" (10 Dec, the comparison of 17 points);
   - the second fresh reviewer's find: the lock parsed the whole registry
     for every return, about six hours on stage 2's 350,000 returns (10
     Dec, measured at 0.064 s a parse; 7.6 s after the fix);
   - the single-process smoke: stage 2 stopped with an error the smoke could
     not show, because the smoke ran both stages in one process and stage 2
     found what stage 1 had left in memory (10 Dec);
   - gate P1-G7 and the noise bar: the calibration on random features did
     not pass, the cause was studied, and the remedy is the noise bar (P1-G8,
     P1-G9, P1-G10) and dates whose holds do not overlap.
   Then **the practices Phase 2 keeps:** a fresh reader compares the code
   with the registered text before a one-time run; a smoke runs one stage a
   command; a gate that fails stops the work and its cause is studied before
   a remedy; a rule is written and committed before the data it judges is
   read; a result is never written over; tests are run in a command of their
   own and the line is read before a commit.
3. **The bottom line's fourth point,** above.

## The sections of the report

| # | Section | What goes in it | Where the figures come from |
|---|---|---|---|
| 0 | In plain words (added 12 Dec) | What was built, what was found, what it means: short sentences, no jargon | the sections below |
| 1 | Bottom line | The four points above | as above |
| 2 | What was built | Each part of the lab, its file, what it refuses to do, its tests | `research/lab/`, the test count from the run line on the day |
| 3 | The gate checks | P1-G1 to P1-G10 and P1-C1 to P1-C4: what each checks, its registered range, its result. Said plainly: P1-G7 did NOT pass (the bar lets too much noise through at long holds), what was found to be the cause, and the remedy (the noise bar, P1-G8; dates whose holds do not overlap) | `research/registry/phase-1.yaml`, `results/gate_checks.json`, `p1g8_placebo_bar.json`, `p1c4_faster_path.json`, `p1g9_row_bars.json`, `p1g10_tier_b_bar.json` |
| 3a | What the process caught (added 12 Dec) | The fresh reviewers' two finds, the single-process smoke, P1-G7 and the noise bar; the practices Phase 2 keeps | `research/CHANGELOG.md`, 8 and 10 Dec; `research/registry/ws-00-archive.yaml` |
| 4 | The one-time test | `WS00-H2016` as registered and as run: the gates, the verdict's words fixed before the run, the result, the secondary figures with no verdict, the first attempt that stopped with an error and what was done | `ws-00.yaml`, `registry/ws-00-archive.yaml`, `results/ws00_h2016.json` |
| 5 | The data | What the price series needed: the identity rule, the split lists, the spin-offs in no list, the doubled dividends, another company's dividends, the two companies that shared a ticker. For each: how many, what it touched, what was fixed | the changelog entries of 7 to 11 Dec and their result files |
| 6 | Known limits | Every limit recorded, in one table: what, how big, why it was left | the changelog; `ws-00.yaml` |
| 7 | What was found after the test | The differences the data check showed in 2016-2021, sorted; that the result stands as recorded, with the data it ran on | `results/data_check_2016_2021_sort.json` and after |
| 8 | The evaluation protocol, frozen | Section 6 of `PROGRAM.md` as it will stand for Phase 2 (below) | `PROGRAM.md`, the registry's decisions |
| 9 | For Phase 2 | The `evaluate-factor` skill, the refreshed kickoff prompt, the literature reports (below) | `research/literature/` |
| 10 | The Phase 4 list | Every production item found on the way, none of them changed | `ws-00.yaml`, `phase_4_list` |
| 11 | Numbers check | A script that holds each figure quoted in the report to its result file, as Phase 0's does | to be written with the report |

## Three things the report must carry (his words of 11 Dec)

### 1. The `evaluate-factor` skill

A project skill made with `skill-creator`, shown to the owner BEFORE it is saved
(`PROGRAM.md`, Section 9A.1). It turns the frozen Section 6 into steps a
workstream session follows the same way every time. Proposed contents:

- Start from `research/RULES.md`. Register the hypothesis and its predicted
  sign in the workstream's registry file before any result is computed.
- Build the feature through the lab's feature interface. Never read a price,
  a filing or a return any other way.
- Run `research.lab.harness.evaluate` on both indexes, on discovery and
  validation months only. The lockbox is refused in code.
- Read the verdict as the harness gives it: BOTH BARS (the exact Student's
  bar and the noise bar). A row with no noise bar has no verdict.
- Report every variant tried, the failures included. Keep the negative
  results.
- The identity rule: a price series is a company's only while SEC's dated
  lists carry its number under the ticker; a name is never guessed.

### 2. Freezing `PROGRAM.md` Section 6

Section 6 says it is "frozen once Phase 1 ends". Before it is frozen, what
Phase 1 decided has to be written into it, each with its date and source, so
that the frozen text is the rule the harness enforces:

- Both bars for every verdict (8 Dec; gate P1-G8).
- A hold longer than a month is judged only on dates whose holds do not
  overlap, on the fixed offset; 252 trading days is figures only (8 Dec).
- The costs a side: 10 basis points for the S&P 500, 20 for the S&P 400
  with 10 beside it (7 Dec).
- Which rows carry a verdict (11 Dec; gate P1-G9), and the three points of
  that night that are still his: the verdicts at 63 and 126 trading days,
  Tier B's 0.5% bar, and whether a split row is held to a sign or to a bar.
  SETTLED BY HIM ON 12 DEC 2026: the verdicts at 63 and 126 trading days
  stay; Tier B's 0.5% bar is built on 20,000 noise features (gate P1-G10);
  a row Section 6.4 judges by its sign is judged by its sign, its noise bar
  shown beside it with no verdict from it; where the section asks for a
  bar, both bars.
- Section 6.3: the lock on 2016-2021 is lifted, with `WS00-H2016`'s result
  recorded; the lockbox stays locked until Phase 3.
- The materiality rule for data faults found during Phase 2 (10 Dec).

The lead drafts the new text; the owner approves it in writing, as Section 6
itself requires; a note goes in the changelog.

### 3. The wave kickoff prompt (Section 11.2), refreshed

Today's prompt tells a workstream session to read `PROGRAM.md` in full and
still carries the old lock. The refreshed prompt:

- starts from `research/RULES.md` and `research/HANDOFF.md`, not from a
  full read of the long files;
- states the harness's both-bars rule and the identity rule in two
  sentences each;
- names the literature report for the workstream BY FILE, for example
  `research/literature/ws-06-price.md` for WS-06 and
  `research/literature/methods.md` for every session (the folder holds one
  report for each of WS-01 to WS-15 and the methods report);
- says the lock on 2016-2021 is lifted and the lockbox is not;
- keeps the rest: register first, both indexes, record every variant,
  write the findings in the Section 8 template, a request file for any
  harness change.

## What the lead needs from the owner before writing the report

The open points in `research/HANDOFF.md`, "For the owner, open". In short: the
nine Alpaca calls for the closes of GE's day and the seven spin-offs; his
word on DOC, CADE and COR (another company's dividends), on MAC's dividend,
on SVC and on the level check's rule for a name with two days; and the
three points of (e).

## The order of work, after his go

1. Carry out his answers to the open points (each recorded before it is
   made), so that the report describes the data as it finally stands.
2. Draft Section 6's new text and the refreshed prompt 11.2; bring both to
   him.
3. Write `research/reports/01-factor-lab.md` in the sections above, with its
   numbers check.
4. Propose the `evaluate-factor` skill to him; save it only on his word.
5. At the merge, his: the lock's words in `CLAUDE.md` (also `PROGRAM.md`
   Section 6.3, prompt 11.2 and the red team's checklist); the branch is
   tagged locally `research/phase-1-archive` before it is squashed, and the
   tag is never pushed.

After these, data clean-up for Phase 1 stops: anything found later goes
through the materiality rule during Phase 2.
