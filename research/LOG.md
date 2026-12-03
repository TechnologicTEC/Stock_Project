# Research log

Short entries: date, workstream, what was done, what's next, blockers.

## 2026-12-02 · Lead · Phase 0, Step 0 (setup)

**Done**
- Read `research/PROGRAM.md`. Phase 0 plan approved by Tane with changes
  (order of work, market-cap correction, membership tolerance, `lab0` reusable by
  Phase 1, commits to `research/phase-0`, four-factor finding at the top).
- Branch `research/phase-0` created from `main`.
- `research/lab0/guard.py`: research code can only run against the scratch SQLite
  file. 7 tests.
- `research/lab0/prod_read.py`: read-only door to production. 23 tests pass;
  3 more need a real Postgres (`TEST_POSTGRES_URL`) and were skipped here.
- WS-00 pre-registered in `research/registry/ws-00.yaml` before any result.

**Found on the way**
- `.env`'s `DATABASE_URL` on this machine is a Postgres URL, not local SQLite as
  `CLAUDE.md` says. A research script without the guard would have connected to
  the hosted database.
- Financial Datasets connector: no plan, balance $0.00. Not usable for free.

- `research/lab0/manifest.py`, `seed.py`, `sectors.py`. Research tests: 49 pass,
  3 skipped (need Postgres). Full suite: 1,728 pass, 13 skipped.
- One read-only copy of production: 20 files, 9,005 rows, 23.8 MB, in
  `research/data/raw/prod_snapshot/2026-12-02/` (manifest tracked, data ignored).
  No connection left open afterwards (checked in `pg_stat_activity`).
- Scratch database seeded (1,051 profiles, spin-off adjustments, price mode).
  Preflight passes: 31 SPY bars, AAPL filing history, sector of every name.
  `db/investment.db` untouched (last modified 16 Oct 2026).

**Measured (all read-only)**
- Production database: 362.9 MB of 500 MB. `price_cache` 218 MB, `news_cache`
  61 MB, `fundamentals_cache` 52 MB, `api_cache` 17 MB.
- Stored S&P 500 result (run 1 Dec 2026, window 2021-09-01 to 2026-08-31): IC
  +0.050, t 2.05, 499 names, 30,027 points, 61 dates (20 effective). Bars: 2.09
  single, 2.76 for the four factors. Valuation +0.077, t 3.12. So PROGRAM.md's
  figures are right and the README is one run behind. Only the "2.58" bar differs.
- Stored S&P 400 result (run 27 Oct 2026, window 2021-07-28 to 2026-07-27): IC
  +0.015, t 0.72, 399 names. Valuation +0.056, t 2.49; profitability -0.031.
  Its stored factor bar is 2.5 (the old normal-based rule).
- `wf_points` holds the S&P 500 only (500 rows, one window). The S&P 400 points
  are not in production.
- Names scored on the generic valuation curves: S&P 500 64 of 500 (12.8%),
  S&P 400 68 of 400 (17.0%). All but one have a real industry that none of the
  sector keywords match ("Electrical Equipment" 40 names across both, then
  "Professional Services", "Building", "Road & Rail", "Packaging"). The live
  leaderboard's `n_no_sector` reads 0 because it only counts blank industries.
  Result file: `research/workstreams/ws-00/results/sector_coverage.json`.
- BKH has an all-null profile and a stale price (with NWE) on the 28 Nov
  S&P 400 leaderboard.

**Found on the way**
- `.env`'s `DATABASE_URL` on this machine is a Postgres URL, not local SQLite as
  `CLAUDE.md` says. A research script without the guard would have connected to
  the hosted database.
- Financial Datasets connector: no plan, balance $0.00. Not usable for free.
- There is no `target:` (price target) data in production at all: Finnhub
  refuses it (`capability:finnhub_price_target_unavailable` is set).

**Next**
- Step 1: `research/data/LIMITS.md`.
- Step 2: the rebuild loop, Gate 1, the cold data pull, Gate 2.

**Blockers**
- None.

## 2026-12-02 · Lead · Phase 0, Step 1 (provider limits)

**Done**
- `research/data/LIMITS.md`: one row per provider, each limit marked as from the
  provider's docs, from our code, or measured from a live response header.
- Measured: Finnhub 60 a minute, Alpaca market data 200 a minute, Alpaca paper
  trading 1,000 a minute (its docs say 200; the page is from 2022).
- Alpha Vantage calls spent so far: 0 of 25.

**Not verified** (listed at the foot of LIMITS.md): Finnhub's documented limit,
FMP's free limit, BigQuery's free allowance, Gemini's daily free requests, which
Supabase figure triggers read-only, delisted coverage at Tiingo and EODHD.

**Next**
- Step 2: the rebuild loop, Gate 1 (20 tickers), the cold data pull, Gate 2.

## 2026-12-02 · Lead · Phase 0, Step 2 (rebuild loop and the two gates)

**Done**
- `research/lab0/rebuild.py`, `edgar_raw.py`, `load.py`. Research tests: 63 pass,
  3 skipped. Full suite: 1,742 pass, 13 skipped.
- **Gate 1 passed.** 20 S&P 500 tickers, stored window: the research loop and the
  engine's `universe_walk_forward` give the same 1,220 points, every score, factor
  score and forward return identical. (`results/gate1.json`)
- **Gate 2(a) passed.** Recomputing from the copied points reproduces the stored
  1 Dec S&P 500 result exactly, all 28 figures. (`results/gate2a.json`)
- **Cold pull done.** 897 SEC company-facts files (204 MB, frozen, manifest
  tracked) and 1,324,225 daily bars for 901 tickers in the scratch database.
- **Gate 2(b) passed for both universes** (tolerance: IC within 0.005, t within
  0.30).
  - S&P 500: stored IC +0.050, t 2.05 | fresh +0.0499, t 2.05, the same 30,027
    points. 29,830 scores (99.3%) identical to production's stored points.
  - S&P 400: stored IC +0.015, t 0.72 (23,984 points, 399 names) | fresh +0.0148,
    t 0.73 (23,898 points, 397 names).
  (`results/gate2b_sp500.json`, `results/gate2b_sp400.json`; scored panels in
  `research/data/panels/phase0/`)
- Step 7b search done early: no trace of any evaluation on 2016-2021.
  (`results/holdout_2016_2021_search.md`)

**Coverage (rows in, rows out)**
- S&P 500: 30,500 name-dates in, 30,027 scored (98.4%), 473 with no score (names
  not yet listed or with too little filed). 488 to 499 of 500 scored per date.
  16 names were listed after the price span starts (APP, CEG, COIN, GEHC, GEV,
  HOOD, RDDT and others).
- S&P 400: 24,400 in, 23,952 scored, 265 no score, 183 no filings; 54 scored but
  with no forward return. 380 to 397 of 400 per date. 25 later listings.
  No filings at all for three names: BKH and NWE (no CIK under those tickers
  today) and OZK (SEC has no company-facts file for its CIK).
- Not scored, worst sectors: Telecom / Media 7.0% (S&P 500), Utilities 7.1%
  (S&P 400).

**Found in production (read-only; not changed)**
The 0.7% of S&P 500 scores that differ trace to six names whose cached prices in
production are wrong or incomplete. The fresh pull is continuous for all six.
- SNDK: 169 rows (13 Feb to 15 Oct 2025) at 8 times the right price, so the
  series shows a one-day fall of 87.5% on 16 Oct 2025.
- DD: 164 rows (27 Oct 2025 to 23 Jun 2026), all fetched on 29 Nov 2026, at one
  third of the right price: a 66.5% fall and then a 195% jump. These rows are
  inside the 12-month window the live momentum factor reads today. DD shows
  momentum 100 on the 29 Nov leaderboard (rank 411). No bot has traded DD.
- KLAC: 5 rows (13 to 17 Oct 2025) at 10 times the right price.
- KO and MSFT: 181 trading days missing (19 gaps, Jun 2021 to Mar 2025).
  PLTR and VEEV: 122 days missing (12 gaps, Jun 2021 to Oct 2023).
A whole-table scan found no other such cliff on a universe name and no other
gaps. (`results/prod_price_cache_check.json`)
The effect on the validation IC is under 0.001. The effect on those names' own
scores is large (SNDK momentum 0 stored, 100 fresh, on 9 Nov and 9 Dec 2025).

**Next**
- Step 3: survivorship. Membership tolerance is already in the registry.
- Raw and total-return bars back to 2016 still to pull (needed for the split
  test and the total-return comparison).

**Blockers**
- None. The production price rows above are Tane's call.

## 2026-12-02 · Lead · Alpha Vantage call log

Budget: 8 of the 25 free calls a day (LIMITS.md). Each call is written here before it is made.

1. `LISTING_STATUS`, `state=delisted`: the list of delisted US symbols with dates, for survivorship stage 4.
2. `TIME_SERIES_DAILY` for SIVB (failed March 2023): does the free key return a delisted failure's history?
3. `TIME_SERIES_DAILY` for FRC (failed May 2023): the same question for a second failure.
4. `TIME_SERIES_DAILY` for KVUE (taken over October 2026): the same question for a takeover.

## 2026-12-02 · Lead · Phase 0, Step 3 (survivorship, stages 1 and 2)

**Done**
- `research/lab0/membership.py` (change-log parser, replay, aliases) and
  `research/lab0/stats.py` (paired per-date comparison, returns by score group).
  Research tests: 89 pass, 3 skipped. Full suite after merging `main`: 1,778 pass.
- Raw data added, each with a tracked manifest: three Wikipedia pages (wikitext),
  Alpha Vantage's delisted list (9,660 symbols), SEC filing indexes for 898
  companies (21 MB).
- `main`'s price fix (`c6893a8`) merged into this branch. Gate 1 and Gate 2(b)
  re-run on it: both pass with the same figures as before.
- The price-cache fix session finished: production rows for the six names are
  corrected and the code fix is live.

**Stage 1: membership by date** (`results/membership_stage1.json`)
- Rebuilt lists hold exactly 500 and exactly 400 companies on all 61 dates of each
  window. Registered tolerance: 5 and 12.
- S&P 500, first date (1 Sep 2021): 80 of today's names were not yet members (22
  of them were mid caps then). 82 members of that day are missing from today's
  list: 51 moved to a smaller index, 28 taken over, 2 failed, 1 other.
- S&P 400, first date (28 Jul 2021): 184 of today's 400 names were not yet
  members. 184 members are missing today: 108 moved to a smaller index, 46 taken
  over, 27 moved up to the S&P 500, 1 failed, 2 other.
- Over the whole window: 94 past S&P 500 members and 229 past S&P 400 members are
  absent from today's lists.
- Cross-check against the S&P 500 page's "Date added" column: 99.7% agreement.
  (`results/membership_date_added_check.json`)
- **S&P 400 data quality:** its change log starts in January 2012 and, after the
  parser fix, reads all 628 rows. The count check passes on every date in the
  window. There is no independent check for it: no date-added column and no
  holdings list. Going back to 2016 the unaliased log leaves 25 unresolved rows
  (420 names instead of 400), so earlier years need more alias work.

**Stage 2: today's names that were members then (B) against today's list (A)**
(`results/survivorship_stage2.json`; grid R: every 30 days, 91-day price-only
return; paired per date; bar 2.09)

| | A: IC (t) | B: IC (t) | A - B (t) |
|---|---|---|---|
| S&P 500 composite | +0.0499 (2.05) | +0.0446 (1.78) | +0.0052 (1.18) |
| S&P 500 valuation | +0.0772 (3.11) | +0.0675 (2.60) | +0.0097 (2.00) |
| S&P 500 growth | +0.0191 (0.73) | +0.0156 (0.60) | +0.0035 (0.60) |
| S&P 500 profitability | -0.0273 (-1.50) | -0.0121 (-0.59) | -0.0152 (-1.53) |
| S&P 500 momentum | +0.0331 (0.84) | +0.0190 (0.50) | +0.0140 (1.90) |
| S&P 400 composite | +0.0148 (0.73) | +0.0144 (0.71) | +0.0004 (0.05) |
| S&P 400 valuation | +0.0551 (2.47) | +0.0696 (2.85) | -0.0146 (-1.35) |
| S&P 400 growth | -0.0082 (-0.32) | -0.0097 (-0.41) | +0.0015 (0.17) |
| S&P 400 profitability | -0.0328 (-1.67) | -0.0176 (-0.89) | -0.0152 (-1.37) |
| S&P 400 momentum | +0.0206 (0.50) | -0.0054 (-0.13) | +0.0261 (2.95) |

