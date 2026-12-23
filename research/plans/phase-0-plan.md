<!-- Copied into the repo on 2 Dec 2026 from the planning session, unchanged below this line.
     Approved by the owner on 2 Dec 2026 with the review changes and the two additions it already contains.
     Progress against it is in research/HANDOFF.md and research/LOG.md. -->

# Plan: Phase 0 of the research program (audit and baseline autopsy)

## Context

`research/PROGRAM.md` asks the lead session to audit what the platform's evidence
really rests on before any new research starts. The worry is that some of today's
headline numbers (score IC about +0.05, valuation t about 3.1, mid caps +0.015) may
be inflated or wrong, and every later phase builds on them.

This plan covers **Phase 0 only**. It ends at the Phase 0 gate with
`research/reports/00-audit.md` for the owner's review. Phase 1 (the Factor Lab) gets its
own design, ADR and written plan after the gate.

Phase 0 changes **no** production code, schema, bot, schedule or production data.
Everything new lives under `research/` and `tests/research/`.

Rough size: 8 to 11 working sessions, plus a few hours of background downloads.

## What the read-only exploration already settled

These go in the audit as findings. They also shape the work below.

1. **Survivorship is confirmed in the code for both universes.** Today's lists
   (`engine/data/sp500.txt`, `sp400.txt`) are applied to every past date
   (`engine/universe.py:20-24`). Each refresh deletes the names that left. The file
   headers only log changes since July (S&P 500) and October (S&P 400) 2026, so
   they cannot rebuild history. What is left is to *measure* the bias.
2. **Likely stock-split look-ahead in historical valuation.**
   `engine/screener_history.py:146` multiplies a split-adjusted price by shares as
   originally reported. Before a later split, P/E, P/B and P/S come out too low, so
   stocks that went on to split (after rising) look cheap in advance. This bears
   directly on valuation's t of about 3.1. Not yet tested on data.
3. **Two more reconstruction faults to measure:** EPS growth is compared across a
   split (a 4:1 split reads as −75% growth for a year), and trailing-12-month sums
   can skip the fourth quarter (`edgar_fundamentals.py:44,142`,
   `screener_history.py:59-62`).
4. **The validated score has four factors, not six.** Sentiment and analyst are off
   in the monthly job (`scripts/validate_universe.py:99,123`).
5. **The historical rebuild never got the blank-sector fix**
   (`screener_history.py:86-99` silently falls back to a default sector), and no
   count of affected scores was ever kept.
6. **No history of live scores exists.** The weekly leaderboard is one blob per
   universe, overwritten each week. The three score bots cannot be replayed on the
   scores they really traded.
7. **Financial Datasets connector: no plan, $0 balance.** Its delisted-price test
   cannot run for free.
8. **PROGRAM.md figures that do not match the repo:** t = 2.05 (repo: 2.15 in Oct,
   1.99 on 1 Nov); a 2.58 multi-factor bar (the code computes about 2.76 for four
   factors at 19 degrees of freedom); valuation t = 3.12 (repo: 3.08); 15 data
   clients (14 exist); "holdout looked at twice" (the experiment log says never
   touched). No committed code produces the "two-thirds selection, one-third
   sector" split or the paired test.
9. **No page-view logging exists**, so the usage audit can only use table rows,
   timestamps, cache keys and job history.
10. **`scripts/check_fills.py` calls `init_db()`**, which is not safe to point at
    the production owner URL. Fill grading is done by a read-only research script.

## Decisions

The owner's answers:

- **2016–2021 is treated as untouched.** Phase 0 computes no score-versus-return
  number before the start of the current five-year window. Raw data for earlier
  years may be downloaded (that is not a result). The audit notes the record is
  unclear and pre-registers the one-time test for Phase 1.
- **Stopgap:** one read-only copy of the current leaderboard, analyst and validation
  blobs at the start. The recurring snapshot job is only proposed.
- **Delisted prices:** test free routes only. Financial Datasets goes in the priced
  options table as untested.

The owner's changes on review (2 Dec 2026):

