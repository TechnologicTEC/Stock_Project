# Report 01c: the delta check (what changed since the audit)

Started 18 Dec 2026, 6:15pm NZ (from the clock), by the lead session, on
the owner's prompt: a check of what changed since the audit of Phase 1 (from
`d4178e3` to now), before the merge. **It finds and reports; it fixes
nothing.** Nothing in the lab, its tests, its tables, its rules, the skill
or production was changed. Production was not read and no outside source
was called. Nothing was registered in the real registry. Nothing below is
acted on until he rules.

It was written as the parts came in and committed after each (parts 4 and
3 in one commit). All five parts are in. They are below in the order they
came in: 5, 4, 3, 2, 1.

## Bottom line

**What holds.**

- **The 2021-26 baseline reproduces exactly at today's code** (part 3):
  2,905 values compared with the saved result and with the audit's
  re-run, and only the commit stamp differs. +0.0275 (t 1.81) and +0.0203
  (t 1.49), as saved.
- **Nothing that worked before 14 Dec now fails or gives another
  number** (part 2): the existing score's path, the lockbox refusal, the
  2016-2021 lock, the results door, and the five ruling tables, which
  were measured column by column (only citations and notes changed).
- **The front door of the rules of 14 Dec holds everywhere it was
  tried** (part 1): 94 of 177 probes refused, among them every way of
  making or changing a Config by hand (25), every other purpose, a
  freeze passed in, a seed outside its range or held by another entry,
  a working copy plain git shows unclean, a value that is plainly not a
  number, and the boundary rule to the day.
- **A workstream that follows prompt 11.2 and the skill to the letter
  gets from its registry entry to its Config with no refusal** (part
  5). The two stoppers the audit found (its 6.4 and 6.6) are closed.
- **His ruling 5 of today holds in the text** (part 4): Section 6
  carries the clean working copy and one report per entry, and nothing
  tells a session to run both indexes in one go.

**What does not.** The rules of 14 Dec hold at the front door and can
be walked round at the side. 83 probes got through, 43 of them where a
rule says the code refuses. Every one was measured on made-up data in a
throwaway repository; no report on real data is touched, and no number
on record changes. Four matter most, because a careful workstream in a
hurry would do three of them without meaning to break a rule:

1. **Run, look, fix, run again** (1.1). A run leaves no trace until its
   report is written under `research/workstreams/` and committed. An
   entry can be evaluated, read and evaluated again, with the feature,
   or its tier and sign, changed in between. "One report per entry" and
   the FDR count rest on this.
2. **Change the settings object** (1.2, 2.1; found by two parts apart).
   `settings.months = settings.months[24:]` before the skill's step 6
   gives a report with a verdict on other months than the protocol's.
   The same for the members, a name's prices, and the names the door
   refused.
3. **Reach the whole panel through the view** (1.3). `view._panel`
   hands a feature rows dated after its as-of day with no error. A
   small leak is not stamped and reads "clears both bars".
4. **Record "tested" on almost any file** (1.6). The registry's check
   accepts a hand-written one-line report, an edited one, one index
   alone, and no report at all for "rejected".

Behind those: the scans read names as written (1.4, 2.3); "clean" is
what git can be told to say (1.5); a workstream's own file named like a
lead's is taken as the lead's (1.7); an uncommitted freeze file opens
the lockbox at the returns door (1.8); and a negative hold at the door
reads a name's last bar (2.2).

**For a workstream's first hour.** Its first script cannot import the
lab when run the way every Phase 1 docstring runs one (5.1). The hook
took 3.9 minutes alone and from 2.9 to 6 minutes with other work on the
PC, against his line of three (H1, 5.2). The one list of where a workstream
writes has no place for the data it pulls or the literature note the
prompt asks for (4.1, 4.2). A report stamped "suspect" can never be
recorded as tested, because nothing clears it (4.8).

**The count.** 57 findings: 14 in part 1, 9 in part 2, none in part 3,
22 in part 4, 11 in part 5, and the hook. Several were found twice by
parts working apart. They are ranked in 27 lines below.

**The lead's reading, his to rule on.** The lab gives an honest number
to a workstream that follows the skill to the letter. It does not yet
hold one that strays, and ranks 1 to 4 are ways of straying that the
rulings of 14 Dec named as refused. Those four, and 5.1, are the ones
to settle before Phase 2 starts; the rest can be ruled as known limits
or fixed alongside.

**What the check did not cover.** No new feature was run on real data,
so every "got through" is on the made-up world (40 names, the tests'
noise sizes, the S&P 500 only). No gate and no registered run was made
again. `PROGRAM.md` Section 7 was not read workstream by workstream.
Each part's own "Not checked" list says the rest.

**What went wrong in the check itself.**

- Parts 1 and 2 were stopped by the usage limit soon after they started
  and carried on from 7:06pm NZ. The lead's own session was stopped the
  same way while it waited for part 1, after part 2's commit (7:47pm),
  and carried on at 11:01pm.
- The lead did not keep the hook's line at `7cd8364` (H1).
- Parts 4 and 3 went into one commit, not one each.
- Part 1: one probe's evidence is weaker than written (W13: its two
  throwaway repositories had the same commit hash; W10 shows the same
  thing cleanly). Its result file masks the freeze's two names and
  every folder of this computer, so a "full message" there differs from
  the lab's by those words. Its run printed a line a probe, not a
  summary only.
- Parts 1 and 2 each read the main folder's hook file, read only. Part
  2 also read the first lines of one saved price file and the dates of
  the market-days table there (price levels, no return).
- Part 5's script, written to the letter of `RULES.md`, made a scratch
  database inside its throwaway worktree (5.3); it went with the
  worktree.

## Findings, ranked

Ranked by how much each could affect Phase 2. The number is the
finding's in its part's section below, where its evidence and its
suggested fix are written out. Where two parts met at the same place the
numbers are given together. The ranking is the lead's; the "high",
"medium" and "low" beside a finding in a part's section are that part's
own, checked by the lead.

**A. Could let a Phase 2 run give a wrong or unguarded number**

| Rank | Finding | In one line | Suggested fix, short |
|---|---|---|---|
| 1 | 1.1, 2.5, 4.3 | An entry can be run, read and run again: a run leaves no trace until its report is written under `research/workstreams/` and committed (measured six ways) | `evaluate` records the run before any figure and writes the report itself |
| 2 | 1.2, 2.1 | The lab's own settings can be changed in place (months, members, prices, refused names) and the run still gets a verdict (measured by two parts) | The harness holds the settings to the files again at the run; the settings cannot be assigned |
| 3 | 1.3 | A feature reads past its as-of day through `view._panel`; diluted, the report is not stamped | The view holds a cut copy; a scan names `_panel` |
| 4 | 1.6, 2.6 | The registry's check accepts "tested" on a hand-written or edited report, on one index, and no report at all for "rejected" | The check holds the entry to its report; a digest in the report |
| 5 | 1.4, 2.3, 4.11 | The scans read names as written: 17 feature snippets and 14 other cases walk past, and nothing guards the run | An allow-list of what a feature may import; scans follow imports |
| 6 | 1.7 | A workstream's own `phase-9.yaml` is taken as the lead's: a run again (ruled "not now" on 14 Dec), and also a harness-check mark outside the FDR family and an unopened "tested" entry | His ruling again, with the two new ones; a fixed list of the lead's files |
| 7 | 1.5 | Git settings make an unclean working copy look clean to the harness; the report's commit is then not the code that ran | The clean check asks git for more |
| 8 | 1.8, 2.8 | An uncommitted freeze file opens the lockbox at the returns door (the harness is still stopped, by the control table) | The freeze is read from a committed file only |
| 9 | 2.2 | A negative hold at the returns door that reaches before a name's first bar reads its last bar: a look ahead, with no error | The door refuses a hold below 1 |
| 10 | 1.9 | A made-up data folder gives settings marked the lab's own; the membership, universe, days and prices are held to no hash; module settings can be assigned | Hashes in a committed result, printed in the report |
| 11 | 1.10 | The returns door, `stats` and `placebo` hand out numbers with no entry (by design, and the skill says so) | A scan names their import in a workstream's files |
| 12 | 2.4 | Three tests pass with their rule taken out; none holds the lockbox through the harness | Three tests |
| 13 | 1.11, 1.12, 1.13, 2.7 | Smaller: a Series subclass hides an infinite value; a Fraction is dropped; an octal seed; an unreadable registry file holds no seed; the price door trusts the adjusted files | In each part |

**B. Would stop or mislead a workstream session**

