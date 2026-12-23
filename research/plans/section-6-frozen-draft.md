# PROGRAM.md Section 6, as it would be frozen: a DRAFT for the owner

**APPLIED ON 12 DEC 2026, WITH THE OWNER'S CHANGES.** He approved this draft with
changes that afternoon, in writing (`research/CHANGELOG.md`, 12 Dec 2026,
"an afternoon session, 3:08pm"). `PROGRAM.md` Section 6 now holds the text,
in his words where he changed it, and with Delta as his name throughout, as
`PROGRAM.md` uses. Section 6 is frozen at Gate 1, after the audit has
checked it. This file is kept as the draft he read: nothing below is
changed. Where it and `PROGRAM.md` differ, `PROGRAM.md` is right.

Written 12 Dec 2026 by the lead session. THIS IS A DRAFT. `PROGRAM.md` is
not changed. Section 6 says changes to it "need Delta's written approval and
a note in `research/CHANGELOG.md`", and that it is "frozen once Phase 1
ends". Before it is frozen, what Phase 1 decided has to be in it, so that
the frozen text is the rule the harness enforces. Nothing below is new: each
line is a ruling of the owner's that is already in the registry, with its date
and where it is recorded.

How to read it: each block names the subsection, says what the text reads
today, and gives the words proposed. On his approval the lead makes the
edits in one commit with a changelog note.

## 6.1 Setup

**Horizons.** Today: "1, 3, 6, 12 months. The 1-month horizon is primary".
Proposed, added after it:

> In the lab a hold is counted in trading days: 21, 63, 126 and 252. A hold
> of 21 trading days is the 1-month horizon, and it is the only one judged
> on every month. At 63 and 126 trading days a figure is judged only on
> dates whose holds do not overlap: the window's first month and every third
> or sixth month after it, the offset fixed before any result. The other
> offsets are shown beside it with no verdict. At 252 trading days there are
> figures only: the mean IC at each offset, no t and no verdict. (the owner, 8
> Dec 2026; registry `phase-1.yaml`, `remedy_for_holds_longer_than_the_step`.)

## 6.2 Metrics every report must include

**Item 1.** Today it asks for the mean rank IC, "its t-statistic (Newey-West
standard errors ...)", the effective number of observations and the
Student's t critical value. Proposed, added after it:

> A figure that gets a verdict must clear BOTH bars: the exact Student's t
> at its effective dates less one, and the noise bar, the |t| that 5% of
> 4,000 sticky noise features are beyond on the same names, months and
> returns. The report gives both bars, the t, and the share of the noise
> beyond it. A figure with no noise bar has no verdict. (the owner, 8 Dec 2026;
> gate P1-G8.) Why: gate P1-G7 did not pass. On the real returns 7.25% of
> sticky noise clears the Student's bar alone at 21 trading days, where 5%
> is honest. The platform's t and the Newey-West t at a hold longer than 21
> trading days are not calibrated: they stay in the result file, with no
> verdict, and are left out of the written report.

**Item 6, costs.** Today: "start at 10 bps per side for S&P 500 names and
more for mid caps". Proposed in its place:

> 10 basis points a side for the S&P 500. 20 for the S&P 400, with the
> figure at 10 shown beside it. An index with no registered cost is refused,
> not costed at a default. (the owner, 7 Dec 2026; registry `phase-1.yaml`,
> `decisions_added_7_dec_2026`, `costs`.)

## 6.3 Time splits

**The pre-September-2021 lock.** Today the section says no return dated
before 1 September 2021 is computed until `WS00-H2016`'s result is
recorded. Proposed in its place:

> The lock on 2016-2021 lifted on 10 Dec 2026, when the result of
> `WS00-H2016` was recorded (`research/registry/ws-00.yaml`): both indexes
> "not shown in 2016-2021". Returns and scores dated before 1 September 2021
> may be computed and read. `WS00-H2016` ran once. It is not run again and
> not varied, and its result stands with the data it ran on.

**The lockbox.** No change: June 2024 on stays locked for every new feature
until Phase 3, and the returns function refuses.

(The same lock is also worded in `CLAUDE.md`, in prompt 11.2 and in the red
team's checklist. Those change at the merge, on his word.)

## 6.4 Promotion thresholds

Today the two tiers are judged "against Student's t at the effective
degrees of freedom". Proposed, added after the two tiers:

> How the harness reads these rules (the owner, 8, 11 and 12 Dec 2026):
>
> - **Where a tier asks for a bar, both bars.** "Clears the 5% two-sided
>   critical value ... on the 1-month horizon" is the headline rank IC at 21
>   trading days on every month of the run, held to the Student's bar and
>   the noise bar at 5%.
> - **Tier B's bar** is both bars at 0.5%: the exact two-sided 0.5%
>   Student's t, and the |t| that 0.5% of 20,000 sticky noise features are
>   beyond (gate P1-G10). A run that wants a Tier B verdict asks for it.
> - **Where a tier judges a row by its sign, it is judged by its sign.**
>   "Has the predicted sign in discovery and validation": each of the two
>   split rows reads whether its mean IC is on the side the feature's
>   registration predicts. "Has positive incremental IC": the incremental
>   row reads whether its mean IC is in the predicted direction (its mean
>   times the feature's predicted sign is above zero; the harness does not
>   orient a feature). Each row's noise bar is shown beside it, and no
>   verdict is taken from it (gate P1-G9 checked those bars).
> - **The verdicts at 63 and 126 trading days stay**, by both bars on the
>   fixed offset. They are not part of a tier's rule.
> - Every other row of a report (the lockbox's, sector-neutral,
>   size-neutral, by sector, by three-year block, by market direction, every
>   row at a longer hold) is figures with no verdict.

CHANGED LATER ON 12 DEC 2026, after this draft was put to him. As first
written this block read the incremental row to the letter ("above zero")
and asked him which he wanted. His answer that morning: "Incremental row:
'in the predicted direction'." The harness was changed and the bullet above
now says so. Nothing else of this draft was changed after it was put to
him, and nothing of it is applied.

## New: 6.5 Data and identity

Proposed as a new subsection, so that the rules the lab enforces on its
data are in the frozen text:

> - **The identity rule.** A price series is a company's own only while
>   SEC's dated lists carry its company number under the ticker; before 2021
>   it rests on the change log and on two answers, asked as of two days,
>   being one series. The length of an answer is never the reason to keep
>   it. A company is never guessed. (the owner, 3 Dec 2026; registry `ws-00.yaml`,
>   `price_series_identity`.)
> - **One door.** Prices come through `research.lab.prices`, returns through
>   `research.lab.returns`, and a feature reads only what the feature
>   interface hands it, cut off at its as-of day.
> - **Data faults found during Phase 2: the materiality rule.** An item that
>   touches no member month, or moves no member hold by more than 1%, is
>   recorded as a known limit without asking. An item above that line is
>   brought to the owner, and a fix goes into the lab's tables only after it is
>   recorded with what it touches. The size is read from price levels, never
>   from a return. (the owner, 8 and 10 Dec 2026; registry `phase-1.yaml`,
>   `what_is_brought_to_the_owner`, `the_materiality_rule_for_phase_2`.)
> - **A rule, tolerance or sample is written down and committed before the
>   data it judges is read. A result file is never written over.**
>   (`research/RULES.md`.)