1. **Order.** The split test and the survivorship stages run before the score-bot
   backtests. The score bots are backtested on corrected scores, with the
   uncorrected result beside them. Golden cross runs as planned.
2. **Market-cap correction** = raw unadjusted close (no split or dividend
   adjustment) × the share count at that date.
3. **Membership tolerance.** The acceptable error in member count per date is
   written down for each index before membership is rebuilt. S&P 400 data quality
   is reported separately.
4. **`lab0` is written so Phase 1 can absorb it,** not rewrite it.
5. **Commits** go to branch `research/phase-0` after Gate 1, Gate 2 and each
   finished step. No Claude attribution. No push, and nothing to `main`, without
   the owner.
6. **"The validated score has four factors, not six"** goes near the top of the
   report.

One point to confirm on change 2. The owner asked that forward returns "stay
dividend-adjusted". **Today they are not:** the validation uses split-adjusted
prices with no dividends (`alpaca_client.py:286-295`, `adjustment="split"`;
`screener_validation.py:80-89`). So the plan is:

- Gate 2 reproduces the stored numbers on the same price-only returns, because
  otherwise it cannot match.
- Every new measurement reports **total returns (dividends included) as the main
  figure**, with price-only beside it, paired per date. The audit states how much
  the switch moves the IC (valuation is the factor most likely to move, since
  cheap stocks pay more dividends).

My calls (say if any is wrong):

- Research code runs the **existing engine functions unmodified** against a scratch
  SQLite file, `research/data/scratch/lab.db`, so cache writes cannot reach
  production or `db/investment.db`.
- Data that feeds a number is pulled **from the source** (SEC EDGAR, Alpaca) into
  `research/data/raw/<source>/` with a manifest, as PROGRAM.md Section 9 requires.
  Production is read only for small things: stored results, bot tables, sector
  profiles, spin-off adjustments, sizes.
- **Alpha Vantage budget: at most 8 of the 25 daily calls** (1 delisted list, 1 list
  at a past date, up to 6 delisted price tests). No production job uses this key.
- `.gitignore` gets exceptions so `research/data/LIMITS.md` and the manifests can be
  committed while the data stays ignored.
- Tests for research code live in `tests/research/`, so the existing isolation in
  `tests/conftest.py` covers them. Never outside `tests/`.
- Long pulls run in the background on the owner's PC and can resume.
- **How `lab0` stays absorbable (change 4):** pure functions with no script logic
  in the modules; everything keyed on SEC CIK; outputs as Parquet (`pyarrow` is
  already installed) in the column layout PROGRAM.md gives for the Phase 1 universe
  table; forward returns at 21, 63, 126 and 252 trading days from the start; the
  raw cache and manifest layout from PROGRAM.md Section 9. Phase 1 can then move
  the package to `research/lab/` and build on it.

## Skills and tools

Checked in this session. Present: `superpowers:*`, `engineering:tech-debt`,
`engineering:architecture`, `research-desk:decision-matrix`,
`anthropic-skills:skill-creator`; Alpha Vantage, FMP, Financial Datasets (unfunded)
and GitHub connectors. **Not usable now:** Exa (needs sign-in via `/mcp`),
browser-use and the Research Desk reference lookup (failed to connect). None blocks
Phase 0.

Used in Phase 0: `brainstorming` (done for this plan; again before the snapshot
design), `test-driven-development` (every research module), `systematic-debugging`
(any failure, and any IC that looks too good), `engineering:tech-debt` (usage
audit), `research-desk:decision-matrix` (delisted data, snapshot store),
`verification-before-completion` (before the report is called done).

## Steps

### Step 0. Setup, guard and stopgap

- Create branch `research/phase-0` from `main`. Commit there after Gate 1, Gate 2
  and each finished step.
- Create `research/LOG.md`, `research/CHANGELOG.md`, `research/registry/ws-00.yaml`,
  `research/data/LIMITS.md`, `research/reports/`.