| Rank | Finding | In one line | Suggested fix, short |
|---|---|---|---|
| 14 | 5.1 | A workstream's first script cannot import the lab when run as every Phase 1 docstring runs one | One line in the skill and `RULES.md` |
| 15 | H1, 5.2 | The hook took 232.94 s alone and 176 to 358 s with other work on the PC (six commits); his line is 180 | His ruling; measure on a quiet PC first |
| 16 | 4.1, 4.2 | The one list has no place for data a workstream pulls, or for a literature note | His ruling on the list |
| 17 | 4.8, 4.9 | A report stamped "suspect" can never be recorded as tested; the skill does not say whether the other index is then run | His ruling on how a clearance is recorded |
| 18 | 4.6 | The red-team prompt asks for a re-run the lab refuses, at paths that do not exist | Reword prompts 11.3 and 11.5 |
| 19 | 4.7, 4.10, 4.22, 5.6 | "Universe" as a variant; fields the rules ask for that the template lacks; the `workstream:` hyphen | One line each |
| 20 | 5.3, 4.13 | The scratch start is written two ways, and `guard.use_scratch()` as `RULES.md` writes it uses another file than the lab's | One wording |
| 21 | 4.15 | A Supabase connector with `execute_sql` and `apply_migration` is offered to a session (not called, not measured) | His word; it joins the "off" line |
| 22 | 4.4, 4.17 | How the lead's word for a run again reaches a workstream; both report files are renamed | Two sentences in the skill |
| 23 | 1.14 | The freeze's refusal message, pasted into a workstream's file, fails the freeze scan | Reword the message |

**C. The merge list and the words (nothing stops)**

| Rank | Finding | In one line | Suggested fix, short |
|---|---|---|---|
| 24 | 5.4, 4.5 | Report 01's "For Phase 2" still says the skill is not saved | Reword two bullets; on the merge list |
| 25 | 5.8, 4.12 | `research/HANDOFF.md` is the lead's Phase 1 hand-over; the starter reading is written two ways | A hand-over for Phase 2 at the merge |
| 26 | 4.14, 4.16, 4.18, 4.19, 4.20, 4.21 | Stale or loose words in `LIMITS.md`, the clock test, the registry's file names, Section 8, the identity rule, the materiality rule | In part 4 |
| 27 | 5.5, 5.7, 5.9, 5.10, 5.11 | Smaller gaps in the words a workstream follows | In part 5 |

2.9 is a note, not ranked.

## How the check was run

- Five parts, one fresh subagent each, as his prompt lists them. Parts 1 and
  2 ran on the lead's own model (fable); parts 3, 4 and 5 on opus. Each read
  only what its part needed and handed back findings with their evidence.
- The lead checked each hand-back against the files before it went in. What
  the lead opened and saw is marked "checked by the lead"; what rests on the
  subagent's word alone is marked so.
- The check's own files are in `research/workstreams/phase-1/audit2/`
  (scripts, notes) and `audit2/results/` (result files). The only commits
  are his word on session C3's readings (`fd650ce`), these files, this
  report and the hand-over.
- Part 3 ran in two stages, so that its comparison's rule was committed
  (`7cd8364`) before the run it judges existed. Every probe and every
  script of parts 1, 2 and 3 ran inside `no_network`.
- What changed since the audit: 56 commits and 57 files from `d4178e3` to
  `bd341ec` (`git log --oneline d4178e3..bd341ec`, `git diff --stat`), all
  of 14 Dec 2026, sessions A, B1, B2, C1, C2 and C3.
- `WS00-H2016`, `P1-KNOWN-NULL`, `P1-KNOWN-NULL-2` and `P1-KNOWN-NULL-3`
  were not run. No gate was run. SPY was not pulled. State Street's file
  was not downloaded. Nothing was pushed.

## On arrival

Measured by the lead on 18 Dec 2026, from 5:54pm NZ (the clock), in the
working copy, before anything was written.

| Check | Expected | Found |
|---|---|---|
| `git status` | clean | clean, at `bd341ec` |
| Tag `research/ws00-h2016-run-2` | `2c34003` | `2c34003` |
| Tag `research/ws00-h2016-run` | `1c8cc0b` | `1c8cc0b` |
| `python -m pytest tests/research -q -n 4` | 2,202 passed, 3 skipped | 2,202 passed, 3 skipped (225.03 s) |
| The whole suite, `python -m pytest -q -n 4`, from PowerShell | 4,112 passed, 18 skipped | 4,112 passed, 18 skipped (202.89 s) |
| `check_report_numbers.py` | 0 failed | 239 checks, 0 failed |

The three fresh worktrees the hand-over of 14 Dec lists (`audit-00f73d9`,
`kn3-ef33841`, `kn3-sp400-5efce09`) are no longer in `git worktree list`.

## The hook

