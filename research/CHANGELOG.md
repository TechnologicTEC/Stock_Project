# Research changelog

Changes to the protocol, to a pre-registration, or to a method after it was
written down. Each entry: date, what changed, why, who approved.

## 2026-12-02

- **Phase 0 scope (Tane).** 2016-2021 is treated as untouched for the existing
  score. Phase 0 computes no score-versus-return number before the start of the
  current five-year validation window. PROGRAM.md Section 4 says the period was
  "looked at twice"; `docs/scoring-experiment-plan.md` says it was never touched.
  Phase 0 searches the history and reports what it finds.
- **Forward returns (Tane, with a correction).** The existing validation uses
  price-only returns (split-adjusted, no dividends). New measurements report
  total returns as the main figure with price-only beside them; the reproduction
  gate stays on price-only so it can match the stored numbers.
- **Window per universe (lead, clarification made before any result).** The
  registry names "the stored S&P 500 window" (2021-09-01 to 2026-08-31). The
  stored S&P 400 result uses its own window, 2021-07-28 to 2026-07-27. Each
  universe is reproduced on its own stored window, so the earliest as-of date in
  Phase 0 is 2021-07-28 for the S&P 400 and 2021-09-01 for the S&P 500. Both
  periods are already seen. Nothing earlier is scored. For Tane to confirm.
- **Market-cap correction (Tane).** Raw unadjusted close times the share count at
  that date; where a split falls between the share count's date and the as-of
  date, the count is adjusted by the split ratio and the row is flagged.

## 2026-12-02 (Step 3)

- **Engine version.** `main` gained `c6893a8` (price-cache consistency fix) while
  Phase 0 was running. It was merged into `research/phase-0` after survivorship
  stage 2. Gate 1 and Gate 2(b) were run again on the merged code and passed with
  the same figures, so results before and after the merge are comparable.
- **Membership anchor (lead).** Membership is rebuilt backwards from the project's
  own list files, last refreshed 17 Nov 2026, because those are the lists the
  platform applies. Log entries dated after 17 Nov are not undone. The index
  counts companies, so second share classes (GOOG, FOX, NWS, DISCK, UA) are not
  counted towards the 500.
- **Aliases and one added change (lead).** 13 ticker aliases and one change the
  public log lacks (WestRock to Smurfit Westrock, 8 Jul 2024), each with its
  evidence, in `research/workstreams/ws-00/aliases.csv` and `extra_changes.csv`.
  Two of these were found by the date-added cross-check after the first stage 2
  run. That check looks at no return. Both runs are counted in the registry.
- **Overlap check not done (lead).** The registered overlap check needs a dated,
  independent holdings list. None was obtained for free. Reported as not done,
  with the date-added comparison (S&P 500 only) in its place.
- **Failures (lead, after the price test, before any IC with these names).** A
  failed company's last traded close overstates what holders got. The registered
  delisting rule stays the main figure; a sensitivity with failures at -100%
  after their last trade is reported beside it.
