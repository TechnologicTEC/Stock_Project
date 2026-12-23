# Feature usage audit (Phase 0, Step 5, WS00-A1)

Measured 3 Dec 2026, 8:32am NZ. Nothing was deleted or changed. Every label
below was a proposal for the owner.

**Decided 3 Dec 2026 (decision 7 of the owner's review).** The labels are approved,
with one row added and three changes:

1. **Row 38 added, MEASURE-FIRST:** the history block inside the raw-numbers
   table.
2. **Row 11** (historical analyst and news-tone inputs) stays CUT, but removal
   waits until WS-05 and WS-10 have reported, in case they reuse the code.
3. **Row 10** (the track-record note) is changed now to say plainly that
   there is no current result: a separate small production change, on its own
   branch, shown to the owner before merge. Where its result should come from is
   still decided in Phase 1.
4. **A "Demo value" column** is added to the table. The mid-January re-read
   of the page-view rows weighs it beside the view counts, because the site
   has one active user.

Approved is not removed. Nothing was deleted or changed in production by this
decision. The removals are Phase 6 work.

**Decided 3 Dec 2026 (decision 11): nothing per account is published.** The
repository is public. This audit first gave counts and dates for individual
accounts. They are replaced by one aggregate: 4 accounts, 1 active user. The
evidence file was reduced the same way. The full figures are in a local
archive that is never pushed.

## Bottom line

- **The site has one active user.** 4 accounts, 1 active user. Per-account figures were taken out before publication (3 Dec 2026); they are in the local archive.
- **Three things have clear evidence of no use.** The manual Paper Trading page
  (7 orders ever, the last on 24 Aug 2026), the two "save" buttons (0 saved
  scores and 0 saved backtests, ever), and the historical analyst and news-tone
  inputs (last run 25 Jul 2026; the news-tone one has never run in production).
- **Seven features leave no trace at all**, so usage cannot be judged from the
  data: Portfolio Health, the News page, the cross-signal summary, the
  Backtesting page, the Assistant, on-demand screens, and views of the Trading
  Bot page. These are MEASURE-FIRST. A small page-view counter is proposed at
  the end.
- **Two score factors cost real space and are not validated.** Sentiment and
  analyst carry 25% of the score's weight. Sentiment keeps a 61 MB headline
  table (17% of the database) and is the only reason the app installs the
  FinBERT model library. Neither factor is in the monthly validation.
- **A protected warning has gone quiet.** The Screener's per-ticker
  track-record note reads a validation result that expires after 120 days. The
  newest one was written on 25 Jul 2026, so every one expired by 22 Nov. Since
  then that note has had nothing to show for any ticker.
  **Corrected 3 Dec:** the track-record line shows nothing, but the page is
  not blank there. In its place it prints a caption that begins "Not
  validated yet". That is wrong for the 6 tickers whose result was run and
  has since expired.

Count of labels (38 rows): KEEP 16, MEASURE-FIRST 11, SIMPLIFY 5, CUT 3, MERGE 3.
(First written as 37 rows with MEASURE-FIRST 10. Row 38 was added on 3 Dec.)

Count of demo-value grades (38 rows): High 7, Medium 7, Low 9, None 15.

## How to read the table

- **Evidence of use** is measured. Sources: production (read-only, counts and
  dates only), the GitHub run history of the five jobs (892 runs), the
  Supabase timer's own log, and the manual paper account's order list.
- **Maintenance cost** is measured from the code: lines (not blank, not a
  comment), test cases pytest collects, and commits that touched the files,
  with how many of those read as fixes. "Fixes" is a rough count: commit
  subjects containing fix, bug, repair, wrong, broke, hotfix or revert.
- **Value to the core purpose** and the **label** are judgement, made under
  rules written in `research/registry/ws-00.yaml` (WS00-A1) before any usage
  figure was read.
- **Demo value** (added 3 Dec on the owner's instruction) is judgement too: how
  much the row helps a person who is shown the site understand what the
  project is. High, Medium, Low or None, under a rule in the registry
  (`demo_value_rule`). That rule was written after the usage figures were
  known, so it is not blind to them. The owner can change any grade. "Guest demo:
  open" or "closed" beside a grade is measured from the code: the guest demo
  can open five pages (Dashboard, Holdings, Health, Backtest, Assistant).
  **That was the code on the morning of 3 Dec 2026.** The same evening the
  Screener, Validation and Trading Bot pages were opened to the guest demo,
  read-only (decision 7's follow-up). The "closed" notes in the table are as
  measured before that change; they were left as they were so the grades can
  be read against what they were based on.
- "Recent" means a person's action wrote a row on or after 3 Nov 2026.
  "Dormant" means none since 4 Sep 2026.
- A table row proves a write, not a view. No table records that a page was
  opened. Cache rows are written by jobs as well as people.
- Dates are NZ dates where the time is known.

## The table

| # | Feature | Evidence of use | Maintenance cost | Value to the core purpose | Label | Demo value |
|---|---|---|---|---|---|---|
| **Core research path** | | | | | | |
| 1 | Screener page and score engine | Score rebuilt weekly for about 900 names (leaderboards dated 28 and 29 Nov). Read by 3 bots, the home page and the creator scan (595 mentions scored). On-demand screens leave no trace. | 1,463 lines, 118 tests, 31 commits (7 fixes). 10 other files import it. | The core: the explainable score and its per-factor reasons (protected). | KEEP | High. The explainable score is the project. Guest demo: closed. |
| 2 | Weekly leaderboard job | 33 runs since 18 Jul, all green, median 58 minutes. Last run 30 Nov NZ. | 229 lines, 22 tests, 10 commits (3 fixes). 441 job-minutes in the last 30 days. | Feeds the bots and the Screener page. | KEEP | None. A job; it feeds row 1. |
| 3 | Index validation (monthly job and page section) | 15 runs since 16 Jul: 11 green, 3 cancelled, 1 failed. Last result stored 2 Dec NZ. Views leave no trace. | 1,614 lines, 106 tests, 34 commits (9 fixes) for the whole validation feature (rows 3 and 10 together). | Core, and the "not statistically significant" label is protected. Phase 0 found its headline numbers do not survive the survivorship and split corrections, so the method needs fixing, not the feature. | KEEP | High. The honest test of the score, with its warning. Guest demo: closed. |
| 4 | Projection with the self-disabling lean | No trace of views. Shown on Health and Validation. | 502 lines, 35 tests, 6 commits (0 fixes). | Protected: the lean switches itself off when validation is not significant. | KEEP | High. A forecast that switches itself off when the evidence is weak. Guest demo: open (Health). |
| **Parts of the score** | | | | | | |
| 5 | Sentiment factor (15% of the weight) | Runs weekly for about 900 names. Keeps 49,566 headlines (43,330 scored by FinBERT), 61.1 MB, 17% of the database, plus 3,718 insider rows. | About 47 lines in the score, plus the news code in row 17. `transformers` (and the model behind it) is imported by nothing else. | Not validated: it is off in the monthly job. It pulls scores toward the middle (11 names score 75 or more on six factors, 45 on four). | MEASURE-FIRST | Low. One of six reasons in the breakdown. |
| 6 | Analyst factor (10% of the weight) | 1,052 recommendation rows, refreshed nightly. Price targets: 0 rows, because Finnhub's free plan refuses them (flag set 28 Nov). | About 58 lines in the score. | Not validated: off in the monthly job. Runs on recommendations alone. | MEASURE-FIRST | Low. One of six reasons in the breakdown. |
| 7 | Sector thresholds | Applied to every score. 64 of 500 and 68 of 400 names already fall back to the generic curves. | About 88 lines of curves and keywords. | Phase 0 (T1): generic curves do as well (+0.0041, t 0.95 in the S&P 500). Not shown to help. | SIMPLIFY | Low. An industry note beside the reasons. |
| 8 | Experimental scoring modes (cross-sectional, sector-relative) | No caller in the app, engine or scripts outside the validation loop. They are the two rejected experiments. | About 90 lines in `screener.py`, and branches in validation. | The results are kept. The code path is not used by the live score. | SIMPLIFY | None. No page reaches it. |
| 9 | "Save" buttons (saved scores, saved backtest runs) | 0 rows in `screener_scores` and 0 in `backtest_runs`, ever. Nothing reads saved scores: `get_score_history` has no caller outside tests. | About 47 lines and 2 tables. Small. | None today. A real score history is the Step 7 snapshot proposal. | CUT | Low. Two buttons, never pressed. |
| 10 | Own-ticker validation (single ticker and pooled) and the Screener's track-record note | Single-ticker: 6 results, newest 25 Jul 2026. Pooled: 2 results, newest 16 Jul. Dormant. | Inside row 3. About 400 of the page's 542 lines, plus the single-ticker loop. | Mixed. The page itself says the pooled run is not a basis for reweighting. But the single-ticker result feeds a protected warning, which expired on 22 Nov (120-day limit) and now shows nothing. | SIMPLIFY | Medium. A caveat beside each rating. Guest demo: closed. |
| 11 | Historical analyst and news-tone inputs (`analyst_history`, `gdelt_client`) | Analyst events: 195 rows, newest 25 Jul 2026. News tone: 0 rows, never run in production. Both are off in the monthly job (the analyst source is blocked from GitHub). | 242 lines, 22 tests, 5 commits (4 fixes). Needs Google BigQuery sign-in. | Only reachable from row 10. They are research inputs, not part of the live app. | CUT | None. No page shows it. |
| **Portfolio side** | | | | | | |
| 12 | Home dashboard | Upcoming-earnings rows fetched 2 Dec, 10am NZ, for 14 tickers. Only the home page asks for those. | 242 lines, 9 tests, 16 commits (5 fixes). | Entry point. | KEEP | High. The first page a visitor lands on. Guest demo: open. |
| 13 | Holdings, wallet, currency | In use by the one active user. Per-account figures were taken out before publication (3 Dec 2026); they are in the local archive. | 1,452 lines, 106 tests, 28 commits (8 fixes). 14 other files import it. | Not research, but Home, Health, Validation and the Assistant all hang off it. | KEEP | Medium. Works on a demo portfolio. Guest demo: open. |
| 14 | Watchlist | In use by the one active user. Per-account figures were taken out before publication (3 Dec 2026); they are in the local archive. | 71 lines, 9 tests, 2 commits (0 fixes). 8 other files import it. | Small and widely used by other pages. | KEEP | Low. A list of names. |
| 15 | Portfolio Health | No direct trace. The risk-free rate it needs was fetched on 2 Dec, 5:37pm NZ, but Backtesting and the Assistant ask for the same row. | 549 lines, 57 tests, 17 commits (3 fixes). | Portfolio risk figures. Off the research path. Open to guests. | MEASURE-FIRST | Medium. Guest demo: open. |
| 16 | Earnings and 8-K figures | 6 tickers ever opened, the last on 2 Nov. "Recent quarters" is empty for all 6: Finnhub's free plan has no past results. The 8-K press-release text is there for all 6. | 207 lines, 17 tests, 5 commits (1 fix). | The 8-K figures are point-in-time data research can reuse. The quarters table shows nothing. | SIMPLIFY | Low. Its quarters table is empty for every ticker. |
| 17 | News page and headline sentiment | No trace of page views. The headlines are fetched by the nightly and weekly jobs whether or not anyone looks. | 539 lines, 27 tests, 14 commits (2 fixes). | Depends on row 5. | MEASURE-FIRST | Medium. Guest demo: closed. |
| 18 | Cross-signal summary (opt-in box on the News page) | No trace. | 94 lines, 9 tests, 4 commits (2 fixes). | "3 of 4 signals agree". Two of its four signals are unvalidated. | MEASURE-FIRST | Low. An opt-in box. Guest demo: closed. |
| 19 | Backtesting page | 0 saved runs. A run that is not saved leaves no trace. | 383 lines, 12 tests, 9 commits (3 fixes). The golden-cross bot imports its signal. | Technical strategies only, not the score. Open to guests. | MEASURE-FIRST | Medium. Guest demo: open. |
| 20 | Paper Trading page (manual orders) | 7 orders ever on the manual paper account: 6 in July, 1 on 24 Aug 2026. None since the bots started on 1 Sep. Dormant. | 414 lines, 25 tests, 10 commits (1 fix). Nothing imports it. | Replaced in practice by the bots. | CUT | Low. Replaced by the bots. Guest demo: closed. |
| 21 | Assistant | No trace: questions are not logged. | 764 lines, 47 tests, 13 commits (3 fixes). Shares the free Gemini quota with the creator scan. | A second way to read what the pages already show. Open to guests. | MEASURE-FIRST | Medium. Guest demo: open. |
| 22 | Settings and key vault | 12 stored keys, none changed since July 2026. | 205 lines, 11 tests, 4 commits (1 fix). 11 other files read keys through it. | Needed while anyone but the owner can sign in. | KEEP | None. Set-up, not something shown. |
| 23 | Sign-in, roles, guest demo, database access | 4 accounts, 1 active user. | 1,098 lines, 47 tests, 24 commits (2 fixes). | Security on a public site. Not optional. | KEEP | High. The guest demo is how a visitor gets in without an account. |
| **Creator Signals** | | | | | | |
| 24 | Creator Signals (page, scan, email digest) | 1 channel, added 9 Jul, never a second. 72 videos and 595 mentions (41 sponsored) from 586 scans; 583 green. Email digest is on. Page views leave no trace. | 1,515 lines, 156 tests, 11 files, 28 commits (6 fixes). Three outside services: YouTube API, Supadata credits, Gemini quota. 4 scans a day. | Unknown. Feeds one bot (row 28). Whether mentions predict anything is WS-10's question. | MEASURE-FIRST | Medium. One channel. Guest demo: closed. |
| 25 | YouTube fallback paths (public feed, direct captions) | Production uses the official API and Supadata (run log, 2 Dec). The fallbacks only run on a PC: YouTube blocks them from GitHub. | Inside row 24. `youtube_transcript_api` is imported by nothing else. | Three clients do one job. | MERGE | None. |
| **Trading bots** | | | | | | |
| 26 | Bot runner, rails, journal, fill and equity sync | 144 job runs since 1 Sep, all green. 1,476 decisions logged. Last run 3 Dec, 1:30am NZ. | 2,462 lines, 262 tests, 49 commits (5 fixes). | PROGRAM.md keeps this plumbing. The refusal log is the honest part. | KEEP | None. Plumbing; it feeds row 27. |
| 27 | Trading Bot page | No trace of views. | 1,938 lines, 174 tests, 35 commits (6 fixes). The largest page. | The only window on the bots. | KEEP | High. The live bots, with their refusals. Guest demo: closed. |
| 28 | The five strategies | All five switched on. Fills, blocked and error rows: golden cross 1, 3, 0; top 15: 53, 13, 24; Strong Buy 50, 35, 14; top decile 179, 42, 84; creator 15, 143, 0. | 1,251 lines, 241 tests, 41 commits (5 fixes). | Decided by Step 6's backtests, not by three months of results. | MEASURE-FIRST | High. What the bot page shows. Guest demo: closed. |
| 29 | SPY harness strategy | Switched off since 1 Sep. 3 decisions, all on that day. | 34 lines. Still named in 6 files. | Its job (proving the plumbing) is done. WS-15 plans a SPY benchmark bot. | MERGE | None. Switched off. |
| **Platform** | | | | | | |
| 30 | Price and data cache, nightly refresh | 114 runs since 7 Jul, all green, median 5 minutes. 925,815 price rows for 993 tickers, 218.1 MB, 60% of the database. | 1,990 lines, 121 tests, 41 commits (6 fixes). 31 other files import it. | Everything reads through it. | KEEP | None. |
| 31 | Job timer (Supabase) and stand-down guard | 8 timers, all active. 75 timer starts logged since 21 Nov, all succeeded. | 394 lines, 43 tests, 2 commits (0 fixes). | Jobs start on time. | KEEP | None. |
| 32 | Shared page plumbing (theme, page cache, time) | Used by every page. | 897 lines, 23 tests, 35 commits (5 fixes). | Needed. | KEEP | None. Plumbing. |
| 33 | One-off tool scripts (`inspect_metrics`, `verify_setup`, `repair_spinoffs`, `check_fills`, role setup and check) | Run by hand. No trace. | 846 file lines. `check_fills` creates tables on whatever database it is pointed at. | Cheap. | KEEP | None. |
| **Data clients** | | | | | | |
| 34 | Alpaca, Finnhub, SEC EDGAR (two clients) | Alpaca: 924,811 of 925,815 price rows, and the bots. Finnhub: profiles, recommendations, insider, quotes, news. EDGAR: 517 filing sets for the monthly validation. | 1,040 file lines. | The data the score is built on. | KEEP | None. |
| 35 | Two exchange-rate sources (Frankfurter first, FRED as fallback) | Frankfurter rate last fetched 2 Dec. FRED's rate lags about 11 days (PROGRAM.md). | 67 and 49 file lines. FRED is still needed for the risk-free rate. | Display only (NZD totals). | MERGE | Low. The NZD totals. |
| 36 | yfinance | 1,004 price rows for 4 tickers (0.1% of the cache). Last fetch 27 Oct. Also behind row 11. | 87 file lines. An unofficial scraper, blocked from GitHub. | A fallback for names Alpaca does not carry. | SIMPLIFY | None. |
| 37 | Google News RSS | Part of the headline fetch (row 17). | 80 file lines. An unofficial feed. | Goes with rows 5 and 17. | MEASURE-FIRST | None. |
| **Added 3 Dec (decision 7)** | | | | | | |
| 38 | The history block inside the raw-numbers table (`fundamentals_cache`) | Stored with each name's raw numbers: 997 names, the newest written 2 Dec, 7:00pm NZ, by the nightly refresh. Sized as content, the block is 157.3 KB a name and the current values 3.4 KB: the block is 97.9% of each record (6 names have none). The two readers of the record, the score and `inspect_metrics`, take the current values and nothing else. No reader of the block was found in `engine/`, `app/`, `scripts/`, `research/` or `tests/`. | No code of its own. The table is 51.9 MB on disk, 14% of the database. | None found. The snapshot job leaves the block out. | MEASURE-FIRST | None. |

## Notes on the labels

**Where a rule and my judgement differ** (the registry says to show both):

- Rows 13 and 14 (Holdings, Watchlist). By their last hand-written rows
  neither is "recent" by the 30-day rule and neither is "dormant" by the
  90-day rule (the dates are in the local archive). The rules give no label in
  between. My judgement is KEEP: many other pages depend on both.
- Row 3 (index validation). On the core path, so KEEP by the rule. Phase 0
  contradicts its numbers, not its purpose. The fix belongs to Phase 1 and 4.
- Row 29 (SPY harness). The rules say CUT (dormant, off the core path, still
  carried in 6 files). I label it MERGE because WS-15 plans a SPY benchmark
  bot, and this is most of one. The owner approved MERGE on 3 Dec.

**What would settle each MEASURE-FIRST row:**

| Row | Settled by |
|---|---|
| 5 Sentiment, 17 News, 37 RSS | WS-10's FinBERT audit, and forward data from the Step 7 snapshot store. The page-view counter says whether anyone reads the News page. |
| 6 Analyst | WS-05, on recommendation history the snapshot store collects (free history does not exist). |
| 15 Health, 18 Cross-signal, 19 Backtesting, 21 Assistant | The page-view counter, for about six weeks, weighed beside each row's demo value (the owner, 3 Dec). Three of the four (Health, Backtesting, Assistant) are among the five pages the guest demo can open. |
| 24 Creator Signals | WS-10's test of the mention history. Step 6 gives a first look through the creator bot. |
| 28 The five strategies | Step 6 backtests. |
| 38 Raw-numbers history block | First, how much space the table would hand back without the block (not measured: 51.9 MB is the table on disk, compressed; the block is 153.1 MB of its 156.5 MB of content). Then a check that nothing outside this repo reads it. Nothing is changed until both are done. |

**Priority for the rows that are not KEEP or MEASURE-FIRST.** The tech-debt
skill's score is (Impact + Risk) x (6 - Effort), each 1 to 5. These are my
judgements, not measurements.

| Row | Item | Impact | Risk | Effort | Score | Why |
|---|---|---|---|---|---|---|
| 10 | Track-record note has expired | 3 | 4 | 2 | 28 | A protected warning has gone quiet, and the caption in its place says "Not validated yet". Either refresh it on a schedule or drive it from the index validation. **Decided 3 Dec:** say plainly there is no current result, now; where the result comes from is decided in Phase 1. |
| 20 | Paper Trading page | 2 | 3 | 1 | 25 | Unused, and it is a page that can place orders (paper only). Nothing imports it. |
| 11 | Historical analyst and news-tone inputs | 2 | 2 | 2 | 16 | Move to research with rows 5 and 6. Drops the BigQuery dependency from the app. **Decided 3 Dec:** CUT, but removal waits until WS-05 and WS-10 have reported. |
| 16 | Empty "recent quarters" table | 2 | 2 | 2 | 16 | Shows nothing for every ticker. Remove it or say why it is empty. |
| 9 | Save buttons | 2 | 1 | 1 | 15 | Two buttons that have never been pressed, two empty tables. |
| 7 | Sector thresholds | 3 | 2 | 3 | 15 | Decide in Phase 1, once the lab confirms T1. Changes every score slightly, so it needs a shadow run. |
| 8 | Experimental scoring modes | 2 | 1 | 2 | 12 | Move to research. |
| 36 | yfinance | 1 | 2 | 2 | 12 | Find out which 4 tickers still need it. |
| 35 | Two exchange-rate sources | 1 | 1 | 1 | 10 | Keep Frankfurter; drop the FRED rate fallback. |
| 25 | YouTube fallbacks | 1 | 1 | 2 | 8 | Goes with whatever is decided for row 24. |
| 29 | SPY harness | 1 | 1 | 2 | 8 | Fold into WS-15's benchmark bot. |

**Suggested order, if the owner approves any of it** (all of it is Phase 6 work, none
of it is done here):

1. Now, small and safe: the expired track-record note (row 10) says plainly
   that there is no current result. Decided 3 Dec; built on its own branch
   and shown to the owner before merge.
2. With the counter running: rows 15, 18, 19, 21 wait about six weeks, and
   are then read beside their demo value.
3. With Phase 6: rows 20, 9, 16, 35 (small removals), then 8, 36, 25 (move
   to research or trim).
4. After research reports: rows 5, 6, 7, 17, 24, 28, 29, 37, and row 11 once
   WS-05 and WS-10 have reported (moved here from step 3 on 3 Dec).
5. Row 38 once its two checks are done.

## What the demo-value column shows

Grades (38 rows): High 7, Medium 7, Low 9, None 15. These are judgements.

- **The seven High rows:** the Screener and score (1), index validation (3),
  the self-disabling projection (4), the Home dashboard (12), sign-in and the
  guest demo (23), the Trading Bot page (27) and the five strategies (28).
- **The guest demo cannot open most of them.** A guest can open five pages:
  Dashboard, Holdings, Health, Backtest and Assistant. The Screener,
  Validation and Trading Bot pages are closed to guests, so rows 1, 3, 27 and
  28 are seen only when the owner shows them signed in. This is reported, not a
  proposal to change it.
  **Changed the same evening, on the owner's decision:** those three pages are now
  open to guests, read-only, so rows 1, 3, 27 and 28 can be seen on the demo.
- **The three CUT rows have little or none:** Paper Trading (20) Low, the
  save buttons (9) Low, the historical inputs (11) None.
- **The four rows that wait on the page-view counter:** Health (15),
  Backtesting (19) and the Assistant (21) are Medium and open to guests; the
  cross-signal box (18) is Low and closed to guests.

## Found on the way

1. **Database size: 363.0 MB of 500 MB (73%), unchanged since the morning of
   2 Dec (362.9 MB).** Same unit as the earlier log entries (the one Postgres
   prints). Room left: 137 MB. `price_cache` holds 94,078 dead rows, 10% of
   its live rows; its last automatic clean-up was 24 Nov NZ. That space is
   reused, not handed back, so it is not growth.
2. **Where the space goes:** price cache 218.1 MB (60%), headlines 61.1 MB
   (17%), fundamentals 51.9 MB (14%), other cached results 16.8 MB (5%).
   Everything a person typed in (holdings, watchlist, wallet, keys) is under
   0.5 MB.
3. **The track-record note** (row 10), as described above.
4. **Two unused columns:** `user_credentials.last_validated_at` and `valid` are
   empty on all 12 rows, and no code writes them.
5. **A duplicate stored result:** `leaderboard_partial` holds the same 222,312
   characters as `leaderboard`, for both indexes. Small (0.4 MB).
6. **Public engine functions nothing calls** (outside tests): `get_score_history`,
   `using_scoring_mode`, `cached_validation_ic`, `gdelt_client.get_daily_tone`,
   `sec_tickers.is_real_ticker`, `portfolio.delete_holding`,
   `portfolio.record_transaction`, `portfolio.earliest_holding_date`,
   `universe.constituents`, `credentials.using_keys`, `accounts.reset_cache`.
   About 100 lines in all.
7. **Test count:** pytest collects 1,699 cases outside `tests/research`.
   `CLAUDE.md` says 1,687.
8. **Job minutes, last 30 days:** leaderboard 441, nightly refresh 166, creator
   scan 88, bots 63, validation 27. 785 in all. The repo is public, so these
   are free.

## What this audit could not measure

- Page views, for any page. This is the main gap.
- Whether the guest demo's visits were real visitors or the owner checking.
  Each visit overwrites the one sign-in time; there is no count.
- The manual paper account was read through the keys in `.env`. If the owner's
  stored keys on the Settings page open a different paper account, its orders
  were not counted.
- Holdings and trade dates are the dates a person typed, not the day they
  typed them. Only the wallet, watchlist and key rows carry a true write time.
- "Fixes" is a count of commit subjects, not of faults.
- Timer history only goes back to 21 Nov (the timer started on 17 Nov).

## Proposal for the owner to approve: a page-view counter

Nothing is built. This needs a production code change and one new table, so it
is a "stop and ask".

- **What it records:** one row per day, page and role, with a count.
  Example: `2026-12-10, health, owner, 3`. No user id, no email, no ticker, no
  typed text, no address.
- **What counts as a view:** the first time a page is opened in a browser
  session. Streamlit re-runs the page on every click, so it is counted once per
  session, not once per re-run.
- **Where it hooks in:** every page already calls `gate("<page>")` in
  `app/_auth.py` (12 calls, one per page). One line there covers all of them.
- **Actions that leave no trace today** get the same treatment, counted when
  the button is pressed: run screener, run backtest, run validation, ask the
  Assistant, open the cross-signal box, refresh news.
- **Where it is kept:** a new shared table, `page_views (day, page, role,
  views)`. At most 12 pages x 3 roles x 365 days is about 13,000 rows a year,
  well under 1 MB. It needs one migration.
- **How long:** six weeks, then the MEASURE-FIRST rows above are re-read.
- **Its limit:** with one active user, the counts mostly tell the owner which pages
  he opens himself. That is still the question for rows 15, 18, 19 and 21.

Options, in order of my preference:

1. **New table and one line in `gate`** (recommended). Clean, tiny, needs a
   migration.
2. **Count in the existing `api_cache` table** under keys like
   `pageview:<day>:<page>:<role>`. No migration, but counts can be lost when
   two sessions write at once, and it mixes usage data into a cache.
3. **No counter.** Decide rows 15, 18, 19 and 21 on judgement.

## Where each number comes from

| File (under `research/workstreams/ws-00/`) | What |
|---|---|
| `feature_usage_code.py` -> `results/feature_usage_code.json` | Lines, tests, imports, commits per feature. Every Python file is assigned to exactly one of 27 features; the script stops if one is not. |
| `feature_usage_evidence.py` -> `results/feature_usage_evidence.json` | 25 read-only production queries, counts and dates only. All 25 answered; no connection left open. |
| `feature_usage_paper_orders.py` -> `results/feature_usage_paper_orders.json` | The manual paper account's orders: counts and dates only. |
| `results/gh_runs_<job>.json`, `results/gh_runs_summary.json` | GitHub run history of the five jobs (892 runs). |
| `research/lab0/usage.py`, `tests/research/test_usage.py` | The counters, and their 20 tests. |
| `raw_numbers_parts.py` -> `results/raw_numbers_parts.json` | Row 38: the size of each part of a stored raw-numbers record, read from the by-hand copy of 3 Dec on this PC. Bytes only. |

Row 38's sizes are of the content as compact JSON. The research log of 3 Dec
gave 179 KB and 3.8 KB a name; those came from a different way of sizing the
saved copy, which was not kept as a script. Guest access is `GUEST_PAGES` in
`engine/auth.py`.

Row 28's cost is the four strategy rows of the code file added together
(golden cross 133, the two score strategies and their shared file 548, top
decile 200, creator 370). Row 34's and row 33's "file lines" are raw line
counts of the named files. Function sizes in rows 5 to 9 are read off
`engine/screener.py`.