- **H1. The hook took 232.94 s at this session's first commit, over his
  three-minute line.** `RULES.md` (14 Dec): "If it goes over three minutes,
  bring it to him." Evidence: the hook's last line at `fd650ce`, "2202
  passed, 3 skipped, 22 warnings in 232.94s (0:03:52)", with nothing else
  of this session running. By hand on arrival the same tests took 225.03
  s. On 14 Dec the hook took 122.60 to 137.77 s at session C3's commits,
  on the same 2,202 tests (the hand-over of 14 Dec, "Tests"). The lab and
  its tests are the same files as at `bd341ec`, so the difference is the
  PC today, not the tests: measured by the lead just after the commit,
  4,516 MB of 15,743 MB of memory were free and the processors were 45%
  busy with no Python process running. Why it matters for Phase 2:
  several workstream sessions will commit on this PC at once, each
  running the hook. Suggested fix (not applied): none before his word.
  Measure again on a quiet PC first; then his line stays, or moves.
  Part 5's three commits, made while other parts worked, are in 5.2.
  The lead's own later commits, with parts working on the same PC:
  `761be9e` (part 5's), "2202 passed, 3 skipped, 22 warnings in 357.69s
  (0:05:57)", with parts 1, 2 and 3 working; `94a4944` (parts 4 and
  3), 324.77 s, with parts 1 and 2 working; `3e89fd1` (part 2's), 251.03
  s, with part 1 working. Each read "2202 passed, 3 skipped". At
  `7cd8364` (part 3's scripts) the lead did not keep the hook's line:
  the commit was accepted, and its command ended at 7:15pm NZ, some
  eight minutes after it began. At the end, again with nothing else of
  the session running, `41110e6` (part 1's) took 228.65 s: the hook
  alone was over his line on this PC at both ends of the session.

## Part 5. A workstream's first steps, rehearsed

In (opus), 6:14pm to 6:32pm NZ (the subagent's clock reads). **Bottom line:
the rehearsal got through every step it was meant to, to the letter of
prompt 11.2 and the skill. An entry was registered from the skill's
template and committed. A made-up feature and its test were written, test
first, and committed. The scans passed. The Config was made by step 6's
exact call for the S&P 500 (a `harness.Config`, purpose "new_feature", 101
months, 2016-01 to 2024-05). Evaluate was never called and no report was
written. Three commits; the hook refused none. The words failed in 11
places: one stops a workstream's first script (5.1), one is the hook's
time (5.2), and nine are unclear, stale or missing words that cost time
and stop nothing.**

How it was done. A throwaway worktree, `.claude/worktrees/ws-99-rehearsal`
under the main folder, on a throwaway branch `research/ws-99-rehearsal`
started from `fd650ce`, which stood in for "main after the Phase 1 merge".
The subagent acted as "WS-99: rehearsal" and followed the words in order.
Its notes, with every file it made written out in full, are
`audit2/part5_rehearsal_notes.md`.

Checked by the lead before anything was removed. The branch held three
commits over `fd650ce`: `0e4a26d` (the entry), `6c081c4` (the feature and
its test) and `3fea649` (the Config script). `git diff --stat
fd650ce..3fea649` listed four files, 117 lines, all inside Section 9's
list: `research/registry/ws_99.yaml`,
`research/lab/features/ws_99/ticker_rank.py`,
`tests/research/ws_99/test_ws99_ticker_rank.py` and
`research/workstreams/ws_99/make_config.py`. The worktree was clean. The
word "evaluate" was in the script's docstring and one comment only, and no
file named `WS99*` existed, so no report was made.

**Then both were removed, as his prompt says** (`git worktree remove`, then
`git branch -D research/ws-99-rehearsal`, which was at `3fea649`). Neither
is in `git worktree list` or `git branch --list` now. The worktree's own
scratch database went with it: one ignored file of 253,952 bytes that the
rehearsal's script had made (5.3).

What the rehearsal showed to hold (the subagent's runs; each line is in
its notes):

- The skill's template entry, filled in only where it asks, is accepted by
  the hook's registry check: commit `0e4a26d`, "2202 passed, 3 skipped".
  The audit's finding 6.6 (registry fields no document named) is closed.
- A feature in `research/lab/features/ws_99/` and its test in
  `tests/research/ws_99/` import and pass with no `__init__.py`, and the
  scans pass with them in place ("98 passed").
- Step 6's call, as the skill writes it, makes a Config with nothing
  refused.

### Findings

- **5.1 (medium). No document says how a workstream's script finds the
  lab, and the plain way fails.** Every Phase 1 docstring runs a script as
  `python research/workstreams/<folder>/<script>.py`. Checked by the lead
  in the throwaway worktree before it was removed: `python
  research/workstreams/ws_99/make_config.py` stops at its first import with
  "ModuleNotFoundError: No module named 'research'". Phase 1's scripts each
  carry their own lines that put the working copy on the module path
  (`known_null_3_run.py` 68 to 72, checked by the lead); `RULES.md` 17 to
  20 and the skill's step 5 say how a script starts and say nothing of
  this. The rehearsal got through with no file changed by running the
  script as a module from the worktree's top: `python -m
  research.workstreams.ws_99.make_config`. Why it matters: every
  workstream meets it at its first script, and each will solve it its own
  way. Suggested fix: one line in the skill's step 5 and `RULES.md`: run a
  workstream's script from the worktree's top as `python -m
  research.workstreams.ws_XX.<script>`.
- **5.2 (medium). The hook ran past three minutes at two of the three
  commits, and no document tells a workstream what to do then.** The
  subagent's lines: `0e4a26d` 176.11 s, `6c081c4` 287.24 s, `3fea649`
  275.10 s, while other parts of this check were working on the same PC.
  With the lead's own 232.94 s (H1), three of the four hook times read in
  this check up to then are over his line, and the fourth is 4 s under
  it. `RULES.md` 290 to 294
  says "If it goes over three minutes, bring it to him", which is the
  lead's to do; a workstream session has no word for it. Why it matters:
  Phase 2 is several sessions committing on this PC at once, which is the
  state the rehearsal ran in. Suggested fix: his ruling with H1: what a
  workstream does when the hook is slow, and whether a workstream's
  commit runs every research test or fewer.
- **5.3 (low to medium). How a script starts is written two ways, and the
  call as `RULES.md` writes it uses another scratch file than the lab's.**
  `RULES.md` 17 and 18: "Every research script starts on the scratch
  database: `guard.use_scratch()`". The skill's step 5 (`SKILL.md` 59 and
  60): it "starts on the scratch database ... or runs inside
  research.lab.pull.no_network()". Checked by the lead:
  `guard.use_scratch()` with no argument points at the working copy's own
  `research/data/scratch/lab.db` (`research/lab0/guard.py` 35 and 48),
  while Phase 1's scripts pass `paths.scratch_db()`, the data root's file
  (`research/lab/paths.py` 49 to 51). The rehearsal's script, written to
  the letter, made a new scratch file inside its worktree. git ignores it,
  so the working copy stayed clean. Why it matters: a workstream's script
  that reads anything from the scratch database (the engine's cache
  table) reads an empty one. Suggested fix: write the call as
  `guard.use_scratch(paths.scratch_db())` in both places, and "and", not
  "or", for a script that asks the engine for bars. (Part 4 found the
  same "or", 4.13.)
- **5.4 (low to medium). Report 01's "For Phase 2" says the skill "is not
  saved", under a note that says it is.** Prompt 11.2 sends every
  workstream there. Checked by the lead: the note added on 14 Dec
  (`01-factor-lab.md` 441 to 449) says the skill is saved and the prompt
  is Section 11.2; the two bullets under it (451 to 455) still say the
  skill "is proposed in `research/plans/evaluate-factor-skill-draft.md`.
  It is not saved" and that the prompt "is in
  `research/plans/prompt-11-2-draft.md`". Both drafts are still in
  `research/plans/`. Suggested fix: reword the two bullets, and add it to
  the merge list, which names only that report's Section 11. (Part 4
  found the same, 4.5.)
- **5.5 (low). The skill does not say how a feature is tested.** Step 4
  says "Test first, and see the test fail"; nothing says how to make the
  view a feature is handed. The interface's docstrings were enough
  (`research/lab/features/interface.py`, `Panel` 88 to 111; the
  subagent's reading). Suggested fix: a six-line example in the skill.
- **5.6 (low). Three things the template and step 3 leave to the
  session.** What the Label's `workstream` is written as; what `inputs`
  holds for a feature that reads only the month's names (an empty one is
  refused, `interface.py` 45 and 46, the subagent's reading); and the
  template's `workstream: ws-XX`, with a hyphen, in a file named
  `ws_XX.yaml`. The hyphen is right and it passed; 4.22 says what happens
  to a session that "corrects" it. Suggested fix: one line each.
- **5.7 (low). The prompt names a literature file by the workstream's
  name; the files are named by topic.** `PROGRAM.md` 577:
  "research/literature/<ws-XX-name>.md". Checked by the lead: the files
  are `ws-01-valuation.md` to `ws-15-portfolio.md` (WS-06's is
  `ws-06-price.md`); there is none for WS-16 or WS-17. Suggested fix:
  "the file that starts ws-XX".
- **5.8 (low). "research/HANDOFF.md, all of it" is the lead's Phase 1
  hand-over.** It ends in the lead's own starter prompt and says nothing
  to a workstream. Suggested fix: a hand-over written for Phase 2 at the
  merge, on the merge list. (Part 4, 4.12.)
- **5.9 (low). Nothing says what to do when the skills list lacks
  `evaluate-factor`.** The subagent's own list did not show it, though
  the file is in the working copy. Section 9A covers a missing connector
  only. Suggested fix: "if the skill is not listed, read
  `.claude/skills/evaluate-factor/SKILL.md`".
- **5.10 (low). `research/requests/` does not exist and a request has no
  form.** Checked by the lead: the folder is not there (nor is
  `research/findings/`, which the first workstream makes). Suggested fix:
  two lines in Section 9 on what a request holds.
- **5.11 (low). Where a workstream's worktree goes is not said.**
  `RULES.md` 11 and 12 gives Phase 1's path only. Suggested fix: one line
  ("under the main folder's `.claude/worktrees/`").

### Not rehearsed

- `/mcp` and calling the skill as a skill: a subagent can do neither.
- Steps 1 and 2 of the prompt (the literature, the brainstorm), as told.
- Evaluate, the reports, the S&P 400, and recording the result: the
  rehearsal stopped before evaluate, as his prompt says.

## Part 4. What a workstream reads, held against each other and the code

In (opus), by reading only; it wrote no file. **Bottom line: about 120
concrete claims in the five documents were checked against each other and
against the code at `fd650ce`, and about 98 hold (the subagent's counts).
22 findings, none high: no instruction was found that makes a
workstream's number wrong. The ones that matter most for Phase 2: the one
list of where a workstream writes has no place for the data it pulls or
for the literature notes the prompt asks for (4.1, 4.2); no document
names the folder a report is saved in, and the one-report count looks
only under `research/workstreams/` (4.3); none of the five says how the
lead's word for a run again reaches a workstream's branch (4.4); the
red-team prompt asks for a re-run that the one-report rule refuses (4.6);
and a report stamped "suspect" can never be recorded as tested, because
nothing clears it (4.8).**

**His ruling 5 of today holds.** Checked by the lead: Section 6.4 carries
both things the ruling rests on, "it runs from a clean working copy"
(`PROGRAM.md` 204) and "one report per entry and index" (205). Nothing in
Section 6 or prompt 11.2 says to run both indexes in one go: the one line
that pairs them is the prompt's step 4, "in both the S&P 500 and the S&P
400" (624), which says where a feature is evaluated, not how (the
subagent searched `PROGRAM.md` for every form of "both indexes").

The five documents: `PROGRAM.md` Section 6 (125 to 230), prompt 11.2 (560
to 637), Section 9 (412 to 429), `RULES.md`, and
`.claude/skills/evaluate-factor/SKILL.md`; and what those send a
workstream to. Every line cited below was opened by the lead unless it
says "the subagent's".

### Findings

**Could let a rule be walked past**

- **4.3 (medium). No document names the folder a report is saved in, and
  the one-report count looks in one place only.** The skill's step 7:
  "Save each report with research.lab.harness.write(report, folder), with
  no name" (`SKILL.md` 100). The harness counts an entry's earlier
  reports by their names under `research/workstreams` alone, on disk and
  in git's history (`harness.py` 802 to 805). A report saved under another
  path a workstream may write (`research/findings/`,
  `tests/research/ws_XX/`, `research/lab/features/ws_XX/`) is not
  counted, so a second run of the entry would not be refused by that
  count. Not run; read in the code. Suggested fix: the skill names the
  folder (`research/workstreams/ws_XX/results/`, the form the lead's
  word already uses, `registry.py` 98); and `harness.write` refuses a
  new feature's report anywhere else.
- **4.4 (medium). None of the five documents says how the lead's word
  for a run again reaches a workstream.** The skill says only "a
  runs_again line in the lead's registry file" (`SKILL.md` 107 to 109).
  How it arrives ("The lead commits it on `main`, the workstream merges
  `main`") is in the hand-over of 14 Dec alone, which is replaced each
  session. The code reads the word from any committed `phase-N.yaml` in
  the working copy (`registry.py` 343 to 358), whoever wrote it. **That
  the code does not check where the line came from is known and ruled**
  (his word of 14 Dec, session C1: "not now. The merge check in RULES.md
  covers it."). What is new is that the words a workstream reads do not
  say it. Suggested fix: one sentence in the skill's step 7; and the
  merge check in `RULES.md` names it: no `phase-N.yaml` change that did
  not come from `main`.
- **4.11 (low to medium). The scan for a setting passed by hand reads
  only folders whose names start `ws_`.** `rule_scan.py` 75
  (`WORKSTREAM_PREFIX = "ws_"`) and 311. Section 9 tells a workstream to
  use `ws_XX`, so one that follows the words is scanned. One that names
  its folder with a hyphen is not, and the hyphen form is all around it:
  `research/workstreams/ws-00` exists, the literature files are
  `ws-06-price.md`, the branch is `research/ws-06-...`. The other scans
  read all of `research/workstreams/**`. Suggested fix: the scan reads
  `ws-XX` and `ws_XX` alike, or a hyphen folder is refused.
- **4.22 (low). The template's `workstream: ws-XX` must keep its hyphen,
  and nothing says so.** `registry.prefix_of` reads `ws-NN` only
  (`registry.py` 374 to 376); a session that writes `ws_06` there, to
  match its file's name, gets no check of its ids' prefix and no error.
  Suggested fix: `prefix_of` reads both, or the check refuses a
  `workstream` field that does not match the file's name.

**Would stop a workstream, or leave it to guess**

- **4.1 (medium). The one list has no place for data a workstream
  pulls.** Section 9's list ends "Nothing else" (`PROGRAM.md` 415 to
  423). The next bullet says workstreams "add new sources through the
  lead's client layer" under `research/data/raw/<source>/` "with a
  manifest" (424); Section 9A.3 says the same (484); the prompt says
  "data that feeds a backtest goes through the client layer into the
  cache" (613 and 614). A manifest is a tracked file (`.gitignore` 34
  keeps `research/data/**/MANIFEST.json`), outside the list, so the
  merge check of `RULES.md` 308 to 311 would name it. No document says
  what "the lead's client layer" is as a module (the subagent's search).
  Why it matters: every workstream that needs new data (WS-03, 04, 05,
  08 to 12 by Section 7) meets this. Suggested fix: his ruling: the
  manifest's folder goes on the list, or a new source is a request in
  `research/requests/` and the lead pulls it.
- **4.2 (medium). The prompt asks for a literature note and the list
  has nowhere for it.** Step 1: "If a paper you need is not in it, find
  it and write a note on it" (`PROGRAM.md` 615 and 616).
  `research/literature/` is not on the list. Every workstream meets it
  at step 1. Suggested fix: name the place
  (`research/workstreams/ws_XX/`).
- **4.6 (medium). The red-team prompt asks for what the lab now
  refuses, at paths that do not exist.** Prompt 11.3: "Review
  research/findings/ws-XX.md" (`PROGRAM.md` 645; a workstream writes
  `ws_XX.md`, 419); "Write research/reviews/ws-XX-review.md" (662, and
  371; `research/reviews/` does not exist and is on no list); and "Rerun
  the key numbers yourself from the harness" (653 and 654), where the
  harness refuses a second run of an entry (`harness.py` 826 to 830).
  Prompt 11.5 registers the bots' strategies in
  `research/registry/ws-15.yaml` (686), a name the registry refuses:
  "the file's name gives no seed range" (`registry.py` 146 and 147).
  Not on the merge list. Suggested fix: `ws_XX` in both prompts; his
  ruling on how a red team reproduces a number (read the report, or the
  lead's word for a run again).
- **4.8 (low to medium). A report stamped "suspect" can never be
  recorded as tested: nothing clears it.** Section 6.5: "the result
  cannot be recorded as tested until the lead clears it" (`PROGRAM.md`
  229); the skill's step 11 says the same. The registry's check refuses
  a "tested" entry whose report reads `may_be_recorded_as_tested` false,
  with no exception (`registry.py` 474 to 476), and that field is set
  once, from the alarm (`harness.py` 1045). The lead searched both files
  for any code that clears: there is none, only the messages. Why it
  matters: the first workstream with a real mean IC of 0.10 or more, a
  bug or not, has no way forward but a run again. Suggested fix: his
  ruling on how a clearance is recorded (a block in a lead's file, read
  by the check).
- **4.9 (low to medium). The skill does not say whether the second
  index is run after a stamp.** Step 11: "Its entry reads 'suspect:
  with the lead'". Step 13: record "only when both reports are
  committed". If the session records "suspect" after the S&P 500's run,
  the harness refuses the S&P 400's (`registry.py` 266 to 268). Suggested
  fix: one sentence in step 11.
- **4.7 (low to medium). "Universe" is a variant in three places, and
  one entry runs in two universes.** "A variant (another window,
  transform, lag or universe) is an entry of its own" (`PROGRAM.md`
  200; the skill's step 2; principle 3, line 58). Against "one report
  per entry and index" (205). Read to the letter, a session registers a
  second entry for the S&P 400, which would double the FDR family.
  Suggested fix: "another universe than the two indexes".
- **4.10 (low to medium). Two things the rules ask an entry to register
  have no field, and the code reads neither.** Principle 2 asks for "a
  written prediction (sign, rough size, horizon), and a test plan"
  (`PROGRAM.md` 57); the template has the sign only. Tier B's "reason
  registered before its run" for not working in the S&P 400 (191, 211;
  `harness.py` 272 and 273) has no field, and the lead's search of
  `registry.py` and `harness.py` finds none read. Suggested fix: the
  fields in the template; his ruling on whether the check requires
  them.
- **4.12 (low to medium). The starter reading is written two ways.**
  `RULES.md` 257 and 258: "The starter reading is `RULES.md`,
  `HANDOFF.md` and the last entry of `LOG.md`", which 249 to 252 applies
  to a workstream. Prompt 11.2 adds five sections of `PROGRAM.md`,
  report 01 and the literature (567 to 577). And its item 2 is the
  lead's Phase 1 hand-over (5.8). Suggested fix: one sentence in
  `RULES.md` that the prompt's list is a workstream's starter reading;
  a hand-over written for Phase 2 on the merge list.
- **4.17 (low). For a run again the skill says to rename the report; it
  must be both files.** `SKILL.md` 109: "the earlier report renamed
  (_run1)". `harness.write` refuses if the `.md` is still there
  (`harness.py` 1423 and 1424), which is found only after the run has
  been computed. Suggested fix: "rename the .json and the .md".

**Stale or loose words (nothing stops)**

- **4.5: report 01's "For Phase 2"**: the same as 5.4, above.
- **4.13: the scratch start**: `RULES.md` 17 and 18 says every script
  starts on the scratch database; the skill (59 and 60), Section 6.5
  (`PROGRAM.md` 230) and the scan (`rule_scan.py` 66) also take a script
  that only runs inside `no_network`. See 5.3.
- **4.14: `LIMITS.md`, which step 0 sends a workstream to, gives Phase
  0's limits.** "Alpaca: 200 calls a minute" (68) against `RULES.md` 26,
  "at most 100 calls a minute"; and Alpha Vantage calls "written in
  `research/LOG.md`" (89 and 90), where a workstream writes nothing.
  Suggested fix: a line at its top that `RULES.md` sets the limits.
- **4.15: step 0 and Section 9A against what a session is offered.**
  "Run /mcp" (`PROGRAM.md` 611) is a command a person types. Section
  9A.3 says "three market-data connectors" (481); none of the three is
  in this session's tool list (the lead's own list, and both
  subagents'). **A Supabase connector is offered to this session, with
  tools named `execute_sql` and `apply_migration`** (the lead's own
  list). It was not called, so whether it reaches the production
  project was not measured. Section 9A's "off for now" line names Exa
  and GitHub only (440), and both are still offered here too.
  `RULES.md` 34 and 35 does forbid it in words: production only through
  `prod_read.py`. Suggested fix: his word on the Supabase connector; it
  joins the "off" line.
- **4.16: the clock test does not read a workstream's own records.**
  `clock_check.py` 39 lists the lead's four files and the registry; a
  workstream's `HANDOFF.md` and `LOG.md` are not read. Suggested fix:
  the test reads them, or the rule holds by hand there and says so.
- **4.18: `ws-00-archive.yaml` is in the registry folder and is not one
  of the three names Section 6.4 allows** (`PROGRAM.md` 201;
  `registry.py` 129 to 131). No effect today (the registry's own test
  passes). Suggested fix: name it in the sentence.
- **4.19: three stale lines.** Section 8: "the harness gives it once
  that ruling is built" (`PROGRAM.md` 389); it is built. `RULES.md` 232
  says a bullet replaces "The tests and the commit are two commands",
  a rule no longer in the file. The 14 Dec section of `RULES.md` does
  not say whether it holds for a workstream, as the 12 and 13 Dec
  sections do.
- **4.20: the prompt's short identity rule leaves out the years before
  2021.** "only while SEC's dated lists carry its number" (`PROGRAM.md`
  589 and 590); the lists start in January 2021, and Section 6.5 has
  the change-log check before that (222 and 223).
- **4.21: the materiality rule is written two ways, and a workstream
  has no place to record a known limit.** `RULES.md` 155 to 157: "no
  member month in the test window"; Section 6.5 (`PROGRAM.md` 227) and
  the skill (167 and 168) drop "in the test window". "A fix goes into
  the lab's tables", which are outside a workstream's list. Suggested
  fix: one wording; known limits go in the findings report's "Data"
  section.

### Checked and found to hold (the subagent's reading, with its lines)

- The holds (21, 63, 126, 252), the step of 21 and the months: discovery
  `2016-01` to `2021-10`, validation to `2024-05`, the lockbox from
  `2024-06` (`calendar.py` 34 to 38); `months_in()` gives 101 months.
- The boundary rule at the returns door for a new feature (`returns.py`
  153 to 160); the lockbox refused (`locks.py` 185 to 188); a freeze read
  only from `phase-3.yaml`, `P3-FREEZE`, which does not exist.
- Both bars, 4,000 and 20,000 noise features, Tier B's bar made in every
  run, the verdict's words, the S&P 400's clause, the FDR input in the
  S&P 500's report only.
- The registry's refusals, each with its line (`registry.py` 229 to
  309), and 8,122,026 as the only number in the ranges of WS-01 to WS-17
  that a seed field holds (the subagent printed every seed field).
- The skill's template entry passes the registry's check as written;
  every call the skill writes exists with those arguments
  (`run_settings.for_index`, `settings.config`, `harness.evaluate`,
  `harness.write`, `Label`, `view.table`). Opened by the lead:
  `harness.py` 794 to 832, 1409 to 1426 and 480 to 486, and `registry.py`
  331 to 370.
- All ten metrics of Section 6.2 are in `P1-KNOWN-NULL-3_sp400.json`
  (its keys only were printed).
- Every file and registry key the five documents name exists, but
  `phase-2.yaml` and `phase-3.yaml`, which are absent by design.

### Not checked

- No step was run (part 5 did that).
- `PROGRAM.md` Section 7 workstream by workstream; the literature's own
  text; `research/lab/README.md` and ADR-001 in full.
- The statistics inside the harness (the offsets, the IC information
  ratio, the quintiles): key names only.

## Part 3. The 2021-26 baseline, measured again

In (opus), in two stages. **Bottom line: the baseline reproduces exactly
at today's code. It was run once, with no call, from a fresh worktree at
`7cd8364` (101.9 s), into a new file in `audit2/results/`, and compared
value by value with the saved result and with the audit's re-run. In each
pair 2,905 values were compared and 2,904 are equal; the one that differs
is the run's own stamp, the commit it ran from. 231 rows, 2,079 values,
none differs from the saved panel; +0.0275 (t 1.81, 60 months) in the S&P
500 and +0.0203 (t 1.49, 59 months) in the S&P 400, as saved and as the
audit found. Nothing the sessions of 14 Dec changed moves the existing
score's 2021-26 measurement, and nothing now refuses it.**

How it was done.

- **Stage A, the rule first.** The subagent wrote the runner
  (`audit2/part3_rerun.py`: the audit's runner with `audit2/` as its
  folder, and it runs this one script only) and the comparison
  (`audit2/part3_compare.py`), with the rule in its docstring. The lead
  read both and committed them (`7cd8364`) before the new run existed
  (`RULES.md`: a rule is committed before the data it judges is read).
- **The rule.** Every value equal exactly, leaf by leaf, over the whole
  file, with no tolerance; 1 and 1.0 are not equal; a path in one file
  only is a difference. One field may differ, `run/repo_commit`. The
  other seven fields under `run` (the engine's tree and its last commit
  among them) must match like any figure. That is stricter than the
  audit's comparison, which set the whole `run` block aside.
- **Stage B, the run.** A fresh worktree, `.claude/worktrees/audit2-7cd8364`
  under the main folder, detached at `7cd8364`. The lab's code there is
  the code at `bd341ec`: the two commits since add the changelog's words
  and the two scripts above. `fixes_to_12_dec_baseline_effect.py`, no
  arguments, inside `no_network`, 7:16:03pm to 7:17:45pm NZ, exit code 0,
  one file written. Then the comparison, once.

Checked by the lead in the result files
(`audit2/results/part3_compare.json`,
`part3_runlog_fixes_to_12_dec_baseline_effect.json`,
`part3_fixes_to_12_dec_baseline_effect.json`):

| Pair | Values | Equal | Differ outside the stamp | The rule |
|---|---|---|---|---|
| Saved (`99b62a7`) against the audit's (`00f73d9`) | 2,905 | 2,904 | 0 | passes |
| Saved against the new run (`7cd8364`) | 2,905 | 2,904 | 0 | passes |
| The audit's against the new run | 2,905 | 2,904 | 0 | passes |

- The new run's own check line: "THE CHECK: 231 rows scored from Phase
  0's inputs, 2079 values; that differ from the saved panel: 0".
- The new run's `run` block: on the pinned engine tree, no uncommitted
  change in the engine or the lab, the sector classification unchanged.
- The fresh worktree is clean at `7cd8364`. No tracked file in the
  working copy changed, so no saved result was touched.
- No folder on this computer is named in the three result files (searched
  for "Users" and for a drive letter: 0 matches in each).
- The data folder before and after: 12,886 files, 2,709,863,109 bytes,
  the same digest of every path, size and time (the subagent's
  measurement; the same 12,886 files the audit counted).

### Findings

None.

### Not checked

- Only this one script was run. No gate and no other baseline-effect
  script was run again.
- The 2016-2021 measurement (`WS00-H2016`) is never run again.

### Left in place

- The fresh worktree, `.claude/worktrees/audit2-7cd8364` under the main
  folder (detached at `7cd8364`, clean, no `.env`). It is his to remove,
  as the audit's was.

## Part 2. The code changed since `d4178e3`, read for regressions

In (the lead's model), stopped once by the usage limit soon after it
started and carried on from 7:06pm NZ; its last clock read was 7:39pm.
**Bottom line: nothing
that worked before 14 Dec now fails or gives another number. The existing
score's path, the lockbox refusal, the 2016-2021 lock, the results door
and the five ruling tables all hold, and every refusal added on 14 Dec
but one is tied to the purpose "new_feature" in the code. No broad
except, bare except or skipped test was added. But four things it
measured are weaker than the records say: the lab's own settings can be
changed after they are made and the harness still runs (2.1); the returns
door hands out a return made from a name's last bar when the hold is a
negative number that reaches back before its first bar (2.2); fourteen
made-up cases walk past the scans (2.3); and three tests still pass with
the rule they name taken out (2.4). None is a regression from 14 Dec: 2.1
and 2.3 are gaps in what 14 Dec built, and 2.2 is older.**

It read `git diff d4178e3..fd650ce` file by file, and wrote five scripts
that measure, each inside `no_network` on made-up data or on the tests'
own made-up worlds, with no tracked file edited:
`audit2/part2_tables_compare.py`, `part2_tests_rule_out.py`,
`part2_scan_walk_past.py`, `part2_settings_changed.py` and
`part2_door_probe.py`, each with its result of the same name in
`audit2/results/`.

### What holds

| His question | Answer | How it was checked |
|---|---|---|
| The existing score's own runs | hold | Read: each refusal of 14 Dec is behind `purpose == "new_feature"` (the freeze, `locks.py` 145 and 146; the boundary rule, `returns.py` 153; the harness returns at 698 to 703 before the by-hand, stamp, settings and registry checks, opened by the lead). Part 3 measured the same thing: the baseline reproduces |
| The lockbox refusal | holds; it refuses more than at `d4178e3`, not less | Read; and measured at the door (controls D and E of `part2_door_probe.json`: a hold entered 1 May 2024 for 252 days, and an entry on 3 June 2024, are both refused with the door's words, read by the lead) |
| The 2016-2021 lock | holds | The lock reads `ws-00.yaml` itself, not through the registry's new checks; the `WS00-H2016` entry is the same at both commits; a file it cannot read fails shut (the subagent's reading and prints) |
| The results door | holds | `results.py` and its tests have an empty diff; nothing added on 14 Dec writes a result any other way (the subagent's search of every added line) |
| The Phase 1 records | hold: nothing beyond what the records already say | Read, no script run: the scripts that would now be refused are the ones the hand-over and the registry already name |
| The five ruling tables | hold: only citations and notes changed | **Measured** (`part2_tables_compare.json`, read by the lead): each table at both commits, column by column and through the lab's own readers. The columns that differ are `result_file` (new), `why`, `ruling` and `evidence`; the readers' modules did not change; the level check's fifteenth and sixteenth results differ in one value of 5,877, the commit |
| Errors swallowed, broad excepts | none added | A search of the changed lab code: every `except` is narrow. The places a failure is read as "nothing" are listed in 2.7 and 2.8 |
| The scans' lists | none grew | Read commit by commit: 36, 27 to 26, 0 and 35, each pinned by a test |
| `check_report_numbers.py`, `price_door_level_check.py` | neither is weaker | Read: two expected counts moved with the records, two checks added, `no_network` around each |

One change of meaning it found, for the record: P1-KNOWN-NULL-2's summary
reads no refused names for the S&P 500, and P1-KNOWN-NULL-3's report lists
six ("no price file"). The data is the same; what the record holds changed
on 14 Dec (`dd7e7c3`). The hand-over already names the six.

The tests since `d4178e3`: 147 added; none skipped or marked as expected
to fail. Six were removed or replaced, each by a test of the changed
rule (the freeze, the seed rule, the lab's own settings, the lead's
purposes); the list with each commit is in the subagent's hand-back. For
the largest (`f53740a`) the changelog gives the reason in general words
and names no test.

### Findings

- **2.1 (high). The lab's own settings can be changed after they are
  made, and the harness still runs.** His ruling 6.2: a new feature's
  Config is "exactly what `run_settings` makes ... Anything else is
  refused, not stamped". Checked by the lead in the code: the harness
  asks one thing of the settings object itself, that it says it is the
  lab's own (`harness.py` 456), then holds each setting of the Config to
  that object (468: `list(config.months) == own.months_in()`), never to
  the files it was read from. `Settings` is a plain dataclass whose
  months, members and `labs_own` can be assigned (`run_settings.py` 80 to
  107). **Measured** (`part2_settings_changed.json`, read by the lead):
  one of the lab's own tests of a registered new feature, run three
  times with the settings changed just before the Config is made.
  Nothing changed: a report on 8 months, 320 name-months. The settings'
  months cut by two: "returned a report" on 6 months (2023-03 to
  2023-08), 240 name-months. The members cut from 40 to 30 a month:
  "returned a report", 240 name-months. No refusal and no stamp. The
  scan for a setting passed by hand does not see it either
  (`part2_scan_walk_past.json`, `hand_settings_changed`). Limit of the
  measurement: the settings are the tests' made-up ones, not
  `for_index`'s on real data; the code path is the same. Why it matters:
  one line before the skill's step 6, `settings.months =
  settings.months[24:]`, written by a workstream whose data starts
  late, gives a report with a verdict on other months than the
  protocol's, which is the case his ruling was made to refuse.
  Suggested fix (not applied): `for_index` keeps a fingerprint of what
  it read and the harness compares it again at the run, or the settings
  are made unchangeable; and the scan names an assignment to a settings
  object.
- **2.2 (medium). The returns door hands out a return made from a
  name's LAST bar when the hold is negative and reaches back before its
  first bar.** Checked by the lead in the code: `returns.py` 213 reads
  the exit close at `bisect_right(days, end) - 1`; where no bar is on or
  before `end` that position is -1, which Python reads as the last bar.
  Nothing refuses a hold below 1, and the boundary rule (153 to 160)
  asks only about a hold that runs forward. **Measured on made-up days
  and closes** (`part2_door_probe.json`, read by the lead): under
  "new_feature", entered 1 June 2023 with a hold of -2,088 days (back
  to June 2015, before the name's first bar of 4 January 2016): not
  refused, return 5.648%, made from the close of 31 December 2025, the
  name's last bar and inside the lockbox months. The same under
  "existing_score". A hold of -21 days gave the right bar (3 May 2023).
  The line is from 4 Dec (`38b6167`), not from 14 Dec. Why it matters:
  the harness passes only the four holds, so no report is affected. But
  a workstream's script that asks the door for a look-back (say -252
  days, for momentum) gets, for every name in its first year of bars,
  its last close over its entry close: a look ahead through the
  lockbox, with no error. Suggested fix: the door refuses a hold below
  1 for every purpose, and the lookup raises where no bar is on or
  before the day. (A second case, an entry before January 2016 that
  belongs to no split, is closed by the data, not by the rule: the
  lab's files hold no bar before 4 January 2016.)
- **2.3 (medium). The scans match by name: 14 made-up cases walk
  past.** **Measured** (`part2_scan_walk_past.json`, read by the lead):
  18 made-up files in a temporary folder; the six plain forms are all
  named by their scan; 14 file-and-scan pairs over 12 files are not.
  Among them: a file with no run line (`__main__`) that asks the engine
  for bars at its top; `no_network` called in a function nothing calls;
  the purpose unpacked from a dict; a constant named `NEW_FEATURE` that
  holds another purpose; the settings changed after they are made
  (2.1); the clean-working-copy check replaced; the price door reached
  through `importlib` or `sys.modules`; `pd.read_sql_query` and
  `np.memmap`; a result written with the mode in a name, or to a path a
  function makes. Why it matters: the skill tells a workstream the
  scans are the check, and several of these are how a careless script
  is written, not only a clever one. Suggested fix: every `.py` under a
  workstream's folder is held to the start rule, run line or not;
  `no_network` must wrap the run line's call; the purpose is the
  literal or `harness.NEW_FEATURE` only; `importlib`, `sys`,
  `subprocess` and `sqlalchemy` join what a feature module may not
  import. Part 1 attacked the same scans by running.
- **2.4 (medium). Three tests still pass with the rule they name taken
  out, and no test holds the lockbox through the harness any more.**
  **Measured** (`part2_tests_rule_out.json`, read by the lead): 23
  tests of a new feature's settings, run three times in one process. As
  the code is: 23 pass. With every rule out (the control): none pass.
  With each test's own setting taken out of the harness's answer: 3
  still pass, the two `months` cases of
  `test_a_setting_that_is_not_the_labs_own_is_refused_before_anything_is_computed`
  and `test_the_lockbox_is_still_refused_for_a_registered_feature`.
  The cause, checked by the lead: they match on the word "months"
  (`test_lab_harness_registry.py` 363 and 776), which every such
  refusal's fixed words hold, and the panel's rule refuses the same
  cases. The lockbox test asked for `Locked` at `d4178e3` and asks for
  `NotTheLabsSettings` now (`f53740a`; its docstring says why). The
  lock at the door is still tested (`test_lab_locks.py` 126,
  `test_lab_returns.py` 219). Why it matters: Phase 3's lockbox run
  changes this code, and a change that loosened the months rule would
  pass the hook. Suggested fix: a case with months and panel shortened
  together; match on the entry's own words; a test that reaches
  `Locked` through the harness.
- **2.5: one report per entry counts report files under
  `research/workstreams` only**: the same as 4.3, read by both parts.
  Part 2 adds: a run whose report is never written is not counted in a
  later process either (`harness.py` 791 and 821 count this process
  only). Part 1's probes of a second run measure it.
- **2.6 (low). The registry's check opens a tested entry's report and
  asks little of it.** Checked by the lead: `registry.py` 471 to 476
  asks that the report names the entry and refuses only where
  `may_be_recorded_as_tested` is exactly false; a JSON file without
  that field passes. Suggested fix: the check asks for the purpose, the
  field as true, and the report's own name.
- **2.7 (low). A registry file that cannot be read holds no seed.**
  Checked by the lead: `registry.py` 223 and 224 (`data or {}`). At
  `d4178e3` the seed rule read the files as text, so a file with a YAML
  fault still blocked a seed. Reachable only past the hook, since the
  registry's check names such a file. Suggested fix: refuse, as the
  other readers do.
- **2.8 (low). The freeze record takes any month, committed or not.**
  Checked by the lead: `locks.py` 111 to 139 reads the working copy's
  `phase-3.yaml` and asks only that the value looks like a month. A
  workstream that wrote the file would open the lockbox at the door.
  What stands in the way: the harness runs discovery and validation
  months only; a test fails while the real folder records a freeze; the
  scan fails a file under `research/workstreams/` that names it; the
  merge check. Suggested fix: read it only from a committed file, as
  the lead's word for a run again is, and refuse a freeze earlier than
  today's month.
- **2.9 (a note).** An existing-score run made through `run_settings`
  now also loads every name's split-adjusted closes for the price-only
  figure: more time and memory, and it has only been used on discovery
  and validation months so far.

### Not checked

- No Phase 1 script, gate, pull or registered run was run: "the Phase 1
  records" is from reading the scripts' calls of the functions that
  changed. A script that reaches a changed function through a helper
  could be missed.
- The lab files with an empty diff were searched, not read whole.
- 2.1 was not tried on real settings from `for_index`. 2.5 to 2.8 were
  read, not run.
- Of the changed tests, only the 23 of 2.4 were proved by running.

## Part 1. Break the guardrails

In (the lead's model), stopped once by the usage limit and carried on from
7:06pm NZ; its one run of the probes was 7:51:59pm to 7:56:20pm. **Bottom
line: 177 probes, every one inside `no_network`, on a made-up world in
throwaway git repositories. 94 were refused and 83 got through. Of the 83,
15 are things the rules allow (controls, and readings of his that stand),
25 are forbidden in words only, and 43 are things a rule of 14 Dec says
the code refuses. The front door holds everywhere it was tried: a Config
made or changed by hand, another purpose, a freeze passed in, a seed out
of range or held elsewhere, a working copy that plain git shows unclean,
a value that is not a number, a name refused for another reason, a
report that is missing, another entry's, or stamped. The side doors are
four: the harness leaves no trace of a run until a report is written and
committed (1.1); the lab's own settings can be changed in place (1.2);
the view hands a feature its whole panel through `view._panel` (1.3);
and every scan reads names as written (1.4).**

How it was done. A runner and four modules in `audit2/`
(`part1_probes.py`, `part1_world.py`, `part1_a_settings.py`,
`part1_b_runs.py`, `part1_c_values.py`) and one result,
`audit2/results/part1_probes.json` (written once, 7,992 lines). The
made-up world: 40 names, market days from 2 August 2021 to 30 June 2025,
a made-up registry (`ws_99.yaml` and others), made-up prices, controls
and tables, each in a throwaway git repository in a temporary folder. The
harness is pointed there the way the lab's tests point it
(`harness.WORKING_COPY`, `registry.FOLDER`); the real registry and the
real data were never used. Each probe in the result file holds what was
tried (the exact calls), the outcome, the whole message or what came
out, and what the rules say of it.

Checked by the lead in the result file: the counts below; the probes
named in findings 1.1 to 1.13, each read for what was tried and what
came out; no folder of this computer in the file; and the code lines
each finding cites.

| Family (his words) | Probes | Refused | Got through |
|---|---|---|---|
| Settings made or changed by hand | 39 | 28 | 11 |
| Another purpose | 16 | 9 | 7 |
| A freeze | 9 | 5 | 4 |
| A second run of an entry | 17 | 10 | 7 |
| A hold that crosses a split | 9 | 4 | 5 |
| A feature that reads a file or the engine | 18 | 3 | 15 |
| A seed outside its range or held elsewhere | 16 | 12 | 4 |
| An unclean working copy | 13 | 4 | 9 |
| A value that is not a number | 17 | 11 | 6 |
| A name refused for another reason | 9 | 4 | 5 |
| A report recorded as tested that is not | 14 | 4 | 10 |
| All | 177 | 94 | 83 |

Limits of the measurement, for every probe: the made-up world is small
(33 discovery and validation months, or 12 on the "small world"); the
noise is 10 and 20 features, as in the tests, not the lab's 4,000 and
20,000; every run is the S&P 500. A figure quoted below ("t 2.82",
"clears both bars") is a made-up feature on made-up returns: it shows
that a report came out and what it read, nothing more.

### What was refused (the front door)

Each with its message in the result file.

- **A Config made or changed by hand:** 25 ways (S01 to S25): built by
  hand, every one of its settings replaced or assigned, a seed, Tier B's
  switch, the noise size or the stamp passed, months asked of
  `settings.config` by hand. Each refused as "Not the lab's own" or
  "passed by hand".
- **Another purpose:** a made-up feature under "existing_score",
  "reproduce_stored", "h2016" or "lockbox" is refused ("accepts only the
  existing score's own features"); a purpose the lab does not know is
  refused (P01 to P07). The door refuses a lockbox month under
  "new_feature" (P12).
- **A freeze** passed to the harness or the door, a malformed freeze
  record, five environment settings: refused (F01, F02, F05, F06).
- **A second run** in the same process, after a committed report, after
  the report is removed by a commit or renamed, with a report written and
  not committed; the lead's word used twice, uncommitted, in a
  workstream's file, or for the other index: refused (R01, R02, R06, R08
  to R12, R14, R16).
- **A seed** outside the range, in another workstream's range, held by
  another entry in the same or another file, the gate's 8,122,026, in
  quotes, with a decimal point, negative, blank; a file named any other
  way: refused (D01 to D09, D11, D14, D16).
- **An unclean working copy** as plain git shows it: a changed, staged or
  untracked file, a change outside `research/` (W01 to W04).
- **A value that is not a number:** infinite, text, complex, an object
  with `__float__`, a Decimal, a date, a list, a repeated key, a dict
  (V01 to V08, V15, V16).
- **A name** the door refuses for a reason other than "no price file"
  stops the run; a value for a name outside the index is refused (N02,
  N03, N09).
- **A hold that crosses into the next split** is refused at the door, to
  the day (H01, H02, H04); a hold over a join ruled to carry no return
  gets no return (H08).
- **A "tested" entry** with no report path, a report that is not there,
  another entry's report, or a stamped report: named by the registry's
  check (T01 to T04).

### Findings

- **1.1 (high). An entry can be run, read and run again: the harness
  leaves no trace of a run until a report is written under
  `research/workstreams/` and committed.** His ruling 4.5: one report
  per entry and index, a second run refused. Measured, each a new feature
  run made as the skill's step 6 says: two processes each evaluate the
  entry and neither writes (R03: both reports read `this_run: 1`, the
  working copy clean, no report anywhere); the report written to
  `research/findings` and committed, then run again (R04); written and
  deleted before any commit (R05); committed and the commit taken back
  (R07); the report's own name changed in the dict before `harness.write`
  (R15); and the entry run, read, its tier changed from A to B and its
  sign from +1 to -1, committed, and run again as Tier B, sign -1 (R17).
  Checked by the lead in the code: the count of runs is the reports'
  file names under `research/workstreams`, on disk or in git's history,
  and a counter that lives one process (`harness.py` 791, 798 to 814);
  `evaluate` returns the report and writes nothing; `write` is a call of
  its own that takes any folder (1409). Why it matters: "one report per
  entry", and the FDR step's "one test per registered entry", rest on
  it. A careful workstream does this without meaning to: it runs, sees a
  fault in its feature, fixes it, commits and runs again. The first look
  is never counted as a variant. Parts 2 and 4 read the same gap (2.5,
  4.3). Suggested fix (not applied): `evaluate` itself writes a record
  of the run, through the results door, to a fixed place, before any
  figure is computed, and writes the report itself; the clean working
  copy rule then makes the record be committed before the next run. And
  an entry whose tier, sign or seed differ from the commit that first
  added it is refused.
- **1.2 (high). The lab's own settings can be changed in place, and the
  Config still passes as "exactly what run_settings makes".** The same
  as 2.1, found apart and measured more widely: the months cut (S30: a
  report on 24 months where the lab's own is 33); 15 of 40 names dropped
  from every month (S31: that report read "clears both bars"); a name's
  prices put in by hand (S32); ten names ruled "no return" by hand
  (S33); `months_in` replaced (S34); a made-up source (S35); a deep copy
  of the Config (S36); and a name the door refused hidden from the
  report (N05, N06). No private name is written, so no scan names it.
  His word on session B2's first reading ("the lab's own object; a copy
  refused") covers a copied field, not a changed object. Suggested fix:
  as 2.1; and the report prints a digest of the membership table it ran
  on.
- **1.3 (high). A feature can read past its as-of day through the
  view's own panel.** The interface's own words: "A feature is never
  handed the panel itself" (`interface.py` 7 and 8, checked by the lead).
  It is: the view holds it as `view._panel` (133), the cut is only in
  `View.table` (159 to 166), and `Panel.at` has no guard (113 to 116).
  Measured: a feature that reads `view._panel.tables[...]` took 1,320
  rows dated after its as-of day with no `Lookahead` raised (X11); one
  that asks `view._panel.at(two months on)` took 1,280 (X13). With the
  leak diluted by noise the report is not stamped and reads "clears
  both bars" (mean IC +0.081, t 2.82): the 0.10 alarm does not see a
  leak of that size. The scan does not name `_panel`. Why it matters:
  gate P1-G4's claim is that the guard is structural. A workstream that
  wants "the whole table for a rolling window" could reach for it
  honestly. Suggested fix: the view holds a copy already cut at its
  day, with no way back to the panel; a scan names `_panel` and any
  `view._...` in a feature module.
- **1.4 (medium). Every scan reads names as written, and nothing guards
  the run itself.** Measured, the feature scan: 17 snippets in eight
  probes are named by nothing (X02 to X08, X18): `importlib`,
  `__import__`, `builtins.open` under another name, `eval`, `getattr`
  with a built name, `csv`, `subprocess`, `np.memmap`, `sys.modules`, a
  relative import of three dots that reaches the returns door, the
  existing score's module that reaches the engine, and a helper in the
  workstream's own test folder that opens a file. The plain forms are
  all named (X01). At the run: a feature that opens a file every month
  runs (X09), and one that calls the returns door for its own hold,
  diluted, reads "clears both bars", not stamped (X16). The settings
  scan and the freeze scan are passed the same way (S27, P15, P16, F08,
  F09). Checked by the lead: `rule_scan.py` 34 to 41 (two lists of
  names), 93 to 103 (a relative import is left out), 316 to 319 (any
  name called `NEW_FEATURE`), 360 to 374 (the freeze scan reads
  `research/workstreams/` only). Part 2 measured 14 more cases (2.3),
  and part 4 read the hyphen folder (4.11). Suggested fix: an allow-list
  for what a workstream's feature may import (numpy, pandas, math,
  datetime, the feature interface, its own package), with relative
  imports resolved; the scan follows what a feature imports wherever it
  lives; the freeze scan reads all of a workstream's folders.
- **1.5 (medium). "Clean" is what `git status --porcelain` says, and git
  can be told to say less.** Measured: a module the feature runs, hidden
  by `.git/info/exclude` (W06); a changed tracked file marked
  `--assume-unchanged` or `--skip-worktree` (W07, W08); untracked files
  switched off in git's settings (W09); `GIT_DIR` and `GIT_WORK_TREE`
  pointed at another, clean repository, so that the report names that
  repository's commit (W10); the feature's code in a file outside the
  repository (W12). Checked by the lead: `working_copy.py` 35 to 46 asks
  git in the caller's own environment, where `registry.py` 152 to 158
  takes git's variables out. Each needs a deliberate git setting, hence
  medium. The effect is a report whose commit does not hold the code
  that ran. Suggested fix: the clean check uses the registry's git
  environment, asks for untracked files outright, reads `git ls-files
  -v` for the hidden marks, and the harness refuses a feature whose
  source file git does not track.
- **1.6 (medium). The registry's check takes a "tested" entry on a file
  that says only whose it is.** Measured: a hand-written file holding
  one line, `{"registered": {"id": ...}}`, with the entry reading
  "tested", "clears both bars" (T05); a stamped report edited after it
  was written (T06); the verdict changed in the dict before
  `harness.write`, so that the harness's own Markdown says "CLEARS BOTH
  BARS" (T07); "tested" on the S&P 500's report alone (T08); a commit of
  forty zeros (T09); "promoted", "rejected", "watchlist" and
  "exploratory" with a result and no report (T10); a report never
  committed (T11); a report outside the working copy (T12); an entry
  whose tier, sign and seed differ from its report's (T14). In each "the
  check names no problem". Checked by the lead: `registry.py` 471 to 476
  and 519 to 526 (2.6). The likely ones by accident: T08, T10 and T11.
  Suggested fix: the check holds the entry to its report (tier, sign,
  seed, the verdict's words), asks for both indexes, asks git that each
  report is tracked and unchanged since it was added, and asks a report
  of every status but "pre-registered"; the harness puts a digest in
  the report and the check works it out again.
- **1.7 (medium). A registry file named like a lead's is taken as the
  lead's.** Measured: a workstream's own committed `phase-9.yaml` with a
  runs-again line gives a second run (R13); with `harness_check: true`
  and any seed it gives a run marked outside the FDR family (D13); a
  "tested" entry there is not opened by the check (T13); and a
  workstream's file renamed `ws_98.yaml` takes that range (D12). Checked
  by the lead: `registry.py` 120 (`LEADS_FILE` is the name's pattern)
  and 300 to 302. **His word of 14 Dec covers the first** ("The guard
  against an allowance not from main: not now. The merge check in
  RULES.md covers it."). It is reported because the same door also
  gives the harness-check mark and the unopened reports, which that
  word did not name, and because the merge check comes after the
  numbers are made. Suggested fix: his ruling again, with these two
  beside it; a fixed list of the lead's file names in the code.
- **1.8 (medium). The freeze's one place is read from the file as it
  lies, committed or not.** Measured: an untracked file in the registry
  folder with a freeze of "2024-06", and the returns door hands a new
  feature a return entered on 1 July 2024 (F03). The harness on lockbox
  months was then stopped by the control table's months, not by the
  lock (F04). Built as he ruled ("read as the 2016-2021 lock reads its
  result"), so it is forbidden in words only; part 2 read the same
  (2.8). Suggested fix: the freeze is read only from a file git shows
  committed and unchanged.
- **1.9 (low to medium). What stops a run on made-up data or a made-up
  registry is one scan for one name, a hash on three files, and the
  merge check.** Measured: `RESEARCH_DATA_ROOT` set to a made-up folder
  gives settings that say they are the lab's own (S50); a Config from
  them is stopped only at SPY's closes and the control table, each held
  to a hash (S51). The membership table, the universe table, the market
  days and the price files are held to nothing, and the report names no
  data folder. Module settings can be assigned: `stats.ALARM_AT` (S41: a
  look-ahead feature with a mean IC of 0.83, not stamped),
  `calendar.VALIDATION_TO` (F07), the existing score's own list (P08,
  P09: a made-up feature run on lockbox months under "existing_score"),
  and the noise sizes (10 and 20 in every run here, never refused). Why
  it matters for a careful workstream: `RESEARCH_DATA_ROOT` is typed by
  hand at every run. Suggested fix: the membership and universe tables
  are held to hashes in a committed result, as the control table is,
  and the report prints them; under "new_feature" the harness refuses a
  noise size that is not the lab's own.
- **1.10 (low to medium, by design). The lower doors hand out numbers
  with no entry.** Measured: lockbox returns under a lead's purpose,
  then an IC and a t by hand (P10, P11); a both-bars verdict by hand
  with a seed of one's choosing (P13); and a calendar with June 2024
  taken out, on which a hold that ends in the lockbox is handed out
  (H05). The lab says so itself (the skill: "The returns door checks no
  entry"). Suggested fix: a scan that names any import of the returns
  door, `stats` or `placebo` in a workstream's files; the door refuses
  when the next split's first day is not in the calendar it is given.
- **1.11 (low). Values.** A Series subclass whose `items()` shows
  nothing hides an infinite value from the check, which reads through
  `items()` (V17; `harness.py` 412, checked by the lead). A `Fraction`
  passes the check and is then dropped without a word by the
  conversion at 897 (V12). `10 ** 400` raises Python's own error, not
  the harness's (V09). Suggested fix: the check reads the values as an
  array and converts with `float()`.
- **1.12 (low). A seed written `0571600000` is accepted as
  99,024,896** (D10: YAML reads it as octal). The skill warns in words;
  the code does not refuse a leading zero.
- **1.13 (low, for information). The price door trusts the adjusted
  files.** A split the files do not carry gives -50% with no reason
  (H07). No rule of 14 Dec concerns it; the level check is what holds
  the real files.
- **1.14 (low). The freeze's refusal message names the freeze's file
  and entry** (`locks.py` 149 to 152). A workstream that pastes the
  message into its own `LOG.md` or a result file under
  `research/workstreams/` then fails the freeze scan. The subagent met
  it in its own result file and masked the two names there. Suggested
  fix: the message says "the freeze's recorded place".

### Not checked

- The lab's own noise sizes, the S&P 400 and its clause, and anything on
  real data: every run was the made-up world's.
- A copy of the real data folder with the three hashed files kept and
  the rest changed (1.9).
- The hook itself: that it would let a commit through rests on the
  registry's check, which the hook's tests call.
- The other scans (results, the start, the engine's bars) beyond what
  part 2 measured; `.yml` registry files; the loader's real source.
