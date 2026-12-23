# Was the score ever evaluated on 2016–2021? (Step 7b)

Searched 2 Dec 2026. Bottom line: **no trace of any evaluation on 2016–2021 dates
in the repo's history or in the stored results.** That is not proof it never
happened, because a run from a notebook, a chat or the Validation page with a
custom window would leave nothing behind.

## What was searched

| Where | How | Found |
|---|---|---|
| Git history, all branches, commit messages | `git log --all -i --grep` for "holdout", "hold-out", "2016" | Four commits. Two are the July 2026 experiment (below). Two are unrelated (the `copilot_app` role). |
| Git history, every change that added or removed "holdout" | `git log --all -S"holdout" -i` | Nine commits: the July 2026 experiment (4), a README update (20 Jul), an audit (27 Oct), and three on 2 Dec 2026 (PROGRAM.md, the methods review, this branch). |
| Git history, every change containing a 2016–2020 date | `git log --all -G"20(16-20)-MM-DD"`, excluding the universe lists and the literature review | Four commits. One is the feasibility line below. Three are test fixtures with made-up dates. |
| The experiment log | `docs/scoring-experiment-plan.md` | Line 56: "all 4 factors reconstruct at 2016-06-01" (a check that a score *can be built* at that date; no return, no IC). Line 192: "Holdout: NOT touched." Line 272: "Verdict: STOP. Holdout never touched." |
| Stored results in production (copy of 2 Dec 2026) | `universe_validation:*`, `wf_points:*`, `pooled_validation:*`, `validation_ic:*` | Both universe results cover 2021 onwards. The 500 `wf_points` rows are one window, 2021-09-01 to 2026-08-31. The two `pooled_validation` rows use a 730-day lookback (run July 2026). The six `validation_ic` rows are single tickers from July 2026. Nothing reaches back before 2021. |
| Scripts | `scripts/` and the whole repo for a script that runs a 2016–2021 window | None. The monthly job's lookback is 1,825 days. |

## Where "looked at twice" comes from

`research/PROGRAM.md` Section 4, added in commit `4d0724b` on 2 Dec 2026. The
README then cites PROGRAM.md for it (`README.md:108-111`, `:1116-1118`). Nothing
else in the repo supports it. The July 2026 experiment log says the opposite, and
it is the only first-hand record: both candidate changes failed on the 2021–2026
development years, so neither went on to the holdout.

A possible reading: "looked at twice" counts the two pre-registered changes that
were *planned* to be tested there. Only the owner can say.

## What this means for the Phase 1 pre-registration

The status is **not seen, as far as any record shows, but not provable**. Per
the owner's instruction of 2 Dec 2026, the one-time 2016–2021 test will be registered
as "may have been seen": a pass counts as supporting evidence, not a clean
holdout, and live forward data stays the decisive test.

One limit to state with it: the survivorship problem is worse the further back
the test goes, so that test must run on the corrected universe and the corrected
market cap, or it measures the errors as much as the score.
