# WS-06 hand-over: price-based signals

Written 23 Dec 2026, from 8:50pm NZ (from the clock), after the last of the 13
entries was run. It replaces the one before it.

## Where it stands

- **All 13 entries are done, each once in both indexes, and every one is "not
  shown".** None of the 26 reports is stamped. None is run again.
- **No entry meets Section 6.4's rules for promotion**: each fails at the first
  one, the S&P 500's headline. The largest t is 0.98 (WS06-BOLL), where the
  lower of its two bars is 2.87.
- The program's count of tests goes from 42 to 54.
- No findings report is written yet. Nothing is pushed.

## The 13

From each entry's two reports in `results/`, `<ENTRY-ID>_sp500.json` and
`_sp400.json`. The hold is 21 trading days. The bars are at the entry's tier: 5%
for A, 0.5% for B. The two sign columns and the incremental one say whether the
predicted sign holds, with the mean IC: no verdict is taken from their size.

| Entry | Tier | Months | IC | t | Student's bar | Noise bar | Verdict | Sign, discovery | Sign, validation | Incremental IC | S&P 400: on the predicted side | S&P 400: clears both bars at 5% | New each month, 500 / 400 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| REV1M | A | 99 | +0.0152 | 0.85 | 1.98 | 2.26 | not shown | yes (+0.0222) | no (-0.0001) | yes (+0.0077) | yes (+0.0052) | not asked | 79% / 79% |
| LOWVOL | A | 88 | +0.0126 | 0.45 | 1.99 | 2.18 | not shown | no (-0.0052) | yes (+0.0455) | yes (+0.0066) | yes (+0.0132) | not asked | 8% / 7% |
| SEASON | A | 88 | -0.0195 | -1.21 | 1.99 | 2.23 | not shown | no (-0.0390) | yes (+0.0164) | no (-0.0192) | no (-0.0275) | not asked | 80% / 79% |
| HIGH52 | A | 88 | +0.0089 | 0.35 | 1.99 | 2.19 | not shown | yes (+0.0020) | yes (+0.0217) | yes (+0.0139) | yes (+0.0086) | not asked | 48% / 44% |
| REVIND | B | 99 | +0.0122 | 0.92 | 2.87 | 3.28 | not shown | yes (+0.0191) | no (-0.0030) | yes (+0.0068) | yes (+0.00005) | no | 78% / 77% |
| INDMOM | A | 94 | +0.0164 | 0.95 | 1.99 | 2.25 | not shown | yes (+0.0176) | yes (+0.0139) | yes (+0.0167) | yes (+0.0036) | not asked | 36% / 37% |
| GOLDEN | B | 91 | +0.0038 | 0.16 | 2.88 | 3.16 | not shown | yes (+0.0051) | yes (+0.0013) | yes (+0.0112) | no (-0.0020) | no | 22% / 23% |
| RSI | B | 96 | +0.0123 | 0.74 | 2.87 | 3.18 | not shown | yes (+0.0204) | no (-0.0047) | yes (+0.0086) | yes (+0.0020) | no | 71% / 71% |
| MACD | B | 96 | +0.0037 | 0.22 | 2.87 | 3.23 | not shown | yes (+0.0054) | yes (+0.0002) | no (-0.0047) | yes (+0.0043) | no | 83% / 83% |
| BOLL | B | 99 | +0.0144 | 0.98 | 2.87 | 3.27 | not shown | yes (+0.0248) | no (-0.0084) | yes (+0.0111) | yes (+0.0046) | no | 81% / 81% |
| LOWIVOL | B | 100 | +0.0122 | 0.71 | 2.87 | 3.28 | not shown | no (-0.0004) | yes (+0.0403) | yes (+0.0187) | yes (+0.0168) | no | 59% / 57% |
| STEADY | B | 88 | +0.0054 | 0.27 | 2.88 | 3.17 | not shown | yes (+0.0025) | yes (+0.0107) | yes (+0.0060) | yes (+0.0063) | no | 21% / 23% |
| RESMOM | B | 64 | -0.0083 | -0.32 | 2.91 | 2.89 | not shown | no (-0.0346) | yes (+0.0197) | no (-0.0056) | yes (+0.0096) | no | 31% / 33% |

Where each figure is: `verdict_at_the_registered_tier` (t, `students_bar`,
`noise_bar`, `reads`); `by_horizon/21/ic/mean`; `by_horizon/21/by_split`;
`by_horizon/21/incremental/ic/mean`; the S&P 400's `the_sp400s_clause`;
`turnover/mean`.