- Names per date: S&P 500 A 492, B 458. S&P 400 A 392, B 311.
- Today's names that were not yet members returned +15.1% per 91 days (S&P 500,
  42 names a date) and +13.3% (S&P 400, 96 names a date), against +3.0% and
  +4.7% for the whole of today's list.
- Mean 91-day return of the equal-weight universe: S&P 500 +3.03% (A), +2.19%
  (B). S&P 400 +4.69% (A), +2.94% (B).
- Top fifth by score minus the universe: S&P 500 +1.58 (A), +1.19 (B). S&P 400
  -0.98 (A), +0.48 (B).
- **B is still a survivor set.** It holds 91% of true S&P 500 members on average
  (86% on the first date) and 78% of true S&P 400 members (59% on the first
  date). The members that left both lists are stages 3 and 4.

**Delisted prices (stage 4, source test only)** (`results/delisted_price_test.json`)
- Sample by the registered rule: 10 names (6 S&P 500, 4 S&P 400).
- Alpaca, existing keys: daily history to the last trading day for all 10.
- yfinance: none before removal. FMP connector: refused both names tried.
- Alpha Vantage: SIVB and KVUE returned, FRC refused. Its delisted list lacks
  FRC, SBNY, SIVB and LNW.
- Alpha Vantage calls used today: 4 of 25.

**Next**
- Stages 3 and 4 together: add the 94 and 229 past members (prices from Alpaca by
  old ticker with a date bound, SEC filings by CIK found from the company name,
  sector from the SEC industry code), then re-measure.
- Then the split test (Step 4.1), before any score-bot backtest.

**Blockers**
- None.

## 2026-12-02 · Lead · Phase 0, Step 3 (survivorship, stages 3 and 4)

**Done**
- Method written into the registry (WS00-U1 `stages_c_d_method`) before any price
  or return for the added names was pulled.
- New tested modules: `lab0/identity.py` (which company a ticker meant on a past
  date), `lab0/returns.py` (forward return with the delisting rule),
  `lab0/past_prices.py` (Alpaca bars "as of" a past date), a past-member path in
  `lab0/load.py`, and a sector fallback from the SEC industry code in
  `lab0/sectors.py`. 120 research tests pass, 3 skipped.
- Data pulled (all free, all saved with manifests):
  - 58 of 61 monthly copies of SEC's ticker list from the Internet Archive,
    Jan 2021 to Nov 2026 (three months refused; neighbours cover them).
  - SEC facts and filing index for the past members: 249 and 252 new files.
  - Alpaca daily bars for 254 past members, Nov 2020 to Nov 2026.
  - Finnhub sector profiles: 254 calls in the one paced pull, plus 6 test calls.
- Alpha Vantage calls today: still 4 of 25. None used here.

**Who the past members are** (`results/past_members_identity.json`, `past_members.csv`)
- 258 keys were members on a grid date and are in neither of today's lists.
- 2 of them are today's names under an old ticker (FBHS is FBIN, GPS is GAP).
  Fixed as aliases; stages 1 and 2 re-run. Counts stay exactly 500 and 400 on
  every date. Stage B moved only in S&P 500 valuation: A minus B went from
  +0.0097 (t 2.00) to +0.0109 (t 2.21).
- Of the 256 left: 254 identified, 2 are second share classes and not added.
  244 resolved automatically (one SEC company number across every archived copy
  in the member span, name agrees); 10 settled by hand with the evidence in
  `past_members_overrides.csv`.
- 150 still trade today (set C adds these). 104 are gone (set D adds these).
- Sector: Finnhub for 210 names; SEC industry code for 43; none found for 1
  (scored on the generic curves, as the platform would).
- Not scored: FRC, SBNY and Cadence Bank have no SEC filings (they file with a
  bank regulator). 96 of 7,699 past-member rows are unscored for want of filings.

**Result** (`results/survivorship_stage34.json`; grid R: every 30 days, 91-day
price-only return; 61 dates; bar 2.09, or 2.76 for the four factors as a family)

D is every company that was in the index on the date. It holds 99.0% of true
S&P 500 members and 98.9% of true S&P 400 members on average.

| IC (t) | A: today's list | B: + members only | C: + dropped, still trading | D: + dropped, gone | A - D (t) |
|---|---|---|---|---|---|
| S&P 500 composite | +0.0499 (2.05) | +0.0445 (1.77) | +0.0491 (1.95) | +0.0478 (1.92) | +0.0021 (0.34) |
| S&P 500 valuation | +0.0772 (3.11) | +0.0664 (2.57) | +0.0584 (2.23) | +0.0552 (2.10) | +0.0220 (3.48) |
| S&P 500 growth | +0.0191 (0.73) | +0.0153 (0.58) | +0.0169 (0.63) | +0.0166 (0.63) | +0.0025 (0.43) |
| S&P 500 profitability | -0.0273 (-1.50) | -0.0117 (-0.57) | -0.0081 (-0.39) | -0.0082 (-0.41) | -0.0191 (-1.80) |
| S&P 500 momentum | +0.0331 (0.84) | +0.0201 (0.52) | +0.0328 (0.85) | +0.0341 (0.90) | -0.0010 (-0.11) |
| S&P 400 composite | +0.0148 (0.73) | +0.0144 (0.71) | +0.0437 (2.19) | +0.0468 (2.47) | -0.0320 (-3.11) |
| S&P 400 valuation | +0.0551 (2.47) | +0.0696 (2.85) | +0.0495 (1.99) | +0.0490 (2.02) | +0.0061 (0.57) |
| S&P 400 growth | -0.0082 (-0.32) | -0.0097 (-0.41) | +0.0063 (0.29) | +0.0122 (0.60) | -0.0205 (-1.75) |
| S&P 400 profitability | -0.0328 (-1.67) | -0.0176 (-0.89) | +0.0153 (0.78) | +0.0151 (0.81) | -0.0479 (-4.03) |
| S&P 400 momentum | +0.0206 (0.50) | -0.0054 (-0.13) | +0.0340 (0.85) | +0.0313 (0.80) | -0.0107 (-1.00) |

- **S&P 500 valuation was inflated by the universe.** t falls from 3.11 to 2.10.
  It no longer clears the four-factor bar (2.76) and only just clears the
  single-test bar. The gap is itself beyond the bar (t 3.48).
- **S&P 500 composite barely moves** (+0.050 to +0.048) but its t slips under
  the bar (2.05 to 1.92).
- **S&P 400 composite rises to about the S&P 500's level** (+0.015 to +0.047,
  t 0.73 to 2.47). The dropped members are why: the score rated them low and
  they then did badly, and today's list has none of them.
- Level returns fell as predicted. Equal-weight universe per 91 days: S&P 500
  +3.03% (A) to +1.83% (D); S&P 400 +4.69% to +1.83%. Top fifth by score:
  S&P 500 +4.61% to +3.18%; S&P 400 +3.71% to +3.28%.
- Top fifth minus the universe: S&P 500 +1.58 (A), +1.35 (D). S&P 400 -0.98 (A),
  +1.46 (D).
- Names added by C returned -6.1% (S&P 500, 21 a date) and -6.9% (S&P 400, 53 a
  date) per 91 days, with mean scores of 49.2 and 48.9. B's names: +2.2% and
  +2.9%, scores 56.8 and 57.7. Names added by D returned +1.4% and +2.2%.
- 79 (S&P 500) and 149 (S&P 400) rows had the name stop trading inside the 91
  days; each gets its return to the last traded close. Failures at -100%: no IC
  changes in the fourth decimal (only SIVB is scored, on three dates).

**Checks made because the S&P 400 number looked too good**
- Returns of the added rows: the 18 beyond 70% either way were looked at by name
  and match real events (takeover bids, a pipeline approval, a bank failure). No
  sign of a reused ticker.
- An independent recomputation of the per-date rank IC gives the same +0.0478
  and +0.0468.
- Where the rise comes from: with score and return both demeaned inside the three
  groups (B, added by C, added by D), the S&P 400 composite IC is +0.0162. So
  about two thirds of the rise is between groups: later-dropped members had
  lower momentum scores (40 against 54) and profitability scores (55 against 61)
  and much lower returns. Inside the names added by C the IC is negative (-0.04).
- That is not look-ahead. D is everyone who was a member on the date; which
  group a name falls in is only used to explain the result.

**Limits**
- Same five years as every earlier look, price-only, overlapping 91-day returns,
  and the fourth variant of this comparison. Not a new test of the score.
- Market cap is still the engine's (the suspected split error is not corrected).
  It bears on valuation, not on momentum or profitability. Step 4.1 is next.
- John Wiley has no return on 9 dates (old ticker not joined). Alpaca's price for
  Signature Bank after its failure is not believable; it is unscored.
- Four names changed SEC company number in the window; one number is used each.
- Grid M and total returns for these sets wait for bars not yet pulled.

**Next**
- The split test (Step 4.1), as a 2 x 2 with A and D. Needs raw bars and splits.

**Blockers**
- None.

## 2026-12-02 · Lead · Phase 0, Step 4.1 (the split test, WS00-S1)

**Done**
- New tested modules: `lab0/splits.py` (splits read off raw against adjusted
  closes), `lab0/market_cap.py` (the registered correction), an `adjust` hook in
  `lab0/rebuild.py` so corrected inputs are scored by the same engine code, and
  a plain single-adjustment fetch in `lab0/past_prices.py`. 145 research tests
  pass, 3 skipped.
- Pulled raw and split-adjusted closes for all 1,154 names (900 today's, 254
  past members), Nov 2020 to Nov 2026, from Alpaca. About 3,000 calls, free.
- Gate inside the run: scoring the touched names again with no correction gives
  exactly the saved scores (8,078 rows, 0 differing).
- Alpha Vantage calls today: still 4 of 25.

