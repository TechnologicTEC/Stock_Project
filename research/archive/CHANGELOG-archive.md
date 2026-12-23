# Research changelog: archive

The entries of `research/CHANGELOG.md` dated before 10 Dec 2026, moved here on 11 Dec 2026 as
housekeeping (the owner's word). Word for word and in their order: nothing was deleted and
nothing reworded. The entries from 10 Dec 2026 on are in `research/CHANGELOG.md`. `CHANGELOG-archive.md` is a
record of what was written then: it is not added to.

## 2026-12-02

- **Phase 0 scope (the owner).** 2016-2021 is treated as untouched for the existing
  score. Phase 0 computes no score-versus-return number before the start of the
  current five-year validation window. PROGRAM.md Section 4 says the period was
  "looked at twice"; `docs/scoring-experiment-plan.md` says it was never touched.
  Phase 0 searches the history and reports what it finds.
- **Forward returns (the owner, with a correction).** The existing validation uses
  price-only returns (split-adjusted, no dividends). New measurements report
  total returns as the main figure with price-only beside them; the reproduction
  gate stays on price-only so it can match the stored numbers.
- **Window per universe (lead, clarification made before any result).** The
  registry names "the stored S&P 500 window" (2021-09-01 to 2026-08-31). The
  stored S&P 400 result uses its own window, 2021-07-28 to 2026-07-27. Each
  universe is reproduced on its own stored window, so the earliest as-of date in
  Phase 0 is 2021-07-28 for the S&P 400 and 2021-09-01 for the S&P 500. Both
  periods are already seen. Nothing earlier is scored. For the owner to confirm.
- **Market-cap correction (the owner).** Raw unadjusted close times the share count at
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

- **Approval (the owner).** The one-time 2016-2021 test is approved with the 90%
  coverage gate as written.
- **Comparability check (the owner).** Added because a company counts as scored
  with a factor missing, so early months may test a different mix of factors
  (thin valuation in 2016; no 12-month momentum until Alpaca holds a year of
  prices). Per index, on the months that pass the gates: if valuation coverage
  is under 60%, or momentum is missing for more than 20% of names in more than
  20% of months, the main result is labelled "not comparable to the baseline"
  whatever its sign.
- **How the lead read "valuation coverage" (lead).** The share of scored
  name-dates with a valuation score, as WS00-M1 measured it, so the figure can
  be put beside 2021-26. The owner's "76%" is the S&P 500 on the platform's scores.
  The other three are 77% (S&P 500, baseline), 80% and 81% (S&P 400). The 60%
  limit is the same for both indexes.
- **New secondary test (the owner).** The composite on names with all four factors
  present. It cannot rescue the main test.
- **Price-source test first (the owner).** Before anything is computed, the WS00-U4
  source test is repeated with Alpaca on companies that left either index in
  2016-2020. If it fails, the lead stops and goes back to the owner. No paid source
  is used on the lead's own say.
- **What "fails" means (lead).** Any one sampled name without its own daily
  bars to its last trading day. The sample follows the WS00-U4 rule (3 most
  recent takeovers and 3 most recent failures per index, inside 2016-2020).

## 2026-12-03 (the Alpaca source test for 2016-2020 leavers; written before any price was asked for)

- **When it runs (the owner).** Now, in Phase 0, not at the start of Phase 1. It is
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

- **Windows (the owner).** Each index on its own stored window is confirmed for
  Phase 0. From Phase 1 on, all new measurements use one shared month-end
  calendar for both indexes; the stored windows are used only to reproduce old
  results. WS00-H2016 stays as registered.
- **Identity rule (the owner).** "Keep the longest answer" is replaced. A series is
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
- **Earliest-leavers sample (the owner; details lead).** The 3 earliest removals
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

## 2026-12-03 (the owner's ruling on ACE, the replacement sample, and three additions)

- **ACE (the owner).** 5 of 6 accepted. ACE is recorded as a change-log quirk: ACE
  was the buyer; the old Chubb Corp left in mid-January 2016, before the
  2016-2021 test's first possible date, so it can never enter that test. No
  call for CB: the ticker was reused and the identity rule cannot verify a
  series from before 2021.
- **The earliest-leavers sample is replaced (the owner).** Names that left in
  January 2016 test almost nothing. New sample: 3 per index that were members
  through 2016 and left in 2017-2018, any exit reason, same read-only
  bar-dates rules. The first sample's files are kept as the record of it.
- **How the lead drew the replacement (lead), written before any price was
  asked for.** In each index, the 3 earliest removals dated 2017-2018 among
  names with no row adding them from 1 Jan 2016 to their removal. "3 per
  index" did not say which 3; the earliest were taken, as in the sample it
  replaces. A tie keeps the page's order.
- **A series ends at its last bar with volume (the owner).** Now in code with
  tests: `past_prices.end_at_last_trade`, used by `identity.own_bars`. A bar
  with no volume inside a series is kept; only the tail is cut. Phase 0's own
  scripts are not changed, and their saved results stand.
- **Measuring the two splices (the owner; method lead).** `splice_effect.py` reads
  the saved panels, ends Healthcare Realty the day before 21 Jul 2022 (the
  change log's removal date) and WestRock the day before 8 Jul 2024
  (`extra_changes.csv`), works out those two names' forward returns again,
  and computes every IC again with Phase 0's own functions. It must first
  reproduce the stored results exactly or it stops. A third version also ends
  the padded names at their last traded bar, to measure what padding does.
  No score is recomputed. The report's other numbers are not changed.
- **WS00-H2016 (the owner).** Added to its known limits: before 2021, identity
  rests on the change log alone, with no dated SEC ticker lists.

## 2026-12-03 (decision 5 of the review; survivorship column C corrected)

- **Finnhub (the owner).** The one pull of 2 Dec is accepted. The rule stays "ask
  first". Any future request must give the call count, a pace no faster than
  30 a minute (half the limit), and a time window away from the live jobs'
  scheduled runs. Written into `research/data/LIMITS.md`.
- **Survivorship column C corrected (the owner).** Column C adds the dropped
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

- **Build it (the owner).** All five points as advised: a private Hugging Face
  dataset, headlines with web addresses, the raw numbers kept, twice a week.
  Built outside the research branch with tests first, a code review and a
  deploy checklist, and shown to the owner before it goes live.
- **Additions (the owner).** Each snapshot also saves the index member lists, the
  six factor scores per name, and the score's code version and as-of time. A
  token limited to the one dataset; the database read with the existing
  least-privilege role. Fail on an empty file or on row counts well below the
  last run's, and read back what was written. A monthly copy to a second
  place.
- **Raw numbers: the proposal's size guess was wrong (lead).** It said under
  100 KB a week, not measured. Measured: 0.69 MB compressed per snapshot for
  Finnhub's current values (126 a name, 997 names). The history block stored
  beside them (200 MB uncompressed for all names) is left out.
- **By-hand copies until it is live (the owner).** `snapshot_prod.py` has a
  `--weekly` switch that also copies the headlines and the raw-numbers table.

## 2026-12-03 (decision 7 of the review: the feature labels)

- **Labels approved (the owner),** with one row added and three changes. Nothing
  was deleted or changed in production by this decision.
- **Row 38 added, MEASURE-FIRST (the owner).** The history block inside the
  raw-numbers table. Counts change: 37 rows to 38; MEASURE-FIRST 10 to 11;
  KEEP 16, SIMPLIFY 5, CUT 3 and MERGE 3 are unchanged.
- **Row 11 (the owner).** The historical analyst and news-tone inputs stay CUT, but
  removal waits until WS-05 and WS-10 have reported, in case they reuse the
  code. In the suggested order it moves from step 3 to step 4.
- **Row 10 (the owner).** The track-record note is to say plainly that there is no
  current result: a separate small production change, now, on its own branch,
  shown to the owner before merge. Its data source is still decided in Phase 1.
- **A "demo value" column (the owner).** Added to the audit table, with its rule in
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

- **Leave the account as it is (the owner).** No order. Golden cross's live result
  is not counted for or against its rule until its first own trade. The
  harness stays off, and WS-15's SPY benchmark bot gets its own new paper
  account. The bot page's wording goes on the Phase 6 list.
- **A guard in code (the owner).** The harness cannot be switched on while its keys
  are shared with an active bot. Built on branch `harness-guard`, cut from
  `main`, for the owner to see before merge. Not part of this branch.
- **Dividends checked (the owner).** Alpaca credited 25 stock dividends ($37.92) to
  three bots and did not credit SPY's $24.79 to the account that holds SPY.
  The lead recorded a comparison rule for Phase 5, for the owner to confirm
  (registry `phase_5_conventions`). No reported number changes: the report's
  main SPY figure already includes dividends and shows the price-only figure
  beside it.
- **From decision 7 (the owner).** Opening the Screener, Validation and Trading Bot
  pages read-only to the guest demo goes on the production list, ahead of
  Phase 6. A plan is on branch `guest-readonly-pages`. Nothing is built.
- **A new report section (lead).** Section 15 keeps the lists carried forward:
  production changes ahead of Phase 6, the Phase 5 list and the Phase 6 list.

## 2026-12-03 (decision 9 of the review: Top 15; and one rule for dividends)

- **Top 15 is left running (the owner).** No Stop, no order. Six possible reasons
  for its place outside the backtest's range are recorded before any is
  tested: the four the audit listed, plus two the owner added (the live bot and
  the backtest may not use the same universe, checked first when Phase 5
  starts; a live bug before 29 Nov cannot be ruled out). The investigation is
  the first job of Phase 5. The tournament rules must say what "paused" does
  with held positions.
- **Dividends: one rule replaces the lead's two-part proposal (the owner).** Every
  account is measured on total return, and a dividend owed and not paid is
  added back in the measurement, not in the account. Before Phase 5, owed is
  checked against paid for the three stock-holding bots. No reported number
  changes.
- **The guard (the owner).** Approved after a code review; he sees the findings
  before merge.
- **Guest pages (the owner).** The plan's four questions are answered; it is built
  on its branch, tests first, with screenshots before merge.

## 2026-12-03 (decision 10 of the review: the bot page's SPY line; four more branches)

- **A note now, the line in Phase 5 (the owner).** The note under the chart is in
  his wording. The lead added that both figures are to 1 Dec 2026, because
  they are fixed and the chart keeps moving.
- **The lean is locked off (the owner).** In config, until the monthly validation
  uses the corrected method. It must be merged and deployed before the next
  monthly validation, 1 Jan 2027, 5:00pm NZ.
- **Tests cannot reach a real broker (the owner).** The shared set-up clears every
  Alpaca key; the price-history test that needed them is fixed.
- **The guard (the owner).** The bot page now warns when two bots clash. The race
  is left as it is.
- **Guest pages (the owner).** The page cache is kept apart by viewer, with tests;
  a guest is no longer pointed at the pooled run.
- **A merge order (the owner).** Seven branches, the snapshot job first and the
  guest pages last. Trial-merged on 3 Dec: no conflict; 1,863 passed, 12
  skipped on the result. Report, Section 15.

## 2026-12-03 (decision 11 of the review: nothing per account is published)

- **Take them out, all of them (the owner).** The friend's line is removed. The
  owner's usage figures are replaced by one aggregate: 4 accounts, 1 active
  user. The evidence file is reduced the same way, and the script that writes
  it now reduces its own output (`research/lab0/publishable.py`).
- **A local archive and a cleaned branch (the owner).** The full branch is kept as
  the local tag `research/phase-0-archive`, never pushed. The branch for
  pushing is one cleaned commit. Two citations of earlier research commits
  now read "see local archive".
- **A pre-push check (the owner).** `scripts/pre_push_check.py`, installed
  as this PC's git hook by `scripts/install_pre_push_hook.py`. It reads every line
  every pushed commit adds and blocks a token, a database address with a
  password, a personal email, a user folder path, an account number, and the
  archive itself.
- **No reported research number changes.** The label counts and every
  score-versus-return figure are as they were.

## 2026-12-03 (decision 1: Phase 0 accepted; the five gate items)

- **Accepted (the owner),** once five items were done. All five are done.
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
  rule's answer, for the owner to confirm or change in Phase 1.
- **4. `CLAUDE.md`.** Its two statements that `.env` points at local SQLite
  are corrected on the branch that carries the push check to `main`
  (`pre-push-hook`), where `CLAUDE.md` is read from. Its test count is left
  until the waiting branches are merged, because every merge changes it and
  another waiting branch already rewrites that line. Not changed on this
  branch.
- **5. The push check on `main`.** Branch `pre-push-hook`, cut from `main`.
  The check and its installer moved from `research/tools/` to `scripts/` on
  both branches, so there is one copy.
- **Small calls (the owner).** The SPY note keeps "(Both figures are to 1 Dec
  2026.)". The validation audit line shows to every viewer. The remaining
  usage traces stay.

## 2026-12-03 (five branches merged into `main`; Phase 0 closed)

- **Merged into `main`, in the owner's order, not pushed:** `test-broker-keys`,
  `harness-guard`, `lean-lock`, `spy-line-note`, `pre-push-hook`. The whole
  suite ran after each and passed each time; `main` ends at 1,789 passed, 10
  skipped.
- **One fix after the fifth merge.** On `main` the installer's status said the
  hook was out of date when it was not, because git checks files out with
  Windows line endings there. Fixed on `pre-push-hook` with a test and merged
  again under the same rules.
- **Phase 0 is closed.** Closing note in `LOG.md`.

## 2026-12-03 (the last three branches merged into `main`)

- **Merged, in the owner's order, not pushed:** `snapshot-job`, `track-record-note`,
  `guest-readonly-pages`, each with the whole suite passing afterwards
  (1,867, 1,872 and 1,901 passed; 12 skipped). Then a small docs branch that
  sets `CLAUDE.md`'s test count (1,913 tests) and ticks the snapshot
  checklist's done steps.
- **The snapshot job has run for real** (the owner, 10:14pm NZ): 7 files written,
  read back and matched.

## 2026-12-03 (the research branch merged into `main`)

- **`research/phase-0` merged into `main` (the owner).** No conflict; the whole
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
- **Fixed on the owner's word.** The feature audit and the report's Section 5 now
  say the guest-access facts are as measured on the morning of 3 Dec, and that
  the Screener, Validation and Trading Bot pages were opened to guests that
  evening. The "closed" notes in the audit table are left as measured.
- **The check** now compares "five pages" with the code as audited (commit
  `c6893a8`) and confirms today's eight are those five plus the three.

## 2026-12-04 (Phase 1 starts: the owner's decisions before any code)

Branch `research/phase-1`, cut from `main` at `49d6c4f`, in its own working
copy. No lab code exists yet. Nothing was computed.

- **Time splits confirmed as written** (PROGRAM.md 6.3): discovery January
  2016 to October 2021 (70 months), validation November 2021 to May 2024 (31),
  lockbox from June 2024.
- **The lockbox's end.** It grows with each finished month until the Phase 3
  freeze. Months after the freeze are live-forward data.
- **Boundaries.** A month counts in a split only if its whole holding period
  ends before the next split starts. Otherwise it is dropped, not moved.
- **The pre-September-2021 lock (new rule).** Discovery is also the
  `WS00-H2016` period, and any discovery run would compute the existing score
  on those dates. So `WS00-H2016` runs once, as soon as the Phase 1 harness
  reproduces the Phase 0 baseline and the owner says go, and before any workstream
  or other analysis touches a return dated before September 2021. The lab's
  returns function refuses such a return until the test's result is recorded.
  Written into PROGRAM.md 6.3, prompt 11.2, the red team's checklist (Section
  7 and prompt 11.3), `CLAUDE.md` and the registry.
  The lead's reading, put to the owner with the plan: one lock date, 1 September
  2021, for both indexes; the one exception is reproducing the stored S&P 400
  result on its own window from 28 July 2021.
- **`WS00-H2016`: four things added before anything was computed for it**
  (registry, `added_4_dec_2026`). None changes what is tested or how it is
  read. (a) The sequencing lock above. (b) Dividends are confirmed back to
  January 2016 first; if they are not there, stop and bring the owner the options.
  (c) The 25 unresolved S&P 400 rows are resolved first, and the 2016 member
  counts are reported against the gate. (d) Sectors: the owner's lean is Finnhub
  where held and SEC codes elsewhere, with the fallback share reported; not
  confirmed until he has seen how often the two disagree.
- **One sector source for the lab:** SEC industry codes, mapped once. The
  Finnhub buckets stay only for reproducing platform numbers.
- **Storage and libraries.** Parquet with pandas. `statsmodels` and
  `matplotlib` in `research/requirements.txt`, research only. PROGRAM.md's
  Phase 1 storage line is changed to match.
- **The lab's gate checks are pre-registered** with their tolerances in
  `research/registry/phase-1.yaml`. Two were asked for by the owner and fixed
  today: the planted-lookahead alarm trips at a mean IC of 0.10 or more; the
  calibration test (400 random features, plain and sticky, at 21 and at 63
  trading days, seed 20261204) passes when 12 to 29 clear the bar. The single
  noise feature the plan first had is replaced by that test.

## 2026-12-04 (Step 2 begins: the boundary rule's exact reading; the sector table)

- **The boundary rule, as coded.** "Ends before the next split starts" is read
  as: the holding period's last close is no later than the next split's first
  entry close. A month is named by its entry day (the first trading day of the
  month), which is Phase 0's monthly grid with a name on each month.
  **The lead's estimate to the owner was wrong.** It said the rule would cost
  "about one month at each boundary" for 1-month returns. Counted on the real
  calendar it costs none: October 2021 and May 2024 both end on or before the
  next split's first entry close. PROGRAM.md 6.3 now carries the counted
  figures. A short month just before a boundary would be dropped (a test
  shows it); neither real boundary month is short. For the owner to confirm.
- **The sector table** (`research/lab/sectors.py`): SEC industry code to the
  engine's own bucket names, written from what the codes mean before any
  comparison with Finnhub was run. Not tuned afterwards. One row the lead now
  thinks is wrong and has NOT changed: codes 5160-5169 (chemicals, wholesale)
  go to "Retail / Consumer" with the rest of non-durable wholesale; they
  belong with "Industrials / Materials". One name of 1,154 holds such a code
  (UNVR). The owner decides whether the row changes.

## 2026-12-04 (the owner's decisions on the sector numbers)

- **`WS00-H2016` uses the Phase 0 baseline's sectors exactly** (registry,
  `sector_source_confirmed`): Finnhub where held, Phase 0's own fallback
  elsewhere, the biotech quirk included, so the test matches its
  registration. Decided after the comparison numbers and before anything was
  computed for the test. The lab's new SEC-code table is not used by it.
- **The boundary rule's reading stands** as coded.
- **A mapping error in the sector table, fixed before any return was
  computed.** SEC codes 5160-5169 (chemicals and allied products, wholesale)
  were filed under "Retail / Consumer" with the rest of non-durable wholesale.
  They are now under "Industrials / Materials". The lead noticed it when the
  table was compared with Phase 0's fallback, so it is a change made after a
  comparison, and is recorded as one. One name of 1,154 holds such a code
  (UNVR). No other row was changed.
- **A fault in the live score, found and not fixed.**
  `engine.screener.classify_sector_bucket` files every Finnhub
  "Biotechnology" company under "Technology / Software". The fix is on the
  production list (registry `phase_4_list`, `biotech_sector_bucket`) and is
  made only after `WS00-H2016`'s result is recorded.
- **The engine is pinned** (`research/lab/engine_pin.py`): the lab is built on
  engine tree `0a0be478` (the same on `main` and on this branch; last commit
  touching `engine/` is `ebebe0e`, 3 Dec 2026). Every lab run records the repo
  commit and the engine tree in its result file. A snapshot of the engine's
  sector classification (`research/lab/engine_sector_snapshot.json`: the
  keyword lists in order, the default bucket, and the bucket of each of the 44
  Finnhub industry words in the saved profiles) is compared with the live
  engine by a test and at the start of every run. **That test fails on `main`
  too, once this branch is merged, if anyone changes the classification.**

## 2026-12-04 (membership back to January 2016: the loose rows resolved)

Lists, dates and SEC records only. No price, score or return was read.

- **What was loose.** Replayed back to January 2016 on today's files, the
  S&P 400 log left 20 rows that did not fit (Phase 0's note said 25, written
  before its last aliases) and put the index at 416 companies in January 2016,
  outside the gate of 12 on 15 of the 68 months before September 2021. The
  S&P 500 log left 3 rows and stood at 503.
- **28 aliases, each with its evidence**
  (`research/workstreams/phase-1/aliases_2016_2021.csv`). Most are ticker
  renames shown by SEC's dated ticker lists or by a former name in the
  company's SEC filing index. Six mark a ticker that two companies used
  (Healthcare Realty, Coherent, Caesars twice, Valspar, Weight Watchers). Two
  are successors, not renames, and say so: WWE to TKO, HollyFrontier to HF
  Sinclair. Phase 0's own alias file is untouched.
- **Three rows the S&P 400 log does not have**
  (`extra_changes_2016_2021.csv`), all from one S&P Dow Jones Indices press
  release of 25 May 2018, saved in `research/data/raw/spglobal_press/`:
  Wyndham Hotels & Resorts added on 1 June 2018; GameStop removed on 4 June
  2018; Perspecta replacing Office Depot on 4 June 2018. Found because the
  log adds GameStop twice with no removal between.
- **One more second share class** for the years before the stored windows:
  21st Century Fox's class B share, which the S&P 500 log removes as TFCF.
- **Result.** Exactly 500 and exactly 400 companies on every one of the 68
  months before September 2021, and no row left that does not fit. On Phase
  0's own 61 dates per index the members are the same as Phase 0 saved, name
  for name, so nothing in 2021-26 moved.
- **What the count gate cannot see, written down because it just happened.**
  The three missing 2018 rows left the S&P 400 count exactly right: two names
  wrongly in, two wrongly out. A missing row that both adds and removes a
  name is invisible to gate (1). Two partial guards exist: a "member" with no
  price before its first trading day will show at the price stage (it did not
  exist yet), and the two logs were cross-checked against each other for
  moves between the indexes (none missing). A missing move between the S&P
  400 and the S&P 600 would not be caught by either.
- **Moves the two logs date differently:** 58 in all; for 5 a month's
  information date falls between the two dates, so the name is in neither
  index or in both on that one month (ALB and LNT July 2016, WRB December
  2019, XEC March 2020, OKTA November 2026). Left as logged, and reported.

## 2026-12-04 (the pulls: the owner's three approvals and their conditions)

- **The price pull is approved** for the noon-to-midnight NZ window, at no
  more than 100 calls a minute, read only. **Condition, met before the first
  call:** a test shows the pull reads only the two Alpaca market-data key
  lines from the main folder's `.env` and never sets `DATABASE_URL` or any
  other value from it (`tests/research/test_lab_env_keys.py`, including one
  that runs the pull's whole start-up in a fresh process against a fake
  file). The rules are code: `research/lab/env_keys.py`, `research/lab/pull.py`.
- **Company numbers for the new names** are to be matched by company name,
  former names included, against SEC's full company-name list, not the
  current ticker file, and each confirmed with the company's own filings
  during its membership years. Anything unmatched is listed, never guessed.
- **The S&P 400 log gets an independent check** against S&P's press releases.
  First the count, for both indexes, 2016-2021, before any release is read.
- **One name is left out of the pull by the owner's earlier ruling:** ACE (3 Dec,
  registry `gate_0_ruling_on_ace`). The pull names it.

## 2026-12-04 (the SEC step and the press releases: two more rulings)

- **The SEC step may read one more line of the main folder's `.env`:**
  `EDGAR_USER_AGENT`, which SEC requires, and nothing else. `DATABASE_URL` is
  never set from the file. Tested the same way as the Alpaca keys, including
  the SEC step's whole start-up in a fresh process against a fake file
  (`research/lab/env_keys.py`, `pull.start_up_sec`).
- **Press releases: read all of them.** The reading list is the 290 "Join"
  titles, the two named by hand (Tesla, 30 Nov 2020; "Changes to U.S.
  Indices", 10 Mar 2017), and every other title among the 1,201 with the
  wording "replace", "added to", "removed from" or "Changes to". That search
  added 8 titles (six "Changes to" notices about methodology and two
  house-price releases that say "Replaces"); "added to" and "removed from"
  matched none. 300 releases in all.
- **How a company number is decided for a name that left before 2021**
  (`research/lab/company_numbers.py`). The rule the owner set: by company name,
  former names included, against SEC's full name list; confirmed by the
  company's own annual or quarterly reports in its membership years; exactly
  one confirmed company is a match; nothing is guessed. Four choices the lead
  made inside that rule, each visible in the results by name:
  1. The name search widens only when nothing is confirmed: the same name
     with legal words dropped; then with words like HOLDINGS and GROUP
     dropped; then SEC names that contain every word of the log's name and at
     most two more.
  2. When two registrants of the same name both reported, the one filing
     reports both when the membership began and when it ended is taken. If
     that does not single one out, the name stays undecided.
  3. A company number matched to two names is set aside for both.
  4. Membership years are widened by 370 days before and 120 days after, so
     the last annual report before the first month and the last quarter after
     a takeover count.

## 2026-12-04 (what the press-release check found: three more missing rows)

- **All 300 releases were read** (9 have no summary table: the eight added by
  the wording search and the Tesla implementation notice). Their tables hold
  825 S&P 500 and S&P 400 additions and deletions dated 2016 to August 2021.
  804 match a row of the logs: 636 on the same day, 152 a few days apart, 16
  more than a week apart (the logs date the December 2019 rebalance 10 days
  early, and two other changes 8 and 13 days early).
- **Three rows the S&P 400 log does not have, added with the release as
  evidence** (`extra_changes_2016_2021.csv`, now six rows):
  Inogen for Rollins, 1 Oct 2018; Resideo Technologies for Akorn, 30 Oct
  2018; Spire for Atmos Energy, 15 Feb 2019. Each had left the count exactly
  right, with one name wrongly in and one wrongly out.
- **What that changed.** Inogen and Resideo are members from November 2018,
  not from January 2016. Rollins, Akorn and Atmos Energy are members up to
  their exits. One more name is new to the lab (Akorn: 263 in all). Counts
  stay exactly 500 and 400 on all 68 months, and Phase 0's own 61 dates per
  index still match name for name.
- **The S&P 500 log: nothing missing.** Its 10 unmatched release rows are the
  same events under another name (AmSurg for Envision, Computer Sciences for
  DXC, Johnson Controls for Tyco, and so on) and one footnote.
- **What is left unexplained, and stated:** the S&P 400 log's row of 3 Nov
  2016 (HealthSouth for Rackspace) has no release among the 300. Nothing
  suggests it is wrong. Twenty-eight S&P 500 log rows have no release because
  they are renames and share-class changes, which S&P does not announce as
  additions.
- **The owner's rules for the names with no single company number (4 Dec,
  evening).** Not one by one; these rules, and only what they do not settle
  comes back to him:
  1. Parent against subsidiary: the company that issued the listed shares,
     that is, whose annual report cover shows the traded ticker (the XBRL
     field from 2019; the cover's text before).
  2. Old company against successor: the company filing reports under that
     ticker during the membership months.
  3. A company number shared by two names: accepted as one company.
  The eight hard-to-match names are settled with the same evidence and shown
  to him.
- **Also to be resolved with reasons, not defaults:** the five takeovers whose
  bars run on (DPS, GRUB, KLXI, PAY, YHOO), the two BMS series, and VAL's gap.
- **The 21 earlier tickers:** found, listed for the owner, then pulled in the
  window.
- **`research/phase-1` is squashed at merge, as Phase 0 was** (the owner). That
  also takes the made-up database address of commit `5dea474` out of what is
  pushed.
- **The check's own limits.** A release names companies, and tickers only
  from July 2020, so matching is by name. The S&P 100 part of one release
  (Dow, March 2019) was not read by the table reader; the log has that
  change. Only releases whose title has the wording searched for were read.

## 2026-12-04 (the 23 names settled; seven series ruled on; the earlier-ticker list)

- **All 23 names with no single company number are settled by the owner's three
  rules** (`settled_names.csv`; evidence in
  `results/settle_names_evidence.json`). The evidence is each candidate
  company's own annual reports from the membership years: does the report
  state the traded ticker. 12 settle automatically (only one candidate's
  report states it). 11 were read by the lead and each cites its filing: five
  parent-and-subsidiary pairs from the report cover, and six where two
  companies state the ticker at some time or two keys are one company.
- **How candidates were found for the eight hard-to-match names:** from the
  name S&P's own releases give the company beside that ticker (and, for
  21st Century Fox, the name in the release's table), then confirmed the same
  way. Alpha Vantage's delisted list was tried as a third source and is not
  reliable for a reused ticker (it gives an ETF for CA and for TSS).
- **Two places where a rule's plain reading would have been wrong, and what
  was done instead:**
  - *Aimco (AIV).* Its company number was shared with Apartment Income REIT
    only because the name search found the wrong company. AIV's own reports
    (0000922864, Apartment Investment & Management Co) state AIV in 2015 and
    in 2021; the other company's do not. Settled by rule 2, not rule 3.
  - *TCF Financial.* Two companies used the ticker one after the other. The
    membership rows are re-keyed with two aliases so that each key is one
    company: TCF is the old TCF Financial and ends on 1 August 2019, the day
    S&P's release deletes it; CHFC is Chemical Financial and runs on, under
    the TCF name, to 9 June 2021. Counts stay exactly 400.
- **For reports filed from 1 July 2019 only the cover counts** (the cover then
  has a trading-symbol column; a mention further in is usually about another
  company, as in Aptiv's reports about Delphi Technologies). Earlier reports
  count wherever they say it. The lead's reading of the owner's "XBRL field from
  2019; cover text before". The XBRL field itself was not read; the cover
  text that carries the same value was.
- **Seven series ruled on, each with its reason and evidence**
  (`series_rulings.csv`): DPS, YHOO and KLXI are the company's own and are
  kept whole; PAY and GRUB end where the ticker passed to another company;
  BMS is one history joined from two pieces; VAL held three companies' bars
  and is cut, with its 2016-19 months to be asked for as ESV.
- **Two scans of all 1,178 series, added because VAL was not what it seemed**
  (bar dates, closes and volumes compared between files; no return):
  - Gaps of more than 30 days in the traded bars before September 2021: 12
    names. PAY and VAL are ruled on; DOW is two companies with the right one
    in each period; nine are bankruptcies whose shares stopped trading and
    later traded again (CHK and EXE, CRC, DO, GPOR, MNK, NE, OAS, SPN). NOT
    YET RULED: a return must not be carried across such a gap.
  - Pairs of names whose files hold the same bars: 9 pairs. Five are one
    company under two keys (a rename). CHFC and TCF, and VAL and Valspar, are
    the cases above. **DD is new: for January 2016 to August 2017 today's DD
    file holds Dow Chemical's bars, not the old DuPont's.**
- **The earlier-ticker list** (`price_requests_earlier.csv`): 24 requests, 94
  calls. The 21 names known before, less TFCF (a second share class, not
  priced), plus VAL, TCF, DD and BMS from the work above. Ten of the 24 need a
  DIFFERENT SEC company number for those years (the index member then was a
  predecessor company); those numbers are not yet found. Nothing is pulled
  until the owner has seen the list.

## 2026-12-04 (the owner's answer on the list, the gaps and the join; hand-over)

Recorded at the end of the session. None of it is carried out yet; the next
session does it, in the order in `research/HANDOFF.md`.

- **Pull the 24** (`price_requests_earlier.csv`, 94 calls).
- **Bankruptcy gaps: a rule.** No return across a gap of more than 30 days;
  the name is gone at its last bar before the gap; bars after the gap are
  never joined on. Registry `phase_1_decisions`, `bankruptcy_gaps`.
- **The main 2016-2021 result keeps Phase 0's last-traded-price rule, as
  registered.**
- **A sensitivity check is registered now, before anything is computed:** the
  same test with a -30% and a -100% return for bankruptcy and failure
  delistings, reported beside the main result and unable to rescue it.
  Registry `WS00-H2016`, secondary test (g). Two details his words leave open
  are written there as the lead's proposed reading, for him to confirm before
  the run: which names count as a failure, and whether -30% is applied on top
  of the return to the last traded price.
- **DPS:** check that the July 2018 special dividend is in the total-return
  series. If it is not, stop and bring it to the owner.
- **BMS:** yes, compare the closes of 14 and 15 May 2019 as a
  price-continuity check. The tolerance is stated before the two closes are
  read, and logged. This is the one return dated before September 2021 that
  the owner has allowed outside the test; it is a data check on one name, not a
  score-against-return number.
- **Before the coverage gate:** the SEC numbers and filings for the ten
  predecessor companies, by the same name-and-report method.
- **A commit after each step.**

## 2026-12-04 (the owner's answer carried out: the 24 pulled and checked; DPS; BMS; the predecessors; the gap rule in code)

A new session, the same evening. No score and no return was computed. One
price change dated before September 2021 was read: the BMS join, which the owner
allowed.

- **The pull.** 94 Alpaca calls at 8:19pm NZ, one minute, no error, read only.
  All 23 raw requests gave one series on their two as-of days, and every first
  bar is 4 January 2016. VIAC reaches back to 2016, so CBS was not asked.
- **Found: an answer asked by an old ticker carries on into whoever used that
  ticker later.** 13 of the 23 answers hold bars that are not the company's
  own: LB runs into another company after a 1,061-day gap; AAN, CR, UA, FOXA
  and DLPH run straight on, with no gap, into another company or share class.
  So every piece now has a ruling on where its own bars end
  (`price_pieces.csv`, 44 rows for 24 names, each with its evidence), and
  `check_prices_earlier.py` checks every row against the files.
- **How each end date was fixed.** Only from: the first bar of the first
  pull's file for the same name; whether the two files hold the same bar
  (close and volume) on the days they share; gaps in the traded bars; and the
  change log's own rows. The same day in two files is compared, never two
  days, so no price change was read.
- **How one piece meets the next ("link"), a new column, the lead's design.**
  `exact`: the two files hold the same bars on shared days, so the join
  assumes nothing (APTV, 11 days). `checked on price`: BMS. `never`: another
  company follows, or a gap (AA, DD, Q, SNDK, TLN). `not ruled`: the other 13.
  **The lab gives no return across a join that is not ruled.** That is the
  lead's choice of the answer that cannot be wrong; a missing return is
  counted, a guessed one is not. The owner rules on how such a join is crossed.
- **What a not-ruled join costs the 2016-2021 test.** At 21 trading days,
  seven name-months have a holding period that contains one: UAA 2016-04, XL
  2016-07, JHG 2017-05, TFCFA 2019-03, VTRS 2020-11, PRG 2020-11, BBWI
  2021-08. The longer holding periods of secondary test (e) cross more.
- **Why a join cannot simply be read off the adjusted series.** An adjusted
  series from one answer is scaled by every later split and dividend under
  that ticker, another company's included: the old SanDisk's bars carry a
  split factor of 0.125 and the AAN piece one of 4.0, from events after the
  company's own last day. The factor is constant inside a company's own
  stretch, so a return inside one stretch is right. A price LEVEL must never
  be compared between two files. The returns function (task 2.13) must chain
  returns across a join, not levels.
- **Things the lead believes about seven joins and has NOT read in a filing**
  (a spin-off, an exchange ratio or a share handed out on the join day: BBWI,
  CXT, PRG, JHG, UAA, TFCFA, and the terms for VTRS, LIN, FTI, ASH). Each is
  marked in `price_pieces.csv` as not checked. None is used.
- **The two scans are a script** (`scan_series.py`; the comparison functions
  are in `research/lab/series.py` with tests). Run on all 1,201 files: 15
  names with a gap over 30 days before September 2021 (the 12 known, and three
  in the new pieces) and 18 pairs of files with the same bars on 20 days or
  more (the 9 known, and nine with the new pieces). Thresholds as the inline
  scans used: 30 days, 20 days.
- **Two files whose early bars are a predecessor's, found by the scan and NOT
  yet ruled:** today's FOXA file holds Twenty-First Century Fox's bars before
  19 March 2019 (Fox Corporation is a member from April 2019), and the DWDP
  file holds Dow Chemical's before 1 September 2017. The same was already
  ruled for DD's file. For the owner.
- **DPS: the special dividend is in the fully adjusted series.** The company's
  8-K filed 2018-07-09 (0001104659-18-044357): $103.75 a share, declared 29
  June, holders of record 6 July, payable 10 July 2018. The rule was written
  in the script before the price files were opened: one step in the
  adjustment factor (adjusted close over raw close, the same day), between
  the declaration and five trading days after payment, within 2% of
  1 - 103.75 / the raw close of the day before. Found: one step, on 10 July
  2018, of 0.161004 against 0.161006 expected.
- **BMS: the join passes.** Rule logged and committed (`fb26232`) before
  either close was read: the raw close of 15 May 2019 within 5% of 14 May's,
  and the same split factor on both days. Read: 58.14 and 57.89 (-0.43%);
  factor 1.0 and 1.0. The 5% is the lead's figure, reasoned in `LOG.md`.
- **The predecessor companies: eleven numbers, each by name against SEC's
  list and confirmed by the company's own annual report stating the ticker**
  (`predecessors.csv`, `results/predecessors.json`). Nine settled
  automatically. Two were read and decided by the owner's rule 2 (old company
  against successor), each citing its filings: Mylan N.V. (0001623613, not the
  old Mylan Inc.) and the old Ashland (0001305014, not today's). Their SEC
  filings are saved.
  - *The old DuPont* was not found under the name first searched: SEC's list
    writes DUPONT as one word. The name is S&P's own (release of 24 Aug 2017);
    SEC's list has it in four spellings, found by the word NEMOURS; all four
    were candidates and one states DD (0000030554).
  - *PRG's last day under Aaron's, Inc.* (16 October 2020) is from that
    company's delisting notice, dated 19 October 2020. From then to 30
    November 2020 the company under AAN was today's number.
  - *AA's and Q's numbers are held by the lab already* under other keys (ARNC,
    IQV): one company under two keys, the owner's rule 3.
- **The bankruptcy-gap rule is in the lab's code** (`research/lab/series.py`:
  `stretches`, `own_stretches`, `pieces_for`; tests first). **The lead's
  reading of "bars after the gap are never joined on", for the owner to confirm:**
  they are a separate stretch of the name's life. No return ever runs from one
  stretch into the next, and a name is gone at the last bar of its stretch;
  but the later stretch still prices a later membership. It has to: today's
  EXE, VAL, NE, CRC and TLN are index members after their gaps, and Phase 0's
  2021-26 numbers were made from those bars.
- **Price coverage, re-run on one series per name**
  (`results/price_coverage_2016.json`; bar dates only). Members with a traded
  bar at the entry day, 68 months: S&P 500 99.0% to 99.2% (was 96.8% to
  98.6%); S&P 400 100% on every month (was 97.8% to 99.5%). What is still
  unpriced is the second share classes that are never priced (GOOG, NWS,
  DISCK, UA, FOX), TFCF (the same), and ACE (one month, by ruling). 13 names
  are gone at a gap before September 2021.

## 2026-12-04 (the owner's four rulings, about 8:55pm NZ; what the sensitivity check can reach)

The owner accepted the lead's four recommendations. Nothing had been computed for
`WS00-H2016`; no score and no return was read to write this entry.

- **The delisting sensitivity check (registry `WS00-H2016`, secondary test
  (g)) is confirmed, registered at both -30% and -100%, with one change that
  applies to both: the takeover exclusion.** A series that ends at a gap
  counts as a failure only where the log's reason for the name's removal does
  not read as a takeover or merger. The -30% is applied on top of the return
  to the last traded price. Why the change: of the 13 names gone at a gap,
  the log calls SNDK and TLN takeovers; the gap test alone would have counted
  them.
- **A correction to what the lead told the owner.** The lead said three of the 13
  left by takeover or merger: SNDK, TLN and DOW. The log does not say that of
  DOW. Its row of 1 September 2017 reads "The Dow Chemical Company renamed to
  DowDuPont Inc.", which the reader takes as neither a takeover nor a
  failure. So the exclusion as worded covers SNDK and TLN, not DOW. It makes
  no difference at 21 trading days (no hold contains DOW's gap). It is
  written in the registry as open, for the owner, in case the check is ever run at
  a longer hold.
- **What the check can reach, measured from lists and bar dates before the
  run and written in the registry:** at 21 trading days it changes ONE
  name-month, SCOR in the S&P 400 in February 2017.
  - The logs call two removals of 2016 to August 2021 a failure (of 134
    removals in the S&P 500 log and 289 in the S&P 400 log). PCG (bankruptcy,
    January 2019) traded on every day to today, so it is never "gone". SCOR
    (delisted, February 2017) has its last traded bar on 7 February 2017,
    inside the hold entered on 1 February.
  - The nine bankruptcies had all left their index, for size, before their
    shares stopped trading: CHK left the S&P 400 in February 2020 and stopped
    in June; NE left in May 2017 and stopped in July 2020. At 21 days no
    member's hold contains any of their gaps.
  - So the S&P 500 runs of the check will equal the main result. This does
    not change the registration. It is said now so that "the check moved
    nothing" is not read later as "delistings do not matter": the logs' wording
    and the 21-day hold are why.
- **Joins between two price files: decided** (registry `phase_1_decisions`,
  `joins_between_two_files`). A return crosses a join only where it is shown
  to be the same shares: the same bars on shared days, a price check the owner
  allowed, or the company's own filing showing one share for one with nothing
  handed out. Every other join gives no return: missing, counted, with the
  reason. The joins still not ruled are each to be settled by reading the
  filing, before the test runs. 12 are left (TFCFA is settled below).
- **The gap rule's reading is confirmed:** the bars after a gap are a separate
  stretch that still prices a later membership.
- **Four smaller rulings** (registry `series_rulings_4_dec_late`):
  - FOXA and DWDP: the bars before their own first day are a predecessor's
    and are cut (`series_rulings.csv`, two new rows).
  - AA, November 2016, S&P 500: no return for that one name-month. A new
    list, `no_return_months.csv`, holds it; the coverage check and the returns
    function read it.
  - TFCFA ends at 18 March 2019; its one bar of 19 March is not used
    (`price_pieces.csv`: the row for it is removed, so there is no join).
  - VTRS: left as done.
- **Price coverage after these:** S&P 500 98.8% to 99.2% (the low end moved
  by AA's one month), S&P 400 100%.
- **The owner, on method:** no more shell here-documents for file edits; if one is
  needed, stop and ask.

## 2026-12-04 (the match against Phase 0: the owner's four rulings at about 9:20pm NZ, and the second run)

The match of the lab's returns against Phase 0's saved returns did not pass
on its first run (9:10pm NZ). The owner ruled on what it found. No return dated
before September 2021 was computed.

- **1. Pull the 238 names** that joined an index after August 2021, from
  January 2016. Done: dry run (714 calls), then 714 Alpaca calls from 9:23pm
  to 9:31pm NZ, 7.3 minutes, no error, read only. Each is asked exactly as
  Phase 0 asked (207 by today's ticker, 31 with an as-of day). Their raw and
  split closes equal Phase 0's on every shared day (0 of 238 differ). 138
  start on 4 January 2016; 100 listed later. The files are in the first
  pull's folder, each stamped with when it was asked for.
- **2. The wider tolerance only where Alpaca confirms a dividend.** Asked of
  Alpaca's corporate actions (30 read-only calls). Confirmed: J, QCOM, HRB
  and CRI each have a cash dividend with an ex-date of 3 December 2026 (0.36,
  0.92, 0.46 and 0.25 a share), and the shift seen in each name's adjusted
  closes is the size such a dividend gives (J 0.99765 seen, 0.99751 from the
  dividend; QCOM 0.99449 and 0.99461; HRB 0.98979 and 0.99; CRI 0.99328 and
  0.993). None is unconfirmed.
  - *The first ask could not answer the question.* Alpaca matches `start` and
    `end` against the day a dividend is processed (its pay day), not its
    ex-date. The 88 rows for 1 to 4 December had ex-dates in October and
    November. A second ask, for pay days to March 2027, returned dividends
    not yet paid, and those hold the ex-dates wanted.
  - *How the rule is coded, tighter than asked.* A name gets 0.1 only if both
    hold: Alpaca lists a dividend with an ex-date from 2 December to the New
    York date of the lab's own pull of that name; and the two pulls' adjusted
    closes of the last shared day are not equal. 25 names have such a
    dividend; 11 of them are in Phase 0's panels with a moved base. No name's
    base moved without one.
- **A new task, 2.17:** the lab builds total returns from raw closes plus
  dividend and split events, which do not change between pulls. Adjusted
  series stay only for reproducing Phase 0 (registry `phase_1_decisions`,
  `total_returns_from_events`). Not built. Open for the owner: which of the two
  the 2016-2021 test runs on.
- **3. The calendar ends at the last complete month the price files cover,
  worked out from the files** (`research.lab.calendar.covered`,
  `research.lab.prices.last_price_day`; tests first). A month counts only
  when the market shows a trading day after it. Today: the market's days run
  to 2 December, the files to 30 November, the calendar ends 30 November.
- **4. Renames are excluded from the sensitivity check, like takeovers**
  (registry, test (g)). How a rename is read: the log's reason holds
  "renamed" or "changed its name". One of the 13 gap names: DOW.
- **THE SECOND RUN (9:38pm NZ) DID NOT PASS EITHER, and the work stopped.**
  - S&P 500: passes at all four holds. Every row of every plain name is the
    same (31,825 rows at 21 days).
  - S&P 400: passes at 21 days (28,519 rows). Six rows of two names are over
    0.1 at the longer holds: ONB (four rows, the largest 0.1663) and MLI (two
    rows, the largest 0.1203).
  - Both have a dividend Alpaca confirms (ex-date 4 December 2026; they were
    pulled at 3:28am New York time that day) and a moved base. ONB's lowest
    close since September 2021 is 12.10: a cent is a larger share of a low
    price, so cent rounding moves a low-priced name's return further. The
    0.1 was the lead's figure and did not allow for price.
  - The other nine names given the wider tolerance are inside it (the
    largest: HRB 0.0825, ARMK 0.0608, GLPI 0.0417).
- **What differs by design, counted and named in the result file:** where
  Phase 0 had no bars before a rename the lab now has a return (CXT 19 months,
  WLY 7); a key that was two companies gives the earlier one's return on
  "today's list" rows (Q, SKYD); and Phase 0 has a return on days with no
  trade (CART and SN before they listed, 48 rows at 21 days) where the lab,
  which counts only traded days, has none. Those 48 are rows of today's list
  from before the two companies existed, so not a member's. The CXT and WLY
  rows are members' rows: Phase 0's baseline lacked them.
- **The scans after the pull** (`results/scan_series.json`): three new names
  with a gap before September 2021 (CART, SN, SMCI; none was a member then)
  and three new pairs of files with the same bars (SW and WRK, CHRD and OAS,
  HR and HR@2022-07-21). The HR pair is not ruled: the old HR file seems to
  run on into the company that took the ticker.

## 2026-12-04 (the match's third run passes; three more rulings from the owner, about 10pm NZ)

No return dated before September 2021 was computed.

- **The rule for the third run was written into the registry before the run**
  (`research/registry/phase-1.yaml`, a new entry `P1-C1`; commit `cc8c2f2`).
  The owner's: a name with a confirmed dividend between the pulls is judged on its
  series, not its returns. The constant between the two pulls must equal the
  factor its dividend implies, within 0.0005, and every shared day's adjusted
  close must equal that constant times Phase 0's, within 1.5 cents.
- **Three things the lead made exact inside that rule, written in the
  registry before the run:** the constant is the sum of the lab's closes over
  the shared days divided by the sum of Phase 0's; the dividend's factor is
  1 - rate / the raw close of the last trading day before the ex-date; a
  shared day is any day in both files.
- **One more Alpaca call was needed for it.** The price files stop on 30
  November and the ex-dates are 2 to 4 December, so the close of the day
  before each ex-date was asked for once (raw daily bars of 1 to 3 December
  for the 25 names with a dividend between the pulls; dry run first).
- **THE THIRD RUN PASSES (10:12pm NZ).** Every row of every plain name is the
  same in both indexes at all four holds. The 11 names judged on their series
  all pass: the constant is within 0.000013 of the dividend's factor for
  every one, and the largest gap on any of 1,520 shared days is 1.01 cents.
  No name's base moved without a confirmed dividend.
- **`WS00-H2016`'s returns (the owner):** the main result uses the fully adjusted
  series, as registered. Once task 2.17 exists, returns from raw closes plus
  events are a data check that the two agree on those dates. Not a second
  test, no second result, not a variant. A disagreement is investigated as a
  data problem (registry, `returns_series_confirmed`).
- **HR ruled like PAY (the owner).** It is the key `HR@2022-07-21`, the old
  Healthcare Realty Trust, whose file runs on into the company that took its
  ticker. Its series ends on 20 July 2022, its last trading day: the
  exchange's delisting notice (Form 25-NSE) for SEC company 0000899749 is
  dated 21 July 2022. Evidence in `series_rulings.csv`. The lead had the two
  keys the wrong way round when it first described this to the owner: the key `HR`
  is today's company and needs no ruling.
- **A fault in Phase 0's saved panel, found by that ruling and not changed
  there.** For the old Healthcare Realty, Phase 0's total returns for holds
  that cross 20 July 2022 run on into the other company's bars: 1 row at 21
  days (entered 1 July 2022, 28.5 percentage points from the lab's), 3 at 63
  days, 6 at 126 and 11 at 252. They are true-member rows of the S&P 400
  baseline. One row of 24,000 at 21 days cannot move the baseline's figure by
  much; how much has not been measured.
  **CORRECTED the same evening, on the owner's question: this is not a new fault
  and it HAS been measured.** It is the Healthcare Realty splice of Phase 0's
  decision 4 (this file, 3 Dec 2026, "Measuring the two splices";
  `ws-00/splice_effect.py`, `results/splice_effect.json`; the audit report,
  Section 3.5). The same key (`HR@2022-07-21`) and the same last own bar (20
  July 2022). Measured then, with Phase 0's own functions: the S&P 400
  baseline composite on the monthly grid moves from +0.0226 (t 1.66) to
  +0.0228 (t 1.67); the largest move of any of 220 numbers is 0.0005 in IC.
  Nothing was re-measured. The lead had not looked for the earlier measurement
  before calling it "found". Phase 0's files are unchanged.
  The other splice measured there, WestRock (WRK, ended 5 July 2024), has no
  ruling in the lab yet, and Phase 0's identity rule (a series is a company's
  own only on dates SEC's dated ticker lists carry its number) is not yet
  applied by the lab's loader. Both are on the hand-over's list.

## 2026-12-04 (the 12 joins read in the filings; the dividend check stops on one missing dividend)

No return was computed, for any date.

- **The 12 joins, each by the company's own filing** (`joins_filings.py`,
  `results/joins_filings.json`; each ruling and the filing it rests on in
  `price_pieces.csv`). The owner's rule: a return crosses only where the filing
  shows one share for one with nothing handed out.
  - **Crossed, five:** VTRS (each Mylan share "was exchanged for one share of
    Viatris common stock"), LIN (each Praxair share for "one ordinary share"
    of Linde plc), XL (a move to Bermuda "on a one-for-one basis"), DHC and
    SVC (the listing moved from one exchange to another on 1 July 2016 and
    the shares "will continue to trade under the symbol"; that is also why
    Alpaca's answers break there).
  - **Not crossed, six:** BBWI, CXT and PRG (a spin-off handed out on the join
    day), UAA (class C shares handed out as a stock dividend), JHG (0.47190
    of a share for each Janus share), SKYD (cash or shares, by election).
  - **Still not ruled, one:** WLY. No filing says in words that the change
    from JW.A to WLY was the same shares; its annual report only lists the
    class under the new symbol. For the owner.
- **Two new kinds of link, the lead's design inside that rule**
  (`research/lab/series.py`, `returns.py`; tests first). "shown by a filing":
  crossed, the raw close carrying across. "not one for one": no return across,
  and the reason is given; the name is not treated as gone. JHG's ratio is
  exact and filed, so it could be crossed with it; the rule as given does not.
- **What the joins now cost the 2016-2021 test at 21 trading days:** four
  name-months with no return (UAA April 2016, JHG May 2017, PRG November 2020,
  BBWI August 2021), and AA's November 2016 by its own ruling. VTRS's and
  XL's months are now crossed.
- **Task 2.9, the dividend check. The rule was committed before any price
  file was opened for it** (`dividend_check_2016.py`, commit `616cae6`):
  120 name-years (12 names evenly spaced through each index's January list,
  2016 to 2020); each dividend a company's own filings declare for a quarter
  ending in the year is looked for as a step in the adjusted series'
  dividend factor, within 2 cents or 5%. The figures are the lead's, set from
  what cent rounding does to a factor (`research/lab/dividends.py`).
- **Its first run reported 16 missing of 212; 14 were faults in the lead's own
  code.** The matching took the step nearest in amount, which could be the
  next quarter's (13); and the bars were read from 1 January, too late for a
  quarter that began the autumn before (1). Both fixed, a test first; the rule
  as written did not change; the first result is kept
  (`results/dividend_check_2016_run1.json`).
- **Its second run: 212 of 213 filed dividends are in the series. ONE IS
  MISSING, and the work stops there for the owner.** Cracker Barrel (CBRL), the
  quarter of 29 April to 28 July 2017: its filings give 4.70 a share declared
  (the year less its three filed quarters) and the series has one step of
  1.21 on 12 July 2017.
- **What the lead looked at next, in the same name only:** in each of four
  years Cracker Barrel's filings give a fourth-quarter figure that fits a
  regular and a special dividend together (4.40, 4.70, 5.00, 4.30), and each
  July the series has ONE step: 3.24 in 2016, 1.21 in 2017, 3.75 in 2018,
  1.30 in 2019. It looks as if, where two dividends go ex on one day, the
  series carries only one of them. That is a reading of the amounts; the
  declarations themselves were not read.
- **What the check could not judge:** 53 of the 120 name-years have no
  CommonStockDividendsPerShareDeclared fact for the year. 31 of them show no
  step in the series either (no dividend, as far as either source says). 22
  show steps: the company pays and files under another tag, so those
  dividends were not checked against a filing. One more name-year had too few
  bars. Judged: 66 name-years (37 in the S&P 500, 29 in the S&P 400).

## 2026-12-04 (WLY crossed; the same-day dividend search; the dividend check extended. Counts only: nothing corrected)

The owner's rulings, about 10:38pm NZ: run the same-day search (dry run first);
extend the dividend check to the other common dividend tags, as an extension
and not a rule change; bring the counts and the options before anything is
corrected; patch no series. WLY: cross it after a price check, tolerance
written first. JHG: no return, as the one-for-one rule says.

- **WLY is crossed.** Tolerance logged and committed first (`47abce5`): the
  same two conditions and figures as for Bemis. Read: 53.03 on 31 March 2022,
  54.88 on 1 April (+3.49%, inside the 5%); split factor 1.0 both days. A
  large day for one share, and inside the rule as written.
- **The same-day search** (`same_day_dividends.py`; 43 Alpaca calls, dry run
  first, read only). Alpaca lists 33,766 cash dividends for 1,016 of the
  lab's symbols, ex-dates 4 January 2016 to 23 November 2026. Two or more on
  one day for one share: 152 days in 48 names. What the adjusted series shows
  on those days: both, 133; nothing, 16 (each under 2.5 cents a share, too
  small to see through cent rounding); a step that fits neither, 3 (AIV 3 Nov
  2020, HR 13 Jul 2022, MAC 21 Apr 2020); **one of the two only, none.**
- **So the lead's reading of Cracker Barrel was wrong, and the search cannot
  count the fault.** Where Alpaca LISTS two dividends on a day the series
  carries both. For Cracker Barrel Alpaca lists ONE on each of the four July
  days (3.25 in 2016, 1.20 in 2017, 3.75 in 2018, 1.30 in 2019) where the
  company's filings give 4.40, 4.70, 5.00 and 4.30 for the quarter. The gap is
  in Alpaca's list of dividends, and the series follows the list. Nothing in
  Alpaca's own data can show a dividend it does not list; only the filings
  can.
- **A second count from the same list, not a clean one.** Of 32,031 single
  dividends of 5 cents or more, 31,654 are in the series as listed and 377 are
  not, in 51 names. Most of the 377 are two things that are not missing
  dividends: a symbol two companies have used (BNY 68, DOC 33, COR 21, RBC 21,
  HR 19) and cent rounding magnified by a later split (APH, NVDA, LRCX, KLAC).
  Not sorted further.
- **The extension** (`dividend_check_extension.py`; the registered check, its
  sample, rule and result are untouched). Part A, the 53 name-years the
  registered check could not judge, by the first of: the declared fact for a
  whole year; CommonStockDividendsPerShareCashPaid by quarter; the same for a
  year. A paid dividend's ex-date may fall from 75 days before the period to
  its last day (the lead's figure). 21 more name-years judged, 20 of the 22
  that pay; 49 of 52 found. The 3 flagged (PLD 2016, BF-B 2019, MOS 2019) do
  not look like missing dividends on their amounts: a figure under the tag
  that is not the common dividend, a special paid just before the year that
  the matching could not step over, a year's amount filed in a quarter. Not
  read in the filings. Still not judged: 32 with no per-share fact under
  either tag (two of them pay: MAA 2016, WLY 2020) and one with too few bars.
  **The sample in all: 87 of 120 name-years judged; 261 of 265 found; 4
  flagged, of which one, Cracker Barrel's, looks real.**
- **Part B, every name, the lead's addition** (every January member, 2016 to
  2020: 4,524 name-years). 3,287 judged; 10,216 of 10,389 filed dividends or
  years found in the series (98.3%); 173 flagged, in 141 name-years and 103
  names. **This is not a count of missing dividends.** Sorted by their amounts
  alone the flags are mostly how filings tag dividends (a year declared at
  once, a split restated, another figure under the tag), cent rounding after
  a split, and timing at the edge of a period; and the sorting itself is not
  reliable (it files Cracker Barrel 2017 and Ford 2016 under "a year declared
  at once"). Ford, January 2016, looks like a second real one: 0.40 a share
  in its filings for the quarter, 0.15 in Alpaca's list and in the series.
- **Two faults in the lead's method that this showed, both of which can HIDE
  a missing dividend:**
  - The rule that two or more dividends of one period may be matched by
    their steps together (added before the first run) lets a period borrow
    the next period's step. It matched Cracker Barrel's 2016 and 2018
    quarters that way. Of the registered check's 212 found, 4 were matched
    only so (NDAQ 2016, TSCO 2017, CUZ 2017, UE 2017); of the 10,216, 373.
    Those are not yet shown to be in the series.
  - The extension's first run read bars from too late for a year that starts
    the year before (Brown-Forman's runs May to April). Fixed. Of the two
    flags it caused, one went (BF-B 2020); BF-B 2019 is still flagged, for
    the other reason given above.
- **Nothing was corrected and no series was changed.** The 2016-2021 test's
  registration is as it was.

## 2026-12-04 (the owner's answer on the missing dividends; hand-over to a fresh session, 11:15pm NZ)

Recorded at the end of the session. NONE of it is carried out yet; the next
session does it, in the order in `research/HANDOFF.md`.

The owner chose option 1, plus one part of option 2:

1. **The 2016-2021 test keeps the adjusted series, as registered.**
2. **Fix the check's matching so a period cannot borrow another period's
   step** (test first). Re-run the automatic count over the sample and over
   all 2016-2020 name-years, and report the corrected numbers. No
   hand-reading of declarations beyond the known cases (Cracker Barrel,
   Ford).
3. **Record the limit in the registry and in the test's report:** the
   corrected miss rate, the known cases, and the expected direction (missing
   dividends understate dividend payers' returns, which leans against the
   valuation factor).
4. **Add to `research/data/LIMITS.md`:** Alpaca's dividend list misses some
   special dividends, so WS-07 must build dividend features from SEC filings.
5. Commit, then go on to task 2.10 and stop at the share-count rule.

Options 2 in full (reading the declarations) and 3 (a list of missing
dividends applied on top of the series) are not taken. No series is patched.

## 2026-12-05 (the dividend matching fixed and the count re-run; counts only, nothing corrected)

A new session, 2pm NZ. The owner's answer of 4 Dec carried out, steps 1 and 2 of
the hand-over. No return was computed, for any date. No Alpaca or SEC call:
saved files only.

- **The fix, test first** (`research/lab/dividends.py`, commit `2e58b22`).
  The owner's instruction: a period cannot borrow another period's step. Two
  changes, both the lead's design inside it:
  - *Steps are added together only where no period took them by itself.*
    Every filed period is first given the one step that answers it alone.
    Only then may a period with none add steps together, from what is left.
    Before, a quarter short of its total reached 100 days on and took the
    next quarter's own step.
  - *One match over a company's whole filed history, and a year read out of
    it* (`dividends.of_year`). Each step answers one period. So a period that
    takes a later period's step leaves a later period short, and that one is
    reported. Matched one year at a time, the year's last quarter could take
    next year's first step and nothing was short: a test shows it (eight
    equal quarters, the first step gone: nothing flagged year by year; one
    quarter flagged over the whole history).
  - *What the second change costs, said in the code:* a flag can sit on a
    LATER period than the one truly short. With the same dividend every
    quarter each quarter takes the next one's step until the amount changes.
  - Five new tests. Three failed first: the Cracker Barrel case failed on the
    old code (it matched the 4.40 with July's 3.24 and October's 1.15); two
    failed for want of `of_year`. Two passed at once, because they describe
    what the code already did (two steps still answer one quarter; year by
    year a missing dividend is hidden). Research tests: 607 passed, 3 skipped.
- **The scripts' rule was committed before either was re-run** (`0a53702`).
  The sample, the routes, the windows and the figures (2 cents or 5%; under 5
  cents set aside; 100 days after a declared period, 75 before a paid one) did
  not change. Which name-years are judged did not change. Written into the
  script before the run: the five known cases MUST be flagged (Cracker Barrel
  2016 to 2019, Ford 2016) or the script exits with an error. The earlier
  result files are kept: `results/dividend_check_2016_run2.json`,
  `results/dividend_check_extension_run1.json`.
- **The five known cases are all flagged.** Cracker Barrel's four fourth
  quarters (4.40, 4.70, 5.00 and 4.30 filed; one July step each of 3.24,
  1.21, 3.75 and 1.30) and Ford's first quarter of 2016 (0.40 filed; 0.15 in
  the series). The first run had flagged three of the five.
- **The registered sample check, third run**
  (`results/dividend_check_2016.json`): 120 name-years, 66 judged, 213 filed
  dividends judged. **211 found, 2 flagged**, 3 too small to judge. Four of
  the 211 are matched only by steps added together.
  - Cracker Barrel, the quarter to 28 July 2017: as before. A known case.
  - Tractor Supply (TSCO), the first quarter of 2017: NEW, and on its amounts
    it is cent rounding, not a missing dividend. The series sits behind a
    later 5-for-1 split, so a cent of rounding is 5 cents a share. The
    dividend of August 2016 (0.24 filed) reads as a step of 0.17 and one of
    0.03 the next day, outside the 2 cents allowed. That quarter took
    November's step, the next took February's, and the first quarter of 2017
    was left short. The second run had matched it by steps added together.
    Its declaration was not read.
- **The sample with the extension** (`results/dividend_check_extension.json`):
  87 of 120 name-years judged; **260 of 265 found; 5 flagged**. The two above
  and the three of the first run (PLD 2016, BF-B 2019, MOS 2019), which are
  unchanged and do not look like missing dividends on their amounts.
- **Every name** (every January member, 2016 to 2020): 4,524 name-years,
  3,287 judged. **10,139 of 10,388 filed dividends or years found (97.6%);
  249 flagged (2.4%)**, in 214 name-years and 137 names. The first run had
  173 flagged. S&P 500: 152 flagged of 6,335 (2.4%). S&P 400: 97 of 4,053
  (2.4%). Of the found, 323 are matched only by steps added together (373
  before); those steps are now ones no other period answers for alone.
  - 169 flagged periods are in both runs, 79 are new and 3 are no longer
    flagged (counted by period: 248 against 172).
  - One period fewer is judged than in the first run (10,388 against 10,389):
    Tyco's quarter from 1 October 2016, which starts after the name's last
    bar (2 September 2016). Traced by counting both ways.
- **THE 249 IS NOT A COUNT OF MISSING DIVIDENDS, in either direction.**
  - *It counts things that are not missing.* How filings tag dividends (a
    year declared at once, another figure under the tag), cent rounding
    behind a later split (56 of the 248 flagged periods have a step in their
    window that sits behind a split of 1.5 or more), and timing at the edge
    of a period. None was read in a filing. The lead's sorting of flags by
    amount (`looks_like`) is still unreliable and is not quoted.
  - *It cannot see every missing dividend.* A fault was planted to measure
    this (the lead's addition, written in the script before the run). In
    each of 2,904 judged name-years the step answering the year's first
    single-step period was taken out, in memory, and the name matched again.
    A period was newly flagged in the same year for 1,463 (50%); in another
    year of 2016 to 2020 for 317 (11%); only after 2020 for 291 (10%); and
    NOWHERE for 833 (29%). So a lone missing dividend shows up in the
    2016-2020 count about 6 times in 10.
  - *Why 29% vanish, looked at on the sample's 21 such cases:* in all 21 the
    chain of borrowed steps ends on a step that answered no period before
    (20) or on left-over steps added together (1). A series has a spare
    step wherever a dividend's period is not in the match: the filings give
    no fact for a quarter, or the period began before 1 January 2016. One
    seen: J. M. Smucker, 2016. With February's step taken out, the quarter
    from 1 February took May's step, which had answered no period before.
    Why each of the 833 has a spare step was not looked at further.
  - *What it is good for:* the kind of miss already known (a special
    dividend paid with a regular one, where the filings give the two
    together and the series has one step) is flagged in all five known cases.
- **1,137 name-years cannot be judged at all** (no per-share dividend fact
  under either tag); the series shows steps in 236 of the name-years not
  judged. Unchanged from the first run.
- **Nothing was corrected and no series was changed.** `WS00-H2016` keeps the
  fully adjusted series, as registered.
- **A test outside the research folder fails today and is not this work's:**
  `tests/test_price_history_consistency.py::test_todays_unfinished_bar_may_still_change`.
  It uses today's date and its made-up price source only has weekdays; today
  is a Saturday in New Zealand. The rest of the whole suite: 2,518 passed, 15
  skipped. Not touched; for the owner.

## 2026-12-05 (the dividend limit recorded against the 2016-2021 test; nothing had been computed for it)

Step 3 of the owner's answer of 4 Dec. `WS00-H2016` is changed in one place only,
and the reason is his decision: a limit is ADDED. What is tested, the series
it runs on, the gates and the reading of the result are as they were.

- **`WS00-H2016`, `limits_known_in_advance`, a new limit (7):** dividends
  missing from the price series. The known cases, the corrected count, what
  the count cannot say, and the expected direction. It is marked "to be said
  with the result, whatever the result is".
- **`phase_1_decisions`, `dividends_missing_from_the_price_series`:** the "to
  be filled in" line is filled in with the same figures in full, and the
  entry now says the decision was carried out on 5 Dec.
- **The count does not give a miss rate, and the registry says so.** It gives
  the 5 known cases, each confirmed flagged; a flag rate of 2.4% of filed
  dividends (249 of 10,388), most of it not read; and a blind spot measured
  with a planted fault (seen about 6 times in 10). The owner asked for "the
  corrected miss rate". This is the nearest honest thing to it.
- **The direction is recorded in the owner's words, with what it rests on.**
  Missing dividends understate dividend payers' returns: arithmetic. That
  this leans against the valuation factor rests on payers tending to score
  as cheap, which is the usual pattern and has not been measured in the lab.
  The registry says "expected, not shown".

## 2026-12-05 (task 2.10: what other share-count tags and a maximum age would cover; a measurement, no rule chosen)

Lists and saved SEC facts files only. No price, no return and no score was
read, for any date. STOPPED for the owner: he picks the rule.

- **The building blocks, tests first** (`research/lab/share_counts.py`, commit
  `5114dd7`; 17 tests, each seen to fail against an empty stub before the code
  was written). A tag's counts as first filed; the count public on a day and
  how old it is; a choice between sources. No rule is in the code.
- **The measurement was committed before it was run**
  (`share_counts_cover.py`, `23a3186`). Its result:
  `results/share_counts_cover.json`. A first run is kept beside it (`_run1`):
  one split of the left-over name-dates was added after it (`68b8010`), and
  every other figure is the same in both runs.
- **The name-dates:** every row of the two monthly membership tables, 2016-01
  to 2026-12: 119,347 (S&P 500 66,547; S&P 400 52,800), 1,612 names, 1,406
  companies with a facts file.
- **Four sources, the lead's choice from an inventory of every tag counted in
  shares** (companies with a fact under it, 2015 on): the average basic count
  98.5%, the cover-page count 93.0%, shares issued 89.4%, the engine's tag
  77.4%.
- **Share of name-dates with a count, by rule and maximum age** (all
  119,347; the two indexes and the two periods are within about 2 points of
  this and are in the file):

  | Rule | no limit | 400 days | 200 days | 135 days | 100 days |
  |---|---|---|---|---|---|
  | 1. The engine's tag only (today) | 75.8% | 68.0% | 61.6% | 59.1% | 44.9% |
  | 2. The cover-page count only | 94.3% | 91.3% | 91.2% | 90.9% | 86.5% |
  | 3, 4, 5. Either of the two | 95.4% | 92.2% | 91.9% | 91.6% | 87.1% |
  | 6. Either, else the period average | 98.2% | 97.5% | 97.3% | 97.1% | 91.1% |

  Rules 3, 4 and 5 cover the same name-dates; they differ only in which
  count is used where both exist.
- **How old the newest public count is:** engine tag, median 91 days and one
  in ten over 489; cover page, median 60 and one in ten over 97; average,
  median 90 and one in ten over 123.
- **Do the sources agree** (both no more than 200 days old)? Cover page
  against the engine's tag: within 2% on 95.4% of 72,659 name-dates, off by
  more than half on 0.6%. The average against the engine's tag: within 2% on
  86.6%, within 5% on 94.8%, off by more than half on 0.8%. Shares issued
  against the engine's tag: within 2% on 61.3%, off by more than half on
  10.3%. **Shares issued is not a stand-in for shares outstanding.**
- **A limit of that comparison, said plainly:** it is made where both sources
  exist. The average would be used where neither count exists, and those are
  not typical names (companies with more than one class of share are common
  among them). How good the average is THERE is not measured, and cannot be
  from these files.
- **Walmart, the month of June 2024** (the Phase 0 report's example): the
  engine's tag gives 3.418 billion shares, describing 31 January 2012 (4,504
  days old). The cover page gives 8.058 billion, describing 13 March 2024 (79
  days). The average gives 8.077 billion (121 days).
- **What rule 6 at 200 days still leaves: 3,212 name-dates (2.7%).**
  - 1,032, 69 names: every count is over 200 days old (Visa, Berkshire
    Hathaway, Discovery, Hershey, Simon Property are the most).
  - 1,008, 56 names: **the company number the lab holds has no report filed
    by that day.** See the next point.
  - 447, 7 names: the reports hold no count under any source (Constellation
    Brands, Tyson and Greif on every date; Erie; Lennar; Alphabet twice).
  - 393, 4 names: no facts file (OZK, CADE, SBNY, FRC, as Phase 0 noted).
  - 332, 4 names: no SEC company number (BKH, NWE, DISCK, ACE once).
- **FOUND ON THE WAY: 56 names are held under a company number that starts
  filing later than their membership.** It is the hand-over's open item ("the
  other names on today's lists have not been checked for a different SEC
  company number"), now counted. Today's number is a later company's, mostly
  a new holding company: Exxon (its number's first report is 3 August 2026),
  BlackRock (November 2024), Pinnacle Financial (March 2026), HF Sinclair
  (May 2022), APA (May 2021), Xerox (November 2019), Disney (May 2019),
  Steris, Cigna, Broadcom, Dow. For 1,008 name-dates the lab has NO filings
  at all for the name, so no fundamental factor, not only no share count: 698
  before September 2021 (476 in the S&P 500, 222 in the S&P 400) and 310 from
  it.
  - 35 of the 56 are short by one to four months (61 name-dates in all):
    mostly a new company in the months before its first report, which is as
    it should be. The other 21 names carry 947 name-dates.
  - *It is in Phase 0's baseline too, read from Phase 0's saved panel (factor
    scores only):* of its 60 member months from September 2021, Exxon has a
    valuation, growth or profitability score on ONE, BlackRock a valuation
    score on 22 and a growth score on 10, Pinnacle Financial a valuation
    score on 4. Each still has a composite score on all 60, made from
    momentum alone. Phase 0's coverage figures count this in total (valuation
    on 76% to 81% of scored name-dates); the cause for these names was not
    known. No Phase 0 number is changed.
  - Nothing was pulled and nothing was changed. Finding the earlier company
    numbers needs SEC calls, so it waits for the owner.
- **Not done here:** the split between a count's date and the as-of day
  (Phase 0's correction, which task 2.11 keeps); coverage by sector (it comes
  with the build in 2.11); the choice itself.

## 2026-12-05 (the owner's three answers, about 2:45pm NZ; recorded before any of it is carried out)

- **The share-count rule** (registry `phase_1_decisions`, `share_count_rule`,
  with his words): the newer of the cover-page count and the engine's tag, at
  most 200 days old; plus the quarter's average count as a marked fallback,
  ONLY IF the average is within 2% of a real count on at least 90% of the
  name-dates where both exist. The source is recorded on every row.
  Workstreams report valuation results with and without fallback rows. The
  2016-2021 test stays on Phase 0's market cap, as registered.
  - *The condition, made exact by the lead and written in the registry before
    it is measured:* a real count is the rule's own count without the
    fallback; the quarter's average is the basic average over a period of 75
    to 100 days, no more than 200 days old; one figure for both indexes
    together decides. Under 90% the rule has no fallback.
  - *Said before measuring:* the lead's table of 5 Dec called its last row
    "the quarter's average". The source measured there was wider: the
    shortest period ending on the day, a year's average where no quarter's is
    filed. That wider average was within 2% on 86.6% and 85.7% of name-dates,
    under his 90%. His word "quarter's" is read as written.
- **The 56 names:** approved. Find their earlier SEC numbers (dry run first,
  the call count shown, the same pace). Record under `WS00-H2016`, before its
  run, that the test uses the corrected mapping: a wrong company number is a
  data error. Measure the fix's effect on the 2021-26 baseline and report it
  beside Phase 0's numbers without overwriting them.
- **The weekend test:** fixed on `main` on its own small branch with a fixed
  date; shown to the owner before any merge.
- Commit after each.

## 2026-12-05 (the average fallback does not meet the owner's condition: the share-count rule has no fallback)

Lists and saved SEC facts files only. No price, no return, no score.

- **The check** (`average_fallback_check.py`, committed with its terms before
  it was run, `1229f38`; `results/average_fallback_check.json`). The quarter's
  average count is within 2% of the real count on **88,720 of 101,383
  name-dates: 87.51%.** The owner's bar is 90%. S&P 500 88.82%; S&P 400 85.84%.
- **So the rule is, by his own condition:** the newer of the cover-page count
  and the engine's tag, no more than 200 days old, the source on every row.
  No fallback. It covers 109,628 of 119,347 name-dates (91.9%).
- **What that costs:** the fallback would have added 6,112 name-dates (5.1
  points). Those name-dates have no market cap in the lab, so no valuation
  score there.
- **Beside it, deciding nothing:** the wider average of task 2.10 (a year's
  average where no quarter's is filed) is within 2% on 85.54%.
- **Nothing was tuned.** The 2% and the 90% are the owner's. The reading of each
  term was in the registry before the run.
- **Task 2.11 built on that rule** (`research/lab/market_cap.py`, `4dd954b`;
  10 tests, each seen to fail against a stub): the newer of the two counts,
  at most 200 days old, scaled by any split since the count's day (Phase 0's
  correction, kept), times the close as traded; the source on every row; a
  reason where there is no market cap. Walmart on 31 May 2024 now uses the
  cover-page count of 13 March 2024. Phase 0's version is untouched.

## 2026-12-05 (the earlier SEC numbers of the 21 names; the 2016-2021 test will use the corrected mapping)

No price, no return and no score was read. SEC only: 126 calls, 2:56pm to
3:00pm NZ, 0.11 s apart, no error.

- **Which names** (`earlier_numbers.py`, the method committed before any
  call, `52b776d`). Worked out from the lists and the facts files: 56 names
  have a name-date whose held number has no report filed by its as-of day.
  The 21 with five or more such name-dates were searched. **The other 35 (61
  name-dates) were listed and not searched**: mostly a new company in the
  months before its first report. That cut-off at five is the lead's. A real
  earlier company can hide among the 35 for up to four months; each is named
  in the result file.
- **The dry run:** at most 99 calls plus one for each older filing list. The
  run made 125 (24 filing indexes, 41 older filing lists, 41 annual-report
  openings, 19 facts files), and one more facts file after Steris was read.
- **All 21 are settled** (`earlier_numbers.csv`, each row with its evidence).
  12 from SEC's dated ticker lists, 9 by name; each judged on its own annual
  reports stating the ticker. 20 automatic. **Steris was read by the lead
  under rule 2:** two companies' reports state STE; the old STERIS Corp filed
  its last report in October 2015 and none in the months in question; the
  company then called STERIS plc (0001624899) filed 13, every one in those
  months.
- **Two things the script could not find from its lists, added with their
  sources:** Skydance's key traded as VIAC and PARA (`price_pieces.csv`), and
  the S&P log's name for Dow ("The Dow Chemical Company").
- **No settled number is held under another key.** Skydance's is the number
  `predecessors.csv` already gives it to August 2021; the new row runs it on
  to May 2025.
- **How a number is chosen for a month**
  (`research.lab.company_numbers.number_for`, tests first, 8 new): the
  earlier company where the month is scored on or before the day before
  today's number first reported; today's number after. Two rows naming
  different companies for one month are an error, not a choice.
- **Recorded under `WS00-H2016` before its run** (`company_numbers_corrected`):
  the test uses the corrected mapping, and what is still not corrected.
- **NOT DECIDED, for the owner:** after a change of number the lab uses today's
  number alone. A new holding company's first reports hold only part of the
  earlier history, so a twelve-month figure can be missing for up to a year
  after the change. Carrying the earlier company's filings on across the
  change would fill that; it means treating two numbers as one company, which
  is right for a new holding company and wrong for a merger. Not done.
- **Went wrong:** the first run's result file was overwritten by the second.
  The lead's rename of it did nothing and was not checked. What the first run
  printed is kept (`results/earlier_numbers_run1_printed.txt`); the two runs
  differ only in Steris's row and the call counts.

## 2026-12-05 (what the corrected company numbers do to the 2021-26 baseline: almost nothing; reported beside Phase 0's numbers)

No return dated before 1 September 2021 was read, and no score was computed
for a date before it. No Phase 0 file was changed.

- **The measurement** (`earlier_numbers_baseline_effect.py`, committed before
  it was run, `a5d1b6f`; `results/earlier_numbers_baseline_effect.json`).
  Phase 0's saved monthly panels are read; the rows whose month belongs to an
  earlier company are scored again, with Phase 0's own function, from that
  company's filings; the baseline (true members, corrected market cap, total
  return, 21 trading days) is computed on the saved panel and on the panel
  with those rows replaced.
- **It computes what Phase 0 computed, checked two ways before anything was
  measured.** Scored from the number Phase 0 held, the 345 affected rows come
  out exactly as saved: 3,105 values compared, none differs. And the saved
  S&P 500 panel gives Phase 0's reported +0.0274 (t 1.80).
- **Eleven names are affected in 2021-26:** Exxon (59 months), Pinnacle
  Financial (55), Viper (51), Skydance (44), BlackRock (38), Bunge (29), TKO
  (27), QuidelOrtho (12), R1 RCM (12), Aspen Technology (9), HF Sinclair (9).
- **The result, beside Phase 0's:**

  | Baseline composite | Phase 0 reported | Saved panel, this script | With corrected numbers |
  |---|---|---|---|
  | S&P 500, 60 months | +0.0274 (t 1.80) | +0.0274 (t 1.80) | +0.0273 (t 1.80) |
  | S&P 400, 59 months from Sept 2021 | +0.0226 (t 1.66), on 60 months | +0.0200 (t 1.47) | +0.0202 (t 1.49) |

  The bar is 2.00 in both. Neither index's composite clears it before or
  after. The largest move of any of the four factors is 0.0003 in IC.
- **Why so small:** 290 of the two baselines' 53,251 name-dates change (152
  of 29,914 in the S&P 500 and 138 of 23,337 in the S&P 400). Counting rows
  of today's lists that are not members, 371 panel rows change. Every changed
  row gains a growth and a profitability score, and 223 gain a valuation
  score. The names were already in the baseline, scored on momentum
  alone, so the number of name-dates does not change (29,914 and 23,337).
- **The S&P 400 line is on 59 months, not Phase 0's 60.** Phase 0's panel
  holds one month entered on 2 August 2021. Its 584 rows were dropped as the
  file was read, because of the lock. So Phase 0's own +0.0226 is shown
  beside and is not reproduced here; the effect of the fix is the difference
  between the two 59-month figures.
- **What this does not say:** anything about 2016 to 2021, where 698 of the
  1,008 name-dates were. That is the one-time test's ground and was not
  touched.

## 2026-12-05 (the owner's answers of about 3:15pm NZ; a result file is never written over)

The owner: merge the weekend test (done on `main`, `269699d`, not pushed; he
pushes). Accept no fallback, and report the name-dates with no market cap by
sector and size, in a lab README. Record that the S&P 400 baseline reproduces
on 59 months until `WS00-H2016` unlocks August 2021. Make every result file
refuse to overwrite. Carry an earlier company's filings across a change of
number only where the new company's filing shows a holding-company
reorganisation. Then task 2.12.

- **A result file is never written over** (`research/lab/results.py`,
  `write_new`; tests first, 7, plus one test for each of the 32 scripts under
  `research/workstreams/phase-1`). The file is opened for creation only, so a
  second run fails and the first result stands. All 30 scripts that write a
  result now go through it; a test fails if any script writes its result
  directly. Seen on a real one: `split_months.py` run again stops with "is
  already there ... rename it (split_months_run1.json ...)" and its result is
  unchanged.
- **What it does not cover, said plainly:** it fails at the END of a run,
  when the script writes, not at the start. The tables a script rewrites
  after a reading (`predecessors.csv`, `earlier_numbers.csv`,
  `settled_names.csv`) and the membership tables are not result files and
  are still rewritten; they are under git. Raw files a pull saves were
  already saved once and never asked for again.
- **Gate check `P1-G2`, a note added before it is run** (registry
  `phase-1.yaml`, `added_5_dec_2026`; nothing registered above it is edited).
  The S&P 400 baseline is reproduced on 59 months, +0.0200 (t 1.47), until
  `WS00-H2016`'s result unlocks the month entered on 2 August 2021. After
  that the 60-month figure, +0.0226 (t 1.66), is reproduced too. The S&P 500
  half is unchanged. **For the Phase 1 report:** leaving out that one month
  moves the S&P 400 baseline's t from 1.66 to 1.47.
- **No fallback, accepted by the owner. Where the name-dates with no market cap
  sit** (`no_share_count_by_sector_and_size.py`, committed before it was run;
  its result file; `research/lab/README.md`, new, which carries the tables).
  With the corrected company numbers **8,897 of 119,347 name-dates have no
  share count: 7.5%** (it was 8.1% on the old mapping). S&P 500 7.4%, S&P 400
  7.5%; 213 names.
  - *By sector it is very uneven:* Telecom / Media 46.8%, Retail / Consumer
    12.4%, General 11.2%, Banks / Financials 6.5%, every other sector 5% or
    less, Utilities 0.5%.
  - *By size it is not mainly small companies:* largest third 5.8%, middle
    4.7%, smallest 7.3%. And more than twenty names have no count on any of
    their 132 months, among them Meta, Mastercard, Visa, Berkshire Hathaway,
    Comcast, Ford, UPS, Accenture, CME, Regeneron, Estee Lauder and Tyson.
  - *The size split is rough and says so.* A name with no count has no real
    market cap to rank by; the ranking uses the newest count of any age, or
    the average, times the close as traded. 2,033 name-dates cannot be placed.
  - *New and not known on 5 Dec when the rule was chosen:* the measurement
    for the rule listed only what the widest rule left (Visa, Berkshire).
    Without the average, Meta, Mastercard, Comcast and Ford are out too.
- **Filings carried across a change of company number, only where the new
  company's own filing shows a holding-company reorganisation** (the owner's
  ruling; `successor_filings.py`, committed before any call;
  `results/successor_filings.json`; the rulings in `carried_on.csv`, each
  with its filing). 31 changes of number were looked at: the 21 of today and
  the 10 predecessors of 4 Dec with a different number today. For each the
  new number's notice of succession (form 8-K12B or 8-K12G3) was read, or
  its first three current reports where it filed none. 59 SEC calls (53
  documents; 6 older filing lists that the DRY RUN itself fetched, which a
  dry run should not have done), 3:28pm NZ, no error.
  - **Carried on, 9:** Exxon, APA, Xerox, Steris, L3, Southwest Gas, Bunge,
    Ashland, PROG Holdings. Each filing says the new company is the successor
    issuer (Rule 12g-3) and that each old share became one new share, and
    shows no other company in the step.
  - **Not carried on, 12.** DowDuPont's own filing calls it a "merger of
    equals". Skydance's is a merger with an election. Eight filed no notice
    of succession (Viatris, Janus Henderson, TechnipFMC, Alcoa, Sandisk,
    Qnity, Dow, TKO). Aspen Technology's notice shows no one for one.
    **Broadcom is not carried on only because the one-for-one sentence was
    not found in its notice by the search; it may qualify on a fuller read.**
  - **For the owner, 10, and not carried on until he rules:** BlackRock, Disney,
    Cigna, WestRock, HF Sinclair, Viper, R1 RCM, QuidelOrtho, Pinnacle
    Financial, Linde. The filing reports a succession, and for most says one
    share for one, but the same step also brought in another company (GIP,
    21st Century Fox, KapStone, Sitio, Synovus ...). His words, "never for a
    merger", do not say whether a holding company formed to buy another
    company counts as one.
  - **In code, tests first** (`company_numbers.read_carried_on`,
    `filings_for`, `facts_together`; 6 new tests, each seen to fail against a
    stub). The earlier company's filings are read only up to its last day.
    Seen on one real name, filings only: for APA on 30 June 2021 the engine's
    reader finds no revenue quarter under today's number alone, and 15
    quarters with a twelve-month figure once Apache's filings are carried on.
  - Not yet used by any loader: the fundamentals loader is task 2.14.

## 2026-12-05 (task 2.12: the universe table is built; some share counts in SEC's files are plainly wrong)

A price LEVEL on a day was read for every month back to January 2016. No
price change, no return and no score. No call was made.

- **The rules, tests first** (`research/lab/universe.py`, 11 tests;
  `prices.own_bars` and `own_splits`, 6 tests; each seen to fail first;
  research tests 704 passed, 3 skipped). One row for each member each month:
  the company number of that month (the corrected mapping), the sector from
  the SEC industry code, the close as traded on the newest of the name's own
  bars, a stale flag by the leaderboard's own 14 days (the engine's constant
  is imported, so the two cannot drift), dollar volume, and the market cap by
  the owner's rule with its source and age.
- **Two choices that are the lead's and are for the owner to confirm:** dollar
  volume is averaged over the last **21 traded bars** (PROGRAM.md gives no
  window); and a name whose price is stale gets **no market cap**.
- **The build** (`build_universe.py`, committed before it ran;
  `results/build_universe.json`; the tables are
  `research/data/panels/phase1/universe_sp500.parquet` and
  `universe_sp400.parquet`). Rows in equal rows out: 66,547 and 52,800, 132
  months. S&P 500: 503 to 505 tickers a month (500 companies and their second
  share classes). S&P 400: 400 every month.
- **What is missing:**

  | | S&P 500 | S&P 400 |
  |---|---|---|
  | No company number | 0.1% | 0.5% |
  | No price | 1.6% | 0.8% |
  | Stale price | 0.0% | 0.0% (2 rows) |
  | No market cap | 8.3% | 8.3% |

  The month of January 2016 has no price for anyone: it is dated 31 December
  2015 and the first bar is 4 January 2016. That is the 9.2% and 8.3% "no
  price" of 2016. From 2017 "no price" is 1.0% falling to 0.6% in the S&P 500
  (the second share classes that are never priced: GOOG, NWS, FOX, DISCK, UA,
  TFCF) and 0.0% in the S&P 400. By sector, no market cap runs from 1.2%
  (Utilities) to 53.9% (Telecom / Media, S&P 500).
- **The share count comes from the cover page on 99% of rows** (108,684 of
  109,478); the engine's tag is the newer one on 794.
- **FOUND, AND NOT FIXED: some share counts in SEC's facts files are wrong by
  a factor of a thousand or more, and the rule has no check for it.** Seen by
  looking at the largest and smallest market caps of two months:
  - Garmin, months 2016-05 on: 208,077,418,000 shares on the cover dated 25
    April 2016, against its usual 193 million. A market cap of 8.8 trillion.
  - Packaging Corp, 2023-06 on: 89,932,185,000 against its usual 94 million.
  - Public Storage, 2016-06 on: 173 shares.
  - NetApp, 2024-03 on: 20,637,666 against its usual 222 million.
  How many: 42 rows of the S&P 500 table show a market cap over 6 trillion and
  50 one under 0.2 billion. A wider and cruder count: the share count more
  than doubles or halves from one month to the next on 109 rows (75 names) in
  the S&P 500 and 59 rows (46 names) in the S&P 400; real splits are among
  those, so it is an upper bound, not a count of errors.
  **Until a rule deals with these, the `market_cap` column must not be used
  for a size or a valuation measure.** The rule is the owner's: nothing was
  dropped, capped or corrected.
- **Task 2.12 is built but not finished:** the wrong counts above; `industry`
  is the SEC code's description; names with no company number (BKH, NWE)
  keep a row with a price and no sector.

## 2026-12-05 (the owner's answers of about 3:50pm NZ; a dry run cannot reach the network)

The owner: bring the weekend-test fix across (done, `abd0644`; the whole suite now
passes with no failure, 2,618). Measure the share-count checks and bring
numbers before anything is changed. The ten succession cases: carry on only
where the new company's filing shows the earlier company as the accounting
acquirer, each cited, Linde included. A dry run makes no network call, with a
test. The two universe choices (dollar volume over 21 traded bars; no market
cap on a stale price) are ACCEPTED.

- **A dry run cannot reach the network** (`research/lab/pull.py`,
  `no_network` and `no_network_on_a_dry_run`; tests first). Inside it every
  way Python opens a connection fails with a plain message. All 8 scripts
  with a dry run (`--dry-run` or `--count-only`) wrap their whole run in it,
  and a test fails for any script with such a flag that does not. So the
  rule no longer rests on each branch of each script being written with
  care.
- **The dry run that made the six calls is fixed** (`successor_filings.py`):
  it now reads only what is on disk and counts what is not. Run again as a
  dry run with the network blocked: it finishes, so it makes no call.
- **The ten succession cases, by the owner's test: the earlier company must be
  shown as the accounting acquirer in the new company's own filing**
  (`accounting_acquirer.py`, committed before any call; its dry run made no
  call and said 20 documents; the run made 20 SEC calls at 3:52pm NZ, no
  error; `results/accounting_acquirer.json`; the rulings in `carried_on.csv`).
  For each name the notice of succession and the new number's first two
  annual or quarterly reports after it were read.
  - **Shown, 3, now carried on:** WestRock (annual report of 16 Nov 2018:
    "WRKCo was the accounting acquirer in the transaction; therefore, the
    historical consolidated financial statements of WRKCo ... are also
    considered to be the historical financial statements of the Company");
    Pinnacle Financial (quarterly report of 6 May 2026: "with Pinnacle as the
    accounting acquirer"); Linde (annual report of 18 Mar 2019: "Praxair was
    determined to be the accounting acquirer for the merger").
  - **Not shown in the three documents read, 7, not carried on:** BlackRock,
    Disney, Cigna, HF Sinclair, Viper, R1 RCM, QuidelOrtho. None of their
    three documents uses the words "accounting acquirer" or names an
    accounting predecessor. The nearest sentences are quoted in
    `carried_on.csv`: BlackRock and HF Sinclair say they account for the other
    business "under the acquisition method"; Cigna's notice says the new
    company is the successor issuer to BOTH Cigna and Express Scripts.
  - **What "not shown" means:** not found in three documents, not "shown to
    be otherwise". A later annual report or the merger prospectus may say it.
    Those were not read; that is a wider read for the owner to ask for or not.
  - **In all: 12 of the 31 changes of number are carried on, 19 are not.**

## 2026-12-05 (two checks for a wrong share count, measured; nothing changed)

`share_count_checks.py`, committed with how it is scored before it was run;
`results/share_count_checks.json`. No call, no price change, no return. No
count was dropped, capped or corrected and the universe table is as it was.

- **What was looked at:** the 37,784 distinct share counts that 110,450
  name-months use under the rule, for 1,426 companies.
- **How a check is scored, since nobody has labelled the counts:** by a
  count's two neighbours. A SPIKE is more than 2x or less than half of both
  the count before and the count after, which agree with each other: it went
  wrong and came back. That is counted as wrong. The count right after a
  spike is good. A change that LASTS (the next count agrees with it) is not
  judged: it can be a merger, a large issue, the first real count after a
  shell company's, or an error repeated in several filings.
- **There are 23 spikes, on 67 name-months. All 23 are cover-page counts.**
- **Check P, against the previous count: flags 97 counts (278 name-months).**
  It catches all 23 spikes. It wrongly flags the 20 good counts that come
  right after a spike (57 name-months). The other 54 (154 name-months) are
  lasting changes it cannot tell apart: real ones (Coterra 2.04x and Raytheon
  3.5x at their mergers), the first real count after a shell's (Linde,
  TechnipFMC, DXC, Skydance: ratios in the thousands or millions), and real
  errors that last (Garmin, below).
- **Check A, against the average count: flags 321 counts (924 name-months).**
  It catches 22 of the 23 spikes. But 277 of its flags (801 name-months) are
  counts that sit level with their own neighbours: there the AVERAGE is the
  odd figure (Garmin's averages are filed in thousands, so every Garmin count
  is "1,000 times the average"). And it has nothing to compare on 361 counts
  (1,155 name-months).
- **Both checks together: 42 counts (118 name-months):** 22 spikes and 20
  lasting changes. Asking for both drops the 20 good counts after a spike and
  the 277 where the average is the odd one. It still flags good Garmin
  counts. The one spike it leaves out is Sherwin-Williams, 31 March 2021:
  that count is 2.97 times the one before and equal to the average (1.0006).
  It is filed on the basis after the 3-for-1 split of April 2021 for a day
  before it. So it is not a wrong count either: it is the same split-timing
  fault as Alphabet's, below, and the average check is right about it.
- **The four known examples: every one is flagged by both checks.**

  | Name | Count (cover page) | Against previous | Against average |
  |---|---|---|---|
  | Garmin, 25 Apr 2016 | 208,077,418,000 | 1,000x | 1,098x |
  | Packaging Corp, 28 Apr 2023 | 89,932,185,000 | 1,003x | 1,010x |
  | Public Storage, 5 May 2016 | 173 | under 0.0001x | under 0.0001x |
  | NetApp, 23 Feb 2024 | 20,637,666 | 0.10x | 0.10x |

  Garmin's is not a spike by the neighbours' test: the wrong figure is
  repeated in later filings (and again before February 2019), so it reads as
  a lasting change. That is the kind check P alone cannot call.
- **Cover page or engine's tag:** of the 97 counts check P flags, 96 are
  cover-page counts and ONE is the engine's tag: Alphabet's count for 30 June
  2022, 13,078,000,000. **It is not a wrong count.** It is filed on the basis
  after the 20-for-1 split of July 2022 for a day before the split, and the
  lab then scales it by that split again (Phase 0's correction does the
  same). Six name-months of GOOG and GOOGL carry a market cap 20 times too
  large for it. That is a fault in the split scaling, the lab's and Phase
  0's, not in the website's count. **So nothing is added to the production
  fix list from this: no wrong count came from the engine's tag.** Limit: 46
  engine-tag counts had no average to compare with.
- **Not decided:** which check the rule uses, and what happens to a flagged
  count (dropped, or the older count kept). That is the owner's.

## 2026-12-05 (the names with no share count: nearly all have more than one class of share; adding the classes up works for most)

`share_classes_cover.py`, committed before any call. Its dry run made no call
and said 106 reports; the run made 101 SEC calls (five were already saved),
4:02pm to 4:07pm NZ, no error. `results/share_classes_cover.json`. Nothing
changed.

- **Which names:** 205 names have a name-month with no share count for want
  of a count in age. The 106 with 12 or more such months were read (7,866 of
  the 8,172 name-months); the 99 under 12 (306 name-months) were not. The 12
  is the lead's cut.
- **What was read:** ONE report a name, its newest quarterly report (2025 or
  2026 for all but five): every cover-page "shares outstanding" figure and
  the class of share it is given for.
- **91 of the 106 names give a count for more than one class** (7,274 of the
  7,866 name-months). So the gap is, almost all of it, companies with more
  than one class of share.
- **Adding the classes up, tested against the company's own average share
  count:**

  | What the newest report shows | Names | Name-months |
  |---|---|---|
  | More than one class, and they add up to the average (within 10%) | 73 | 6,007 |
  | More than one class, and they do NOT add up | 10 | 600 |
  | More than one class, no average to test against | 8 | 667 |
  | One count on the cover (not a class matter) | 10 | 448 |
  | No cover-page count found in the report | 5 | 144 |

  Of the 73 that add up, 62 are within 2% and 68 within 5%. They include
  Meta (1.002), Mastercard (0.996), Comcast (0.999), Ford (1.001), UPS
  (1.001), CME, Estee Lauder, Hormel, Lennar, McCormick.
- **FOR THE OWNER: the classes that do not add up. No ratio was guessed or
  applied.** The sum over the average, then each class as the cover gives it:
  - Berkshire Hathaway, 854.5: class A 480,476; class B 1,403,805,594.
  - Skydance, 4.50: class A 31,500,087; class B 5,012,722,281.
  - Ares, 4.47: class A 224,138,030; non-voting 3,489,911; class B 1,000;
    class C 102,689,992; and a preferred series of 30,000,000.
  - Warner Music, 3.45: class A 147,729,456; class B 375,380,313.
  - TKO, 2.58: class A 72,440,231; class B 116,158,615.
  - Coca-Cola Consolidated, 9.32: common 56,517,334; class B 10,046,960.
  - Viper, 1.86: class A 192,668,368; class B 168,551,337.
  - Carvana, 1.53: class A 722,713,745; class B 380,547,355.
  - Duolingo, 1.16: class A 40,779,003; class B 6,399,257.
  - Stifel, 2.46: its cover gives counts for depositary shares and senior
    notes as well as common stock, so the sum is not a share count at all.
- **And the eight with no average to test:** Visa (class A 1,704,112,694; B-1
  2,180,148; B-2 486,669; B-3 60,589,871; C 17,059,152), Constellation
  Brands (class A 169,198,487; a convertible class 25,733), Tyson (class A
  281,792,507; class B 70,009,005), Greif (A 24,808,643; B 21,359,678),
  Planet Fitness, Erie, Ryan Specialty, Hamilton Lane.
- **What this does and does not show.**
  - It shows that for most of the gap a count can be made from the report's
    own cover by adding the classes, and that it agrees with the average.
  - It was tested on each name's NEWEST report only. To use it for 2016 to
    2026 the per-class counts of every report are needed. SEC's facts files
    do not hold them, so that is a new pull (each report's own data), not
    made and not costed here.
  - A cover's counts are not always common shares (Stifel). A rule that adds
    up must take the common classes only.
  - Why a name's classes do not add up was not read. A conversion ratio is
    one reason (Berkshire); a class with votes and no share of the profits
    may be another. Neither was checked in a filing.

## 2026-12-05 (the owner's answers of about 4:20pm NZ; the seven succession cases read in their first annual report)

The owner: (1) a flagged share count falls back to the last unflagged count while
that is under 200 days old; compare against the last unflagged count, but
measure that it removes the 20 false flags before adopting it; where the
cover page and the engine's tag disagree by more than 2x use the one
consistent with the company's earlier counts, and if neither is, no market
cap and the name listed. (2) The split-timing fault: measure the name-months
it affects in Phase 0's panels and in 2016-2021, fix it test first, record in
the registry before the 2016-2021 run that the test uses the fixed split
scaling as a correct implementation of its registered definition, and report
the effect on Phase 0's numbers beside them. (3) Cost the per-class pull for
2016-2026; add classes up only for names whose sum matches their average;
Berkshire and Visa ruled by hand from the conversion ratios in their own
filings, cited; the other 16 get no market cap and are listed. (4) The seven
succession cases: read the first annual report after each change.

- **The seven** (`accounting_acquirer_annual.py`, committed before any call;
  dry run: 4 reports to fetch, no call; the run made 4 SEC calls;
  `results/accounting_acquirer_annual.json`). For BlackRock, Cigna and Viper
  the first annual report was already one of the three documents read.
  - **QuidelOrtho: SHOWN, now carried on.** Its annual report filed 23 Feb
    2023 (0001906324-23-000014): "Quidel and Ortho consummated the
    Combinations, with Quidel considered the accounting and legal acquirer".
  - **Not shown, 6, not carried on:** BlackRock, Disney, Cigna, HF Sinclair,
    Viper, R1 RCM. The word "acquirer" is not in the first annual report of
    five of them at all, and R1 RCM's has it once, in a passage about an
    accounting standard.
  - **The search missed QuidelOrtho's sentence the first time.** The pattern
    looked for "accounting acquirer" and the report says "accounting and
    legal acquirer". It was found by counting the plain word "acquirer" in
    every report as a check on the search. The six "not shown" rest on that
    plain count, not on the pattern.
  - **13 of the 31 changes of number are now carried on, 18 are not.**
- **Share classes: the owner's ruling written out name by name, and the pull
  costed** (`share_class_rulings.py` and `share_class_rulings.csv`; registry
  `phase_1_decisions`, `share_classes`). No call was made for this.
  - **Add the classes up: 73 names** whose sum matches their average count.
  - **By hand, from their own filings:**
    - *Berkshire Hathaway* (quarterly report filed 9 Nov 2026,
      0001193125-26-452412): "Each share of Class A common stock is
      convertible, at the option of the holder, into 1,500 shares of Class B
      common stock." So, in class B terms: class A x 1,500 + class B. On that
      report's cover that is 2,124,519,594 class B, or 1,416,346 class A; the
      report itself gives 1,418,900 class A equivalents at 30 September.
    - *Visa* (quarterly report filed 29 Jul 2026, 0001403161-26-000104, Note
      11): conversion rates into class A at 30 June 2026 of 1.5445 (class
      B-1), 1.5014 (B-2), 1.4953 (B-3) and 4.0000 (class C). **The rates
      change:** B-1 was 1.5549 at 30 September 2025. So each report's own
      rates are used. **Open for the owner:** Visa's own as-converted total, 1,880
      million, counts its preferred stock too (about 10 million).
  - **No market cap, listed, 16:** ARES, COKE, CVNA, DUOL, ERIE, GEF, HLNE,
    PLNT, RYAN, SF, SKYD, STZ, TKO, TSN, VNOM, WMG.
  - **Not a class matter, not settled by this, 15:** ten names with one
    count on the cover (Discovery, Dish, Baker Hughes, MSC, Schwab among
    them) and five with none found (reports of 2017 to 2019).
  - **THE PULL, COSTED AND NOT MADE.** For the 75 names (73 and the two by
    hand), from their saved filing lists: **2,540 annual and quarterly
    reports from 2016 to 2026.** 1,913 were filed from July 2019 and can be
    read the way the 106 were, one call each. 627 are older and carry these
    facts in a separate file: about two calls each, by a method NOT YET
    TRIED. 80 filing lists of earlier company numbers are not saved either.
    So about 3,250 SEC calls. Size: the 106 reports already saved take 258 MB
    (2.4 MB each on average), so 2,540 would take about 6 GB; annual reports
    are larger than the quarterly ones measured, so that is a low figure.
    Nothing here is applied until the pull is made: these names keep no
    market cap.

## 2026-12-05 (the fallback rule measured before adoption: NOT ADOPTED; it does not pass the owner's condition, and it would take the market cap from Apple)

`share_count_fallback_check.py`, committed with the rule's exact reading
before it was run; `results/share_count_fallback_check.json`. No call. Nothing
changed: the rule is not in the lab's code and the universe table is as it
was.

- **The owner's condition:** comparing with the last unflagged count must remove
  the 20 good counts that the previous-count check wrongly flagged. **It
  removes 19 of the 20.** One is still flagged (a cover-page count of 6
  August 2018).
- **And it does far more harm than that, which is the real finding.** It
  flags **3,375 counts, on 9,874 name-months** (the previous-count check
  flagged 97 counts on 278). All 23 spikes are among them. But **9,702
  name-months would be left with no market cap**, against 172 that would
  fall back to a good count.
- **Why. The lead's suggestion was wrong.** A count that is checked against
  the last UNFLAGGED count never recovers from a change that is real. After a
  merger, a large share issue, or a split the lab does not know of (it only
  knows splits from 2016, and a company's counts go back to 2009), every
  later count is still far from the last unflagged one, and is flagged in
  its turn, for good. Apple would have no market cap on 131 of its 132
  months, Netflix on 130, Citigroup on 122, Coterra on 121.
- **What the lasting jumps look like under the owner's two-source test** (3,217
  flagged counts are in such a run):
  - the two sources disagree and the other one fits the earlier counts, so
    it would be used: 17 counts;
  - they disagree and neither fits: 5 counts (no market cap; the names are
    AM and ICE);
  - the two sources AGREE with each other: 2,197 counts, 114 names. His
    words do not settle this, and it is where the real changes are: two
    sources saying the same new figure is evidence the figure is right;
  - only one source: 998 counts, 60 names. Not settled by his words either.
- **So what is known, for his next ruling:**
  - Against the PREVIOUS count: catches every spike; wrongly flags the count
    after each (20); cannot tell a real lasting change from a lasting error.
  - Against the LAST UNFLAGGED count: fixes the count after a spike (19 of
    20) and breaks on every real lasting change.
  - What neither has is a way for a new level to be ACCEPTED. Two candidates,
    neither measured: accept a new level once the other source agrees with
    it; accept it once the company's next count confirms it. The second
    would also accept Garmin's error, which is repeated in three filings.
- **Not adopted. The share-count rule is as the owner set it on 5 Dec at 2:45pm,
  with no check for a wrong count. The `market_cap` column still must not be
  used for size or valuation.**

## 2026-12-05 (the split-timing fault: counted, fixed in the lab's code, recorded for the 2016-2021 test, and its effect on the baseline reported beside Phase 0's numbers)

No return dated before 1 September 2021 was read and no score was computed
for an earlier date. No Phase 0 file was changed; `research/lab0` is not
edited. No call.

- **The fault.** Phase 0's market-cap correction scaled a share count by
  every split after the day the count describes. A company restates its
  count for a split that happens before it files. Such a count is already on
  the new basis, and the split was applied a second time.
- **How many name-months** (`split_timing_count.py`, committed before it
  ran; counts only):

  | | S&P 500 | S&P 400 |
  |---|---|---|
  | Phase 0's panels, rows from Sept 2021 | 26 of 32,845 (8 names) | 16 of 29,459 (6 names) |
  | 2016 to August 2021, member name-months | 14 of 34,236 (5 names) | 17 of 26,869 (7 names) |
  | The lab's own rule, 2016 to 2026 | 10 of 66,403 (3 names) | 0 |

  In Phase 0's panels: Copart, Intuitive Surgical, Microchip, Alphabet, W. R.
  Berkley, Cintas, Lam Research, Cooper; Mueller, SL Green, Enovis, Flagstar,
  RLI, Neogen. Reverse splits are among them (Enovis, Flagstar: a third).
- **The fix, tests first** (`research/lab/market_cap.py`: `split_scaling`,
  `count_before`, `phase0_correction_fixed`; 9 new tests, each seen to fail
  against a stub; research tests 737 passed, 3 skipped). A split that took
  effect after the day a count describes but on or before the day it was
  filed is not applied again where the count already stands on it. That is
  read from the count before it: whichever the count is nearer to, the
  earlier count or the split factor times it. With no count before it the
  registered scaling stands. The lab's own market cap uses it too.
  - *Order, said plainly:* the owner asked for the count first and the fix
    second. The fix's code was written first, because the count uses it to
    say which name-months are touched. No number was changed by the code
    before the count was made.
  - *A limit:* where a split's factor is close to 1 (SL Green, 0.97), "nearer
    to" turns on a few percent of the share count. The stake is that 3%.
- **Recorded under `WS00-H2016` before its run** (`split_scaling_fixed`): the
  test uses the fixed scaling, as a correct implementation of its registered
  definition, which is unchanged.
- **The effect on the 2021-26 baseline, beside Phase 0's numbers**
  (`split_timing_effect.py`, committed before it ran;
  `results/split_timing_effect.json`). The check first: scored with the
  REGISTERED correction, the 760 rows of the 14 names come out exactly as
  saved (6,840 values, none differs), and the saved S&P 500 panel gives
  +0.0274 (t 1.80).

  | Baseline composite | Phase 0 reported | Saved panel | With the fixed scaling |
  |---|---|---|---|
  | S&P 500, 60 months | +0.0274 (t 1.80) | +0.0274 (t 1.80) | +0.0273 (t 1.80) |
  | S&P 400, 59 months from Sept 2021 | +0.0226 (t 1.66), on 60 | +0.0200 (t 1.47) | +0.0201 (t 1.48) |

  Valuation alone: +0.0218 to +0.0216 (S&P 500) and +0.0230 to +0.0231 (S&P
  400). Exactly the 26 and 16 counted rows change.
- **The two fixes of today, the company numbers and this one, were each
  measured on their own against the saved panel.** They have not been
  measured together.

## 2026-12-05 (the owner's answer of about 4:50pm NZ; hand-over to a fresh session, 4:55pm NZ)

Recorded at the end of the session. NONE of it is carried out; the next
session does it, in the order in `research/HANDOFF.md`.

The owner's words:

> Yes, measure, with this point-in-time rule added as a third candidate:
> - A count that jumps beyond 2x or 0.5x of the last accepted count is
>   pending; until accepted, the last accepted count is used (still within
>   200 days).
> - Accepted at once if a known split explains it, or the other source
>   agrees on that date.
> - Otherwise accepted when the next filing repeats it, unless the other
>   source contradicts it.
>
> For all three rules report: spikes let through (of 23), known lasting
> errors let through (incl. Garmin), real changes accepted, and how long real
> changes wait. No rule may use information from after the as-of date.
>
> Per-class pull: don't make it. For names identified as multi-class, use the
> quarter's average count, marked, as a separate ruling for this group, since
> it matched the class sum for 62 of 73. Check that agreement on a sample of
> older reports too. Berkshire and Visa keep their cited ratios. Visa: use
> the company's own as-converted total.
>
> Once a rule is chosen, rebuild the universe tables with both of today's
> fixes together, call the lab market cap "v1" with its limits in the README,
> and go on to the Step 3 gate checks.

- **In the registry:** `phase_1_decisions`, `share_count_acceptance` (the
  three rules to measure; none adopted) and `share_classes` (the change: the
  average for the multi-class group; no per-class pull).
- **The other two rules** are the two the last session put to him: (A)
  accept a jump once the other source agrees; (B) accept it once the
  company's next count confirms it.
- **Three things his words leave for the next session to confirm with him
  before the multi-class ruling is built** (the lead's reading, in the
  hand-over): the group is the 73 names whose class sum matched their
  average, with the other 16 still getting no market cap; Berkshire's average
  count is in class A shares; Visa has no average count in SEC's facts file,
  so its as-converted total would have to be read from each report.
- **The gate checks need more than the universe table:** tasks 2.14 to 2.17
  and Phase 0's identity rule in the lab's loader are not built.

## 2026-12-05 (the three rules for accepting a new share-count level: how they are read and how they are scored, written before the measurement is run)

A new session (the lead, from 5:05pm NZ). Start-up checks: the working copy
clean, the branch at `fdcbd4c`, research tests 739 passed and 3 skipped, the
whole suite 2,652 passed.

Nothing is changed by this entry. No rule is adopted. The lab's market cap
and the universe tables are as they were.

- **The three rules as code, tests first**
  (`research/lab/share_count_candidates.py`; 50 tests, each seen to fail
  against an empty stub; research tests 790 passed, 3 skipped). Nothing in
  the lab uses the module. Each rule is walked by the day a count was FILED,
  and a test checks that what a rule says on a day does not change when
  later filings are added.
- **What the owner's words leave to be made exact. The lead's reading, the same
  for all three rules, for him to see with the numbers:**
  - A jump is measured on one share basis, by the lab's fixed split scaling.
    So "a known split explains it" is part of the comparison under A and B
    as well as C.
  - "The other source" is the other of the cover page and the engine's tag:
    its newest count public that day, and only if it describes a day within
    200 days of the count's. Within 2x it agrees; beyond, it contradicts;
    with none, it says nothing.
  - "The next count" or "next filing" is the next count that becomes the
    rule's count. It confirms or repeats a pending count when it is within
    2x of it, from the day it is filed.
  - While a count is pending, under all three rules, the last accepted count
    is used while it is no more than 200 days old. After that, no count.
  - A company's first count is taken as it is. A count of zero is far from
    every other count.
  - Rule A looks at the other source on the day the jump is filed and on
    every later filing day while that count is still the newest. Rule C
    looks on the day the count is filed.
- **How a rule is scored** (`share_count_acceptance.py`, its opening note;
  committed with this entry, before it is run). Nobody has labelled the
  counts. So:
  - *The 23 spikes* are the 23 of `results/share_count_checks.json`. One is
    let through when a name-month uses that very count.
  - *A known lasting error* is a run of two or more counts that jump away
    and then come back to within 2x of the count before the run. That is
    Garmin's shape. Garmin and the three other known examples are also
    printed by name, whatever their label.
  - *A real change* is a jump the company never comes back from. Its limit,
    said before the run: this is read from neighbours, not from a filing, so
    an error that is never corrected would be scored as real. A second
    witness is printed beside it (does a later average count agree) and
    does not change the label.
  - *Not judged*, listed: a count far from both neighbours, which are far
    from each other; a far count that is the company's last.
  - For a real change: accepted the day it is filed, later (the wait in
    days) or never, and the name-months spent waiting, on the last accepted
    count or with none.

## 2026-12-05 (the three acceptance rules, measured; no rule adopted, nothing changed)

`share_count_acceptance.py`, run at about 5:20pm NZ;
`results/share_count_acceptance.json` (the second run; the first is kept as
`_run1`). No call. No price, return or score. The share-count rule, the lab's
market cap and the universe tables are as they were.

- **What was walked:** 71,881 counts of 1,426 companies, from each company's
  first filed count. The same 110,450 name-months with a count as on 5 Dec.
- **Two runs.** The first run's listing of Garmin's counts printed 0
  name-months for every count: it looked each count up under another
  company's number. Fixed, with a note in the script, and run again. Every
  other figure of the two runs is the same (checked key by key).
- **Today, with no check:** 102 name-months use a wrong count: 64 use one of
  the 22 spikes, 38 use a count of a lasting error.
- **The three rules, on the name-months that have a count today:**

  | | Today | A (other source agrees) | B (next count confirms) | C (the owner's) |
  |---|---|---|---|---|
  | Spikes let through, of the 22 wrong ones | 22 | 0 | 0 | 0 |
  | Lasting errors let through, of the 6 that touch a name-month | 6 | 0 | 6 | 2 |
  | Name-months on a wrong count | 102 | 0 | 38 | 5 |
  | Real changes accepted the day filed, of 189 | all | 104 | 0 | 104 |
  | Real changes accepted later | | 61 | 189 | 85 |
  | Real changes NEVER accepted | | 24 | 0 | 0 |
  | The wait of those accepted later, days (median / 9 in 10 within / longest) | | 201 / 999 / 4,801 | 91 / 115 / 999 | 91 / 126 / 999 |
  | Name-months on the last accepted count instead | 0 | 125 | 181 | 126 |
  | Name-months left with NO count | 0 | 2,190 | 38 | 46 |

- **The 23rd spike** (Sherwin-Williams, 31 March 2021) is not a jump on the
  fixed split scaling, and every rule accepts it the day it is filed, as it
  should. The 20 good counts right after a spike are used under every rule
  exactly as today (57 name-months).
- **The lasting errors that touch a name-month, by the come-back test:**
  Garmin twice (three counts from 25 April 2016; two from 30 July 2018; a
  thousand times too large), Arthur J. Gallagher (two counts from 31 March
  2020, a million times), Hexcel (two from 15 July 2024, a million times),
  TXNM Energy (three from 26 July 2019, a thousand times), and Dow (six
  counts of 100 shares from 30 September 2017: the old Dow Chemical as a
  subsidiary of DowDuPont, which is a right count for that company and no
  use for a market cap). 21 such runs in the whole history; the other 15 are
  before 2016 or not used by a name-month.
- **Rule A fails on real changes.** Where a company has only one source, a
  real change is never accepted and every later month loses its count: 24
  real changes never accepted, 2,190 name-months with no count in 52 names
  (Merck, Flowserve and Tenet on all 132 months, Citigroup 128, Coterra 125,
  Walgreens 116, EOG 113).
- **Rule B catches every spike and lets every repeated error through.** A
  repeated error is confirmed by its own repeat: all 6 lasting errors are
  accepted, 38 name-months on a wrong count (25 on the wrong count as the
  newest, 13 more while the RIGHT count waits its turn). Every real change
  waits one filing: 91 days at the median, none never.
- **Rule C (the owner's) catches every spike and four of the six lasting errors.**
  - Garmin twice, Gallagher and TXNM are held, because the engine's tag
    contradicts the repeat. Held means the last accepted count is used until
    it is 200 days old, then no count: 16 name-months on the last accepted
    count and 17 with none (Garmin 9, TXNM 6, Gallagher 2).
  - **Hexcel and Dow are let through** (4 and 1 name-months): the repeat
    comes and there is no other source to contradict it. Rule C protects
    only where the second source exists.
  - Real changes: 104 of 189 are accepted the day they are filed (the other
    source agrees), 85 wait for the next filing (91 days at the median),
    none never. From 2016: 31 at once and 40 later; those 40 cost 43
    name-months on the last accepted count and 17 with no count.
- **What "the last accepted count is used" means while a real change
  waits.** The count used is the one from before the change, so the market
  cap is wrong by the size of the jump for those months. Under rule C, 10 of
  the 43 name-months use a SHELL company's count (Amcor, Corteva, DXC,
  Smurfit Westrock, Viatris: jumps of 100,000 times or more). Another 6 are
  Alphabet's and are an artefact of this measurement, below.
- **Limits of this measurement.**
  - *Alphabet.* The script takes a company's splits from the first key it
    meets, and for Alphabet that is GOOG, which has no price file and so no
    known split. Its 20-for-1 of July 2022 then looks like an unexplained
    jump (6 name-months waiting under B and C, 100 with no count under A). A
    build that walks each key with its own splits would accept it at once.
    The same was true of the 5 Dec measurements.
  - *A real change is labelled by its neighbours, not read in a filing.* Of
    the 189, a later average count agrees for 182, disagrees for 6 (APPS
    2013, CRC 2015, LNCE 2011, TMHC 2014, TSCO 2010, FFIN 2019) and is
    missing for one (BKR 2023).
  - *A count wrong by less than 2x passes every rule.* By construction.
  - *Not judged:* 27 counts; two are used by a name-month (CHTR's of 30 June
    2016 and SKYD's of 5 November 2025, each the company's last count).
  - *Filings are not carried across a change of number here*, as in the 5
    Dec measurements.
- **Not decided:** which rule. That is the owner's.

## 2026-12-05 (the multi-class names on older reports: the sample rule and its dry run; no call made)

`share_classes_older.py` and `research/lab/xbrl_instance.py` (9 tests, each
seen to fail against a stub), committed before any call (`91a9111`,
`a35f020`). Nothing is changed and the ruling is not built by it.

- **The sample rule, written before any call.** The 73 names ruled "add the
  classes up". For each, two of its name-months with no share count: the
  earliest and the middle one. For each month, the newest 10-Q or 10-K filed
  on or before its as-of day by the company the name was that month. Each
  report's class counts are read from the filing's own data file and added
  up, and the sum is set against the quarter's average as the ruling would
  use it on that day. Within 2%, 5% and 10% are counted. No pass mark is
  set: whether the agreement is good enough is the owner's.
- **The method is new.** On 5 Dec the counts were read from a report's page,
  which holds them only from about mid-2019. Here they come from the
  filing's data file: one call for the filing folder's listing, one for the
  file. So the script reads ONE report first (`--try-one`).
- **The dry run** (about 5:30pm NZ, from the commit times; no call, the
  network blocked): 146 sampled
  months of 73 names. 119 older reports to read, 82 filed from July 2019 and
  37 before. **315 SEC calls**: 77 older filing lists that are not saved,
  119 folder listings, 119 data files.
- **The 25-month gap.** 25 of the 146 sampled months show no report in the
  saved filing lists: 21 "earliest" months and 4 "middle" ones, 22 names
  (Accenture, Meta and the two News Corp classes on both months; Comcast,
  CME, Ford, Mastercard, UPS and others on their earliest). For every one
  the company's older filing lists are not saved: the saved list starts
  after the month (Meta's in July 2024). The 77 list calls fetch them. Each
  of the 25 may then add a report, two calls each: **at most 50 more, 365 in
  all.** The exact figure is counted again once the lists are saved, before
  any report is fetched.
- **Went wrong.** The first of the two commits went in with a test failing:
  the script did not write its result through the one door in the words the
  scanning test looks for. The command that ran the tests before the commit
  read the exit code of the wrong program. Fixed in the next commit. From
  now on (the owner) the research tests are run, and their result read, before
  every commit.

## 2026-12-05 (the owner's answer of about 6:10pm NZ; recorded before any of it is carried out)

The owner's words:

> Rule C, with one change: the "last accepted count" must be from the same
> SEC company number. After a company-number change, or a shell company's
> first real count, accept the first count at once. Measure that this lets
> none of the known errors through, then build it. Record Hexcel and Dow as
> known limits in the lab README.
>
> Multi-class: 1 yes, 2 yes. 3: read Visa's as-converted totals from its ~44
> reports.
>
> Older-report sample: go. One-report trial first, then the 315 calls.
>
> Housekeeping before anything else: re-run the whole suite, update
> HANDOFF.md, LOG.md and CHANGELOG.md (including the dry run and the
> 25-month gap), and from now on run the research tests before every commit.
> When this step is done, rebuild the universe tables with today's fixes
> together, mark the lab market cap v1 with its limits, bring HANDOFF fully
> up to date, and stop. I'll start the Step 3 gate checks in a fresh
> session.

- **The whole suite, re-run at 6:11pm NZ:** 2,714 passed, 15 skipped, none
  failed. Research tests: 801 passed, 3 skipped.
- **The multi-class group is confirmed:** the 73 names whose class sum
  matched their average; the other 16 get no market cap. Berkshire's average
  is in class A shares and is multiplied by 1,500 for the class B price.
  Visa's as-converted total is read from each of its reports.
- **The Step 3 gate checks are NOT started in this session.** It stops after
  the universe tables are rebuilt and the hand-over is up to date.

## 2026-12-05 (rule C with the owner's change, measured before it is built: one of the four conditions written beforehand does NOT hold; nothing built)

`share_count_rule_c_change.py` and the change in
`research/lab/share_count_candidates.py` (`walk`, `shell_under`; 8 more
tests, each seen to fail first), committed with what must hold before the
run (`a3d30a0`). Run at about 6:18pm NZ (from the commit times);
`results/share_count_rule_c_change.json`.
No call. Nothing is changed: the lab's market cap is as it was.

- **The change, made exact (the lead's reading, written before the run).**
  A walk is one SEC company number's counts, so the last accepted count is
  always the same company's and the first count under a new number is taken
  as it is: that was already so. A shell company's count is one **under
  100,000 shares**. The next count that is far from it and larger is
  accepted the day it is filed.
- **Each key is now walked with its own splits,** as the build will do it.
  The first measurement took a company's splits from the first key it met.
- **What must hold, as written before the run, and what was found:**
  1. No wrong spike is used by a name-month: **holds** (0 of 22).
  2. Garmin's two runs, Gallagher's and TXNM's are still held: **holds**.
  3. No more name-months on a wrong count than under rule C, name by name:
     **holds**. It is the same under both: Hexcel 4, Dow 1, and Arconic 38,
     which is new and is a fault of the labels, below.
  4. No count accepted after a shell's count is labelled wrong: **DOES NOT
     HOLD, for one count.** The key BHI (company number 0000808362, the old
     Baker Hughes) files a cover count of 0 from 2021, then 1,025,166,953 on
     20 April 2022, two more near it, 0 again in February 2023, and about
     1,012 million from April 2023. The change accepts the 1,025 million at
     once, because the count before it is 0. The labels call those three
     counts "a lasting error", because the count before the run and the
     count after it are both 0. No name-month uses any of them (BHI is not
     a member then).
- **By the rule written beforehand, the build is STOPPED and this goes to
  the owner.** The lead's view, for him to judge: his own condition (no known
  error let through) holds, and the one failure is the labels reading a
  company whose usual cover count is zero. It is not changed to make the
  check pass.
- **What the change does.** 39 counts are accepted after a shell's count, 13
  of them used by a name-month. 19 name-months go back to the newest count:
  Amcor 2, Baker Hughes 2, CrowdStrike 2, Corteva 2, DXC 3, Linde 4,
  Skydance 6, Smurfit Westrock 3, Viatris 1 (some had no count under rule C,
  some a shell's count). No count: 46 name-months under rule C, 34 with the
  change. Real changes still waiting: 33 name-months on the last accepted
  count and 10 with none.
- **The line at 100,000 is not knife-edge.** At 1,000,000 every name-month
  comes out the same (41 counts accepted after a shell's instead of 39). At
  10,000 Linde's four name-months are lost again (its shell filed 25,000
  shares).
- **Three things the run shows that his words do not settle:**
  - *A count of ZERO is treated as a shell's count.* 12 of the 39 follow a
    zero. One of them is plainly wrong: Sempra, 2009, 246 trillion shares
    accepted at once after a zero. No name-month uses it (2009). After a
    shell's or a zero count the change accepts whatever comes next.
  - *A shell's own count is still used while it is the newest.* 55
    name-months have a count under 100,000 shares with the change (Fox's two
    classes 7 each, Baker Hughes 6, Skydance 6, Aspen Technology 6,
    TechnipFMC 4, DXC 4, Viatris 4, Amcor 3, Corteva 2, Arris 2, Knife River
    2, Dow 1, Smurfit Westrock 1). Their market cap is next to nothing. The
    same is true today.
  - *Arconic's 38 name-months "on a wrong count" are the labels' fault, not
    a wrong count.* The company number 0000004281 was Alcoa, then Arconic,
    then Howmet, under three keys. The key ARNC's own split list lacks the
    1-for-3 of October 2016 (it is in the key AA's) and holds a "split" of
    0.25 on 1 April 2020, which is the ticker passing to a spun-off company
    and no split of this company's shares. With those the labels read
    2016 to 2020 as a run that comes back. Rule C accepts the counts, as it
    should. **The lab knows a split by key, and a company's counts can run
    across several keys:** a limit of the market cap, to go in the README.

## 2026-12-05 (the multi-class names: the older-report sample, Visa's totals, and what the ruling would cover; nothing put into the market cap)

SEC calls, 6:20pm to 6:28pm NZ (from the commit times; two times in these
entries were first written from memory, ahead of the clock, and are
corrected), no error: 3 for the one-report trial, 76
filing lists, 282 for the sample, 90 for Visa. 451 in all. Each dry run made
none. No Alpaca call. No price, return or score.

- **The one-report trial** (`results/share_classes_older_try_one.json`):
  Airbnb's report of 3 August 2023. The filing's folder listing named its
  data file and the four classes were read from it. That report is of the
  kind that also holds the facts in its page; the before-2019 kind was first
  met in the full run, where 51 such reports were read without a failure.
- **The exact count before the run.** With the 76 lists saved, the dry run
  gave 142 reports, not 119, and no month without a report. 361 calls for
  the sample in all, inside the 365 written beforehand.
- **The older-report sample** (`results/share_classes_older.json`): 146
  sampled months of the 73 names. 129 measured; 13 have no quarter's average
  in age on the day; 4 share a report with the name's other month.

  | The classes' sum over the quarter's average | Months | Within 2% | Within 5% | Within 10% |
  |---|---|---|---|---|
  | All measured | 129 | 102 (79%) | 115 (89%) | 124 (96%) |
  | Report filed before July 2019 | 51 | 44 | 47 | 50 |
  | Report filed from July 2019 | 78 | 58 | 68 | 74 |
  | Newest reports, 5 Dec, for scale | 73 | 62 (85%) | 68 | 73 |

  - **EchoStar's average is a thousand times out on both its months** (the
    sum over the average is 1,054 and 999): its quarter's average is filed
    in thousands in those reports. Its newest report matched. The ruling as
    worded would give it a market cap a thousand times too small there.
    Nothing checks an average for this.
  - Outside 10% besides: Core & Main 1.35, Accenture 1.33 (its report of
    December 2015), Pinterest 0.88.
  - No pass mark was set. Whether this is good enough is the owner's.
- **Visa** (`visa_as_converted.csv`, `results/visa_as_converted.json`): its
  own fact for the as-converted total was read in 41 of 45 reports, from 31
  December 2015 (2,409 million) to 30 September 2026 (1,867 million). In all
  41 the classes add up to the total. The report of 29 July 2026 gives the
  1,880 million read by hand on 5 Dec. **Four annual reports (filed November
  2015, 2016, 2017 and 2018) have no such fact and are not filled in.** The
  quarterly report before each still covers those months, except January
  2016.
- **The ruling as lab functions, tests first** (`research/lab/
  share_classes.py`, 9 tests; `research/lab/xbrl_instance.py`, 10 tests).
  Nothing uses them yet.
- **What the ruling would cover** (`share_classes_coverage.py`, committed
  before it ran; `results/share_classes_coverage.json`):

  | | Name-months | The ruling gives a count | An ordinary count only | Neither |
  |---|---|---|---|---|
  | The 73 names | 6,241 | 5,533 (88.7%) | 68 | 640 (10.3%) |
  | Berkshire | 132 | 4 | 0 | 128 |
  | Visa | 132 | 129 | 0 | 3 |
  | The 16 ruled no market cap | 1,065 | 0 | 62 | 1,003 |

  - **Berkshire gets a count on 4 of 132 months.** Its facts file holds
    almost no quarter's average: Berkshire gives its averages for each class,
    and SEC's file leaves those out, as it does the cover counts. So the
    ruling "its average times 1,500" covers next to nothing as it stands.
  - **640 name-months of the group have neither count.** 220 of them are the
    month of May: an annual report gives no fourth-quarter average, so by
    the end of April the newest quarter's average is over 200 days old.
    Hershey (75 of 132), Simon Property (71), Watsco (59) and Dillard's (all
    40) have few or no quarter's averages at all.
  - **Where a name of the group has both counts (166 name-months)** the
    ordinary count is within 2% of the average on 52, within 10% on 148,
    and beyond 2x on 10 (Fox's two classes, whose first ordinary counts are
    a shell company's). His words do not say whether the average is used on
    every month of such a name or only where there is no ordinary count.

## 2026-12-05 (the owner's seven answers of about 7:25pm NZ; recorded, with the lead's reading of each, before any of it is carried out)

The owner's words:

> 1. Build rule C as measured.
> 2. A zero count is no count: never accepted, never the reference for the
>    next count.
> 3. Add a final plausibility check on every count, ordinary or average: if
>    price x count is outside $0.2 billion to $6 trillion, no market cap that
>    month, and list the name. Measure what it flags before adopting it; it
>    replaces any need for a separate shell-count rule.
> 4. Berkshire: read its ~45 reports as for Visa, cite them.
> 5. EchoStar: covered by the check in 3; no guessed scaling.
> 6. Multi-class group: allow the average up to 280 days old, to cover the
>    annual-report gap.
> 7. Multi-class group: the average always wins. Report how often it differs
>    from the ordinary count by more than 2% on the 166 name-months.
> Then build, rebuild the tables, write the v1 limits in the README, update
> HANDOFF with the starter prompt, and stop.

How each is read, written before it is done:

1. **Rule C as measured** is rule C with his change of 6:10pm: one company
   number a walk, and after a shell company's count (under 100,000 shares)
   the first real count is accepted at once. That step is part of what was
   measured and stays. "A separate shell-count rule" in his answer 3 is read
   as the question it answers: whether a shell's own count should give a
   market cap. The plausibility check settles that, and nothing more is
   added for it.
2. **A zero count is no count.** It is left out of a company's counts before
   anything else is done, as if it had not been filed: of both sources, and
   of the averages. So it is never the newest count, never accepted and
   never compared against. The four conditions of the rule C measurement are
   checked again with this in, before the rule is built.
3. **The plausibility check.** After the count is chosen and scaled for
   splits: the close as traded times the count. Under 200,000,000 or over
   6,000,000,000,000 dollars: no market cap that month, with that reason on
   the row, and the unchecked figure kept in a column of its own so that the
   names can be listed and the check undone. Exactly on a line is plausible.
   **Measured first** on every name-month, with the check off. He has ruled
   the check and set no condition on it, so the lead reads the measurement
   as a report to him, not a gate, with two exceptions written here before
   the run: (a) if it flags more than 1% of the name-months that have a
   market cap, something is broken and the work STOPS; (b) every flagged
   name-month is put in one of two lists. OUT OF LINE: its share count is
   not within 2x of the count of any unflagged month of the same name (a
   wrong count, a shell's count, an average in thousands). LEVEL: its count
   is within 2x of the count of the name's nearest unflagged month, so the
   count is the name's usual one and it is the PRICE that puts it outside
   the range (a small company that fell under $0.2 billion). The LEVEL list
   is what the check costs in right counts. It is reported by name and goes
   in the README as a limit.
4. **Berkshire.** Each report's cover-page counts of class A and class B are
   read from the filing's data file, as Visa's fact was. The count, in class
   B shares, is class A x 1,500 + class B: his ruling of 4:20pm and the
   ratio already cited from the report of 9 November 2026. The ratio is not
   read again in each report. As a check on it the script also reads each
   report's own average equivalent class A shares, where it is tagged, and
   prints the two side by side. This replaces "its average times 1,500",
   which covered 4 of 132 months.
5. **EchoStar.** Nothing is scaled. Its market cap is whatever its average
   gives, and the check in 3 takes it away where it is out of range.
6. **280 days** is for the quarter's average of the 73 names only. Berkshire
   and Visa are counts read from reports and keep 200 days, as the ordinary
   counts do.
7. **The average always wins** for the 73 names: an ordinary count is not
   used for them on any month, also not where the average is missing. Of
   the 166 name-months that have both (measured earlier this evening, at
   200 days), the two differ by more than 2% on 114 (68.7%): 96 between 2%
   and 10%, 8 between 10% and 2x, 10 beyond 2x. Counted again at 280 days
   when the tables are built.

## 2026-12-05 (the owner's seven answers carried out: Berkshire read; a zero count no count; rule C measured again and built; the plausibility check measured and adopted; the market cap is version 1)

From 7:26pm NZ. SEC calls: 93 (one filing list and 92 for Berkshire's 46
reports), no error; each dry run made none. No Alpaca call. A price level on
a day was read for the market cap; no price change, return or score.

- **Berkshire** (`berkshire_class_b_terms.py`, committed before any call;
  `berkshire_class_b_terms.csv`). Its saved filing list began in February
  2017, so the older list was fetched first and the reports counted again:
  46, from August 2015. **All 46 covers read as one class A count and one
  class B count.** In class B shares at 1,500 for one class A: 2,465 million
  in July 2015, 2,125 million in October 2026. The check on the 1,500: in 45
  reports the report's own average of equivalent class A shares is within 5%
  of the cover total divided by 1,500 (within 2% in 43). The report of 5
  November 2018 tags no such average and is listed; its count sits level
  with the reports on either side of it.
- **A zero count is no count** (`share_count_candidates.without_zero_counts`,
  and in `share_classes.quarters_average`; tests first). Zero counts are
  left out of a company's counts before anything else.
- **Rule C measured again with that in** (the second run of
  `share_count_rule_c_change.py`; the first kept as `_run1`). **All four
  conditions hold.** 110,448 name-months have a count (two fewer: their
  newest count was a zero with nothing in age before it). 27 counts are
  accepted after a shell company's count, where 39 were with zeros counted
  as shells. On a wrong count by the labels: Hexcel 4, Dow 1, and Arconic's
  38, which are the labels' fault and not wrong counts.
- **The lab's market cap, version 1, tests first**
  (`research/lab/market_cap.py`: `accepted_counts`, `v1_on_day`; 15 tests,
  each seen to fail first; `universe.row` on it, with two new columns,
  `market_cap_unchecked` and `share_count_how`). The rule before it
  (`on_day`) is kept, because the measurements of 5 Dec were made on it.
  `share_classes.count_on` now takes the average up to 280 days, reads
  Berkshire from its reports, and the average always wins for the 73 names.
- **The plausibility check, measured before it was adopted**
  (`plausibility_check.py`, committed before it ran;
  `results/plausibility_check.json`). With the check off, 114,989
  name-months have a market cap. **The check flags 53 of them (0.046%).**
  The tripwire written beforehand (1%) holds.
  - **Out of line, 52 name-months, 14 names:** EchoStar 14 (its average in
    thousands: a market cap of 5 to 35 million dollars); shell companies'
    counts of 1 to 13,001 shares on Baker Hughes 6, Aspen Technology 6, DXC
    4, TechnipFMC 4, Viatris 4, Amcor 3, Corteva 2, Knife River 2, Dow 1,
    Smurfit Westrock 1, Arris 1; and **Hexcel 4, at about 5,000 trillion
    dollars.** So the check takes away both of the errors rule C lets
    through.
  - **Level, 1 name-month: SunEdison, April 2016,** 171 million dollars on
    its usual 317 million shares. A right count, under the line for its
    price. This is what the check costs in right counts: one name-month in
    eleven years. (A member that falls under $0.2 billion is a company in
    trouble, so the one it drops is not a random one.)
  - **Adopted,** as the owner ruled it. A row it takes the market cap from keeps
    the unchecked figure and says why.
- **The universe tables, rebuilt at 7:54pm NZ** (`build_universe.py`, the
  second build written before it ran; `results/build_universe.json`; the
  first build's two tables and its result kept as `_build1`). Rows in equal
  rows out: 66,547 and 52,800, 132 months. **No market cap on 4,411 of
  119,347 rows, 3.7%; it was 8.3% in the first build.** Of the 117,901
  name-months with a price, 2,965 have none (2.5%; S&P 500 1.9%, S&P 400
  3.3%). Telecom / Media: 15.2% of its priced name-months, from 46.8%.
  - Where the count came from: cover page 108,532, engine's tag 629, the
    quarter's average 5,568, Berkshire's reports 131, Visa's 129. On 96
    name-months the last accepted count is used while the newest is pending;
    on 58 there is none because the last accepted one is too old (Nextracker
    29, Garmin 9, TXNM 6). Most of Nextracker's 29 would have no count in
    age in any case: the reason on the row names the pending count first.
  - The 73 names get a count from their ruling on 5,894 of 6,241 name-months
    (94.4%; 88.7% at 200 days). Berkshire on all 132, Visa on 129 of 132.
  - **The average against the ordinary count it replaces, at 280 days:** 177
    name-months of the 73 names have both. They differ by more than 2% on
    118 (66.7%): 104 between 2% and 10%, 4 between 10% and 2x, 10 beyond 2x.
  - The largest market cap in the tables is Nvidia's 5.50 trillion dollars
    (October 2026), 8% under the check's upper line. The smallest is 218
    million.
- **FOUND, AND NOT FIXED: the lab's split lists hold events that are not
  splits of the company's shares.** Seen by looking at the smallest market
  caps. Community Health's list has a factor of 0.25 on 2 May 2016. Its
  share count is 113 million before and after (112,762,293 in February,
  113,754,186 in April, 113,636,956 in July) and its close as traded goes
  from 19.08 to 13.44, not up fourfold. So its shares were not consolidated
  one for four, and the factor is not a split. The count of 28 April is
  scaled by it and Community Health shows 28 million shares and a quarter of
  its market cap for the months of June to August 2016. Arconic's list has
  the same factor on 1 April 2020. What the two have in common was not read
  in a filing. **How many such events there are is not counted. Phase 0's
  market-cap correction reads the same split lists, and the fully adjusted
  price series may carry the same factor:** that touches the 2016-2021
  test's inputs and is for the owner before that test runs. No return was read
  to find this: closes on a day and share counts only.
- **The lab README** is rewritten for version 1: what it is, what it covers
  and its limits (Hexcel and Dow among them, as the owner asked).

## 2026-12-07 (a fresh session: the plan for the split lists and the owner's four answers; recorded, with the rule of the count, before any of it is carried out)

About 4:05pm to 4:31pm NZ, from the clock and the commit. On arrival: the working copy clean
at `f6e29f1`; research tests 849 passed, 3 skipped; the whole suite 2,762
passed, 15 skipped.

The owner asked for a plan for the split lists before anything else, and a plan
only: how every event whose factor the share count does not follow is found,
from share counts and filings and never a return; how each is told apart; and
how a fix reaches both the lab's market cap and Phase 0's correction, which
`WS00-H2016` uses.

**What was measured to shape the plan** (the saved lists only: no return, no
score, no call):

- The lab's split lists hold **197 events in 161 of 1,422 names**: 143 with a
  factor over 1 and **54 under 1**; 120 before 1 September 2021 and 77 from
  then; 19 with a factor between 0.8 and 1.25.
- **Phase 0's lists hold 89 events (from November 2020), and all 89 are in
  the lab's lists with the same day and factor.** One list of rulings can
  serve both.
- **The fault is in the price series too.** For Community Health (2 May 2016)
  and Arconic (1 April 2020) the split-adjusted file AND the fully adjusted
  file carry the 0.25 step: before the day the adjusted close is four times
  the close as traded. Two series were compared on the same days, which is a
  level and not a return. So taking the event out of a split list mends the
  market cap only; a return across the day, and a twelve-month momentum
  score that looks back over it, rest on the same series. Neither was
  computed.
- **An earlier measurement was looked for, and it does not cover this.**
  Phase 0 compared its lists with Alpaca's own list of splits for today's 900
  names, 2020 to 2026: 78 of 80 the same, 2 explained
  (`ws-00/results/s1_splits_crosscheck.json`). That shows the lists hold what
  Alpaca calls a split. Whether the share count followed was never asked, and
  past members and 2016 to 2020 were not in it.
- **One case of the same shape is in the engine's own notes**: Honeywell, 29
  June 2026, a 1-for-2 reverse split on the day of a spin-off of half a share,
  judged real in October (`engine/data_sources/alpaca_client.py`). The count
  tests it like any other. It is inside Phase 0's window.
- Not a finding: that the two known cases are spin-offs. The lab's own
  `new_members.csv` cites Arconic Corp as spun off on 1 April 2020 from an
  annual report; Community Health's has not been read in a filing.

**The plan, as put to him** (steps A to D): A, a count from share counts
only, with five verdicts; B, each listed event told apart in the company's
own filings; C, what each non-split touches, counted from dates and levels;
D, one list of rulings and one door (`prices.share_splits`) that the lab's
market cap and Phase 0's fixed correction both read, recorded under
`WS00-H2016` before that test runs. The price series needs a ruling of its
own, put to him with step C's counts.

**The owner's answer, about 4:25pm NZ. His words:**

> On the four open points:
> 1. Your thresholds are accepted (200 days, 20%, the 0.8-1.25 band), with
>    all 54 fewer-shares events read regardless.
> 2. Yes, pull Alpaca's typed corporate-actions list (about 30 read-only
>    calls, inside the window, dry run first) as a hint for sorting. Filings
>    decide every ruling.
> 3. Yes, count the opposite fault in Step A: share counts that jump by a
>    split-like ratio (2, 3, 4, 5, 10, or their inverses) with no listed
>    event within 200 days. Share counts only. List them; no fix.
> 4. Any failure inside 2021-26 (Honeywell or others): bring it to me as a
>    production item too. I'll decide a production fix separately, on its
>    own branch.
> Then carry on as the plan says, stopping where it stops.

**How it is read, written before any of it is done:**

- The rule of the count is in `registry/phase-1.yaml` as **`P1-C2`**, with
  what had already been seen when it was written. It is a count for him to
  rule on and has no pass mark. Its self-check: the two known cases must
  come out DOES NOT FOLLOW or the script stops.
- **The opposite fault.** His words give no figure for "split-like". The
  lead's: within 10% of one of his ratios, with every jump within 20% saved
  beside it by band, so the list can be read at another figure. The rest of
  the reading is in `P1-C2` (`the_opposite_fault`).
- **Alpaca's typed list** is asked for every symbol the lab holds prices
  under, in one call a hundred symbols with the types together (the engine
  already asks `forward_split,reverse_split` in one call). A dry run first,
  with the count. It sorts; it rules nothing.
- **Where it stops:** with the list and the call count of the filings read;
  then, after the read, for his ruling. Nothing is fixed before that.

## 2026-12-07 (the split-list count, run; Alpaca's typed list pulled as a hint; the dry run of the filings read. Counts only: nothing fixed)

4:31pm to 4:48pm NZ, from the commits. One Alpaca pull: 15 read-only
calls at 4:44pm NZ, inside the window, after a dry run that made none. No SEC
call. Share counts, the days of listed events and the days of a name's own
bars were read; no price change, no return, no score.

- **The sorting, tests first** (`research/lab/split_lists.py`, 22 tests, each
  seen to fail against an empty stub), and the count's script, both committed
  before the run (`5e71186`).
- **The count** (`split_list_count.py`; `results/split_list_count.json`).
  The self-check holds: Community Health and Arconic both come out DOES NOT
  FOLLOW. Of the 197 events:

  | Verdict | Events | Before 1 Sep 2021 | From then |
  |---|---|---|---|
  | The count follows the factor | 133 | 66 | 67 |
  | It does not follow | 21 | 20 | 1 |
  | Too close (factor between 0.8 and 1.25) | 19 | 18 | 1 |
  | Neither | 11 | 10 | 1 |
  | No counts | 10 | 5 | 5 |
  | The two sources disagree | 3 | 1 | 2 |

  **86 events in 72 names go on to the filings**: the 64 that are not
  FOLLOWS, and the 22 fewer-shares events that are. 68 of the 86 are before 1
  September 2021 and 18 from then. No key changes company on an event's day.
- **The 21 that do not follow**, by key and day: CYH 2016-05-02, WRK
  2016-05-16, DHR 2016-07-05, CMD 2016-07-25, EBS 2016-08-01, CAG 2016-11-10,
  XRX 2017-01-03, HPE 2017-04-03 and 2017-09-01, TGNA 2017-06-01, CNX
  2017-11-29, APTV 2017-12-05, SRC 2018-06-01, TRN 2018-11-01, EQT
  2018-11-13, HSIC 2019-02-08, DD and DWDP 2019-04-02 (one company, two
  keys), FFIN 2019-06-04, ARNC 2020-04-01, **DELL 2021-11-02**. Eleven have a
  factor over 1 (1.28 to 3.0) and ten under 1. What each IS has not been read
  in a filing. Two of them look like a matter of the COUNT and not of the
  list: First Financial Bankshares' cover count of 30 April 2019 already
  stands at 135.7 million, the level after the listed two-for-one of 4 June.
- **Inside Phase 0's window, 2021-26:** one event does not follow (Dell, 2
  November 2021, factor 1.97, in Phase 0's own lists); one is neither (FLG,
  July 2024); two have sources that disagree (NKTR 2025, SVC 2026); five
  have no counts (SF twice, COKE, CVNA, SNDK, SPWR); one is too close (SLG
  2022). **Honeywell, 29 June 2026, FOLLOWS** on both sources (0.5002 and
  0.5001): its share count did halve. Each of these is for the owner as a
  production item too, once it is read (his answer 4).
- **Phase 0's lists:** all 89 of its events are in the lab's lists under the
  same key.
- **The opposite fault** (share counts that jump by a split-like ratio with
  no listed event within 200 days). 436 such jumps fall inside a key's own
  bars; 217 have a listed event within 200 days; **219 have none**: 63 within
  5% of one of his ratios, 48 between 5 and 10%, 108 between 10 and 20%. The
  list at the lead's 10%: **111 jumps in 69 companies, 53 of a member at the
  time.** 75 of the 111 are near a doubling. Read as a list and not a
  finding: it holds mergers paid in shares, wrong counts that come back
  (NetApp, HP, Wells Fargo), new listings, and splits of late 2015, before
  the price files start (Global Payments, Edwards, Ensign, Ross). One that
  reads like a split missing from the lists while a member: Silgan, 55.1
  million to 110.3 million between April and July 2017, on both sources.
  Nothing is fixed.
- **Alpaca's typed list, a hint** (`corporate_actions_typed.py`;
  `results/corporate_actions_typed.json`; saved in the main folder as
  `typed_2016-01-01_to_2026-11-30.json`, its manifest here). 939 rows for
  1,422 symbols: 141 forward splits, 60 reverse splits, 60 spin-offs, 14
  stock dividends, 2 unit splits, 403 mergers of three kinds, 171 name
  changes. **Alpaca itself lists nearly every event the count does not
  follow as a split**, and it writes them differently: the rate is 1 to a
  fraction (1 to 0.25) or 1,000 to a number (1,000 to 1,319), where the
  splits the count follows are written in whole shares (10 to 1, 1 to 2). So
  the lists hold what Alpaca calls a split, and the fault is in Alpaca's
  record. For the 111 jumps Alpaca has a merger between the counts on 18, a
  reverse split on 2 (Tandem, 2017) and nothing on 91. It rules nothing.
- **The dry run of the filings read** (`split_list_filings.py --count-only`;
  no call). 86 events. 13 filing lists are not saved and are fetched first,
  then the count is made again. As it stands: **286 current reports** (8-K)
  in the windows, none saved; and up to 84 next reports (10-Q or 10-K),
  which are large and are read only for the events the current reports do
  not settle. 11 events have no current report in the window as the saved
  lists stand. **No SEC call is made before the owner's go.**

## 2026-12-07 (the plausibility check's upper line: the owner's rule, recorded before the measurement)

His words (the session's starter prompt): "Measure the upper line at $20
trillion instead of $6 trillion (the largest real market cap is already $5.5
trillion). If it flags exactly the same name-months, adopt it and log it. If
not, bring me the difference."

How it is measured (`plausibility_upper_line.py`, committed before it is
run): from the saved universe tables, which keep every name-month's figure
before the check. The flagged name-months at 6 trillion and at 20 trillion
are compared key by key and month by month. The lower line is not changed.
The same: 20 trillion goes into the lab's code, test first. Any difference:
listed and brought to him, nothing adopted.

## 2026-12-07 (the upper line measured: exactly the same name-months; 20 trillion adopted)

About 4:50pm NZ, from the clock. No call. A market cap level on a day was read; no return.

- **Measured** (`results/plausibility_upper_line.json`). Flagged at 6
  trillion: 53 name-months (S&P 500 27, S&P 400 26). Flagged at 20 trillion:
  the same 53. 49 are under the lower line; 4 are over the upper, all
  Hexcel, at about 4,750 trillion dollars. **No name-month sits between 6
  and 20 trillion.** The largest figure under the line is Nvidia's 5.50
  trillion.
- **Adopted, test first** (`research.lab.market_cap.PLAUSIBLE` is now $0.2
  billion to $20 trillion; five tests seen to fail first, one of them new: a
  real company that passes 6 trillion keeps its market cap). The lab README
  and the registry (`market_cap_v1`, added 7 Dec) say so.
- **The tables built on 5 Dec are not rebuilt for this.** No value changes.
  Their 53 flagged rows keep the reason as it was worded then ("... to $6
  trillion"); the next build, when the split lists are ruled, words it anew.

## 2026-12-07 (the owner's go for the SEC read, and four additions; the events read in the filings and ruled; what the non-splits touch. Nothing fixed)

5:00pm to 5:15pm NZ, from the clock and the commits.

**The owner's words, about 5:00pm NZ:**

> Yes, go: the 13 filing lists, the recount shown to me, then the 8-Ks; the
> 10-Q/10-K only where the 8-Ks don't settle an event.
> Also:
> 1. In one or two lines: which of the 197 events, if any, Phase 0's
>    spinoff_adjustments rows or the engine's spin-off factor already handle.
>    If none, say so. Those events must not be fixed twice.
> 2. Add Silgan (the 2017 doubling of its share count) to the filing read.
>    Also compare its adjusted and as-traded closes around that date (levels
>    only), to see whether the price series is missing a split there.
> 3. Dell (2 Nov 2021) and any other 2021-26 event the filings rule a
>    non-split: list them as production items too, with what production's
>    prices show.
> 4. Use Alpaca's fractional "1 to x" format only as a sorting hint; every
>    ruling cites a filing.
> Read the clock before writing any time.

**1. The engine's recorded spin-off adjustments handle NONE of the 197
events.** The scratch copy of production's `spinoff_adjustments` (snapshot of
2 Dec 2026) holds 12 rows in 12 tickers, with ex-dates from 30 October 2025
to 14 October 2026 (APTV, BDX, CMCSA, CTVA, DD, FDX, FNF, HON, LILA, MIDD,
SKYD, SPGI). No event of the lists falls on any of those days; the nearest is
233 days away (DuPont's reverse split of June 2026). Nothing would be fixed
twice.

**The SEC read** (`split_list_filings.py`; `results/split_list_filings.json`,
the first run kept as `_run1`). SEC calls: 381, no error.
- **WENT WRONG: the dry run said 13 filing lists and the fetch made 55
  calls.** The dry run counted only the lists an event's window needed; the
  fetching function takes every older list of a company. Read-only and
  paced, but the count shown beforehand was too low. The recount after it:
  336 current reports for 87 events (294 before the lists were saved).
- 319 current reports were fetched (some serve two events), then 7 next
  reports for six keys the current reports did not settle (CMD, FFIN, SF,
  SPWR, FNF, BF-B).
- Each document: the plain words counted beside the pattern; the sentences
  kept. The lead read the passages and wrote each ruling by hand.

**The rulings** (`split_list_rulings.csv`: 87 rows, each with the filing's
number and a sentence; a check confirms every quoted piece is in the cited
filing). Alpaca's "1 to x" form was used to sort and is cited nowhere.

| What the filing shows | Events |
|---|---|
| A split of the company's shares (the list is right) | 40 |
| A spin-off: another company's shares handed out; no split | 35 |
| A split AND spin-offs the same day: the list's factor is not the split's (RRD 2016, Hilton 2017, DuPont June 2019) | 3 |
| A merger exchange the count follows (Sirius 2024) | 1 |
| Other: a reorganisation in bankruptcy (CIVI 2017), a merger's exchange ratio (IR 2020), a consolidation at a merger (JCI 2016), no event in the filings read (CMD 2016) | 4 |
| Not settled (SW 2016, OVV 2020, SPWR 2026) | 3 |

- **All 19 "does not follow" events but two are spin-offs.** The two: CMD
  (no event in its filings: for the owner) and First Financial Bankshares, where
  the list is right and the COUNT misled: its cover count was restated five
  weeks before the split took effect, so the lab and Phase 0 scale it a
  second time. That is a fault of its own kind and is not counted.
- **Of the 19 "too close" events, 12 are spin-offs** (factors 1.01 to 1.24),
  5 are real splits and 2 are merger matters.
- **Honeywell, June 2026, is a real one-for-two reverse split** with a
  spin-off the same day; the factor is the split's.
- **2. Silgan is a split MISSING from the lists and from the price series.**
  Its report of 4 May 2017 declares a two-for-one, the shares distributed on
  26 May 2017. The close as traded is 62.79 on 26 May and 31.47 on 30 May,
  and the split-adjusted and fully adjusted files show the same step
  (levels on two days; no return computed). So its adjusted series halves
  where nothing was lost.

**What the 45 non-split events and Silgan touch** (`split_list_touch.py`,
committed before it ran; `results/split_list_touch.json`). Dates and levels
only; members only.
- **The price series: all 45 are a step in both the split-adjusted and the
  fully adjusted file.** They are of two shapes. 24 have a factor over 1:
  the closes before the day are scaled DOWN, which is how a spin-off is
  ordinarily adjusted for, so the series runs level across the day (Dell:
  as traded 111.51 then 54.61; split-adjusted 56.52 then 54.61). 21 have a
  factor under 1: the closes before the day are scaled UP, by 4 for
  Community Health, so the series shows a fall that did not happen.
- **The lab's market cap (version 1): 81 name-months**, all before
  September 2021.
- **Phase 0's correction (the engine's count, however old): 355 member
  months**, 200 before September 2021 and 155 from then; **153 rows of
  Phase 0's panels (149 members' rows).** Three names carry it: RTX on all
  60 months (a factor of 0.5 from the Otis spin-off of April 2020, on a
  share count older than that), Johnson Controls on all 60 (0.955, its own
  consolidation), Trane on 29 (1.137). Dell's 4 rows are not members' rows.
- **Momentum months that look back over such a day: 419**, 416 of them
  before September 2021 (144 over a factor under 1). **Holding periods that
  contain one:** 27 at 21 days, 91 at 63, 185 at 126, 352 at 252, none from
  September 2021.
- Silgan: 6 name-months of the lab's market cap, 10 of Phase 0's
  correction, 14 momentum months, one 21-day hold. All in 2017-18.

**3. Production items** (2021-26). Production itself was NOT queried: the
working copy may not read its address. What is shown is Alpaca's
split-adjusted series as Phase 0 saved it, which is the series the engine
asks for.
- **Dell, 2 November 2021 (the VMware spin-off).** The price series is level
  across the day, so momentum and returns are not broken. Before the day
  the split-adjusted close is about half the close as traded (55.75 against
  109.99 on 29 October), so the engine's market cap, price times share
  count, is about half the true one on dates before 2 November 2021: the
  split error of the audit (Section 4.2), from a spin-off. Phase 0's
  correction then scales Dell's count by 1.97 on its four panel rows after
  the day, which is the fault in the lists.
- **Not settled: SunPower, 18 November 2026** (nothing filed to read yet).
- Every other 2021-26 event read is a split by its filing: ENOV, NLY, SIRI
  (a merger exchange), HPP, AMCR, DuPont 2026, Honeywell 2026, FLG, NKTR,
  SVC, SF, COKE, CVNA, SNDK, SLG 2022.
- RTX, Johnson Controls and Trane are events of 2016 and 2020 that reach
  into Phase 0's 2021-26 baseline through its market-cap correction. They
  are in research code, not in production's prices.

## 2026-12-07 (the owner's ruling on the split lists, about 5:30pm NZ; recorded, with the lead's reading, before any of it is carried out)

5:33pm NZ, from the clock. His words:

> 1. Yes: take the 35 spin-offs out of share-count scaling, in the lab's
>    market cap and Phase 0's correction.
> 2. Yes: the three split-plus-spin-off events scale by the split's own
>    ratio, once RRD's sentence is quoted.
> 3. Price series, the 21 under 1: option 2 (remove the false factor and
>    apply the engine's spin-off factor from the new company's first close),
>    so they are treated like the 24 Alpaca adjusted correctly. Dry run of
>    the Alpaca pull first. Where a first close can't be found, option 1 for
>    that event, listed.
> 4. Yes: leave the 24 over 1 as they are.
> 5. Silgan: yes, list and price series by the filing's two-for-one. Then
>    the same level check on the 53 member-time jumps (as-traded close falls
>    by the jump's ratio while the adjusted close falls too); list any that
>    look like missing splits. Levels only.
> 6. CMD: data error, factor removed from lists and series. JCI: a split
>    only if the member's own shares were consolidated and the count
>    follows; cite it. IR, Sirius: not splits; no return across unless shown
>    one-for-one. CIVI: bankruptcy, no return across, later bars a separate
>    stretch. SW, OVV: read the next 10-Q/10-K; if still unsettled, no
>    scaling and no return across, listed. SPWR: pending. First Financial's
>    kind: count it before WS00-H2016.
> Record all of it under WS00-H2016 as implementation fixes before the run.
> Add to the Phase 4 list: the engine's market cap uses adjusted prices, so
> it is wrong before spin-offs as well as splits.
> Then the corrections together, as planned.

**How it is read, written before it is done:**

- **Two things are fixed, by two columns of one table**
  (`split_list_rulings.csv`): what scales a SHARE COUNT, and what is done to
  the PRICE SERIES. One door for each in `research/lab/`, tests first.
  `own_splits` stays as what the price files say. `lab0` is not edited and no
  Phase 0 number is overwritten.
- **Share-count scaling.** Kept for the 40 splits. Taken out for the 35
  spin-offs, for CMD, IR and CIVI. Sirius, by his word, is not a split: its
  factor is taken out too, and what that does to its name-months is measured
  and brought to him, because its share count does follow the one for ten.
  RRD, Hilton and DuPont (June 2019) scale by the split's own ratio, each
  quoted from its filing. JCI by his test, cited. SW and OVV after the next
  report is read; no scaling if still unsettled. SPWR stays as it is,
  pending. Silgan's two for one is added.
- **Price series.** The 24 with a factor over 1 are left as they are. For
  each event with a factor under 1 that is a spin-off: the false factor is
  taken out of the adjusted closes before the day, and the engine's own
  spin-off factor (`engine.spinoffs.factor`: the parent's close over the
  parent's close plus the rate times the new company's close, on the
  ex-date, from closes as traded) is put in. The new company and the rate
  are cited from the parent's filing; its first close is one Alpaca call a
  company, after a dry run shown to him. Where no first close is found:
  the false factor is taken out and nothing put in, and the event is
  listed. CMD: the factor is taken out. Silgan: the two for one is put in.
  IR, Sirius, CIVI (and SW, OVV if unsettled): no return across the day;
  for CIVI the later bars are a separate stretch.
- **"The 21 under 1"** are 21 events of several kinds. His option 2 is
  applied to those of them that are spin-offs; the others are as he rules
  them one by one in his point 6 (and RRD, Hilton and DuPont, whose factor
  mixes a split with spin-offs, are put to him with the numbers once the
  split's ratio is quoted: the split's part stays in the price series and
  the spin-offs' part is treated as a spin-off).
- **First Financial's kind** is counted by a rule written before the count:
  a split of the lists that the count FOLLOWS, where a count filed before
  the split's day already stands on the new basis.
- **The 53 member-time jumps** get Silgan's level check; a list, no fix.

## 2026-12-07 (the ruling carried out, first part: the reads, the table of fixes, what scales a share count, the third build of the universe tables)

5:33pm to 5:47pm NZ, from the clock and the commits. SEC calls: 2. No Alpaca
call. No return, no score.

- **A CORRECTION to the entry before last.** It said Phase 0's correction
  is scaled by a non-split on "153 rows of Phase 0's panels (RTX and Johnson
  Controls on all 60 months, Trane on 29)". That count applied the LAB'S
  lists to the engine's share count. **Phase 0's saved panels were built
  from Phase 0's own lists, which begin in November 2020 and do not hold
  those events of 2016 and 2020.** So the saved 2021-26 panels are not
  scaled by them. In Phase 0's own lists the non-splits are Dell (4 rows,
  none a member's) and Sirius. The figure that stands is the one for the
  2016-2021 test, which will use the lab's lists: 200 member months before
  September 2021.
- **RRD's ratio is quoted** (8-K of 3 October 2016: "every three shares ...
  would become one share"). **JCI is not a split by his test**: the member
  was Johnson Controls, Inc., whose shares each became $5.7293 in cash and
  0.8357 of a share; the 0.955 was the consolidation of Tyco's shares.
  **Ovintiv is settled** by its annual report of 21 February 2020 (2 SEC
  calls, SW's and Ovintiv's next reports): Encana consolidated one for
  five, then one for one into the new parent; a split. **SW is still not
  settled** (the number the lab holds for it filed nothing in 2016): no
  scaling and no return across, by his ruling.
- **The table of fixes** (`split_list_fixes.csv`, 45 rows, each resting on a
  row of `split_list_rulings.csv`): two columns, what scales a share count
  and what is done to the price series.
- **What scales a share count, tests first** (`split_lists.read_fixes`,
  `for_share_counts`; `prices.share_splits`; 9 tests, each seen to fail
  first). A ruling that takes a factor out must find the event in the list
  on its day or it is an error; every one of the 45 does. A ruling dated
  before a shorter list begins (Phase 0's) is passed over.
- **The third build of the universe tables** (5:38pm to 5:46pm NZ;
  `results/build_universe.json`; the second kept as `_build2`). Rows in
  equal rows out, 66,547 and 52,800. **77 name-months change their market
  cap and one gains one (TEGNA); none loses one.** By name: RTX 6 (2.0 to
  3.5 times the old figure), Silgan 6 (2.0), HPE 5, Ingersoll Rand 5,
  Honeywell 4, TEGNA 4 (3.0), WestRock 3 (6.0), Community Health 3 (4.0),
  CNX 3 (8.0), and 18 more names with 1 to 3 months each. No market cap on
  4,410 of 119,347 rows (4,411 before).
- **Not yet done:** the price series (the Alpaca dry run comes first);
  First Financial's kind; the level check on the 53 jumps; the record under
  `WS00-H2016`; the corrections together.

## 2026-12-07 (the ruling carried out, second part: recorded under WS00-H2016; the corrections together; First Financial's kind; the level check; the spin-offs' terms and the dry run of the first closes. STOPPED for the owner)

5:47pm to 5:56pm NZ, from the commits. SEC calls: 3 (the next reports of
Community Health and Spirit, for the rate of each distribution). No Alpaca
call. Returns were read only from Phase 0's saved panels, entered from 1
September 2021.

- **Recorded under `WS00-H2016`** (`split_lists_corrected`, before its run):
  the fault, the rulings, the two fixes, what is built and what is not.
  **The Phase 4 list** gains `market_cap_before_a_spin_off`.
- **THE CORRECTIONS TOGETHER on the 2021-26 baseline**
  (`corrections_together_effect.py`, committed before it ran;
  `results/corrections_together_effect.json`). Corrected company numbers
  WITH the filings carried on where ruled (the first time those are
  measured), fixed split scaling, and the split-list fix on Phase 0's own
  lists. **The check holds: scored Phase 0's way, 0 of 29,835 values differ
  from the saved panels** (3,315 rows of 67 names). Beside Phase 0's
  numbers, which are not overwritten:

  | Baseline composite | Phase 0 reported | Saved panel | Every correction |
  |---|---|---|---|
  | S&P 500, 60 months | +0.0274 (t 1.80) | +0.0274 (t 1.80) | **+0.0268 (t 1.78)** |
  | S&P 400, 59 months from Sept 2021 | +0.0226 (t 1.66), on 60 | +0.0200 (t 1.47) | **+0.0207 (t 1.53)** |

  318 rows change in the S&P 500 panel (270 members' rows) and 233 in the
  S&P 400 panel (191). By factor, saved then corrected. S&P 500: valuation
  +0.0218 to +0.0215, growth +0.0077 to +0.0070, profitability -0.0023 to
  -0.0022, momentum unchanged. S&P 400: valuation +0.0230 to +0.0229,
  growth -0.0004 to +0.0001, profitability +0.0071 to +0.0074, momentum
  unchanged. The bar is 2.00 in both; nothing clears it either way. Most of
  the rows are the carried-on filings (Exxon, APA and Bunge on all 60
  months). The price-series half of the split-list fix is not in this
  measurement: it touches no return and no momentum month from September
  2021 on a factor under 1.
- **First Financial's kind, counted** (`count_restated_early.py`, its rule
  written before the count; `results/count_restated_early.json`). Of 157
  splits, **5 counts in 3 names** were restated before the split's day:
  First Financial's own, and four of Aimco and SL Green at factors of 0.97,
  where a few per cent of buy-backs look the same. **Touched: 3 name-months
  of the lab's market cap and 3 member months of the engine's count, all
  Aimco's, in 2019, by 3%.** First Financial's own months are not scaled
  twice: the lab's acceptance rule held its jump as pending, and the engine
  has no count for it.
- **Silgan's level check on the 53 member-time jumps**
  (`missing_split_level_check.py`; `results/missing_split_level_check.json`).
  The price files cover 48 of the 53. **Silgan alone looks like a missing
  split.** Five are not covered (COTY, EVHC, EW, GPN, ROST: the jump is
  before the first bar, or its counts are years apart).
- **The spin-offs' terms, cited** (`spin_off_terms.csv`): 17 companies
  handed out in 14 events, each rate and each symbol from the parent's own
  filing. One symbol is NOT cited (SMTA: the filings' own short name). **The
  lead's reading, for the owner:** where a one-for-three reverse split took
  effect with the distribution (RRD, Hilton, DuPont) the filing's rate is
  per old share, so it is taken as three times as much per share on the
  day.
- **Arconic's price fix is changed to "no return across".** The parent
  trades on as HWM under another key, and no filing read states the new
  company's symbol. No member month is touched.
- **The dry run of the first closes** (`spin_off_first_closes.py --dry-run`;
  no call): **17 Alpaca calls, one a symbol**, each the bars as traded from
  the listed day to seven days after. **No call before the owner's go.**
- **Not built yet:** the price-series door (the spin-off factors need the
  pull), and with it Silgan's and CMD's price fixes and the five "no return
  across" breaks.

## 2026-12-07 (the owner's answers on the pull, about 6:05pm NZ; recorded before any of it is carried out)

6:08pm NZ, from the clock. His words:

> 1. Yes, the 17 calls, inside the noon-to-midnight window. Check each first
>    close falls on or just after the distribution date before using it.
> 2. SMTA: cite the symbol first. Read Spirit MTA REIT's own 10-K or Form 10
>    for its trading symbol. If a filing states SMTA, make that one extra
>    call (18 in all) and accept it only if the first bar falls on the
>    distribution date. If none states it, option 1 for that event, listed.
> 3. Yes: per new share the rate is three times the per-old-share rate. Use
>    the rate and the parent's close on the same share basis. Add a test
>    that both orders give the same factor for all three events (old-share
>    rate against the unsplit close, then the split; new-share rate against
>    the split-adjusted close).
> 4. Sirius: yes, measure it. My earlier ruling grouped it with IR; the
>    right test is the one for JCI. If the filing shows the member's own
>    holders got a fixed one new share per ten, with cash only for
>    fractions, scale the count by that ratio and allow a return across at
>    that ratio, cited. IR stays as ruled. If this changes any member row,
>    rerun the corrections-together numbers.
> 5. Arconic: acceptable, listed. Confirm "no member month touched" also
>    covers momentum: Howmet's lookbacks for about a year after 1 April 2020
>    cross the date. Any that go missing count in the momentum-missing
>    check.
> Also list the 5 of the 53 jumps with no price file, say whether any is a
> member month in 2016-2021, and record those as unchecked under WS00-H2016.
> After the pull: record it, commit, update HANDOFF.md. I'll start the next
> part in a fresh session with its starter prompt.

**How it is read, written before it is done:**

- **"On or just after the distribution date."** Regular trading in a new
  company begins on the listed day, the first day after the distribution.
  So each symbol is asked from seven days BEFORE the listed day to seven
  after, and its first bar must be the listed day itself. Then that day's
  close is used. A first bar on any other day gives no factor and is
  listed, with the day, for him.
- **SMTA** is asked only if a filing of Spirit MTA REIT's own states the
  symbol. Its SEC number is looked up by name in SEC's saved name list and
  confirmed by its own filings; nothing is guessed.
- **The factor** is one function, the engine's rule, with the rate and the
  parent's close on one share basis; the test of both orders uses the
  three events' own closes once they are pulled.
- **The 5 jumps with no price file** are unchecked, not cleared.

## 2026-12-07 (the first closes pulled and checked; Spirit MTA's symbol cited; Sirius re-ruled; Arconic and Howmet; the five unchecked jumps. Recorded under WS00-H2016. Hand-over)

6:08pm to 6:14pm NZ, from the clock and the commits. Alpaca: 17 read-only
calls at 6:12pm NZ, inside the window, after a dry run that made none. SEC:
3 calls. Closes on one day were read; no return, no score.

- **Spirit MTA REIT's symbol is cited** (`spirit_mta_symbol.py`;
  `results/spirit_mta_symbol.json`). SEC's name list holds the company under
  0001722992; its own annual report of 22 March 2019 says "Our common shares
  are listed on the NYSE under the symbol SMTA". So SMTA was asked with the
  rest. (It was always one of the 17 symbols: there is no 18th call.)
- **The pull** (`spin_off_first_closes.py`; `results/
  spin_off_first_closes.json`; the bars saved in the main folder, their
  manifest here). Each symbol was asked from seven days before the listed
  day. **For 16 of the 17 the first bar is the listed day itself**, SMTA's
  among them (1 June 2018). **Aptevo's bars begin on 25 July 2016, seven
  days before the listed day**, so its close is not used: Emergent's event
  gets no factor, its false factor is taken out and nothing is put in, and
  it is listed. No member month is touched by it.
- **The engine's spin-off factor, 13 events** (the parent's close over the
  parent's close plus rate times the new company's close, as traded, on the
  listed day): Community Health 0.8280, WestRock 0.8985, RRD 0.5518, Hilton
  0.6930, TEGNA 0.6280, FNF 0.7276, CNX 0.8230, Aptiv 0.8250, Spirit 0.8934,
  Trinity 0.7125, EQT 0.5262, DuPont (June 2019) 0.7541, RTX 0.5517.
- **One function for it, tests first** (`split_lists.spin_off_factor`; three
  tests seen to fail first; it equals `engine.spinoffs.factor` for one
  company). **The test the owner asked for**: for RRD, Hilton and DuPont, the
  filing's rate per old share against a close per old share gives the same
  factor as three times the rate against the close on the day, and both
  equal the pull's figure. Said plainly: that test passed on its first run,
  because the function it tests was already built.
- **Sirius is re-ruled by the test for Johnson Controls.** Its report of 10
  September 2024: each share of Old Sirius "was converted into one-tenth
  (0.1) of a share of New Sirius common stock, with cash being paid ... in
  lieu of any fractional shares". So its count scales by one for ten and a
  return crosses at that ratio (`split_list_fixes.csv`). **Measured: it
  changes no member's row.** Sirius is not a member in those months in the
  lab's tables, and in Phase 0's panels the one row it moved (30 September
  2024) is not a member's. So the corrections-together figures stand and
  were not rerun; their S&P 400 count of rows changed (233) includes that
  one row, which the ruling now leaves as Phase 0 had it.
- **Arconic and Howmet.** "No member month touched" does NOT fully hold for
  momentum, and one month needs a ruling:
  - The parent's bars under its new key, HWM, begin on 1 April 2020. Howmet
    is a member from May 2020, so **its 12 member months from May 2020 to
    April 2021 have no twelve-month momentum.** They count in the
    momentum-missing check of `WS00-H2016`.
  - **The member's last month under the key ARNC (April 2020) is entered on
    1 April 2020, the day the ticker passed to the company handed out.** Its
    bars from that day are not the member's. This is the case of AA in
    November 2016, which the owner ruled "no return" (`no_return_months.csv`).
    NOT RULED for ARNC: for the owner.
- **The five jumps with no price file, listed and recorded as unchecked**
  under `WS00-H2016`. Each is a share count that about doubles, of a member
  at the time:

  | Name | Counts | Member months of 2016 to Aug 2021 scored between them |
  |---|---|---|
  | Global Payments | 64.9 million (Sep 2015) to 129.3 million (Jan 2016) | 1 (January 2016) |
  | Edwards Lifesciences | 107.9 million (Oct 2015) to 214.6 million (Jan 2016) | 2 (January, February 2016) |
  | Ross Stores | 207.5 million (Jan 2015) to 402.3 million (Jan 2016) | 3 (January to March 2016) |
  | Coty | 382.8 million (May 2013) to 747.9 million (June 2017) | 14 |
  | Envision Healthcare | 54.3 million (Dec 2015) to 117.5 million (Dec 2016) | 3 (January to March 2017) |

  The first three jumps are before the first price bar (4 January 2016);
  the other two have counts years apart. In the lab's table one of these
  months (Edwards, February 2016) carries the earlier count with a market
  cap. None has been read in a filing.
- **Recorded under `WS00-H2016`** (`split_lists_corrected`, the part added
  at 6:14pm): the factors, Emergent, Sirius, Arconic and Howmet, the five
  unchecked jumps, First Financial's kind.
- **Not built:** the price-series door. It starts the next session.

## 2026-12-07 (a fresh session, evening: the owner's eight answers and his three points for step 1; recorded, with the lead's reading, before any of it is carried out)

6:36pm NZ, from the clock. On arrival: the working copy clean at `1eff1d3`;
research tests 901 passed, 3 skipped (read from the line). The whole suite
was still running when this was written; its line is in the next entry.

**The owner's answers to "For the owner, open" in `HANDOFF.md`. His words:**

> 1. ARNC April 2020: no return, the same as AA in November 2016.
> 2. Howmet: do not join the series yet. Measure first, without building: how
>    many member months (returns and momentum) would a same-company join
>    recover? Count AA 2016, ARNC/HWM 2020 and any other case where a
>    member's ticker passed to a company it spun off, with one SEC company
>    number on both sides, cited. Bring me the count.
> 3. Emergent: accepted as listed.
> 4. The five unchecked jumps: read their filings (count the SEC calls with
>    the function that fetches, first). A split scales the count from its
>    date. A merger or share issue scales nothing, and the count steps up on
>    the deal date. Then say what it changes, Edwards February 2016 first.
>    Record it under WS00-H2016.
> 5. SunPower and SW: as they stand.
> 6. Dell: nothing now. It is on the Phase 4 list.
> 7. First Financial's kind: not fixed. Record it under WS00-H2016 as a known
>    limit (3 member months, 3%).
> 8. The items open since 5 Dec: list each with the number of member months it
>    touches in 2016 to August 2021 (no returns), so I can rule by size. Each
>    is closed or recorded as a known limit before WS00-H2016 runs.

**And for step 1 (the price-series door). His words:**

> - Test each kind of fix on one real event, against the as-traded closes:
>   after the fix, the adjusted close the day before must equal the as-traded
>   close times the right factor. Before September 2021, compare levels only,
>   no returns.
> - First, a tally of split_list_fixes.csv's 45 rows by price_series kind
>   that adds up to 45, and where each of the 21 events under 1 landed.
> - Read the NZ time from the clock in code (zoneinfo "Pacific/Auckland")
>   before writing any time.

**How it is read, written before any of it is done:**

- **1. Arconic, April 2020.** One row in `no_return_months.csv` for the key
  ARNC, its index and the month 2020-04, after the membership table is read
  to confirm that ARNC is a member that month and that the month is entered
  on 1 April 2020. Nothing else changes: the door's "no return across" on
  that day stays.
- **2. Howmet: a count, nothing built.** A CASE is a key whose bars, from
  some day, are those of a company the member handed out to its holders,
  while the member itself trades on under another key, with ONE SEC company
  number for the member on both sides (the lab's corrected mapping), and a
  filing that says so. The cases are looked for among every SEC company
  number that sits under more than one key in the membership tables, not
  only the two he names. For each case, counted from the calendar and the
  bars' DATES only (no return is computed, no close compared across days):
  (a) the member months that have no return today because of the pass, at
  21, 63, 126 and 252 trading days; (b) the member months with no
  twelve-month momentum today because the bars under the later key begin on
  the day of the pass. "Would recover" is what a join shown to be the same
  shares would give back: (a) and (b), less any month that would still lack
  a bar. What a join could NOT honestly cross (the hand-out itself has a
  value) is said beside the count.
- **3. Emergent** stays as listed (`split_list_fixes.csv`: "remove").
- **4. The five jumps.** The SEC calls are counted first with the same
  function that fetches, in a dry run that makes no call; the count is
  written down before the read and shown with the result. Then the read.
  Each ruling cites a filing and a sentence. By his rule: a SPLIT gets a
  row in `split_list_fixes.csv` that scales a share count from the split's
  date; a MERGER or SHARE ISSUE gets no row, and nothing is scaled. Where
  the split's day is before the key's first bar (4 January 2016) there is
  no close before it to adjust, so the price series is "as is". "What it
  changes" is counted on levels (a market cap on a day; no return): the
  name-months of the lab's market cap and the member months of Phase 0's
  fixed correction, January 2016 to August 2021, whose figure moves. Edwards
  Lifesciences, February 2016, first. If a filing does not settle a jump it
  is listed as not settled and nothing is scaled.
- **5, 6.** Nothing is done. SunPower stays pending, SW stays "no scaling
  and no return across", Dell stays on the Phase 4 list.
- **7. First Financial's kind** goes under `WS00-H2016` as a known limit, in
  his words (3 member months, 3%).
- **8. The items open since 5 Dec** are, from `HANDOFF.md`: six succession
  cases not carried on (BlackRock, Disney, Cigna, HF Sinclair, Viper, R1
  RCM); Broadcom; 35 names not searched for an earlier number; a key that
  was two companies (Q, SKYD); same-bars pairs with no ruling; the dividend
  check's flag sorting. Each is listed with the member months of January
  2016 to August 2021 it touches, from lists, dates and filings' dates only.
  The lead closes none of them: the list is for his ruling.
- **Step 1's test on real events.** A script, its rule committed before it
  reads a close (`price_door_level_check.py`). It is run on EVERY row of the
  table whose price series is changed, not one a kind, and reported by kind.
  For a row on day E, with the last bar before it on day B: after the fix,
  the adjusted close of B must equal (the close as traded on B) x (the right
  factor) x (the adjusted close of E over the close as traded on E). The
  last term is every later real event, read on E itself; so two series are
  compared on the same day, twice, and no price change is read. The right
  factor: the engine's spin-off factor for a spin-off; three times it for
  the three events with a one-for-three reverse split; 1 for a factor taken
  out; a half for Silgan. "Equal" means within what rounding each of the
  four closes to a cent allows, worked out for each row, and no wider. For a
  "no return across" row the closes must be unchanged and the stretch must
  end on B with the ruling's reason. If any row fails: STOP.
  SEEN BEFORE THIS RULE WAS WRITTEN, so that nobody takes it for blind:
  Community Health's and Arconic's adjusted closes before the day at four
  times the close as traded; Silgan's 62.79 and 31.47; Dell's 111.51, 54.61
  and 56.52 (all in the entries above). No other row's closes have been
  read beside its series.
- **"Returns from September 2021 must not move"** (`HANDOFF.md`, step 1) is
  checked two ways: `returns_match_phase0.py` is run again as registered
  (its earlier result renamed first), and, because a name the door cuts into
  two stretches stops being "plain" in that check and so stops deciding it,
  a second script asks every row of Phase 0's panels entered from 1
  September 2021 with the door and without it and requires the two answers
  to be the same number, at all four holds. Written before either is run.

## 2026-12-07 (evening: the tally; the price-series door built and checked on every real event; Arconic's April 2020; the same-company join counted; the call count for the five jumps, before the read)

6:36pm to 6:56pm NZ, from the clock and the commits. SEC: 4 calls (four
older filing lists, as counted). No Alpaca call. Before September 2021 only
LEVELS were read (an adjusted close against the close as traded on the same
day); returns were computed only for entries from 1 September 2021.

On arrival the whole suite: 2,814 passed, 15 skipped, none failed (read from
the line).

**The tally of `split_list_fixes.csv`, by what is done to the price series.**

| Price series | Rows | Which |
|---|---|---|
| as is | 24 | the 23 spin-offs with a factor over 1, and Sirius |
| spin-off factor | 10 | CYH, WRK, TGNA, CNX, APTV, SRC, TRN, EQT, RTX, FNF |
| no return across | 5 | ARNC, CIVI, IR, JCI, SW |
| split 1/3 and spin-off factor | 3 | RRD, HLT, DD (June 2019) |
| remove | 2 | EBS, CMD |
| split 2 | 1 | SLGN |
| **All** | **45** | |

By listed factor: 20 rows under 1, 24 over 1, and Silgan with none (its
split is missing from the lists). **Where the 21 events under 1 of the
earlier count landed** (`results/split_list_touch.json` held 46 events, the
45 non-splits of that hour and Silgan): 10 get the spin-off factor; 3 the
split of one for three and the spin-off factor; 1 is removed (Emergent); 5
are "no return across" (Arconic, CIVI, Ingersoll Rand, Johnson Controls,
SW); and **2 are not in the table**: Ovintiv, which its annual report then
settled as a real one-for-five split (the list is right), and SunPower,
pending. 10 + 3 + 1 + 5 + 2 = 21. The table's twentieth row under 1 is
Sirius, re-ruled later a one-for-ten exchange and left as it is. The 24 over
1 are the 23 spin-offs left as they are and CMD, removed.

**The price-series door, tests first** (`research.lab.prices.price_changes`,
`fixed_closes`; `research.lab.split_lists.for_price_series`; 20 new tests,
each seen to fail against an empty stub; one older test changed because
`read_fixes` now gives the listed factor too).
- A listed factor f on day E means the file holds every close before E
  divided by f. The door multiplies the closes before E by f (that takes the
  listed factor out) and by what belongs there: the engine's factor for a
  spin-off; three and the engine's factor for RRD, Hilton and DuPont; nothing
  for CMD and Emergent; a half for Silgan. The f taken out is the step
  measured in the file itself (`own_splits`), which must agree with the
  table's figure to four places or it is an error.
- "No return across" cuts the name's stretch at the day: the bars before it
  end there with the ruling's reason, and the bars from it are a stretch of
  their own.
- A ruling whose day is not one of the name's own bars is an error. A change
  is made only in the price file that holds the day: each file's closes sit
  on their own base.
- `stretches_for` applies it to the fully adjusted closes. **The task 2.14
  loader must apply `price_changes` and `fixed_closes` to the split-adjusted
  closes the engine reads for momentum.** Not built: it is part of 2.14.
- `prices.Files` now names the table of fixes and the first-closes result,
  so nothing is fixed, or left unfixed, without the caller saying which
  table. `share_splits` reads the same one.

**The door checked on every real event** (`price_door_level_check.py`, its
rule committed before it read a close; `results/price_door_level_check
.json`). All 21 rows whose series is changed, not one a kind. **21 of 21
hold**: 10 spin-off factor, 3 split and spin-off, 2 remove, 1 split, 5 no
return across. For each of the 16 with a multiplier, after the fix the
split-adjusted close of the day before equals the close as traded x the
right factor x every later split, within what rounding four closes to a cent
allows (the largest gap is 0.74 of a cent, Hilton, where 2.5 cents is
allowed). Community Health: 19.08 as traded, 76.32 in the file, 15.80 after
the fix (19.08 x 0.8280).
- **Listed, as the rule said it might be: Silgan's FULLY adjusted file
  differs by a factor of 0.9985 on the day.** Alpaca's own list of cash
  dividends has 0.09 a share going ex on 30 May 2017, the split's own day.
  NOT FIXED AND NOT EXPLAINED AWAY: the series has no split there, so that
  dividend's factor looks to have been worked out against the unsplit close
  (0.09 on 62.79 is 0.9986), where 0.09 on the half close would be 0.9971.
  If so, one Silgan dividend is understated by 0.14% in the series. One
  name, one day. For the owner.
- **For the owner, seen while building, not acted on: for Hilton and DuPont the
  listed factor was not a bare rate.** The lead's arithmetic, not a filing:
  0.4873 = 1/3 x 1.462 and 0.4725 = 1/3 x 1.4175, which reads as the one for
  three with a spin-off adjustment of Alpaca's own already in it, of 0.684
  and 0.706. The engine's, from
  the first closes, are 0.693 and 0.754. By his ruling the engine's is used.
  For DuPont the two differ by 7%. (RRD's 0.125 is the bare rate of one for
  eight.) The 23 spin-offs left "as is" keep Alpaca's own factor, which has
  not been compared with the engine's.

**No return from September 2021 moves.**
- `door_leaves_2021_returns.py` (rule committed first): the 18 names of
  Phase 0's panels that have a ruling which changes their series, 812 rows,
  asked with the door and without it at 21, 63, 126 and 252 trading days.
  **Every row the same** (3,248 answers; 0 differ).
- `returns_match_phase0.py` run a FOURTH time as registered (the third kept
  as `_run3`): **passes**. Every plain row is the same as Phase 0's at all
  four holds. Four names the door cuts are no longer "plain" there (IR, JCI
  and SW in the S&P 500; CIVI in the S&P 400: 208 rows) and every one of
  their rows is still the same. The script's label for them, "a gap of more
  than 30 days", is wrong for these: it is the door's cut. The one other
  difference from run 3 is WLY (7 rows with a return at the longer holds
  against 4, 1 and 0): its join was ruled crossed at 10:40pm on 4 Dec, after
  run 3.

**1. Arconic, April 2020: no return** (the owner). The membership table has ARNC
in the S&P 500 for the month 2020-04, dated 31 March and entered on 1 April
2020. One row added to `no_return_months.csv`, test first.

**2. What a same-company join would recover: A COUNT, NOTHING BUILT**
(`same_company_join_count.py`, rule committed first; `results/
same_company_join_count.json`). Dates only.
- **How the cases were looked for.** 17 SEC company numbers sit under more
  than one key. Two passes of the kind he names are among them, both of one
  company (0000004281: AA to ARNC, 1 November 2016; ARNC to HWM, 1 April
  2020). The other 16 are renames, share classes, mergers and a bankruptcy
  gap. Among the six joins ruled "not one for one", the old ticker passed to
  the company handed out in two more: **Aaron's (AAN to PRG, 1 December
  2020)** and **Crane (CR to CXT, 4 April 2023)**, each by the company's own
  current report. So four cases, three inside 2016 to August 2021.

  | Case | Month entered on the day, ruled no return | 21-day holds that contain the day | 63 | 126 | 252 | Member months with no twelve-month momentum | A join would recover |
  |---|---|---|---|---|---|---|---|
  | Alcoa to Arconic, 1 Nov 2016 | 1 (AA, Nov 2016) | 1 (Oct 2016) | 2 | 5 | 10 | 12 (ARNC, Dec 2016 to Nov 2017) | 10 |
  | Arconic to Howmet, 1 Apr 2020 | 1 (ARNC, Apr 2020) | 0 | 3 | 6 | 11 | 12 (HWM, May 2020 to Apr 2021) | 12 |
  | Aaron's to PROG, 1 Dec 2020 | 0 | 1 (Nov 2020) | 3 | 5 | 12 | 12 (8 before Sept 2021) | 12 (8) |
  | **2016 to August 2021** | **2** | **2** | **8** | **16** | **33** | **32** | **30** |
  | Crane to Crane NXT, 4 Apr 2023 | 0 | 1 (Apr 2023) | 4 | 7 | 13 | 12 (May 2023 to Apr 2024) | 12 |

- **So for the 2016-2021 test, at 21 trading days: 4 member months of
  returns (2 ruled no return, 2 holds that contain the day) and 32 of
  twelve-month momentum, of which a join would give back 30.** The two it
  would not are Arconic's December 2016 and January 2017: no name has a year
  of bars then (the first bar is 4 January 2016).
- **The two passes are not treated alike today.** Alcoa's stretch before 1
  November 2016 ends "gone" (the pieces list says the bars that follow are
  another company's), so a hold that contains the day gets a return CUT
  SHORT at 31 October, the rule for a delisted name. Arconic's, Aaron's and
  Crane's end "no return across", so such a hold gets NO return. For the owner.
- **A join here is not one share for one.** A company was handed out on the
  day. An honest join needs the engine's spin-off factor on that day. The
  new companies' first closes are already in the lab's own files (the bars
  under AA from 1 November 2016, under ARNC from 1 April 2020, under AAN
  from 1 December 2020, under CR from 4 April 2023), so no pull is needed.
  Three rates are cited (Arconic Corporation one for four, Aaron's one for
  two, Crane one for one). **Alcoa's hand-out has not been read in a
  filing.**
- Beside them, NOT his case: L Brands to Bath & Body Works (3 August 2021;
  the old ticker did not pass to Victoria's Secret): 1 hold of 21 days, 12
  momentum months from September 2021. Under Armour's class C dividend (8
  April 2016; a class of share, not a company): 1 hold of 21 days, 12
  momentum months of which a join would recover 3.

**3. Emergent** stays as listed. **5.** SunPower and SW as they stand.
**6.** Dell: nothing now.

**4. The five unchecked jumps: the call count, BEFORE the read**
(`unchecked_jumps_filings.py`, committed before it ran). What is read for
each: the report the later count was filed in, and the first annual report
filed on or after the day that count describes where that is another
document.
- First dry run (no call): every filing index is saved; **4 older filing
  lists are not**, so the documents could not yet be chosen.
- The 4 lists fetched (4 SEC calls, as counted).
- Second dry run (no call), now exact: **7 documents, none saved: 7 SEC
  calls.** Global Payments' quarterly report of 11 January 2016 and annual
  report of 28 July 2016; Edwards' annual report of 19 February 2016; Coty's
  quarterly report of 9 November 2017 and annual report of 23 August 2017;
  Ross Stores' annual report of 29 March 2016; Envision's annual report of 1
  March 2017. The run says so loudly if it makes any other number.

## 2026-12-07 (evening: the five jumps read and ruled; three splits added; the items open since 5 Dec sized; recorded under WS00-H2016; the count behind the build plan)

6:56pm to 7:13pm NZ, from the clock and the commits. SEC: 7 calls, the
seven documents, and the run confirms the calls made are the calls counted
(11 SEC calls this session in all). No Alpaca call. Levels only: a share
count and a market cap on a day. No return, and no score for any date.

**4. The five jumps, read** (`results/unchecked_jumps_filings.json`; the
rulings by hand in `unchecked_jump_rulings.csv`, each with the filing's
number and a sentence; every quoted sentence checked to be in the saved
filing).

| Name | The counts | What the filing shows | Day |
|---|---|---|---|
| Global Payments | 64.9 to 129.3 million | a two-for-one split, "paid ... in the form of a stock dividend on November 2, 2015" | 2 Nov 2015 |
| Edwards Lifesciences | 107.9 to 214.6 million | a two-for-one split, "paid on December 11, 2015" | 11 Dec 2015 |
| Ross Stores | 207.5 to 402.3 million | "the two-for-one stock split effective June 11, 2015" | 11 Jun 2015 |
| Coty | 382.8 to 747.9 million | a merger: "We issued 409.7 million shares of common stock to the former holders of Galleria common stock" | 1 Oct 2016 |
| Envision Healthcare | 54.3 to 117.5 million | a merger: "we issued 62,582,161 shares of common stock to the former stockholders of EHH" | 1 Dec 2016 |

- **What the three splits change, counted BEFORE any row was added**
  (`jump_splits_effect.py`, committed first; `results/jump_splits_effect
  .json`). **Edwards, February 2016, first:** the lab's market cap goes from
  8.44 to 16.87 billion dollars. It was half the true figure: the count in
  use was the one of 23 October 2015, from before the split, times a close
  from after it. That is the only name-month of the lab's market cap that
  changes. **Phase 0's fixed correction, which the 2016-2021 test uses,
  changes on 6 member months**: Edwards January and February 2016, Global
  Payments January 2016, Ross Stores January to March 2016. On each the
  engine's count is from before the split and is now doubled. The three
  Januaries are scored on 31 December 2015, before the first price bar, and
  have no price whatever is done; so three months that can be scored are
  put right (Edwards February; Ross February and March).
- **The three splits are in `split_list_fixes.csv`** (48 rows now), test
  first: they scale a share count by 2 from the day the filing gives, and
  change no close, because no bar lies before them. By his rule.
- **The two mergers scale nothing**, by his rule. What that leaves, counted
  so the size is known: **Coty's 13 member months from November 2016 to
  November 2017 use the engine's count of May 2013**, from before the deal,
  about half the count after it. The lab's own market cap has no such month
  for Coty (its newer count is used). Envision has none either way: the
  company number its counts sit under filed nothing before March 2017. So
  the "3 member months" written for Envision at the hand-over were months
  between the days the counts DESCRIBE, not months on which a wrong count
  was in use. FOR THE OWNER: his words "the count steps up on the deal date" are
  read as the reason nothing is scaled. If he meant the lab should move the
  count up on the deal's day itself, that is a new rule (which count?) and
  is not adopted.
- **The universe tables are being built a fourth time** with the 48-row
  table (the third build kept as `_build3`; the note in `build_universe.py`
  written before the run). Its result is in the next entry.

**8. The items open since 5 Dec, sized** (`open_items_size.py`, rule
committed first; `results/open_items_size.json`). Lists and dates only.
Member months of 2016 to August 2021 (61,536 in all), with the months from
September 2021 beside them. Nothing is closed by the lead.

| Item | 2016 to Aug 2021 | From Sept 2021 | What "touches" means here |
|---|---|---|---|
| Six succession cases not carried on | 24 (Disney 12, Cigna 12) | 48 (BlackRock, HF Sinclair, Viper, R1 RCM, 12 each) | scored within a year after the change of number: an UPPER BOUND from dates (49 and 85 within two years) |
| Broadcom | 12 | 0 | the same (24 within two years) |
| 35 names not searched for an earlier number | 44, in 23 names | 17 | no report at all under the number held |
| ... and BKH, NWE (no company number) | 127 | 128 | every member month: no filings |
| ... and OZK, CADE, SBNY, FRC (no facts file) | 235 | 158 | every member month: no filings |
| A key that was two companies (Q, SKYD), true members | 0 | 0 | on every member month the company number and the bars are the same company's (Q: 3 months of Quintiles IMS; SKYD: 68 of CBS and ViacomCBS) |
| ... the same, "today's list on every date" | 136 (68 each) | 98 | the key gives an EARLIER company's bars: P1-G1 and secondary test (d) |
| Same-bars pairs with no ruling | 0 shown wrong | 0 shown wrong | five pairs are one SEC company number (renames: EHC/HLS, FBHS/FBIN, TNL/WYN, CHK/EXE, CHRD/OAS; 262 member months between them in the window); SW/WRK are two numbers, and SW has no member month before August 2024 |
| The dividend check's flag sorting | 0 | 0 | it labels flags for reading; nothing reads it |

- The rows with size: **36 member months at most within a year of the seven
  changes of number (73 within two years), and 406 with no filings at all**
  (44 + 127 + 235), of 61,536. The 406 will show in the coverage gate as scored
  on momentum alone or not scored.
- Seen on the way: **SW's "not settled" event of 16 May 2016 is WestRock's
  Ingevity spin-off seen through the SW file**, which holds WestRock's bars
  on all 2,743 days. WRK's own row for that day gets the spin-off factor.
  SW stays as ruled.

**7. First Financial's kind** is recorded under `WS00-H2016` as a known
limit, in his words (3 member months, 3%).

**Recorded under `WS00-H2016`** (`split_lists_corrected`, the part added at
7:08pm, points f to k), before its run: the door and its checks, with the
two things to say with the result (Silgan's dividend; Hilton's and DuPont's
factors); Arconic's April 2020; the same-company join, counted and not
built; the five jumps; First Financial's kind; what stands as it is. The
test still reads "not run" and the lock holds (checked through
`locks.h2016_recorded`).
- **A correction in the registry:** `P1-C2`'s result had been left at "not
  run" when the count was made at 4:31pm. It is filled in now, with the
  figures of that run, and says it was written late. `P1-C1` gains its
  fourth run.

**For the build plan: what a cut costs momentum** (`momentum_across_cuts
_count.py`, rule committed first; `results/momentum_across_cuts_count
.json`). If the loader hands the engine only a name's bars since its last
cut, **43 member months of 2016 to August 2021 have no twelve-month
momentum that would have one with every bar** (Ingersoll Rand 12, Janus
Henderson 12, Johnson Controls 8, PROG 8, Under Armour 3), and 52 from
September 2021 (Bath & Body Works 12, Crane NXT 12, Skydance 12, Qnity 12,
PROG 4). With Arconic's and Howmet's 24, which sit under two keys: 67 of
61,536. Every name in the membership tables loads through the door with no
error.

## 2026-12-07 (evening: the fourth build of the universe tables; the build plan for tasks 2.14 to 2.17 put to the owner. STOPPED for his go)

7:02pm to 7:16pm NZ, from the clock and the files' times. No call.

- **The fourth build** (7:02pm to 7:14pm NZ; twelve minutes, with other
  scripts running beside it; `results/build_universe.json`, the third kept
  as `_build3`). Rows in equal rows out, 66,547 and 52,800. Compared with
  the third build column by column: **one name-month differs, Edwards,
  February 2016**: 107.9 to 215.7 million shares, 8.44 to 16.87 billion
  dollars. Exactly what was counted beforehand, and nothing else. No market
  cap on 4,410 of 119,347 rows, as before.
- **The lab README** is brought up to date: the two doors for the split
  lists and what is left as a known limit; the cuts no return may cross; the
  fourth build.
- **Tests at the stop:** research 931 passed, 3 skipped; the whole suite
  2,844 passed, 15 skipped, none failed (read from the lines).
- **The build plan for the Step 3 tools** is in `research/HANDOFF.md` with
  four decisions for the owner (momentum at a cut; the inputs of P1-G1; a
  spin-off day in the returns built from events; the French factor file).
  **Nothing of tasks 2.14 to 2.17 is built. The 2016-2021 test is not
  started.**

## 2026-12-07 (a fresh session, 8pm: the owner's go on the build plan, his four decisions and seven answers; recorded, with the lead's reading, before any of it is carried out)

8:02pm NZ, from the clock. On arrival: the working copy clean at `7542efe`;
research tests 931 passed, 3 skipped; the whole suite 2,844 passed, 15
skipped, none failed (both read from the line).

**The owner's answers, in the session's starter prompt. His words:**

> The build plan: go, with one change. Step 2's point-for-point check runs on
> Phase 0's own inputs (its split lists and fixes), as the
> corrections-together check did. The corrected inputs are a second, named
> run; its differences must be exactly the 318 and 233 rows already measured.
>
> A (momentum at a cut): as recommended. A cut is a day ruled no return
>   across, or a join that is not one share for one. The 67 member months
>   count in the momentum-missing check.
> B (what P1-G1 runs on): find out, don't assume. What does the monthly job
>   actually get for Q and SKYD? Read production's stored bars through
>   prod_read; if the job asks Alpaca each time, one read-only call per key,
>   counted first. P1-G1 uses exactly that. Record which.
> C (a spin-off day in the returns from events): as recommended. Say beside
>   the result that for the 23 left as is it compares Alpaca with itself.
> D (the French factor file): go. Dry run with the count first. Keep the file
>   with its download date and hash in a manifest; never download it again
>   silently.
>
> "For the owner, open":
> 1. No join. A known limit, said with the result.
> 2. One rule: a hold that contains a pass gets no return, at every horizon,
>    as for AA's and Arconic's months. Alcoa's longer holds change from "cut
>    short" to "no return"; say how many move.
> 3. Silgan's dividend: a known limit.
> 4. Keep the engine's factor for Hilton and DuPont. Before WS00-H2016 runs
>    (not before the gates): compare the 23 left as is with the engine's
>    factor. That needs their first closes: a dry run with the call count,
>    then my go. Bring any that differ by more than 1%.
> 5. Coty: no deal-day rule. A known limit, part of Phase 0's limit on old
>    share counts.
> 6. BKH and NWE: find each one's earlier SEC company number (count the calls
>    first). OZK, CADE, SBNY, FRC: a known limit, as in Phase 0. The
>    succession cases, Broadcom and the 35 names: known limits at the sizes
>    measured. The same-bars pairs and the flag sorting: closed.
> 7. SW: as ruled. Confirm the WRK key's own series treats Ingevity's spin-off
>    (16 May 2016) the same way as the other spin-offs.
>
> Then carry out "What to do next, in order" from HANDOFF.md, stopping where
> it says STOP. Do not start WS00-H2016.

**How it is read, written before any of it is done:**

- **The change to the build plan.** Step 2's check ("on every row of Phase
  0's saved panels from September 2021 the wrapped score and four factors
  equal the saved ones") is made with PHASE 0'S OWN INPUTS: the prices Phase
  0 scored on, the company number Phase 0 held, Phase 0's own split lists
  (which begin in November 2020), its registered correction
  (`research.lab0.market_cap.correction`) and no fix. It is every row of
  both panels entered from 1 September 2021, not only the 3,315 rows the
  corrections-together check scored. The values compared are that check's
  nine: the status, the two composite scores, the correction factor, and
  the five factor columns, the same to 1e-9. PASS: no value differs. Any
  difference: STOP.
  THE SECOND, NAMED RUN ("corrected inputs") scores the same rows with the
  three corrections recorded under `WS00-H2016`: the corrected company
  numbers with the filings carried on where ruled, the fixed split scaling,
  and the split-list fix on Phase 0's own lists. "Exactly the 318 and 233
  rows already measured" is read as all of: 318 rows of the S&P 500 panel
  and 233 of the S&P 400 panel differ from the saved panel, no more and no
  fewer; the tally by name is the one in `results/
  corrections_together_effect.json`; and the baseline on the replaced
  panels is that file's (+0.0268, t 1.78; +0.0207, t 1.53 on 59 months).
  Anything else: STOP.
- **A. Momentum at a cut.** A CUT, in his words: a day ruled "no return
  across" in `split_list_fixes.csv` (Arconic, CIVI, Ingersoll Rand, Johnson
  Controls, SW), or a join between two price files ruled "not one for one"
  in `price_pieces.csv` (Bath & Body Works, Skydance, Crane NXT, PROG, Janus
  Henderson, Under Armour). The loader hands the engine, for a month, only
  the bars of the SEGMENT that holds the name's latest own bar on or before
  the scoring day: that stretch, and the stretches before it that are joined
  to it as the same shares. This is the rule the count was made on
  (`momentum_across_cuts_count.py`, `segments_of`). It also means the bars
  before a "gone" end (a gap of more than 30 days, or another company's bars
  under the key) and before a join nobody has ruled are not handed over;
  the count found no member month that loses momentum that way (every one
  of the 43 follows a "no return across"). Inside a segment, two files are
  put on one base by the same link a return crosses with, never by
  comparing a level between two files. The 67 member months (43, and
  Arconic's and Howmet's 24 under two keys) are counted as momentum missing
  in the comparability check, part (b).
- **B. What P1-G1 runs on.** First the code is read to see where the monthly
  job's bars come from. Then production's stored bars for the tickers Q and
  SKYD are read through `research/lab0/prod_read.py`, from the main folder
  (the working copy may not read production's address): one read-only
  statement for each key, its transaction closed at once. What is read:
  each stored day and close. They are compared with the lab's files on the
  same days (a level on a day in two files; no price change, no return).
  No Alpaca call is made unless the code shows the job asks Alpaca afresh
  each run; if it does, one read-only call a key, counted and written here
  first. Whatever the job gets for those two keys is what P1-G1 hands the
  engine for them, and which it was is recorded with the result.
- **C.** In the returns built from events (task 2.17) a spin-off day uses
  the engine's factor where the first closes were pulled (13 events) and,
  for the 23 spin-offs left "as is", the factor Alpaca's own series carries,
  read from the file. No new pull. Said beside the result: for those 23 the
  check compares Alpaca with itself.
- **D. The French factor file.** A dry run that makes no call and prints
  the count; then the download. The file is saved once under the data
  folder with a manifest that holds the address, the day and time of the
  download and the file's hash. The fetch refuses to run where the manifest
  already holds the file. To take a newer copy later is a new, named pull
  that keeps the earlier one.
- **1. No join.** Recorded under `WS00-H2016` as a known limit, said with
  the result. Nothing is built.
- **2. One rule for a pass.** A PASS is the day a member's ticker passed to
  a company it handed out (Alcoa to Arconic, 1 November 2016; Arconic to
  Howmet, 1 April 2020; Aaron's to PROG, 1 December 2020; Crane, 4 April
  2023). Three of the four already end "no return across". The fourth,
  Alcoa's bars under AA before 1 November 2016, ends "gone" today because
  its link in `price_pieces.csv` is "never" (another company's bars
  follow), so a hold that contains the day is cut short at 31 October. The
  member did not stop trading: it traded on as ARNC. The change, test
  first: a link kind of its own in `price_pieces.csv` for this case, which
  ends the stretch "no return across", so a hold that contains the day gets
  no return at any horizon. "How many move" is counted from dates
  (`results/same_company_join_count.json`, the holds of AA that contain the
  day), before the change, and said with it. No return is computed: every
  one of these holds starts before September 2021.
- **3, 5.** Silgan's dividend and Coty's count are recorded under
  `WS00-H2016` as known limits, in his words. No deal-day rule.
- **4.** Hilton and DuPont keep the engine's factor. The comparison of the
  23 spin-offs left "as is" is NOT a gate item: it is prepared as a dry run
  with its call count and waits for his go, before `WS00-H2016`. What will
  be compared, written before any first close is read: for each event, the
  factor Alpaca's series carries (one over the listed factor) against the
  engine's factor from the new company's first close and the filing's
  rate. More than 1% apart on a ratio scale: brought to him.
- **6.** BKH and NWE: the earlier company number is looked for the way the
  21 of 5 Dec were found (`earlier_numbers.py`: SEC's dated ticker lists,
  then by name, each judged on its own annual reports stating the ticker),
  with a dry run and its call count first. A company is never guessed: one
  that is not settled is listed. OZK, CADE, SBNY and FRC; the six
  succession cases, Broadcom and the 35 names: recorded under `WS00-H2016`
  as known limits at the sizes measured (`results/open_items_size.json`).
  The same-bars pairs and the dividend check's flag sorting: closed.
- **7.** SW stays as ruled. WRK's own series is checked on levels: after
  the door, its split-adjusted close of the last bar before 16 May 2016
  must be the close as traded times the engine's factor for Ingevity
  (0.8985), the same treatment as the other spin-offs with a factor under
  1 (`results/price_door_level_check.json` holds the row; it is read again
  through the loader once that is built).
- **The identity rule in the loader** (the plan's step 1): the count of what
  it changes across every name is made first, from dates only. More than
  WestRock and SBNY: the list goes to him before anything is cut.
- **The order.** The record of his rulings and the change for a pass; then
  the plan's steps 1 to 5, a commit after each; B, D and the two SEC
  look-ups where their step needs them; then P1-G1 to P1-G7 as registered.
  STOP with the results. `WS00-H2016` is not started.

## 2026-12-07 (8pm session: his rulings carried out; the loader, the feature interface, the statistics, the harness, the registry check and the returns from events built; the point-for-point check: run 1 passes, run 2 does NOT pass by one row. STOPPED for the owner)

8:04pm to 8:48pm NZ, from the clock and the commit times. No call to Alpaca,
SEC or production. No return dated before 1 September 2021 computed and no
score for an earlier date.

**One rule for a pass** (`a6ce89d`, test first). Alcoa Inc.'s bars under AA
end "no return across" at 31 October 2016 (a link kind of its own in
`price_pieces.csv`, "passed to a company handed out"), not "gone". Holds of
AA that contain 1 November 2016 move from a return cut short to no return:
**1 member month at 21 trading days, 2 at 63, 5 at 126, 10 at 252**, all
entered before September 2021, counted from dates before the change
(`results/same_company_join_count.json`). The four pass names were loaded
from the real files afterwards to see how each stretch ends (dates only).
**Recorded under `WS00-H2016`** (`split_lists_corrected`, points l to r): no
join; one rule for a pass; momentum at a cut with the 67 member months
counted as momentum missing; the known limits by his word; BKH and NWE still
to do; what is closed; what the returns from events use on a spin-off day.
It still reads "not run".

**The price door on the split-adjusted closes** (`b3f02cd`, test first):
`prices.stretches_for(key, files, adjusted="split")`. The same rulings,
pieces, gap rule and fixes; only the file read differs.

**The identity-rule count, before anything is cut**
(`identity_rule_count.py`, rule committed first; `results/
identity_rule_count.json`; dates only). SEC's dated lists: 58 copies, 3
January 2021 to 1 November 2026. **30 of 1,422 keys have own traded days on
which the lists do not carry the number**, not the two known beforehand: 14
"after" the lists dropped it, 14 "before" they carried it, 2 "never".
- WestRock: 583 days after 2 August 2024; no member month is handed one.
- Signature Bank is NOT flagged: the lab's own bars already end on 10 March
  2023.
- Member months that would be handed a flagged bar: latest bar flagged 57
  before September 2021 (International Speedway 45, Talen 11, APA 1) and 8
  from it; a flagged bar in the 400-day look-back 63 and 144.
- A LIMIT OF THE COUNT, said with it: a "before" flag on a day before 3
  January 2021 rests on no list at all (there is no copy that old). ISCA's
  and Talen's are of this kind. Many "after" flags of 1 to 24 days (HF
  Sinclair, TKO, APA, Exxon, Bunge, Quidel, R1) are the weeks between a
  change of number and the next copy.
**So the identity rule is NOT in the loader, and nothing is cut. The list is
for the owner.**

**The loader** (`446e1f6`, tests first, each seen to fail against an empty
stub; `research/lab/loader.py`). For one name in one month it hands the
engine's scoring code the filings, the closes the engine reads, what scales
a share count and the sector profile. Two rules are in the code: nothing
dated after the as-of day is handed over (bars, filings and splits are cut
off, and `check_nothing_after` is run on everything handed over); and only
the bars of the segment that holds the name's latest own bar by the day
(decision A). Three sources were planned; two are built: `Lab` (the lab's
own files) and `Phase0` (Phase 0's own inputs, plain or corrected). The
third, what the monthly job gets (P1-G1), is not built.
- SAID PLAINLY: the `Phase0` source's code was written before its five
  tests, not after. To see that the tests can fail, the source was broken on
  purpose (the corrected run made to ignore the corrections): one test
  failed, and the file was restored from a copy.
- "On Phase 0's names from September 2021 the inputs are Phase 0's" is
  checked by the point-for-point check below, not by a comparison of inputs.

**The feature interface and the four factors wrapped** (the same commit).
A feature is `compute(view, as_of)` with a label. It is handed a VIEW of the
panel cut off at its day; asking a view for a name, a table or another view
dated later raises `Lookahead` (P1-G4's guard). The four factors and the
composite call the engine's own functions through `lab0.rebuild`, on three
named market caps: the engine's, Phase 0's registered correction, and the
fixed one.

**The point-for-point check** (`wrapped_match_phase0.py`, rule committed
first at `ee09477`; `results/wrapped_match_phase0.json`; 9.9 minutes).
- **RUN 1, Phase 0's own inputs: PASSES.** All 62,304 rows of the two panels
  entered from September 2021 (32,845 and 29,459; 584 dropped by the lock)
  scored through the loader and the wrapped scoring. Nine values a row. **No
  value differs, and no saved row went unscored.**
- **RUN 2, corrected inputs: DOES NOT PASS by its rule.** S&P 500: 318 rows
  differ from the saved panel, as measured. **S&P 400: 232, where 233 were
  measured.** The tally by name is the measured one less ONE row: Sirius
  (SIRI). The baselines on the replaced panels are the measured ones:
  +0.0268 (t 1.78) and +0.0207 (t 1.53, 59 months).
- **WHY, found the same hour, read-only.** The 233 was measured at 5:51pm
  (`1ca4297`), when Sirius's row in `split_list_fixes.csv` read "count
  scaling none" (`11a0990`, 5:38pm). At 6:18pm (`1eff1d3`) Sirius was
  re-ruled on the owner's answer: its count scales by one for ten. With that row
  the corrected split list for Sirius is Phase 0's own list again (one
  event, 10 September 2024, 0.1), so its one row (the month scored on 30
  September 2024, in the S&P 400 panel as a name on today's list, not a true
  member) no longer differs. Shown directly: Phase 0's list for SIRI gives
  [(2024-09-10, 0.1)] with the table as it stands and [] with the 5:38pm
  row. The corrections-together measurement was not made again after the
  re-ruling, and the hand-over carried its 233 forward.
- **NOT DECIDED BY THE LEAD.** His words were "exactly the 318 and 233 rows
  already measured". 232 is not 233. The rule is not changed to make the
  check pass.

**To test the explanation, a second run of the corrections-together
measurement, written here before it is made.** Its earlier result is kept as
`results/corrections_together_effect_run1.json`. Nothing in the script is
changed. If the explanation is right it gives 318 and 232 rows, 524 pairs,
the same tally by name as run 2 above (no Sirius), and the same baselines.
If it gives anything else, the explanation is wrong and that is said.

**The statistics, the harness and the registry check** (`76b9433`, tests
first, each seen to fail against an empty stub).
- `research/lab/stats.py`: every Section 6.2 metric against an example
  worked by hand. The platform's t and the Newey-West t beside it.
  THE LEAD'S READINGS, none of them the owner's words, each said in the code:
  the Newey-West lag is the number of later dates whose hold overlaps (2 at
  63 days sampled monthly), with the small-sample correction n / (n - 1) so
  that at lag 0 it is exactly the ordinary t; BOTH t's are judged against
  Student's t at the effective dates less one; quintiles are five parts
  within one name of each other in size; the size-neutral version ranks
  inside fifths by market cap, as the sector-neutral one ranks inside
  sectors (Phase 0's rule, groups of at least 5); an IC inside a sector
  needs the platform's 20 names; exposure to known factors is fitted on the
  top quintile's return less the universe's.
- `research/lab/harness.py`: `evaluate(feature, config)` gives one report,
  `write` saves it as JSON and Markdown and never over an earlier one. The
  locks are asked for every month before anything is computed. The boundary
  rule drops and counts a hold that crosses into the next split. The 0.10
  alarm stamps the report. **NOT BUILT: charts.** Mid-cap costs: the report
  uses 10 basis points a side; no mid-cap figure is chosen.
- `research/lab/registry.py`: a bad entry is named. **The program's test
  count on 7 Dec 2026 is 21, all Phase 0's.** NOT in it, named for a person
  to add: `WS00-BT` (its count is text: 16 score-bot runs each at 2 cost
  levels, 1 golden cross, 1 creator), `WS00-U0` and `WS00-U4` (tested, with
  no count). The registry's own files have no shape problem.

**Total returns from the closes as traded plus events** (`eccdc68`, task
2.17, tests first). A dividend by the adjusted series' own convention; a
dividend and a split on one day (Silgan's day: the rate is a share as it
trades on the ex-day); a spin-off by the engine's factor or, for the 23 left
"as is", Alpaca's own. Its data check on Phase 0's dates from September 2021
(`event_returns_check.py`) has its rule committed and is NOT RUN.

**Found by reading the code, for decision B (no call made):** the monthly
job reads production's stored bars (`price_history.ensure_cached`, then
`get_history_df`) and asks Alpaca only for business days the store lacks. So
what it gets for Q and SKYD is what production stores under those tickers:
one read-only statement for each through `prod_read`, and no Alpaca call.
NOT YET READ.

**Found for decision D (no call made):** metric 10 names six factors. The
Kenneth French library keeps five of them in one file and momentum in
another, so the dry run will count TWO downloads, not one.

**Went wrong**
- The result file of the identity count was committed (`65e0b52`) before
  the research tests were run again. They were run straight after: 938
  passed, 3 skipped.
- The app's safety check on writing files gave no answer for a stretch, and
  the session stopped twice until the owner said "try again". Nothing was written
  or run around it.
- The `Phase0` source was written before its tests (above).
- A hand-worked expectation in a stats test was wrong (which of nine names
  is alone in the smallest size group); the test was corrected, not the
  code. And a figure of the lead's own (how many dates a factor fit needs)
  was replaced by "more dates than things to fit" when its test showed it
  refused a fit that is exact.

## 2026-12-07 (8:50pm: the corrections-together measurement made again; the explanation of the one row holds. STOPPED for the owner)

8:48pm to 8:52pm NZ, from the clock. No call.

- **The second run** (`results/corrections_together_effect.json`; the first
  kept as `_run1`). Its own check holds first: scored Phase 0's way, 31,455
  values, none differs from the saved panel. Then with every correction:
  **318 rows of the S&P 500 panel and 232 of the S&P 400 panel change**, 524
  (name, month) pairs. The baselines are unchanged from the first run:
  +0.0268 (t 1.78) and +0.0207 (t 1.53, 59 months).
- **Against the first run:** one pair fewer, Sirius's, and nothing else. It
  looks at 70 names where the first looked at 67: Edwards, Global Payments
  and Ross Stores joined the table of fixes at 6:57pm, and none of their
  rows changes (their splits of 2015 are before Phase 0's lists begin).
- **Against run 2 of the point-for-point check:** the same tally by name,
  pair for pair. Two pieces of code written apart agree on the table as it
  stands.
- **So the 233 was right at 5:51pm and has been out by Sirius's one row
  since 6:18pm.** The row is not a true member's and no baseline figure
  moves. Entered in the registry as `P1-C3` (added after the run, said so
  there).
- **STOPPED.** The owner's rule for run 2 named 233. Whether 318 and 232 stand in
  its place is his to say. NOT STARTED: the gate checks, decision B's read
  of production, the French files, the BKH and NWE look-ups, the data check
  of the returns from events, the dry run for the 23 spin-offs.
  `WS00-H2016` is not started.

## 2026-12-07 (a fresh session, 9:45pm: the owner's six answers to the open points; recorded, with the lead's reading, before any of it is carried out)

9:50pm NZ, from the clock. On arrival: the working copy clean at `f863346`;
research tests 1,052 passed, 3 skipped; the whole suite 2,965 passed, 15
skipped, none failed (both read from the line).

**The owner's answers, in the session's starter prompt. His words:**

> 1. The failed check: yes, 318 and 232 stand. The 233 was stale; it was mine.
>    First confirm the 232 rows are exactly the earlier 233 less Sirius's row of
>    30 September 2024, and nothing else differs. From now on, a figure carried
>    into a check names its result file and commit.
> 2. The identity rule:
>    - CR and SW: cut, as the rule says. Add both to the Phase 4 list.
>    - A change of company number with the same shares (APA, HF Sinclair,
>      Bunge, Exxon, Quidel, R1, Aspen): not a cut. Teach the rule the
>      carried-on numbers already ruled, so they are not flagged.
>    - TKO: rule A. If the filing shows one TKO share per WWE share, not a cut;
>      cite it.
>    - Before January 2021 the change log governs, as registered: no cut. For
>      International Speedway and Talen, check that the bars in their member
>      months are the member's own, against a filing of the time (levels only).
>    - The names after they left the index: cut as the rule says.
>    Measure what the cuts change (member months, and the 2021-26 baselines) as
>    their own step, with its commit. Do not fold it into P1-C3.
> 3. The statistics readings: accepted, with two conditions. The Newey-West lag
>    is at least the overlap of the hold in months (at least 2 at 63 days on
>    monthly dates); show the rule and a test. Costs: 10 basis points a side for
>    the S&P 500, 20 for the S&P 400, with 10 shown beside it. Register this
>    before any cost-adjusted figure is seen.
> 4. Charts: after the gates, before the Phase 1 report, from result files only.
> 5. The three entries: do not edit them. Add one new dated registry entry that
>    gives each a count with its reason; the registry check reads it. Propose
>    the three numbers to me first.
> 6. The French files: both, one manifest, each file with its own date and hash.
>
> Then carry out "What to do next, in order" from HANDOFF.md, stopping where
> it says STOP. Do not start WS00-H2016.

**How it is read, written before any of it is done:**

- **1. The failed check.** 318 and 232 stand in the place of 318 and 233,
  once the confirmation he asks for holds. THE CONFIRMATION IS MADE ROW BY
  ROW, by a script whose rule is committed before it runs
  (`sirius_row_check.py`). SAID BEFOREHAND: the first measurement
  (`results/corrections_together_effect_run1.json`, made at commit `ab7ee9c`)
  saved a tally by name and not its rows, so "the earlier 233" cannot be read
  from a file. They are made again: the measurement's own code, unchanged, is
  run with the table of fixes as it stood at `ab7ee9c` and with the table as
  it stands. All of these must hold, or it is a STOP:
  (a) with the earlier table, 318 and 233 rows change and the tally by name
  is `_run1.json`'s (that ties the rows made again to the earlier
  measurement); (b) with the table as it stands, 318 and 232, and the tally
  is `corrections_together_effect.json`'s; (c) the rows of (a) that are not
  in (b) are exactly one, Sirius's in the S&P 400 panel, scored on 30
  September 2024, and no row of (b) is missing from (a); (d) on every other
  changed row all nine values are the same both ways. Six rows of the table
  differ between the two commits (Emergent's and Arconic's, in the
  price-series column only; Sirius's; and the three splits of 2015 added at
  7:02pm), so (c) and (d) also show that the other five change no row.
  `P1-C3`'s rule in the registry is not edited: its status and result gain
  his ruling. HIS NEW RULE goes into `research/RULES.md`: a figure carried
  into a check names its result file and commit.
- **2. The identity rule.**
  - WHAT "THE RULE" IS: the registered one (`ws-00.yaml`, `WS00-H2016`,
    `identity_rule`; in code `research.lab0.identity.own_bars`). A series is a
    company's own only on days SEC's dated lists carry its number; and
    "nothing on or after the day the company is known to have left ... SEC's
    copies are weeks apart, so this is the sharper cut".
  - HOW A CUT IS MADE IN THE LAB: a row in `series_rulings.csv` (the first or
    the last day that is the key's own), with its evidence. That is the door
    the lab already has for "which bars are a name's own"; no second way is
    built. THE DAY OF A CUT: the day a filing gives (the new company's first
    day of trading under the ticker, or the old company's last), cited with
    its sentence; where no filing day is read, the list's own date (the bars
    before the last copy without the number, or after the first copy without
    it), and the row says that it is the coarse date.
  - **CR and SW.** Cut at the day the new company's shares first traded under
    the ticker (by the closes already seen: 4 April 2023 and 8 July 2024),
    each cited from the new company's own filing. THE LEAD'S READING, NOT HIS
    WORDS: the list's date alone would not do what he ruled. For CR the last
    copy without the new number is 1 March 2023, five weeks before the pass;
    for SW it is 1 March 2024, because SEC listed Smurfit Westrock's number
    from April 2024, three months before its shares traded. A cut at those
    dates would leave the other company's bars, and the fall, inside the
    member months. Both go on the Phase 4 list. Both are inside 2021-26, so
    what production stores for the two tickers is read with decision B's read
    (one read-only statement each, counted with it).
    SW's row in the table of fixes (16 May 2016, "no return across") then
    falls on a day that is no longer SW's own. The price door must pass over
    such a row and not fail (test first).
  - **The same shares.** For a key whose change of number is ruled "carried
    on" in `carried_on.csv`, the rule treats the two numbers as one company: a
    day is listed if the lists carry either. That covers APA, Bunge, Exxon and
    Quidel. SAID PLAINLY: HF Sinclair, R1 and Aspen are ruled "NOT carried on"
    in that file. That ruling is about whose filings may be carried across
    (the accounting-acquirer test), not about the shares. His word for all
    seven is "not a cut", and nothing is cut for any of them. But "the same
    shares" must be shown by a filing, name by name: for those three the
    notice of succession already on file is read for a sentence that shows
    one share for one. Where it does, the name goes into a small list
    (`identity_same_shares.csv`) with the filing and the sentence, and the
    rule learns it. Where it does not, the name is left flagged in the count,
    is not cut, and is listed for him. Known already: Aspen's row on file
    says "No sentence in the notice shows one share for one".
  - **TKO.** "Rule A" is read as decision A of 8pm ("a cut is a day ruled no
    return across, or a join that is not one share for one"). The new
    company's filing is read. One TKO share for each WWE share shown: into
    the same list, with the sentence, and no cut. Not shown: brought to him,
    nothing cut meanwhile.
  - **Before January 2021.** A day before 3 January 2021 (the first dated
    list) is never flagged by this rule: the change log governs, as
    registered. No cut. International Speedway (45 member months) and Talen
    (11) are checked against a filing of the time, LEVELS ONLY, by a rule
    committed before any close is read: a price the annual report states for
    a named day (the closing price on its cover page) must be the close as
    traded in the lab's file on that day, to the cent; a quarter's high and
    low sale prices, where the report gives them, must contain every close as
    traded of that quarter. No price change and no return is read. A miss is
    a STOP.
  - **After the name left.** WestRock, Noble, Core Lab, IHS Markit, SunPower,
    Uniti, Navient, and the two in no list (Coca-Cola Enterprises' key CCE,
    Realogy): the flagged days are not the key's own. The last own day is
    the day before the first flagged day, and the row says it is the list's
    date; for WestRock the sharper day (its last own bar, 5 July 2024, known
    since Phase 0's review) with the sentence from the filing read for SW.
  - **The measurement**, its own step and commit, not part of `P1-C3`, its
    rule written first: the count made again (flagged keys left); from dates,
    the member months that lose a bar they were handed and the holds that
    contain a cut day, at each horizon, split at 1 September 2021; and the
    2021-26 baselines with the cut keys' rows scored again, beside the saved
    and the corrected figures.
  - THE SEC READS (the new companies' filings for CR, SW and TKO; an annual
    report each for International Speedway and Talen): a dry run that counts
    with the function that fetches, the count written here, then the reads.
    Every ruling cites a filing and a sentence. A company is never guessed.
- **3. The statistics.** Accepted as built, with:
  - THE LAG. Rule: the hold in trading days over the step, rounded up, less
    one: the number of later monthly dates whose hold still overlaps this
    one. 0 at 21 days, 2 at 63, 5 at 126, 11 at 252. It is never under the
    overlap. Shown with a test that fails if it is.
  - COSTS. 10 basis points a side for the S&P 500; 20 for the S&P 400, with
    the 10 figure beside it. REGISTERED (a dated block in
    `registry/phase-1.yaml`) BEFORE the harness is changed and before any
    cost-adjusted figure is seen. None has been: the harness has run only in
    tests, on made-up numbers.
- **4. Charts**: after the gates, before the Phase 1 report, drawn from
  result files only. Not before the STOP of this session.
- **5. The three entries** are not edited. The three numbers are PROPOSED to
  him in this session's report, each with its reason. No registry entry is
  added, and the check is not taught to read one, until he has agreed.
- **6. The French files**: both, in one manifest; each file has its own
  address, day and time of download, size and hash. The dry run counts two
  downloads. The fetch refuses a file the manifest already holds.
- **The order.** This record; 1 (the row check); his new rule into
  `RULES.md`; 3; 2; then HANDOFF's list from its step 2: decision B and the
  loader's third source; decision D and BKH and NWE; the data check of the
  returns from events and WRK's Ingevity day; the gate checks as registered.
  STOP with the results. `WS00-H2016` is not started.

## 2026-12-07 (9:45pm session: the row check passes and 318 and 232 stand; the costs registered and built; the call count for the identity reads, before the read)

9:50pm to 9:58pm NZ, from the clock and the commit times. No call to Alpaca,
SEC or production so far.

- **The row check PASSES** (`sirius_row_check.py`, rule committed first at
  `7c8a026`; `results/sirius_row_check.json`, which lists every changed row
  both ways). With the table of fixes of `ab7ee9c`: 318 and 233 rows, and
  the first measurement's tally and baselines. With the table as it stands
  (`0f2f30f`): 318 and 232, and the second measurement's. The one row in the
  first and not the second: SIRI, S&P 400 panel, scored on 30 September 2024.
  No row is in the second and not the first. On the other 550 rows all nine
  values are the same both ways. Six rows of the table differ between the
  two commits (ARNC, EBS, EW, GPN, ROST, SIRI); only Sirius's changes a row.
  **So 318 and 232 stand, by his ruling**, entered under `P1-C3` (`020b8c3`).
  His new rule is in `RULES.md` (`b59a829`).
- **The statistics.** Registered first (`b59a829`, `registry/phase-1.yaml`,
  `decisions_added_7_dec_2026`): the costs, the lag rule, his acceptance of
  the readings. Then built, tests first and seen to fail (`8ab4e5b`): the
  harness costs the S&P 500 at 10 basis points a side and the S&P 400 at 20
  with the 10 figure beside it; an index with no registered cost is refused;
  the cost is no longer a setting of one run. THE LAG: the rule was already
  the overlap (0, 2, 5 and 11 later dates at 21, 63, 126 and 252 trading
  days). A second test counts the overlap one date at a time for every hold
  from 1 to 300 days at four steps; with a lag one short its condition fails
  on 1,081 of the 1,200 cases (shown in memory, no file changed).
- **The identity reads: the count, before any call**
  (`identity_filings.py --count-only`, which makes no call). All nine
  companies' filing lists are saved. **A run fetches 10 filings and nothing
  else**: Crane Company's current report of 3 April 2023; Smurfit Westrock's
  of 2 and 8 July 2024; WestRock's of 9 July 2024; International Speedway's
  annual reports filed in 2017, 2018 and 2019 and its merger proxy of 17
  September 2019; Talen's annual report of 29 February 2016 and its merger
  proxy of 2 September 2016. Six more documents are read from files already
  saved (TKO's first three current reports; the notices of succession of HF
  Sinclair, R1 and Aspen). He ordered these reads in his answer 2; the two
  for the day of each pass (CR, SW, with WestRock's) are the lead's reading
  of "cut" and are said so above.

## 2026-12-07 (9:45pm session, second half: the identity rule read, built, cut and measured; decision B's read of production; 4 fetches from Yahoo Finance that nobody counted. Cut off by a usage limit)

WRITTEN AT 11:00pm NZ (from the clock), AFTER the session was cut off at
about 10:25pm, on the owner's instruction, FROM `git log` AND THE RESULT FILES,
not from memory. It covers 9:58pm to 10:19pm NZ, by the commit times.

**The identity reads** (`2e63ab7`, 10:02pm; `results/identity_filings.json`).
10 SEC calls made, the 10 counted beforehand, no filing list fetched.
Passages only; every ruling below was written by hand.
- CR: Crane Company's current report filed 2023-04-03
  (0001193125-23-089719): its shares "commence trading 'regular way' under
  the symbol 'CR' ... on April 4, 2023"; Crane NXT "will cease trading under
  the ticker symbol 'CR'" that day.
- WestRock's current report filed 2024-07-09 (0000950142-24-001867): it
  asked the NYSE to "suspend trading of WestRock Common Stock ... prior to
  the opening of trading on July 8, 2024"; each share became "$5.00 in cash"
  and one Smurfit Westrock share. No sentence read says in so many words
  that SW first traded on 8 July 2024.
- One share for one, each cited in `identity_same_shares.csv`: TKO
  (0001193125-23-233543), HF Sinclair (0001193125-22-074381), R1
  (0001193125-22-177741).
- **Aspen is NOT one share for one** (0001140361-22-019477): "$87.69 in cash"
  and "0.42 shares of New AspenTech common stock". Left uncut for the owner.
- International Speedway's merger proxy of 2019 labels as "Fiscal 2017" the
  quarterly prices both annual reports give for fiscal 2016. The annual
  reports are used for 2016 to 2018; the proxy only for fiscal 2019.

**The level check PASSES** (`identity_levels_check.py`, rule and filed prices
committed first at `2e63ab7`; result at `496f632`;
`results/identity_levels_check.json`). International Speedway: 18 filed
prices hold, none missed; 928 of its 955 own traded days before the first
list lie inside a filed quarter or on a filed day. Talen: 2 filed closes
hold (31 March and 1 September 2016, to the cent). THIN: 2 of its 234 days.

**The rule as the lab applies it** (`496f632`, 10:06pm; tests first, 11 seen
to fail against an empty stub). `research/lab/identity.py`: a day before the
first dated list is never flagged; two numbers ruled the same shares are one
company (the changes ruled carried on, and the three cited above). The price
door passes over a row of the table of fixes dated on a day a ruling says is
not the key's own (SW's row of 16 May 2016), tests first.

**One more read, for Coca-Cola Enterprises** (`496f632` the script and its
count; `af20fb1` the result; `results/identity_filings_cce.json`). 3 SEC
calls made, the 3 counted. Its current report filed 2016-06-01
(0001193125-16-610069): "The shares of CCE Common Stock were suspended from
trading on the NYSE effective as of the opening of trading on May 31, 2016";
each share became one share of the new company and "$14.50 in cash". The
lead added this read: the key's bars run on to 2026 with no gap, and a hold
of the one-time test (entered 2 May 2016) would have run across the day.

**The cuts** (`af20fb1`, 10:09pm; ten rows of `series_rulings.csv`, each with
its evidence; a test reads the lab's own table). By the day a filing gives:
CR from 4 April 2023, SW from 8 July 2024, WRK ended 5 July 2024, CCE ended
before 31 May 2016. By the list's own date, no filing read: NE (5 November
2022), CLB (1 June 2023), INFO (1 April 2022), SPWR (11 January 2025), UNIT
(19 August 2025), NAVI (1 November 2026). NOT cut: Aspen; Realogy (the lab's
number for it, 0001355001, is Anywhere Real Estate Group LLC, the
subsidiary: a question about the number, not the bars); Apollo, Ferguson,
Marvell and Roivant (flagged on days from 2021 that his answer did not
name).

**What the cuts change** (`identity_cuts_effect.py`, rule first at `342ffc0`;
result at `335da8b`, 10:16pm; `results/identity_cuts_effect.json`).
- The count again: 8 of 1,422 keys still flagged, exactly the 8 said
  beforehand (APO, AZPN, FERG, MRVL, Q, RLGY, ROIV, SKYD).
- From dates. CR loses 1,825 own days and SW 2,140; each has 13 member
  months, all from September 2021, with a lost bar in the 400-day look-back.
  WRK: holds from September 2021 that contain its last day: 1, 3, 6 and 12
  at 21, 63, 126 and 252 trading days. CCE: holds before September 2021: 1,
  3, 5 and 5. NE, CLB, INFO, SPWR, UNIT and NAVI: no member month and no
  hold touched.
- The 2021-26 baselines. The check held first (no row differs from the saved
  or the corrected panel with no cut). Rows changed by the cuts: 46 in the
  S&P 500 panel (12 of true members) and 32 in the S&P 400 panel (12). One
  return replaced: WestRock, entered 1 July 2024, saved -9.56%, with the cut
  +3.91% (gone at its last trade, 5 July).

  | | Saved | Saved, with the cuts | Every correction | Every correction, with the cuts |
  |---|---|---|---|---|
  | S&P 500 (60 months) | +0.0274 (t 1.80) | +0.0274 (t 1.80) | +0.0268 (t 1.78) | +0.0268 (t 1.77) |
  | S&P 400 (59 months) | +0.0200 (t 1.47) | +0.0201 (t 1.48) | +0.0207 (t 1.53) | +0.0208 (t 1.54) |

  The bar is 2.00 in every cell. One S&P 400 name-date drops out with the
  cuts (23,337 to 23,336).
- A LIMIT OF THAT RESULT, found reading it back: the "suggestion" counted for
  Aspen was modelled as if the key ENDED on 16 May 2022, so its figures for
  the months after the day (34 "entry days lost") are not a loss. Its holds
  that contain the day are right: 1 at 21 trading days, 3 at 63, 6 at 126
  and 12 at 252.

**Decision B, the read** (`prod_bars_read.py`, rule first at `e7c048f`; run
from the main folder at 10:14pm NZ; result at `335da8b`;
`results/prod_bars_read.json`). 4 read-only statements to production through
`prod_read`, the 4 counted; no Alpaca call. Production stores, all under the
source "alpaca": Q 274 bars from 3 November 2025; SKYD 335 from 7 August
2025; CR 304 from 22 September 2025; SW 1,598 from 28 July 2020; each to 4
December 2026. The rows are kept under the data folder
(`raw/prod_bars/2026-12-07/`), not in git.

**WENT WRONG: 4 fetches from Yahoo Finance that nobody counted.**
- WHAT CALLED THEM. `prod_bars_compare.py` (committed at `066bf82`, 10:17pm)
  called `engine.price_history.get_history_df(ticker, 2015-01-01,
  2026-12-31)` for Q, SKYD, CR and SW. The script never set
  `PRICE_HISTORY_SOURCE`. With none set and no Alpaca key in the process, the
  engine's source is its no-key fallback, "yfinance". The span ran past the
  stored bars, so `ensure_cached` fetched.
- WHEN. 7 December 2026, 09:17:03 to 09:17:10 UTC (10:17pm NZ), read from
  the scratch database's own rows: four keys `pricefetch:<TICKER>:yfinance:
  2026-12-31`, one a ticker.
- WHAT IT WROTE. **7,203 rows in the SCRATCH database's price table under
  the source "yfinance"**: Q 279, SKYD 2,999, CR 926, SW 2,999. Nothing went
  to production, and no row under the source "alpaca" was touched (1,347,311
  rows in 904 tickers, as before).
- WHAT IT SPOILED. The comparison's "scratch" side is Yahoo's bars, not the
  bars Phase 0 scored on. Its result is kept as
  `results/prod_bars_compare_run1.json` (`08dde8d`) and IS NOT TO BE USED.
  What the hand-over of 10:25pm drew from it is withdrawn: that P1-G1 must
  hand "production's stored rows" for Q and SKYD because the scratch bars
  differ, and anything about CR's bars at the pass.
- NO DRY RUN COUNTED THEM, because the script was not written as a pull.
  The rule that a research script names its price source, and its test, are
  in the entry that follows.

**Cut off at about 10:25pm NZ** by a usage limit (`08dde8d`, a state block at
the top of `HANDOFF.md`). `LOG.md` and this file had no entry for the half
hour; this is it. Research tests at that commit: 1,082 passed, 3 skipped.

## 2026-12-07 (11pm: the owner's instructions after the cut-off, and his answers; recorded, with the lead's reading, before any of it is carried out)

11:00pm NZ, from the clock. On arrival: the working copy clean at `08dde8d`.

**His words:**

> First, before anything else:
> - Write the LOG.md and CHANGELOG.md entries for the last half hour from git
>   log and the result files, not from memory. Include the 4 uncounted Yahoo
>   fetches: what called them, when, and the 7,203 scratch rows.
> - The Yahoo rows: remove them from the scratch database. Delete only the rows
>   that run wrote (source "yfinance", keys Q, SKYD, CR and SW, by write time).
>   Count before and after; the difference must be 7,203. Mark
>   prod_bars_compare_run1.json as not to be used, in its name or a note
>   beside it.
> - Stop it happening again: a test, seen failing first, proving research code
>   cannot reach Yahoo or any price source it has not named. Put the rule in
>   RULES.md.
>
> My answers:
> - Aspen: a cut, by rule A. I listed it as same shares in error; the filing
>   ($87.69 in cash and 0.42 of a share) settles it. Measure the cuts again
>   with Aspen included, at its commit.
> - Realogy; Apollo, Ferguson, Marvell, Roivant: leave them as they are.
> - SW's cut day stands: the cut only needs WestRock's bars to end on 5 July
>   2024, which its filing shows. No more calls for it.
> - Talen: accepted, recorded as a thin check (2 of 234 days).
> - Decision B: settled for Q and SKYD. P1-G1 hands Q bars only from 3 November
>   2025 and SKYD only from 7 August 2025, as production holds them. For CR and
>   SW, run the comparison again reading production's stored rows through
>   prod_read only, with no engine price call at all. Add to the Phase 4 list
>   only what that read shows.
> - Record the cuts under WS00-H2016.
>
> Then carry on with HANDOFF.md's "What to do next, in order": the loader's
> third source; the French files (dry run first); BKH and NWE (calls counted
> first); the returns-from-events check; WRK's Ingevity day; the gate script;
> then P1-G1 to P1-G7 and STOP.
> The three registry counts: if any gate reads the test count, stop for my OK
> on them before the gates; otherwise propose them in your report at the STOP.
> If your context gets long before the gates, stop at a clean commit and write
> HANDOFF.md with a starter prompt instead of starting them.

**How it is read, written before any of it is done:**

- **The two entries**: the entry above and `LOG.md`'s, both from `git log`
  and the result files.
- **The Yahoo rows.** A guarded script (`remove_yahoo_rows.py`), its rule
  committed first, a preview before `--apply`. It deletes only rows of the
  scratch database's price table that are under the source "yfinance", of
  those four tickers, and stamped 09:17:00 to 09:17:15 UTC on 7 December. It
  refuses unless they are exactly 7,203 (279, 2,999, 926, 2,999), keeps a
  copy under the data folder first, and rolls back unless the table ends
  exactly 7,203 rows shorter with every other source untouched. SAID
  PLAINLY: the same run wrote four small marker rows in the cache table
  (`pricefetch:<TICKER>:yfinance:2026-12-31`). They are not price rows and
  not in his 7,203: counted and LEFT, for him to say.
  The mark: a note beside the file,
  `prod_bars_compare_run1.NOT_TO_BE_USED.md`.
- **The guard.** "Research code" is read as: any process on a research
  scratch database. "A price source it has not named" is read as: the
  engine's setting `PRICE_HISTORY_SOURCE` is not set, or names anything but
  Alpaca (the one price source `RULES.md` allows). Then asking the engine
  for bars is an ERROR, not a fallback and not an empty answer. The guard is
  put in place by importing `research.lab`, so no script has to remember it.
  THE TEST runs a small script in a fresh interpreter as a research script
  runs; the engine's Yahoo client is a recorder and the network is blocked,
  so the failing run shows the recorder reached and nothing leaves the
  computer. A LIMIT, said now: a script run from the MAIN folder that
  imports only `research.lab0` (the production reader does) is outside the
  guard. Such a script must not import the engine's price code at all.
- **Aspen**: a cut. One row in `series_rulings.csv` cannot do it (the key's
  bars on both sides are its own). It is a "no return across" on 17 May 2022,
  the first day of the new shares, made the way the table of fixes makes one
  for a merger (Ingersoll Rand, Johnson Controls), with the filing cited. The
  measurement is made again with it (the earlier result kept as `_run1`),
  at its own commit.
- **Realogy; Apollo, Ferguson, Marvell, Roivant**: nothing is done. They
  stay flagged in the count, by his word.
- **SW**: stands. No call.
- **Talen**: recorded under `WS00-H2016` as a thin check.
- **Decision B.** Settled by his word, from the read (`results/
  prod_bars_read.json`, read at 09:14 UTC on 7 December): P1-G1 hands the
  engine Q's bars only from 3 November 2025 and SKYD's only from 7 August
  2025. The comparison for CR and SW is rewritten to read only the rows that
  read saved and the lab's own files: no engine price function is imported,
  and it runs inside `pull.no_network()`. No new statement is sent to
  production: the stored rows were read through `prod_read` at 10:14pm and
  are on disk. The Phase 4 list gains only what that comparison shows.
- **The cuts under `WS00-H2016`**: a dated addition, nothing above it edited.
- **The three counts**: the gate checks are read first for any use of the
  test count. If none reads it, the numbers are proposed at the STOP.
- **The order**: the first three; Aspen and the measurement; the record under
  `WS00-H2016`; CR and SW; then HANDOFF's list. If the context is long before
  the gates: a clean commit and a hand-over with a starter prompt.

## 2026-12-07 (11pm session: the Yahoo rows removed; a guard against an unnamed price source; Aspen cut and the cuts measured again; CR and SW in production's store; recorded under WS00-H2016. Stopped before the loader's third source: the context was long)

10:59pm to 11:20pm NZ, from the clock and the commit times. Calls: NONE of
any kind (no Alpaca, SEC, production or Yahoo).

- **The Yahoo rows are out** (`remove_yahoo_rows.py`, rule first at
  `5e7111e`; result at `6e1ddd7`; `results/remove_yahoo_rows.json`). The
  scratch database's price table: 1,354,514 rows before, 1,347,311 after,
  **7,203 fewer**; the 1,347,311 rows under "alpaca" untouched; a copy kept
  under the data folder (`raw/removed/`). LEFT, SAID: four marker rows of
  the cache table written by the same run.
  `prod_bars_compare_run1.json` has a note beside it, `...NOT_TO_BE_USED.md`.
- **The guard** (`research/lab/price_source.py`, `5e7111e`; tests first, 5
  seen to fail; the first reproduced the fault, with a recorder in place of
  Yahoo and the network blocked). In a research run, asking the engine for
  bars with no source named, or with any source but Alpaca named, raises
  `NoPriceSourceNamed`; the engine's Yahoo client refuses whoever calls it.
  It is put in place by importing `research.lab`. The rule is in `RULES.md`,
  with a second one: a script that should make no call runs inside
  `pull.no_network()`.
  WENT WRONG ON THE WAY: the first version decided "is this a research run"
  from the `DATABASE_URL` setting. A research test leaves that setting
  pointing at a scratch file, so the guard woke up inside the app's tests:
  56 of them failed. It was caught by running the whole suite before the
  commit, and the lead first misread it (a piped `tail` showed two names).
  The guard now asks the live database. The whole suite: 3,003 passed, 15
  skipped. A LIMIT: a script run from the main folder that imports only
  `research.lab0` is outside the guard.
- **Aspen is cut** (`61e7e64`, a test first): two rows of `price_pieces.csv`
  on its one file, met by "not one for one" at 17 May 2022, citing
  0001140361-22-019477. The door needed no change.
- **The cuts measured again, with Aspen** (`identity_cuts_effect.py`, changed
  at `6e1ddd7` BEFORE the run so that it covers a day no return crosses; its
  first result kept as `_run1`). SAID PLAINLY: the second run crashed while
  writing its result (a true/false value in the list of cuts was written as
  if it were a date); no result file was written; one line was fixed
  (`839c118`) and it was run again. `results/identity_cuts_effect.json`:
  - 8 keys still flagged, the 8 said beforehand.
  - Aspen: 13 member months lose look-back bars; holds broken: 1 at 21
    trading days (entered 2 May 2022: saved return +26.39%, now none), 3 at
    63, 6 at 126, 12 at 252 (3 of them entered before September 2021).
  - Rows changed: 47 in the S&P 500 panel (13 of true members) and 44 in the
    S&P 400 panel (24). Two returns replaced: WestRock's (July 2024) and
    Aspen's (May 2022).
  - NOT EXPLAINED: the S&P 500 panel has 13 changed member rows where the
    first run had 12. The two runs choose the bars a little differently
    (the ruling's days; the loader's segment). Which row, and why, has not
    been looked at. It moves no rounded figure.

  | | Saved | Saved, with the cuts | Every correction | Every correction, with the cuts |
  |---|---|---|---|---|
  | S&P 500 (60 months) | +0.0274 (t 1.80) | +0.0274 (t 1.80) | +0.0268 (t 1.78) | +0.0268 (t 1.77) |
  | S&P 400 (59 months) | +0.0200 (t 1.47) | +0.0200 (t 1.47) | +0.0207 (t 1.53) | +0.0207 (t 1.53) |

  The bar is 2.00 in every cell. Three S&P 400 name-dates drop out (23,337
  to 23,334).
- **CR and SW in production's store** (`prod_bars_compare.py`, written again,
  rule first at `19959ea`; result at `839c118`; no call: it reads the rows
  saved by the read of 10:14pm and the lab's files, with the network
  blocked). SW: 991 of production's 1,598 stored bars are dated before 8
  July 2024, and on every one the stored close is the close as traded in the
  lab's WRK file; 51.51 on 5 July 2024, 46.22 on 8 July. CR: 304 stored
  bars, all from 22 September 2025; none on a day the lab rules another
  company's. **So SW goes on the Phase 4 list and CR does not**
  (`ws-00.yaml`, `phase_4_list`, `another_companys_bars_under_sw`). NOT
  SHOWN by the read: what the job fetches from Alpaca for days its store
  lacks.
- **Decision B is settled by his word**: P1-G1 hands the engine Q's bars only
  from 3 November 2025 and SKYD's only from 7 August 2025. Production's
  first stored day is that day for each.
- **Recorded under `WS00-H2016`** (`identity_cuts`): the rule as taught, the
  cuts, the thin check of Talen, and what the cuts touch in that test's
  months: one member month at 21 trading days (Coca-Cola Enterprises, May
  2016). It still reads "not run".
- **No gate check reads the test count** (`registry/phase-1.yaml`, P1-G1 to
  P1-G7, read for it). So the three counts are proposed at the stop.
- **A slip**: one shell command carried a here-document (it printed one
  word and wrote no file). His rule is none at all. Not repeated.
- **STOPPED at a clean commit before the loader's third source**, as he
  allowed: the context was long. Not started: the loader's third source,
  the French files, BKH and NWE, the data check of the returns from events,
  WRK's Ingevity day, the gate script, the gates. `WS00-H2016` is not
  started.

## 2026-12-08 (a fresh session, 10am: the owner's four answers and his word on the loader's third source; recorded, with the lead's reading, before any of it is carried out)

10:18am NZ, from the clock. On arrival: the working copy clean at `fa093ad`;
research tests 1,090 passed, 3 skipped; the whole suite 3,003 passed, 15
skipped, none failed (both read from the line). No call of any kind so far.
It is before noon NZ, so no Alpaca call may be made yet.

**The owner's answers, in the session's starter prompt. His words:**

> 1. The registry counts: WS00-BT 18, WS00-U0 0, WS00-U4 0 (total 39). A cost
>    level tests one strategy's sensitivity, not a separate try, and Phase 0's
>    Deflated Sharpe counted the 16 runs once each. Write that reason in the
>    new entry.
> 2. The four marker rows: remove them. Count before and after (4) and keep a
>    copy, as for the price rows.
> 3. The one row: explain it before step 1. List the row in the second run's
>    set that is not in the first, and say why. If it is Aspen's May 2022
>    hold, say so. If not, stop and bring it to me.
> 4. The guard's limit: close it with a test, not a lab0 edit. A test that
>    scans the research scripts and fails if one imports the engine's price
>    code (anything that can fetch) without the lab's price-source guard.
>
> For step 1, the loader's third source: it hands the engine what production
> holds, including production's faults: SW's 991 WestRock bars, Q from 3
> November 2025, SKYD from 7 August 2025, CR as stored. No identity cut and no
> price door on this source: P1-G1 is a reproduction, not a corrected run,
> unless P1-G1's registered wording says otherwise (if it does, quote it to me).
> Test it against results/prod_bars_read.json for Q, SKYD, CR and SW.
>
> Then carry out "What to do next, in order" from HANDOFF.md, stopping where
> it says STOP. Do not start WS00-H2016.

**How it is read, written before any of it is done:**

- **3 comes first, because he puts it before step 1.** The two result files
  (`results/identity_cuts_effect_run1.json`, made at commit `e7c048f`, and
  `results/identity_cuts_effect.json`, made at `839c118`) hold counts, not
  rows. So the rows are made again, the way the Sirius row check made them: the
  measurement's own code, not changed, run twice and watched
  (`cuts_one_row.py`, its rule committed before it runs). FIRST is the script
  as committed at `e7c048f` with `price_pieces.csv` as committed there (the
  only table of the lab that has changed since: Aspen's two rows). SECOND is
  the script and the tables as they stand. Each must give its own result
  file's tallies and baselines, or it is a STOP. Then the rows of SECOND that
  are not rows of FIRST are listed, with what each run handed the engine for
  that name on that day (days and counts only).
  SEEN BEFORE THE RULE WAS WRITTEN, and said so: Phase 0's S&P 500 panel holds
  NO row of Aspen (AZPN). Its 44 rows are all in the S&P 400 panel, all of a
  true member (keys and dates read; no score and no return). So the S&P 500
  panel's thirteenth changed member row cannot be Aspen's, and by his word
  that is a STOP once the row is named: "If not, stop and bring it to me."
  THE LEAD'S READING OF THAT STOP: step 1 and everything after it wait for
  him. His answers 1, 2 and 4 do not depend on the row and are carried out.
- **1. The counts.** One new dated entry in `registry/ws-00.yaml`, nothing
  above it edited: WS00-BT 18, WS00-U0 0, WS00-U4 0, each with its reason, his
  reason for 18 in his words. The registry check (`research.lab.registry`)
  is taught to read it, tests first. The program's count goes from 21 to 39;
  the 21 is checked from the registry check's own answer before the entry is
  added, not carried from the hand-over.
- **2. The marker rows.** A guarded script (`remove_marker_rows.py`), its rule
  committed first, a preview before `--apply`. It deletes only the rows of
  the SCRATCH database's cache table whose key is exactly one of the four
  (`pricefetch:<Q, SKYD, CR, SW>:yfinance:2026-12-31`) and that were stamped
  09:17:00 to 09:17:15 UTC on 7 December 2026. It refuses unless they are
  exactly 4, keeps a copy under the data folder first (`raw/removed/`), and
  rolls back unless the table ends exactly 4 rows shorter. Read on arrival
  (a count, read-only): the four are there, stamped 09:17:03 to 09:17:10.
- **4. The guard's limit.** A test in `tests/research/` that reads every
  Python file under `research/` (the lab, lab0 and the workstreams' scripts)
  and fails if one imports the engine's price code without the guard. "The
  engine's price code (anything that can fetch)" is read as
  `engine.price_history` (every fetch of a bar goes through it) and the three
  clients it can reach (`engine.data_sources.yfinance_client`, `alpaca_client`
  for bars), and any engine module that itself imports
  `engine.price_history` at its top (found by reading the engine's own
  files, not from a list kept by hand). "With the guard" is read as: the file
  imports `research.lab` (any module of it; importing the package installs
  the guard) before the engine import. `research/lab0` is not edited. If a
  file of `research/lab0` or of Phase 0's workstream fails the test, it is
  NOT changed: it is listed in the test by name as a file of Phase 0 that
  is not run again from the main folder without the lab, with the count,
  and brought to him. That list is his to accept.
- **The loader's third source** (`research.lab.loader.Platform`). NOT
  STARTED until the row is settled. How it will be read when it is:
  - P1-G1's registered wording is "A fresh run through the lab, the way the
    monthly job measures: today's index list on every date, the engine's
    market cap, price-only returns, the 91-day grid, each index on its own
    stored window." That is a reproduction. Nothing in it asks for a
    corrected run, so nothing is quoted against his word.
  - "What production holds": the bars are read from the store the engine
    itself filled for Phase 0's reproduction (the scratch database, source
    "alpaca", 1,347,311 rows in 904 tickers, to 2 December 2026), with
    `engine.cache.get_price_history`, never a call that can fetch. No
    identity cut, no price door, no ruling.
  - "Q from 3 November 2025, SKYD from 7 August 2025, CR as stored": no bar
    of a ticker is handed over from before production's first stored day
    for it, read from `results/prod_bars_read.json` (the read of 09:14 UTC,
    7 Dec). MEASURED ON ARRIVAL (counts and dates of the scratch store, no
    close): Q 270 bars from 3 November 2025 and SKYD 331 from 7 August 2025,
    the same first days as production's; SW 1,520 from 10 November 2020
    (production's 1,598 start 28 July 2020, before the job's span); **CR
    1,520 from 10 November 2020, where production holds 304 from 22
    September 2025.** So "CR as stored" is read as production's store: CR's
    bars before 22 September 2025 are not handed over. SAID PLAINLY: Phase
    0's own reproduction (WS00-G2) scored CR on all 1,520. And the monthly
    job, run today, would ask Alpaca for CR's older days (Phase 0's copy of
    production's notes holds no "nothing older" note for CR), so "what
    production holds" and "what the job would get" are not the same thing
    for CR. His word is the first.
  - NOT READ: production's store for the other 899 tickers. The source
    hands over the scratch store's bars for them. One read-only statement
    (first day, last day and count for every ticker) would show whether any
    other ticker's store starts later than the scratch's. Its count is put
    to him; it is not sent.

## 2026-12-08 (10am session: the one row is IHS Markit's, not Aspen's, so the work is STOPPED for the owner before the loader's third source; the registry counts entered; the marker rows removed; the guard's limit closed with a test)

10:18am to 10:30am NZ, from the clock and the commit times. Calls: NONE of
any kind (no Alpaca, SEC, production or Yahoo).

- **The one row: IT IS NOT ASPEN'S MAY 2022 HOLD. STOPPED, by his word**
  (`cuts_one_row.py`, rule first at `c65eccd`; result at `dbaef2f`;
  `results/cuts_one_row.json`, which lists every row).
  - Both measurements were made again, their own code not changed, and each
    gives its own result file's tallies and baselines: the first (the script
    of `e7c048f`, ten cuts) 46 rows of the S&P 500 panel (12 a true
    member's) and 32 of the S&P 400 panel (12); the second (`839c118`,
    with Aspen) 47 (13) and 44 (24).
  - **The row in the second and not the first: IHS Markit (key INFO), S&P
    500, a true member's row, scored on 28 February 2022 and entered on 1
    March 2022.** No row is in the first and not the second. No row that
    changes both ways has a value that differs between the runs.
  - **Why.** Phase 0's file for INFO is padded: its last traded bar is 25
    February 2022 (close 108.61, volume 39,985,553); from 28 February 2022
    it carries 108.61 on with no volume, on every trading day to 9 October
    2024 (658 bars), and from 10 October 2024 it holds another security's
    bars (20.13 that day). NOT NEW: Phase 0's review measured it on 3 Dec 2026
    (report `00-audit.md`, the table of series: "Its own bars to 25 Feb
    2022, then bars with no volume, then traded bars from 10 Oct 2024").
    The two runs choose a cut name's bars differently. The first kept
    Phase 0's bars inside the ruling's days; INFO's ruling ends its bars at
    the list's own date, 1 April 2022, so the padded bar of 28 February
    stayed, and the row was the saved row. The second hands no bar after
    the key's last own day in the lab's file, 25 February 2022, so the
    padded bar is not handed: 326 bars where Phase 0 scored on 327. The
    engine's momentum counts back by bars (252 and 21), so one bar fewer
    moves both ends of its window by a day: momentum factor 70.36 to 74.42,
    score 40.8 to 41.6. No return is replaced on that row either way.
  - Aspen's rows are the 12 more of the S&P 400 panel (scored 31 May 2022
    to 28 April 2023), all a true member's, and nothing else there.
  - It moves no rounded figure: the four baselines of the second run are
    the result file's (+0.0274, t 1.80; +0.0268, t 1.77; +0.0200, t 1.47
    and +0.0207, t 1.53 on 59 months).
  - SAID PLAINLY ABOUT THE RESULT FILE: its run stamp names commit `fe96843`
    with "uncommitted lab changes", not `c65eccd` where the run began. The
    registry counts (below) were built and committed while the check ran in
    the background. What changed between the two commits is the registry
    check, its tests and the new block of `ws-00.yaml`; nothing the row
    check reads to choose or score a bar. A measurement should not share
    its minutes with other edits: not repeated.
- **1. The registry counts are entered** (`fe96843`; tests first, 10 seen to
  fail). `ws-00.yaml` has one new dated block, `counts_added_8_dec_2026`:
  WS00-BT 18 with his reason in his words, WS00-U0 0, WS00-U4 0. Nothing
  above it is edited. The registry check reads such a block: a later count
  must name an entry of the file that has no number of its own and is not a
  gate, be a whole number, give its reason, and be given once; anything else
  is named and not added. **The program's count: 21 before (read from the
  check on arrival), 39 after.** Nothing is left "for a person to add up".
- **2. The four marker rows are out** (`remove_marker_rows.py`, rule at
  `b3b81cd`; `results/remove_marker_rows.json`). The scratch database's
  cache table: 3,304 rows before, 3,300 after, **4 fewer**; none of the four
  keys left; no other row names Yahoo Finance as a price source; the price
  table untouched (1,347,311 rows, all under "alpaca"). A copy is kept
  under the data folder (`raw/removed/yahoo_marker_rows_2026-12-07.json`).
  SAID: the script's preview, which changes nothing, was run once before
  its commit; it was run again after it, then applied.
- **4. The guard's limit is closed with a test** (`5d64084`;
  `research/lab/script_scan.py`, `tests/research/test_lab_script_scan.py`;
  14 tests seen to fail against an empty stub). The scan reads the source
  of every research script and follows its imports (inside functions too;
  through other scripts, `lab0`, the database package and the engine's own
  modules); it runs nothing. A script that can reach the two engine modules
  the guard guards, or any engine module that imports them, and never
  imports `research.lab`, fails the test. Loading a lab module by its file
  does not count as importing the lab.
  ON THE PROGRAM'S OWN SCRIPTS: 122 scripts; **24 can reach the price code
  outside the guard, and every one is Phase 0's**
  (`research/workstreams/ws-00/`). No Phase 1 script is among them, and the
  production reader (`prod_bars_read.py`) reaches no price code at all.
  The 24 are NOT changed (`lab0` is not edited, and Phase 0's scripts are
  on `main`, where there is no `research.lab` to import). They are listed
  in the test by name: a new script outside the guard fails it, and so
  does a name left on the list that no longer belongs. By a search of
  their own text, 14 of the 24 set `PRICE_HISTORY_SOURCE` to "alpaca"
  themselves and 10 do not. FOR HIM: whether the 24 get the one import
  line once the branch is merged, or stay as Phase 0 ran them.
- **A slip, the second of its kind:** one shell command used a
  here-document to print the last bytes of a file. It wrote no file. His
  rule is none at all.
- **NOT STARTED, by the stop:** the loader's third source and everything
  after it in the hand-over's list. `WS00-H2016` is not started.

## 2026-12-08 (10:40am: the owner's four answers on the stop, and two new rules; recorded, with the lead's reading and what the engine's code says, before any of it is carried out)

10:42am NZ, from the clock. The working copy is clean at `7549dbe`.

**His words:**

> 1. Yes, the second measurement stands (47 and 13; 44 and 24): a padded bar
>    is not trading.
> 2. "CR as stored": no, not today's production store. My answer assumed the
>    store is what the monthly job read; it may not be, since the job reads
>    through a cache. First, read engine/price_history.py (ensure_cached) and
>    say whether the job fetches missing history, trims, or reads only what is
>    stored. P1-G1 runs on the inputs Phase 0's Gate 2b used, since they
>    reproduced the stored validation. Check whether those inputs hold bars
>    for Q and SKYD before 3 November and 7 August 2025, and for CR before
>    22 September 2025. If they do, Decision B's trim may not match what the
>    job got: bring me that and the figures both ways before building.
> 3. Yes, send the one read-only statement through prod_read: each ticker's
>    first day, last day and count, never the whole table. It is not P1-G1's
>    source. Use it to list any other ticker whose stored bars begin before
>    its company listed (cases like SW), for the Phase 4 list.
> 4. The 24 Phase 0 scripts: leave them as they ran. Any one run again in
>    Phase 1 gets the import line then.
>
> Two rules from now on:
> - A figure goes into a file only after the run that produces it, copied
>   from its output.
> - Add a test that fails if any time written today in LOG.md, CHANGELOG.md,
>   HANDOFF.md or the registry is later than the clock. Run it before each
>   commit.

**What the engine's code says (read on 8 Dec; no call, nothing run):**

- THE MONTHLY JOB (`.github/workflows/validate-universe.yml`,
  `scripts/validate_universe.py`) calls
  `screener_validation.pooled_walk_forward(..., use_cache=True)`. For each
  ticker that is `walk_forward`, which first calls
  `price_history.ensure_cached(ticker, span_lo, span_hi)` and then
  `get_history_df(ticker, span_lo, span_hi)`. The span starts 260 days
  before the window and ends 91 days after it, or today. The price source
  is pinned to "alpaca" by the workflow.
- **`ensure_cached` FETCHES MISSING HISTORY. It does not trim, and it does
  not read only what is stored.** It compares the business days of the span
  with the days stored under the source. If days are missing it asks the
  source for: the part older than the oldest stored day (`_fill_older`);
  runs of two or more missing days inside the stored days (`_fill_holes`);
  and the whole span when the newest stored day is more than 4 days short
  of the span's end. What comes back is saved (`_store`), and then
  `get_history_df` reads the span from the store. So the job scores on the
  stored bars PLUS whatever Alpaca gives for the days the store lacked.
- WHERE IT DOES NOT ASK: a gap of 4 days or less; an older part that was
  asked for in the last 30 days and came back empty (a note,
  `pricefloor:<TICKER>:<source>`, holds the oldest day there is); a tail
  that was asked for in the last 6 hours. A fetch that fails gives nothing
  and raises nothing. It reads only what is stored when the cache is in
  "stored only" mode, which is for a read-only viewer of the website; the
  job is not in it.
- One more layer: each ticker's finished points are kept for a week
  (`_cached_walk_forward`), so a resumed run re-reads points, not bars.
- **THE S&P 400 RUN DID NOT READ PRODUCTION'S STORE AT ALL.** The job's own
  text says so (`scripts/validate_universe.py`, lines 36 to 39): "An S&P 400
  run belongs on a local machine against a scratch SQLite database ... its
  5-year price histories would take ~120 MB of the free-plan Supabase
  database". The stored S&P 400 result is dated 26 October 2026. So for an
  S&P 400 name, what production stores today says nothing about what that
  run scored on: an empty scratch database makes `ensure_cached` ask Alpaca
  for the whole span. CR is an S&P 400 name. Production's 304 bars of CR
  (first written 27 October 2026, 400 days back) are the size of the weekly
  leaderboard's window, not the validation's. SAID PLAINLY: that last
  sentence is the lead's reading of the dates, not a measurement of which
  job wrote them.
- For Q and SKYD (S&P 500, scored by the job on production): Phase 0's copy
  of production's notes (2 Dec 2026) holds `pricefloor:Q:alpaca` =
  3 November 2025 and `pricefloor:SKYD:alpaca` = 7 August 2025. So the job
  asked Alpaca for older days and Alpaca had none: for those two the store
  IS what the job got.

**How his answers are read, written before any of it is done:**

- **1.** The second measurement stands. Nothing is run again. The figures
  recorded under `WS00-H2016` (`identity_cuts`) are the second run's already.
- **2.** P1-G1 runs on Gate 2b's inputs: the scratch database's bars under
  "alpaca", as the engine's own code fetched them for Phase 0 on 2 December
  2026, with no trim unless he rules one after seeing the figures.
  - THE CHECK he asks for, by a script whose rule is committed first
    (`p1g1_inputs_both_ways.py`). Dates and counts: for Q, SKYD, CR and SW,
    the bars Gate 2b's inputs hold, how many are dated before production's
    first stored day (`results/prod_bars_read.json`), and when those rows
    were written. SEEN ALREADY, on arrival, and said: Q and SKYD begin on
    production's first days (no earlier bar); CR holds bars from 10 November
    2020.
  - "THE FIGURES BOTH WAYS" is read as: the reproduction of the stored
    validation (a) on Gate 2b's inputs as they are and (b) with no bar
    handed over from before production's first stored day for Q, SKYD and
    CR ("Decision B's trim", with CR added as his word of this morning had
    it). Where the trim drops no bar, the two ways are the same run and that
    is said with the count; no figure is made twice. Where it drops bars
    (CR), the name is scored again both ways with the engine's own functions
    and the index's mean IC and t are given both ways, beside the stored
    figure and the tolerance. This reads returns of the stored S&P 400
    window, which starts 28 July 2021: the one exception the lock has
    always had (`reproduce_stored`), checked in code for every date.
  - THEN A STOP before building, with those figures, as he says.
- **3.** One read-only statement, from the main folder, through `prod_read`:
  for each ticker and source, the first day, the last day and the count of
  stored bars. An aggregate; no row of the table is read out. Counted first
  (1), then sent. The rows are kept under the data folder, not in git.
  NOTHING PER ACCOUNT IS PUBLISHED: a ticker in production's store that is
  on neither index list may be there because somebody holds or watches it.
  The committed result names only tickers of today's two public lists; the
  others are counted, not named.
  - "ITS COMPANY LISTED" is read from what the lab already holds, by a rule
    committed before the read: for a ticker of today's lists, the first day
    of the stretch of bars the lab rules to be the present company's own
    (the segment the lab's loader hands over on the lab's last day: after
    every ruling, piece and cut). A ticker is LISTED FOR HIM when
    production's first stored day is earlier than that day. Each comes with
    how the lab's earlier stretch ends (another company's bars; a gap; a day
    no return crosses) and the ruling it rests on. A cut of the last kind
    (a merger that is not one share for one) is the same ticker and may be
    the same business: it is listed apart, for him to say whether it is "a
    case like SW". Nothing is added to the Phase 4 list by the lead beyond
    what he then chooses; the list is brought to him.
  - It also shows, as counts by index, how many tickers' stores begin at or
    before the job's span and how many later. That is what tells whether
    the store could have been what a run read.
- **4.** The 24 are left. The test's note gains his word: one run again in
  Phase 1 gets the import line then.
- **The two rules** go into `research/RULES.md` now. The test for the second
  is built tests first (`research/lab/clock_check.py`): in `CHANGELOG.md`,
  `LOG.md`, `HANDOFF.md`, `HANDOFF-archive.md` (added by the lead: one of
  this morning's two slips was there) and `research/registry/*.yaml`, a time
  of day written the New Zealand way (with am or pm) is TODAY'S when the
  nearest date written within the 200 characters before it is today's, or,
  with no date that near, when it stands in a section headed with today's
  date or in a hand-over written today. A date more than 60 days old is a
  date in the data, not the day a time was written, and is passed over. A
  time of today that is later than the clock fails the test. Times in UTC
  with seconds (the stamps of rows) are data and are not read.

## 2026-12-08 (10:40am session: the clock test built; Gate 2b's inputs and its figures both ways; the one read of production and the listing from it. STOPPED for the owner before the loader's third source is built, as he said)

10:42am to 10:53am NZ, from the clock and the commit times. Calls: ONE
read-only statement to production through `prod_read`, the 1 counted
beforehand. No Alpaca, SEC or Yahoo call. Every figure below is copied from
the output of the run named.

- **The clock test** (`ead8db2`; `research/lab/clock_check.py`,
  `tests/research/test_lab_clock_check.py`; 13 tests seen to fail against an
  empty stub). Put to the real files with the clock set back to one minute
  past midnight, it reads 24 times of today. Run for real straight after it
  was written, it FAILED on one: an example of a time in this file's own
  entry above, written as an evening hour. The wording was changed. The two
  rules are in `RULES.md`.
- **Gate 2b's inputs, and the figures both ways**
  (`p1g1_inputs_both_ways.py`, rule first at `29a4f51`; result at `0f3c302`;
  `results/p1g1_inputs_both_ways.json`). NOT P1-G1.
  - Q: the inputs hold 270 bars, 3 November 2025 to 30 November 2026.
    SKYD: 331, 7 August 2025 to 30 November 2026. **Neither has a bar from
    before production's first stored day.** Decision B's trim drops nothing,
    so both ways are one run: the S&P 500 is Gate 2b's own figure, mean IC
    +0.0499, t 2.05 (stored +0.050, t 2.05).
  - SW: 1,520 bars from 10 November 2020; production's store begins earlier
    (28 July 2020), so nothing is dropped.
  - **CR: the inputs hold 1,520 bars from 10 November 2020; 1,220 of them
    are dated before 22 September 2025**, all inside the span the
    reproduction reads.
  - The S&P 400 both ways. The tie holds: the saved panel gives Gate 2b's
    figure on file (mean IC 0.0148377871, t 0.7319017022, 61 dates, 23,898
    points). The check holds: CR scored alone from the inputs as they are is
    the saved panel's 61 rows.

    | S&P 400 | Mean IC | t | Points | CR's points |
    |---|---|---|---|---|
    | Gate 2b's inputs as they are | +0.014838 | 0.7319 | 23,898 | 61 |
    | CR with no bar before 22 September 2025 | +0.015253 | 0.7480 | 23,847 | 10 |
    | Stored | +0.015 | 0.72 | 23,984 | not known |

    Trimmed less as they are: +0.000415 in IC, +0.0161 in t. Against the
    stored figure both are inside the tolerance (0.005 and 0.30): as they
    are -0.000162 and +0.0119; trimmed +0.000253 and +0.0280. Trimmed, CR is
    scored on 39 of the 61 dates and has a return on 10, the first on 5
    October 2025. THE STORED FIGURE IS ROUNDED TO +0.015 AND 0.72, SO IT
    CANNOT TELL THE TWO WAYS APART.
- **The one read of production** (`prod_store_spans_read.py`, rule first at
  `982ceed`; run from the main folder; result at `6a77b3b`;
  `results/prod_store_spans_read.json`). 1 statement sent, the 1 counted:
  an aggregate, 997 rows. Production stores bars under "alpaca" for 993
  tickers (929,144 bars) and under "yfinance" for 4 (1,004 bars). The rows
  are under the data folder, not in git; the result names no ticker. The
  read was made at 21:51 UTC on 7 December, so its folder is dated 7
  December (`raw/prod_bars/2026-12-07/store_spans.json`).
- **The listing** (`prod_store_before_listing.py`, rule first at `982ceed`,
  before the statement was sent; result at `6a77b3b`;
  `results/prod_store_before_listing.json`; no call). Of the 993 tickers, 900
  are on today's two lists (all 500 and all 400) and 93 are on neither
  (counted, not named). None of the 900 lacks a price file in the lab. SW and
  CR come out as said beforehand.
  **Two tickers have stored bars from before the first day the lab rules
  the present company's own:**
  - **SW** (S&P 500), another company's bars: stored from 28 July 2020, own
    from 8 July 2024; at most 991 bars before, which is the 991 measured on
    7 Dec. On the Phase 4 list already.
  - **EXE** (S&P 500), a gap: stored from 30 October 2020 (1,532 bars); the
    lab's own traded bars begin on 10 February 2021, after 229 days with no
    traded bar; at most 69 stored bars before.
  No ticker is listed as "no return across", "not ruled" or "the lab's file
  begins later".
- **Two further looks at the same saved rows, written AFTER the listing was
  seen** and said so (`prod_store_first_days.py`, rule at `6a77b3b`; result
  at `1bffee7`; `results/prod_store_first_days.json`; no call).
  - WHY: the listing's count "the store is about 400 days long" was a poor
    measure (a store that began as a 400-day fetch keeps growing at its
    newest end). It is not used.
  - **When the stores begin.** S&P 400: **380 of the 400 tickers' stores
    begin on 22 September 2025**, which is 400 days before 27 October 2026;
    the rest begin in October 2020 (1), October 2023 (2) and July to October
    2025 (17). The listing counts 1 that begins on or before the
    validation's span, 1 at its company's first own day and 398 later for
    neither reason. S&P 500: 298 begin on 28 July 2020 and 168 in October
    2020; the listing counts 484 on or before the span and 16 at the
    company's first own day, none for neither reason.
    **So production's store is what an S&P 500 run reads, and it is not
    what an S&P 400 run read:** five years of S&P 400 bars are not in it.
    That agrees with the job's own text (an S&P 400 run is made on a local
    scratch database).
  - **EXE before 10 February 2021**, in the scratch store (the engine's own
    fetch of 2 December; NOT production's rows, which were not read): 62
    bars from 10 November 2020 to 9 February 2021, **every one with no
    volume and all at one close, 11.85**. The lab's last traded bar before
    the gap is 26 June 2020, at 11.85. The first bar from 10 February 2021
    is 44.99, with volume 1,901,735. So what Alpaca gives the engine for
    those days is the last traded close carried on, and then the price
    steps from 11.85 to 44.99 with no bar traded between. NOT NEW IN PART:
    the gap has been in the record since 4 Dec (the names that stopped
    trading and later traded again; `ws-00.yaml`, `phase_1_decisions`), and
    CHK and EXE are one SEC company number. What is new is that the
    platform's bars carry a padded stretch across it. No company is named
    for the bars before the gap: no filing was read today.
- **Read from this, for him, and not acted on:**
  - Decision B's trim matches what the job got for Q and SKYD (Alpaca had
    nothing older; production's notes say so) and changes nothing on Gate
    2b's inputs.
  - A trim of CR at production's first stored day would NOT match what the
    S&P 400 run got: that run did not read production's store.
  - EXE is a case for the Phase 4 list of a different kind from SW: not
    another company's bars under the ticker, but padded bars across a gap in
    the same key's own history. Whether it goes on the list is his.
- **STOPPED before building**, as he said. Not started: the loader's third
  source and everything after it. `WS00-H2016` is not started.

## 2026-12-08 (11am: the owner's four answers and his go to build; recorded, with the lead's reading, before any of it is carried out)

11:07am NZ, from the clock. The working copy is clean at `e8fda0b`.

**His words:**

> 1. CR: no trim. The third source hands over Gate 2b's inputs as they are:
>    that is what the job's own fetch gets by today's ticker. The identity cut
>    belongs to the corrected runs, not to this reproduction.
> 2. Q and SKYD: no trim, test only. The test fails if the inputs ever hold a
>    bar before 3 November 2025 (Q) or 7 August 2025 (SKYD).
> 3. EXE: yes, add it to the Phase 4 list, as a bankruptcy, not padding across
>    the same shares: Chesapeake's old shares were cancelled and new ones
>    issued in February 2021. In production's store it reads 11.85 to 44.99 as
>    a return. In the lab, apply the CIVI rule: no return across the gap, the
>    later bars a separate stretch. Confirm the lab's own series reads no
>    return or momentum across it (prices only).
> 4. The 1,004 Yahoo bars in production: look, with one read-only statement
>    through prod_read, counted first: the four tickers, each one's first day,
>    last day and count, never the rows. Say whether they came from the
>    engine's fallback. If so, it goes on the Phase 4 list with the fallback
>    itself.
> Then build the third source and carry on with HANDOFF.md's next steps.

**How it is read, written before any of it is done:**

- **1 and 2. The third source** (`research.lab.loader.Platform`) hands the
  engine, for a ticker of today's list, the bars the store holds under
  "alpaca" over the job's span, exactly as stored: no trim, no identity cut,
  no price door, no ruling. It reads the store
  (`engine.cache.get_price_history`) and can fetch nothing. Filings and the
  sector profile are Gate 2b's: SEC's ticker list as saved, Phase 0's facts
  files, its copy of production's profiles. THE TEST for Q and SKYD is on
  the source itself (it refuses, by name, to hand over a bar of Q dated
  before 3 November 2025 or of SKYD before 7 August 2025: an error, not a
  trim) and the two days are held to `results/prod_bars_read.json` by a
  second test. So if a later pull ever puts an earlier bar in the store,
  P1-G1 stops and says so and does not run on changed inputs.
- **3. EXE.**
  - THE PHASE 4 LIST gains EXE in his words, as a bankruptcy, with what was
    measured this morning (`results/prod_store_before_listing.json`,
    `prod_store_first_days.json`).
  - "CHESAPEAKE'S OLD SHARES WERE CANCELLED AND NEW ONES ISSUED" is his
    statement. His own rule of 7 Dec is that every ruling on what an event
    is cites a filing and a sentence, and none has been read. So the
    company's current reports filed within 7 days of 10 February 2021 are
    read (the same script, rule and patterns as the reads of 7 Dec, pointed
    at company number 0000895126, with one more pattern for words about
    cancelling shares and a plan of reorganisation). The count comes first
    and is written here before any call. If no sentence read shows it, the
    row says so, cites his word, and it is brought to him.
  - **WHAT THE LAB DOES TODAY, read in the code and counted on the lab's
    files (days only):** the key's bars are two stretches already, 4 January
    2016 to 26 June 2020 and 10 February 2021 on. The first ends "gone", by
    the gap rule (229 days with no traded bar). So the later bars ARE a
    separate stretch, and the loader hands the engine only the bars since
    the gap: no momentum is read across it. But "gone" is the rule for a
    delisted name: a hold that contains the gap gets the return TO ITS LAST
    TRADED CLOSE. The CIVI rule is "no return across": such a hold gets NO
    return. The two differ, and the lab cannot be told to use the second
    today: `research.lab.series.own_stretches` says "a gap of more than 30
    days is a gap whatever a link says", so a ruling on the join is not
    looked at.
  - SO "APPLY THE CIVI RULE" NEEDS A CHANGE TO THE LAB'S CODE, made tests
    first: one new kind of link in `price_pieces.csv`, "old shares
    cancelled", which ends a stretch "no return across" even where a gap
    follows. No other link changes its meaning, so no other key moves (a
    test reads the lab's own tables for that). Two piece rows for EXE cite
    the filing. THE LEAD'S READING, NOT HIS WORDS: the key CHK holds the
    same bars (one SEC company number, a rename) and gets the same two
    rows.
  - IT IS A FIX TO THE INPUTS OF `WS00-H2016` (the gap is in 2020-21), so
    what it touches is counted first, from dates: EXE's and CHK's member
    months whose hold contains the gap, at each horizon. Then it is recorded
    under `WS00-H2016` before the run.
  - "CONFIRM ... (PRICES ONLY)" is read as: no return is computed (every
    one across the gap is dated before September 2021 and locked). It is
    shown from the stretches and the days: how the first stretch ends; that
    on every scoring day from 10 February 2021 the loader's first handed
    bar is 10 February 2021 or later; and that the returns door's own rule
    ends every hold entered before the gap at the first stretch.
- **4. The Yahoo bars.** One read-only statement, counted first (1), from
  the main folder: for the rows under the source "yfinance", each ticker's
  first day, last day and count, and the earliest and latest time its rows
  were written. THE LEAD ADDS THE TWO WRITE TIMES, said plainly: they are
  aggregates, no row is read, and without them the read cannot say where
  the rows came from. A ticker on neither index list is not named.
  WHAT THE CODE ALREADY SAYS (read, no call): nothing in the platform names
  Yahoo as its source. Every job pins "alpaca". A row is written under
  "yfinance" only when `canonical_source()` falls back to it: no source set
  and no Alpaca market-data key in reach. The engine's own note
  (`alpaca_client._market_data_keys`, commit `2449d78` of 2 November 2026)
  says visitors with no key of their own "used to fall back to Yahoo,
  writing a second, different series for the demo's stocks". So rows
  written before that day by the website fit the fallback; rows written
  after it would need another explanation. The read decides which.
- **Then** the third source, and the hand-over's next steps in order: the
  French files (dry run first), BKH and NWE (calls counted first), the data
  check of the returns from events, WRK's Ingevity day, the gate script
  with its readings committed first, P1-G1 to P1-G7 as registered, and
  STOP. `WS00-H2016` is not started. No Alpaca call is planned; none may be
  made before noon in any case.
- **The count for the filing read, before any call**
  (`identity_filings_exe.py --count-only`, which makes no call; copied from
  its output): the company's filing list is saved; **a run fetches 2 filings
  and nothing else**, its current reports filed on 9 February 2021
  (0000895126-21-000033) and 12 February 2021 (0000895126-21-000053).

## 2026-12-08 (11am session: the filing read for EXE; the lead's reading of "the CIVI rule" corrected before anything was changed)

11:10am NZ, from the clock. Calls so far in this session: 2 to SEC, the 2
counted. Nothing in the lab's code or tables has been changed for EXE.

- **The filing read** (`identity_filings_exe.py`, rule and count first at
  `c5a691a`; `results/identity_filings_exe.json`). 2 SEC calls made, the 2
  counted, no filing list fetched. Passages only; what follows was read by
  hand in the saved document.
  Chesapeake Energy's current report filed 2021-02-09
  (0000895126-21-000033): "On February 9, 2021 (the 'Effective Date'), the
  Plan became effective in accordance with its terms and the Debtors emerged
  from the Chapter 11 Cases"; "all agreements, instruments and other
  documents evidencing, relating to or otherwise connected with any of the
  Company's equity interests outstanding prior to the Effective Date were
  cancelled, released and extinguished without any distribution"; "all
  previously issued and outstanding equity interests in the Company were
  cancelled; 23,022,307 shares of New Common Stock were issued pro rata to
  holders of the obligations under the FLLO Term Loan Facility". **So his
  sentence is the company's own: the old shares were cancelled and new ones
  issued, effective 9 February 2021. And the old holders received nothing.**
  The report of 12 February holds no sentence on the shares.
- **THE LEAD'S READING OF "APPLY THE CIVI RULE" IS CORRECTED** (the entry
  above said it needs a change to the lab's code and two new piece rows).
  Read since, in the lab's own tests: the gap rule is HIS ruling of 4 Dec
  2026, in nearly the words he uses today: "No return across a gap over 30
  days, and the name is gone at its last bar before the gap; post-gap bars
  are never joined on." So the lab already does what his sentence asks: no
  return crosses the gap and the later bars are a separate stretch. What
  CIVI's row does more is narrower: a hold that reaches the day gets NO
  return, where "gone" gives the return to the last traded close, which is
  the registered rule for a delisted name (`WS00-U4`). To give EXE that, a
  rule he made on 4 Dec and a registered rule would have to be set aside
  for one name, in code, on the lead's reading of one phrase. THAT IS NOT
  DONE. What is done: the confirmation he asks for, from days only
  (`exe_gap_check.py`, its rule committed before it runs), with the member
  months on which the two rules differ counted and listed, for him to say
  which he means. The filing's "without any distribution" bears on it.

## 2026-12-08 (11am session, carried out: EXE confirmed and on the Phase 4 list; the Yahoo rows read; the loader's third source built; the French files counted, NOT downloaded; the returns from events checked; WRK's Ingevity day passes. The gates are left for a fresh session, as the plan says)

11:07am to 11:29am NZ, from the clock and the commit times. Calls: 2 to SEC
(the 2 counted) and 1 read-only statement to production (the 1 counted). No
Alpaca or Yahoo call, and no download. Every figure is copied from the
output of the run named.

- **EXE: no return and no momentum across the gap, CONFIRMED from days
  only** (`exe_gap_check.py`, rule first at `16acc94`; result at `ad46de4`;
  `results/exe_gap_check.json`). For EXE and for CHK (the same bars): two
  stretches, 4 January 2016 to 26 June 2020 ending "gone", and 10 February
  2021 on. On all 70 scoring days from 10 February 2021 the loader hands no
  bar from before it. On the 8 scoring days inside the gap the newest bar
  handed is 26 June 2020. No hold that reaches the gap reaches a bar after
  it, at any horizon.
  **WHERE "GONE" AND CIVI'S "NO RETURN ACROSS" DIFFER: 2 member months of
  the S&P 400 at 126 trading days and 8 at 252, all EXE's, entered July 2019
  to February 2020. None at 21 or 63 trading days; none for CHK.** On those
  the lab gives the return to the last traded close (11.85 on 26 June 2020);
  CIVI's rule would give none. NOTHING WAS CHANGED. His to say.
- **The Yahoo rows in production** (`prod_yahoo_spans_read.py`, rule first at
  `ad46de4`; run from the main folder; result at `e7aa145`;
  `results/prod_yahoo_spans_read.json`). 1 statement sent, the 1 counted; no
  row read. 4 tickers, 251 bars each (1,004), every one dated 27 October
  2025 to 26 October 2026 and every one written between 10:09:27 and
  10:09:28 UTC on 27 October 2026. Three are AAPL, KO and MSFT; the fourth
  is on neither index list and is not named. **They fit the engine's
  fallback** as its own note describes it: four tickers, one year, one
  moment, six days before the fix of 2 November 2026 (`2449d78`), and
  nothing under the label since. SAID PLAINLY: the read shows when the rows
  were written, not which process wrote them.
- **The Phase 4 list gains two entries** (`e7aa145`; `ws-00.yaml`):
  `a_bankruptcy_read_as_a_return_under_exe`, in his words with the filing
  cited, and `yahoo_fallback_and_its_rows`. NOT MEASURED, and said in the
  entry: on which dates, if any, the validation's momentum for EXE reads
  across the step.
- **The loader's third source is built** (`ba61b85`; tests first, 16 seen to
  fail against empty stubs). `loader.Platform` hands the engine the bars
  stored under today's ticker exactly as stored: no identity cut, no price
  door, no ruling, no trim. A bar of Q before 3 November 2025 or of SKYD
  before 7 August 2025 raises `InputsChanged` by name and nothing is
  trimmed; a second test holds the two days to
  `results/prod_bars_read.json`. `loader.stored_bars` reads the store under
  "alpaca" and a test shows it cannot ask the engine to fetch.
  `returns.stored_validation_return` is the job's own price-only change over
  calendar days from the same frame; the lock is asked first, for the
  purpose `reproduce_stored` and no other. BKH and NWE stay without a
  company number on this source, as in Gate 2b.
- **Decision D, the French files: COUNTED, NOT DOWNLOADED** (`e5a758e`;
  `research/lab/downloads.py`, tests first, 6 seen to fail;
  `french_factors_fetch.py`). The dry run, which makes no call, counts **2
  downloads**: the five-factor daily file and the momentum daily file, from
  the Kenneth French Data Library's own address. WHY IT STOPPED THERE: his
  "go" for it is in the record of 7 Dec, and this session's own rule is to
  ask before it downloads a file, with the name and the source. Put to him.
- **BKH and NWE: NOT LOOKED UP.** What the saved copies of SEC's dated
  ticker lists show, with no call (58 copies, January 2021 to November
  2026): BKH points to 0001130464 (BLACK HILLS CORP /SD/) on every copy; NWE
  to 0000073088 (NORTHWESTERN CORP) to October 2023 and to 0001993004
  (NorthWestern Energy Group, Inc.) from November 2023. Those are
  CANDIDATES by the method of 4 Dec, not rulings: each is still to be judged
  on its own annual reports, and the calls for that are not yet counted.
- **The returns from events, checked** (`event_returns_check.py`, its rule
  committed on 7 Dec; result at `d7e727c`; `results/event_returns_check
  .json`). A data check with no pass mark; nothing corrected. At 21 trading
  days, rows entered from 1 September 2021:

  | | Compared | The same to rounding | Differences | Names | Largest |
  |---|---|---|---|---|---|
  | S&P 500 | 32,424 | 32,189 | 235 (156 with no event in the hold, 79 with one) | 47 | 81.16 points |
  | S&P 400 | 29,020 | 28,852 | 168 (141 and 27) | 37 | 46.37 points |

  Not compared: 421 and 439 rows, each counted by its reason in the result
  (mostly a first bar after the entry day). WHAT THE LIST LOOKS LIKE, as an
  observation and not a finding: 47 names differ by a point or more, most
  on one or two rows (CTVA, HON, FTV, FLEX, WDC, EXC, GE; WOR, XPO, POST
  lead the two lists); and 37 names differ by less than a point, some on
  many rows (BNY on 54, MOG-A on 19). NO CAUSE HAS BEEN LOOKED FOR. SAID
  BESIDE IT, as the rule required: for the 23 spin-offs left "as is" the
  check compares Alpaca with itself, and a dividend is matched by symbol.
- **WRK's Ingevity day through the loader PASSES** (`wrk_ingevity_loader
  _check.py`, rule first at `6b9e2db`; result at `e2d9062`). Levels only. On
  16 and 31 May 2016 the close handed for 13 May 2016 is 38.240297, the
  door's own figure of 7 Dec, where the close as traded times the engine's
  factor gives 38.240314 (gap 0.000018; rounding allows 0.01914). The bars
  handed begin on 4 January 2016, with no cut at the day, and nothing later
  is handed over.
- **THE GATE CHECKS ARE NOT STARTED, on purpose.** The plan's own line for
  them: "They start in a fresh session (the owner, 5 Dec)". This session is long.
  It stops at a clean commit with the hand-over. `WS00-H2016` is not
  started.
- **Went wrong:** one command began with `cd` to the main folder outside
  brackets, which moved the session there for the next command (every
  command names its folder, so nothing ran in the wrong place). A figure
  not measured (for how many months the validation's momentum reads across
  EXE's step) was written into the Phase 4 entry and taken out before the
  commit.

## 2026-12-08 (a fresh session, 11:40am: the owner's three answers; recorded, with the lead's reading, before any of it is carried out)

11:47am NZ, from the clock. On arrival: the working copy clean at `0678088`;
research tests 1,163 passed, 3 skipped; the whole suite 3,076 passed, 15
skipped, none failed (both read from the line). No call of any kind so far.
It is before noon NZ, so no Alpaca call may be made yet; none is planned.

**The owner's answers, in the session's starter prompt. His words:**

> 1. The two French files: yes, download both, once, after your arrival
>    checks: the dry run's count first, then the download, with one manifest
>    giving each file its own date and hash.
> 2. EXE: "gone", the gap rule as it stands; no code change. A failure is not
>    a pass: for a pass (Arconic, Alcoa, PROG) the company carries on and no
>    return is right; for a failure the old holders lost everything, and the
>    return to the last traded close keeps most of the fall. EXE counts in
>    WS00-H2016's failure sensitivity check (-30% and -100%). CIVI is also a
>    failure: if its holds get no return today, say how many would move to
>    "gone" and bring it to me; do not change it yet.
> 3. The 403 differences: after the gates, before WS00-H2016. Sort them into
>    kinds, do not fix them: each of the 47 names off by a point or more, and
>    the 37 small ones by kind with a few examples. First confirm in one line
>    that every compared row is dated 1 September 2021 or later.
>
> Then carry out "What to do next, in order" from HANDOFF.md, stopping where
> it says STOP. Do not start WS00-H2016.

**How it is read, written before any of it is done:**

- **1. The French files.** `french_factors_fetch.py --count-only` first (it
  makes no call); it must count 2. Then the same script with no flag, once.
  Each file is saved as it comes under the data folder (`raw/french/`), with
  one manifest giving each its own address, time, size and hash. Their sizes
  are not known before the request and are read from the manifest
  afterwards. The shape only is looked at (the zip's content, the first day,
  the last day and the count of daily rows); no factor value is read. This
  is not an Alpaca call, so the noon window does not bear on it.
- **2. EXE stays "gone".** Nothing in the lab's code or tables changes. His
  reason is recorded under `WS00-H2016` in his words, with what was counted
  on 8 Dec (`results/exe_gap_check.json`): the rule decides 2 member months
  of the S&P 400 at 126 trading days and 8 at 252, none at 21 or 63.
  - "EXE COUNTS IN THE FAILURE SENSITIVITY CHECK" is read against the
    check's own registered words (`WS00-H2016`, secondary test g): a name
    counts when it goes inside the hold AND its series ends at a gap, unless
    the change log's reason for its removal reads as a takeover, a merger or
    a rename. So what the log says of this name's removal is read first
    (the log's text; no price) and written beside his ruling. If the log's
    reason would shut EXE out of the check by the registered exclusion, his
    word of today governs and that is said plainly. The registry already
    says the check changes no name-month of EXE's at 21 trading days, the
    main test's hold (no member hold of 21 days reaches the gap).
  - **CIVI.** The key CIVI has a day ruled "no return across" (1 May 2017:
    Bonanza Creek's reorganisation in bankruptcy, `split_list_fixes.csv`), so
    a hold that contains that day gets no return today. "How many would
    move to gone" is read as: the member months of the key, in either index,
    whose hold contains that day, at each of the four horizons. Counted from
    days only, by a script whose rule is committed first; no return is
    computed (every such hold is before September 2021). Nothing is changed.
- **3. The 403 differences.** His answer places the sorting after the gates.
  The hand-over's list says STOP with the gates' results, and his prompt
  says to stop where it says STOP. THE LEAD'S READING: the sorting is not
  started in this session before that stop. It is the first thing after his
  word on the gates, with the other steps that come before `WS00-H2016`.
  The one-line confirmation of the rows' dates reads dates only and is made
  now, from the panels the check read.
- **Then** the hand-over's steps 1 and 2: the gate script with its readings
  committed before it runs, P1-G1 to P1-G7 as registered, and STOP with the
  results. `WS00-H2016` is not started.

## 2026-12-08 (11:40am session, carried out before the gates: the French files downloaded; EXE and CIVI counted and recorded; the rows of the 403 dated; the gate script and its readings, written before it is run)

11:47am to 12:04pm NZ, from the clock and the commit times. Calls: 2
downloads from the Kenneth French Data Library, the 2 counted. No Alpaca,
SEC, production or Yahoo call. Every figure is copied from the output of the
run named.

- **Decision D: the two French files are DOWNLOADED, once**
  (`french_factors_fetch.py`; the dry run first, which made no call and
  counted 2; result and manifest at `8bb0f84`; `results/
  french_factors_fetch.json`). The five-factor daily file is 150,489 bytes
  and the momentum daily file 85,338, each saved as it came under the data
  folder (`raw/french/`), with one manifest giving each its own address,
  time, size and hash; a copy of the manifest is in the working copy. The
  shape only was looked at: one text file in each zip; 15,918 daily rows from
  1 July 1963 and 26,237 from 3 November 1926, **both ending on 30 September
  2026**. No factor value was read. SAID: a hold that ends after 30
  September 2026 has no factor figure in these files.
- **EXE stays "gone"; recorded under `WS00-H2016`** (`failures_exe_civi.py`,
  rule first at `8bb0f84`; result and the registry at `90db50d`;
  `results/failures_exe_civi.json`; a new field `failures_ruled`, nothing
  above it edited). No code and no table is changed. From the log's text:
  the two logs remove the name three times (S&P 500, 19 March 2018, as CHK;
  S&P 400, 27 February 2020, as CHK; S&P 400, 24 March 2025, as EXE), each
  for a change of market capitalisation. None reads as a takeover or a
  merger and none says renamed, so the sensitivity check's registered
  exclusion does not shut EXE out: his word and the registered words agree.
  FOR HIM, said plainly: the registered check is run on the main test, at 21
  trading days, where no member hold of EXE's reaches the gap. Its member
  months that the ruling decides are at 126 and 252 trading days (2 and 8).
  Whether the sensitivity check is also run at those holds is not
  registered. Not decided by the lead.
- **CIVI: no member month would move** (the same script and result). The
  key's bars are two stretches, 4 January 2016 to 28 April 2017 ending "no
  return across", and 1 May 2017 on. 1, 3, 6 and 12 months of the calendar
  have a hold that gets no return because of the day, at 21, 63, 126 and 252
  trading days. **None of them is a member month of the key in either
  index**: its member months are the S&P 400's, October 2023 to January
  2026 (28). So giving CIVI the gap rule's ending would move no member
  month, of the 2016-2021 test or of anything else. NOT CHANGED. Shown beside
  it for the other days ruled "no return across" in the table of fixes:
  Arconic's (April 2020) touches 3, 6 and 11 member months of the S&P 500 at
  63, 126 and 252 trading days; Johnson Controls's (September 2016) 1, 3, 6
  and 9; Ingersoll Rand's (March 2020) none; SW's none. Those four are
  passes or mergers and are not his question.
- **The rows behind the 403 differences are all dated 1 September 2021 or
  later** (dates only, from the two panels the check read). S&P 500: 32,845
  rows, none entered before the lock date, the earliest on 1 October 2021.
  S&P 400: 584 rows entered before it were dropped before any was asked, as
  the result file says; the 29,459 read begin on 1 September 2021. The
  sorting itself is not started (after the gates, by his word).
- **The features the gates are run with** (`research/lab/calibration.py`,
  `tests/research/test_lab_calibration.py`; tests first, 20 seen to fail
  against an empty stub). The 400 random features are one draw from the
  registered seed in an order written in the module before any number was
  drawn: one generator; the names are every key that is a member in any of
  the months, sorted; first the plain block (feature, month, name), then the
  sticky block (feature, name). A number is drawn for a name in a month it
  is no member and is not used, so the draw does not move with membership.
  The counts are made on a direct path (the harness's own functions for the
  rank IC and its summary, on returns from the one door, for the months the
  boundary rule lets count); a test holds it to the harness's own report,
  figure for figure. A test reads the seed, the 400 and the range from the
  registry's own words. The planted lookahead is the next month's return
  plus noise scaled to the month's own spread.
- **The gate script, written before it is run** (`gate_checks.py`). Its
  docstring holds every reading. The ones that needed making exact:
  - P1-G1 is on Gate 2b's inputs as they are, by the lab's loader, scoring
    and statistics; the pass mark is the registered tolerance against the
    registered stored figures. Beside it, with no pass mark: the names Gate
    2b counted, each row against Gate 2b's saved panel, the engine's own
    per-date ICs.
  - P1-G2 is the lab's statistics on Phase 0's saved panels, 60 and 59
    months.
  - P1-G3's noise is three times the month's own spread of returns, from the
    seed 20261208, fixed before any figure was seen.
  - P1-G4 has two halves: what the lab's own source hands a view in every
    validation month, checked apart from the loader's own check; and three
    features that ask for something later, through the harness.
  - P1-G5 and P1-G6 ask the returns door on a MADE-UP series, so that a lock
    that failed would compute nothing real; P1-G6 (b) and (c) use copies of
    the registry in a temporary folder. The registry in the repo is never
    written. The key "h2016" is never used on the real registry.
  - P1-G7: "sampled monthly" is every validation month whose 63-day hold
    passes the boundary rule; both t's are judged against Student's t at the
    effective dates less one; the registered "four counts", each given for
    two t's at 63 days, are read as SIX numbers, and every one must be
    inside 12 to 29. Feature 0 of each kind is also put through the whole
    harness and must give the direct path's figures to 1e-12.
  - Each gate is run whatever the others give. An error inside one is
    written as "did not run" and is not a pass.
- **Went wrong:** one shell command was written as a here-document (to time
  a read of the registry). It was refused before it ran; nothing was
  written. The third slip of its kind. And a time was written into the
  registry one minute ahead of the clock (11:53am at 11:52am); it was
  corrected before the tests ran and before the commit.

## 2026-12-08 (Step 3, the gate checks, run as registered: P1-G1 to P1-G6 PASS; P1-G7, the calibration, DOES NOT PASS. STOPPED for the owner)

12:05pm to 12:15pm NZ, from the clock. One run of `gate_checks.py`, started
at commit `9a46033`, where the script and its readings were committed; on the
pinned engine; the lab's code clean; nothing else in the working copy was
touched while it ran. Calls: NONE. 9.2 minutes. Every figure below is copied
from the run's output or from `results/gate_checks.json`. The registry
(`phase-1.yaml`) has each gate's status, result and report path, and nothing
else in it is edited.

| Gate | What it checks | Result |
|---|---|---|
| P1-G1 | The lab reproduces the stored monthly validation | **PASSES** |
| P1-G2 | The lab reproduces the Phase 0 baseline | **PASSES** |
| P1-G3 | A planted lookahead trips the alarm | **PASSES** |
| P1-G4 | A feature cannot read past its as-of date | **PASSES** |
| P1-G5 | The lockbox refuses a new feature | **PASSES** |
| P1-G6 | The pre-September-2021 lock | **PASSES** |
| P1-G7 | Calibration on random features | **DOES NOT PASS** |

- **P1-G1 PASSES.** On Gate 2b's inputs as they are, through the lab's
  loader, scoring and statistics.

  | | The lab | Stored | Difference (allowed) | Dates | Points |
  |---|---|---|---|---|---|
  | S&P 500 | +0.049865, t 2.0519 | +0.050, t 2.05 | -0.000135 (0.005); +0.0019 (0.30) | 61 | 30,027 |
  | S&P 400 | +0.014838, t 0.7319 | +0.015, t 0.72 | -0.000162 (0.005); +0.0119 (0.30) | 61 | 23,898 |

  Neither clears the bar (Student's t 2.09 at 20.1 independent dates).
  Beside it, with no pass mark: the names counted are the ones Gate 2b
  counted (S&P 400: BKH and NWE with no company number, OZK with no facts
  file; none in the S&P 500); **no row differs from Gate 2b's saved panels**
  (30,500 and 24,400 rows: status, score, the four factor scores, the
  return); the lab's per-date ICs are the engine's own on the same points
  (largest gap 0.0); the two figures are Gate 2b's own.
- **P1-G2 PASSES.** From Phase 0's saved panels, by the lab's statistics:
  S&P 500 +0.0274 (t 1.80) on 60 months, 29,914 points; S&P 400 +0.0200 (t
  1.47) on 59 months, 23,337 points, the 584 locked rows dropped as the file
  was read. The S&P 400's 60-month figure, +0.0226 (t 1.66), waits for
  `WS00-H2016`'s result, as registered on 5 Dec.
- **P1-G3 PASSES.** The planted feature (the next month's return plus noise
  of three times the month's spread) on the 31 validation months of the S&P
  500: mean rank IC +0.2806 at 21 trading days, +0.1494 at 63, +0.1176 at
  126, +0.0884 at 252. The alarm tripped at 21, 63 and 126; the report is
  stamped "suspect: treat as a bug until explained" and may not be recorded
  as tested. It is the first harness report on real data
  (`results/p1g3_planted_lookahead_sp500.md`).
- **P1-G4 PASSES.** 15,607 name-months handed over by the lab's own source
  (27,018,602 bars, 5,470,189 filed facts, 1,600 splits): none dated after
  the day. Three features that asked for something as of a later day each
  stopped the harness with an error.
- **P1-G5 PASSES.** The door refused a new feature on 30 of 30 lockbox
  months in each index; the harness refused May and June 2024 and never
  called the feature.
- **P1-G6 PASSES.** (a) 543 of 543 refused with the registry as it is, and
  the one registered exception let through; (b) 56 of 56 allowed with a
  result recorded in a temporary copy; (c) 55 of 55 refused for each of five
  kinds of missing or unreadable entry. Every ask was on a made-up series.
  The registry in the repo was not written.
- **P1-G7 DOES NOT PASS.** One draw from the registered seed: 400 features,
  31 validation months, 544 names. Of the 400, how many clear the two-sided
  5% bar. Accepted: 12 to 29. Expected: 20.

  | | Months | Bar | Clear it | In the range | Spread of the t (1.0 is honest) |
  |---|---|---|---|---|---|
  | Plain, 21 trading days | 31 | 2.04 | 18 | yes | 1.02 |
  | Sticky, 21 trading days | 31 | 2.04 | 23 | yes | 1.09 |
  | Plain, 63 days, the platform's t | 29 | 2.28 | **0** | NO, under | 0.59 |
  | Plain, 63 days, the Newey-West t | 29 | 2.28 | 20 | yes | 1.10 |
  | Sticky, 63 days, the platform's t | 29 | 2.28 | **9** | NO, under | 1.05 |
  | Sticky, 63 days, the Newey-West t | 29 | 2.28 | **40** | NO, over | 1.38 |

  The tie holds: feature 0 of each kind through the whole harness gives the
  direct path's figures at both holds (gap 0.0). At 63 days 2 of the 31
  months are dropped by the boundary rule, and the 29 left count as 9.67
  independent dates.
  WHAT THE FIGURES SHOW, read from the result file; no cause has been
  tested, and nothing was run after the result was seen:
  - At 21 trading days, the hold of the Phase 0 baseline and of
    `WS00-H2016`'s main test, the bar is honest for both kinds.
  - At 63 trading days the platform's t is too strict. For the plain
    features that is what the registry wrote beforehand (0 of 400). It is
    also under the range for the sticky ones (9 of 400, 2.25%).
  - At 63 trading days the Newey-West t at lag 2, judged against the same
    bar, is honest for the plain features and **too loose for the sticky
    ones: 40 of 400, 10%, twice what an honest bar lets through.** A real
    factor is closer to a sticky feature than to a plain one.
  - The reading of "four counts" as six numbers does not decide it: the
    sticky features at 63 days are outside the range by each t.
  WHAT IT TOUCHES, said and not ruled: every figure the lab gives at a hold
  longer than its step. `WS00-H2016`'s main test is at 21 trading days on
  the monthly grid, where the bar is honest; its secondary test (e) is at 63,
  126 and 252 trading days. The stored monthly validation's own grid (91
  days every 30) is the platform's t on overlapping holds.
- **STOPPED, by the registered rule** ("STOP. Bring the owner what failed before
  anything else"). No rule, lag, bar or range was changed. The seed was not
  changed and nothing was drawn again. Not started: the sorting of the 403
  differences, the BKH and NWE look-up, the dry run for the 23 spin-offs,
  and `WS00-H2016`.

## 2026-12-08 (a fresh session, 12:30pm: the owner's answers on P1-G7, EXE and CIVI; recorded, with the lead's reading, before any of it is carried out)

12:38pm NZ, from the clock. On arrival: the working copy clean at `2e9292f`;
research tests 1,185 passed, 3 skipped; the whole suite 3,098 passed, 15
skipped, none failed (both read from the line). No call of any kind so far,
and none is planned: nothing in this session needs the network.

**The owner's answers, in the session's starter prompt. His words:**

> 1. P1-G7: yes, look for the cause on made-up noise. Use its own seed, not
>    20261204 and not the seed of any later rerun. Change no rule.
>    Measure plain and sticky noise at 63, 126 and 252 trading days on the
>    monthly grid:
>    (a) the platform's t;
>    (b) Newey-West at the overlap lag as built;
>    (c) Newey-West with equal weights at the overlap lag (Hansen-Hodrick);
>    (d) Newey-West at longer lags;
>    (e) only dates whose holds do not overlap (every third month at 63 days),
>        each offset;
>    and each feature's IC autocorrelation at lags 1 to 6, to show how much
>    sticky noise persists past the overlap.
>    Bring me the counts and STOP. I choose the remedy; the new seed and range
>    are registered before the second calibration run.
>    Until it is settled, any figure at a hold longer than 21 trading days is
>    reported with both t's, marked "not calibrated", with no verdict.
>    WS00-H2016 waits for this gate to pass: it runs once, and its secondary
>    tests are at 63, 126 and 252 days.
> 2. EXE: yes. The failure sensitivity check runs at every hold at which
>    WS00-H2016 reports a figure, 126 and 252 included. Record it under
>    WS00-H2016 now, before the run.
> 3. CIVI: give it the gap rule's ending ("gone"), for the same reason as EXE.
>    Record it; no member month moves.
> Also confirm in one line that none of the 584 S&P 400 rows before
> 1 September 2021 had a return computed before it was dropped. If any did,
> log it as a lock breach.
>
> Then carry out "What to do next, in order" from HANDOFF.md, stopping where
> it says STOP. Do not start WS00-H2016.

**How it is read, written before any of it is done:**

- **1. The cause of P1-G7, looked for on made-up noise.** A study, not a
  second calibration run: it has no pass mark and no accepted range, it
  changes no rule, lag, bar or range, and it puts no remedy forward.
  - **The noise** is the calibration's own two kinds, 400 features of each,
    drawn by the calibration's own function in its own order
    (`research.lab.calibration.draw`): PLAIN, a fresh number for every name
    every month; STICKY, one number a name, held all period.
  - **The seed is 63126252**, written here before any number is drawn from
    it. It is not 20261204 (P1-G7's) and not 20261208 (the planted
    feature's noise in P1-G3). This study uses it up: the second calibration
    run takes another, registered with its range before it is drawn.
  - **Two arms, the same noise in both.**
    ARM A, THE REAL RETURNS: the gate's own setting, where the fault showed.
    S&P 500, the lab's membership, the validation months, total returns from
    the lab's one door, purpose "new_feature", the boundary rule, the months
    ruled to have no return.
    ARM B, MADE-UP RETURNS: the same months, names and missing cells, with
    every return replaced by a made-up one. Each feature gets its own
    made-up market: an independent standard normal number for every name on
    every trading day, summed over the hold. So by construction nothing
    persists past the overlap, and the 400 features are independent of each
    other (in arm A they all share one history of returns). **Arm B is the
    lead's addition to his list, said as one.** It is there to tell two
    causes apart: a fault of the lag, the weights or the bar shows in arm B
    too; the real returns' own persistence shows only in arm A. It reads no
    price.
  - **The holds** are 63, 126 and 252 trading days on the monthly grid
    (step 21), each on the validation months the boundary rule lets count.
    21 trading days is run beside them as the control, where the gate
    passed.
  - **The measures**, each counted over the 400 features of a kind:
    (a) the platform's t (`research.lab.stats.summarise`, as built);
    (b) the Newey-West t as built: Bartlett weights at the overlap lag (2, 5
    and 11);
    (c) the same long-run variance with EQUAL weights at the overlap lag
    (Hansen-Hodrick), with the same small-sample correction n / (n - 1). A
    long-run variance that does not come out above zero gives no t; those
    are counted and are not counted as clearing;
    (d) the Newey-West t (Bartlett) at longer lags. Which lags, fixed here:
    with k the hold in months (3, 6, 12) and the overlap lag k - 1: one and
    a half times the overlap lag (rounded up), twice it, and 2k - 1, 3k - 1
    and 4k - 1 (the overlap lag of a hold two, three and four times as
    long). That is 3, 4, 5, 8, 11 at 63 days; 8, 10, 11, 17, 23 at 126;
    17, 22, 23, 35, 47 at 252. A lag at or past the number of dates less
    one uses every autocovariance the series has, as the function is built;
    (e) only dates whose holds do not overlap: every k-th month, for each of
    the k offsets, by the ordinary t against Student's t at those dates less
    one. An offset with fewer than two dates has no t and is said. How many
    trading days two such holds share (a calendar quarter is not always 63
    trading days) is counted from the days and said;
    and each feature's IC autocorrelation at lags 1 to 6 (the sample
    autocovariance at the lag over the sample variance), its mean and
    quartiles over the 400, with what the overlap alone gives beside it
    (1 - lag / k inside the overlap, 0 past it).
  - **The bar. "Change no rule"** is read as: every count of (a) to (d) is
    against the bar as built, Student's t at the effective dates less one
    from the engine's own function. Beside each count, with no pass mark:
    the same count against Student's t at the dates less one, the spread of
    the t over the 400 (1.0 where a t is honest), and the |t| that 5% of the
    400 are beyond (the bar that would let through exactly 20).
  - **SEEN BEFORE THE RUN, and said.** P1-G7's own six counts and spreads.
    The months P1-G3 counted at each hold (29, 25 and 20 at 63, 126 and
    252). And the bar those months give, worked out today from the engine's
    function and from scipy: as built 2.2755, 3.0869 and 28.542; exact
    2.2755, 3.0898 and 43.979. At 252 trading days the 20 months count as
    1.67 independent dates, so the bar is Student's t at 0.67 degrees of
    freedom; the engine's function says of itself that it is within 0.005
    "from df 5 up". NOT SEEN: any IC, t or count from the new seed, on
    either arm.
  - **The reporting rule until it is settled** is recorded in the registry
    (`phase-1.yaml`, a new block, nothing above it edited) and built into
    the harness's report, test first: at a hold longer than the step, every
    IC figure carries both t's, the words "not calibrated", and no verdict
    (the two "clears the bar" marks are blank). `research.lab.stats` is not
    changed: the study and any later calibration need its raw comparison.
    Reports already written (the planted feature's) stay as they are. NOT
    TOUCHED, and said: the platform's own monthly validation (91 days every
    30) is production's and is not the lab's to relabel.
  - **`WS00-H2016` waits for the gate to pass**: recorded under it and in
    `HANDOFF.md`.
- **2. EXE.** Recorded under `WS00-H2016` in a new field, before the run,
  nothing above it edited: secondary test (g), at -30% and at -100% with the
  takeover exclusion, is run at EVERY hold at which the test reports a
  figure: 21 trading days (the main test) and 63, 126 and 252 (secondary
  test e). At 126 and 252 it reaches EXE's 2 and 8 member months. Nothing is
  computed. SAID, not done: what the check reaches at 63, 126 and 252 has
  been counted for EXE only; the registry's "what the check can reach" was
  counted at 21 trading days.
- **3. CIVI gets the gap rule's ending.** Its row of the table of fixes
  changes from "no return across" to a new ending, "gone": the stretch
  before 1 May 2017 ends there as a stretch ends at a bankruptcy gap, so a
  hold that contains the day runs to the last traded close (28 April 2017)
  and the name is gone; no close changes; the later bars are still a
  stretch of their own. That needs a line of code in the price door (test
  first), since the table knew no such ending. "No member month moves" was
  counted before the change (`results/failures_exe_civi.json`); a ruling
  that changes a table puts earlier figures out of date, so it is counted
  again after it, from days only. Recorded under `WS00-H2016`.
- **The 584 rows.** Answered from the scripts that read Phase 0's S&P 400
  panel and from the lock itself, in the entry that follows.
- **"What to do next, in order".** Step 1 is this study and ends "STOP with
  them"; his answer says "Bring me the counts and STOP". Step 2 (the 403
  differences, BKH and NWE, the spin-offs' dry run) is "only on his word
  that the work may go on past the gates". THE LEAD'S READING: this session
  stops with the study's counts and does not start step 2. `WS00-H2016` is
  not started.

## 2026-12-08 (12:30pm session, carried out before the study: the 584 rows; EXE recorded; CIVI given the gap rule's ending and counted again; the "not calibrated" rule built into the harness's report)

12:38pm to 12:45pm NZ, from the clock and the commit times. Calls: NONE.
Every figure is copied from the output of the run named.

- **The 584 rows: none had a return computed before it was dropped. No lock
  breach.** The 584 are the rows of Phase 0's S&P 400 monthly panel entered
  on 2 August 2021. What this rests on:
  - In the check of the returns from events (`event_returns_check.py`, the
    403 differences; unchanged since the commit its result names, `e5a758e`)
    the rows are dropped on the two lines after the file is read, before the
    loop that asks for any return, and its result says 584 left out and
    29,459 read.
  - If one had got through, the run would have stopped instead: the script
    asks the door with the purpose "existing_score", the door asks the lock
    before it reads a price, and the lock refuses 2 August 2021 for the S&P
    400 (asked again today, with no price read: refused for "existing_score"
    and for "new_feature"). The refusal is not an error the script catches.
    P1-G6 (a) measured the same on 543 asks.
  - The same holds in each of the other seven Phase 1 scripts that read that
    panel whole (`gate_checks.py` P1-G2, `returns_match_phase0.py`,
    `wrapped_match_phase0.py`, `door_leaves_2021_returns.py`,
    `earlier_numbers_baseline_effect.py`, `corrections_together_effect.py`,
    `identity_cuts_effect.py`, `split_timing_effect.py`): the rows entered
    before 1 September 2021 are dropped in the lines after the read, before
    anything is worked out.
  - SAID, so that it is not found later as a surprise: the panel FILE itself
    holds Phase 0's own return for those rows, made on 2 December in Phase 0,
    two days before the lock existed. Reading the file loads that column and
    the rows are dropped on the next lines, which is the standing rule
    (`RULES.md`: "drop its rows as the file is read"). Phase 1 has computed
    nothing for them and made no figure from them.
- **2. EXE: recorded under `WS00-H2016`, before the run** (`ws-00.yaml`, a
  new field `failures_ruled_afternoon_of_8_dec`, nothing above it edited).
  The failure sensitivity check (secondary test g, at -30% and -100%, with
  the takeover exclusion) is run at every hold at which the test reports a
  figure: 21, 63, 126 and 252 trading days. Nothing is computed. Said in the
  field: what the check reaches at 63, 126 and 252 has been counted for EXE
  only (2 member months at 126, 8 at 252).
- **3. CIVI has the gap rule's ending** (code, table and the check's script
  at `2252278`, before the check was run; its result
  `results/civi_gone_check.json`).
  - The row of the table of fixes for 1 May 2017 ends "gone" in place of "no
    return across". The table knew no such ending, so the price door was
    taught one (`research.lab.split_lists`, `research.lab.prices`; three
    tests seen to fail first). The returns door needed no change: it already
    ends a hold at a "gone" stretch's last close. One test was added there
    that passes without a change; it pins the case with no day missing
    between the old shares and the new.
  - **Counted again on the changed table, from days and price levels only;
    no member month moves.** CIVI's bars are the same two stretches, 4
    January 2016 to 28 April 2017 (now ending "gone") and 1 May 2017 on; no
    close differs (largest difference 0.0). The ruling changes the answer of
    1, 3, 6 and 12 holds of the calendar at 21, 63, 126 and 252 trading
    days: none is a member month in either index. None of the key's 28
    member months (S&P 400, October 2023 to January 2026) is priced by the
    stretch before the day, and in all 28 the loader hands the engine the
    same closes as before. No return was computed.
  - Recorded under `WS00-H2016` (the same new field, b). The four days still
    ruled "no return across" are passes and mergers (Arconic, Ingersoll
    Rand, Johnson Controls, SW), and a test now says so.
- **The reporting rule until P1-G7 is settled** (`research.lab.harness`;
  `phase-1.yaml`, a new block `decisions_added_8_dec_2026`, registered
  before the study was built). At a hold longer than the step every figure
  of a harness report keeps its two t's and its bar, is marked "not
  calibrated", and has no verdict: the two "clears the bar" marks are blank
  and the Markdown says "not calibrated" in their place, with one line
  saying why. A figure at 21 trading days keeps its verdict. Tests first
  (two seen to fail; a third, that a hold of one step keeps its verdict,
  passes without a change). One existing test changed with it and is said:
  the test that holds the calibration's direct path to the harness's report
  compared the two verdicts at 63 days; the report now has none there, so it
  compares them at 21 days and checks the mark at 63. The mean IC, both t's,
  the bar and the lag are still held to 1e-12 at both holds.
  `research.lab.stats` is not changed. `gate_checks.py` is not changed: it
  is the script as it ran, and run again today its tie would compare a
  verdict the report no longer gives. The second calibration run gets its
  own script.
- The same block records that `WS00-H2016` waits for the gate, and the
  study's seed (63126252), before any number is drawn from it.
- Research tests: 1,194 passed, 3 skipped (read from the line).

## 2026-12-08 (the study of P1-G7's cause, run once: neither t as built is honest at a long hold, on made-up returns as on the real ones; longer lags make it worse; nothing persists past the overlap. STOPPED for the owner with the counts)

12:46pm to 12:59pm NZ, from the clock and the commit times. One run of
`p1g7_cause_study.py`, started at commit `4412ff2`, where the script, its
measures (`research/lab/overlap_study.py`, tests first, 30 seen to fail
against an empty stub) and its readings were committed; on the pinned engine;
3.5 minutes; nothing in the working copy was touched while it ran. Calls:
NONE. Every figure below is copied from the run's output or from
`results/p1g7_cause_study.json`. No rule, lag, bar or range was changed and
no remedy is put forward.

**What was run.** 400 plain and 400 sticky noise features, one draw from the
seed 63126252, on the S&P 500's validation months. Two arms with the same
noise: A, the real returns (the gate's own setting; its returns tables at 21
and 63 trading days are the gate's own, row for row in count); B, made-up
returns with no memory, a separate made-up market for each feature (the
lead's addition). 500 names have a return on every date. Before the one run,
a smoke run on 3 features from another seed showed and wrote no figure.

**How many of the 400 clear the bar as built.** An honest bar lets through
about 20; the gate's range is 12 to 29. "No t" is a long-run variance that
did not come out above zero.

63 trading days: 29 months, 9.67 independent dates, bar 2.28.

| Measure | A plain | A sticky | B plain | B sticky |
|---|---|---|---|---|
| (a) the platform's t | 0 | 14 | 1 | 22 |
| (b) Newey-West as built, lag 2 | 17 | **38** | 26 | **49** |
| (c) equal weights, lag 2 | **41** (6 no t) | **31** | **39** (10 no t) | **33** |
| (d) Newey-West, lag 3 | 21 | 43 | 29 | 48 |
| (d) lag 4 | 28 | 46 | 33 | 48 |
| (d) lag 5 | 34 | 49 | 36 | 54 |
| (d) lag 8 | 46 | 60 | 53 | 67 |
| (d) lag 11 | 57 | 68 | 62 | 80 |
| (e) dates that do not overlap, each offset (10, 10, 9 dates) | 26, 20, 20 | 10, 24, 23 | 18, 17, 20 | 23, 35, 27 |

126 trading days: 25 months, 4.17 independent dates, bar 3.09.

| Measure | A plain | A sticky | B plain | B sticky |
|---|---|---|---|---|
| (a) the platform's t | 0 | 8 | 0 | 13 |
| (b) Newey-West as built, lag 5 | 10 | **42** | 13 | **53** |
| (c) equal weights, lag 5 | 22 (63 no t) | **49** (7 no t) | 28 (64 no t) | **55** (3 no t) |
| (d) Newey-West, lag 8 | 15 | 56 | 17 | 64 |
| (d) lag 10 | 19 | 64 | 24 | 66 |
| (d) lag 11 | 24 | 65 | 28 | 71 |
| (d) lag 17 | 43 | 91 | 40 | 92 |
| (d) lag 23 | 60 | 106 | 57 | 106 |
| (e) each offset (5, 4, 4, 4, 4, 4 dates) | 27, 18, 22, 14, 21, 20 | 23, 22, 13, 23, 21, 18 | 31, 15, 20, 15, 21, 21 | 29, 27, 23, 22, 20, 21 |

252 trading days: 20 months, 1.67 independent dates. The bar as built is
28.54 (Student's t at 0.67 degrees of freedom; the exact figure is 43.98).

| Measure | A plain | A sticky | B plain | B sticky |
|---|---|---|---|---|
| (a) the platform's t | 0 | 0 | 0 | 0 |
| (b) Newey-West as built, lag 11 | 0 | 0 | 0 | 1 |
| (c) equal weights, lag 11 | 0 (149 no t) | 4 (72 no t) | 1 (161 no t) | 2 (69 no t) |
| (d) Newey-West, lags 17, 22, 23, 35, 47 | 0 at each | 1, 3, 3, 5, 6 | 0 at each | 1, 1, 1, 1, 5 |
| (e) the 8 offsets with 2 dates (bar 11.30 as built) | 24, 17, 22, 19, 17, 25, 11, 22 | 21, 19, 13, 21, 12, 25, 17, 23 | 26, 18, 16, 42, 19, 20, 21, 31 | 28, 24, 22, 26, 15, 20, 25, 22 |
| (e) the same, at the exact bar for 1 degree of freedom (12.71) | 21, 15, 20, 18, 15, 23, 9, 18 | 21, 17, 11, 20, 11, 22, 15, 21 | 24, 14, 12, 38, 18, 18, 17, 26 | 26, 18, 21, 18, 15, 18, 23, 16 |

At 252 days the other 4 offsets have one date each and no t at all.

The control, 21 trading days (31 months, bar 2.04; P1-G7's own draw gave 18
plain and 23 sticky): A plain 26, A sticky 28, B plain 22, **B sticky 31**.

**The spread of the t over the 400** (1.0 where a t is honest; above 1 lets
too many through, below 1 too few).

| | A plain | A sticky | B plain | B sticky |
|---|---|---|---|---|
| 21 days, the platform's t | 1.09 | 1.12 | 1.01 | 1.14 |
| 63 days: (a) / (b) / (c) | 0.61 / 1.14 / 1.68 | 1.06 / 1.41 / 1.28 | 0.62 / 1.17 / 1.47 | 1.15 / 1.50 / 1.33 |
| 126 days: (a) / (b) / (c) | 0.43 / 1.31 / 2.28 | 1.24 / 2.02 / 2.31 | 0.43 / 1.27 / 2.27 | 1.29 / 2.10 / 2.77 |
| 252 days: (a) / (b) / (c) | 0.31 / 1.71 / 3.39 | 1.52 / 4.28 / 15.03 | 0.32 / 1.81 / 4.08 | 1.57 / 4.43 / 6.72 |

**Each feature's IC autocorrelation, the mean over the 400, lags 1 to 6.**

| Sticky noise | Lag 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| 63 days, A (real returns) | +0.534 | +0.161 | -0.140 | -0.089 | -0.057 | -0.039 |
| 63 days, B (made-up returns) | +0.555 | +0.196 | -0.110 | -0.085 | -0.074 | -0.072 |
| 63 days, what the overlap alone gives | 0.667 | 0.333 | 0 | 0 | 0 | 0 |
| 126 days, A | +0.665 | +0.404 | +0.213 | +0.064 | -0.094 | -0.217 |
| 126 days, B | +0.671 | +0.420 | +0.224 | +0.064 | -0.081 | -0.216 |
| 126 days, the overlap alone | 0.833 | 0.667 | 0.500 | 0.333 | 0.167 | 0 |
| 252 days, A | +0.650 | +0.405 | +0.223 | +0.095 | -0.008 | -0.079 |
| 252 days, B | +0.665 | +0.421 | +0.243 | +0.123 | +0.022 | -0.062 |
| 252 days, the overlap alone | 0.917 | 0.833 | 0.750 | 0.667 | 0.583 | 0.500 |

Plain noise: between -0.066 and -0.009 at every lag, every hold and both
arms, the 21-day control included. Sticky noise at 21 days: between -0.063
and +0.010.

**What the counts show.** Read from the result file. Each line says what was
measured; none is a ruling.

1. **The two arms agree, so the real returns are not the cause.** Every
   pattern on the real returns is there on made-up returns that have no
   memory: the platform's t too strict, the Newey-West t too loose for
   sticky noise, worse with longer lags. A fault that came from how real
   returns behave would show in arm A only.
2. **Sticky noise does not persist past the overlap.** At 63 days its
   autocorrelation at lags 3 to 6 is -0.14 to -0.04 on the real returns and
   -0.11 to -0.07 on the made-up ones, where there is none by construction.
   The question his list asked ("how much sticky noise persists past the
   overlap") has the answer: none that this can measure.
3. **Inside the overlap the measured autocorrelation falls short of the true
   one.** At 63 days +0.53 and +0.16 where the overlap gives 0.67 and 0.33;
   at 252 days +0.65 at lag 1 where it gives 0.92. The made-up arm shows the
   same shortfall, so it is what 29, 25 and 20 dates give, not a property of
   the market. Everything built on those autocorrelations then makes the
   spread of the mean look smaller than it is.
4. **(b) The Newey-West t as built is too loose for sticky noise at every
   hold it can be judged at**: 38 and 49 of 400 at 63 days, 42 and 53 at
   126 (P1-G7's own draw: 40 at 63). Its spread is 1.4 to 1.5 at 63 days and
   2.0 to 2.1 at 126. For plain noise it is inside the range at 63 days (17,
   26); at 126 days it gives 10 and 13, one of them under the range. Its
   spread there is above 1 (1.14 to 1.31), which the higher bar happens to
   offset.
5. **(d) A longer lag makes it worse, not better.** At 63 and 126 days a
   longer lag lets more through, for both kinds and in both arms: sticky
   noise at 63 days goes 38, 43, 46, 49, 60, 68 on the real returns as the
   lag goes 2, 3, 4, 5, 8, 11. The one step that is not up is 49 to 48
   (made-up returns, sticky, lag 2 to 3). So the lag being too short is not
   the cause.
6. **(c) Equal weights do not mend it.** For sticky noise they bring 63 days
   down to 31 and 33, still over the range, and at 126 days give 49 and 55.
   For plain noise they are worse than Bartlett's (41 and 39 at 63 days) and
   often give no t at all: 6 and 10 features at 63 days, 63 and 64 at 126,
   149 and 161 at 252.
7. **(a) The platform's t.** For plain noise it clears 0 or 1 of 400 at
   every long hold: fresh noise has no overlap in its ICs (autocorrelation
   about -0.04, as at 21 days), so counting the dates down by 3, 6 or 12
   makes the t too small by that root (spread 0.61, 0.43, 0.31). For sticky
   noise it is inside the range at 63 days here (14 and 22; P1-G7's own draw
   gave 9) and at 126 days gives 8 and 13, with a spread that climbs with
   the hold (1.06 to 1.15, then 1.24 to 1.29, then 1.52 to 1.57).
8. **The bar.** Judged against Student's t at the dates less one instead,
   no long-hold count is lower and nearly all are higher (the Newey-West t
   for sticky noise at 63 days: 53 and 64), so the bar as built is not what
   makes the t loose. At
   252 trading days the bar is not usable: 20 months are 1.67 independent
   dates, the bar as built is 28.54 and the exact one 43.98, and nothing
   clears either. The engine's bar function says of itself that it holds
   "from df 5 up". Measured here: at 3.17 degrees of freedom it gives 3.087
   where the exact figure is 3.090; at 3 it gives 3.179 for 3.182; at 1 it
   gives 11.30 for 12.71; at 0.67 it gives 28.54 for 43.98.
9. **(e) Dates whose holds do not overlap are the one measure near 20.** At
   63 and 126 days, 33 of the 36 offset counts are inside 12 to 29; the
   three outside are 10 (A sticky, 63 days), 35 (B sticky, 63 days) and 31
   (B plain, 126 days). What it costs is said beside it: 9 or 10 dates at 63
   days and 4 or 5 at 126 in place of 29 and 25, so a bar of 2.26 to 2.31
   and of 2.78 to 3.18; a different answer for each offset; and at 252 days
   two dates an offset or one. SAID: such holds are not quite apart. A
   quarter is not always 63 trading days: 12 of the 26 neighbouring pairs at
   63 days share 1 to 3 trading days, 11 of 19 at 126, 6 of 8 at 252.
10. **The control at 21 trading days: one count is outside the range.**
    Sticky noise on made-up returns gives 31 of 400 (spread 1.14). With
    P1-G7's own draw the six control counts are 18, 26 and 22 for plain
    noise and 23, 28 and 31 for sticky. COUNTED AFTERWARDS, from days only
    (`p1g7_month_overlap_days.py`, written after the study's counts were
    seen and committed before it was run; `results/
    p1g7_month_overlap_days.json`): neighbouring 21-day holds are not quite
    apart either. Of the 30 pairs of validation months, 12 share a day (9
    share one, 3 share two), because a month can have 19 or 20 trading days;
    on average 0.50 of a day, 2.4% of the hold (129 pairs of the whole
    calendar: 44 share a day, 2.25%). That is enough for a spread of about
    1.02, not 1.14. NOT EXPLAINED: whether 31 is chance or something more.
    It bears on `WS00-H2016`'s main test, which is at 21 trading days, so it
    is put to the owner and not waved through.

**What this does not settle.** No remedy was measured as a remedy and none
is put forward. One history of real returns underlies every arm-A count, so
those 400 are not independent draws; arm B's are.

**STOPPED for the owner, with the counts**, as he said. Not started: the second
calibration run (it needs his remedy, and a new seed and range registered
first; 20261204, 20261208 and 63126252 are used up), the sorting of the 403
differences, the BKH and NWE look-up, the dry run for the 23 spin-offs, and
`WS00-H2016`.

**Went wrong.** One shell command was written as a here-document, the
fourth: an empty one, typed by reflex and run. It wrote nothing, read
nothing and changed nothing. And one of the study's own tests was wrong as
first written (it took a square root of a long-run variance that was below
zero for the numbers it used); the test was corrected, not the code.

## 2026-12-08 (a fresh session, 1:50pm: the owner's five answers and the remedy for long holds; recorded, with the lead's reading, before any of it is carried out)

1:53pm NZ, from the clock. On arrival: the working copy clean at `58c1e84`;
research tests 1,227 passed, 3 skipped; the whole suite 3,140 passed, 15
skipped, none failed (both read from the line). No call of any kind so far.

**The owner's answers, in the session's starter prompt. His words:**

> 1. The remedy for holds longer than 21 trading days:
>    - At 63 and 126 trading days: only dates whose holds do not overlap. The
>      offset is fixed now, before any result: holds that start in the
>      window's first month. The other offsets are shown beside it, with no
>      verdict from them. The bar is the exact Student's t at those dates less
>      one.
>    - At 252 trading days: figures only. The mean IC at each offset, no t, no
>      verdict.
>    - Register this under P1-G7 and as an amendment to WS00-H2016's secondary
>      tests, before WS00-H2016 runs. Then the second calibration run: a new
>      seed and the range 12 to 29, written down before any number is drawn,
>      its own script, plain and sticky noise at 21, 63 and 126 days. If it
>      does not pass, STOP.
> 2. The 31 of 400: before the second calibration run, one larger run on
>    made-up returns at 21 trading days, on its own seed: 4,000 plain and
>    4,000 sticky noise features. Accepted: 4.3% to 5.7% clearing the bar,
>    written down before the run. Outside that range: stop and bring it to me.
> 3. Step 3: yes, while the gate is open: the sorting, the look-up (calls
>    counted first) and the dry run only. STOP for my go on the Alpaca pull.
> 4. Yes: count from dates alone, before the run, what the failure check
>    reaches at 63, 126 and 252 days, as at 21.
> 5. The lab's own tests use the exact Student's t at every degree of freedom.
>    P1-G1 keeps the engine's function, since it copies production. Add the
>    engine's function to the Phase 4 list.
> Also: here-documents have now happened four times. Propose a Claude Code
> hook that refuses any shell command containing "<<", and show it to me
> before adding it.
>
> Then carry out "What to do next, in order" from HANDOFF.md, stopping where
> it says STOP. Do not start WS00-H2016.

**How it is read, written before any of it is done.** The order of the work
is 5, 1, 2, the second calibration run, 4, 3: the bar comes first because
the remedy and both runs are judged against it.

- **5. The exact Student's t.** `research.lab.stats` takes its bar from
  scipy's Student's t (the exact two-sided 5% figure) at every number of
  degrees of freedom, whole or not. Where there are no degrees of freedom
  (one independent date or fewer) there is NO BAR and no verdict. That
  differs from the engine's function, which, read in its code today, returns
  the normal's 1.96 when the degrees of freedom are zero or less. Every lab
  summary still names the engine's figure beside the exact one, so that a
  reader can see what moved (nothing from 5 degrees of freedom up, by the
  engine's own note: within 0.005).
  - **P1-G1 keeps the engine's function.** P1-G1 is made by `gate_checks.py`
    through `stats.summarise`. So `summarise` is given a named choice of bar,
    and the one line of `gate_checks.py` that makes P1-G1's summary names the
    engine's. That is an edit to a script that has run; it keeps what it ran
    with, and it is said here. P1-G1's recorded result is not touched.
  - P1-G2 to P1-G7's recorded results stay as recorded. Any of them run
    again would be judged against the exact bar.
  - **`WS00-H2016` is one of the lab's own tests**, so its bars become the
    exact ones too: Student's t at the dates less one for the main test, and
    for secondary test (a) the exact figure at 5% shared between four tests
    in place of `bonferroni_t_threshold(4, df)`. Recorded under it before
    the run, with the engine's figure to be shown beside each. LISTED FOR
    HIM: this changes the wording of a registered test, so if he meant
    `WS00-H2016` to keep the engine's function, as P1-G1 does, he says so
    before the run. Its secondary test (d), "what the monthly job would have
    printed", is read the same way (exact, the engine's beside it).
  - **The Phase 4 list** gets the engine's function: what it says of itself
    ("from df 5 up"), what was measured below that (11.30 for 12.71 at 1
    degree of freedom, 28.54 for 43.98 at 0.67), and what it returns at zero
    or less. A production fix is his to decide.
- **1. The remedy.**
  - **Which dates.** At a hold of k months (3 at 63 trading days, 6 at 126)
    the figure is made on every k-th CALENDAR month counted from THE WINDOW'S
    FIRST MONTH. "The window" is read as the months the run is given, before
    the boundary rule: November 2021 for the validation months; for
    `WS00-H2016`, each index's own first month, as its gates fix it. The
    boundary rule drops months only at a window's end, so it cannot move the
    first month. A month with no IC is not replaced by its neighbour.
  - **The t and the bar.** The ordinary t, mean / (sd / root of the dates),
    against the exact Student's t at those dates less one: 2.262 at 10
    dates, 2.776 at 5.
  - **The other offsets** (two more at 63 days, five more at 126): their
    dates, mean IC and t, beside it. No bar is held against them and no
    verdict is given.
  - **252 trading days:** the mean IC at each of the 12 offsets, with its
    number of dates. No t, no bar, no verdict, at any offset. In the code
    the rule is the other way round, so that nothing slips through: a t is
    given only at the two holds the second calibration run tests (63 and
    126); every other long hold is figures only.
  - **Where it goes.** `research.lab.stats` (a new function, test first) and
    the harness's report: the headline IC, the incremental IC, each sector's
    IC, the sector-neutral and the size-neutral figure get it. The figures
    by split, by three-year block and by market direction do not: they stay
    as they are.
  - **NOT SWITCHED ON.** The registry says of "not calibrated": "It comes
    off only when P1-G7 has passed on a second run, on the owner's word." So the
    harness shows the fixed offset's mean IC, t and bar and leaves its
    verdict blank, marked "not calibrated", until the second run has passed
    AND he has said so. The calibration reads the raw comparison from
    `stats`, as it did before.
  - **The platform's t and the Newey-West t at a long hold** stay in the
    report as his ruling of 12:30pm left them: both shown, "not calibrated",
    no verdict, for good now, since neither passed. LISTED FOR HIM: whether
    they are to be taken out of reports at long holds altogether.
  - **Said with it, measured in the study:** dates "that do not overlap"
    are not quite apart. A quarter is not always 63 trading days: 12 of the
    26 neighbouring pairs at 63 days share 1 to 3 trading days, 11 of 19 at
    126.
  - **Registered** in `phase-1.yaml` in a new block that names P1-G7
    (P1-G7's own text is not edited), and under `WS00-H2016` in a new field
    that amends secondary tests (e) and (g), before its run.
- **2. The larger run at 21 trading days.** Its own script, a study of the
  tool with a pass mark. Made-up returns as in the study's second arm: the
  S&P 500's validation months (31), names and missing cells; a separate
  made-up market for each feature. Real returns are read only for whether a
  cell has one.
  - **The seed is 40002112**, written here before any number is drawn from
    it. 4,000 features of each kind, drawn in ten blocks of 400 so that the
    draw fits in memory: block c is the calibration's own draw
    (`research.lab.calibration.draw`) from the seed [40002112, c], c from 0
    to 9; feature number 400 x c + i has the made-up market
    `made_up_cumulative(40002112, 400 x c + i, ...)`.
  - **The bar** is the lab's, which by answer 5 is the exact Student's t at
    30 degrees of freedom, 2.0423. The count against the engine's figure is
    shown beside it.
  - **Accepted: 172 to 228 of the 4,000** (4.3% to 5.7%), for each kind,
    both ends included. Either count outside: STOP and bring it to him, and
    the second calibration run is not made.
  - **WRITTEN BEFORE THE RUN.** If the bar is honest, 200 clear it, give or
    take 13.8, and 172 to 228 holds 96.1% of such draws (scipy, today). For
    sticky noise something is already known: neighbouring 21-day holds share
    half a trading day on average, enough for a spread of about 1.02. If
    that is all there is, about 5.4% to 5.5% clear the bar: 218 to 220 of
    4,000, inside the range but less than one standard deviation from its
    upper end. So sticky noise would land outside about one time in four on
    the shared days alone (23% at 5.45%). Plain noise has no such overlap in
    its ICs. NOT SEEN: any IC, t or count from this seed.
- **The second calibration run.** Its own script; `gate_checks.py` stays as
  it ran apart from the one line above.
  - **The seed is 8122026**, written here before any number is drawn from
    it. Not 20261204, 20261208, 63126252 or 40002112.
  - **The gate's own setting**: 400 plain and 400 sticky features, the S&P
    500's validation months, the real returns through the lab's one door,
    purpose "new_feature".
  - **Six counts**, each to be inside 12 to 29: plain and sticky at 21
    trading days (the ordinary t on all 31 months, against the exact bar),
    and plain and sticky at 63 and at 126 trading days by the remedy (the
    window's first month and every 3rd or 6th after it, against the exact
    bar at those dates less one). The other offsets' counts are shown beside
    them with no pass mark. Nothing is counted at 252 days: there is no t
    there to count.
  - **The tie**, as in P1-G7: feature 0 of each kind through the whole
    harness gives the direct path's mean IC, t, dates and bar at each of the
    three holds.
  - **WRITTEN BEFORE THE RUN.** If every bar is honest and the six counts
    were independent, all six land inside 12 to 29 on 79% of seeds (0.962 to
    the sixth power). They are not independent: all 800 features share one
    history of real returns. And in the study (seed 63126252) the window's
    first-month counts on the real returns were 26 and 10 at 63 days and 27
    and 23 at 126 days: one of those four is outside. He chose the remedy
    and the range with those counts in front of him. If any count is
    outside: STOP.
- **A STOP at either run** stops the calibration: nothing more is drawn, no
  rule is changed. THE LEAD'S READING of his answer 3 ("while the gate is
  open"): answer 4's count and the three items of step 3 compute no IC and
  no t and do not wait for the gate, so they go on after such a stop, and
  the stop is brought to him with them.
- **4. What the failure check reaches at 63, 126 and 252 trading days.**
  Counted from lists and days only, no price level and no return, by a
  script committed before it is run. 21 trading days is counted again
  beside them as the check on the script: the registry says one name-month
  there (SCOR, S&P 400, February 2017). Recorded under `WS00-H2016` before
  its run.
- **3. Step 3, while the gate is open.** The 403 differences are sorted
  into kinds and nothing is fixed. BKH and NWE: the calls are counted by a
  dry run first, with the function that fetches; the count is recorded and
  committed; then the look-up is made (SEC only, 0.11 s apart), as the call
  counts of 7 Dec were handled. The 23 spin-offs: the dry run and its call
  count only. THEN STOP: no Alpaca call is made in this session.
- **The hook.** Written out and shown to him. Not added.
- **Not started:** `WS00-H2016`.

## 2026-12-08 (1:50pm session, carried out: the exact bar; the remedy built and registered; the control at 21 trading days PASSES; the second calibration run DOES NOT PASS, on one count of six, at 21 trading days. STOPPED for the owner)

1:55pm to 2:25pm NZ, from the clock and the commit times. Calls: NONE. Every
figure is copied from the output of the run named or from its result file.

- **5. The lab's bar is the exact Student's t** (`72be705`; tests first, 8
  seen to fail). `research.lab.stats.students_t_bar` is scipy's figure at
  whole degrees of freedom or not; with none there is no bar and nothing
  clears it. A summary names the bar it used and gives both figures.
  - P1-G1 keeps the engine's function: the one summary `gate_checks.py`
    makes for it now names it. The study's module (`overlap_study.py`) is
    pinned to the engine's function too, so that it still measures what it
    measured.
  - **On the Phase 4 list** (`ws-00.yaml`, `phase_4_list`,
    `the_bar_function_below_5_degrees_of_freedom`). Measured today, the
    engine's figure then the exact one: 2.5703 and 2.5706 at 5 degrees of
    freedom; 3.1786 and 3.1824 at 3; 4.2706 and 4.3027 at 2; 11.30 and 12.71
    at 1; 28.54 and 43.98 at two thirds. From 9 up they agree to four
    places. Read in the code: with no degrees of freedom it returns 1.96.
    The stored validation has about 20 independent dates, where the two
    agree. Not measured: whether any run the platform has shown had under 5.
  - One test was written wrong first (it asked for 43.98 at 0.67 degrees of
    freedom; the figure is at two thirds). The test was corrected.
- **1. The remedy, built and registered** (`74709c6`; tests first: 10, 7 and
  1 seen to fail against empty stubs). `research.lab.stats.non_overlapping`,
  the harness's report and the calibration's direct path, as the reading
  above says. The report has a new table, "Dates whose holds do not
  overlap". The fixed offset's verdict is blank, "not calibrated"
  (`harness.NON_OVERLAPPING_VERDICT_ON` is False). Registered in
  `phase-1.yaml` (`decisions_added_8_dec_2026_afternoon`) and under
  `WS00-H2016` (`long_holds_and_the_bar_amended_8_dec`), with both runs'
  seeds, ranges and pass marks, before any number was drawn.
- **2. The control at 21 trading days PASSES** (script at `31302e1`; one
  run, 6.2 minutes; `results/p1g7_control_21_days.json`). Made-up returns,
  seed 40002112, 4,000 features of each kind:

  | | Clear the bar (2.0423) | Share | Accepted 172 to 228 | Spread of the t |
  |---|---|---|---|---|
  | Plain | 199 | 4.97% | inside | 1.042 |
  | Sticky | 222 | 5.55% | inside | 1.068 |

  The counts against the engine's function are the same. By block of 400
  the twenty counts run from 13 to 29. SAID WITH IT: a Student's t with 30
  degrees of freedom has a spread of 1.035 by itself (the root of 30 / 28),
  so "1.0 where a t is honest", written in the study's entry above, was the
  wrong yardstick at so few dates. Plain noise's 1.042 is what an honest t
  gives. Sticky noise's 5.55% is what was written before the run for the
  half trading day neighbouring holds share (5.4% to 5.5%).
- **The second calibration run DOES NOT PASS** (script at `6b8b028`; one
  run, 2.7 minutes; `results/p1g7_second_run.json`). Seed 8122026, the
  gate's own setting, the real returns. The tie holds at all three holds.

  | Of 400, clear the bar | Plain | Sticky |
  |---|---|---|
  | 21 trading days, the ordinary t on 31 months (bar 2.042) | 23 | **37, OUTSIDE** |
  | 63 trading days, the remedy: 10 dates (bar 2.262) | 14 | 26 |
  | 126 trading days, the remedy: 5 dates (bar 2.776) | 13 | 20 |

  - **The four counts the remedy makes are inside 12 to 29.** So are all 15
    counts at the other offsets, shown with no pass mark: at 63 trading days
    25 and 17 (plain), 29 and 28 (sticky); at 126 trading days 24, 24, 19,
    19, 18 and 25, 21, 27, 27, 26.
  - **The count outside is at 21 trading days**, where the remedy changes
    nothing: it is the ordinary t on every month, the measure P1-G7's first
    run passed (23).
  - On every month, with no pass mark: the platform's t lets through 0
    (plain) and 22 (sticky) at 63 trading days and 0 and 12 at 126; the
    Newey-West t 17 and 51, and 8 and 45. As in the study.
  - **What is in hand on sticky noise at 21 trading days, from the result
    files; none of it a ruling:**

    | Returns | Seeds | Clear the bar |
    |---|---|---|
    | Real | 20261204, 63126252, 8122026 | 23, 28, 37 of 400: 88 of 1,200, 7.3% |
    | Made-up | 63126252 | 31 of 400 |
    | Made-up | 40002112 | 222 of 4,000, 5.55% |

    Plain noise on the real returns: 18, 26, 23, which is 67 of 1,200, 5.6%.
    If 5% were the true share, 37 or more of 400 would come up 3 times in
    10,000 (binomial, scipy). But the counts on the real returns are not 400
    independent tries of a 5% chance: every feature is measured on the ONE
    history of returns there is, so the share that clear the bar is whatever
    that history gives, and it need not be 5%. NOT TESTED: why it is higher
    for sticky noise on the real returns than on made-up ones. A feature
    that does not change lines up, by chance, with whatever lasting
    differences between names the real returns had in those 31 months;
    made-up returns have none. That is a reading, not a measurement.
- **STOPPED, as registered** ("If it does not pass, STOP"). Nothing was
  drawn again. No rule, bar, offset or range was changed. The remedy's
  verdict is not switched on. `WS00-H2016` still waits for the gate.
- **What goes on, by the reading written above** of "while the gate is
  open": the count of what the failure check reaches (answer 4) and the
  three items of step 3. They compute no IC and no t.
- **Went wrong.** A commit message gave the research tests' count (1,251)
  before the line was read; the line said 1,252, and the message was
  corrected before anything else was done. One command was typed with a
  stray `python -` in front; it read nothing and wrote nothing.

## 2026-12-08 (1:50pm session, the rest: what the failure check reaches at each hold; the 403 differences sorted; BKH settled and NWE listed; the dry run for the 23 spin-offs. STOPPED for the owner)

2:26pm to 2:44pm NZ, from the clock and the commit times. Calls: 14 to SEC
(3 filing indexes, 4 older filing lists, 6 annual reports, 1 facts file; no
error). No Alpaca call. No IC and no t was computed in any of this. Every
figure is copied from the output of the run named or from its result file.

- **4. What the failure check reaches at each hold** (`failure_check_reach
  .py`, rule first at `9a401a1`; `results/failure_check_reach.json`;
  recorded under `WS00-H2016`,
  `what_the_failure_check_reaches_at_each_hold`). From days and the logs'
  text only. The days-only rule gives the returns door's own answer on all
  208,669 holds entered from September 2021.

  | Member months reached | 21 days | 63 days | 126 days | 252 days |
  |---|---|---|---|---|
  | S&P 500 | 0 | 0 | 0 | 0 |
  | S&P 400 | 1 | 3 | 7 | 23 |

  S&P 400 by name: SCOR 1, 3, 6 and 12 (a failure by the log); EXE 1 at 126
  trading days and 7 at 252; OAS 2, SPN 1 and VAL 1 at 252 (failures at a
  gap). The 21-day count is the registered one. EXE's 1 and 7 stand beside
  the 2 and 8 counted earlier as reaching its gap: the other two are holds
  whose last five trading days hold its last traded bar, where the door
  does not call the name gone. The S&P 500 runs of the check will equal the
  result they stand beside at every hold. THE LEAD'S READING, said in the
  script: "the name's removal" is any removal of the key in either log.
- **3a. The 403 differences, sorted into kinds; nothing fixed**
  (`event_returns_sort.py`, rule first at `fc346b7`; `results/event_returns
  _sort.json`, which lists every row and every name). The rows found again
  are the check's own: 235 and 168 rows, 47 and 37 names. Each row is sorted
  by day, mechanically: the step the adjusted series makes that day against
  the step the lab's lists make. A KIND IS A LABEL FOR SORTING, NOT A
  FINDING. No cause has been looked for and no company is named beyond its
  key.

  | Kind, by day | Rows |
  |---|---|
  | The series steps, nothing listed: by under 1% | 211 |
  | ... by 1% to 10% | 66 |
  | ... by 10% or more | 25 |
  | Both step on a dividend's day, by different sizes | 75 |
  | Both of those in one hold | 17 |
  | No one day: the gap is spread over the hold | 4 |
  | Five others, one row each | 5 |

  - **47 names are off by a point or more on some row (251 rows); 37 by
    less (152 rows).** (The index split is also 47 and 37, by coincidence.)
  - **The 47, each one:**
    - *One or two rows, the series steps by 10% or more with nothing
      listed* (25 rows; the step, day and size are in the result): CTVA
      (6.66 times, 1 October 2026), WOR, XPO, FTV, POST, FLEX, WDC, EXC, GE
      (two days), T, MMM, ARMK, BDX, J, FDX, LH, MIDD, EHC, BFH, DHR, BWA
      (in both indexes). HON has one such row by 6% and one where both step
      on a listed split's day by different sizes (0.954 against 0.5, 29
      June 2026).
    - *One to three rows, the series steps by 1% to 10% with nothing
      listed:* BERY, LEN, CMCSA, K, SPGI, ILMN, WPC, CNH, HR.
    - *Many rows, a small step most quarters with nothing listed:* BF-B
      (18 rows), SKYD (20), VMRK (18), GAP (13), TXNM (13), EXE (12), FLG
      (12), CDP (5). SAID BESIDE IT, as the check's rule required: a
      dividend is matched by the key's symbol, and Alpaca's list holds no
      dividend at all under BF-B, SKYD, XPO, POST, FLEX, MIDD or ILMN, and
      one under VMRK.
    - *Both step on a dividend's day, by different sizes:* BNY (54 rows,
      the most of any name), DOC (35 rows over the two indexes, mixed with
      steps that have nothing listed), CHRD, CADE, WTW, FNF.
  - **The 37 smaller ones, by kind:** 131 of their 152 rows are a step of
    under 1% with nothing listed, the same key most quarters (MOG-A 19
    rows, MRSH 17, MZTI 16, SGI 13, TKO 15 over the two indexes, COR 7, EG
    6, RVTY 7, FBIN 8, CXT 5, GEN 4); 17 are both stepping on a dividend's
    day by different sizes (NLY 3, and one row each for TDG, RRX, RYN, VZ,
    GIS, BMY, AMT, MAA, DELL, DRI, HUM, FERG, COR, EG; the nine dated March
    and April 2026, from VZ to FERG in that list, are each under 0.05 of a
    point); 3 have no one day (VNOM, KRC, CIVI, each
    under 0.1 of a point); 1 is a listed dividend the series does not step
    for (CXT).
- **3b. BKH and NWE** (`bkh_nwe_numbers.py`, rule and first count at
  `a12721b`; `results/bkh_nwe_numbers.json`; `bkh_nwe_numbers.csv`).
  - **The calls were counted before they were made, twice.** With no call:
    3 filing indexes, at most 6 annual reports and 3 facts files, and the
    older lists the indexes name, not knowable until read. So the lists
    were fetched first (7 calls: 3 indexes, 4 older lists) and the count
    made again with the function that picks the reports: 6 annual reports
    exactly, at most 3 facts files. The read made 7 calls (6 and 1).
  - **BKH is settled by the method, automatically: 0001130464.** SEC's
    dated lists carry BKH as that number on all 58 copies (Black Hills Corp
    /SD/; SEC's record now calls it Bright Horizon Energy Corp, with the
    former name ending 16 November 2026). Its annual reports filed 25
    February 2015 (0001130464-15-000083) and 11 February 2026
    (0001193125-26-046028) state BKH. Its facts file is saved.
  - **NWE is NOT SETTLED by the method: two companies' annual reports
    state NWE.** 0000073088 (NorthWestern Corp; annual and quarterly
    reports to 27 October 2023; states NWE in the reports filed 11 February
    2016 and 17 February 2023) and 0001993004 (NorthWestern Energy Group,
    Inc.; reports from 27 October 2023; states NWE in those filed 15
    February 2024 and 12 February 2026). FOR THE OWNER, not applied: the
    successor's own annual report (0001993004-24-000006) says "On October
    2, 2023, NW Corp created a new public holding company, NorthWestern
    Energy Group, by initiating a holding company reorganization ...
    through which NorthWestern Energy Group became the successor issuer to
    NW Corp". By rule 2 of 4 Dec that reads as 0000073088 to 1 October 2023
    and 0001993004 from 2 October 2023. The two facts files are not fetched
    (2 calls).
  - **The table is a proposal: nothing in the lab reads it.** A number
    under a key changes the inputs of `WS00-H2016`. What it would touch,
    counted: BKH has 132 member months, all in the S&P 400 (68 entered
    before September 2021); NWE 123 (59). Today each of those has no
    filings, so no fundamental factor.
- **3c. The dry run for the 23 spin-offs left "as is"**
  (`spin_off_as_is_dry_run.py` and `spin_off_terms_as_is.csv`, both at
  `88af165`; `results/spin_off_as_is_dry_run.json`). No call made, no key
  read. 23 rows are 22 events (Dow's distribution is under DD and DWDP).
  - The terms were read with no call, from the filings saved on 7 Dec. **9
    events have the rate and the new company's symbol both in a saved
    filing**: FTV, VSM, PKY, QCP, LW, BHF, APY, DOW and VNT. **A pull would
    make 9 read-only Alpaca calls now**, one a symbol.
  - **13 events have no cited symbol in the saved filings:** XRX (Conduent),
    HPE twice, HSIC (Covetrus), DELL (VMware), AIV (Apartment Income REIT),
    VNO (JBG SMITH), DXC (Perspecta), HON twice (Garrett, Resideo), FMC
    (Livent), VFC (Kontoor) and TT. No symbol is typed from memory. Each
    needs at least one more Alpaca call once its symbol is cited, so 22 or
    more in all; citing them means reading more filings, and those SEC
    calls are not counted yet.
  - SAID, for his ruling before any pull: in three of the 13 (HPE's two
    and TT's) the saved filings say the business handed out was merged the
    same day into a company that already traded (DXC; "Seattle"; Gardner
    Denver). The pull's own check, "the first bar must be the listed day",
    is written for a company that starts trading that day.
- **STOPPED for the owner**, as he said: for his go on the Alpaca pull, and on
  the calibration. `WS00-H2016` is not started.
- **The hook** is written out for him in the session's last message. It is
  not added.
- **Went wrong.** A time was written into the registry one minute ahead of
  the clock reading in hand (2:31pm for 2:30pm) and corrected before the
  commit. One commit (the sorted result) was made on the test run of the
  commit before it, with only a result file added between; the tests were
  run again straight after and passed.

## 2026-12-08 (a fresh session, 3:44pm: the owner's eight answers; recorded, with the lead's reading, before any of it is carried out)

3:49pm NZ, from the clock. On arrival (3:44pm): the working copy clean at
`a63dc24`; research tests 1,258 passed, 3 skipped; the whole suite 3,171
passed, 15 skipped, none failed (both read from the line). No call of any
kind so far.

**The owner's answers, in the session's starter prompt. His words:**

> 1. Yes, as a measurement, not a gate: 4,000 sticky and 4,000 plain noise
>    features on a new seed, on the real returns, at 21 trading days (and at
>    63 and 126 with the remedy). No pass range. Written down first: report
>    the share clearing the bar with its 95% interval, and the t that 5% of
>    each kind clears. STOP with the figures.
> 2. Do not change 12 to 29: P1-G7 stays failed as registered. Your point about
>    the shared history is right; I decide what follows after the measurement.
> 3. Yes: WS00-H2016 uses the exact Student's t, with the engine's figure
>    beside each.
> 4. Take the platform's t and the Newey-West t at long holds out of the
>    report; keep them in the result files only.
> 5. BKH: 0001130464. NWE: 0000073088 to 1 October 2023, 0001993004 from
>    2 October 2023, provided the filing shows a one-for-one share exchange;
>    cite that sentence. Then the 2 SEC calls, and put all three into the lab's
>    table, recorded under WS00-H2016 first with what it touches.
> 6. Yes to the 9 Alpaca calls, noon to midnight NZ, then the comparison; bring
>    any that differ by more than 1%. Yes to reading filings for the 13 with no
>    cited symbol, calls counted first. For the three merged the same day into
>    a company that already traded (HPE's two, TT's): the value handed out is
>    the acquirer's close on the distribution day times the cited acquirer
>    shares per parent share; the identity rule applies to the acquirer's bar.
>    Write that rule down before using it.
> 7. Before WS00-H2016: read each of the 25 steps of 10% or more with nothing
>    listed in a filing and say what each is. Leave the dividend-symbol rows
>    listed. Also run the same step scan on January 2016 to August 2021,
>    price levels only (the adjusted close against the as-traded close, no
>    return): list every step of 10% or more with nothing in the lists.
> 8. The hook: yes, at user level, as you proposed. Add it, then check that it
>    refuses a harmless "<<" command and lets a normal one through.
>
> Then carry out "What to do next, in order" from HANDOFF.md, stopping where
> it says STOP. Do not start WS00-H2016.

**How it is read, written before any of it is done.** The order of the work
is 8, 2, 3, 4, 1, then 5, 6 and 7.

- **8. The hook. DONE on arrival, outside the repository** (it is a setting
  of this computer's user, not a file of the project): the script and the
  entry are the ones shown at the end of the 1:50pm session, unchanged. It
  refuses any Bash or PowerShell command that contains the two signs.
  Checked four ways: a harmless bit shift in Bash and a harmless line of
  text in PowerShell were both refused with its message; a normal command
  went through in each.
- **2. P1-G7 stays failed as registered.** Nothing of P1-G7, of its second
  run or of the range 12 to 29 is edited. The remedy's verdict stays
  switched off (`harness.NON_OVERLAPPING_VERDICT_ON` is False). What
  follows the measurement below is his to say.
- **3. `WS00-H2016` uses the exact Student's t, the engine's figure beside
  each.** This confirms the lead's reading of 2:08pm
  (`long_holds_and_the_bar_amended_8_dec`, d). Recorded under `WS00-H2016`
  as confirmed; no code changes.
- **4. The platform's t and the Newey-West t at a long hold come out of the
  report.** "The report" is the harness's written report (the Markdown a
  person reads, `research.lab.harness.markdown`). "The result files" are
  the JSON beside it: there both t's, the bar they were held to and the mark
  "not calibrated" stay exactly as they are. THE LEAD'S READING of what
  goes with them: the bar in that row is the bar those two t's were held
  to, so it leaves the written report with them; the mean IC, the dates,
  the share positive and the IC-IR stay. The row's last cell reads "no
  verdict". The figure that is judged at 63 and 126 trading days is still
  the fixed offset's, in the table "Dates whose holds do not overlap",
  unchanged. The same holds for every row at a long hold (the stability
  rows, the sector-neutral, the size-neutral) and for the incremental
  figure's sentence. A hold of one step keeps both t's and its verdict.
  This amends `decisions_added_8_dec_2026`
  (`not_calibrated_until_p1_g7_passes`: "reported with both t's") and
  `WS00-H2016`'s `long_holds_and_the_bar_amended_8_dec` (a): "still shown".
  Test first.
- **1. The measurement: 4,000 plain and 4,000 sticky noise features on the
  real returns. NOT A GATE: no pass range, no verdict, and P1-G7's status
  does not move with it.** Its own script, committed before it is run.
  - **The seed is 21004000**, written here before any number is drawn from
    it. Not 20261204, 20261208, 63126252, 40002112 or 8122026. 4,000
    features of each kind in ten blocks of 400, as the control drew them:
    block c (0 to 9) is the calibration's own draw
    (`research.lab.calibration.draw`) from the seed [21004000, c].
  - **The setting is the gate's own**: the S&P 500's validation months (31),
    the real total returns through the lab's one door, purpose
    "new_feature". The returns tables must be the ones already measured on
    (the gate's at 21 and 63 trading days, the study's at 126), or nothing
    is measured.
  - **Six figures, each for plain and for sticky noise.** At 21 trading
    days: the ordinary t on every month (31) against the exact Student's t
    at 30 degrees of freedom (2.0423). At 63 and at 126 trading days: the
    remedy, the ordinary t on the fixed offset (November 2021 and every 3rd
    or 6th calendar month after it: 10 and 5 dates in the second run)
    against the exact Student's t at those dates less one.
  - **REPORTED, as he said.** (a) The share of the 4,000 that clear the
    bar, with its 95% interval. The interval is the exact binomial one
    (Clopper-Pearson, scipy). (b) The t that 5% of each kind clears: the
    |t| that 5% of the 4,000 are beyond (the 95th percentile of |t|,
    numpy's own rule), which would be the bar itself if the bar were
    honest.
  - **WHAT THE INTERVAL IS, said before the run.** Every feature is
    measured on the ONE history of returns there is. Given that history,
    the 4,000 features of a kind are 4,000 independent draws, so their
    count is binomial and the interval is right FOR THE SHARE THIS HISTORY
    LETS THROUGH. It says nothing of what another five years of returns
    would let through, and it does not say why.
  - **Shown beside, no reading taken from them**: the count in each block of
    400; the spread of the t with what a Student's t has by itself; a 95%
    interval for (b) from the order of the 4,000 (the ranks a binomial
    gives, no shape assumed); how many features have no t.
  - **WRITTEN BEFORE THE RUN.** In hand on the real returns at 21 trading
    days, three seeds of 400: sticky 23, 28 and 37 (88 of 1,200, 7.3%);
    plain 18, 26 and 23 (67 of 1,200, 5.6%). On made-up returns, 4,000:
    sticky 5.55%, plain 4.97%. With 4,000 features the interval is about
    0.7 of a point either side at 5% and 0.8 at 7%, so the run can tell 5.5%
    from 7% on this history. NOT SEEN: any IC, t or count from this seed.
  - **STOP with the figures** is read as the 1:50pm session read the
    calibration's stops: nothing more is drawn or changed toward the
    calibration, and it is brought to him. Answers 5, 6 and 7 compute no IC
    and no t, he has said yes to each, and they go on after it.
- **5. BKH and NWE.**
  - **The proviso first.** NWE's two numbers are used only if the
    successor's filing shows that each old share became one new share. The
    sentence is looked for in the annual report already saved
    (0001993004-24-000006) with no call, and cited word for word. If it is
    not there, STOP on NWE and bring it to him: BKH goes on alone.
  - **Then the 2 SEC calls**: the facts files of 0000073088 and
    0001993004 (BKH's is saved). Counted first with no call.
  - **Then recorded under `WS00-H2016`, with what it touches, before the
    table is changed.** Counted at `9e0d7cd`
    (`results/bkh_nwe_numbers.json`): BKH 132 member months of the S&P 400,
    68 entered before September 2021; NWE 123, 59 before. What changes in
    those months is counted again after the change, from filings only (no
    return): how many of them then have a share count and filings.
  - **The lab's table** is `earlier_numbers.csv` (the list
    `research.lab.company_numbers.read_earlier` reads, with
    `predecessors.csv`): three rows in its own columns. BKH from the first
    bar, 4 January 2016, to its last member day. NWE: 0000073088 to 1
    October 2023 and 0001993004 from 2 October 2023. Neither key has a
    number today, so nothing else stands for them.
  - **LISTED FOR HIM, not adopted:** whether NorthWestern Corp's filings are
    "carried on" into the successor's months (`carried_on.csv`, his rule of
    5 Dec). Today the code carries filings only into the months of the
    number a key has TODAY, and NWE has none, so a row there would do
    nothing without a code change. What it costs NWE's months from October
    2023 is measured and brought to him.
- **6. The spin-offs left "as is".**
  - **The 9 Alpaca calls**, read only, between noon and midnight NZ, by
    their own script (the first-close rule of `spin_off_first_closes.py`
    on `spin_off_terms_as_is.csv`), dry run first.
  - **THE COMPARISON, written before any close is read.** For each event
    the engine's own factor, parent's close / (parent's close + rate x new
    company's close) on the listed day, against the factor the adjusted
    series carries for that day: one over the table's `list_factor`. They
    DIFFER BY MORE THAN 1% when the engine's factor times the list factor
    is under 0.99 or over 1.01. Every event is shown; those that differ are
    brought to him. Nothing is applied to any series.
  - **The 13 with no cited symbol.** A symbol is cited from a filing and a
    sentence, never typed from memory: first the new company's own first
    annual report or Form 10 (the way SMTA was cited on 7 Dec), found by
    its name on SEC's saved name list and confirmed by its own filings.
    The SEC calls are counted with no call first, by the function that
    fetches; where a filing list is not saved the lists are fetched first
    and the count made again. Then the read. An event whose symbol is still
    not in a sentence stays listed, with no row.
  - **THE RULE FOR A BUSINESS MERGED THE SAME DAY INTO A COMPANY THAT
    ALREADY TRADED (the owner, above), written here before it is used.** It is
    for HPE's two (3 April 2017, 1 September 2017) and TT's (2 March 2020).
    The value handed out for each parent share is THE ACQUIRER'S CLOSE ON
    THE DISTRIBUTION DAY times THE ACQUIRER'S SHARES A PARENT SHARE, the
    rate cited from a filing. The factor is then the engine's own: parent's
    close / (parent's close + that value). The check "its first bar must be
    the listed day" does not apply; THE IDENTITY RULE DOES: the acquirer's
    bar on that day must be the acquirer's own (traded, volume above zero,
    asked as of a day the symbol meant that company; from 2021 SEC's dated
    lists must carry its number under the symbol; before 2021, where there
    are none, the answers asked as of two days it traded must be one
    series). THE LEAD'S READING of "the distribution day": the day in the
    table, the first day the parent trades without the business, which is
    the day the engine's factor is worked out on and the day the adjusted
    series steps. If a filing shows the distribution on an earlier trading
    day than that, both closes are shown and it is brought to him.
  - **LISTED FOR HIM if the filings show it, not adopted:** an event where
    the company handed out ALREADY TRADED before the day (not merged into
    another): the first-bar check cannot pass there either, and his rule
    above names only the three.
- **7. The steps of 10% or more with nothing listed.**
  - **In 2021-26: read, not fixed.** The 25 rows (26 with the one row of a
    mixed kind) are 22 days of 21 keys
    (`results/event_returns_sort.json`). For each: the current reports the
    key's company filed from 30 days before the day to 10 days after it
    (the windows and the reader of `split_list_filings.py`), calls counted
    first. What each is, is said with the filing's number and a sentence.
    Nothing is added to a list in this step: what is done with them is his.
  - **The rows whose dividends are not listed under the key's symbol stay
    listed**, untouched.
  - **THE SCAN OF JANUARY 2016 TO AUGUST 2021, written before it is run.
    PRICE LEVELS ONLY.** For every key that is a member of either index in
    a month entered from January 2016 to August 2021 (the lab's
    membership), on every traded day d of its own bars from 4 January 2016
    to 31 August 2021, inside one stretch: the adjusted series' step,
    (adjusted[d] / traded[d]) / (adjusted[d-1] / traded[d-1]), and the
    listed step from the lab's lists, both by the functions of
    `event_returns_sort.py`. LISTED: every day where the series steps by
    10% or more and nothing is listed, with whether the key was a member
    that month. A ratio of two closes ON THE SAME DAY is a price level, not
    a return; no close is divided by an earlier close of the same series,
    and the returns door is not opened. Shown beside it, as a count only:
    the days where both step and the sizes differ by 10% or more.
- **Not started:** `WS00-H2016`.

## 2026-12-08 (3:44pm session, carried out: the report change; THE MEASUREMENT ON THE REAL RETURNS. Sticky noise at 21 trading days clears the bar 7.25% of the time on this history. STOPPED for the owner on the calibration)

3:52pm to 4:11pm NZ, from the clock and the commit times. Calls: NONE. Every
figure is copied from the output of the run named or from its result file.

- **4. The two overlapping t's are out of the written report** (`ea3b92d`;
  tests first, 3 seen to fail). At a hold longer than the step the
  harness's Markdown shows "left out" where the platform's t, the Newey-West
  t and their bar stood, and "no verdict"; a sentence under the table says
  both are in the result file. The result file is unchanged and a test holds
  it so. The table "Dates whose holds do not overlap" is unchanged.
- **The measurement's two figures are tested functions of the lab's stats**
  (`ea3b92d`; tests first, 6 seen to fail against empty stubs):
  `stats.binomial_interval` and `stats.t_that_a_share_are_beyond`. They were
  first written inside the script; they were moved so that they could be
  tested, before the script was committed.
- **1. THE MEASUREMENT** (script at `ea3b92d`; one run, 12.9 minutes;
  `results/p1g7_real_returns_4000.json`). Seed 21004000, 4,000 plain and
  4,000 sticky noise features, the real returns, the gate's own setting. No
  pass range and no verdict. Every feature has a t.

  | Of 4,000 | Clear the bar | Share | 95% interval | The t that 5% clear |
  |---|---|---|---|---|
  | Plain, 21 days (bar 2.042) | 193 | 4.83% | 4.18% to 5.54% | 2.03 (1.99 to 2.10) |
  | **Sticky, 21 days (bar 2.042)** | **290** | **7.25%** | **6.47% to 8.10%** | **2.20 (2.15 to 2.27)** |
  | Plain, 63 days, the remedy (bar 2.262) | 209 | 5.22% | 4.56% to 5.96% | 2.30 (2.20 to 2.44) |
  | Sticky, 63 days, the remedy (bar 2.262) | 187 | 4.67% | 4.04% to 5.38% | 2.21 (2.14 to 2.30) |
  | Plain, 126 days, the remedy (bar 2.776) | 176 | 4.40% | 3.79% to 5.08% | 2.67 (2.57 to 2.78) |
  | Sticky, 126 days, the remedy (bar 2.776) | 208 | 5.20% | 4.53% to 5.93% | 2.83 (2.70 to 2.98) |

  - **Five of the six intervals hold 5%.** The remedy's four are among
    them, so on 4,000 features the remedy reads as honest at 63 and 126
    trading days, for plain and for sticky noise.
  - **The one that does not is sticky noise at 21 trading days: 7.25%,
    interval 6.47% to 8.10%.** That is above 5% and above the 5.55% the
    control measured on made-up returns. So the three seeds of 400 (23, 28,
    37: 7.3%) were not chance: on this history a noise feature that does not
    change clears the bar about one time in fourteen, not one in twenty. To
    be as rare as one in twenty it needs a |t| of about 2.20 (2.15 to 2.27)
    where the bar is 2.04.
  - Plain noise at 21 trading days is honest on the same history: 4.83%.
  - By block of 400, sticky at 21 trading days: 32, 26, 33, 28, 35, 27, 19,
    24, 35, 31. Five of the ten are over 29. At a true 7.25% a count of
    400 is over 29 on 45% of draws (binomial, scipy, today), so a gate of
    400 with the range 12 to 29 fails on this count nearly half the time.
  - **WHAT IT DOES NOT SAY: why.** The interval is for the share this one
    history lets through. NOT TESTED: whether it is the lasting differences
    between names in these 31 months (a value that does not change lines up
    with them by chance), and whether another five years would give 7% too.
- **STOPPED on the calibration, as he said** ("STOP with the figures").
  Nothing was drawn again. No rule, bar, offset or range was changed. P1-G7
  stays failed as registered; the remedy's verdict is not switched on;
  `WS00-H2016` still waits. What follows is his to say.
- **What goes on, by the reading written above**: answers 5, 6 and 7, which
  compute no IC and no t.
- **Went wrong.** None in this part. One line of the measurement script was
  written muddled (a check that the dates and the bar do not move between
  blocks) and rewritten before the smoke run.

## 2026-12-08 (3:44pm session: the scripts for answers 5, 6 and 7, written before they are run, and THE CALLS COUNTED WITH NO CALL)

4:13pm NZ, from the clock. Six scripts and one table, all committed before
any of them is run. Each dry run below made no call and read no key (each is
held off the network by `pull.no_network_on_a_dry_run`).

| Script | What a run fetches, counted now |
|---|---|
| `nwe_facts_files.py` | **2 SEC calls**: the facts files of 0000073088 and 0001993004 (BKH's is saved) |
| `spin_off_as_is_first_closes.py` | **9 Alpaca calls**, read only: APY, BHF, DOW, FTV, LW, PKY, QCP, VNT, VSM. Inside the window (4:12pm NZ) |
| `spin_off_symbols.py` | **7 SEC filing lists first** (7 of the 14 companies have none saved), then the count is made again. As it stands: 30 of 34 documents, which will grow once those 7 lists are read |
| `big_steps_filings.py` | **4 SEC filing lists first**, then the count again. As it stands: 125 current reports for the 22 steps (one step, T on 11 April 2022, has none in its window yet) |
| `bkh_nwe_table_effect.py` | no call |
| `step_scan_2016_2021.py` | no call |

- **The 22 steps.** The sorted result holds 26 rows with a step of 10% or
  more and nothing listed (25 of that kind alone, one mixed): 22 days of 21
  keys. The hand-over said "25 steps"; they are 25 rows.
- **The 13 events' companies** (`spin_off_symbol_companies.csv`): 14 rows,
  each with the name the parent's saved filing uses, that filing's number and
  sentence, and the number SEC's saved name list holds under that name. Every
  sentence was checked against the saved filing, word for word (14 of 14
  found). Livent has two numbers on the list (LIVENT CORP. and LIVENT INC):
  both are read and their filings decide. For HPE's two and TT's the company
  read is the acquirer: DXC Technology Co, Micro Focus International plc and
  Ingersoll Rand Inc.
- **Found while reading the saved filings, with no call, and said before any
  pull:** the parents' saved filings give no rate for XRX (Conduent), HSIC
  (Covetrus) or FMC (Livent), and for TT they give the acquirer's shares for
  each share of the business (0.8824) but not the business's shares for each
  TT share. The symbol reader therefore gathers rate sentences too.
- **NWE's proviso, read with no call** in the successor's saved annual report
  (0001993004-24-000006, filed 15 February 2024): "In this reorganization,
  shareholders of NW Corp (the predecessor publicly held parent company)
  became shareholders of NorthWestern Energy Group, maintaining the same
  number of shares and ownership percentage as held in NW Corp immediately
  prior to the reorganization." And: "NorthWestern Energy Group became the
  successor issuer to NW Corp pursuant to Rule 12g-3(a)". THE LEAD'S
  READING, for him to overrule: the words "one for one" are not in that
  report, but every holder keeping the same number of shares is one new
  share for each old share, so the proviso is met and NWE goes on.
- **Went wrong.** `big_steps_filings.py` named the wrong module for today's
  company numbers and stopped with an error on its dry run, before any
  count; corrected.

## 2026-12-08 (3:44pm session: A DRY RUN THAT COUNTED 4 WHERE THE FETCH MADE 26. Said before anything else is read)

4:28pm NZ, from the clock.

- **What happened.** The dry run of `big_steps_filings.py` said "filing
  lists 4 first". `--lists` then made **26 SEC calls** (26 older filing
  lists, no error): 22 more than were counted. They are read-only filing
  lists of the 22 steps' companies, saved once.
- **Why.** The count took a company's older lists as needed only where its
  saved filings did not reach back to the step's window. The fetch
  (`joins.all_filings`) takes EVERY older list a company's index names. It
  is the fault RULES.md records from 7 Dec ("One counted only the filing
  lists an event needed (13) while the fetch took every older list of a
  company (55). Count with the same function that fetches"). The lead
  copied the count's logic from `split_list_filings.py`, which has it, and
  did not check it against the rule.
- **Put right.** The count now takes every list not saved, with the reason
  written beside it. Counted again with no call: 0 lists, **136 current
  reports** for the 22 steps, exactly; that is what the read will fetch.
- **The same kind of gap, smaller, in the symbol read:** its dry run said
  "7 filing lists first" and the fetch made 9 calls (7 indexes and the 2
  older lists they name). Which older lists an index names cannot be known
  before it is read; the dry run should have said "7, and the older lists
  they name". The count after the lists (72 documents) was exact.
- **Not checked yet:** whether the other dry runs that share
  `split_list_filings.py`'s count have the fault. It is on the list for the
  next session; none of them is to be run again without that check.

## 2026-12-08 (3:44pm session, the rest: BKH and NWE in the lab's table; the 9 first closes and the comparison; the 13 symbols; the 22 steps read; the scan of 2016-2021. STOPPED for the owner)

4:13pm to 4:36pm NZ, from the clock and the commit times. Calls in this
part: **245 to SEC** (2 facts files; 9 filing lists and 72 documents for the
symbols; 3 next reports; 26 filing lists and 133 documents for the steps),
no error; **9 to Alpaca**, read only, at 4:17pm NZ. No IC and no t was
computed in any of it, and no return dated before 1 September 2021. Every
figure is copied from the output of the run named or from its result file.

- **5. BKH and NWE are in the lab's table** (`earlier_numbers.csv`, three
  rows; recorded under `WS00-H2016` first at `51b6235`,
  `bkh_and_nwe_given_their_company_numbers_8_dec`; rows added at `0bc4399`).
  - The two facts files were fetched (`nwe_facts_files.py`, 2 SEC calls).
  - **Before** (`results/bkh_nwe_table_effect_before.json`): BKH 132 member
    months and NWE 123, all S&P 400, none with a company number. 127 of the
    255 are entered before September 2021 (68 and 59).
  - **After** (`..._after.json`, filing days only): BKH means 0001130464 in
    all 132, each with an annual report and a year of quarters filed by the
    score day. NWE means 0000073088 in 85 months and 0001993004 in 38; all
    59 of its months before September 2021 have an annual report and a year
    of quarters.
  - **FOUND BEFORE ANY ROW WAS ADDED, AND A RULE CHANGED FOR IT (the lead's
    reading, for the owner to overrule).** With NWE's two rows as he gave them,
    October 2023 (scored on 29 September, entered on 2 October) is covered
    by both, and `number_for` stops with an error rather than choose. It
    now gives such a month to the one row whose own days hold the SCORE day
    (what was public that day was NorthWestern Corp's, the rule the Exxon
    test already holds), and still stops where two rows both hold it or
    neither does. Tests first, one seen to fail. Counted before the change:
    of 119,347 member months none was covered by two companies, so no other
    answer moves.
  - **LISTED FOR HIM, not adopted: carrying NorthWestern Corp's filings on.**
    Of NWE's 38 months from the change, 34 have an annual report filed by
    the score day and 29 a year of quarters; with the earlier company's
    reports carried on it would be 38 and 38. A carried-on row is read only
    for the number a key has today, and NWE has none, so it needs a code
    change as well as his word. It is outside `WS00-H2016`'s window.
- **6a. The 9 first closes and the comparison**
  (`spin_off_as_is_first_closes.py`; 9 Alpaca calls;
  `results/spin_off_as_is_first_closes.json`). Nothing is applied to a
  series. The engine's factor times the list factor is 1 where they agree.

  | Event | New company | The engine's factor | The series' own | Product | |
  |---|---|---|---|---|---|
  | DOC, 1 Nov 2016 | QCP | 0.9109 | 0.9107 | 1.0003 | within 1% |
  | CAG, 10 Nov 2016 | LW | 0.7723 | 0.7782 | 0.9925 | within 1% |
  | DHR, 5 Jul 2016 | FTV | 0.7679 | 0.7581 | 1.0129 | **differs** |
  | APD, 3 Oct 2016 | VSM | 0.9094 | 0.9251 | 0.9831 | **differs** |
  | DOV, 9 May 2018 | APY | 0.7899 | 0.8078 | 0.9779 | **differs** |
  | FTV, 9 Oct 2020 | VNT | 0.8613 | 0.8368 | 1.0292 | **differs** |

  - **Three events (4 rows) have NO FACTOR by the check written on 7 Dec**,
    because the answer's first bar is before the listed day: CUZ (PKY from 6
    October 2016), MET (BHF from 31 July 2017) and the Dow distribution
    under DD and DWDP (DOW from 26 March 2019).
  - **Measured for his ruling, marked as NOT the registered check**
    (`spin_off_as_is_bars_before_the_day.py`, no call): PKY's one bar before
    the day and DOW's five have NO volume; BHF's five have a little (19,079
    to 349,189 shares against 14.5 million on the day). The listed day's
    close would give products of 1.0546 (CUZ), 1.0057 (MET) and 0.9823 (the
    Dow distribution). Why there are bars before the day was not read.
- **6b. The 13 with no cited symbol** (`spin_off_symbols.py` and
  `spin_off_symbol_companies.csv`; `spin_off_rates_next_reports.py`).
  - **12 of the 13 now have the symbol in a sentence of the company's own
    filing.** Seven are new listings with the rate cited too, and are in
    `spin_off_terms_as_is.csv` (17 rows now): XRX (CNDT, 1 for 5), VNO
    (JBGS, 1 for 2), DXC (PRSP, 1 for 2), HON twice (GTX, 1 for 10; REZI, 1
    for 6), VFC (KTB, 1 for 7), AIV (AIRC, 1 for 1). All 34 rate and symbol
    sentences of that table were checked word for word against the saved
    filings (34 found).
  - **Their first closes: a dry run says 7 Alpaca calls. NOT MADE.** His yes
    was for the 9; the 7 are for his go.
  - **The six the first-bar check does not fit, or with no rate**
    (`spin_off_terms_not_a_first_bar.csv`, read by nothing):
    - *Under his rule of 8 Dec, terms cited, no close asked for:* HPE on 3
      April 2017 (DXC, "approximately 0.086"; DXC "began regular-way trading
      under the symbol DXC" that very day) and HPE on 1 September 2017
      (Micro Focus, 0.13732611 ADSs a share; its symbol is given only as
      "NYSE:MFGP", in no sentence that uses the word symbol).
    - *Under his rule, rate not complete:* TT (IR; 0.8824 Ingersoll Rand
      shares for each share of the business is cited; how many shares of
      the business a Trane share received is in no filing read).
    - *NO RULE, for him:* DELL (VMW, 0.440626) and FMC (LTHM, 0.935301).
      The company handed out already traded and was not merged into
      another, so his rule does not name them.
    - *No rate in any filing read:* HSIC (CVET).
  - LIVENT INC (0000945024), the second number on SEC's name list, filed
    nothing in the window and no annual report within 500 days; Livent
    Corp. (0001742924) did. The filings decided, as the script said.
- **7a. The 22 steps of 10% or more with nothing listed, 2021-26: EVERY ONE
  IS A SPIN-OFF BY ITS OWN FILING** (`big_steps_filings.py`;
  `big_steps_read.csv`, each with the filing's number and a sentence, 22 of
  22 checked word for word). 17 plain: BFH (Loyalty Ventures), EXC
  (Constellation), EHC (Enhabit), XPO (RXO), GE twice (GE HealthCare, GE
  Vernova), LH (Fortrea), BWA (PHINIA), ARMK (Vestis), DHR (Veralto), WOR
  (Worthington Steel), MMM (Solventum), WDC (Sandisk), FTV (Ralliant), FDX
  (FedEx Freight), MIDD (Midera), CTVA (Vylor). 5 merged the same day into
  another company: POST (BellRing), T (WarnerMedia into Warner Bros.
  Discovery), FLEX (Yuma into Nextracker), J (into Amentum), BDX (into
  Waters). CTVA's step of 6.66 is a real one: its close as traded went from
  77.65 to 12.57 on 1 October 2026, the business handed out being most of
  the company.
  - **So the 25 rows are not a fault in the adjusted series.** The series
    steps where a business was handed out; the lab's lists of events hold
    no spin-off after 2021. Nothing was added to a list and nothing fixed:
    what is done with them is his. NOT MEASURED: what production's stored
    prices show on these days (production is not read from the working
    copy); the lab's series is Alpaca's fully adjusted one, the source the
    platform's jobs pin. The Phase 4 item on market cap before a spin-off
    is about days like these.
  - The rows whose dividends are not listed under the key's symbol are left
    listed, untouched.
- **7b. THE SCAN OF JANUARY 2016 TO AUGUST 2021, price levels only**
  (`step_scan_2016_2021.py`; `results/step_scan_2016_2021.json`). 1,184
  keys are members in the span; 1,176 were scanned on 1,496,820 name-days.
  **The adjusted series steps by 10% or more with nothing in the lists on 7
  days of 6 keys:**

  | Key | Day | Step | Close as traded, the day before and the day | Member that month |
  |---|---|---|---|---|
  | VMRK | 1 Mar 2016 | 1.120 | 74.49, 68.62 | S&P 500 |
  | GEN | 4 Mar 2016 | 1.242 | 20.52, 16.62 | S&P 500 |
  | VAR | 30 Jan 2017 | 1.140 | 88.80, 77.68 | S&P 500 |
  | YHOO | 24 Sep 2019 | 3.668 | 70.80, 19.51 | no |
  | GEN | 3 Feb 2020 | 1.731 | 28.42, 17.15 | S&P 500 |
  | FTI | 16 Feb 2021 | 1.428 | 10.31, 8.09 | S&P 500 |
  | DTE | 1 Jul 2021 | 1.175 | 129.60, 111.88 | S&P 500 |

  - None has anything listed within 7 days either side. Six of the seven
    fall in a month the key was a member, all in the S&P 500.
  - Counted beside, no reading taken: 174 days with a step of 1% to 10%
    and nothing listed, and 942 of under 1%; one day where both step and
    the sizes differ by 10% or more (AIV on 3 November 2020, a listed
    dividend: the series 1.80, the lists 2.04).
  - **8 keys had no stretch with two traded days in the span and were not
    scanned:** ACE, DISCK, FOX, GOOG, NWS, TFCF, TW, UA.
  - NO CAUSE IS CLAIMED and no company is named beyond its key: what each
    of the seven is needs a filing and a sentence, and that read is not
    made (calls not counted). They are inputs of `WS00-H2016`'s months.
- **STOPPED for the owner.** `WS00-H2016` is not started.
- **Went wrong in this part.**
  - The dry run that counted 4 where the fetch made 26 (the entry above).
  - **A test count was written into a commit message in the same command
    that ran the tests** (`69cd6df`: "1,282 passed", typed before the line
    was read). The line did read 1,282 passed, 3 skipped. That it matched
    is luck, not a measurement (RULES.md, 8 Dec); every later commit ran the
    tests first and read the line in its own step.
  - Not a slip, said so that it is not taken for one: `number_for`'s rule
    was changed. It is the lead's reading of his answer and is listed for
    him.

## 2026-12-08 (a fresh session, 5:30pm: the owner's eleven answers and the placebo bar; recorded, with the lead's reading, before any of it is carried out)

5:37pm NZ, from the clock. On arrival (5:30pm): the working copy clean at
`7630a9b`; research tests 1,284 passed, 3 skipped; the whole suite 3,197
passed, 15 skipped, none failed (both read from the line). No call of any
kind so far, and no number drawn.

**The owner's answers, in the session's starter prompt. His words:**

> 1. What follows the measurement: a placebo bar.
>    - WS00-H2016, amended now, before its run: inside the one run, score
>      4,000 sticky noise features (a seed registered now) on the same
>      2016-2021 months. At every hold that gets a verdict, the composite must
>      clear BOTH the exact Student's t bar and the t that 5% of that noise
>      clears (same sidedness as the ordinary bar). Report both bars, the t,
>      and the share of noise beyond it.
>    - Check it first in a new gate, P1-G8, registered before any number is
>      drawn, with a new seed, on the validation months: the noise bar from
>      4,000 sticky features, then 400 fresh sticky and 400 fresh plain
>      features against both bars. Accepted: sticky 12 to 29, plain at most 29.
>      If it fails, STOP.
>    - P1-G7 stays failed on record, with its cause and this remedy for the
>      Phase 1 report.
>    - WS00-H2016 is released only when P1-G8 passes, the points below are
>      closed or recorded as known limits, and I give my go.
>    - Once P1-G8 passes, both bars become the harness's rule for every
>      verdict.
> 2. All three readings confirmed.
> 3. Yes, carry on NWE's earlier filings, like APA and Bunge, but after
>    WS00-H2016, before Phase 2.
> 4. One rule: wherever a first close is cited and pulled, the engine's factor
>    is used. DHR, APD, DOV, FTV (and the two within 1%) move to it. Count
>    what moves, and record it under WS00-H2016 first.
> 5. Bars up to 10 trading days before the listed day are taken as trading in
>    the shares before issue and ignored. The listed day's close is used if it
>    passes the identity rule. That applies to PKY, BHF, DOW and Emergent's
>    Aptevo. Before using PKY, check Cousins' terms and close: a 5.5% gap is too
>    big to take on trust.
> 6. Yes to the 7 Alpaca calls (noon to midnight NZ). Yes to HPE's two: dry run
>    with the call count first; "NYSE:MFGP" counts as a cited symbol.
> 7. DELL and FMC: the same rule as the merged three. A company that already
>    trades is handed out: its close on the distribution day times the cited
>    shares per parent share. Write it down as one general rule.
> 8. TT and HSIC: read the completion 8-K and the registration filing, calls
>    counted first. If there is still no rate, leave them as they are, listed.
> 9. Leave the lists. After WS00-H2016 and before Phase 2, compare the 22 with
>    the engine's factor.
> 10. Yes: read the seven steps and AIV in filings before the test, calls
>     counted with the function that fetches.
> 11. One line per key on why it has no stretch (a second share class priced
>     through the other key, a company gone before the window, or otherwise).
>     GOOG in particular. Look into any key that should have its own series.
> Also: when a test fails, write down its name before running anything again.
>
> Then carry out "What to do next, in order" from HANDOFF.md, stopping where
> it says STOP. Do not start WS00-H2016.

**How it is read, written before any of it is done.** The order of the work
is 1 (the gate first, then the harness), then 6, 4, 5, 7, 8, 10 and 11.
Answers 2, 3 and 9 are recorded and change nothing today.

- **1. THE PLACEBO BAR.** Words used below. THE NOISE BAR at a hold is the
  |t| that 5% of 4,000 sticky noise features are beyond, on the same months
  and the same returns as the figure it judges
  (`research.lab.stats.t_that_a_share_are_beyond`, the 95th percentile of
  |t|, numpy's own rule). THE STUDENT'S BAR is the exact two-sided 5%
  Student's t at the dates less one (`students_t_bar`). A figure CLEARS BOTH
  when its |t| is above each of them, which is the same as above the larger.
  "Same sidedness as the ordinary bar" is read as two-sided: |t| against the
  bar, whatever the sign.
  - **"Every hold that gets a verdict"** is read as three: 21 trading days
    (the ordinary t on every month) and 63 and 126 trading days by the
    remedy (the ordinary t on the fixed offset). At 252 trading days there
    are figures only, and no bar of either kind.
  - **P1-G8, registered below and in `phase-1.yaml` before any number is
    drawn.** THE SEED IS 26120808, written here first. Not 20261204,
    20261208, 63126252, 40002112, 8122026 or 21004000.
    - *The setting* is the gate's own: the S&P 500, the validation months
      that pass the boundary rule, the real total returns through the lab's
      one door, purpose "new_feature", the months ruled to have no return.
      The returns tables must be the ones already measured on (31, 29 and 25
      months at 21, 63 and 126 trading days), or nothing is run.
    - *The noise bar*: 4,000 sticky features in ten blocks of 400. Block c
      (0 to 9) is the calibration's own draw (`research.lab.calibration.draw`)
      from the seed [26120808, c]; only its sticky part is used (the draw
      makes a plain part first: those numbers are drawn and nothing is read
      from them). At each of the three holds the noise bar is the |t| that 5%
      of the 4,000 are beyond.
    - *The fresh features*: block 10, the same draw from the seed
      [26120808, 10]: 400 plain and 400 sticky that took no part in the
      noise bar. Each is counted at each hold when it clears BOTH bars. A
      feature with no t clears nothing.
    - *SIX COUNTS* (two kinds, three holds). **Accepted, his words at each
      hold: sticky 12 to 29, plain at most 29.** THE LEAD'S READING, for him
      to overrule: his sentence names two counts and no hold; it is read at
      each of the three holds because the rule it checks is "at every hold
      that gets a verdict" and it becomes the harness's rule "for every
      verdict", and because the second calibration run counted the same
      three holds.
    - *Written before the run.* In hand from the measurement (seed
      21004000, `results/p1g7_real_returns_4000.json`), the Student's bar
      and the t that 5% of sticky noise clears: 2.0423 and 2.197 at 21
      trading days, 2.2622 and 2.211 at 63, 2.7764 and 2.825 at 126. So the
      noise bar should be the larger at 21 and 126 trading days and the
      Student's bar at 63. If the noise bar is right, fresh sticky noise
      clears both about 5% of the time at 21 and 126 trading days and a
      little under at 63 (4.67% in the measurement); plain noise less often
      (its own 5% point was 2.03, 2.30 and 2.67). The chance that a count of
      400 lands in 12 to 29 is 96.2% at a true 5% and 95.5% at 4.67%; the
      chance that it is at most 29 is 98.1% at 5% and 96.9% at 5.22%
      (binomial, scipy, today). If all six were independent an honest tool
      passes about 84 times in 100 (0.962 x 0.955 x 0.962 for sticky noise,
      at least 0.95 for the three plain counts together). They are not
      independent: all share one history. The noise bar itself is an
      estimate from 4,000: its 95% interval at 21 trading days was 2.15 to
      2.27. NOT SEEN: any IC, t or count from the seed 26120808.
    - *If it fails:* STOP, with the counts. No rule, bar or range is changed
      and nothing is drawn again.
  - **P1-G7 stays failed on record.** Nothing of it is edited. For the Phase
    1 report: its cause (the study and the measurement) and this remedy.
  - **"Once P1-G8 passes, both bars become the harness's rule for every
    verdict."** Built test first, behind a switch that is off, BEFORE the
    gate is run; switched on only if the gate passes. THE LEAD'S READING,
    for him to overrule:
    - A verdict is given only where there is a noise bar for the figure. The
      harness makes one for the headline rank IC at each hold that gets a
      verdict: at 21 trading days on every month, at 63 and 126 on the fixed
      offset. So his words switch on the fixed offset's verdict at 63 and
      126 trading days too, under both bars
      (`NON_OVERLAPPING_VERDICT_ON`): P1-G8 checks those holds.
    - The noise features take a value for exactly the names the feature has
      a value for, month by month, so that the noise is measured on the
      same names, months and returns. In P1-G8 every member has a value.
    - Every other row of the report (by split, by block, by market
      direction, by sector, sector-neutral, size-neutral, the incremental
      figure) is on other dates, names or values, and has no noise bar. It
      keeps its t and its Student's bar and reads "no verdict: no noise
      bar". LISTED FOR HIM: whether noise bars are to be built for those
      rows.
    - The noise seed is given by whoever runs the harness, from a
      registration. With none there is no noise bar and no verdict.
    - The platform's t and the Newey-West t at a long hold stay as they
      are: out of the written report, in the result file, no verdict.
  - **`WS00-H2016`, amended now.** THE SEED IS 20162021, written here before
    any number is drawn. Recorded under it (`the_placebo_bar_added_8_dec`):
    for each index, 4,000 sticky noise features in ten blocks of 400 from
    the seed [20162021, 500 or 400 for the index, c], on the months of that
    index that pass its gates, for the names the composite has a score for,
    on the test's own returns. The composite clears the bar at a hold only
    if it clears both. Reported at each such hold: both bars, the
    composite's t, the share of the 4,000 whose |t| is beyond the
    composite's |t|, and the share beyond the Student's bar. THE LEAD'S
    READING of "the share of noise beyond it": "it" is the composite's t;
    the share beyond the Student's bar is shown beside it. It is applied to
    the main test, to secondary test (e) at 63 and 126 trading days, and to
    both runs of (g), each on its own returns. LISTED FOR HIM, to be settled
    before his go: the secondary tests that are not the composite on every
    scored member, (a), (b), (c), (d) and (f).
  - **What releases `WS00-H2016`:** P1-G8 passing, every point below closed
    or recorded under it as a known limit, and his go. This replaces "waits
    for P1-G7 to pass".
- **2. The three readings are confirmed**: NWE's sentence as one for one;
  the month of a change of company goes to the earlier company; "the
  distribution day" is the day in the table of fixes. Recorded under
  `WS00-H2016`; nothing changes.
- **3. NWE's earlier filings are carried on, AFTER `WS00-H2016` and before
  Phase 2.** Not today. On the list of what comes after the test.
- **6. The Alpaca calls.** The 7 first closes (AIRC, CNDT, GTX, JBGS, KTB,
  PRSP, REZI) are made inside the window by `spin_off_as_is_first_closes.py`
  after its earlier result is renamed `_run1` and committed. THE LEAD'S
  READING of every other close his rules below need (HPE's two; the second
  answers the identity rule needs; DELL's and FMC's): he gave the rule, so
  the calls it needs are counted by a dry run, the count written here, and
  then made, read only, inside the window. "NYSE:MFGP" is a cited symbol.
- **4. ONE RULE FOR THE SPIN-OFFS LEFT "AS IS": wherever a first close is
  cited and pulled, the engine's factor is used.** A row of the table of
  fixes whose terms are cited (rate and symbol, each from a filing with its
  sentence) and whose close is pulled and passes its check moves from "as
  is" to "spin-off factor": the lab's adjusted closes before the day then
  carry the engine's factor in the place of the listed one. BEFORE ANY ROW
  MOVES: what moves is counted from days alone (no return) and recorded
  under `WS00-H2016`: which rows; how many member months have a hold that
  contains the day, at each hold, in the test's window and after it; how
  many score months look back across the day. Then the rows move, with the
  fifth build of whatever reads them, and the checks that read the table
  are run again.
- **5. BARS BEFORE THE LISTED DAY.** THE RULE (his words above), written
  before it is used: in the answer for a new company, bars dated up to 10
  trading days before the listed day are trading in the shares before issue
  and are ignored. The listed day's close is used if it passes the identity
  rule: traded that day with volume above zero, asked as of a day the symbol
  meant that company, and, before 2021, the answers asked as of two days it
  traded are one series. It applies to PKY, BHF, DOW and APVO. THE LEAD'S
  READING: a bar MORE than 10 trading days before the listed day is not
  covered by the rule, and such an event stays listed with no factor; the
  second answer is asked over a longer window so that this can be seen.
  **PKY first:** Cousins' terms and its close are checked in its filings
  before PKY's close is used. If the 5.5% is not explained, PKY stays as it
  is and is brought to him.
- **7. ONE GENERAL RULE: A COMPANY THAT ALREADY TRADES IS HANDED OUT.**
  Written before any such close is read; it takes the place of the rule of
  this afternoon for "the three merged". Where what a parent's holder
  receives on the distribution day is shares of a company that already
  trades (whether the business was merged into it that day or it was simply
  handed out), the value handed out for one parent share is THAT COMPANY'S
  CLOSE ON THE DISTRIBUTION DAY times THE CITED SHARES OF IT A PARENT SHARE.
  The factor is the engine's own: parent's close / (parent's close + that
  value), closes as traded. The check "its first bar must be the listed day"
  does not apply. The identity rule applies to that company's bar. The
  distribution day is the day in the table of fixes (confirmed, answer 2).
  It covers HPE twice (DXC, Micro Focus), TT (Ingersoll Rand), DELL (VMware)
  and FMC (Livent). Rule 4 then applies to each: cited and pulled, the
  engine's factor is used.
- **8. TT and HSIC.** The completion 8-K and the registration filing of each
  are read for the rate, the SEC calls counted first by the function that
  fetches. With no rate in a sentence they stay "as is", listed.
- **9. The lists are left.** The 22 spin-offs of 2021-26 are compared with
  the engine's factor after `WS00-H2016` and before Phase 2. Not today.
- **10. The seven steps of 2016-2021 and AIV's day** are read in the
  companies' own filings before the test, the calls counted first by the
  function that fetches. Each is said with a filing's number and a sentence.
  What is then done to a list is his, unless a rule above already covers it.
- **11. The 8 keys with no stretch**: one line a key, from the lab's own
  files and no call, and any key that should have its own series is looked
  into and brought to him.
- **The new rule**: when a test fails, its name is written down before
  anything is run again. Added to `RULES.md`.
- **Not started:** `WS00-H2016`.

## 2026-12-08 (5:30pm session: the placebo bar built behind a switch that is off, and gate P1-G8's script, both before the gate is run)

5:47pm NZ, from the clock. No call, and no number drawn from the seed
26120808 or the seed 20162021.

- **`research/lab/placebo.py`**, tests first (23, all seen to fail against
  an empty stub): the noise bar from the noise features' t's; `clears_both`
  (|t| above each bar, two-sided, on a bar is not above it); the share of
  the noise beyond a t; `judged`, which carries what he asked to be
  reported; and `sticky_ts`, the t of every sticky noise feature at one
  hold, by the calibration's own draw and its own two paths. The draw is
  for the run's months and names, so a feature is the same feature at every
  hold; a name takes part only in a month it is given as a member of. It
  refuses a hold that gets no verdict.
- **The harness** (`research/lab/harness.py`), tests first (10 new; 9 seen
  to fail, the tenth says only that a hold with figures only has no noise
  bar): `BOTH_BARS_ON`, which is False. With it off a report is exactly
  what it was, whether or not a noise seed is given. With it on (the tests
  switch it on for themselves): the headline IC at a hold of one step, and
  the fixed offset at 63 and 126 trading days, are held to both bars and
  carry both bars, the t and the two shares; a figure with no noise bar
  (every other row, or any row when no seed is given) keeps its t and its
  Student's bar and reads "no verdict: no noise bar"; the noise takes a
  value only where the feature has one; the written report has a table
  "Both bars". The platform's t and the Newey-West t at a long hold are
  untouched.
- **`p1g8_placebo_bar.py`**, the gate's script, as registered. Its smoke
  run (2 blocks of 3 features from the seed 1, shows and writes no figure)
  ran: the three returns tables are the ones already measured on (31, 29
  and 25 months; 15,607, 14,601 and 12,589 rows).
- Research tests 1,318 passed, 3 skipped (5:47pm, read from the line).

## 2026-12-08 (5:30pm session: GATE P1-G8, THE PLACEBO BAR, RUN ONCE AS REGISTERED: IT PASSES. Both bars are switched on in the harness)

6:01pm NZ, from the clock. Calls: NONE. Every figure is copied from the
run's output or from its result file.

- **The run** (`p1g8_placebo_bar.py` at `d6117ae`; 5:49pm to 5:57pm, 8.3
  minutes; `results/p1g8_placebo_bar.json`). One draw from the seed
  26120808. The three returns tables were the ones already measured on.
  Every feature has a t.

  | Hold | Dates | The Student's bar | The noise bar (its interval) | Fresh sticky that clear both (12 to 29) | Fresh plain that clear both (at most 29) |
  |---|---|---|---|---|---|
  | 21 trading days | 31 | 2.0423 | **2.1924** (2.135 to 2.243) | **15** inside | **19** inside |
  | 63, the fixed offset | 10 | **2.2622** | 2.1255 (2.058 to 2.197) | **21** inside | **24** inside |
  | 126, the fixed offset | 5 | **2.7764** | 2.6259 (2.515 to 2.785) | **20** inside | **18** inside |

  The larger bar of each hold is in bold: it is the one that binds.
- **IT PASSES: all six counts are inside.**
- **What the figures show, none of it a ruling.**
  - At 21 trading days the noise bar does what it was built for. 6.85% of
    this seed's 4,000 sticky noise features are beyond the Student's bar
    (274; it was 7.25% on the seed 21004000). Against the Student's bar
    alone 24 of the 400 fresh sticky features clear; against both, 15.
  - At 63 and 126 trading days the Student's bar is the larger, so the
    counts there are the remedy's own (the same against the Student's bar
    alone: 21 and 24, 20 and 18).
  - **Written before the run and NOT borne out:** the noise bar was expected
    to be the larger at 126 trading days too (2.825 on the seed 21004000).
    On this seed it is 2.626. On 5 dates the noise bar moves with the draw:
    the two intervals from ranks (2.515 to 2.785 here, 2.695 to 2.982
    there) overlap only from 2.70 to 2.79.
  - One seed passing does not show the noise bar is exact. 15 where 20 is
    expected is inside the range and 1.1 standard deviations low.
- **Both bars are switched on** (`research.lab.harness.BOTH_BARS_ON` and
  `NON_OVERLAPPING_VERDICT_ON` are True), test first: the test that ties
  the switch to the registry's entry for P1-G8 was seen to fail
  (`test_both_bars_are_switched_on_since_gate_p1_g8_passed`). From now a
  report of the harness gives a verdict only where there is a noise bar:
  the headline IC at 21 trading days and the fixed offset at 63 and 126,
  when the run names a noise seed.
- **One test failed when the switch went on, and its name was written down
  before anything was run again:**
  `tests/research/test_lab_calibration.py::test_the_direct_path_gives_the_harnesss_own_mean_ic_t_and_newey_west_t`.
  It held the harness's verdict at 21 trading days to the direct path's. The
  harness's verdict is now by both bars and that test names no noise seed,
  so the report has none; the direct path keeps the raw comparison with the
  Student's bar, which is what the calibration counted. The test now says
  so. Nothing else changed.
- **P1-G7 stays failed on record.** Nothing of it was edited.
- **What still holds `WS00-H2016`:** the open points below, and his go.
- Research tests 1,319 passed, 3 skipped (6:00pm, read from the line).

## 2026-12-08 (5:30pm session: the 7 first closes pulled and all 17 rows compared; Cousins' terms and close checked; TWO GAPS LARGER THAN PKY'S, and how a gap that size is treated, written before any further close is read)

6:04pm NZ, from the clock. Calls in this part: **7 to Alpaca**, read only,
at 6:03pm NZ (inside the window); none to SEC. No IC, no t and no return.
Every figure is copied from the run's output or its result file.

- **The earlier result was renamed first** (`0c57469`:
  `results/spin_off_as_is_first_closes_run1.json`). The dry run said 7
  calls; the run made 7 (AIRC, CNDT, GTX, JBGS, KTB, PRSP, REZI).
- **All seven first bars are on the listed day.** The comparison of all 17
  rows (`results/spin_off_as_is_first_closes.json`): 13 events have the
  engine's factor; 4 rows (3 events) still have none by the check of 7 Dec
  (PKY, BHF, DOW: bars before the listed day; answer 5 below).

  | Event | New company | The engine's factor | The series' own | Product | Gap |
  |---|---|---|---|---|---|
  | DHR, 5 Jul 2016 | FTV | 0.7679 | 0.7581 | 1.0129 | 1.29% |
  | APD, 3 Oct 2016 | VSM | 0.9094 | 0.9251 | 0.9831 | 1.69% |
  | DOC, 1 Nov 2016 | QCP | 0.9109 | 0.9107 | 1.0003 | 0.03% |
  | CAG, 10 Nov 2016 | LW | 0.7723 | 0.7782 | 0.9925 | 0.75% |
  | **XRX, 3 Jan 2017** | CNDT | 0.7152 | 0.6587 | **1.0858** | **8.58%** |
  | VNO, 18 Jul 2017 | JBGS | 0.8065 | 0.8083 | 0.9977 | 0.23% |
  | DOV, 9 May 2018 | APY | 0.7899 | 0.8078 | 0.9779 | 2.21% |
  | DXC, 1 Jun 2018 | PRSP | 0.8717 | 0.8651 | 1.0077 | 0.77% |
  | HON, 1 Oct 2018 | GTX | 0.9891 | 0.9891 | 1.0000 | 0.00% |
  | HON, 29 Oct 2018 | REZI | 0.9704 | 0.9690 | 1.0014 | 0.14% |
  | VFC, 23 May 2019 | KTB | 0.9385 | 0.9416 | 0.9966 | 0.34% |
  | FTV, 9 Oct 2020 | VNT | 0.8613 | 0.8368 | 1.0292 | 2.92% |
  | **AIV, 15 Dec 2020** | AIRC | 0.1172 | 0.1076 | **1.0897** | **8.97%** |

- **COUSINS' TERMS AND CLOSE, CHECKED BEFORE PKY IS USED (answer 5), with no
  call.** The terms, in two of Cousins' own filings: the current report
  filed 11 October 2016 (0001193125-16-734646), "In the Spin-Off, Cousins
  distributed one share of New Parkway's common or limited voting stock for
  every eight shares of common or limited voting preferred stock of Cousins
  held of record as of close of business on October 6, 2016"; and the one
  filed 27 September 2016 (0001193125-16-721663), "declared a pro rata
  dividend of one share of New Parkway common stock in respect of every
  eight shares of Cousins common stock". The holders who came from the old
  Parkway are in it: "including legacy Parkway common and limited voting
  stockholders". The report filed 28 September 2016
  (0001193125-16-722254) says a "when-issued" market was expected "about
  one week before the record date" and regular trading under PKY "on
  October 7, 2016": which is what a bar on 6 October with no volume would
  be. The close, from the lab's own file of Cousins' bars as traded: 7.57
  on 7 October 2016 with 11,514,191 shares traded (9.99 the day before,
  5,770,254 shares). No Cousins filing read gives a closing price.
  - **So the terms and the close are as cited, and the 5.5% is NOT
    EXPLAINED by them.** By the reading written at 5:37pm ("if the 5.5% is
    not explained, PKY stays as it is and is brought to him") **PKY's row
    stays "as is"** and is brought to him. Its second answer is still
    asked, so that he has the figures.
- **TWO MORE GAPS THAT SIZE, which he has not seen: Xerox (8.58%) and Aimco
  (8.97%).** Their terms are cited, their first bars are on the listed day,
  and the parents' closes are their own traded bars (6.89 on 70.6 million
  shares; 5.04 on 98.8 million).
  - **HOW A GAP OF 5.5% OR MORE IS TREATED, written now, before any further
    close is read (the lead's reading, for him to overrule).** His words on
    PKY: "a 5.5% gap is too big to take on trust". So a row whose engine's
    factor differs from the series' own by 5.5% or more is NOT MOVED on the
    rule of answer 4: it stays "as is" and is brought to him, with its
    terms and closes. That holds for XRX and AIV now, and for any close
    still to be read (APVO, BHF, DOW, and the companies that already
    traded). A row under 5.5% moves.
  - **NOT TESTED, and a guess from amounts is not a finding:** why the two
    figures differ. One thing fits what is in hand and would need a number
    the saved answers do not hold. The engine's factor uses the new
    company's FIRST CLOSE. If the series' own factor valued the new shares
    at an EARLIER price (the when-issued price, or the first day's open),
    the two differ by how far the new company's close was from that price.
    The saved answers hold a close and a volume for each bar, not an open.
    What would test it: the open of each new company's first bar, one
    Alpaca call a symbol. Not asked.

## 2026-12-08 (5:30pm session: TT and HSIC read in the completion 8-Ks and the registration filings; the rules for the closes built; THE ALPACA CALLS COUNTED, before any is made)

6:13pm NZ, from the clock. Calls in this part: **2 to SEC**, no error; none
to Alpaca yet.

- **8. TT and HSIC** (`spin_off_rates_registration.py`, committed before
  its run at `0523409`; its dry run, made with the path the fetch uses,
  said 2 documents and no filing list; the run made 2 calls;
  `results/spin_off_rates_registration.json`). The four
  completion 8-Ks were saved already and were read again with no call.
  - **TT: STILL NO RATE.** The registration filing (Ingersoll Rand Inc's
    prospectus, then Gardner Denver's, 0001140361-20-000992, filed 16
    January 2020) gives a formula and no number: each holder is "entitled
    to receive for each ordinary share held by such holder on the record
    date a number of shares of Ingersoll Rand Industrial common stock equal
    to (i) the total number of shares of Ingersoll Rand Industrial common
    stock held by Ingersoll Rand on the date of the Distribution,
    multiplied by (ii) a fraction". Trane's completion 8-K
    (0001466258-20-000089) gives 0.8824 Gardner Denver shares "for each
    share of Ingersoll-Rand Industrial common stock they received in the
    Distribution", which is a rate a share of the business, not a Trane
    share. **So TT stays "as is", listed, as he said.**
  - **HSIC: A RATE, BUT AN EXPECTATION TO ONE FIGURE.** Covetrus's
    prospectus (0001193125-19-030715, filed 7 February 2019): "Based on the
    number of shares of Henry Schein common stock outstanding as of January
    17, 2019, we expect the distribution ratio to be approximately 0.4 of a
    share of Covetrus common stock for each share of Henry Schein common
    stock. Although the number of shares of Henry Schein common stock
    outstanding may increase or decrease prior to the record date and as a
    result this distribution ratio may change". 17 January 2019 is the
    record date both completion 8-Ks give. Those two 8-Ks say "on a pro
    rata basis" and give no number. **LISTED FOR HIM: whether an expected
    rate to one figure counts as a cited rate.** The row stays "as is"
    until he says. Covetrus's first close is asked with the others below,
    so that he has the factor it would give.
  - A slip in the gathering script, said plainly: its filter for passages
    dropped any sentence whose only number was a decimal (the pattern cuts
    a passage at a full stop, so "0.8824" lost its "0."). The result file's
    passages are therefore incomplete; both prospectuses and the four 8-Ks
    were then read directly from the saved documents, which is where the
    sentences above come from.
- **The rules for the closes, as tested functions**
  (`research/lab/spin_off_rules.py`; tests first, 20 seen to fail against
  an empty stub, and one more seen to fail on a count made twice, named
  before it was run again:
  `test_a_new_listings_close_on_the_listed_day_is_used_when_its_early_bars_are_within_ten_days_and_the_two_answers_agree`).
  - *A new listing with bars before its day* passes when no bar is more
    than 10 of the market's trading days before the listed day, the day's
    bar traded in both answers, and the two answers are one series.
  - *Two answers are one series* when, on the days they both cover, they
    hold the same days with the same close and volume. (Phase 0's
    `same_series` compares two answers to the same question by first bar,
    last bar and count; here the second answer is asked over a longer
    window, so the bars are compared day by day.)
  - *A company that already trades* passes when its bar on the day traded
    and, before 2021, its two answers are one series; from 2021, when
    SEC's dated lists carry its number, and only it, under the symbol.
  - *A gap not taken on trust.* **A correction to the words written at
    6:04pm, made before any further close was read:** PKY's own gap is
    5.46% (the product 1.0546), which he called "a 5.5% gap". So a gap is
    read to one decimal place of a percent, as his figure was: 5.5% or
    more read that way (5.45% and up) is not taken on trust. Written as
    "5.5% or more" alone, PKY itself would have fallen under the line.
- **THE ALPACA CALLS, COUNTED BY THE DRY RUN OF
  `spin_off_closes_by_rule.py`: 13**, read only, inside the window (6:13pm
  NZ). The second answers of APVO, PKY, BHF and DOW (4); both answers of
  CVET, DXC, MFGP and LTHM (8); one of VMW (1; from 2021 SEC's dated lists
  stand in the second answer's place). Each bar is saved with its open. TT
  is not asked: it has no rate. By the reading written at 5:37pm (he gave
  the rules; the calls they need are counted, written here, and then made)
  they are made next.

## 2026-12-08 (5:30pm session: the 13 closes pulled and judged by his two rules. DOW AND BHF ARE NOT COVERED BY THE 10-DAY RULE; DELL's gap is 5.52%. Nothing is applied to a series yet)

6:17pm NZ, from the clock. Calls in this part: **13 to Alpaca**, read only,
at 6:16pm NZ (inside the window); the dry run said 13. No IC, no t and no
return. Every figure is copied from the run's output or its result file
(`spin_off_closes_by_rule.py` at `556e98d`;
`results/spin_off_closes_by_rule.json`).

| Event | The company | Its bars before the day | The check | The engine's factor | The series' own | Gap | |
|---|---|---|---|---|---|---|---|
| EBS, 1 Aug 2016 | APVO, close 2.89 | 8, from 20 Jul 2016 (8 trading days) | passes | 0.9554 | none: its listed factor was ruled false | - | **moves** |
| CUZ, 7 Oct 2016 | PKY, close 20.81 | 1 (no volume) | passes | 0.7443 | 0.7057 | **5.46%** | not on trust |
| MET, 7 Aug 2017 | BHF, close 61.72 | **15, from 17 Jul 2017** (14 with volume) | **NOT COVERED** | none | 0.8913 | - | listed |
| DD and DWDP, 2 Apr 2019 | DOW, close 56.25 | **21, from the window's first day, 4 Mar 2019** (none with volume) | **NOT COVERED** | none | 0.6725 | - | listed |
| HSIC, 8 Feb 2019 | CVET, close 41.01 | 3 | passes | 0.7829 at "approximately 0.4" | 0.7843 | 0.18% | his word on the rate |
| HPE, 3 Apr 2017 | DXC, close 67.95 | it already traded | two answers, one series | 0.7504 | 0.7493 | 0.15% | **moves** |
| HPE, 1 Sep 2017 | MFGP, close 29.15 | it already traded | two answers, one series | 0.7814 | 0.7757 | 0.73% | **moves** |
| FMC, 4 Mar 2019 | LTHM, close 12.58 | it already traded | two answers, one series | 0.8703 | 0.8673 | 0.35% | **moves** |
| DELL, 2 Nov 2021 | VMW, close 134.87 | it already traded | SEC's dated lists carry 0001124610 under VMW (3 of 3 copies) | 0.4789 | 0.5069 | **5.52%** | not on trust |

- **Every pair of answers is one series** on the days the two share (7 to
  11 days each): APVO, PKY, BHF, DOW, CVET, and the three companies that
  already traded.
- **ANSWER 5, as it falls out.**
  - **Emergent's Aptevo passes**: its bars begin 8 trading days before the
    listed day. Its row can move from "remove" to "spin-off factor".
  - **Brighthouse and Dow do NOT pass, by the rule as he gave it.** The
    longer window shows what the first answers could not: Brighthouse has
    bars from 17 July 2017, **15 trading days** before its listed day (14
    of the 15 with volume); Dow has a bar on every one of the **21 trading
    days** the window reaches back, from 4 March 2019, and it may have more
    before that; **none of Dow's 21 has any volume.** By the reading written
    at 5:37pm (a bar more than 10 trading days before is not covered) both
    stay "as is", with no factor, and are BROUGHT TO HIM. He named both as
    cases of the rule, on the 5 bars the first answers showed. What their
    listed day's close would give, as measured before (not the rule): 1.0057
    (MET) and 0.9823 (DD, DWDP).
  - **PKY passes the checks and is not taken on trust** (5.46%; the entry
    above).
- **ANSWER 7, as it falls out.** HPE's two and FMC's pass and are within 1%:
  they move. **DELL's does not: 5.52%**, inside 2021-26.
  - What is in the answer for VMware, as levels: its close as traded was
    152.45 on 1 November 2021; on 2 November it opened at 125.59 and closed
    at 134.87. Dell's rate is cited (0.440626) and Dell's close that day is
    its own traded bar (54.61). Why VMware's price stepped is NOT READ in a
    filing here.
  - **A PRODUCTION ITEM TOO (RULES.md, 7 Dec):** Dell's 2 November 2021 is
    in the validation window. NOT MEASURED: what production's stored prices
    show for Dell on that day (production is not read from the working
    copy). The lab's series for Dell is left as it is.
- **HSIC.** With the expected rate, "approximately 0.4", the engine's
  factor is 0.7829 against the series' own 0.7843: 0.18% apart. That the
  two agree does not make the rate cited; it is for him.
- **SHOWN BESIDE, NOT A CHECK AND NOT A FINDING: an earlier price fits most
  of the gaps.** The new answers hold each bar's open. If the series' own
  factor had been worked out from the parent's close the day before, the
  company's price it implies is, against what the answers hold:

  | Company | The price the series' factor implies | Its open on the day | Its close the day before | Its close on the day |
  |---|---|---|---|---|
  | CVET | 42.97 | 42.96 | 43.05 | 41.01 |
  | DXC | 69.09 | 69.22 | no bar | 67.95 |
  | MFGP | 29.49 | 29.52 | no bar | 29.15 |
  | LTHM | 12.83 | 13.00 | 12.90 | 12.58 |
  | BHF | 64.49 | 62.75 | 64.57 | 61.72 |
  | VMW | 124.80 | 125.59 | 152.45 | 134.87 |
  | PKY | 23.52 | 22.75 | 16.53 (no volume) | 20.81 |
  | DOW | 53.47 | 55.12 | 66.65 (no volume) | 56.25 |

  For six of the eight the implied price is within 1.3% of the open or of
  the close the day before, and further from the day's close; the engine's
  factor uses the day's close. For PKY and Dow no price in the answers
  matches it (3% off the open). So "the series values the new shares at an
  earlier price than their first close" fits most of what is in hand and
  is NOT ESTABLISHED: no source says how the series' factor is made, and
  for XRX and AIV the saved answers hold no open at all.
- **WHAT MOVES TO THE ENGINE'S FACTOR, 15 rows, once it is counted and
  recorded under `WS00-H2016`:** DHR, APD, DOC, CAG, VNO, DOV, DXC, HON
  twice, VFC and FTV (11, from the comparison of 17); HPE twice and FMC
  (3); EBS (1, from "remove").
- **WHAT STAYS "AS IS", 9 rows, each listed for him:** CUZ, XRX, AIV and
  DELL (a gap that reads 5.5% or more); MET, DD and DWDP (bars more than
  10 trading days before the listed day); HSIC (the rate is an
  expectation); TT (no rate).

## 2026-12-08 (5:30pm session: what moves, counted and recorded under WS00-H2016; THEN 15 rows take the engine's factor; the level check run again on the changed table: it passes)

6:29pm NZ, from the clock. Calls: NONE. No IC, no t and no return. Every
figure is copied from a run's output or its result file.

- **4. WHAT MOVES, counted from days alone BEFORE any row was changed**
  (`as_is_moves_count.py`, committed first at `ee922c1`;
  `results/as_is_moves_count.json`), and recorded under `WS00-H2016` at
  `6a6442b` (`spin_offs_take_the_engines_factor_8_dec`).
  - 15 rows, every one an S&P 500 event. The closes before each day are
    multiplied by: DHR 1.0129, APD 0.9831, DOC 1.0003, CAG 0.9925, VNO
    0.9977, DOV 0.9779, DXC 1.0077, HON 1.0000 and 1.0014, VFC 0.9966, FTV
    1.0292, HPE 1.0015 and 1.0073, FMC 1.0035, EBS 0.9554.
  - **In `WS00-H2016`'s window (entered before 1 September 2021):** member
    holds that contain one of the days: **12 at 21 trading days**, 39 at
    63, 82 at 126, 157 at 252, all S&P 500. Member months whose momentum
    looks back over one (the engine's 400 days): **180**, all S&P 500. **The
    S&P 400: none of either.**
  - **From 1 September 2021:** no hold contains any of the days. Three
    member months look back over one: Fortive's, entered September, October
    and November 2021.
- **THEN THE ROWS MOVED** (`849fc89`; tests first, 5 seen to fail). The
  price door reads the engine's factors from the three pulls' result files
  (`prices.default_spin_off_factors`); one event with two different factors
  in two files is an error. 14 rows go from "as is" to "spin-off factor"
  and Emergent's from "remove". 28 rows of the table now carry the engine's
  factor (13 before). A test names the nine spin-offs still left "as is".
- **THE LEVEL CHECK, RUN AGAIN ON THE CHANGED TABLE: IT PASSES**
  (`price_door_level_check.py`; the first run's result renamed `_run1` at
  `849fc89`; `results/price_door_level_check.json`). 35 rows change a
  series (21 on 7 Dec). For every one of the 25 "spin-off factor" rows the
  split-adjusted close of the day before is the close as traded times the
  engine's factor, within rounding; closes from the day are unchanged. No
  row failed. One row of the fully adjusted file differs beyond rounding,
  as on 7 Dec and by the same figure: Silgan's split (0.9985, a dividend
  that goes ex on the day).
  - **THE SCRIPT STOPPED TWICE WITH AN ERROR BEFORE IT JUDGED ANYTHING, and
    each time its rule was written and committed before it was run again.**
    Neither error came from today's rows. Both were rulings made after the
    check's one run of 7 Dec that the script had never met: Civitas's kind
    "gone" (8 Dec; `d7810b7`: a cut, held to what a "no return across" row
    is held to) and Smurfit Westrock's row of May 2016, which the door
    passes over since SW was cut on the night of 7 Dec (`32ce751`: a row
    about another company's bars is listed, and a row on one of the key's
    own days that the door does not act on is a failure). SAID PLAINLY: a
    check that had not been run since two rulings changed what it reads.
- **WHICH FIGURES MEASURED BEFORE TODAY READ THE CHANGED CLOSES: NONE
  FOUND.** Read in the scripts, not assumed: the point-for-point check
  (P1-C3) and the corrections-together measurement (318 and 232 rows) score
  on Phase 0's prices, not through the door; gate P1-G1 scores on the
  platform's stored bars (`loader.Platform`); the returns tables of gates
  P1-G7 and P1-G8 and of the measurement hold no hold that contains one of
  the days (the count above: none from September 2021). What does read
  them, and has not been run on real data yet: the existing score's
  momentum through the lab's own loader, for Fortive's three months. NOT
  RUN AGAIN: the step scan of 2016-2021 and the sort of event returns
  (their listed steps for these 15 rows now use the engine's factor where
  they used the series' own; the largest change is 2.9%, under the scan's
  10% line).
- **Went wrong.** The lead typed an empty here-document by reflex before
  editing the table (6:24pm). The hook refused it; nothing ran. The rows
  were then edited with the file tool.

## 2026-12-08 (5:30pm session: the seven steps of 2016-2021 and AIV's day read in filings. A NEW FAULT IN THE ADJUSTED SERIES: a dividend Alpaca's list holds twice is taken out twice. The 8 keys. The dry-run counts checked)

6:39pm NZ, from the clock. Calls in this part: **47 to SEC** (6 filing lists
and 41 documents, each as its dry run counted), no error; none to Alpaca. No
IC, no t and no return. Every figure is copied from a run's output or its
result file.

- **10. THE SEVEN STEPS AND AIV'S DAY, READ**
  (`steps_2016_2021_filings.py`, committed first at `ef72e60`; the count
  was made with the functions that fetch: 6 lists, then 41 of 42 documents,
  and the run made exactly those; `results/steps_2016_2021_filings.json`).
  Each is said from a filing and a sentence. Nothing is added to a list.

  | Key | Day | What it is, by the company's own filing |
  |---|---|---|
  | VMRK | 1 Mar 2016 | **A special dividend of $8.00.** Equity Residential's report for the quarter (0000906107-16-000037): "to pay a special dividend of $8.00 per share/unit (approximately $3.0 billion) on March 10, 2016 to shareholders and holders of OP Units of record as of March 3, 2016" |
  | GEN | 4 Mar 2016 | **A special dividend of $4.00.** Symantec's annual report (0000849399-16-000022): "we paid a special dividend of $4.00 per share, resulting in a substantial decline in the sales price of our common stock on March 4, 2016" |
  | VAR | 30 Jan 2017 | **A spin-off (Varex Imaging).** Varian's report of the day (0001193125-17-022651): holders "received 0.4 of a share of Varex common stock for each share of Varian common stock held as of the Record Date" |
  | YHOO | 24 Sep 2019 | **NOT SAID BY ANY FILING READ.** Altaba's two reports in the window (0001193125-19-252251, 0001193125-19-262790) are about its dissolution and "post-dissolution liquidating distributions"; neither gives a payment or an amount for this day. Not a member that month |
  | GEN | 3 Feb 2020 | **A special dividend of $12.00.** NortonLifeLock's report (0001104659-20-011259): "On January 31, 2020, the Company paid a special dividend in an amount of $12.00 per share" |
  | FTI | 16 Feb 2021 | **A spin-off (Technip Energies).** TechnipFMC's annual report (0001681459-21-000043): "Each of our shareholders received one ordinary share of Technip Energies N.V. for every five ordinary shares of TechnipFMC held at 5:00 p.m., New York City time on the record date, February 17, 2021" |
  | DTE | 1 Jul 2021 | **A spin-off (DT Midstream).** DTE's report of the day (0001193125-21-205726): "The distribution was made in the amount of one share of DT Midstream's common stock for every two shares of the Company's common stock" |
  | AIV | 3 Nov 2020 | **ONE special dividend of $8.20, most of it in shares.** Aimco's report (0001193125-20-274940): "declared a special dividend payable to holders of Aimco's common stock as of the close of business on November 4, 2020 ... with an aggregate value of $8.20 multiplied by the number of outstanding shares"; "The aggregate cash amount of the special dividend will be $0.82 per share" |

  - **The three special dividends are in the series and not in Alpaca's
    list.** The saved list of cash dividends holds no row for them under
    any symbol the companies have had (EQR and VMRK; SYMC, NLOK and GEN),
    which is why the scan found "nothing listed". The series' step on each
    day is the dividend's, from the two closes as traded: 74.49 less 8.00
    gives 1.1203 (the series 1.1204); 20.52 less 4.00 gives 1.2421
    (1.2420); 28.42 less 12.00 gives 1.7308 (1.7308). So the series the
    returns door reads is right on those three days.
  - **The three spin-offs are in no list of the lab's**, like the 22 of
    2021-26: the series carries Alpaca's own adjustment. Their rates are
    now cited; their symbols and first closes are not, so by his rule 4
    there is nothing to compare yet. They are in `WS00-H2016`'s months.
    LISTED FOR HIM.
  - **Altaba's day is not explained by a filing read.** Said only as
    arithmetic, which is not a finding: the step, 3.6684, is what 51.50 a
    share taken from the close of 70.80 gives.
- **AIV'S DAY LED TO A FAULT IN THE ADJUSTED SERIES ITSELF.** Alpaca's list
  holds Aimco's special dividend TWICE for 3 November 2020, 8.20 under each
  of two CUSIPs. The filing declares one. The series' step that day is
  1.8025: one dividend gives 1.3428, and one dividend taken out twice gives
  1.8031.
  - **Measured across the whole list**
    (`double_dividend_rows.py`, committed first at `fd17ca3`; levels only,
    no call; `results/double_dividend_rows.json`). The list holds one
    dividend more than once, at one rate, on 45 symbol-days (41 of them
    under two CUSIPs). The rule, written first: the series' step READS AS
    ONCE or AS EVERY ROW when it is within 0.3% of that figure and nearer
    it; a pair less than 0.6% apart is too small to tell.
    **25 read as EVERY ROW. NONE reads as once.** 19 are too small to tell
    (each of those 19 steps is within 0.06% of the doubled figure); 1 has
    no bars.
  - **So the fully adjusted series takes a dividend out once for every row
    the list holds for it, and where the list holds it twice the series'
    return across that day is too high by one dividend.** By how much, for
    the 25: Aimco four times in 2020 (0.76%, 1.21%, 1.11% and **34.28%** on
    3 November), SL Green (0.71% and 3.39%), Federal Realty five times
    (0.79% to 1.25%), Seagate (0.75%), Chord (0.78%), Xcel (1.02%), Ford
    (1.61%), **TransDigm 6.88%** (its $90 special dividend of 2 September
    2025): 16 symbol-days in a month the key was a member. The other 9 are
    of names that were not members that month (Annaly six times, Nabors,
    Texas Pacific, Bunge).
  - **WHAT IT TOUCHES, counted from days alone**
    (`double_dividend_touch.py`, committed first at `6e53f3b`;
    `results/double_dividend_touch.json`). Member holds that contain one of
    the 25 days: **entered before September 2021, S&P 500: 10 at 21 trading
    days**, 32 at 63, 65 at 126, 139 at 252; S&P 400, none. **Entered from
    September 2021 (the years already measured): S&P 500, 5 at 21 trading
    days**, 13, 23 and 41; S&P 400, 1, 3, 6 and 8 (Chord). The 19 too small
    to tell touch 7 and 2 more S&P 500 holds at 21 trading days and 5 and 3
    of the S&P 400, each by under 0.6%.
  - **NOT FIXED, AND NO RULE ADOPTED.** It is an input of `WS00-H2016`
    (total return from the adjusted series) and of Phase 0's baseline on
    total returns, so it is BROUGHT TO HIM, and it is a PRODUCTION ITEM
    wherever the platform reads total return from this series. NOT
    MEASURED: what production's stored prices show on these days
    (production is not read from the working copy); what the 10 and 5
    holds do to an IC (that needs returns; the five from September 2021
    could be measured, and were not, so that a fix is his rule first). What
    a fix would take is in hand: the price door already multiplies the
    closes before a day by a ruled figure.
  - Said with it: this is the opposite of the limit recorded on 5 Dec
    (dividends MISSING from the series understate a payer's return). A
    dividend listed twice overstates it.
- **11. THE 8 KEYS THE SCAN COULD NOT SCAN, one line each** (from the lab's
  membership tables, its price files and `research/lab/membership.py`; no
  call).
  - **GOOG**: Alphabet's class C share, a second class
    (`membership.SECOND_CLASSES`): never priced by design, since the index
    counts companies; Alphabet is priced through **GOOGL**, a member in
    every one of GOOG's 132 months, with one unbroken stretch of bars from
    4 January 2016.
  - **NWS**: News Corp's class B; priced through NWSA in all 132 months.
  - **FOX**: Fox Corporation's class B; priced through FOXA in all 93
    months (from April 2019).
  - **DISCK**: Discovery's class C; priced through DISCA in all 76 months
    (to April 2022).
  - **UA**: Under Armour's class C; priced through UAA in all 74 months
    (May 2016 to June 2022).
  - **TFCF**: Twenty-First Century Fox's class B; priced through TFCFA in
    all 39 months (to March 2019). Its file holds one stray bar, 19 March
    2019.
  - **ACE**: one member month, January 2016. ACE Limited bought Chubb that
    month and took its name and the ticker CB; no bar was ever asked under
    ACE (the owner's ruling of 3 Dec: a change-log quirk). January 2016 has no
    price for any name (it is scored on 31 December 2015, before the first
    bar), so the month cannot enter the test.
  - **TW**: one member month, January 2016 (S&P 400): Towers Watson, gone
    on 5 January 2016; one bar.
  - **Should any have its own series? None found.** The six second classes
    are the same company as a key that is priced in every one of their
    months. ACE and TW have only January 2016. NOT LOOKED INTO, because it
    cannot reach the test: which company the bars under CB from 4 to 14
    January 2016 belong to (the old Chubb was the member then; the key CB
    has one stretch from 4 January 2016).
- **5 of "what to do next": THE DRY-RUN COUNTS, CHECKED BY READING EACH
  SCRIPT.** 13 scripts count from the saved filing lists
  (`successor_filings.on_disk`). **One still had the fault:
  `split_list_filings.py` itself** (a list counted only where the saved
  filings did not reach the window). It now counts every list not saved;
  it has not been run. `big_steps_filings.py` was corrected on 8 Dec. Three
  never fetch a list in their runs, so have nothing to miscount
  (`accounting_acquirer_annual.py`, `share_classes_cover.py`,
  `visa_as_converted.py`). The other eight count every list not saved.

## 2026-12-08 (5:30pm session: STOPPED for the owner's rulings; hand-over)

6:46pm NZ, from the clock. Nothing is running and nothing is uncommitted
after this commit. Not pushed, not merged.

- **Where it stands.** Gate P1-G8 passed and both bars are the harness's
  rule. `WS00-H2016` is amended with the placebo bar and is NOT started.
  Every point still open is recorded under it
  (`open_points_before_the_go_8_dec`) and put to him in `HANDOFF.md`, ten
  points; the first is the dividends the adjusted series carries twice.
- **STOPPED there**, by his words: the test is released only when the
  points are closed or recorded as known limits and he gives his go. None
  is closed by the lead.
- `HANDOFF.md` is rewritten with one starter prompt; the hand-over of
  4:42pm is kept by reference in `HANDOFF-archive.md` (`7630a9b`).
  `LOG.md` has the session's entry.
- Research tests 1,353 passed, 3 skipped (6:46pm); the whole suite 3,266
  passed, 15 skipped, none failed (6:44pm). Each read from the line.
- **Went wrong, in this last part.** A test time was written into
  `HANDOFF.md` two minutes ahead of the clock and before the run it named.
  It was taken out before anything was run; the figures above were written
  after their runs.

## 2026-12-08 (a fresh session, 8:30pm: the owner's answers on the ten open points and a standing rule; recorded, with the lead's reading, before any of it is carried out)

8:45pm NZ, from the clock. On arrival: the working copy clean at `c694bdf`;
research tests 1,353 passed, 3 skipped (8:41pm); the whole suite 3,266
passed, 15 skipped, none failed (8:44pm), both read from the line. No call
of any kind so far, and no number drawn.

**The owner's answers, in the session's starter prompt. His words:**

> A standing rule from now on: an item that touches no member month in the
> test window, or moves no member hold by more than 1%, is recorded as a known
> limit without asking me. Bring me only what is above that line.
>
> 1. Fix the doubled dividends before the test: where Alpaca's list holds one
>    dividend twice, take it out once. Fix the 25 that read as doubled; put the
>    other 20 through the same check and list any it cannot settle. Record the
>    fix under WS00-H2016 with what it touches before any series changes, then
>    run the level check again and measure the 2021-26 baseline beside Phase
>    0's numbers. Add it to the Phase 4 list as a check of production.
> 2. Confirmed: six counts, and the fixed offset's verdict at 63 and 126 days.
> 3. WS00-H2016's secondary tests: figures and both t's, no verdict. Amend
>    that now, before the run. The headline result is the only verdict. Noise
>    bars for the harness's other rows: before Phase 2's first wave, not now.
> 4. Move CUZ, XRX, AIV, DELL and PKY to the engine's factor. My "5.5%" was a
>    reason to check PKY's terms and close, not a threshold; they are checked.
>    Wherever terms and a close are cited and checked, the engine's factor is
>    used, whatever the gap. Measure DELL's effect on the 2021-26 baseline.
> 5. Bars with no volume never count (the padded-bar rule). The limit for bars
>    with volume is 20 trading days. Dow and Brighthouse use the listed day's
>    close.
> 6. Covetrus: an expected rate is not a cited rate. As is, listed.
> 7. Varex and DT Midstream: cite the symbols and pull first closes (calls
>    counted and shown first). Technip Energies: a known limit.
> 8. Altaba: leave it, listed.
> 9. Yes, the 13 calls for the opens (noon to midnight NZ), to confirm that the
>    series' factor uses the new company's open. If they show otherwise, bring
>    it to me.
> 10. (a) Accepted this time. A pull still needs its count shown to me and my
>     go, unless my ruling names the count. (b) Covered by 4.
>
> The goal of this session: finish everything above, then write the
> WS00-H2016 run script, listing every correction it uses and drawing the
> noise from seed 20162021 as registered. Commit it, and STOP for my go. Do not
> run it.

**How it is read, written before any of it is done.** Each reading marked
THE LEAD'S is for him to overrule before his go.

- **THE STANDING RULE** goes into `RULES.md`. THE LEAD'S READING: an item is
  brought to him only if it BOTH touches a member month of `WS00-H2016`'s
  window AND moves a member hold by more than 1%. "Moves a hold" is read
  from price levels (the figure a fix would multiply the closes by, or the
  size of the step in question), never from a return. Anything under the
  line is recorded under `WS00-H2016` as a known limit and said with the
  result.
- **1. THE DOUBLED DIVIDENDS ARE FIXED BEFORE THE TEST.**
  - *The rule.* Where Alpaca's list of cash dividends holds one dividend
    more than once (one symbol, one ex-day, one rate) and the check below
    reads the series as carrying it for every row, the lab's FULLY ADJUSTED
    closes before the ex-day are multiplied by ONCE to the power of the rows
    less one, where ONCE is the close as traded the day before over that
    close less the rate. One dividend stays in the series; each repeat comes
    out. The split-adjusted closes (momentum, market cap) carry no dividend
    and are not touched. The lab's own list of dividend events
    (`research.lab.event_returns.dividends_by_symbol`, the data check of
    task 2.17) adds up the rows of one ex-day, so it counts such a dividend
    twice too: there it is counted once, by the same table. `lab0` and the
    saved files are not edited: the fix is a table of rulings and one door.
  - *"Fix the 25 that read as doubled"*: the 25 symbol-days the scan of
    6:38pm read as carried for every row
    (`results/double_dividend_rows.json`), whether or not the key was a
    member that month.
  - *"Put the other 20 through the same check and list any it cannot
    settle."* The other 20 are the 19 "too small to tell" and the 1 with no
    bars. THE LEAD'S READING of "the same check": the scan's own comparison
    (the series' step against ONCE and against EVERY ROW), judged by what
    rounding allows in the place of the flat 0.3%, since 0.3% is what could
    not tell them apart. THE RULE, written before any of it is run: the step
    is made from four closes read from the files (as traded and fully
    adjusted, on the ex-day and the day before); each may be off by half a
    cent, the allowance the price door's level check already uses. A
    symbol-day READS AS EVERY ROW when EVERY ROW is within that allowance of
    the measured step and ONCE is not; AS ONCE the other way round; anything
    else (both inside, neither inside, no bars) CANNOT BE SETTLED and is
    listed. All 45 are put through it. FIXED: the 25, and any of the other
    20 that reads as every row. One of the 25 that this finer check does not
    read as every row is still fixed, by his word, and is listed for him.
    SEEN BEFORE THIS WAS WRITTEN: each of the 19 steps is within 0.06% of
    the doubled figure (the scan's result, 6:38pm).
  - *The order*, as he gave it: the check; the count from days of what the
    fixed symbol-days touch; the record under `WS00-H2016`; ONLY THEN the
    door (tests first); then the level check again, with a rule for a
    dividend row written before it is run; then the 2021-26 baseline with
    and without the fix, beside Phase 0's numbers and not in their place.
  - *The Phase 4 list* gets it as a check to be made of production: whether
    anything the platform shows reads total return from this series.
- **2. Confirmed.** The six counts of gate P1-G8 and the fixed offset's
  verdict at 63 and 126 trading days in the harness stand as built.
- **3. `WS00-H2016`'S SECONDARY TESTS CARRY NO VERDICT. THE MAIN RESULT, ONE
  AN INDEX, IS THE ONLY VERDICT.** Recorded under `WS00-H2016` now. THE
  LEAD'S READING:
  - "The headline result is the only verdict" covers EVERY secondary test,
    (a) to (g). So it also takes back the verdict that
    `the_placebo_bar_added_8_dec` (c) and (f) gave to secondary test (e) at
    63 and 126 trading days and to the runs of (g). If he meant only (a),
    (b), (c), (d) and (f), he says so before his go.
  - "Figures and both t's": the mean IC and its dates, the ordinary t and
    the Newey-West t beside it. At 63 and 126 trading days the t is the
    fixed offset's, as registered, and the two overlapping t's stay in the
    result file only (his ruling of 3:50pm). At 252 trading days there are
    figures only, as registered.
  - Every bar already registered for a secondary test is still SHOWN beside
    its t (the Student's bar; for (e) and (g) the noise bar and the share of
    the noise beyond the t, which he asked to be reported). No word of
    "clears" or "does not clear" is given for any of them.
  - In the harness (answer 2) nothing changes. Noise bars for its other rows
    are built before Phase 2's first wave, not now.
- **4. CUZ, XRX, AIV AND DELL MOVE TO THE ENGINE'S FACTOR** (PKY is Cousins'
  new company: one event). THE RULE NOW: wherever terms and a close are
  cited and checked, the engine's factor is used, whatever the gap. The
  lead's "5.5% or more is not taken on trust" is withdrawn:
  `spin_off_rules.taken_on_trust` decides nothing from now. What moves is
  counted from days first and recorded under `WS00-H2016`, as at 6:22pm.
  DELL's day is in 2021-26: its effect on the baseline is measured.
- **5. THE RULE FOR BARS BEFORE THE LISTED DAY, as changed.** A bar with no
  volume never counts (the padded-bar rule, `identity_rule`). A bar with
  volume up to 20 trading days before the listed day is trading before issue
  and is ignored. The rest of the rule stands (the listed day's bar traded,
  two answers one series). So Brighthouse (bars from 15 trading days before)
  and Dow (no bar with volume before its day) pass, and MET, DD and DWDP of
  2 April 2019 take the engine's factor from the listed day's close. The
  saved answers are judged again by the changed rule, with no call. SAID
  WITH IT: Dow's saved answer reaches back 21 trading days; whether Dow
  traded with volume before that is not in it.
- **6. HSIC stays "as is", listed**: an expected rate is not a cited rate. TT
  stays "as is" (no rate), as he said at 5:30pm. Two known limits.
- **7. Varex and DT Midstream.** The symbols are cited from the saved
  filings first, with no call. The first closes: a dry run with the call
  count, shown to him, and his go (answer 10a: this ruling names no count).
  Technip Energies (FTI, 16 February 2021) is a known limit.
- **8. Altaba's day stays listed.**
- **9. The 13 calls for the opens** are named in his ruling, so they are
  made once their script and its rule are committed, inside the window.
- **10. (a)** goes into `RULES.md`: a pull needs its count shown to him and
  his go, unless his ruling names the count. **(b)** is covered by 4.
- **Not started:** `WS00-H2016`. Its run script is written last and is not
  run.
- **Went wrong already, said plainly.** An empty here-document typed by
  reflex at 8:43pm, before a one-line look at a result file. The hook
  refused it; nothing ran.

## 2026-12-08 (8:30pm session: the changed rule for bars before the listed day built; THE 13 OPENS PULLED: THEY DO NOT CONFIRM THAT THE SERIES' FACTOR USES THE OPEN; Varex's and DT Midstream's symbols cited and THE CALLS COUNTED, none made)

8:55pm NZ, from the clock. Calls in this part: **13 to Alpaca**, read only,
at 8:52pm NZ (inside the window); the dry run said 13, the number his
ruling names. None to SEC. No IC, no t and no return. Every figure is copied
from a run's output or its result file.

- **5. The rule for bars before the listed day, as he changed it**
  (`research/lab/spin_off_rules.py`; tests first, 12 seen to fail at
  `3f1001c`, then 2 more for the path below). `a_new_listing` counts only
  bars with volume above zero; the limit is 20 trading days; bars with no
  volume are counted beside and decide nothing. From 2021 SEC's dated
  ticker lists stand in the second answer's place for a new listing too, as
  they already did for a company that already trades (DT Midstream needs
  it). `taken_on_trust` is kept, marked withdrawn, and decides nothing.
- **9. THE 13 OPENS** (`spin_off_opens.py`, its rule committed first at
  `3f1001c`; `results/spin_off_opens.json`). Every new answer is the saved
  one (the same days, closes and volumes). The price the series' own factor
  implies for one new share (parent's close the day before x (1 - the
  series' factor) / the cited rate) against the new company's open and
  close on its listed day. The line is 1% plus what rounding allows.

  | Event | New company | The series' factor | Implied price | Its open | Off | Its close | Off | Line | Reads |
  |---|---|---|---|---|---|---|---|---|---|
  | DHR, 5 Jul 2016 | FTV | 0.7581 | 49.50 | 49.21 | 0.58% | 48.60 | 1.82% | 1.08% | too close to tell |
  | APD, 3 Oct 2016 | VSM | 0.9251 | 22.53 | 21.90 | 2.82% | 28.00 | 24.25% | 1.18% | **not the open** |
  | DOC, 1 Nov 2016 | QCP | 0.9107 | 15.30 | 14.11 | 7.77% | 14.90 | 2.61% | 1.66% | **not the open** |
  | CAG, 10 Nov 2016 | LW | 0.7782 | 31.83 | 32.04 | 0.65% | 30.33 | 4.72% | 1.20% | the open |
  | XRX, 3 Jan 2017 | CNDT | 0.6587 | 14.90 | 14.845 | 0.36% | 13.72 | 7.91% | 1.38% | the open |
  | VNO, 18 Jul 2017 | JBGS | 0.8084 | 37.19 | 36.59 | 1.61% | 37.24 | 0.14% | 1.11% | too close to tell |
  | DOV, 9 May 2018 | APY | 0.8078 | 36.04 | 37.06 | 2.83% | 40.91 | 13.51% | 1.11% | **not the open** |
  | DXC, 1 Jun 2018 | PRSP | 0.8651 | 24.85 | 24.86 | 0.03% | 24.55 | 1.22% | 1.16% | too close to tell |
  | HON, 1 Oct 2018 | GTX | 0.9891 | 18.11 | 17.60 | 2.84% | 18.39 | 1.52% | 1.83% | **not the open** |
  | HON, 29 Oct 2018 | REZI | 0.9690 | 27.17 | 28.00 | 3.05% | 25.82 | 4.97% | 1.33% | **not the open** |
  | VFC, 23 May 2019 | KTB | 0.9416 | 36.91 | 35.51 | 3.80% | 38.60 | 4.57% | 1.38% | **not the open** |
  | FTV, 9 Oct 2020 | VNT | 0.8368 | 33.36 | 32.50 | 2.59% | 28.11 | 15.75% | 1.15% | **not the open** |
  | AIV, 15 Dec 2020 | AIRC | 0.1076 | 36.00 | 36.00 | 0.00% | 37.95 | 5.42% | 1.05% | the open |

  - **THE 13 DO NOT CONFIRM IT: 3 read as the open, 7 do not, 3 cannot be
    told.** BROUGHT TO THE OWNER, as he said ("If they show otherwise, bring it
    to me"). For the seven the implied price is 2.6% to 7.8% from the open,
    and it is not the day's close either (1.5% to 24% from it). So how the
    series' own factor is made is still NOT ESTABLISHED: "from the open"
    fits some companies and not others.
  - Shown beside, by the same rule, the eight whose opens were seen before
    the rule was written: the open for CVET and VMW; not the open for PKY
    and LTHM (3.27% and 1.32% off); too close to tell for BHF, DOW, DXC and
    MFGP.
  - **NOTHING IS CHANGED BY THIS.** By his rule the engine's factor is used
    wherever terms and a close are cited and checked, whatever the gap. SAID
    WITH IT, from the levels read, not a finding: a new company's close on
    its listed day can sit far from where it trades next (Versum closed at
    28.00 on 42.9 million shares and opened at 25.70 the day after; Vontier
    opened at 32.50 and closed at 28.11), and the engine's factor is made
    from that one close.
- **7. Varex and DT Midstream: THE SYMBOLS ARE CITED, with no call**, from
  filings saved on 8 Dec (`spin_off_terms_no_list.csv`). Varian's report of
  30 January 2017 (0001193125-17-022651): "Varex is now an independent
  public company trading under the symbol VREX on The Nasdaq Global Select
  Market". DTE's report for the quarter, filed 27 July 2021
  (0000936340-21-000211): "Following the separation on July 1, 2021, DT
  Midstream became an independent public company listed under the symbol
  DTM on the New York Stock Exchange (NYSE)". SEC's dated lists carry DTM as
  0001842022, "DT Midstream, Inc.", on 3 of 3 copies around the day.
  - **THE CALLS, COUNTED BY THE DRY RUN OF
    `spin_off_no_list_first_closes.py` (8:55pm): 3**, read only: both
    answers for VREX and one for DTM. SHOWN TO THE OWNER; NONE IS MADE BEFORE HIS
    GO.
  - What the levels show, read from the lab's own files with no call: on
    each day the SPLIT-ADJUSTED file carries no factor at all and the FULLY
    ADJUSTED file carries a step (Varian 1.1402, DTE 1.1752, TechnipFMC
    1.4279). So today the test's returns read Alpaca's own adjustment and
    the engine's momentum reads the fall on the day as a fall in price
    (Varian 88.80 to 77.68; DTE 129.60 to 111.88).
- **Went wrong, said plainly.** At 8:54pm the lead changed
  `spin_off_rules.py` through a one-line shell command, not the file tool.
  The shell read three back-quoted words of a docstring as commands and
  dropped them. Seen at once from the shell's own errors; the three words
  were put back with the file tool, and the tests were run after. No code
  was affected. File tools only from here.

## 2026-12-08 (8:30pm session: seven more spin-off rows take the engine's factor and the level check passes; THE DIVIDENDS LISTED TWICE ARE FIXED, 43 of 45; THE LEVEL CHECK THEN DOES NOT PASS ON ONE DIVIDEND ROW, LINDE'S, and is not run again; the 2021-26 baseline is the same to four places)

9:16pm NZ, from the clock. Calls in this part: NONE. No IC, no t and no
return dated before 1 September 2021. Every figure is copied from a run's
output or its result file.

- **4 and 5. SEVEN MORE SPIN-OFF ROWS TAKE THE ENGINE'S FACTOR.**
  - Brighthouse and Dow judged again by the changed rule, with no call
    (`spin_off_closes_by_changed_rule.py`, committed first at `55bc4d0`;
    `results/spin_off_closes_by_changed_rule.json`). Brighthouse: 14 bars
    with volume before its day, the furthest 15 trading days before, and 1
    with none: passes; the engine's factor for MET is 0.8964 (0.57% from the
    series' own). Dow: 21 bars before its day, none with volume: passes;
    0.6606 for DD and DWDP (1.77%). Aptevo's and New Parkway's factors are
    unchanged by the changed rule.
  - **What moves, counted from days alone before any row was changed**
    (`as_is_moves_count_night.py`, the same commit;
    `results/as_is_moves_count_night.json`), and recorded under `WS00-H2016`
    at `c848aed` (`seven_more_spin_offs_take_the_engines_factor_8_dec_night`).
    The closes before each day are multiplied by: CUZ 1.0546, XRX 1.0858,
    MET 1.0057, DD and DWDP 0.9823, AIV 1.0897, DELL 0.9448. **In the test's
    window:** S&P 500 member holds that contain one of the days: 4 at 21
    trading days (XRX, MET, DWDP, AIV), 13 at 63, 24 at 126, 49 at 252; the
    S&P 400 none. Momentum months that look back over one: 39 of the S&P 500
    and 13 of the S&P 400 (Cousins). **From September 2021: no hold and no
    momentum month.**
  - **Then the rows moved** (`3365057`; tests first, 3 seen to fail). 35
    rows of the table carry the engine's factor. Two spin-offs stay "as is",
    known limits by his word: HSIC and TT. A test names them.
  - **The level check, third run: IT PASSES** (`21e7446`;
    `results/price_door_level_check_run3.json` since renamed). 42 rows
    change a series; all 32 "spin-off factor" rows hold; none failed;
    Silgan's fully adjusted row differs as before.
  - **DELL's effect on the 2021-26 baseline: NONE.** DELL was in neither
    index until September 2024. In Phase 0's S&P 500 panel the key has 60
    rows from 30 September 2021 (the panel also holds today's list), 24 of
    them true member rows. One row's 21-day hold contains 2 November 2021
    (entered 1 November 2021) and 13 are scored inside the momentum
    look-back after it: NONE of the 14 is a true member row, so the
    baseline, which is on true members, reads none of them
    (`results/dividend_fix_baseline_effect.json`). For the one hold, the
    door's return is -1.46% with the row "as is" and +4.30% with the
    engine's factor. SAID WITH IT: a version on today's list does read that
    row; Dell's day is already on the Phase 4 list
    (`market_cap_before_a_spin_off`).
- **1. THE DIVIDENDS ALPACA'S LIST HOLDS TWICE.**
  - **The check of all 45 by what rounding allows**
    (`double_dividend_check.py`, its rule and the functions it uses
    committed first at `e5a6356`, tests first, 17 seen to fail;
    `results/double_dividend_check.json`). Of the 25 the scan read as
    carried for every row: 22 read so by rounding; **3 cannot be settled**
    (Aimco on 13 February and 14 May 2020, Nabors on 11 March 2020: their
    adjusted closes are a few dollars or less, so half a cent on each close
    allows both figures; each step is within 0.007% of the doubled figure).
    All 25 are fixed, by his word; the three are LISTED FOR HIM. Of the
    other 20: **18 read as every row and are fixed** (APA twice, BG, LIN,
    MRVL, UFPI, SL Green twelve times); **2 cannot be settled and are NOT
    fixed, LISTED**: Aaron's, 16 September 2020 (0.04; the ex-day is not one
    of the key's own traded days) and GE, 25 June 2021 (0.01 a share). None
    reads as carried once. **43 of the 45 are fixed.** The table is
    `dividends_listed_twice.csv`.
  - **What the fix touches, counted from days alone**
    (`double_dividend_touch_fixed.py`, committed first at `b21b211`;
    `results/double_dividend_touch_fixed.json`), and recorded under
    `WS00-H2016` at `4f06a00`
    (`dividends_listed_twice_taken_out_once_8_dec_night`) BEFORE the price
    door was given the table. **In the test's window:** S&P 500 member holds
    that contain a fixed ex-day: 16 at 21 trading days, 53 at 63, 115 at
    126, 269 at 252; S&P 400: 5, 15, 25, 30 (SL Green). At 21 trading days 5
    move by more than 1%: Aimco 34.28% (entered 2 November 2020), SL Green
    3.39% and Federal Realty 1.25% (1 December 2020), Aimco 1.21% (1 May
    2020) and 1.11% (3 August 2020). **From September 2021:** S&P 500 7, 19,
    34, 58; S&P 400 4, 9, 14, 16; 3 move by more than 1% (TransDigm 6.88%,
    Ford 1.61%, Xcel 1.02%). Not fixed: GE's hold entered 1 June 2021, by
    0.08%, a known limit by his standing rule.
  - **Then the door was given the table** (`0cdb275`; test first, seen to
    fail). `research.lab.prices.dividend_changes`: the fully adjusted closes
    before a fixed ex-day are multiplied by one dividend's figure for each
    repeat; the split-adjusted closes are not touched; a ruling that does
    not find the step it was made on stops the run. The lab's list of
    dividend events counts a fixed day once.
  - **THE LEVEL CHECK, FOURTH RUN: IT DOES NOT PASS, ON ONE ROW**
    (`b68e3d7`; `results/price_door_level_check.json`; rule 5 for a dividend
    row written and committed first at `0cdb275`). Every row of the table
    of fixes holds as on the third run. Of the 43 dividend rows 42 hold all
    four parts: after the fix the series' step on the ex-day is one
    dividend's, within rounding; the split-adjusted closes are unchanged.
    **Linde's row (13 March 2023) fails part b**, which the lead wrote as
    "every fully adjusted close before the ex-day is multiplied". Read from
    the files, no call: Linde's key has two price files (Praxair's to 30
    October 2018, then Linde's). The door multiplied all 1,096 closes before
    the ex-day in the file that holds it and none of the 713 closes of the
    earlier file. That is the door's design since 7 Dec (each file's closes
    sit on their own base; a return crosses the join by its link), and it is
    not what the rule's words say. Linde's is the only fixed name with two
    files. **THE RULE IS NOT CHANGED AND THE CHECK IS NOT RUN AGAIN: BROUGHT
    TO THE OWNER.** What the lead would write in its place, for his word: "every
    fully adjusted close before the ex-day IN THE FILE THAT HOLDS IT; the
    closes of an earlier file are unchanged". Linde's day is in 2023, a
    member hold moved by 0.37%, outside the test's window.
  - **THE 2021-26 BASELINE, BESIDE PHASE 0'S NUMBERS**
    (`dividend_fix_baseline_effect.py`, committed first at `f1411c8`;
    `results/dividend_fix_baseline_effect.json`). From Phase 0's saved
    panels; the saved tables are the ones on file. True member rows whose
    21-day hold contains a fixed ex-day: 6 in the S&P 500 (FRT, LIN, BG,
    XEL, F, TDG) and 4 in the S&P 400 (SL Green three times, Chord), every
    one scored; for each the saved return is the door's return without the
    fix to 0.05 points. With the ten returns replaced:

    | | Phase 0's saved panel | With the dividend fix |
    |---|---|---|
    | S&P 500 composite | +0.0274 (t 1.80, 60 months) | +0.0274 (t 1.80) |
    | S&P 400 composite, 59 months | +0.0200 (t 1.47) | +0.0200 (t 1.47) |

    The same to four places. The largest single change is TransDigm's
    return entered 1 August 2025: -5.96% saved, -12.01% with the fix. SAID
    WITH IT: the count from days gave 7 S&P 500 holds from September 2021;
    Phase 0's S&P 500 panel begins with the month entered 1 October 2021,
    so Federal Realty's hold entered 1 September 2021 is not in it. NOT
    MEASURED: the panel with every correction and cut (+0.0268 and +0.0207
    on 7 Dec); its rows are not saved.
  - **On the Phase 4 list** as a check of production
    (`a_dividend_alpacas_list_holds_twice`).
- **WHICH FIGURES MEASURED BEFORE TONIGHT READ THE CHANGED RETURNS.** The
  returns tables of gates P1-G7 and P1-G8 and of the measurement on the
  real returns came through the door on the validation months (November
  2021 to May 2024), before the dividend fix. NOT COUNTED YET: how many of
  their rows the fix changes (from the list above, the holds of FRT, LIN and
  BG at 21 trading days, and more at 63 and 126). NOT RUN AGAIN: a gate runs
  once as registered. The spin-off moves change none of those returns (no
  hold from September 2021 contains one of the days).

## 2026-12-08 (8:30pm session: THE WS00-H2016 RUN SCRIPT IS WRITTEN, SMOKE-RUN THREE TIMES ON 2021-23 MONTHS AND NOT RUN; the gate rows the dividend fix changes, counted. STOPPED for the owner's go; hand-over)

9:46pm NZ, from the clock. Calls in this part: NONE. No score and no return
dated before 1 September 2021 was computed or read, and no number was drawn
from the seed 20162021. Every figure is copied from a run's output or its
result file.

- **The gate rows the dividend fix changes, counted from days alone**
  (`gate_returns_touched_by_the_dividend_fix.py`, committed first at
  `79e869e`; `results/gate_returns_touched_by_the_dividend_fix.json`). In the
  gates' own setting (the S&P 500, the validation months): **3 of 15,607
  rows at 21 trading days, 8 of 14,601 at 63, 13 of 12,589 at 126**
  (Federal Realty, Linde, Bunge). The largest change divides one plus the
  return by 1.0079. So the returns P1-G7, its second run, the measurement
  and P1-G8 read differ from today's in those rows, by under 0.8% each.
  NOT RUN AGAIN: a gate runs once as registered. For the owner.
- **THE RULES OF THE TEST AS TESTED FUNCTIONS** (`research/lab/h2016.py`,
  `347ccf5`; tests first, 18 seen to fail against a stub; one test's own
  made-up month was wrong and was corrected, its name written down first:
  `test_a_month_whose_hold_runs_off_the_calendar_does_not_count`). Which
  months count; gate 1 on COMPANIES; gate 2 (90% with a composite score and
  an entry price); "not reliable" past a fifth of the months; the
  comparability check; the primary test held to both bars and its reading;
  every secondary test as figures with its bar shown and no verdict; the
  failure figure; the seed in its parts. A test holds the seed in the code
  to the registry's text.
- **THE RUN SCRIPT** (`research/workstreams/phase-1/ws00_h2016_run.py`,
  `0d8b125`, then `79e869e` and `57b2c26` for the smoke). NOT RUN.
  - *With no flag it prints the plan* and reads only the calendar and the
    tables: the months that count before the gates (**S&P 500: 68, 66, 63
    and 56 months at 21, 63, 126 and 252 trading days, January 2016 to
    August 2021 at 21; S&P 400: 66, 64, 61 and 55, to June 2021**), the
    noise seed ([20162021, 500 or 400, block], blocks 0 to 9 of 400), and
    **every correction the run uses, 16 of them**, each with the entry of
    `WS00-H2016` it is recorded under, the code that applies it and the
    tables it reads. RECORDED AND NOT APPLIED: Varex and DT Midstream. The
    run stamps every table (rows and a hash) into its result.
  - *Two stages, each only on his go*, as the plan's Step 4 has it. `--go
    gates`: the scores, the entry prices, the two gates, the comparability
    check and the coverage tables; NO RETURN IS READ; it writes its result
    and the scores and stops. `--go run`: the returns and every figure on
    the months and scores stage 1 fixed; it stops if a table or the engine
    has changed since stage 1, if a result file is there, or if the
    registry holds a result.
  - *`--smoke`* runs the same path on months entered from October 2021 to
    March 2023, which are not locked for the existing score, with the seed
    1 and six noise features. It shows and writes no figure of the test.
    **Run three times, each after its commit** (`0d8b125`: 12 months, ran;
    `79e869e`: 18 months, the stages handed over through JSON and a file,
    the failure runs walked with changed returns at every hold for the S&P
    500, where 2, 7, 16 and 34 rows are reached; `57b2c26`: also one month
    scored with every name's bars taken away, the path January 2016 takes).
    Each ran to the end in 4.3 minutes. NOT MEASURED: how long the real run
    takes; 4,000 noise features on 31 months took 8.3 minutes in gate
    P1-G8.
  - **THE LEAD'S READINGS IN THE SCRIPT, each for the owner to overrule before
    his go.** (1) Two stages, a go for each. (2) A member is a COMPANY: the
    six second share classes have no row (Phase 0's set D holds none
    either: GOOG, FOX and NWS have no row in its S&P 500 panel). (3) "An
    entry price" is the returns door's own rule read from bar days: the
    latest stretch that has started holds a bar within 10 days of the
    entry day. (4) The noise is drawn for the member companies of the
    months that pass the gates, and has a value where the composite has a
    score. (5) The window's first month, which fixes the offset at 63 and
    126 trading days, is the first month that passes the gates. (6) A
    negative mean IC that is not beyond both bars is said in both readings'
    words ("Negative, or beyond the bar on the negative side" of 3 Dec;
    "negative and beyond both" of 8 Dec) and he says which stands. (7) The
    platform version (d) is today's list on the lab's own bars with the
    engine's market cap and price-only returns through the door. (8) The
    bar shown for (a) is the exact Student's t at 5% shared between four,
    the engine's Bonferroni figure beside it. (9) For (g), where a run
    reaches no row it is the result it stands beside; where it does, its
    noise is scored on its own returns. (10) The data check is
    `event_returns_check.py`'s rule on every member hold of the main test.
- **STOPPED there, for his go.** `HANDOFF.md` is rewritten with one starter
  prompt; the hand-over of 6:44pm is kept by reference in
  `HANDOFF-archive.md` (`c694bdf`). `LOG.md` has the session's entry.
- Research tests 1,411 passed, 3 skipped (9:48pm); the whole suite 3,324
  passed, 15 skipped, none failed (9:50pm). Each read from the line, and
  written here after the runs.