- `research/lab0/guard.py` (test first):
  - sets `DATABASE_URL` to the **absolute** scratch path **before** any `engine` or
    `db` import, because `engine/config.py:16` loads `.env` on import and `.env`
    has its own `DATABASE_URL`;
  - calls `configure(url)`, then asserts the engine is SQLite and its file path is
    the scratch file (`describe_connection()` cannot tell two SQLite files apart,
    `db/session.py:182-183`); checks again on exit.
- `research/lab0/prod_read.py`: read-only production helper using the existing
  pattern (`SET TRANSACTION READ ONLY`, close at once;
  `scripts/check_app_role.py:45-55`).
- One read-only copy into `research/data/raw/prod_snapshot/<date>/`, with a
  manifest: `leaderboard:*`, `universe_validation:*`, `wf_points:*`, `reco:*`,
  `target:*`, `profile:*`, `spinoff_adjustments`, `price_mode:*`, and the bot and
  creator tables. Measure database size and row counts.
- Seed the scratch database with the profiles and spin-off rows, so prices and
  sectors match production's.
- Preflight that fails loudly: SPY bar count, one SEC facts fetch, zero blank
  sectors.
- **Pre-register WS-00** in `research/registry/ws-00.yaml` before computing
  anything: each question, the statistic, what each answer would look like, and the
  split correction fixed on accounting grounds before any IC is seen.

### Step 1. Provider limits (`research/data/LIMITS.md`)

One row per provider: the 14 clients plus Gemini, Hugging Face, Alpha Vantage, FMP
and Financial Datasets. Columns: documented limit (with the source page), limit in
our code, measured behaviour, cost. Sources: provider docs, code constants
(`edgar_client.py:24`, `warm_cache.py:43`, `supadata_client.py:9-12`), and one cheap
call each where the provider reports its limit in the response.

### Step 2. Rebuild loop and reproduction

- `research/lab0/rebuild.py`: a short date-by-date loop that mirrors
  `screener_validation.universe_walk_forward` (`:436-466`) and calls the same
  `screener_history.historical_raw_data` and `score_reconstructed_batch`. It is
  needed because the engine's loop drops names without counting them, cannot take
  past members, and only does calendar-day horizons. It always passes the sector in
  and logs rows in, rows out and percent missing by date and sector.
- **Gate 1:** identical scores to `universe_walk_forward` on 20 tickers.
- Cold pull for about 900 names (SEC facts, adjusted and raw Alpaca bars), frozen
  under `research/data/raw/` with manifests. About 1 to 2 hours, resumable.
- **Gate 2:** reproduce the stored S&P 500 IC and t (and the S&P 400 one, if it is
  stored) from the copied `wf_points` and from the fresh rebuild. A mismatch is
  debugged, not explained away.

### Step 3. Survivorship (first real result)

Staged, so there is a number at each stage even if delisted prices never arrive.
Membership is keyed on SEC CIK with rename chains (TCBI to TXCP is not an exit).

0. **Tolerance first.** Before any rebuild, write in `research/registry/ws-00.yaml`
   the acceptable error in member count per date for each index, and what happens
   to a date that misses it (flagged and left out of the headline, never silently
   kept).
1. **Membership by date.** Replay public change tables backwards from today's
   lists for both indexes; cross-check against index-fund holdings by date. The
   member count at each date (about 500 and 400) is the error meter. Report, per
   date: today's names that were not yet members, and past members missing today,
   by reason. **S&P 400 data quality gets its own section:** how complete its
   change history is, how many dates meet the tolerance, and how far back it can
   be trusted.
2. **Members only.** Re-measure using only names that were members on each date,
   assigning each name to the index it was in *then* (a 2022 mid cap now in the
   S&P 500 counts as a mid cap in 2022). Needs no new prices.
3. **Add past members that still trade.**
4. **Delisted names.** Alpha Vantage `LISTING_STATUS` gives symbols and dates. Test
   price history for about 12 delisted former members (takeovers and failures) on
   Alpaca, yfinance, Alpha Vantage and FMP. Add what is free. For the rest, give
   scenarios by exit type, calibrated on the names that were found, with the
   assumption stated. Forward returns use a delisting rule, so a dead stock is
   never scored on stale prices as a 0% return.