**Splits found** (`results/s1_splits_crosscheck.json`)
- 89 splits in 77 names: 76 forward, 13 reverse.
- Cross-check against Alpaca's own corporate-actions list for today's 900 names:
  80 listed, 80 read from prices, 78 in both. The 2 listed only are dated before
  the price window. The 2 read only are real (Flagstar's 1-for-3 in July 2024,
  Tempur Sealy's 4-for-1 in Nov 2020), listed under an old ticker.

**How often the engine's market cap is wrong** (`results/s1_split_test.json`)

| | Name-dates with a market cap | Cap differs | Split after the date | Split between share count and date (flagged) | No split (spin-off scaling) |
|---|---|---|---|---|---|
| S&P 500, today's list (A) | 23,362 | 1,706 (7.3%) | 1,426 | 195 | 127 |
| S&P 500, true members (D) | 23,656 | 1,449 (6.1%) | 1,122 | 178 | 188 |
| S&P 400, today's list (A) | 19,379 | 713 (3.7%) | 500 | 53 | 176 |
| S&P 400, true members (D) | 19,511 | 528 (2.7%) | 392 | 59 | 88 |

- A row can be in more than one column. By year, S&P 500 A: 12.1% in 2021
  falling to 3.2% in 2026, as look-ahead should (earlier dates have more future).
- Spot checks: NVIDIA is out by 10 until its June 2024 split, and by 40 on 1 Sep
  2021 (the share count then predates its July 2021 split too). Amazon is out by
  20 until two months after its June 2022 split. Corteva is out by 6.4 on every
  date before its Oct 2026 spin-off.
- The engine also scales prices before a spin-off (right for returns, wrong for
  market cap). Raw close times shares corrects that too: CTVA, SPGI, APTV, MIDD,
  FNF.

**The 2 x 2** (grid R, 91-day price-only return, 61 dates, bar 2.09)

| IC (t) | Engine market cap | Corrected | Engine minus corrected (t) |
|---|---|---|---|
| S&P 500 composite, today's list | +0.0499 (2.05) | +0.0434 (1.85) | +0.0065 (2.22) |
| S&P 500 composite, true members | +0.0478 (1.92) | +0.0407 (1.69) | +0.0071 (2.72) |
| S&P 500 valuation, today's list | +0.0772 (3.11) | +0.0553 (1.86) | +0.0219 (2.38) |
| S&P 500 valuation, true members | +0.0552 (2.10) | +0.0326 (1.05) | +0.0227 (2.78) |
| S&P 400 composite, today's list | +0.0148 (0.73) | +0.0119 (0.59) | +0.0030 (2.55) |
| S&P 400 composite, true members | +0.0468 (2.47) | +0.0439 (2.33) | +0.0029 (3.16) |
| S&P 400 valuation, today's list | +0.0551 (2.47) | +0.0473 (1.99) | +0.0077 (2.38) |
| S&P 400 valuation, true members | +0.0490 (2.02) | +0.0402 (1.57) | +0.0088 (2.81) |

- **The prediction held in all eight cells**, each beyond the bar.
- **S&P 500 valuation, the platform's strongest result, goes from t 3.11 to
  t 1.05** once both faults are fixed. The two faults are about the same size
  (0.022 each) and add up.
- **Composite, both fixes:** S&P 500 +0.041 (t 1.69, under the bar). S&P 400
  +0.044 (t 2.33, over the single-test bar).
- Why: on S&P 500 rows where the engine's cap was too low, the valuation score
  averaged 73.7 as computed and 37.7 corrected, and those stocks went on to
  return +7.1% per 91 days against +2.8% for the rest. The engine was scoring
  future splitters as cheap.
- Sensitivity (share count dated by filing day, not period end): every IC within
  0.0003.
- Valuation on unaffected name-dates only: S&P 500 A +0.0593 (2.09), D +0.0389
  (1.31); S&P 400 A +0.0501 (2.11), D +0.0419 (1.65).
- Top fifth by score minus the universe, per 91 days: S&P 500 A +1.58 to +1.22,
  D +1.35 to +1.00; S&P 400 D +1.46 to +1.37.

**Two more input faults, counted (no return read)**
- **The "trailing twelve months" skips a quarter for most names (WS00-S3).**
  Share of sums whose four quarters are not consecutive, S&P 500 A: revenue
  84.0%, net income 86.4%, EPS 86.0%, gross profit 65.3%. S&P 400 A: 83.0%,
  83.2%, 82.5%, 71.9%. Most companies file no separate fourth-quarter figure,
  and the engine drops the annual one. Apple's sum on 1 June 2024 counts the
  March quarter twice (2023 and 2024) and leaves out September 2023. How much
  this moves scores is not yet measured.
- **EPS growth across a split (WS00-S2):** 4.0% of S&P 500 A name-dates (1,139 of
  28,667), 1.4% of S&P 400 A (320 of 22,435).
- **Old inputs (not registered; found on the way).** The newest share count is
  over 400 days old on 13.3% of S&P 500 A name-dates (101 names) and 14.7% of
  S&P 400 A (89 names). Revenue: 4.7% and 6.6%. Walmart's share count on 1 June
  2024 is from January 2012. JPMorgan's revenue is from September 2014. The
  engine has no check on how old a fact is.
- 22% of scored S&P 500 name-dates have no market cap at all (no share count
  found), so no valuation score.

**Limits**
- Same five years, price-only, overlapping 91-day returns. Grid M and total
  returns still to come.
- The corrected market cap still uses the engine's share count, old or not. The
  split correction does not fix a count that is merely out of date.
- The corrected scores are saved (`s1_corrected_on_<index>_grid_R.parquet`) for
  the score-bot backtests.

**Next**
- Rest of Step 4: the return panel (first-of-month grid, total returns), then
  per-factor tables, the paired tests for S2 and S3, mid-cap diagnosis, sector
  thresholds, calibration.

**Blockers**
- None.

## 2026-12-02 · Lead · Phase 0, Step 4 (return panel and factor tables: WS00-F1, F2, F3, R1)

**Done**
- Conventions for the monthly grid, total returns, the baseline, sector-neutral
  and incremental IC written in `CHANGELOG.md` before anything was run.
- New tested code: trading-day forward returns and the monthly grid in
  `lab0/returns.py`; sector-neutral and incremental views in `lab0/stats.py`.
  159 research tests pass, 3 skipped.
- Pulled fully adjusted closes (splits and dividends) for all 1,154 names from
  Alpaca, 1,154 calls, free. All 12 spin-offs the engine has on record are
  already in that series.
- Built the return panel (`build_return_panel.py`): scores for 1,154 names on 62
  month-ends, engine and corrected market cap, membership by date, and returns
  at 21, 63, 126 and 252 trading days, price-only and total. Saved as
  `panel_M_<index>.parquet` and `panel_R_<index>.parquet`.
- Two headline cells recomputed independently: same figures.
- Alpha Vantage calls today: still 4 of 25.

**Coverage** (`results/return_panel.json`)
- Grid M: 60 months each. S&P 500 as-of dates 30 Sep 2021 to 31 Aug 2026; S&P 400
  30 Jul 2021 to 30 Jun 2026. Nothing before either stored window.
- Names a month with a score: S&P 500 492 (today's list), 499 (true members, of
  500 companies). S&P 400 393 and 396 of 400.
- Months with a finished return: 60 at 21 days; 59 or 60 at 63; 57 or 59 at 126;
  50 or 52 at 252.
- 2,636 name-dates on the month-ends have a corrected market cap that differs.

**Two versions of every number**
- *Platform*: today's list on every date, the engine's market cap, price-only.
- *Baseline*: every member on the date, corrected market cap, total return.

**Monthly grid, 21 trading days, 60 non-overlapping months** (bar 2.00; 2.58 for
the four factors as a family) (`results/factor_tables.json`)

| IC (t) | S&P 500 platform | S&P 500 baseline | S&P 400 platform | S&P 400 baseline |
|---|---|---|---|---|
| Composite | +0.0327 (2.09) | +0.0274 (1.80) | +0.0075 (0.57) | +0.0226 (1.66) |
| Valuation | +0.0407 (2.82) | +0.0218 (1.17) | +0.0307 (2.03) | +0.0249 (1.48) |
| Growth | +0.0096 (0.60) | +0.0077 (0.48) | -0.0084 (-0.54) | +0.0016 (0.11) |
| Profitability | -0.0089 (-0.88) | -0.0023 (-0.20) | -0.0204 (-1.84) | +0.0078 (0.72) |
| Momentum | +0.0288 (1.06) | +0.0262 (0.94) | +0.0148 (0.66) | +0.0141 (0.61) |

- **On the baseline, nothing clears its bar.** The composite is positive and
  about the same size in both indexes (+0.027 and +0.023, t 1.80 and 1.66).
- **As the platform measures it, the S&P 500 would pass on this grid too**
  (composite t 2.09, valuation t 2.82). The corrections are what take it under.
- Platform minus baseline, paired: S&P 500 valuation +0.0215 (t 2.75); S&P 400
  composite -0.0168 (t -3.10). Both earlier findings repeat on the monthly grid.

**91-day grid, baseline, total return** (20.1 effective dates; bar 2.09, family 2.76)
- S&P 500: composite +0.0366 (1.52), valuation +0.0389 (1.25), growth +0.0110
  (0.42), profitability -0.0123 (-0.60), momentum +0.0279 (0.74).
- S&P 400: composite +0.0400 (2.12), valuation +0.0422 (1.65), growth +0.0071
  (0.35), profitability +0.0161 (0.87), momentum +0.0261 (0.66).

**What each factor adds beyond the other three (WS00-F2)** (baseline, total, grid M)
- Valuation: S&P 500 +0.0296 (t 2.01), S&P 400 +0.0291 (t 2.07). Larger than on
  its own, because the other factors lean against it. Under the family bar.
- Growth: +0.003 and 0.000. Profitability: +0.004 and +0.013. Momentum: +0.026
  and +0.013. None near a bar.

**Composite against valuation alone (WS00-F3)**
- No measurable difference: S&P 500 +0.0056 (t 0.20), S&P 400 -0.0023 (t -0.09).
  The data cannot tell the four-factor score from valuation by itself.

**Sector-neutral** (baseline, total, grid M)
- S&P 500 composite +0.0176 (1.37), from +0.0274. S&P 400 +0.0159 (1.30), from
  +0.0226. Roughly a third of the composite's IC is which sectors it leans to.

**Dividends (WS00-R1)** (IC with total returns minus IC with price-only, baseline)
- Valuation gains, as predicted: S&P 500 +0.0064 (t 5.63) on the 91-day grid,
  +0.0039 monthly; S&P 400 +0.0020 and +0.0011.
- Not predicted: everything else loses. Composite S&P 500 -0.0041 (t -3.97) and
  -0.0029; S&P 400 -0.0039 and -0.0025.
- Average stock per 21 trading days: +0.67% price-only, +0.84% with dividends
  (S&P 500); +0.68% and +0.83% (S&P 400).

**Longer holding periods** (baseline, total)
- Same signs at 63, 126 and 252 trading days; no cell beyond its bar. The 252-day
  figures rest on about 4 independent dates.

**Top fifth by score against the average stock** (baseline, total)
- Monthly: S&P 500 +0.33 points, S&P 400 +0.39. Per 91 days: +0.93 and +1.25.

**Limits**
- Same five years. Fundamentals still have the skipped-quarter and old-input
  faults counted in Step 4.1; their effect is not yet measured.
- A 21-day holding period can overlap the next month's by a day or two.
- Talen Energy has no total return on 36 rows of today's S&P 400 list.

**Next**
- Rest of Step 4: S2 and S3 paired tests, mid-cap diagnosis (M1), sector
  thresholds (T1), calibration (C1), blank sectors (B1), filing timing (L1),
  own-holdings sign flips (H1), XBRL depth (X1), four- against six-factor (P1).

**Blockers**
- None.

## 2026-12-02 · Lead · Phase 0, rest of Step 4 (S2, S3, T1, B1, M1, C1, L1, H1, X1, P1)

**Done**
- Method details for each test written in `CHANGELOG.md` before running.
- New tested code: `lab0/fundamentals_fix.py` (derive the missing fourth
  quarter; put EPS on one share basis). 172 research tests pass, 3 skipped.
- Two scripts: `step4_rescored_tests.py` (four tests that need the universe
  scored again) and `step4_panel_tests.py` (seven that do not). No new data
  was pulled. Alpha Vantage calls today: still 4 of 25.
- Baseline for the rescored tests: monthly grid, 21 trading days, total return,
  60 months, every member on the date, corrected market cap. Baseline composite
  IC: S&P 500 +0.0274 (t 1.80), S&P 400 +0.0226 (t 1.66).

**A correction to earlier figures**
- SharkNinja (SN) and Talen Energy (TLN) are in today's S&P 400 list. Before
  they listed, the price history holds another company's bars under the same
  ticker (returns of +11,971% and +986%). Neither was a member then, so the
  true-member sets and every rank IC are unaffected.
- Three level figures for today's S&P 400 list were wrong because of it. The
  average stock returned +3.23% per 91 days, not +4.69%. Today's names that
  were not yet members returned +8.3%, not +13.3%. The top fifth by score is
  +0.37 over the average, not -0.98.
- So the fall in mid-cap returns from today's list to true members is +3.23%
  to +1.83%, not +4.69% to +1.83%.

**Fixing the remaining input faults does not move the result** (`results/step4_rescored.json`)

| Change (minus baseline) | Name-dates whose score changes | S&P 500 composite (t) | S&P 400 composite (t) |
|---|---|---|---|
| Fourth quarter restored (S3) | 26,202 and 19,871, by 5 points on average | -0.0037 (-0.75) | +0.0014 (0.29) |
| EPS on one share basis (S2) | 916 and 185, by 7 points | +0.0005 (0.57) | +0.0003 (0.61) |
| Generic curves, no sector thresholds (T1) | 20,715 and 15,977, by 4 points | +0.0041 (0.95) | +0.0020 (0.62) |
| Default-sector names given a sector (B1) | 2,989 and 2,997, by 4 points | -0.0003 (-0.37) | +0.0003 (0.42) |

- **Skipped quarter (S3):** the repair works (sums that are not four consecutive
  quarters fall from 83% to 4% for revenue) and it changes most scores, but the
  IC does not move beyond noise in either index.
- **Sector thresholds (T1):** predicted to help. Not supported: scoring every
  stock on the generic curves does as well, slightly better on every point
  estimate, never beyond the bar.
- **Built-in checks:** names a variant does not touch score exactly as in the
  baseline (9,350 rows across the two tests that have such names, 0 differing).

**Mid caps beside large caps (M1)** (`results/step4_panel_tests.json`; 58 shared months)
- Platform version: S&P 500 +0.0298, S&P 400 +0.0071, gap +0.0227 (t 1.90).
  Restricted to complete data (all four factors, a real sector): gap +0.0267
  (t 2.04). So the gap was not a data-coverage problem. Coverage is the same in
  both indexes (valuation 76% and 80%).
- Baseline: S&P 500 +0.0244, S&P 400 +0.0232, gap +0.0012 (t 0.10).
- The gap was the universe: today's mid-cap list leaves out the members that
  were later dropped.

**Do the labels mean anything (C1)**
- S&P 500, baseline, return over the average stock per 91 days: Strong Buy
  +0.87, Buy +0.67, Hold -0.25, Sell -0.78, Strong Sell -1.11. Right order, no
  pair wrong. No single label is beyond its bar (largest t 1.87).
- As the platform measures it, Strong Buy shows +2.54 (t 2.51). The corrections
  cut that by about two thirds.
- S&P 400, baseline: Strong Buy +1.78, Buy +0.31, Hold -0.58, Sell +0.44, Strong
  Sell -0.85. One pair out of order.
- By tenths of the score, S&P 500 baseline: steadily rising, top tenth +1.20 and
  bottom tenth -0.79 per 91 days.
- About 7% of name-dates are Strong Buy and 1% Strong Sell; half are Hold.

**Blank sectors (B1)**
- No name is blank. 64 of 500 S&P 500 names and 68 of 400 S&P 400 names sit on
  the generic curves because no keyword matches their industry (Electrical
  Equipment is the largest group: 19 and 21 names).
- Stored points against the fresh rebuild (S&P 500): all 30,027 pair up. The
  only differences are in the names whose production prices were wrong until
  the 2 Dec fix (valuation on 82 rows, momentum on 187).

**Filing times (L1)**
- 23,343 annual and quarterly reports, 1,148 names. 59.6% reach the SEC after
  the market closes (51.2% the same day at or after 16:00, 8.4% the evening
  before their filing date). 13.7% arrive before the open.
- The newest filing is dated the scoring day itself on 1.1% of name-dates on the
  91-day grid and 2.5% on the monthly grid. On the 91-day grid the engine buys
  at that day's close, so about 0.6% of its name-dates use a filing that most
  likely arrived after the purchase. The monthly grid buys a day later.
- Sector labels changing over time: no free dated source found. Not measured.

**Sign flips on a small portfolio (H1)**
- 2,000 random sets of 10 stocks from the S&P 500: at least one of the four
  factors shows the opposite sign to the whole index in 81.5% of sets; three or
  more do in 8.0%.
- So three flipped signs on ten holdings is what random stocks do about one time
  in twelve. It tells us nothing about the holdings. The sector-matched repeat
  was not done (it needs the holdings, which were not read).

**How far back the filings go (X1)**
- Share of the 1,154 names the engine can give all three fundamental factors on
  1 January: 37% in 2012, 59% in 2016, 71% in 2021, 79% in 2026.
- Valuation is the short one every year. The engine's share-count tag is absent
  for 19% of names.
- These are names that were in an index in 2021-26, not the members of each
  earlier year.

**Four factors against six (P1)**
- Rank correlation on the live leaderboards: 0.985 (S&P 500), 0.986 (S&P 400).
  Top 15 overlap: 12 of 15 in both. Top 50: 41 and 47.
- Scores of 75 or more: 11 names on six factors, 45 on four (S&P 500); 16 and 47
  (S&P 400). A cut-off of 75 picks about four times as many names on
  four-factor scores, which matters for backtesting the Strong Buy bot.

**Where Step 4 leaves the score**
- Positive, about the same size in both indexes, under the bar on the cleanest
  test (60 separate months: t 1.80 and 1.66 against 2.00).
- Not distinguishable from valuation alone. Sector thresholds not shown to help.
- The known input faults change many individual scores but not the measured IC.

**Next**
- Step 5 (feature usage audit), Step 6 (bot audit and backtests), Step 7
  (snapshot job proposal), then the report.

**Blockers**
- None.

## 2026-12-02 · Lead · Hand-over

- `research/HANDOFF.md` written for the session that takes Step 5: what is done,
  what was found, Tane's decisions that are not in the plan, what is waiting on
  him, the rules, what is on disk, and what each remaining step needs.
- The approved plan copied into the repo unchanged: `research/plans/phase-0-plan.md`.
- No result changed. Next: Step 5 (feature usage audit).

## 2026-12-03 · Lead · Phase 0, Step 5 (feature usage audit)

**Done**
- Rules for the labels written in the registry (`WS00-A1`) before any usage
  figure was read.
- `research/lab0/usage.py`: small counters (code lines, collected tests,
  imports, fix-word commits). 20 tests.
- Three scripts under `research/workstreams/ws-00/`: `feature_usage_code.py`
  (cost per feature; every Python file assigned to exactly one of 27 features),
  `feature_usage_evidence.py` (25 read-only production queries, counts and
  dates only; all answered; no connection left open),
  `feature_usage_paper_orders.py` (the manual paper account's order list,
  read-only). GitHub run history of the five jobs saved (892 runs).
- The audit: `research/workstreams/ws-00/results/feature_usage_audit.md`.
  One table, 37 rows: KEEP 16, MEASURE-FIRST 10, SIMPLIFY 5, CUT 3, MERGE 3.
  Nothing deleted or changed.

**Measured**
- Accounts: 4, with 1 active user. (Per-account figures were taken out before
  publication on 3 Dec 2026; see local archive.)
- No use: manual Paper Trading page (7 orders ever, last 24 Aug 2026); saved
  scores and saved backtest runs (0 rows each, ever); historical analyst inputs
  (newest 25 Jul 2026) and GDELT news tone (0 rows, never run in production).
- No trace possible: Health, News page, cross-signal summary, Backtesting,
  Assistant, on-demand screens, bot page views. A page-view counter is
  proposed in the audit for Tane to approve. Not built.
- Sentiment and analyst factors: 25% of the weight, not validated. Headlines
  take 61.1 MB (17% of the database). `transformers` is imported only for
  FinBERT.
- Database: 363.0 MB of 500 MB, unchanged since 2 Dec. Price cache 218.1 MB
  (60%), with 94,078 dead rows (10%).
- Jobs: creator scan 586 runs (583 green), leaderboard 33 (all green, median
  58 minutes), bots 144 (all green), validation 15 (11 green, 3 cancelled,
  1 failed), nightly refresh 114 (all green). 8 Supabase timers active.

**Found on the way**
- The Screener's per-ticker track-record note reads a single-ticker validation
  result that lasts 120 days. The newest was written 25 Jul 2026, so all six
  expired by 22 Nov. The note now shows nothing for any ticker.
- "Recent quarters" on the earnings section is empty for all 6 tickers ever
  opened (Finnhub's free plan has no past results).
- `user_credentials.last_validated_at` and `valid` are never written.
- pytest collects 1,699 cases outside `tests/research` (CLAUDE.md says 1,687).

**Correction made before commit**
- A first draft said the database had grown 17.7 MB in a day. That compared
  megabytes counted two ways. In the unit the earlier entries use it is 363.0
  against 362.9: no growth.

**Next**
- Wait for Tane's go-ahead. Then Step 6 (bot audit and backtests), Step 7
  (snapshot job proposal), Step 8 (the report).

**Blockers**
- None. Waiting on Tane: the page-view counter (yes or no), and the two
  questions already open (S&P 400 window, Finnhub).

## 2026-12-03 · Lead · Phase 0, Step 6, part A (live bot audit)

**Done**
- `WS00-BT` registered before any return, fill grade or replay was computed
  (see local archive).
- Read-only copies of each bot's Alpaca paper account
  (`pull_bot_accounts.py`, `pull_bot_ledger.py`): orders with fills, official
  daily equity, positions, cash ledger, calendar. Manifests tracked, data
  ignored. No order placed, cancelled or changed.
- `research/lab0/bot_audit.py` (fill cost, market hours, turnover, volatility);
  20 tests. `bot_live_audit.py` -> `results/bot_live_audit.json`.
- Separate from research, on its own branch from `main`
  (`feature/page-view-counter`, commit `8e2ae4a`): the page-view counter Tane
  approved. Not merged, not pushed. Its migration must be applied before the
  code reaches `main` or the Space.

**Measured** (funded 31 Aug 2026, last settled session 1 Dec 2026, 65 sessions)
- Return, against SPY total return of -3.41% over the same sessions (price only
  -3.65%): golden cross -3.00%, Strong Buy -5.98%, top decile -6.52%, top 15
  -13.43%, creator -14.46%. Largest falls: -11.5%, -14.7%, -13.7%, -24.5%,
  -28.6%.
- **Golden cross and the SPY harness are one Alpaca account** (same key). Its
  only order ever is the harness's $10,000 SPY buy of 1 Sep; golden cross has
  logged 126 "nothing to do" rows and never placed an order of its own. It
  holds 100% SPY, not the 95% the sizing rule gives. So its record is SPY
  bought at the 1 Sep open, by construction.
- That account received no SPY dividend (ledger: funding and one 1-cent fee
  only), about 0.24% of SPY's return over the period.
- The bot page's SPY line (-2.98%) starts at the 1 Sep close and has no
  dividends. Beside SPY total return from funding the gaps differ by up to
  0.7 points; no bot's standing changes.
- Fills: 298 at Alpaca, 224 placed while the market was closed and graded
  against the official open. Mean cost +17.9 basis points, median +2.0,
  dollar-weighted +16.7; $131.76 in all. 127 filled inside the first minute
  (mean +7.2, median 0.0); 97 filled later (mean +32.0, median +26.5). 7 fills
  were outside the day's traded range. 74 orders were placed during market
  hours (launch day and manual runs) and are not graded against the open.
- Prediction 1 (a few basis points; creator worst) is not what was found: the
  mean is larger and Strong Buy's is the highest (+29.8).
- Every order error (122) and cancellation (73) in the journal is from launch
  day, 1 Sep. None since.
- Creator: 139 buys refused for cash, all in September and October, before the
  move to eight slots.
- Dividends paid into the accounts: top 15 $15.48, Strong Buy $7.48, top decile
  $14.96, creator $0.

**Next**
- Part B: the simulator and its check against the journal. Part C: backtests.

## 2026-12-03 · Lead · Phase 0, Step 6, part B (simulator and its check)

**Done**
- `research/lab0/bot_sim.py`: a simulated broker and journal around the REAL
  `strategies.build`, `strategies.notes`, `executor.plan`, `cushion_for`,
  `fund` and `risk.check_order`. 19 tests.
- `bot_decision_check.py` -> `results/bot_decision_check.json`: each live run
  rebuilt from Alpaca's fills, the journal and the copied leaderboards, then
  decided again by the simulator.
- `bot_path_check.py` -> `results/bot_path_check.json`: many days simulated
  from the real state on 4 Nov, against Alpaca's official daily equity.
- A fresh read-only copy of the three bot tables (3 Dec), so the 2 Dec runs
  are in the journal copy.

**Measured, against the tolerances registered beforehand**
- Rebuild check: positions and cash rebuilt from fills and the ledger equal
  each account as read, to within 3 cents, with no name differing.
- Decision check (same orders by name and side, buys within $1):
  golden cross 130 of 131 runs; top 15, Strong Buy and top decile 6 of 6 runs
  each, covering December's rebalance (53 orders, largest gap $0.28); creator
  42 of 42 runs (no orders in the window). No run was left unreplayed.
  The one miss is the launch-day order placed by the SPY harness at 100% of
  the account, before the 95% rule existed.
- Path check (tolerance: median 0.10%, largest 0.50%): golden cross 0.000%
  over 19 sessions; top 15 median 0.000%, largest +0.160%; top decile median
  0.000%, largest +0.271%; Strong Buy +0.027% over its 2 sessions. All inside.
  The largest gaps are on 1 Dec, the day the rebalance filled: the simulation
  fills at the open with no cost.
- Two things had to be got right in the rebuild, both mine and both fixed
  before these numbers: an order placed by the run itself was being read as
  already waiting, and positions had to be valued at the last trade before the
  run (pre-market), not the prior close, to reproduce small top-up orders.

**Found on the way**
- On 30 Nov (SanDisk's 8-for-1 split) the equity the bots read at run time was
  low by about 4% (top 15), 2% (Strong Buy) and 1% (top decile) against the
  positions' value. The official daily record for that day is right. No order
  was sized on the low figure.

**Next**
- Part C: backtests.

## 2026-12-03 · Lead · Phase 0, Step 6, part C (backtests) and write-up

**Done**
- `research/lab0/perf.py`: growth per year, Probabilistic and Deflated Sharpe
  Ratio. 16 tests, one of which checks the "luck bar" against simulated draws.
- Method details written into `CHANGELOG.md` before any score-bot backtest ran.
- `bt_golden_cross.py`, `bt_score_bots.py`, `bt_creator.py`, each driving the
  real strategy code through the simulator.
- The Step 6 write-up: `results/bot_audit.md`.

**Measured**
- Golden cross, 11 Nov 1993 to 2 Dec 2026, 10 basis points a side: 9.21% a year
  against SPY's 10.68%; volatility 13.1% against 18.7%; largest fall -32.3%
  against -55.2%; 16 round trips; invested 76% of sessions.
- Score bots, 58 monthly runs to 31 Jul 2026, SPY 13.4% a year. Platform scores:
  17.2% to 25.7% a year. Corrected scores and true members: 5.9% to 18.9%.
  Corrected is lower in all 8 pairs, by 8.6 points a year on average. Today's
  S&P 500 list at equal weight grew 14.7% a year; true members 9.8%.
- Deflated Sharpe Ratio over SPY, 16 runs counted: highest 0.88 (top decile,
  platform, S&P 500), highest corrected 0.18. Bar 0.95. Each Sharpe ratio's
  error is +-0.46.
- Creator, 10 Jul to 1 Dec 2026: -10.8% against SPY's -1.9%. Not evidence.
- Live against backtest (5th-to-95th range of 64-session returns over SPY):
  golden cross, Strong Buy and top decile inside; top 15 at the 1% point,
  outside.

**Predictions**
- Held: 2 (golden cross), 3 (corrected no better; none clears the bar),
  5 (creator too short). Not held: 1 (fill cost), 4 (top 15 outside its range).

**Faults of mine, found and fixed before reporting**
- The creator backtest first ran on price files that began on 25 Aug, so every
  order before then was cancelled (28 of them). It listed the cancellations,
  which is how it was caught. Re-run with prices from June: no cancellations.
- A draft of the write-up said ten of top 15's names were mid caps. Measured:
  6 of 15 on 2 Dec.

**Next**
- Wait for Tane's go-ahead. Then Step 7 (snapshot job proposal) and Step 8
  (the report).

**Blockers**
- None. Waiting on Tane: applying the page-view counter's migration and
  merging its branch; the S&P 400 window; Finnhub.

## 2026-12-03 · Lead · Page-view counter merged; Phase 0, Step 7 (snapshot proposal)

**Page-view counter (outside the research branch)**
- Tane applied migration `b1f4e6a2c9d0`. Checked read-only: revision at head,
  row-level security on, the shared policy for the app's role, and all four
  privileges. No connection left open.
- `main` fast-forwarded to `8e2ae4a` and pushed to GitHub at Tane's request.
  Full suite on `main`: 1,713 passed, 10 skipped.
- The Space was still on `c6893a8` when checked (3 Dec, 12:21pm NZ), so
  `page_views` had 0 rows. Deploying the Space is Tane's.

**Step 7: done (design only; nothing built or scheduled)**
- `snapshot_sizes.py` -> `results/snapshot_sizes.json`; the proposal is
  `results/snapshot_proposal.md`.
- Lost every week today: 898 leaderboard rows (overwritten) and about 20,000
  headlines (deleted after 10 days; 20,045 in the week of 23 Nov, the only
  full week still in the table).
- A year of snapshots as compressed files: about 185 MB with headline web
  addresses, about 50 MB without. A headline row is 172 bytes compressed (42
  without its address) against 1,286 bytes in the database.
- The database is ruled out: headlines alone would need about 1.3 GB a year
  and it has 137 MB free.
- Decision matrix (free room, history hard to lose, no risk to the live site,
  setup, ease of reading): private Hugging Face dataset 94, private GitHub
  repository 81, Supabase Storage 65, of 105. Recommended: Hugging Face. No
  single change flips it.
- Proposed: a sixth job, read-only against the database, twice a week
  (Monday and Thursday 4:30am NZ), one dated file per thing, never overwritten.

**Correction made before commit**
- A draft scored GitHub 5 on "history hard to lose" because rewriting can be
  blocked. On a free plan that is not available for a private repository (my
  knowledge, not re-checked), so it scores 4 and totals 81, not 86.

**Next**
- Step 8, the report, after Tane's go-ahead.

**Blockers**
- None. Waiting on Tane: deploying the Space; the five answers the snapshot
  proposal asks for; the S&P 400 window; Finnhub.

## 2026-12-03 · Lead · Page-view counter verified live; hand-over for Step 8

**Done**
- Tane deployed the Space. Checked at 12:30pm NZ: the Space runs `8e2ae4a`.
- Counter verified end to end: one guest visit to the home page (the lead
  session's own test) produced one row in `page_views`: `main`, `guest`, 1,
  dated 2 Dec (the UTC date). Read through `prod_read.py`; no connection left
  open.
- `research/HANDOFF.md` rewritten for the session that writes the report: what
  each step found, where each result file is, what Step 8 still has to
  produce, the decisions waiting on Tane, the known gaps, and a starter prompt.

**Next**
- Step 8, the report `research/reports/00-audit.md`, in a fresh session. Then
  stop for Tane's review. Phase 1 does not start before that.

**Blockers**
- None.

## 2026-12-03 · Lead · Phase 0, Step 8 (the audit report)

**Done**
- `research/reports/00-audit.md` written. It quotes results that already
  exist and computes nothing new. Section 12 names the script and result file
  behind each section.
- It opens with: the validated score has four factors, not six.
- `WS00-H2016` registered in `registry/ws-00.yaml` under
  `pre_registered_for_phase_1`, worded "may have been seen". One variant, one
  number per index, gates checked before any return is read. Not run. Nothing
  was computed for it.
- Priced options for paid delisted data, as a decision matrix (report,
  Section 9). Each price was read from the provider's own page on 3 Dec 2026
  (NZ). No account was opened anywhere.
  - Tiingo Power $30 a month. EODHD $19.99 a month. FMP Premium $69 a month
    ($49 a month billed yearly). Massive $199 a month for 20+ years.
    Financial Datasets is out: about 3 years of prices.
  - Not read: Sharadar's price (its page shows it only to a signed-in
    account), and Massive's and Tiingo's wording on delisted names.
  - Totals of 90: stay free with Alpaca 71, EODHD 62, Tiingo 50, FMP 49.
    Recommended: stay free. It flips to EODHD if Alpaca turns out to lack
    names that left an index in 2016-2020. That has not been tested.

**Checked before commit**
- A scratch script read each quoted number back from its result file: 429
  checks, 0 failed, scratch guard asserted. The script is not in the repo.
- That check found three errors in the draft, all fixed:
  - Section 4.4 said no factor's sign differs between the indexes on the
    baseline. Profitability does: -0.0023 (S&P 500), +0.0078 (S&P 400), both
    inside the noise.
  - Section 3.6 said six names had faulty cached prices. It is seven (SNDK,
    DD, KLAC, KO, MSFT, PLTR, VEEV); six of them changed a stored score. The
    entry of 2 Dec above says "six names" and lists the same seven.
  - Two cross-references pointed at the wrong section.
- The report now also notes that `prod_price_cache_check.json` lists BIIB
  (4 Nov 2020) and CCL (9 Nov 2020) among cliffs with no match in the fresh
  pull. Both dates are before the fresh pull begins (10 Nov 2020), so the
  file cannot say whether they are faults.

**Not in any result file (said so in the report, Section 13)**
- Ten result files have no script kept in the repo. Some figures exist only
  in LOG.md, CHANGELOG.md or the three write-ups, and are cited to those.

**External calls today**
- Alpha Vantage: none. Finnhub: none. Alpaca: none. Production: not read.

**Next**
- Stop. Tane reviews the report. Phase 1 does not start before that.

**Blockers**
- None. The report's Section 11 lists the decisions waiting on Tane.

## 2026-12-03 · Lead · Review of the audit report: Tane's decisions

Section 11 of the report lists 11 decisions. They are taken one at a time.
Nothing is computed, and Phase 1 has not started.

1. **The report and the cleanup list:** parked until the other ten are
   answered.
2. **`WS00-H2016`:** approved, with the 90% gate as written and two additions.
   A comparability check (valuation coverage under 60%, or momentum missing
   for more than 20% of names in more than 20% of months, labels the result
   "not comparable to the baseline"), with the composite on all-four-factor
   names as a secondary test. And an Alpaca source test on 2016-2020 leavers
   that runs before anything is computed; if it fails, stop and go back to
   Tane. Registry, report Section 8 and CHANGELOG.md updated.
3. **Paid delisted data:** stay free. Tane also had the Alpaca source test on
   2016-2020 leavers run now, in Phase 0, bar dates only.

**The source test** (`delisted_source_test_2016_2020.py` ->
`results/delisted_sample_2016_2020.json`, `results/delisted_price_test_2016_2020.json`)
- The sample rule had no script from the first test. It is now
  `membership.exit_kind` and `most_recent_exits`, with tests. On the first
  test's dates it gives the first test's 10 names.
- Sample, on disk before any price was asked for: 8 names, not 12. S&P 500:
  NBL, ETFC, AGN, PCG. S&P 400: TCO, DNKN, DLPH, SCOR.
- **8 of 8 covered:** daily bars from before the removal to the last trading
  day. 24 Alpaca data calls, read-only. No price read; no return, score or IC.
- Alpaca's first bar is 4 Jan 2016 for every sampled name listed before then.
- Asked as of a day after the last trade, Alpaca answered for the symbol, not
  the company, for DLPH and SCOR. Judged on the answers asked while each
  still traded, all 8 are still covered. Phase 1 should ask only as of dates
  when a name traded.
- The same dates check on the 2021-26 prices already saved: 82 takeovers, 2
  flagged (IHS Markit: last price repeated with zero volume; Healthcare
  Realty: the combined company, already settled in `aliases.csv`).
- Research tests: 255 passed, 3 skipped (8 new). Registry, report (Sections 1, 3.5, 8, 9,
  11, 12, 13) and CHANGELOG.md updated.

**External calls**
- Alpaca: 24 data calls (daily bars). No order, no account change. Alpha
  Vantage: none. Finnhub: none. Production: not read.
4. **Windows:** confirmed for Phase 0. From Phase 1 on, one shared month-end
   calendar for both indexes; stored windows only to reproduce old results.
   WS00-H2016 stays as registered. Tane added two follow-ups on the source
   test, both done the same day.

**Follow-up 1: the identity rule, and all 254 past members re-checked**
(`past_members_series_check.py` -> `results/past_members_series_check.json`)
- New in `research/lab0/identity.py`: `listed_span`, `series_verdict`. A series
  is a company's own only if its traded bars fall on dates when SEC's dated
  lists carry its number. Alpaca's asset ID was not usable: no dates, and no
  record for 85 of the 254.
- From saved files, no network: 235 own, 11 padded, 8 flagged as spliced.
- The 19 not "own" were asked again as of the middle of each member span.
  IHS Markit came back clean (326 bars to 25 Feb 2022). The other 18 came back
  as saved.
- Flagged: INFO and SPWR (a later holder of the symbol; 955 and 674 days after
  the last member date, out of reach of any Phase 0 horizon). HR and WRK (the
  series carries on as the company that absorbed it; 28 and 21 days after the
  last member date, so within reach). NAVI (the newest SEC copy only). AZPN,
  QDEL, RCM (the company number changed in 2022; already in the overrides).
- No Phase 0 number was recomputed.

**Follow-up 2: the source test on the earliest leavers**
(`results/delisted_sample_2016_2018_earliest.json`,
`results/delisted_price_test_2016_2018_earliest.json`)
- Sample: FOSL, ACE, PCP (S&P 500); TW, ATW, EXR (S&P 400). All left by 1 Feb
  2016.
- **5 of 6 covered. ACE is not.** Its bars run on to today, and the log calls
  the row a takeover. Stopped there, as instructed. Nothing else was asked.

**External calls**
- Alpaca data: 38 (the 19 names, twice) + 7 (earliest leavers). Alpaca asset
  list, read-only reference data: 4 calls (2 for a first look, 2 for the
  record). No order, no account change. Alpha Vantage: none. Finnhub: none.
  Production: not read.

**Checks**
- Research tests: 264 passed, 3 skipped (9 new since decision 3). The report's
  new numbers were read back from the result files: 463 checks, 0 failed.

**Blockers**
- ACE. The 2016-2021 test does not run until Tane has ruled on it.

## 2026-12-03 · Lead · Review, decision 4 continued: ACE ruled, sample replaced, splices measured

**Tane's ruling**
- 5 of 6 accepted. ACE is a change-log quirk: ACE was the buyer, and the old
  Chubb Corp left in mid-January 2016, before the 2016-2021 test's first
  possible date. No call for CB.
- The earliest-leavers sample is replaced. Three more things asked for:
  measure the two splices, end a series at its last bar with volume, and add
  the pre-2021 identity limit to WS00-H2016.

**The replacement sample** (`results/delisted_sample_2017_2018_members_through_2016.json`,
`results/delisted_price_test_2017_2018_members_through_2016.json`)
- Rule, fixed on disk before any price was asked for: in each index, the 3
  earliest removals of 2017-2018 among names with no row adding them from
  1 Jan 2016 to their removal.
- STJ, SE, PBI (S&P 500); IDXX, TGI, ISIL (S&P 400).
- **6 of 6 covered.** All start on 4 Jan 2016. The two answers for each name
  are one series. 12 Alpaca data calls, bar dates only.

**A series ends at its last bar with volume**
- `past_prices.end_at_last_trade`, used by `identity.own_bars`. Tests added.
  Phase 0's own scripts are unchanged.

**The two splices, measured** (`splice_effect.py` -> `results/splice_effect.json`)
- The script reproduces every stored IC from the saved panels, and re-pricing
  from the saved series changes no value. Then Healthcare Realty is ended on
  20 Jul 2022 and WestRock on 5 Jul 2024.
- Rows changed: 3 on the 30-day grid and 12 on the monthly grid for each.
  Single rows moved a lot (WestRock's 91-day return from 18 May 2024: -18.95%
  saved, -2.70% on its own series).
- ICs barely moved. Of 220 numbers per index, the largest IC move is 0.0004
  (S&P 500) and 0.0005 (S&P 400); the largest t move 0.19 and 0.10. No number
  changes side of its own bar.
- S&P 400 baseline, monthly: composite +0.0226 (t 1.66) -> +0.0228 (t 1.67).
  S&P 500: +0.0274 (t 1.80), unchanged.
- Padding: ending the padded names at their last traded bar changed no
  forward return. Seven rows gained only the "stopped trading" flag.
- The report's other numbers are not changed.

**Also found**
- The survivorship table's column C counted Healthcare Realty, WestRock, IHS
  Markit and SunPower as still trading, because their saved series ran on.
  Column D holds them either way.

**WS00-H2016**
- Added to its known limits: before 2021, identity rests on the change log
  alone, with no dated SEC ticker lists.

**External calls**
- Alpaca data: 12 (the replacement sample). Nothing else. No order, no
  account change. Alpha Vantage: none. Finnhub: none. Production: not read.

**Checks**
- Research tests: 270 passed, 3 skipped (6 new). The report's numbers were
  read back from the result files: 484 checks, 0 failed.

**Blockers**
- None. ACE is closed.

## 2026-12-03 · Lead · Review, decision 5 (Finnhub); survivorship column C corrected

**Decision 5 (Tane)**
- The one Finnhub pull is accepted. "Ask first" stays. A future request must
  give the call count, a pace no faster than 30 a minute, and a time window
  away from the live jobs' scheduled runs. `research/data/LIMITS.md` updated.

**Did a live job hit the limit while the pull ran?** (`finnhub_pull_check.py`
-> `results/finnhub_pull_check.json`)
- The pull: 08:36:20 to 08:57:02 UTC on 2 Dec (9:36pm to 9:57pm NZ). 254 calls
  in 20.7 minutes, 12.3 a minute. It recorded 0 errors of its own.
- **No live job ran in that time.** The last one before finished at 06:01 UTC
  (creator signals). The next began at 09:39 UTC, 42 minutes after the pull
  ended, and was a backup run that stood down in 9 seconds.
- The logs of the 15 jobs from 21:30 UTC on 1 Dec to 21:46 UTC on 2 Dec: no
  Finnhub rate-limit line, no Finnhub error line. The two rate-limit lines
  found are a Hugging Face Hub warning in the cache warm-up.
- Not seen: the website's own logs; the time of the six test calls; an error
  a job swallowed without printing it.
- A first search pattern was too loose (it matched "429" inside timestamps
  and commit hashes). It was replaced before anything was reported.

**Survivorship column C corrected** (`survivorship_column_c.py` ->
`results/survivorship_column_c.json`)
- The four taken out of C: Healthcare Realty, WestRock, IHS Markit, SunPower.
- The script reproduces the stored column C and stage figures exactly first.

| Column C, IC (t) | Before | After |
|---|---|---|
| S&P 500 composite | +0.0491 (1.95) | +0.0494 (1.95) |
| S&P 500 valuation | +0.0584 (2.23) | +0.0587 (2.26) |
| S&P 400 composite | +0.0437 (2.19) | +0.0427 (2.13) |
| S&P 400 valuation | +0.0495 (1.99) | +0.0483 (1.95) |

- S&P 400 names added by C: return -6.91% -> -6.88% (still -6.9%); mean score
  48.9 -> 49.0. S&P 500: -6.14% -> -6.24%; 49.2 -> 49.3.
- Still trading 150 -> 146; gone 104 -> 108. A, B and D unchanged.
- This replaces the column C figures in the entry of 2 Dec above (Step 3,
  stages 3 and 4), which is left as written.
- Report Section 3.2 updated; registry WS00-U1 has a dated note.

**Checks**
- Research tests: 270 passed, 3 skipped. The report's numbers were read back
  from the result files: 498 checks, 0 failed.

**External calls**
- GitHub, read-only: job lists and job logs. No Alpaca, Alpha Vantage or
  Finnhub call. Production: not read.

**Blockers**
- None.

## 2026-12-03 · Lead · Review, decision 6 (the snapshot job); a by-hand copy

**Decision 6 (Tane)**
- Build it: private Hugging Face dataset, headlines with web addresses, raw
  numbers kept, twice a week. Four additions (member lists, factor scores,
  code version and as-of time; a token for the one dataset; fail loudly and
  read back; a monthly second copy). Built outside this branch, tests first,
  code review, deploy checklist, shown to Tane before it goes live.

**By-hand copy** (`snapshot_prod.py --weekly` ->
`research/data/raw/prod_snapshot/2026-12-03/`, data files not in git)
- Taken 03:38 UTC on 3 Dec (4:38pm NZ), read-only transaction, 22 files,
  59,794 rows, none empty.
- Both leaderboards as written on 28 Nov (S&P 400, 398 rows) and 29 Nov
  (S&P 500, 500 rows). Each row has its six factor scores. Neither holds the
  code version that made it.
- 49,782 headlines; 997 names' raw numbers; 1,052 recommendation rows and
  1,052 profiles.
- **It read 244 MB,** against a 5 GB monthly allowance. 200 MB of that was
  the raw-numbers table: each row is about 250 KB because Finnhub's answer
  carries a long history block (179 KB a name) beside the current values
  (3.8 KB a name, 126 numbers). `LIMITS.md` now says not to read that table
  whole again.

**Found on the way**
- `fundamentals_cache` is 51.9 MB of the 363 MB database
  (`feature_usage_evidence.json`). Most of each row is that history block. A
  search of `engine/`, `app/` and `scripts/` found no code that reads it. Not
  checked further. A candidate for the cleanup list; nothing was changed.

**Next**
- Build the snapshot job on its own branch from `main`.

**Blockers**
- None.

## 2026-12-03 · Lead · The snapshot job, built on its own branch (not live)

**Where**
- Branch `snapshot-job`, cut from `main` (`8e2ae4a`). Two commits: `c7ed441`
  and `5882854`. Not merged, not pushed. Nothing on `main` or in production
  changed. This branch (`research/phase-0`) holds none of its code.

**What it is**
- `engine/snapshot.py`, `scripts/snapshot_data.py`,
  `.github/workflows/snapshot-data.yml`, `scripts/mirror_snapshots.py`,
  `requirements-snapshot.txt`, tests, and `docs/snapshot-job-deploy.md` (the
  deploy checklist).
- One dated Parquet file per thing per run, never overwritten: leaderboards
  with six factor scores, index member lists, recommendations, profiles, new
  headlines with web addresses, the current values the score read, validation
  results. A manifest is written last.
- Sunday and Wednesday 15:30 UTC (Monday and Thursday 4:30am NZ).
- Tane's four additions are in: member lists, factor scores and the score's
  code version and as-of time; its own token and the least-privilege database
  role; fail loudly and read back; a script for the monthly second copy.
- One change to an existing job: a leaderboard saved by a job now records the
  commit that made it (`screener.save_leaderboard`).

**How it was checked**
- Tests written first. Whole suite on the branch: 1,765 passed, 11 skipped.
  (`main` had 1,713 passed, 10 skipped.)
- Two trial runs of the real job against production, as `copilot_app`, in a
  read-only transaction, writing to a folder on this PC: 7 files, read back and
  matched, about 32 seconds. 898 leaderboard rows, 900 member rows, 4,109
  recommendation rows, 1,052 profiles, 49,782 headlines, 997 names' current
  values, 2 validation results; 8.5 MB.
- The first trial's files are kept at `research/data/snapshots/` (not in git).
  They are today's by-hand copy in the job's own format.
- Code review, 10 findings. 8 fixed, each with a test first. Two are open
  (below).

**Found by the trial run**
- 22 of 1,052 names have no analyst recommendation rows stored (BKH, EQR and
  SPY among them). The job now counts and names what it leaves out.

**Open, for Tane**
- Should one empty file stop everything being saved? As built, yes. A week
  with no new headlines would then also lose that week's leaderboards.
- The Hugging Face store has not run against the real service. The checklist
  has a first real run from the PC before the merge.
- The Postgres-only test is skipped here (no scratch Postgres).
- Where the monthly second copy goes: the PC or a private GitHub repository.

**Production reads**
- Two trial runs, about 25 MB each, read-only, as the least-privilege role.
  No write. No Alpaca, Alpha Vantage or Finnhub call.

**Next**
- Tane reviews it. It does not go live without him.

## 2026-12-03 · Lead · The snapshot job: Tane's ruling, built in (still not live)

**Ruling (Tane)**
- Save what passed: the run still goes red, but files that pass are written.
  The manifest records every skipped file and the reason. The headlines
  watermark only moves when a headlines file is saved. The "under half" check
  compares with the last saved file of that kind.
- At startup, assert the least-privilege role and a read-only transaction;
  stop if either is not true.
- The monthly second copy goes to a folder on Tane's PC inside OneDrive.

**Done, on branch `snapshot-job`** (third commit, `7f2252b`; not merged, not pushed)
- A failed file is skipped with its reason and the rest is written. The
  leaderboard file is judged one index at a time, so a thin S&P 400 screen does
  not cost the S&P 500's ranking.
- Headlines start after the last id that was saved, however many runs ago.
  Tests cover a run skipped for no headlines and one skipped for a low rate.
- A real fall in a count can be accepted for one run by naming the thing
  (`SNAPSHOT_ALLOW_SMALLER`). Without that the check would fail for ever. This
  is the lead's addition; it is in the checklist.
- Startup check: the job stops unless it is `copilot_app`, that role cannot
  bypass row-level security, and the transaction is read-only.
- Deploy checklist updated, with the monthly copy to OneDrive.

**Checked**
- Whole suite on the branch: 1,772 passed, 12 skipped.
- On the real database: the owner role was refused before anything was read
  ("connected as postgres, not as copilot_app"). As `copilot_app` the job ran
  in full: 7 files, read back and matched.
- Code review: 9 of 10 findings fixed. The one left is that the Hugging Face
  store has not met the real service; the checklist's step 4 is that test.

**Production reads**
- One more trial run (about 25 MB, read-only, least-privilege role) and one
  refused owner connection that read no table. No write.

**Waiting on Tane**
- The checklist's steps (dataset, tokens, GitHub secret and variable, first
  real run, merge, timer). Whether the monthly copy is run by hand or as a
  scheduled task.

## 2026-12-03 · Lead · Hand-over part-way through the review

**State**
- Decisions 2 to 6 are answered and recorded. Decision 1 is parked until the
  rest are answered.
- **Decision 7 (the 37 feature labels) is presented and waiting for Tane's
  answer.** Recommended: approve the labels as listed, and add row 38: the
  raw-numbers table's history block (51.9 MB of the database, read by no code
  found), as MEASURE-FIRST.
- Decisions 8, 9, 10 and 11 are not yet presented.

**Done for the hand-over**
- `research/HANDOFF.md` has a new first section with the state of every
  decision, how Tane runs the review, the rules made during it and where each
  is written, the snapshot job's state, and a starter prompt.
- The number check is now in the repo:
  `research/workstreams/ws-00/check_report_numbers.py` (498 checks, 0 failed).
  Earlier entries call it a scratch script that is not in the repo; that was
  true when they were written.

**Next**
- Tane's answer on decision 7, then decisions 8 to 11, then decision 1.
- The snapshot job waits on Tane's deploy steps. If it is not live by
  Thursday 10 Dec NZ, take another by-hand copy before the 12 and 13 Dec
  overwrite.

**Blockers**
- None.

## 2026-12-03 · Lead · Review, decision 7 (the feature labels)

**Decided by Tane**
- The labels are approved, with row 38 added as MEASURE-FIRST.
- Row 11 (historical analyst and news-tone inputs): CUT, but removal waits
  until WS-05 and WS-10 have reported.
- Row 10 (track-record note): say plainly there is no current result, as a
  separate small production change now, on its own branch, shown to him
  before merge. Its data source is still decided in Phase 1.
- Add a "demo value" column. The mid-January re-read weighs it beside view
  counts, since there is one active user.
- In the same message: the snapshot job is approved for deploy as built, with
  two changes to its checklist (next entry).

**Done**
- `feature_usage_audit.md`: the decision at the top; the demo-value column on
  all 38 rows; row 38; counts 38 rows, KEEP 16, MEASURE-FIRST 11, SIMPLIFY 5,
  CUT 3, MERGE 3 (first figures kept beside them); the suggested order with
  row 11 moved after the research reports.
- Registry `WS00-A1`: `demo_value_rule` and `decided_3_dec_2026`. The rule
  says it was written after the usage figures were known.
- Report: Sections 1, 5, 7, 11, 12 and 13.
- `raw_numbers_parts.py` -> `raw_numbers_parts.json`, read from the by-hand
  copy on this PC, bytes only.

**Measured**
- Row 38: 997 names. Content a name: history block 157.3 KB, current values
  3.4 KB. The block is 153.1 MB of 156.5 MB, 97.9%. 6 names have no block.
  The table is 51.9 MB on disk.
- A search for a reader of the block (`["series"]`, `.get("series")`) in
  `engine/`, `app/`, `scripts/`, `research/` and `tests/`: none. The score
  (`engine/screener.py`) and `scripts/inspect_metrics.py` take `metric` only.
- Guest access, from `GUEST_PAGES` in `engine/auth.py`: five pages (main,
  portfolio, health, backtest, chat).
- Demo value: High 7, Medium 7, Low 9, None 15. Judgements.
- Stored single-ticker results: 6, the newest written 25 Jul 2026 09:42 UTC,
  so all were past 120 days by 22 Nov.

**Corrected**
- "The note shows nothing for any ticker" was not exact. The page prints a
  caption beginning "Not validated yet" where the track-record line would be
  (`app/pages/2_screener.py`; a test asserts it). For the 6 tickers with an
  expired result that caption is wrong.
- The 3 Dec log's 179 KB and 3.8 KB a name are not reproduced by the kept
  script (157.3 and 3.4). The earlier sizing was not kept.

**Next**
- The snapshot checklist's two changes, on `snapshot-job`.
- The track-record note's change, on its own branch from `main`.
- Then decision 8.

**Blockers**
- None.

## 2026-12-03 · Lead · After decision 7: the snapshot checklist and the track-record note

**Decided by Tane**
- The snapshot job is approved for deploy as built, including the per-index
  leaderboard checks and `SNAPSHOT_ALLOW_SMALLER`.
- The PC's read-only token is named `HF_SNAPSHOT_READ_TOKEN`, distinct from
  the write token.
- The monthly copy is a Windows scheduled task, with "run as soon as possible
  after a missed start", writing a log file.
- The copy goes to his personal OneDrive.

**Done on `snapshot-job`** (`bd91a86`; not merged, not pushed, not live)
- `scripts/mirror_snapshots.py` reads the dataset with
  `HF_SNAPSHOT_READ_TOKEN` and never with the write token. With `--log` it
  adds one dated line a run, including a fault nobody planned for.
- `scripts/setup_snapshot_copy_task.py`: preview, `--apply` (create, then read
  back and compare), `--status`, `--remove`. First of each month at 10:00 on
  the PC's clock; catches up after a missed start; runs as the signed-in
  user with no extra rights; holds no secret; a failed run is tried again an
  hour later, up to three times (my addition, flagged to Tane).
- `docs/snapshot-job-deploy.md` has the setup steps.
- Tests on that branch: 1,791 passed, 12 skipped (19 new).

**Done on `track-record-note`** (`c7d91e6`, cut from `main`; not merged)
- The Screener's fallback beside a rating now reads "No current track record
  for this ticker", then one of three reasons: no check was ever run; the
  last one (with its date) is older than 120 days; the last one gave no
  number. An expired number is never repeated.
- Tests on that branch: 1,718 passed, 10 skipped (5 new, 1 changed).

**Measured**
- This PC has two OneDrive folders. `$env:OneDrive` is the university one;
  `$env:OneDriveConsumer` is the personal one. The checklist uses the second.
- The task setup's preview was run for real (it changes nothing). It names
  this PC's Python, this repo folder, and the copy and log paths in the
  personal OneDrive.
- A test caught a real fault in the log writer: every line was followed by a
  blank one on Windows. Fixed before the commit.

**Not done, and said so in the checklist**
- No real task has been created: that would change Tane's PC. `--apply`
  reads the task back and fails if Windows did not keep what was asked.
- The note's change was not looked at in a browser. A local run of the app
  reads production and would call Finnhub. The page tests render the page.

**Next**
- Decision 8 is presented (golden cross shares the harness's account).

**Blockers**
- None.

## 2026-12-03 · Lead · Review, decision 8 (golden cross and the harness's account)

**Decided by Tane**
- Leave the account as it is, with the three points recorded (the live result
  is not counted until the first own trade; the harness stays off and the SPY
  benchmark bot gets its own account; the bot page's wording on the Phase 6
  list).
- Add a guard in code: the harness cannot be enabled while its keys are
  shared with an active bot. Own branch, shown before merge.
- Check whether Alpaca paper accounts credit dividends to any bot.
- From decision 7: opening the Screener, Validation and Trading Bot pages
  read-only to the guest demo goes on the production list ahead of Phase 6.
  Plan it on its own branch and show him before anything is built.
- He will check the `track-record-note` branch in a local run before merging.

**Measured (read-only)**
- Dividend entries in each account's cash ledger since funding, pulled 3 Dec:
  top 15: 4, $15.48; Strong Buy: 4, $7.48; top decile: 17, $14.96; creator: 0;
  the SPY account: 0. The same as the 2 Dec ledger.
- SPY's dividend on Alpaca's own list: ex 18 Sep, payable 30 Oct, $1.888834 a
  share. 13.125418 shares held: $24.79 due, none paid, 34 days on.
- No order was placed, cancelled or changed. `bot_config` untouched.

**Done on `harness-guard`** (`e4df5e9`, cut from `main`; not merged)
- `journal.upsert_config` refuses, saving nothing, a change that switches a
  strategy on, moves its keys or creates it switched on while another
  switched-on strategy uses the same keys. A change that touches neither is
  never refused, so the Stop button always works.
- The runner refuses to trade when two switched-on strategies share an
  account anyway (rail `shared_account`), for both of them, and records why.
  That row does not count as a run. A stopped strategy still holds its
  account.
- Tests on that branch: 1,729 passed, 10 skipped (16 new). One existing test
  had both rows switched on with the same keys; its set-up now has the
  retired harness off, as production holds it.

**Done on `guest-readonly-pages`** (`863e2e1`, cut from `main`)
- `docs/guest-readonly-pages-plan.md` only. Four questions for Tane in it.

**Done here**
- Report: the end of Section 6.1, Section 11 item 8, Sections 12 and 13, and
  a new Section 15 with the three lists.
- Registry: `WS00-BT` `decided_3_dec_2026` and `dividend_check_3_dec_2026`;
  a new `phase_5_conventions`.
- `dividend_credit_check.py` -> `dividend_credit_check.json`.

**Not as asked, and why**
- Tane's instruction on dividends was conditional: "if not, record that every
  comparison must use SPY without dividends, or add dividends back". The
  answer is mixed, so I recorded a rule with two halves and marked it as mine
  for him to confirm.

**Next**
- Decision 9.

**Blockers**
- None.

## 2026-12-03 · Lead · Review, decision 9 (Top 15), and answers on dividends, the guard and guest pages

**Decided by Tane**
- Decision 9: leave Top 15 running. Record the four reasons, plus (5) the
  live bot and the backtest may use different universes, checked first as
  soon as Phase 5 starts, and (6) a live bug before 29 Nov cannot be ruled
  out, since the decision check covers 29 Nov to 2 Dec only. The
  investigation is the first job of Phase 5. The tournament rules must say
  what "paused" does with held positions.
- Dividends: one rule. Every account is measured on total return, and any
  dividend owed but not paid is added back in the measurement, not the
  account. Before Phase 5, check owed against paid for the three
  stock-holding bots.
- The guard: approved after the usual code review; findings shown before
  merge.
- Guest pages: (1) open Validation now, with his line above the stored
  result, and confirm the projection's lean stays off for every viewer;
  (2) show the bot page; (3) stored leaderboards plus the stored per-factor
  breakdown for leaderboard names, no outside calls; (4) his banner, and
  "Research project, not investment advice" on all three pages. Build it on
  its branch with tests first; screenshots before merge.

**Done here**
- Report: Sections 6.1 (the one rule, with my first proposal named as
  replaced), 6.3 (the decision and the six reasons), 11 and 15.
- Registry `phase_5_conventions`: the dividend rule rewritten;
  `top_15_outside_its_range`; `what_paused_means`.
- Bot audit: the decision and the six reasons.

**Not done yet**
- Owed against paid for the three stock bots. Tane set it for before Phase 5.
  It is on the list in Section 15.

**Next**
- The code review of `harness-guard`, then the guest pages, then decision 10.

**Blockers**
- None.

## 2026-12-03 · Lead · The guard's review, the guest pages, and the lean

**The guard (`harness-guard`, now `c7ef594`)**
- Code review at the usual level: 8 findings. Fixed 6: a shared-account
  refusal now makes the job go red; the runner also refuses two key names
  that hold the same key (the key is never logged); a trailing underscore in
  a key name no longer slips past; the rail uses the strategy it was asked
  about; the seed checks its whole list before writing; the runner tests use
  a tripwire instead of stand-ins.
- Left for Tane: a warning on the bot page when two bots clash; the
  check-then-write race (documented; the runner's rail is the backstop).
- Tests in a working copy with no `.env`: 1,736 passed, 10 skipped, 1 failed.
  The failure is a price-history test on `main` that passes only with Alpaca
  keys in the environment. This branch does not touch it.
- Found on the way: the test set-up does not clear broker keys. On this PC a
  runner test that got past the rails would reach the real paper broker.

**The guest pages (`guest-readonly-pages`, now `2e72109`)**
- Built with tests first, on Tane's four answers. A guest reads the stored
  leaderboards with their six factor scores, the stored index validation
  under his audit line, and the bot page. Run, save and watchlist controls
  are hidden. His banner and "Research project, not investment advice" are
  on all three pages.
- The reasons behind each factor score are not stored with the leaderboard
  (only the six scores are), so the page says so.
- **Opening the pages on a copy of the real stored results found what the
  tests had missed:** the bot page reached for Finnhub (a company name) and
  Alpaca (prices) when they were not cached. The connections were refused by
  the check, so nothing was called. Fixed: the page gate switches the cache
  to stored-only for a guest on these three pages. Re-checked on 1,481 real
  decisions: 0 outside attempts.
- Tests on that branch: 1,737 passed, 10 skipped (24 new).
- Screenshots taken from a local run on a scratch database seeded from the
  3 Dec copy, with the outside-service keys blanked. No production contact.

**The lean (`lean_check.py` -> `lean_check.json`)**
- Off for all 500 S&P 500 names and for any name outside it. The stored
  result is t 2.05 against 2.09. It does not depend on the viewer. It is not
  locked off.

**Working copies**
- The main folder was switched to another branch mid-task. The lead now
  works in `.claude/worktrees/` and leaves the main folder's branch alone.
- The number check needs two parts of the raw data; they were copied into
  the research working copy. 520 checks, 0 failed.

**Next**
- Decision 10 is presented.

**Blockers**
- None.

## 2026-12-03 · Lead · Review, decision 10, and four more production branches

**Decided by Tane**
- Decision 10: a note under the chart now, in his wording, on its own small
  branch; the line itself is fixed in Phase 5.
- Lock the projection's lean off in config until the monthly validation uses
  the corrected method; merged before the next monthly run.
- Guard: add the bot-page warning; leave the race.
- Tests: clear broker keys in the shared set-up; mock the price-history test
  that needs Alpaca keys.
- Guest pages: a test that the page cache never serves one viewer's view to
  another, separating by role if needed; reword "the pooled run below".
- Put the main folder back on `main`; keep every other branch in a working
  copy; give a merge order with `snapshot-job` first and
  `guest-readonly-pages` last.

**Done** (each in its own working copy under `.claude/worktrees/`)
- `spy-line-note` (`2d7a048`): the note, shown only when the SPY line is
  drawn. It carries "(Both figures are to 1 Dec 2026.)", which is mine.
- `lean-lock` (`3fd5556`): `OUTLOOK_LEAN_LOCKED = True` in
  `engine/projections.py`. Every ticker gets confidence 0 whatever is stored;
  the page says the lean is switched off and why. The six tests of the lean
  itself switch the lock off, so the mechanism stays tested.
- `test-broker-keys` (`bd80282`): the shared set-up removes every `ALPACA_*`
  variable before each test. 1,717 passed, 10 skipped, with made-up keys in
  the environment and with none.
- `harness-guard` (`4b577fd`): the bot page names the clashing pair and says
  neither is trading.
- `guest-readonly-pages` (`7147906`): the 13 shared reads behind the bot page
  are keyed by viewer. The test written first showed the fault was real: an
  owner was handed the empty result a guest had computed without fetching.
- The main folder is on `main`.

**Measured**
- The next monthly validation: its timer line is `0 4 1 * *`, so 1 Jan 2027
  04:00 UTC, 5:00pm NZ.
- Trial merge of all seven in order, in a throwaway working copy: no
  conflict after one fix (two branches both added tests at the end of
  `tests/test_bot_page.py`; the note's tests were moved). Whole suite on the
  merged result: 1,863 passed, 12 skipped.

**Next**
- Decision 11, then decision 1.

**Blockers**
- None.

## 2026-12-03 · Lead · Review, decision 11 (nothing per account is published); the review ends

**Decided by Tane**
- Take them out, all of them: remove the friend's line; replace his own usage
  figures with aggregates only ("4 accounts, 1 active user"), in the evidence
  file too.
- Before the first push: tag the full branch locally as
  `research/phase-0-archive` (never pushed), then make a cleaned, squashed
  `research/phase-0`. Cite no commit that exists only in the archive.
- Turn the scan into a git pre-push hook that runs on every branch and blocks
  the push if it finds anything.
- After that, Phase 0's decisions are done. He does the deploy steps and the
  merges himself.

**Done**
- The tag was made first, on the branch as it stood.
- `research/lab0/publishable.py` and its tests: per-account rows out, one
  aggregate in. Applied to `feature_usage_evidence.json`; the evidence script
  now applies it before it writes.
- The audit, the report, the registry, this log and the hand-over say
  "4 accounts, 1 active user" and nothing per account.
- `scripts/pre_push_check.py` with 33 tests, and its installer.
- The branch was squashed to one commit on its base.

**Measured**
- Scan of what all eight branches add, before the clean-up: no token, no
  account id, no personal email, no PC user name, no project database host.
  The 9 database addresses on this branch are made-up test addresses.
- Commit ids cited by the research documents: every one is on `main` or on a
  branch waiting to be merged, except two that were only in this branch's
  history. Those two now read "see local archive".
- Number check: 525 checks, 0 failed.

**Left in, and flagged to Tane**
- The manual paper account's order count and dates; the number of tickers
  whose earnings were opened; the number of tickers on the home page's
  earnings list. Section 4.9 of the report speaks of "ten holdings", a round
  figure the site's own Validation page already uses.

**Not decided**
- Decision 1 (accept the report and the cleanup list) was parked and has not
  been answered. Phase 1 has not started.

**Blockers**
- None.

## 2026-12-03 · Lead · Decision 1: Phase 0 accepted; the gate items

**Decided by Tane**
- Decision 1: accepted. The gate passes once five items are done (below).
- Keep "(Both figures are to 1 Dec 2026.)"; the validation audit line shows
  to everyone; the remaining usage traces stay.
- Then merge into `main`, running the full suite after each and stopping if
  anything fails: `test-broker-keys`, `harness-guard`, `lean-lock`,
  `spy-line-note`, and the hook-installer branch. Push nothing.
- Later, on his word: `snapshot-job`, `track-record-note`,
  `guest-readonly-pages`, same rules. Phase 1 starts in a fresh session.

**Done**
- Item 1: `gh_runs.py`. 45 figures rebuilt from the five stored run lists; 0
  differ from the stored summary. Four files marked "not reproducible from
  the repo" at every place the report quotes them.
- Item 2: Section 4.3 and the registry say the 2.12 is one of about 40 cells
  and not a result.
- Item 3: report Section 15 and the registry carry the two plan items.
- Item 4: `research/PROGRAM.md` corrected line by line from Section 10, and
  Section 6.3 rewritten. `CLAUDE.md`'s `.env` statements are corrected on
  `pre-push-hook`.
- Item 5: branch `pre-push-hook`, cut from `main`.

**Measured**
- The proportional rule for the time splits: the first plan was 108, 48 and
  47 months of 203 (53%, 24%, 23%). Applied to the 131 months from January
  2016 to November 2026: 70, 31 and 30 months.

**Not as asked, and why**
- `CLAUDE.md`'s test count is not corrected yet. It changes with every
  merge, and `snapshot-job` already rewrites that line, so a third edit of
  the same line would only collide. It is set once the merges are done.
- The split dates in PROGRAM.md are the rule's arithmetic, marked as waiting
  for Tane's confirmation, because where a lockbox starts is his decision.

**Blockers**
- None.

## 2026-12-03 · Lead · Merges into `main`; Phase 0 closing note

**Done**
- Merged into `main` in Tane's order, the whole suite after each, nothing
  pushed: `test-broker-keys` (1,717 passed), `harness-guard` (1,744),
  `lean-lock` (1,749), `spy-line-note` (1,751), `pre-push-hook` (1,787), then
  `pre-push-hook` once more for an installer fix (1,789). 10 skipped each
  time. No merge needed a hand.
- The pre-push hook is installed from `main` and passes on what `main` would
  push.
- The three branches still waiting were tried on a throwaway copy of the new
  `main`: no conflict.

**Waiting on Tane**
- The snapshot job's deploy steps 1 to 6, and his local check of
  `track-record-note`. Then, on his word: merge `snapshot-job`,
  `track-record-note` and `guest-readonly-pages`, same rules.
- Every push, to GitHub and to the website. `lean-lock` must be on the
  website before 1 Jan 2027, 5:00pm NZ.
- The time splits in `research/PROGRAM.md` Section 6.3, to confirm or change
  in Phase 1.

**Phase 0 closing note.** Phase 0 set out to find what the platform's
evidence was really worth before anything new was built on it, and the answer
is less than the platform said. The score that was validated has four
factors, not six. Its headline result came from testing today's index
members and from a market-cap error: on true members with the error fixed,
the monthly composite is +0.0274 (t 1.80) in the S&P 500 and +0.0226 (t 1.66)
in the S&P 400, against a bar of 2.00, so neither is significant, and
valuation's t of 3.12 falls to 1.05. No bot beats SPY, no backtest clears the
luck bar, and Top 15's live result sits outside its own backtest's range for
reasons not yet known. What Phase 0 leaves behind is the means to do better:
a lab that reproduces the engine's numbers exactly, a membership history and
a price-identity rule, a pre-registered one-time test on 2016-2021 that has
not been looked at, a snapshot job so that scores and headlines are no longer
thrown away each week, a registry in which every test and every failure is
kept, and a list of what is still not known. Tane accepted the report on 3
Dec 2026 after going through its eleven decisions one at a time. Phase 1
starts in a fresh session.

**Blockers**
- None.

## 2026-12-03 · Lead · The last three merges

**Done**
- Tane did the snapshot job's deploy steps 1 to 6 and checked
  `track-record-note` in a local run (the expired case showed "last
  single-stock check was run on 6 Jul 2026"). On his word, merged into
  `main`, the whole suite after each, nothing pushed: `snapshot-job` (1,867
  passed), `track-record-note` (1,872), `guest-readonly-pages` (1,901). 12
  skipped each time.
- A small docs branch after them: `CLAUDE.md`'s test count (1,913 collected)
  and the checklist's done steps.
- The pre-push check passes on what `main` would push (32 commits).

**Measured**
- The first real snapshot: 09:14:01 UTC on 3 Dec (10:14pm NZ), complete,
  nothing skipped, 7 files.
- The copy in his personal OneDrive: 7 of 7 data files match the run
  record's hashes.

**Two things that went wrong on the way, neither in the code**
- Twice a command was run from one of the lead's working copies, which have
  no `.env`: the snapshot script and then the local app fell back to an
  empty local database. Both said so on screen. Nothing reached production
  from those runs.
- The first real upload was refused by Hugging Face (403) because the
  read-only token had been pasted. Nothing was written. The write token then
  worked.

**Waiting on Tane**
- `git push origin main`; then the timer entries
  (`setup_github_timer.py --apply`); then one manual run of the snapshot
  workflow, which proves the GitHub secret holds the write token only if it
  runs on a new UTC day (after 1:00pm NZ on 4 Dec), because a same-day run
  says "already taken" and writes nothing.
- The monthly copy's scheduled task.
- `git push space main`, before 1 Jan 2027, 5:00pm NZ, for the lean lock.

**Blockers**
- None.

## 2026-12-03 · Lead · Everything pushed; the research branch merged into `main`

**Done by Tane**
- Pushed `main` to GitHub and to the website. Added the snapshot job's timer
  entries, ran the workflow once by hand, and created the monthly copy's
  scheduled task.

**Checked (read-only)**
- `main`, GitHub and the website were level at `f371230`; the site answered
  healthy.
- All ten planned timers present, two of them the snapshot job's.
- The manual run connected as `copilot_app` and said "already taken": the
  same UTC day, so nothing was written. The GitHub secret's write permission
  is first proven by the timed run on Monday 7 Dec, 4:30am NZ.
- The scheduled task: first of each month, catches up after a missed start.
  It had not yet been run once; its log file did not exist.
- Nothing uncommitted in the main folder or any working copy.

**Done**
- On Tane's word, merged `research/phase-0` into `main`: no conflict; 2,176
  passed, 15 skipped. Nothing pushed.
- The hand-over's starter prompt rewritten for Phase 1, cut from `main`.

**Next**
- Phase 1, in a fresh session, from the starter prompt at the end of
  `research/HANDOFF.md`.

**Blockers**
- None.

## 2026-12-03 · Lead · A failed check after the merge, and its fix

**What failed**
- After `research/phase-0` was merged into `main`, the number check failed on
  "the guest demo opens five pages". The audit's figure was right when
  measured. The code on `main` now opens eight, because the guest pages
  change had been merged the same evening. Stopped and brought it to Tane.

**Done, on his word**
- A dated note in the feature audit and in the report's Section 5.
- The check reads the code as audited for the five, and today's code for the
  eight.

**Blockers**
- None.