**What "not shown" means here.** On about 90 months a mean IC of roughly 0.024
to 0.043 is needed for a t of 2 (`CANDIDATES.md`). The papers' effects in large
stocks are mostly smaller. So these runs do not show that the ideas are worth
nothing: they show nothing large enough to be seen.

## How the 12 were made

- Registered together in `77cfa86`, before any was built. Tier A: LOWVOL,
  SEASON, HIGH52, INDMOM. Tier B: REVIND, LOWIVOL, GOLDEN, RSI, MACD, BOLL,
  STEADY, RESMOM (project decisions, 23 Dec 2026; the check behind them is in
  `CANDIDATES.md`, "The tier check"). No tier B entry has a reason for one index.
- The features and their tests are in `d266a4d`. On blank stubs 88 of the 121
  tests of the features failed.
- **Before any run, on closes only, each feature gave the list's own values**
  (`candidate_shapes.py`) for every member month of both indexes, 50,953 and
  40,400: the same names blank, every value equal to the last digit
  (`results/features_match_*.json`, `41fadc0`).
- Each run's files were committed before the next run. All ran on the pinned
  engine, from a clean copy.

## What is in the folders

| File | What |
|---|---|
| `CANDIDATES.md` | The list, its definitions, the decisions on it and the tier check |
| `candidate_shapes.py`, `results/candidate_shapes_*.json` | History, overlap and turnover of the ideas. No return |
| `features_match.py`, `results/features_match_*.json` | The 12 features beside the list's own script. No return |
| `rev1m_run.py`, `run_entry.py` | The run scripts. Not run again |
| `results/WS06-*` | Six files an entry |
| `research/literature/ws-06-additions.md` | Papers beyond the literature report |
| `research/lab/features/ws_06/` | One file a feature; `parts.py` is what several share |
| `tests/research/ws_06/` | The tests; `made_up.py` makes their closes |
| `research/registry/ws_06.yaml` | The 13 entries, with their results |

## For the findings report, under "Data"

- Low-risk features (LOWVOL, LOWIVOL) are judged on plain returns.
- SIC codes are today's, applied to the past (WS00-L1): REVIND, INDMOM. They
  have values for about 87% and 81% of the members.
- A feature's own closes have no dividends in them, where the papers' returns do.
  SPY's, in LOWIVOL and RESMOM, have.
- **Equal values cut by ticker.** INDMOM gives a whole industry one value and
  STEADY gives many names the same one: at 21 days equal values cross the top
  fifth's edge in 92 of 94 and 74 of 88 months in the S&P 500 (91 of 94 and 67 of
  88 in the S&P 400). Their quintile, top fifth and turnover rows partly follow
  the alphabet. The rank IC does not.
- RESMOM has 64 months, the fewest: only a large effect could be seen.

## New places where the rules, the skill or the code are unclear

The 18 of the last hand-over are settled and are not repeated.

1. **The tier rule does not cover a definition that is on Chen and Zimmermann's
   list and rated neither clear nor likely, beside a close relative that is
   clear.** LOWIVOL was one (theirs: IdioVolCAPM, "indirect"; IdioVol3F, clear).
   Settled as tier B for this entry only. The skill does not say it.
2. **How far a window may differ and the idea still be theirs is not written.**
   LOWVOL reads a year where their RealizedVol reads a month, and is tier A.
3. **Their table can disagree with their code.** RealizedVol's written definition
   speaks of residuals; its code takes the plain standard deviation. Who checks a
   tier has to open the code.
4. **`research/literature/ws-06-additions.md` is out of date on one point**: its
   part on Chen and Zimmermann rests on the 2021 paper, which has not got the name
   RealizedVol. The file is now outside this workstream's paths.
5. **By-sector rows can be blank with no reason given.** For INDMOM a sector that
   is one industry has one value, so it has no ranking. The run prints a numpy
   warning ("invalid value encountered in divide") and the report leaves the row
   blank. The headline is not touched.
6. **The S&P 400's clause is a sign and nothing more.** REVIND reads "on the
   predicted side: yes" on a mean IC of 0.00005.
7. **How a decision is to be worded.** `RULES.md` asks a new line to say "the
   owner". This session's records say "a project decision" and give no starter
   prompt, only what comes next, as decided for this workstream on 23 Dec 2026.

## What comes next

- The lead's check of the branch and the FDR step across the program. Each S&P
  500 report holds its input, `fdr_input/p`: the smallest of the 13 is 0.2807
  (SEASON, on the wrong side).
- The findings report, `research/findings/ws_06.md`, is not started: whether and
  when is open.
- No further WS-06 entry is registered or proposed. Any new one, or a changed
  definition, is a new idea and a decision of its own.