5. Every stage is compared **paired, per date**, with the same statistics code
   (`per_date_ics`, `cross_sectional_ic`, `t_critical`). Report the IC change and
   the top-quintile return over the equal-weight universe, since returns are hit
   harder than ICs.
6. Decision matrix for the owner: stay free with a stated bias, or a paid source (Tiingo,
   EODHD, Sharadar, Polygon, FMP) with price, history and delisting coverage.

### Step 4. WS-00 baseline autopsy

Current five-year window, both universes, per-factor scores kept.

1. **Split test, as a 2×2 with survivorship** (both favour future winners). Count
   ticker-dates with a later split, by year. Re-measure valuation and the composite
   with the market cap corrected: **raw unadjusted close on the as-of date × the
   share count known at that date**. Compare paired per date, and on unaffected
   rows alone. If a split falls between the share-count date and the as-of date,
   the split was already public on the as-of date, so the share count is adjusted
   by its ratio. Those rows are flagged and their count reported. Also count the EPS-across-split and skipped-Q4
   cases. **This runs before any score-bot backtest.**
2. **Per factor, per universe:** standalone IC, incremental IC (after removing the
   other factors), raw and sector-neutral, at 91 days (to match) and at 1 month
   (non-overlapping). Composite versus valuation alone.
3. **Mid-cap diagnosis:** the same table for the S&P 400, beside coverage by factor
   and sector, to separate "the market differs" from "the data is worse".
4. **Sector thresholds:** score with and without the sector overrides
   (`screener.using_scoring_mode`), paired.
5. **Calibration:** forward return by score band and by label (Strong Buy to Strong
   Sell), with a monotonic check.
6. **Blank sectors:** count stored reconstructions on the default sector bucket, and
   re-measure with every sector filled.
7. **Sector labels and filing dates:** how many names changed sector over the
   window, and how many filings landed after the close on the as-of date.
8. **Own holdings:** explain the flipped signs (sample size, style concentration)
   from the neutral universe. No reweighting.
9. **XBRL depth:** first usable year per name and metric, both universes. This sets
   the Phase 1 time splits.

### Step 5. Feature usage audit (`engineering:tech-debt`)

One table: feature, evidence of use (row counts and last-used dates from
production, read-only; cache keys; job history from `gh run list` and
`cron.job_run_details`), maintenance cost (lines, tests, dependencies, failures),
value to the core purpose, and KEEP / MERGE / SIMPLIFY / CUT / MEASURE-FIRST.
Nothing is deleted. Where there is no evidence either way, the answer is
MEASURE-FIRST with a proposed page-view counter for the owner to approve.

### Step 6. Bot audit and backtests

- **Live audit, per bot:** rules as coded; every decision and refusal from
  `bot_decisions`; return versus SPY on the same dates (the page uses two different
  starting points for the bot and for SPY; checked here), volatility, drawdown,
  turnover; cost drag from fills graded against the open (logic of
  `scripts/check_fills.py:88-137`, run read-only); a look-ahead check on each input.
- **Simulator** (`research/lab0/bot_sim.py`): drives the **real** strategy `build`,
  `executor.plan`, `cushion_for`, `fund` and `risk.check_order`. Only the broker and
  the journal are simulated (orders fill at the next open; cost per side, default
  10 bps; the live run calendar).
- **Check the simulator against reality first:** replay Sep to Nov 2026 and compare
  fills, daily equity and cash refusals with the live journal, against tolerances
  written down beforehand.
- **Backtests:**
  - Golden cross: full SPY price history (price only, so not a score result), at
    next-open fills and 95% invested, to match the bot.
  - Top 15, Strong Buy threshold, top decile: run only after Step 3 and the split
    test. Rebuilt four-factor scores over the current five-year window, on the
    **corrected** scores and universe, with the uncorrected result side by side.
    Labelled as a proxy, with the measured agreement
    between four-factor and live six-factor ranks on the saved leaderboard (rank
    correlation, top-15 and top-50 overlap, count scoring 75 or more).
  - Creator conviction: only the mention history that exists, dated by when a
    mention was known, not when the video was published. The audit says how short
    it is; the back catalogue is WS-10 work.