- **Method for stages 3 and 4 (lead, before any price or return for the added
  names).** Written into the registry under WS00-U1 `stages_c_d_method`: how a
  past member is identified (archived copies of SEC's ticker list), priced
  (Alpaca "as of" its last member date), given a sector, and how a name that
  stops trading inside the horizon is treated.
- **Finnhub rule relaxed once (lead).** `LIMITS.md` said research does not call
  Finnhub. Past members have no copied profile, and the SEC industry code
  reproduces the platform's sector bucket for only 80.7% of today's names. So
  one paced pull (at most 270 calls, 1.5 seconds apart, about 7 minutes) fetches
  profiles for past members; the industry code is the fallback where Finnhub has
  nothing. Six test calls were made first.
- **As-of date for past-member prices (lead, before any return).** The registry
  says prices are asked for "as of the name's last member date". Measured: asked
  as of a date after a name stopped trading, Alpaca returns only the stretch
  under its last ticker (Dayforce as of 7 Feb 2026 starts at its Feb 2024
  rename). An index removal is often dated a few days after the last trade. So
  the pull asks as of the last member date and 15 and 45 days before it, and
  keeps the longest answer. All three dates are inside the span where the
  ticker was checked to mean one company.
- **Two more aliases (lead).** The identity check for stage 3 (which reads no
  price) found two "past members" with the same SEC company number as a name in
  today's lists: FBHS is today's FBIN, GPS is today's GAP. Both added to
  `aliases.csv` for the S&P 500; stages 1 and 2 re-run and counted as a third
  variant of the A-against-B comparison.
- **One company number per past member (lead).** Four names changed SEC company
  number while keeping their ticker (AZPN, QDEL, RCM, CADE). The number covering
  more of the member span is used; earlier dates stay unscored and are counted.
  Decisions and evidence are in `past_members_overrides.csv`.
- **Grid M and total returns for the survivorship sets (lead).** The registry
  lists grids R and M. Stages B, C and D are measured on grid R now; grid M and
  total returns need bars not yet pulled and are reported with Step 4.
- **Stages 3 and 4 will be run together (lead).** The price test showed Alpaca
  returns history for delisted names with the existing keys, so past members
  that still trade and those that were delisted can be added in one pass.
- **Known gaps left in set D (lead, after the run; nothing re-run).** John Wiley
  (WLY) has no return on 9 dates in 2021-22: it traded as JW.A then and Alpaca
  did not join the two. FRC, SBNY and Cadence Bank have prices but no SEC
  filings, so they are in the level-return check but in no IC. Alpaca shows
  Signature Bank trading at $70 until 2025, which is not believable; it is
  unscored, so it touches no IC. Wiley is not patched, to avoid a fifth variant.


## 2026-12-02 (Step 4.1, written before the split test was run)

- **How splits are found (lead).** The registry fixes the correction, not where
  split dates come from. They are read off the ratio of the raw close to the
  split-adjusted close, which steps at each split (`lab0/splits.py`). A step
  under 1% is treated as rounding. Alpaca's own corporate-actions list is used
  as a cross-check for today's names, not as the source, because it is keyed by
  today's symbol and cannot be asked "as of" a past date.
- **What counts as "differs" (lead).** The corrected and engine market caps are
  called different when they differ by 0.2% or more; less is rounding in the
  adjusted price.
- **Spin-offs come along (lead, found while reading the code).** The engine
  scales a parent's prices before a spin-off (`engine/spinoffs.py`), which is
  right for returns and momentum but makes the historical market cap too low
  before the spin-off, the same kind of error as a later split. Raw close times
  shares corrects it too. These name-dates are counted separately ("differs
  with no split").
- **Grid (lead).** WS00-S1 lists grids R and M. It is run on grid R now, for
  sets A and D; grid M and total returns follow with the rest of Step 4.
- **S2 and S3 are counts only in this step (lead).** S2: a name-date counts when
  a split falls after the filing of the earliest and on or before the filing of
  the latest of the eight quarters its EPS growth uses. S3: as registered (four
  summed quarters spanning more than 290 days). Their paired IC tests, which
  need corrected growth and derived fourth quarters, are not run here.
- **A count added after the first run of the split test (lead).** Spot checks of
  the correction showed two more input faults: for most names the "trailing
  twelve months" skips the fourth quarter (as WS00-S3 suspected), and for some
  names the newest share count or revenue fact is years old (Walmart's share
  count on 1 June 2024 is from January 2012; JPMorgan's revenue is from 2014).
  The script now also counts how old each input is on each name-date. It reads
  no return and changes no IC; the split test was run again only to add the
  count, and its figures are unchanged.

## 2026-12-02 (Step 4, return panel and factor tables; written before any of it was run)

- **Grid M, made exact (lead).** The registry says "first trading day of each
  month, information as of the prior close, forward return over 21 trading
  days". Read as: the score uses everything public up to the last trading day
  of the previous month (that day is the as-of date handed to the engine). The
  position is entered at the close of the first trading day of the month and
  held 21, 63, 126 or 252 trading days. So there is one full trading day
  between the information and the entry. An as-of date must be inside the
  index's stored window; nothing earlier is scored.
- **Effective dates on grid M (lead).** Monthly steps are counted as 21 trading
  days, so the 21-day horizon is non-overlapping (effective dates = dates) and
  the longer horizons are deflated by 21/63, 21/126 and 21/252.
- **Total return (lead).** From Alpaca's fully adjusted closes ("all": splits,
  dividends, and the spin-offs Alpaca knows). Where the engine has recorded a
  spin-off that the fully adjusted series does not show, the engine's recorded
  factor is applied on top. Price-only stays the engine's own series, so the
  only planned difference between the two is dividends.
- **Baseline for the factor tables (lead).** WS00-F1 to F3 were registered before
  the two corrections. Following WS00-S1's decision rule, the baseline is the
  corrected market cap on set D (every member on the date). The platform's own
  version (today's list, engine market cap) is shown beside it. Both grids.
- **Sector-neutral, made exact (lead).** Inside each date and sector bucket with
  at least 5 names, the score is replaced by its rank within the group (0 to 1)
  and the return by its difference from the group mean. Smaller groups are left
  out of the sector-neutral figure and counted.
- **Incremental IC, made exact (lead).** Names with all four factors on the date
  only. Each factor's rank is regressed on the other three factors' ranks
  (ordinary least squares with a constant) across those names; the statistic is
  the rank correlation of the residual with the forward return.
- **Notes after the run (lead; nothing re-run).** (1) Months have 19 to 23
  trading days, so a 21-day holding period can overlap the next month's by a
  day or two; the 60 months are counted as independent all the same. (2) Talen
  Energy (TLN) has engine prices before mid-2024 but no fully adjusted series
  from the fresh pull, so 36 of its rows in today's S&P 400 list have a
  price-only return and no total return; it was not a member then, so the
  baseline is untouched. (3) On one month-end the rebuilt S&P 500 holds 501
  companies (tolerance 5). (4) Every recorded spin-off is already in Alpaca's
  fully adjusted series, so no engine spin-off factor was needed for total
  returns.

## 2026-12-02 (rest of Step 4; written before any of it was run)

- **Where the remaining tests are measured (lead).** S2, S3, T1 and the "filled
  sector" half of B1 each need the universe scored again. They are run on the
  monthly grid only (21 trading days, total return, 60 non-overlapping months),
  on the baseline (every member on the date, corrected market cap), paired per
  date against the baseline. The 91-day grid is not re-scored for them.
- **S2, made exact (lead).** Each EPS fact is on the share basis of the day it
  was filed. For an as-of date, every visible EPS fact is divided by the factor
  of any split after its filing and on or before the as-of date; EPS growth is
  then the engine's own formula on those values. Only EPS growth changes.
- **S3, made exact (lead).** For each flow metric, annual facts are read from the
  same filings with the engine's own rules (first filed, same tags, same forms).
  Where a fiscal year has an annual fact and exactly three quarterly facts
  ending inside it and none at its end, a fourth quarter is added: annual minus
  the three, dated at the year end, public from the day the last of the four
  inputs was filed. Years that do not fit are left as they are and counted.
  EPS is treated the same way (annual EPS minus three quarters), which is the
  usual approximation.
- **T1 (lead).** "Generic curves" means every name is handed the default sector
  bucket; nothing else changes.
- **B1, made exact (lead).** (a) Count the names on the default bucket and why
  (no profile, no industry, or an industry no keyword matches). (b) Compare the
  stored points' factor scores with the fresh rebuild's. (c) "Every sector
  filled": a name on the default bucket is given the bucket most common among
  names with the same SEC industry code that do have one (the stage 3 fallback);
  names it cannot place stay on the default. Paired against the baseline.
- **M1 (lead).** Registered when the mid caps looked different. Run as written,
  on the platform version (where the gap was) and on the baseline (where it has
  mostly gone), on both grids, with no new scoring.
- **C1 (lead).** Labels and deciles on both grids, platform and baseline; excess
  return is over the equal-weight universe on the same date.
- **H1 (lead).** N = 10, the size of the stored holdings run (206 pooled
  observations, 16 Jul 2026, two-year window). Draws are from today's S&P 500
  list as the platform scores it, over the 91-day-grid dates inside that run's
  window, using the pooled rank correlation that run used. Seed 20261202. The
  sector-matched repeat needs the holdings themselves, which are not in the
  copy and are not read for this; it is reported as not done.
- **X1 (lead).** "Computable" is judged with the engine's own reconstruction at
  each 1 January from 2010, given a placeholder price, over the 1,154 names in
  the panel. Those are names that were in an index in 2021-26, not the index
  members of each earlier year, and the note says so.
- **P1 (lead).** The four-factor composite of a leaderboard row is the engine's
  own weighting of its four factor scores (`combine_factor_scores`).
- **Correction to earlier level returns for today's S&P 400 list (lead, 2 Dec
  2026).** Found while reading the calibration table: one score decile showed
  +12% a quarter. Cause: SharkNinja (SN) and Talen Energy (TLN) are in today's
  S&P 400 list, and for dates before they listed the price history holds another
  company's bars under the same ticker (returns of +11,971% and +986% on three
  dates each). Neither was an index member then, so sets B, C and D and every
  rank IC are unaffected (set A's composite IC moves from +0.0148 to +0.0137
  without them). What changes are three level figures reported for set A in
  stages 2 to 4: the equal-weight universe return is +3.23% per 91 days without
  those rows, not +4.69%; today's names that were not yet members returned
  +8.3%, not +13.3%; and the top fifth by score is +0.37 over the universe, not
  -0.98. The S&P 500 has no such rows. The earlier result files are left as
  they were; this entry and the log record the correction.

## 2026-12-03 (Step 6 backtests; written before any score-bot backtest was run)

Method details for WS00-BT part C that the registration left open. None changes
what is tested; each is fixed here before a result is seen.

- **Dates (lead).** The two monthly panels share 58 score dates (30 Sep 2021 to
  30 Jun 2026): the S&P 500 panel runs to Aug 2026, the S&P 400 panel starts
  in Jul 2021 and ends in Jun 2026. All 16 runs use the 58 shared months, so
  every run covers the same dates: 58 monthly runs, entries 1 Oct 2021 to
  1 Jul 2026, valued to the close of 31 Jul 2026. No date before either
  index's stored window.
- **One run a month (lead).** The run is on the entry day (the first trading
  day of the month), before the open, valuing holdings at the prior close;
  orders fill at that day's open. This is the registration's wording. It
  differs from grid M's forward returns, which enter at that day's close.
- **Prices (lead).** Total return. A fill or a mark uses the fully adjusted
  price: Alpaca's fully adjusted close, and for the open, the split-adjusted
  open x (fully adjusted close / split-adjusted close) on the same day. A name
  with no such price on the entry day cannot be bought: the order is cancelled
  and counted.
- **A name that stops trading (lead).** On the first session after a held
  name's last bar, the position is turned into cash at its last fully adjusted
  close (WS00-U4's rule). A gap with later bars is carried at the last close.
- **Which names are ranked (lead).** Members only (today's list for the
  platform version, members on the date for the corrected one), with a score,
  and with at least 0.50 of the factor weights present, which is the live
  leaderboard's own rule (`screener.MIN_FACTOR_WEIGHT`). On four factors that
  means at least three factors, or two fundamentals plus momentum. The live
  ranking can also count sentiment and analyst toward the 0.50, so this is a
  little stricter than live. Rows are ranked by `screener._rerank` and the two
  indexes joined by `screener.merge_leaderboards`.
- **Settings (lead).** Each strategy's own `bot_config` row as copied on 3 Dec
  2026 (15, 30 and 50 slots; 20% position cap; $10,000 start). Strong Buy has
  had 30 slots only since 27 Oct 2026; the backtest uses 30 throughout.
- **Strong Buy's second way (lead).** Two fixed numbers per universe, read once
  from the saved live leaderboards of 28-29 Nov 2026: if k names score 75 or
  more on six factors, the entry is the four-factor score of the k-th name by
  four-factor score; the exit likewise from the count at 70 or more. The hard
  exit (55) is left as it is. The strategy module's two constants are set to
  those numbers for the run and put back.
- **Cost (lead).** 10 basis points a side, and 17 beside it (the live fills
  measured in part A: 16.7 dollar-weighted, 17.9 mean).
- **Beside each run (lead).** SPY total return from the yfinance series already
  on disk (Alpaca's fully adjusted SPY was not pulled for the whole window;
  the two closes agree within 0.19% on all 1,634 shared dates). And the
  equal-weight universe: every ranked name of that run's version and universe,
  equal weight, re-formed each month, open to open, no cost.
- **Deflated Sharpe Ratio (lead).** On daily returns in excess of SPY total
  return, at 10 basis points, with N = 16 and the variance of the 16 runs'
  daily excess Sharpe ratios.
- **Golden cross (lead, noted after its run; nothing re-run).** One run per
  session after the close. The live pre-market run sees the same closes as the
  run before it, so it is left out. Cost levels are not counted as trials
  (N = 1). The yfinance series starts 29 Jan 1993, so the first decision is
  11 Nov 1993.

## 2026-12-03 (WS00-H2016, changed at approval; nothing had been computed)

- **Approval (Tane).** The one-time 2016-2021 test is approved with the 90%
  coverage gate as written.
- **Comparability check (Tane).** Added because a company counts as scored
  with a factor missing, so early months may test a different mix of factors
  (thin valuation in 2016; no 12-month momentum until Alpaca holds a year of
  prices). Per index, on the months that pass the gates: if valuation coverage
  is under 60%, or momentum is missing for more than 20% of names in more than
  20% of months, the main result is labelled "not comparable to the baseline"
  whatever its sign.
- **How the lead read "valuation coverage" (lead).** The share of scored
  name-dates with a valuation score, as WS00-M1 measured it, so the figure can
  be put beside 2021-26. Tane's "76%" is the S&P 500 on the platform's scores.
  The other three are 77% (S&P 500, baseline), 80% and 81% (S&P 400). The 60%
  limit is the same for both indexes.
- **New secondary test (Tane).** The composite on names with all four factors
  present. It cannot rescue the main test.
- **Price-source test first (Tane).** Before anything is computed, the WS00-U4
  source test is repeated with Alpaca on companies that left either index in
  2016-2020. If it fails, the lead stops and goes back to Tane. No paid source
  is used on the lead's own say.
- **What "fails" means (lead).** Any one sampled name without its own daily
  bars to its last trading day. The sample follows the WS00-U4 rule (3 most
  recent takeovers and 3 most recent failures per index, inside 2016-2020).

## 2026-12-03 (the Alpaca source test for 2016-2020 leavers; written before any price was asked for)

- **When it runs (Tane).** Now, in Phase 0, not at the start of Phase 1. It is
  gate 0 of WS00-H2016. Bar dates only: no return, score or IC on those dates.
- **How "takeover" and "failure" are read (lead).** The first test kept no
  script, so its rule is written down now, in `research/lab0/membership.py`
  (`exit_kind`), with tests. A removal counts only when the change log's own
  reason names the removed company: as the company acquired, or beside a
  failure word (bankruptcy, receivership, delisting, liquidation). A removal
  for size, a spin-off, a rename or an empty reason is neither. Nothing is
  judged from prices. Applied to the first test's dates, the rule gives the
  first test's 10 names exactly.
- **The sample is 8 names, not 12 (lead).** By the logs' wording 2016-2020 has
  one failure in each index (PCG, SCOR), so two of the three failure slots are
  empty in each. Mid-caps removed in distress are logged as "market
  capitalization change" and are not counted as failures, as in the first
  test. The three most recent takeovers in each index are all from 2020.
- **What "covered" means (lead).** `past_prices.bars_cover_exit`: the first
  bar is before the removal date and the last bar is no more than 10 calendar
  days before it. For a takeover the last bar must also be no more than 10
  days after it; bars that run on mean another company holds the ticker.
  The last trading day is judged from the log's removal date, because there is
  no second source for it. Each name is asked as of 1, 15 and 45 days before
  it left, raw daily bars from 1 Jan 2015, and the longest answer is kept.
- **A correction before the sample was final (lead).** The first draw compared
  the rule with the first test over dates ending 2 Dec 2026 and disagreed on
  one S&P 400 name (NWE, removed 18 Nov 2026). The first test drew from the
  membership rebuild, which ends on 17 Nov 2026. With that end date the two
  agree. One wording ("taken private by") was also added to the rule. The 8
  sampled names were the same before and after both changes.
- **A second reading, added after the answers were seen (lead).** The rule
  above keeps the longest of the three answers. For DLPH and SCOR the longest
  was the one asked 1 day before the removal, which was after the last trade,
  and it was a different series (DLPH joined to the earlier company on that
  ticker; SCOR running on to today). The names were judged again on the
  answers asked 15 and 45 days before only. Both readings are kept in the
  result file. Both give 8 of 8.

## 2026-12-03 (decision 4 of the review, and two follow-ups on the source test)

- **Windows (Tane).** Each index on its own stored window is confirmed for
  Phase 0. From Phase 1 on, all new measurements use one shared month-end
  calendar for both indexes; the stored windows are used only to reproduce old
  results. WS00-H2016 stays as registered.
- **Identity rule (Tane).** "Keep the longest answer" is replaced. A series is
  accepted only if its Alpaca asset ID, or its SEC company number, and its
  listing dates match the company.
- **How the lead built it (lead).** On the SEC company number. Alpaca's asset
  records have no dates, a reused symbol carries one name, and 85 of the 254
  past members have no record, so the asset ID cannot be the key. A company's
  listing dates are read from SEC's dated ticker lists (58 copies, Jan 2021 to
  Nov 2026): the first and last copy that carry its number. A traded bar
  (volume above zero) outside those dates makes the series "spliced". Bars
  with no volume after the last trade make it "padded". Written with tests
  before it was run on the 254.
- **Before 2021 (lead).** There are no dated SEC lists on disk. There the rule
  is: ask only as of days when the change log says the name was still a
  member (15 and 45 days before the removal, none before Alpaca's first bar);
  the answers must be one series; its dates must cover the exit. The first
  test's 8 names pass this too.
- **Earliest-leavers sample (Tane; details lead).** The 3 earliest removals
  dated 2016-2018 in each index, whatever the reason; a tie keeps the page's
  order. Fixed on disk before any price was asked for.
- **The reading of reasons was tightened (lead), after the earliest sample's
  labels were seen and before any of its prices were asked for.** Two of the
  six (ATW, EXR) were read as takeovers because a long reason told someone
  else's takeover first. The name must now sit right beside the verb. Tests
  added. The 8 names of the first sample and the 10 of the first test are
  unchanged. The count of 2016-2020 S&P 400 removals read as takeovers falls
  from 78 to 70; the 78 in `delisted_sample_2016_2020.json` is the older
  reading and is left as drawn.
- **The 19 names were asked twice (lead).** The saved-files step was re-run
  after the tightening, which cleared the first answers, so the 19 questions
  were asked again. Same answers both times.

## 2026-12-03 (Tane's ruling on ACE, the replacement sample, and three additions)

- **ACE (Tane).** 5 of 6 accepted. ACE is recorded as a change-log quirk: ACE
  was the buyer; the old Chubb Corp left in mid-January 2016, before the
  2016-2021 test's first possible date, so it can never enter that test. No
  call for CB: the ticker was reused and the identity rule cannot verify a
  series from before 2021.
- **The earliest-leavers sample is replaced (Tane).** Names that left in
  January 2016 test almost nothing. New sample: 3 per index that were members
  through 2016 and left in 2017-2018, any exit reason, same read-only
  bar-dates rules. The first sample's files are kept as the record of it.
- **How the lead drew the replacement (lead), written before any price was
  asked for.** In each index, the 3 earliest removals dated 2017-2018 among
  names with no row adding them from 1 Jan 2016 to their removal. "3 per
  index" did not say which 3; the earliest were taken, as in the sample it
  replaces. A tie keeps the page's order.
- **A series ends at its last bar with volume (Tane).** Now in code with
  tests: `past_prices.end_at_last_trade`, used by `identity.own_bars`. A bar
  with no volume inside a series is kept; only the tail is cut. Phase 0's own
  scripts are not changed, and their saved results stand.
- **Measuring the two splices (Tane; method lead).** `splice_effect.py` reads
  the saved panels, ends Healthcare Realty the day before 21 Jul 2022 (the
  change log's removal date) and WestRock the day before 8 Jul 2024
  (`extra_changes.csv`), works out those two names' forward returns again,
  and computes every IC again with Phase 0's own functions. It must first
  reproduce the stored results exactly or it stops. A third version also ends
  the padded names at their last traded bar, to measure what padding does.
  No score is recomputed. The report's other numbers are not changed.
- **WS00-H2016 (Tane).** Added to its known limits: before 2021, identity
  rests on the change log alone, with no dated SEC ticker lists.

## 2026-12-03 (decision 5 of the review; survivorship column C corrected)

- **Finnhub (Tane).** The one pull of 2 Dec is accepted. The rule stays "ask
  first". Any future request must give the call count, a pace no faster than
  30 a minute (half the limit), and a time window away from the live jobs'
  scheduled runs. Written into `research/data/LIMITS.md`.
- **Survivorship column C corrected (Tane).** Column C adds the dropped
  members that still trade. Healthcare Realty, WestRock, IHS Markit and
  SunPower had been counted in it because their saved price series ran on
  after each had left. They are taken out of C and stay in D. This changes
  numbers already reported:
  - Column C, IC (t): S&P 500 composite +0.0491 (1.95) to +0.0494 (1.95);
    S&P 500 valuation +0.0584 (2.23) to +0.0587 (2.26); S&P 400 composite
    +0.0437 (2.19) to +0.0427 (2.13); S&P 400 valuation +0.0495 (1.99) to
    +0.0483 (1.95).
  - S&P 400 names added by C: mean score 48.9 to 49.0; mean 91-day return
    -6.91% to -6.88%, which is -6.9% both ways.
  - Past members still trading 150 to 146; gone 104 to 108.
  - Columns A, B and D, and every other number in the report, are unchanged.
    D keeps the four with their saved returns; the repair of Healthcare
    Realty's and WestRock's returns is reported beside it, not folded in.
- **How (lead).** `survivorship_column_c.py` reads the saved panels and must
  reproduce the stored column C and stage figures exactly before it changes
  anything. `survivorship_stage34.json` and the panels are left as they were.

## 2026-12-03 (decision 6 of the review: the snapshot job)

- **Build it (Tane).** All five points as advised: a private Hugging Face
  dataset, headlines with web addresses, the raw numbers kept, twice a week.
  Built outside the research branch with tests first, a code review and a
  deploy checklist, and shown to Tane before it goes live.
- **Additions (Tane).** Each snapshot also saves the index member lists, the
  six factor scores per name, and the score's code version and as-of time. A
  token limited to the one dataset; the database read with the existing
  least-privilege role. Fail on an empty file or on row counts well below the
  last run's, and read back what was written. A monthly copy to a second
  place.
- **Raw numbers: the proposal's size guess was wrong (lead).** It said under
  100 KB a week, not measured. Measured: 0.69 MB compressed per snapshot for
  Finnhub's current values (126 a name, 997 names). The history block stored
  beside them (200 MB uncompressed for all names) is left out.
- **By-hand copies until it is live (Tane).** `snapshot_prod.py` has a
  `--weekly` switch that also copies the headlines and the raw-numbers table.

## 2026-12-03 (decision 7 of the review: the feature labels)

- **Labels approved (Tane),** with one row added and three changes. Nothing
  was deleted or changed in production by this decision.
- **Row 38 added, MEASURE-FIRST (Tane).** The history block inside the
  raw-numbers table. Counts change: 37 rows to 38; MEASURE-FIRST 10 to 11;
  KEEP 16, SIMPLIFY 5, CUT 3 and MERGE 3 are unchanged.
- **Row 11 (Tane).** The historical analyst and news-tone inputs stay CUT, but
  removal waits until WS-05 and WS-10 have reported, in case they reuse the
  code. In the suggested order it moves from step 3 to step 4.
- **Row 10 (Tane).** The track-record note is to say plainly that there is no
  current result: a separate small production change, now, on its own branch,
  shown to Tane before merge. Its data source is still decided in Phase 1.
- **A "demo value" column (Tane).** Added to the audit table, with its rule in
  the registry. High 7, Medium 7, Low 9, None 15. The mid-January re-read of
  the page-view rows weighs it beside the view counts.
- **A statement corrected (lead).** The audit and the report said the expired
  note "shows nothing for any ticker". The track-record line shows nothing;
  in its place the page prints a caption beginning "Not validated yet". Both
  documents keep the first wording with the correction beside it.
- **A size re-measured (lead).** The log of 3 Dec gave the history block as
  179 KB a name and the current values as 3.8 KB. Sized as compact content
  from the same saved copy: 157.3 KB and 3.4 KB, the block 97.9% of each
  record (`raw_numbers_parts.py`). The 51.9 MB table size is unchanged.

## 2026-12-03 (decision 8 of the review: golden cross and the harness's account)

- **Leave the account as it is (Tane).** No order. Golden cross's live result
  is not counted for or against its rule until its first own trade. The
  harness stays off, and WS-15's SPY benchmark bot gets its own new paper
  account. The bot page's wording goes on the Phase 6 list.
- **A guard in code (Tane).** The harness cannot be switched on while its keys
  are shared with an active bot. Built on branch `harness-guard`, cut from
  `main`, for Tane to see before merge. Not part of this branch.
- **Dividends checked (Tane).** Alpaca credited 25 stock dividends ($37.92) to
  three bots and did not credit SPY's $24.79 to the account that holds SPY.
  The lead recorded a comparison rule for Phase 5, for Tane to confirm
  (registry `phase_5_conventions`). No reported number changes: the report's
  main SPY figure already includes dividends and shows the price-only figure
  beside it.
- **From decision 7 (Tane).** Opening the Screener, Validation and Trading Bot
  pages read-only to the guest demo goes on the production list, ahead of
  Phase 6. A plan is on branch `guest-readonly-pages`. Nothing is built.
- **A new report section (lead).** Section 15 keeps the lists carried forward:
  production changes ahead of Phase 6, the Phase 5 list and the Phase 6 list.

## 2026-12-03 (decision 9 of the review: Top 15; and one rule for dividends)

- **Top 15 is left running (Tane).** No Stop, no order. Six possible reasons
  for its place outside the backtest's range are recorded before any is
  tested: the four the audit listed, plus two Tane added (the live bot and
  the backtest may not use the same universe, checked first when Phase 5
  starts; a live bug before 29 Nov cannot be ruled out). The investigation is
  the first job of Phase 5. The tournament rules must say what "paused" does
  with held positions.
- **Dividends: one rule replaces the lead's two-part proposal (Tane).** Every
  account is measured on total return, and a dividend owed and not paid is
  added back in the measurement, not in the account. Before Phase 5, owed is
  checked against paid for the three stock-holding bots. No reported number
  changes.
- **The guard (Tane).** Approved after a code review; he sees the findings
  before merge.
- **Guest pages (Tane).** The plan's four questions are answered; it is built
  on its branch, tests first, with screenshots before merge.

## 2026-12-03 (decision 10 of the review: the bot page's SPY line; four more branches)

- **A note now, the line in Phase 5 (Tane).** The note under the chart is in
  his wording. The lead added that both figures are to 1 Dec 2026, because
  they are fixed and the chart keeps moving.
- **The lean is locked off (Tane).** In config, until the monthly validation
  uses the corrected method. It must be merged and deployed before the next
  monthly validation, 1 Jan 2027, 5:00pm NZ.
- **Tests cannot reach a real broker (Tane).** The shared set-up clears every
  Alpaca key; the price-history test that needed them is fixed.
- **The guard (Tane).** The bot page now warns when two bots clash. The race
  is left as it is.
- **Guest pages (Tane).** The page cache is kept apart by viewer, with tests;
  a guest is no longer pointed at the pooled run.
- **A merge order (Tane).** Seven branches, the snapshot job first and the
  guest pages last. Trial-merged on 3 Dec: no conflict; 1,863 passed, 12
  skipped on the result. Report, Section 15.

## 2026-12-03 (decision 11 of the review: nothing per account is published)

- **Take them out, all of them (Tane).** The friend's line is removed. The
  owner's usage figures are replaced by one aggregate: 4 accounts, 1 active
  user. The evidence file is reduced the same way, and the script that writes
  it now reduces its own output (`research/lab0/publishable.py`).
- **A local archive and a cleaned branch (Tane).** The full branch is kept as
  the local tag `research/phase-0-archive`, never pushed. The branch for
  pushing is one cleaned commit. Two citations of earlier research commits
  now read "see local archive".
- **A pre-push check (Tane).** `scripts/pre_push_check.py`, installed
  as this PC's git hook by `scripts/install_pre_push_hook.py`. It reads every line
  every pushed commit adds and blocks a token, a database address with a
  password, a personal email, a user folder path, an account number, and the
  archive itself.
- **No reported research number changes.** The label counts and every
  score-versus-return figure are as they were.

## 2026-12-03 (decision 1: Phase 0 accepted; the five gate items)

- **Accepted (Tane),** once five items were done. All five are done.
- **1. The ten result files without scripts.** Six now rebuild from stored
  inputs: `gh_runs.py` rebuilds `gh_runs_summary.json` from the five stored
  run lists (45 figures, none different). Four are marked "not reproducible
  from the repo" wherever the report quotes them: `delisted_price_test.json`,
  `delisted_sample.json`, `prod_price_cache_check.json`,
  `membership_date_added_check.json`.
- **2. Section 4.3.** The S&P 400 91-day total-return t of 2.12 is stated to
  be one of about 40 cells on the same five years and not a result. Also in
  the registry (`not_a_result`).
- **3. Plan items.** Phase 1: market cap from a share count dated at the
  as-of date. Phase 4: the trailing-twelve-month fix, regardless of IC.
  Report Section 15; registry `phase_1_plan_items` and `phase_4_list`.
- **4. `research/PROGRAM.md`: every Section 10 correction applied.**
  - The multi-factor bar: the stored run used 2.76; 2.58 is the four-factor
    bar at 60 monthly dates.
  - 14 data clients, not 15 (three places).
  - The 2016-2021 years have not been looked at; "looked at twice" is
    withdrawn.
  - Golden cross is level with SPY only because its account is the SPY
    harness's (two places).
  - Four bots have their own account, not five.
  - Bot results carry their date: 1 Dec 2026, SPY -3.41% with dividends,
    creator -14.46% (three places).
  - The test count: 1,723 on `main` on 3 Dec 2026 (two places).
  - Mid caps: the stored figure reproduced; the cause was the universe.
  - Valuation's t of 3.12: reproduced as stored; 1.05 with both errors fixed.
  - Filings "from about 2010": replaced by the rewrite of Section 6.3.
- **4. `research/PROGRAM.md` Section 6.3 rewritten** from the filing-depth
  findings. Usable history runs from January 2016. By the section's own
  proportional rule: discovery January 2016 to October 2021, validation
  November 2021 to May 2024, lockbox from June 2024. These dates are the
  rule's answer, for Tane to confirm or change in Phase 1.
- **4. `CLAUDE.md`.** Its two statements that `.env` points at local SQLite
  are corrected on the branch that carries the push check to `main`
  (`pre-push-hook`), where `CLAUDE.md` is read from. Its test count is left
  until the waiting branches are merged, because every merge changes it and
  another waiting branch already rewrites that line. Not changed on this
  branch.
- **5. The push check on `main`.** Branch `pre-push-hook`, cut from `main`.
  The check and its installer moved from `research/tools/` to `scripts/` on
  both branches, so there is one copy.
- **Small calls (Tane).** The SPY note keeps "(Both figures are to 1 Dec
  2026.)". The validation audit line shows to every viewer. The remaining
  usage traces stay.

## 2026-12-03 (five branches merged into `main`; Phase 0 closed)

- **Merged into `main`, in Tane's order, not pushed:** `test-broker-keys`,
  `harness-guard`, `lean-lock`, `spy-line-note`, `pre-push-hook`. The whole
  suite ran after each and passed each time; `main` ends at 1,789 passed, 10
  skipped.
- **One fix after the fifth merge.** On `main` the installer's status said the
  hook was out of date when it was not, because git checks files out with
  Windows line endings there. Fixed on `pre-push-hook` with a test and merged
  again under the same rules.
- **Phase 0 is closed.** Closing note in `LOG.md`.

## 2026-12-03 (the last three branches merged into `main`)

- **Merged, in Tane's order, not pushed:** `snapshot-job`, `track-record-note`,
  `guest-readonly-pages`, each with the whole suite passing afterwards
  (1,867, 1,872 and 1,901 passed; 12 skipped). Then a small docs branch that
  sets `CLAUDE.md`'s test count (1,913 tests) and ticks the snapshot
  checklist's done steps.
- **The snapshot job has run for real** (Tane, 10:14pm NZ): 7 files written,
  read back and matched.

## 2026-12-03 (the research branch merged into `main`)

- **`research/phase-0` merged into `main` (Tane).** No conflict; the whole
  suite passed afterwards (2,176 passed, 15 skipped). From here the corrected
  `research/PROGRAM.md` is the one on `main`, and the lab's tests run with
  the main suite. The archive tag stays local.
- **`CLAUDE.md`.** The test count is 2,191, and the research row points at
  the hand-over and the Phase 0 report.
- **The hand-over's starter prompt** now starts Phase 1 from `main`.

## 2026-12-03 (the audit's guest-access facts are dated)

- **A number check failed after the research branch was merged into `main`.**
  The audit says the guest demo opens five pages. That was the code when it
  was measured; the guest pages change, merged the same evening, makes it
  eight. No reported number was wrong.
- **Fixed on Tane's word.** The feature audit and the report's Section 5 now
  say the guest-access facts are as measured on the morning of 3 Dec, and that
  the Screener, Validation and Trading Bot pages were opened to guests that
  evening. The "closed" notes in the audit table are left as measured.
- **The check** now compares "five pages" with the code as audited (commit
  `c6893a8`) and confirms today's eight are those five plus the three.

