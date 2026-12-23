# PROGRAM.md prompt 11.2 (workstream session), refreshed: a DRAFT for the owner

**APPLIED ON 12 DEC 2026, WITH THE OWNER'S CHANGES.** He approved this draft with
changes that afternoon (`research/CHANGELOG.md`, 12 Dec 2026, "an afternoon
session, 3:08pm"). The prompt in `PROGRAM.md` Section 11.2 is now this one
with his five changes: "For Tier B, both bars at 0.5%"; each workstream's
own HANDOFF and LOG; noise seeds by range; the branch started from `main`
after the Phase 1 merge; and only one session pulling at a time. This file
is kept as the draft he read: nothing below is changed. Where it and
`PROGRAM.md` differ, `PROGRAM.md` is right.

Written 12 Dec 2026 by the lead session. THIS IS A DRAFT. `PROGRAM.md` is
not changed. Today's prompt 11.2 tells a workstream session to read
`PROGRAM.md` in full and still carries the lock on 2016-2021. What changes,
by the plan for the Phase 1 report (his go of 12 Dec):

- it starts from `research/RULES.md` and `research/HANDOFF.md`, not from a
  full read of the long files;
- it states the both-bars rule and the identity rule in two sentences each;
- it names the literature report for the workstream by file;
- it says the lock on 2016-2021 is lifted and the lockbox is not;
- the rest is kept.

The file names in angle brackets are filled in for each workstream. The
literature folder holds one report for each of WS-01 to WS-15
(`research/literature/ws-01-valuation.md` to `ws-15-portfolio.md`) and
`research/literature/methods.md` for every session.

## The prompt

```
You are the session for WS-XX: <name>. Follow research/RULES.md.

Read these now:
1. research/RULES.md
2. research/HANDOFF.md, all of it
3. research/PROGRAM.md: Section 3 (principles), Section 6 (the evaluation
   protocol, frozen), your workstream's part of Section 7, Section 8 (the
   findings template) and Section 9. Search for each heading; do not read
   the file whole.
4. research/reports/01-factor-lab.md: "In plain words", "Bottom line" and
   "For Phase 2"
5. research/literature/methods.md and research/literature/<ws-XX-name>.md

Work in a git worktree on branch research/ws-XX-<name>. Write only inside
the paths Section 9 allows for your workstream. Do not push.

Two rules of the lab, in short:
- BOTH BARS. A figure clears the bar only if its |t| is above the exact
  Student's t at its effective dates AND above the noise bar, the |t| that
  5% of sticky noise features are beyond on the same names, months and
  returns. A row with no noise bar has no verdict; the harness gives the
  verdict, you do not.
- IDENTITY. A price series is a company's own only while SEC's dated lists
  carry its number under the ticker. A company is never guessed: take
  prices, filings and returns only through the lab's doors.

The locks: the lock on 2016-2021 is lifted (WS00-H2016 has its result, and
it is never run again or varied). The lockbox is not: no new feature gets a
return entered in a month from June 2024 on until Phase 3. The returns
function refuses one. Do not work around it.

0. Run /mcp and check the skills list. Use the tools Section 9A assigns to
   your workstream, within the limits in research/data/LIMITS.md. Connectors
   are for exploring and spot-checking; data that feeds a backtest goes
   through the client layer into the cache. A pull needs a dry run with its
   call count shown to the owner first.
1. Read the literature report for your area (above). If a paper you need is
   not in it, find it and write a note on it.
2. Brainstorm: take the starting hypotheses in Section 7 and add at least 10
   of your own.
3. Register the ones worth testing in research/registry/ws-XX.yaml, each
   with its predicted sign and its tier (A or B), BEFORE computing any
   result. Record every variant you try, the failures included.
4. Build features through the lab's feature interface and evaluate them only
   with the harness (use the evaluate-factor skill), on discovery and
   validation months, in both the S&P 500 and the S&P 400.
5. Write research/findings/ws-XX.md in the Section 8 template. Include the
   failures. Check every number in it against its result file before you
   hand it over.
6. Append a short entry to research/LOG.md.

If you need data we don't have, check that it is free and point-in-time. If
it costs money, stop and list the options and prices for the owner. If you need a
harness change, write a request in research/requests/ instead of editing the
harness. If you find a data fault, apply the materiality rule (Section 6.5):
below the line, record it as a known limit; above it, bring it to the owner.
```

## What was dropped from today's prompt, said plainly

- "Read research/PROGRAM.md in full, then research/reports/00-audit.md and
  the lab's README": replaced by the reading list above.
- The sentence that refuses any return dated before September 2021: the
  lock is lifted.
- "open a PR for your branch with the GitHub tools": the standing rule is
  that nothing is pushed without the owner's word. If he wants PRs from
  workstream sessions, the line goes back in.
- The named skills in steps 1, 2 and 5 (exa:search, deep-research,
  superpowers:brainstorming, research-desk:citation-check and others) are
  left to Section 9A, which already assigns tools by workstream.