- Report whether each bot's live result sits inside its backtest's range, with the
  Sharpe error bar and a Deflated Sharpe Ratio.
- Full-history score-bot backtests wait for the one-time 2016–2021 test in Phase 1.

### Step 7. Snapshot job proposal (design only)

What to capture daily or weekly (leaderboard scores and factor values, analyst
recommendations and targets, headlines and sentiment, short interest), measured row
sizes, and where to keep it. The database is near 354 MB of 500 MB, so the options
(new table, Supabase Storage, a private Hugging Face dataset) go in a decision
matrix. Nothing is built or scheduled without the owner's OK.

### Step 7b. Was 2016–2021 ever looked at?

Before Phase 0 ends, search the git history (all commits and deleted files), the
experiment log (`docs/scoring-experiment-plan.md`), the README history and any
stored results for an evaluation on 2016–2021 dates. Report exactly what was
searched and what was found. If it stays unknown, the Phase 1 pre-registration
says the period **may have been seen**: a pass there is supporting evidence, not a
clean holdout, and live forward data remains the decisive test.

### Step 8. Report and gate

Write `research/reports/00-audit.md`: bottom line first, with "the validated score
has four factors, not six" in the opening lines, then the five Phase 0
sections, the PROGRAM.md corrections, the pre-registration for the one-time
2016–2021 test, and the decisions waiting on the owner. Append to `research/LOG.md`.
Run `verification-before-completion`. **Stop for the owner's review.**

## Files

All new:

- `research/lab0/` — `guard.py`, `prod_read.py`, `membership.py`, `rebuild.py`,
  `returns.py`, `stats.py` (thin wrappers over the engine's statistics),
  `bot_sim.py`
- `research/workstreams/ws-00/` — one script per analysis, each writing a small
  result file the report quotes
- `tests/research/` — tests for every `lab0` module
- `research/data/raw/<source>/` with manifests; `research/data/LIMITS.md`
- `research/registry/ws-00.yaml`, `research/LOG.md`, `research/CHANGELOG.md`
- `research/reports/00-audit.md`
- `.gitignore`: exceptions for `LIMITS.md` and manifests

Reused by import, not rewritten:

- `engine/screener_history.py`: `historical_raw_data`, `score_reconstructed_batch`,
  `pit_fundamentals_metrics`
- `engine/screener_validation.py`: `per_date_ics`, `cross_sectional_ic`,
  `t_critical`, `bonferroni_t_threshold`
- `engine/data_sources/edgar_client.py`, `edgar_fundamentals.py`
  (`get_company_facts`, `pit_series_from_facts`)
- `engine/price_history.py`; `engine/screener.py` (`classify_sector_bucket`,
  `combine_factor_scores`, `using_scoring_mode`)
- `engine/bot/strategies/*.py` (`build`), `engine/bot/executor.py`,
  `engine/bot/risk.py`, `engine/bot/performance.py`, `engine/backtest.py`

## Verification

- `python -m pytest tests/research -q` passes, and the full suite still passes.
- The guard test proves research code cannot open production or `db/investment.db`.
- Gate 1 (identical scores on 20 tickers) and Gate 2 (stored IC and t reproduced)
  pass before any new number is reported.
- The bot simulator matches the live Sep to Nov journal within the stated tolerance.
- Every number in the report names the script and result file it came from, with
  rows in, rows out and percent missing by date and sector.
- Read-only check afterwards: production row counts unchanged, no open transactions.
- `git diff main...research/phase-0 --stat` shows changes only under `research/`,
  `tests/research/` and `.gitignore`. `main` is untouched and nothing is pushed.
- No commit message carries a Claude attribution line.

## Stops (ask the owner first)

Any production code, schema, bot, schedule or production-data change; any paid
sign-up or paid call; any score-versus-return number before the current window;
any new account, even a free one.
