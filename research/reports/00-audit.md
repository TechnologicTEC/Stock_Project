# Phase 0 audit report

Written 3 Dec 2026, 1pm NZ, by the lead session, on branch `research/phase-0`.
This is the Phase 0 gate. **Phase 1 has not started and does not start until
the owner has reviewed this.**

This report quotes results that already exist. It computes nothing new. Each
number names the script and result file it came from. Where no file holds a
number, the report says so.

## 1. Bottom line

**The validated score has four factors, not six.** The monthly validation
switches sentiment and analyst off (`scripts/validate_universe.py:99,123`).
Those two carry 25% of the live score's weight and have never been tested.

The rest, in order of how much it changes:

1. **Two errors inflated the platform's headline results.** Today's index
   lists were applied to every past date (survivorship). And the historical
   market cap multiplied a split-adjusted price by an unadjusted share count,
   which made stocks that later split look cheap in advance. With both fixed,
   the platform's strongest result, S&P 500 valuation, falls from t 3.11 to
   t 1.05.
2. **On the cleanest test the score is positive but not proven.** Sixty
   separate months, true index members, corrected market cap, dividends
   included: the composite's IC is +0.027 (t 1.80) in the S&P 500 and +0.023
   (t 1.66) in the S&P 400. The bar is 2.00. No single factor clears its bar
   of 2.58.
3. **Mid caps were never different.** The gap between the two indexes was
   +0.023 as the platform measures it and +0.001 on the corrected universe.
   Today's mid-cap list leaves out the members that were later dropped, and
   those were the low-scored, badly performing ones.
4. **The four-factor score cannot be told apart from valuation alone.** About
   a third of its IC is which sectors it leans to. The sector-specific
   thresholds are not shown to help.
5. **All five bots trail SPY after three months,** and golden cross has never
   placed an order of its own. Backtests on corrected scores are 8.6 points a
   year lower than on the platform's scores. Nothing clears the luck bar.
6. **The site has one active user.** 38 rows are labelled (37 when first
   written; row 38 was added on 3 Dec); nothing was deleted.
7. **Every week the platform throws away about 900 scores and about 20,000
   headlines.** A snapshot job is proposed, not built.
8. **No paid data is needed for the years measured.** Alpaca's free data
   returned prices for every past index member, delisted ones included. A
   later test on 8 companies that left in 2016-2020 found prices for all 8.

Nothing in production was changed by the research: no code, schema, bot,
schedule or data. No order was placed, cancelled or changed.

## 2. How to read the numbers

- **IC** is the rank correlation between the score and the return that
  followed, across the stocks on one date. Zero is no skill. In large US
  stocks +0.02 to +0.05 that holds up is a good result (PROGRAM.md Section 1).
- **t** is the average IC divided by its error. It must reach the **bar** to
  count as more than luck. The bar is Student's t at the number of independent
  dates, never 1.96.
- **Platform** means the way the monthly job measures: today's index list on
  every date, the engine's market cap, price-only returns.
- **Baseline** means the corrected way: every company that was a member on the
  date, corrected market cap, total returns (dividends included).
- **Sets.** A is today's list. B is today's names that were members then.
  C adds past members that still trade. D adds past members that are gone.
  D is the true-member set.
- **Two grids.**
  - The 91-day grid is the monthly job's own: a date every 30 days, a 91-day
    return, 61 dates worth about 20 independent ones. Bar 2.09, or 2.76 for
    the four factors as a family.
  - The monthly grid: 60 month-ends, a 21-trading-day return, no overlap.
    Bar 2.00, or 2.58 for the four factors.
  (Bars: `factor_tables.py` -> `results/factor_tables.json`, `bars`.)
- **Windows.** S&P 500: 1 Sep 2021 to 31 Aug 2026. S&P 400: 28 Jul 2021 to
  27 Jul 2026. These are the windows of the two stored results. **No
  score-versus-return number exists for any earlier date.** The owner confirmed
  this for Phase 0 on 3 Dec. From Phase 1 on, every new measurement uses one
  shared month-end calendar for both indexes; the stored windows are used
  only to reproduce old results.

All result files are under `research/workstreams/ws-00/results/`, and the
scripts under `research/workstreams/ws-00/`. Section 12 lists them.

## 3. Data audit

### 3.1 The data clients

PROGRAM.md says 15. There are 14 files in `engine/data_sources/`. Limits are
from `research/data/LIMITS.md` (2 Dec 2026), which marks each as from the
provider's page, from our code, or measured from a live response.

| # | Client | What it provides | History | Point-in-time? | Limit | Failure modes seen | Coverage measured |
|---|---|---|---|---|---|---|---|
| 1 | `alpaca_client` | Daily bars, quotes, corporate actions; the paper accounts | Its page says since 2016. Phase 0 pulled 10 Nov 2020 to 30 Nov 2026 | A day's price is a fact of that day. The adjusted series is rewritten by every later split, which is where the look-ahead came from. A ticker asked today can return another company's bars (SN, TLN) | 200 a minute for data, measured. 1,000 a minute for paper trading, measured | History call with no end date returns one month. `end` is exclusive. Positions on one exchange (TXSE) cannot be parsed. Seven names had wrong or missing cached price rows in production until 2 Dec; six of them changed a stored score. Paper fills have no opening auction | Bars for 254 of 254 past members, and for 10 of 10 delisted names in the source test |
| 2 | `edgar_client` | Company lookup, filing index with acceptance times, 8-K press releases | Not measured as a figure | Yes: filing date and acceptance time | 10 a second (SEC). Code waits 0.11 s | The ticker lookup downloads the whole ticker file on every call. No company number under today's ticker for BKH and NWE | 23,343 annual and quarterly reports read for 1,148 names |
| 3 | `edgar_fundamentals` | Every financial fact a company filed, with the date it was filed | Median first year: revenue 2010, net income 2009 | Yes, by filing date, first-filed values | Same as 2 | The "trailing twelve months" skips the fourth quarter for about 84% of name-dates. No check on how old a fact is. The share-count tag is absent for 19% of names. No facts file for OZK, FRC, SBNY, CADE | All three fundamental factors computable on 1 January for 37% of names in 2012, 59% in 2016, 71% in 2021, 79% in 2026 |
| 4 | `finnhub_client` | Live fundamentals, profile (sector), recommendations, insider sentiment, news, earnings calendar | Latest only. Recommendations: about 4 months per name | No | 60 a minute, measured. Documented limit not verified | Price targets refused on the free plan (0 rows). No past earnings results. BKH has an all-null profile. A failed profile once blanked the sector (the 9% bug) | 1,051 profiles. Sector found for 210 of 254 past members |
| 5 | `yfinance_client` | Price fallback; analyst rating changes | SPY from 29 Jan 1993 | No: adjusted, and unofficial | None documented. Blocked from GitHub's machines | Returns an empty list on failure. No history before removal for any of 10 delisted names | 1,004 of 925,815 cached price rows (4 tickers) |
| 6 | `analyst_history` | Analyst consensus as of a past date, replayed from rating changes | Not measured | Roughly, by event date | As 5 | Off in the monthly job: its source is blocked from GitHub | 195 rows, newest 25 Jul 2026 |
| 7 | `gdelt_client` | News tone from GDELT, through BigQuery | Not measured | By publication date | BigQuery's free allowance not verified. Code stops at 60 GB scanned | Never run in production | 0 rows |
| 8 | `rss_client` | Google News headlines | Latest only. Headlines are deleted after 10 days | No | None documented. Unofficial | Not measured | Not split out: 49,566 headlines in all from the two news sources |
| 9 | `sec_tickers` | SEC's name-to-ticker list | Latest only | No. Phase 0 used 58 archived monthly copies instead | As 2 | Not measured | Not measured |
| 10 | `fred_client` | Risk-free rate; USD/NZD fallback | Not measured | By observation date | 120 a minute | The exchange rate lags about 11 days (PROGRAM.md; not re-measured) | Not measured |
| 11 | `frankfurter_client` | Daily exchange rates | Not measured | Daily fixing | "No quotas" | Not measured | Rate last fetched 2 Dec |
| 12 | `supadata_client` | YouTube transcripts | n/a | By fetch time | 100 credits a month, 1 a second | Not measured | Not split out: 72 videos scanned |
| 13 | `youtube_data_api` | Channel uploads | n/a | By publish time | 10,000 units a day; about 8 used | Not measured | 586 scans, 583 green |
| 14 | `youtube_client` | Public feed and direct captions (fallback) | n/a | By publish time | None documented | Blocked from GitHub's machines | Runs on a PC only |

Sources: `LIMITS.md`; `pull_past_members.py` -> `past_members_pull.json`;
`delisted_price_test.json`; `step4_panel_tests.py` -> `step4_panel_tests.json`
(L1, X1); `s1_split_test.py` -> `s1_split_test.json`; `survivorship_stage34.py`
-> `survivorship_stage34.json` (sector source);
`feature_usage_evidence.py` -> `feature_usage_evidence.json`, as summarised in
`feature_usage_audit.md`; `gh_runs_summary.json`; `bt_golden_cross.py` ->
`bt_golden_cross.json`.

Still not verified, from `LIMITS.md`: Finnhub's documented limit, FMP's free
limit, BigQuery's allowance, Gemini's daily limit, which Supabase figure
triggers read-only, Supabase's data-transfer allowance, and delisted coverage
at Tiingo.

### 3.2 Survivorship: confirmed in both indexes

Today's lists (`engine/data/sp500.txt`, `sp400.txt`) are applied to every past
date. Membership was rebuilt by date from the public change logs.

- **The rebuilt lists hold exactly 500 and exactly 400 companies on all 61
  dates of each window.** The tolerance written beforehand was 5 and 12.
- On the first date, 80 of today's S&P 500 names were not yet members, and 82
  members of that day are missing from today's list. For the S&P 400 it is 184
  and 184.
- Over the whole window, 94 past S&P 500 members and 229 past S&P 400 members
  are absent from today's lists.
- 254 past members were identified and added back with prices and filings: 146
  still trade, 108 are gone. Set D then holds 99.0% of true S&P 500 members and
  98.9% of true S&P 400 members on average. (First counted as 150 and 104.
  Four of the 150 had in fact left; corrected 3 Dec, see below the table.)

(`membership_stage1.py` -> `membership_stage1.json`; `past_members_identity.py`
-> `past_members_identity.json`; `survivorship_stage34.json`.)

What it does to the result (91-day grid, price-only, engine market cap):

| IC (t) | A: today's list | B: members only | C: + dropped, still trading | D: + dropped, gone | A minus D (t) |
|---|---|---|---|---|---|
| S&P 500 composite | +0.0499 (2.05) | +0.0445 (1.77) | +0.0494 (1.95) | +0.0478 (1.92) | +0.0021 (0.34) |
| S&P 500 valuation | +0.0772 (3.11) | +0.0664 (2.57) | +0.0587 (2.26) | +0.0552 (2.10) | +0.0220 (3.48) |
| S&P 400 composite | +0.0148 (0.73) | +0.0144 (0.71) | +0.0427 (2.13) | +0.0468 (2.47) | -0.0320 (-3.11) |
| S&P 400 valuation | +0.0551 (2.47) | +0.0696 (2.85) | +0.0483 (1.95) | +0.0490 (2.02) | +0.0061 (0.57) |

(`survivorship_stage34.py` -> `survivorship_stage34.json`; column C from
`survivorship_column_c.py` -> `survivorship_column_c.json`.)

**Column C was corrected on 3 Dec (the owner).** Column C is meant to add only the
dropped members that still trade. Four companies had been counted in it
because their saved price series ran on to today, though each had left:
Healthcare Realty, WestRock, IHS Markit and SunPower (Section 3.5). With the
four taken out, column C went from +0.0491 (1.95), +0.0584 (2.23), +0.0437
(2.19) and +0.0495 (1.99) to the figures above. The script reproduces the
first figures exactly before it changes anything. Columns A, B and D are as
first computed: D holds the four either way, with their saved returns.

Two of those four also fed another company's prices into a few returns.
Measured, that moves no IC in this table by more than 0.0005 (Section 3.5).
Column D does not include that repair.

- **S&P 500 valuation was inflated by the universe.** The gap is itself beyond
  the bar (t 3.48).
- **The S&P 400 composite rises to the S&P 500's level** once the dropped
  members are back. The score rated them low and they then did badly: the
  names added by C returned -6.9% per 91 days with a mean score of 49.0,
  against +2.9% and 57.7 for B. (The score was 48.9 before column C was
  corrected. The return is -6.9% both ways: -6.91% before, -6.88% after.)
- **Returns fall, as predicted.** The average S&P 500 stock returned +3.03%
  per 91 days on today's list and +1.83% on true members.
- 79 (S&P 500) and 149 (S&P 400) rows had the company stop trading inside the
  91 days. Each gets its return to the last traded price, not 0%.

A correction to carry: three level figures for today's S&P 400 list were wrong
in the stage files, because SharkNinja (SN) and Talen (TLN) carry another
company's price bars before they listed. The average stock returned +3.23% per
91 days, not +4.69%. The stage files were left as they were; the corrected
figures are recorded in `research/archive/CHANGELOG-archive.md` and
`research/archive/LOG-archive.md` only.
**No result file holds them.** No true-member set and no IC is affected.

**S&P 400 data quality.** Its change log starts in January 2012 and all 628
rows are read. The count check passes on every date. There is no independent
check for it: no date-added column and no dated holdings list. The S&P 500's
membership agrees 99.7% with its page's "Date added" column
(`membership_date_added_check.json`; **not reproducible from the repo**: no script was
kept). The registered overlap check against a
dated holdings list was **not done** for either index: no free list was found.

### 3.3 How sectors are assigned

- A stock's sector is today's Finnhub industry, matched by keyword to one of
  the score's sector buckets. Today's label is used for every past date.
- **No name is blank.** But 64 of 500 S&P 500 names and 68 of 400 S&P 400
  names sit on the generic curves, because no keyword matches their industry.
  "Electrical Equipment" is the largest group. The live leaderboard reports 0
  because it only counts blank industries.
  (`setup_scratch.py` -> `sector_coverage.json`.)
- **How many past scores had a blank sector?** For runs before the current
  stored one this cannot be recovered: those runs were overwritten. In the
  current stored run, all 30,027 points match a fresh rebuild one to one and
  no difference is a sector difference.
- Giving the default-sector names a sector changes the score on 2,989 S&P 500
  and 2,997 S&P 400 name-dates, by about 4 points, and does not move the IC
  (-0.0003, t -0.37, and +0.0003, t 0.42).
  (`step4_rescored_tests.py` -> `step4_rescored.json`, B1.)
- **Whether sector labels changed over time was not measured.** No free dated
  source was found.

### 3.4 How far back usable filings go

Share of 1,154 names for which the engine can compute each factor on 1 January:

| Year | Valuation | Growth | Profitability | All three |
|---|---|---|---|---|
| 2012 | 48% | 58% | 73% | 37% |
| 2016 | 62% | 81% | 84% | 59% |
| 2021 | 73% | 92% | 93% | 71% |
| 2026 | 80% | 98% | 99% | 79% |

(`step4_panel_tests.py` -> `step4_panel_tests.json`, X1.)

- Valuation is the short one every year. The engine's share-count tag is
  missing for 19% of names.
- These are names that were in an index in 2021-26, not the members of each
  earlier year.
- **For Phase 1's time splits:** PROGRAM.md assumes usable history "from about
  2010". For the existing score that is too early. In 2016 only 59% of these
  names can be given all three fundamental factors.

### 3.5 Delisted prices

Ten delisted former members were chosen by a rule written beforehand, then
four sources were tried.

| Source | Result |
|---|---|
| Alpaca (existing keys) | Daily history to the last trading day for all 10 |
| yfinance | No history before removal for any of the 10, by the file's own summary. Eight returned no bars. SBNY's bars start in Aug 2024, after it was removed. ROKU returned 2 bars |
| Alpha Vantage (3 calls) | SIVB and KVUE returned. FRC refused |
| FMP connector | Refused both names tried |
| Financial Datasets | Not tested: no plan, zero balance |

(`delisted_price_test.json`, `delisted_sample.json`. **Their numbers are
not reproducible from the repo**: no script was kept, and the test called three
outside sources on one day.)

Alpaca then returned bars for all 254 past members. So no paid source is
needed for the years measured. Section 9 prices the options all the same.

**The same test on 2016-2020 leavers (run 3 Dec 2026, on the owner's instruction).**
Alpaca only. It checks bar dates and nothing else: no price was read, and no
return, score or IC was computed on those dates.

- **Result: 8 of 8 covered.** Each name has daily bars from before it left
  the index to its last trading day.
- **The sample is 8 names, not 12.** The rule is the first test's: in each
  index, the 3 most recent takeovers and the 3 most recent failures among
  2016-2020 removals, read from the change log's own reason. By that wording
  each index has only one failure in those years.

| Index | Why it left | Name | Left the index | Its bars |
|---|---|---|---|---|
| S&P 500 | Taken over | Noble Energy (NBL) | 12 Oct 2020 | 4 Jan 2016 to 2 Oct 2020 |
| S&P 500 | Taken over | E-Trade (ETFC) | 7 Oct 2020 | 4 Jan 2016 to 1 Oct 2020 |
| S&P 500 | Taken over | Allergan (AGN) | 12 May 2020 | 4 Jan 2016 to 8 May 2020 |
| S&P 500 | Bankruptcy | PG&E (PCG) | 18 Jan 2019 | 4 Jan 2016 to 2 Dec 2026 (still trades) |
| S&P 400 | Taken over | Taubman Centers (TCO) | 29 Dec 2020 | 4 Jan 2016 to 28 Dec 2020 |
| S&P 400 | Taken over | Dunkin' Brands (DNKN) | 21 Dec 2020 | 4 Jan 2016 to 14 Dec 2020 |
| S&P 400 | Taken over | Delphi Technologies (DLPH) | 7 Oct 2020 | 5 Dec 2017 to 1 Oct 2020 |
| S&P 400 | Delisted | comScore (SCOR) | 13 Feb 2017 | 4 Jan 2016 to 7 Feb 2017 |

What the test also showed:

- **Alpaca's history starts on 4 Jan 2016.** That is the first bar for every
  name listed before then. There is no price for 31 Dec 2015, and no 12-month
  momentum before about January 2017.
- **The date a name is asked "as of" matters.** Each name was asked three
  times: as of 1, 15 and 45 days before it left. For two names the answer
  asked 1 day before was a different series, because that day was after the
  last trade:
  - DLPH came back with 1,196 bars from 4 Jan 2016. Delphi Technologies only
    began trading on 5 Dec 2017 (711 bars). The extra bars belong to the
    earlier company that used the ticker.
  - SCOR came back with 2,745 bars running to today, against 277 to its
    delisting.

  The rule written beforehand keeps the longest answer, so it kept those two.
  The table shows the answers asked while each company still traded. All 8
  are covered either way.
- **The owner then replaced "keep the longest answer" with an identity rule.**
  It is described below, with the re-check of all 254 past members it led to.
  Under it the 8 names above are still all covered.
- **What the test does not show.** The six takeovers are all from 2020, and
  there are two failures. It says little about a company that failed and was
  delisted in 2016-2018.

(`delisted_source_test_2016_2020.py` -> `delisted_sample_2016_2020.json`,
`delisted_price_test_2016_2020.json`. 24 Alpaca data calls, read-only.)

**The identity rule, and all 254 past members re-checked (3 Dec, the owner's
follow-up).**

The rule: a price series is accepted as a company's own only if its traded
bars fall on dates when SEC's dated ticker lists carry that company's number.
A bar counts as traded when its volume is above zero. The length of the series
plays no part. (`research/lab0/identity.py`; 58 SEC list copies, 3 Jan 2021 to
1 Nov 2026.)

Alpaca's own asset ID could not be used as the key. Its asset records hold no
dates, and 85 of the 254 past members have no record at all.

All 254 saved series were judged from files already on disk, whatever the
reason the company left. Dates and volumes only; no price was read.

| Verdict | Names | What it means |
|---|---|---|
| Own | 235 | Every traded bar is on a date the company was listed |
| Padded | 11 | Nothing foreign, but the series carries on after the last trade as bars with no volume. Nine have one such bar. Signature Bank has 509, WW 33 |
| Flagged as spliced | 8 | Traded bars on dates when SEC's lists did not carry that company number |

The 8 flagged names:

| Name | What the saved series holds | Close enough to a member date for a Phase 0 return to read it? |
|---|---|---|
| IHS Markit (INFO) | Its own bars to 25 Feb 2022, then bars with no volume, then traded bars from 10 Oct 2024. Alpaca's list now gives the symbol to a Harbor fund | No: 955 days after its last member date |
| SunPower (SPWR) | Traded bars from 22 Apr 2025, after its number left SEC's lists | No: 674 days after |
| Healthcare Realty (HR), the company taken over in 2022 | Carries on trading to today, as the company that took it over and kept the name | **Yes.** It left the index on 21 Jul 2022, 28 days after its last member date |
| WestRock (WRK) | Carries on trading to today. `extra_changes.csv` records its merger into Smurfit Westrock on 8 Jul 2024 | **Yes.** 21 days after its last member date |
| Navient (NAVI) | 20 traded bars after the newest SEC copy, the only copy without its number. Alpaca's list names the symbol "Navient Holdings" today | No: 1,233 days after |
| Aspen Technology (AZPN), QuidelOrtho (QDEL), R1 RCM (RCM) | 394 traded bars from before the company number Phase 0 used first appears. `past_members_overrides.csv` already records that each changed number in 2022 while its ticker carried on | These are bars before the member dates, under the earlier number |

What this means:

- **"Keep the longest answer" picked a wrong series once in 254:** IHS Markit.
  The 19 names not judged "own" were asked again, as of the middle of each
  member span. IHS Markit came back as its own 326 bars, ending 25 Feb 2022.
  The other 18 came back the same as saved. So for those, the padding or the
  carry-on is what Alpaca returns, whatever date it is asked as of.
- **Two names fed another company's prices into Phase 0 returns:** Healthcare
  Realty and WestRock, on their last member dates. The effect is measured
  below.
- **Padding changed no return.** That is measured below too.
- For four names one of the three questions had been asked after the last
  trade.

(`past_members_series_check.py` -> `past_members_series_check.json`. 38 Alpaca
data calls for the 19 names, asked twice, and 2 calls for the asset list.)

**The source test extended to the earliest leavers (3 Dec, the owner's follow-up).**
The 3 earliest removals of 2016-2018 in each index, whatever the reason. Each
was asked only as of days when it was still a member. Bar dates only.

| Index | Name | Left the index | Why, by the log | Its bars | Bars before it left | Result |
|---|---|---|---|---|---|---|
| S&P 500 | Fossil Group (FOSL) | 5 Jan 2016 | Other | 4 Jan 2016 to today | 1 | Covered |
| S&P 500 | "Chubb", ticker ACE | 19 Jan 2016 | Taken over | 4 Jan 2016 to today | 10 | **Not covered** |
| S&P 500 | Precision Castparts (PCP) | 1 Feb 2016 | Other (no reason given) | 4 Jan to 29 Jan 2016 | 19 | Covered |
| S&P 400 | Towers Watson (TW) | 5 Jan 2016 | Merged | 4 Jan 2016 only | 1 | Covered |
| S&P 400 | Atwood Oceanics (ATW) | 19 Jan 2016 | Other | 4 Jan 2016 to 5 Oct 2017 | 10 | Covered |
| S&P 400 | Extra Space Storage (EXR) | 19 Jan 2016 | Other | 4 Jan 2016 to today | 10 | Covered |

- **5 of 6 covered. One is not: ACE.** The log's row removes ticker ACE under
  the name "Chubb", with the reason "ACE Ltd acquired Chubb and retained the
  CB ticker". For a takeover the rule expects the bars to stop. ACE's run on
  to today. My reading, not checked: ACE is the buyer, which still trades
  under another ticker, and the company that really left was the old Chubb,
  which this row gives no ticker for. **The work stopped here, as instructed.
  Nothing else was asked.**
- **All six left within a month of Alpaca's first bar.** So "covered" means
  very little for them: Towers Watson has one bar.
- Five of the six could be asked as of one day only (4 Jan 2016), so the
  "answers must agree" part of the rule had nothing to compare.

(`delisted_source_test_2016_2020.py` -> `delisted_sample_2016_2018_earliest.json`,
`delisted_price_test_2016_2018_earliest.json`. 7 Alpaca data calls.)

**The owner's ruling on ACE (3 Dec).** 5 of 6 is accepted. ACE is a quirk of the
change log: ACE was the buyer. The old Chubb Corp left in mid-January 2016,
before the 2016-2021 test's first possible date, so it can never enter that
test. No call was made for CB: that ticker was reused, and the identity rule
cannot verify a series from before 2021.

**The sample that replaced it (3 Dec, the owner).** Names that left in January
2016 test almost nothing. The replacement: in each index, 3 names that were
members through the whole of 2016 and left in 2017-2018, whatever the reason.
I took the 3 earliest such leavers. 49 of the S&P 500's 52 removals in those
two years qualify, and 83 of the S&P 400's 103. Same rules: bar dates only.

| Index | Name | Left the index | Why, by the log | Its bars | Bars before it left | Result |
|---|---|---|---|---|---|---|
| S&P 500 | St Jude Medical (STJ) | 5 Jan 2017 | Taken over | 4 Jan 2016 to 4 Jan 2017 | 254 | Covered |
| S&P 500 | Spectra Energy (SE) | 28 Feb 2017 | Taken over | 4 Jan 2016 to 24 Feb 2017 | 289 | Covered |
| S&P 500 | Pitney Bowes (PBI) | 1 Mar 2017 | Other | 4 Jan 2016 to today | 291 | Covered |
| S&P 400 | IDEXX Laboratories (IDXX) | 4 Jan 2017 | Other | 4 Jan 2016 to today | 253 | Covered |
| S&P 400 | Triumph Group (TGI) | 2 Feb 2017 | Other | 4 Jan 2016 to 24 Jul 2025 | 273 | Covered |
| S&P 400 | Intersil (ISIL) | 28 Feb 2017 | Taken over | 4 Jan 2016 to 23 Feb 2017 | 288 | Covered |

- **6 of 6 covered.** Every name has a full year of bars before it left,
  starting on Alpaca's first day.
- Each was asked as of 15 and 45 days before it left. The two answers are the
  same series for all six.
- Three are takeovers and three left for other reasons. None is a failure.

(`delisted_source_test_2016_2020.py` ->
`delisted_sample_2017_2018_members_through_2016.json`,
`delisted_price_test_2017_2018_members_through_2016.json`. 12 Alpaca data
calls.)

**A series ends at its last bar with volume (3 Dec, the owner).** This is now a
rule in code, with tests: `past_prices.end_at_last_trade`, used by
`identity.own_bars`. Padded bars with no volume never count as trading. A day
with no volume inside a series is kept; only the tail is cut. Phase 0's own
scripts were not changed.

**The effect of the two spliced series, measured (3 Dec, the owner).**

How: the saved panels were read, not rebuilt. Healthcare Realty was ended on
20 Jul 2022, the day before the log removes it. WestRock was ended on 5 Jul
2024, the last trading day before its merger date in `extra_changes.csv`.
Their forward returns were worked out again, and every IC was computed again
with Phase 0's own functions. A name whose series has ended gets its return
to its last traded close, as registered. No score was recomputed.

The check on the method: from the saved panels the script reproduces every
stored IC exactly, and re-pricing from the saved series changes no value.

**Row by row, the splices mattered.** Each name had 3 rows changed on the
30-day grid and 12 on the monthly grid.

| Name | Row | Saved | On its own series |
|---|---|---|---|
| WestRock | 91-day return from 18 May 2024 | -18.95% | -2.70% |
| WestRock | 91-day return from 17 Jun 2024 | -6.52% | +3.04% |
| Healthcare Realty | 91-day return from 23 Jun 2022 | -15.65% | -8.20% |
| Healthcare Realty | 21-day total return from 30 Jun 2022 | +17.5% | -11.0% |

**On the ICs, the effect is very small.** IC, with t in brackets:

| Number | Saved | With the two ended |
|---|---|---|
| S&P 500 baseline, monthly, composite | +0.0274 (1.80) | +0.0274 (1.80) |
| S&P 500 baseline, monthly, valuation | +0.0218 (1.17) | +0.0219 (1.17) |
| S&P 400 baseline, monthly, composite | +0.0226 (1.66) | +0.0228 (1.67) |
| S&P 400 baseline, monthly, valuation | +0.0249 (1.48) | +0.0251 (1.49) |
| S&P 500 baseline, 91 days, composite | +0.0366 (1.52) | +0.0366 (1.52) |
| S&P 400 baseline, 91 days, composite | +0.0400 (2.12) | +0.0404 (2.14) |
| Survivorship table, set D, S&P 500 composite | +0.0478 (1.92) | +0.0478 (1.92) |
| Survivorship table, set D, S&P 500 valuation | +0.0552 (2.10) | +0.0554 (2.11) |
| Survivorship table, set D, S&P 400 composite | +0.0468 (2.47) | +0.0468 (2.47) |
| Survivorship table, set C, S&P 500 composite | +0.0491 (1.95) | +0.0495 (1.97) |
| Survivorship table, set C, S&P 400 composite | +0.0437 (2.19) | +0.0434 (2.17) |

- 220 numbers were compared in each index: the survivorship table's sets C
  and D and their differences, and the factor tables for true members on both
  grids, all five holding periods, raw and sector-neutral.
- **The largest move of any IC is 0.0004 in the S&P 500 and 0.0005 in the S&P
  400.** The largest move of any t is 0.19 and 0.10.
- Set C moves a little more than set D because the two names leave it. Their
  series ran on to today, so Phase 0 had counted them as still trading.
  Column C of the table in Section 3.2 has since been corrected by taking
  four such names out. Its figures there (+0.0494 and +0.0427) are not the
  ones in this table, which also re-prices the two names.
- **No number changes side of its own bar.** Each t was checked against the
  bar registered for it: Student's t for a composite, the four-factor bar for
  a single factor.

**Padding, measured.** A third version also ended the other padded names, and
the three whose later bars the rule flags (IHS Markit, SunPower, Navient), at
their own last traded bar. No forward return changed for any of them. Seven rows
gained only the "stopped trading" flag (IHS Markit, Signature Bank, National
Instruments). So padding gave the same returns as the registered rule.

**The numbers in the rest of this report are not changed.** They are as
first computed, with the saved series.

(`splice_effect.py` -> `splice_effect.json`. No network.)

### 3.6 Faults found in production data (read-only; fixed by the owner's side session)

Seven names had wrong or incomplete cached price rows in production.

- **Wrong prices (a false one-day cliff):** SNDK, DD and KLAC.
- **Missing days:** KO and MSFT (181 trading days each), PLTR and VEEV (122
  each).
- **Six of the seven changed a stored score:** KO and MSFT on 56 dates each,
  VEEV on 38, PLTR on 33, DD on 9, SNDK on 5. KLAC changed none.
- The file's list of cliffs with no match in the fresh pull also holds BIIB
  (4 Nov 2020) and CCL (9 Nov 2020). Both dates fall before the fresh pull
  begins (10 Nov 2020), so the file cannot say whether they are faults.
  The log (`research/archive/LOG-archive.md`) does not count them as faults,
  and neither does this report.

The effect on the validation IC was under 0.001. The effect on those names'
own scores was large (the biggest single change was 27.2 points). The rows
were corrected and the code fix (`c6893a8`) went live on 2 Dec.
(`prod_price_cache_check.json`, whose numbers are **not reproducible from the repo**:
no script was kept, and the production rows it read have since been corrected;
`gate2b_fresh_rebuild.py` -> `gate2b_sp500.json`.)

## 4. Baseline autopsy

### 4.1 The research loop matches the engine

- **Gate 1.** On 20 tickers the research loop and the engine's own loop give
  the same 1,220 points, every score identical.
  (`gate1_loop_equality.py` -> `gate1.json`.)
- **Gate 2.** The stored S&P 500 result is reproduced: stored IC +0.050,
  t 2.05; fresh +0.0499, t 2.05, on the same 30,027 points. The S&P 400:
  stored +0.015, t 0.72; fresh +0.0148, t 0.73.
  (`gate2a_stored_points.py` -> `gate2a.json`; `gate2b_fresh_rebuild.py` ->
  `gate2b_sp500.json`, `gate2b_sp400.json`.)

So every later difference is a real difference in method, not a slip in the
rebuild.

### 4.2 The split error

The engine's historical market cap is a split-adjusted price times the share
count as first reported (`engine/screener_history.py:146`). Before a later
split the market cap comes out too low, so the stock looks cheap. The same
happens before a spin-off.

| | Name-dates with a market cap | Cap is wrong |
|---|---|---|
| S&P 500, today's list | 23,362 | 1,706 (7.3%) |
| S&P 500, true members | 23,656 | 1,449 (6.1%) |
| S&P 400, today's list | 19,379 | 713 (3.7%) |
| S&P 400, true members | 19,511 | 528 (2.7%) |

89 splits were found in 77 names. On the S&P 500 rows where the cap was too
low, the valuation score averaged 73.7 as the engine computed it and 37.7
corrected, and those stocks went on to return +7.1% per 91 days against +2.8%
for the rest. The engine was scoring future splitters as cheap.

Both errors together (91-day grid, price-only):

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

(`s1_split_test.py` -> `s1_split_test.json`.)

The prediction (engine minus corrected is positive) held in all eight cells,
each beyond the bar. Top-left to bottom-right of the two S&P 500 valuation
rows is the headline: **t 3.11 becomes t 1.05.**

### 4.3 Each factor, on the cleanest test

Monthly grid, 21 trading days, 60 separate months. Bar 2.00 for the composite,
2.58 for the four factors.

| IC (t) | S&P 500 platform | S&P 500 baseline | S&P 400 platform | S&P 400 baseline |
|---|---|---|---|---|
| Composite | +0.0327 (2.09) | +0.0274 (1.80) | +0.0075 (0.57) | +0.0226 (1.66) |
| Valuation | +0.0407 (2.82) | +0.0218 (1.17) | +0.0307 (2.03) | +0.0249 (1.48) |
| Growth | +0.0096 (0.60) | +0.0077 (0.48) | -0.0084 (-0.54) | +0.0016 (0.11) |
| Profitability | -0.0089 (-0.88) | -0.0023 (-0.20) | -0.0204 (-1.84) | +0.0078 (0.72) |
| Momentum | +0.0288 (1.06) | +0.0262 (0.94) | +0.0148 (0.66) | +0.0141 (0.61) |

(`factor_tables.py` -> `factor_tables.json`; coverage in
`build_return_panel.py` -> `return_panel.json`.)

*Added 3 Dec:* with the two spliced series of Section 3.5 ended where they
should end, the S&P 400 baseline composite is +0.0228 (t 1.67) and its
valuation +0.0251 (t 1.49). The S&P 500 composite does not move, and its
valuation is +0.0219 (t 1.17). The table is as first computed.

- **On the baseline nothing clears its bar.**
- **As the platform measures it, the S&P 500 would pass** (composite t 2.09,
  valuation t 2.82). The corrections are what take it under.
- On the 91-day grid, baseline, total return: S&P 500 composite +0.0366
  (t 1.52); S&P 400 composite +0.0400 (t 2.12, over the single-test bar of
  2.09).
  **This does not count as a result.** It is one of about 40 cells measured
  on the same five years (two indexes, two grids, several versions of the
  score and of the return). Among that many, one cell over a single-test bar
  is what chance gives. No claim rests on it, and it is not to be quoted as
  evidence that the score works in mid caps.
- **What each factor adds beyond the other three:** valuation +0.0296 (t 2.01)
  in the S&P 500 and +0.0291 (t 2.07) in the S&P 400, under the family bar.
  Growth, profitability and momentum add little.
- **Composite against valuation alone:** no measurable difference. +0.0056
  (t 0.20) in the S&P 500 and -0.0023 (t -0.09) in the S&P 400.
- **Sector-neutral:** S&P 500 composite +0.0176 (t 1.37), from +0.0274.
  S&P 400 +0.0159 (t 1.30), from +0.0226. About a third of the IC is which
  sectors the score leans to.
- **Dividends:** including them raises valuation's IC (+0.0064, t 5.63, in the
  S&P 500 on the 91-day grid) and lowers the composite's (-0.0041, t -3.97).
- **Longer holding periods** (63, 126, 252 trading days): same signs, no cell
  beyond its bar.
- **The top fifth by score** beat the average stock by 0.33 points a month in
  the S&P 500 and 0.39 in the S&P 400.

Coverage: 492 names a month with a score on today's S&P 500 list and 499 on
true members; 393 and 396 for the S&P 400. Months with a finished return: 60
at 21 days.

### 4.4 Mid-cap diagnosis

On the 58 months the two indexes share (`step4_panel_tests.json`, M1):

| | S&P 500 | S&P 400 | Gap (t) |
|---|---|---|---|
| Platform | +0.0298 | +0.0071 | +0.0227 (1.90) |
| Platform, complete data only | +0.0348 | +0.0080 | +0.0267 (2.04) |
| Baseline | +0.0244 | +0.0232 | +0.0012 (0.10) |

- Restricting to complete data did not close the gap, so it was **not the
  data**. Coverage is the same in both indexes (valuation 76% and 80%).
- On the baseline the gap is gone. So it was **not the market** either.
- **It was the universe.** Today's mid-cap list leaves out the members that
  were later dropped. The registration did not list that cause.
- Factor by factor, on today's list the S&P 400's profitability is -0.0204
  and growth -0.0084; on true members both are positive (+0.0078, +0.0016).
  On the baseline, profitability is the only factor whose sign differs
  between the indexes (-0.0023 in the S&P 500, +0.0078 in the S&P 400). Both
  are far inside the noise (t -0.20 and 0.72).

### 4.5 Other input faults, measured

| Fault | How common | Effect of repairing it on the composite IC |
|---|---|---|
| "Trailing twelve months" skips the fourth quarter | Revenue: 84.0% of S&P 500 name-dates (24,226 of 28,844), 83.0% of S&P 400 (18,390 of 22,168) | S&P 500 -0.0037 (t -0.75); S&P 400 +0.0014 (t 0.29) |
| EPS growth measured across a split | 4.0% (1,139 of 28,667) and 1.4% (320 of 22,435) of name-dates | +0.0005 (t 0.57); +0.0003 (t 0.61) |
| Share count over 400 days old | 13.3% (3,111 of 23,362, from 101 names) and 14.7% (2,868 of 19,468, from 89 names) of name-dates | Not repaired |
| No share count at all | 19% of names | Not repaired |

(`s1_split_test.json` for the counts; `step4_rescored.json` for the repairs.)

The fourth-quarter repair changes the score on 26,202 S&P 500 name-dates, by
about 5 points. **It changes most individual scores and does not move the
measured IC.** Examples from the log: Walmart's share count on 1 June 2024 is
from January 2012; Apple's "twelve months" on that day counts the March
quarter twice.

### 4.6 Sector thresholds

Predicted to help. **Not supported.** Scoring every stock on the generic
curves does as well: sector-aware minus generic is -0.0041 (t -0.95) in the
S&P 500 and -0.0020 (t -0.62) in the S&P 400. (`step4_rescored.json`, T1.)

### 4.7 Do the labels mean anything?

S&P 500, baseline, return over the average stock per 91 days
(`step4_panel_tests.json`, C1):

| Strong Buy | Buy | Hold | Sell | Strong Sell |
|---|---|---|---|---|
| +0.87 | +0.67 | -0.25 | -0.78 | -1.11 |

- Right order, no pair wrong. No single label is beyond its bar (largest
  t 1.87).
- As the platform measures it, Strong Buy shows +2.54 (t 2.51). The
  corrections cut that by about two thirds.
- S&P 400, baseline: +1.78, +0.31, -0.58, +0.44, -0.85. One pair out of order.
- About 7% of name-dates are Strong Buy and 1% Strong Sell. Half are Hold.

### 4.8 Filing times

Of 23,343 annual and quarterly reports, 59.6% reach the SEC after the market
closes. On the 91-day grid the engine buys at the as-of close, so about 0.6%
of its name-dates use a filing that most likely arrived after the purchase.
The monthly grid buys a day later and is clear of it.
(`step4_panel_tests.json`, L1.)

### 4.9 The flipped signs on the owner's own holdings

In 2,000 random sets of 10 S&P 500 stocks, at least one of the four factors
shows the opposite sign to the whole index in 81.5% of sets, and three or more
do in 8.0%. So three flipped signs on ten holdings is what random stocks do
about one time in twelve. It says nothing about the holdings.
(`step4_panel_tests.json`, H1.) The sector-matched repeat was **not done**: it
needs the holdings, which were not read.

### 4.10 Four factors against six

On the live leaderboards of 28 and 29 Nov (`step4_panel_tests.json`, P1):

- Rank correlation between the six-factor score and a four-factor score of the
  same rows: 0.985 (S&P 500), 0.986 (S&P 400).
- Top 15 overlap: 12 of 15 in both.
- Scores of 75 or more: 11 names on six factors, 45 on four (S&P 500).

So the ranking is nearly the same, but the unvalidated two factors pull scores
toward the middle. A cut-off of 75 picks about four times as many names on
four factors.

### 4.11 How many tests Phase 0 ran

From the `n_variants_tried` fields in `research/registry/ws-00.yaml`: S1 2,
S2 1, S3 1, U1 4, and one each for F1, F2, F3, M1, T1, C1, B1, L1, R1, H1, X1
and P1. That is 20. The bot work adds 16 score-bot backtests, 1 golden cross
and 1 creator. All of these look at the same five years, so none is a fresh
test of the score.

## 5. Feature usage audit

Full audit: [`feature_usage_audit.md`](../workstreams/ws-00/results/feature_usage_audit.md).
Measured 3 Dec 2026, 8:32am NZ. Nothing was deleted or changed.

- **One active user.** 4 accounts, 1 active user. Per-account figures were
  taken out before publication (decision 11); they are in the local archive.
- **38 rows labelled:** KEEP 16, MEASURE-FIRST 11, SIMPLIFY 5, CUT 3, MERGE 3.
  (First written as 37 rows with MEASURE-FIRST 10. Row 38 was added on 3 Dec.)
- **Clear evidence of no use:** the manual Paper Trading page (7 orders ever,
  the last on 24 Aug 2026); saved scores and saved backtests (0 rows each,
  ever); the historical analyst and news-tone inputs (newest row 25 Jul 2026).
- **Seven features leave no trace:** Portfolio Health, the News page, the
  cross-signal box, Backtesting, the Assistant, on-demand screens, and views
  of the Trading Bot page.
- **A protected warning has gone quiet.** The Screener's per-ticker
  track-record note reads a result that lasts 120 days. The newest is from
  25 Jul, so all had expired by 22 Nov. It now shows nothing for any ticker.
  **Corrected 3 Dec:** the track-record line shows nothing, but the page is
  not blank there. In its place it prints a caption that begins "Not
  validated yet". That is wrong for the 6 tickers whose result was run and
  has since expired.
- **Sentiment and analyst** carry 25% of the weight and are not validated.
  Headlines take 61.1 MB, 17% of the database.
- **Database:** 363.0 MB of 500 MB. Room left: 137 MB.

(`feature_usage_code.py` -> `feature_usage_code.json`;
`feature_usage_evidence.py` -> `feature_usage_evidence.json`;
`feature_usage_paper_orders.py` -> `feature_usage_paper_orders.json`;
`gh_runs_summary.json`.)

**Since the audit:** the owner approved the page-view counter. It is live (commit
`8e2ae4a` on `main`, not on this branch). The MEASURE-FIRST rows that wait on
it should be re-read in mid-January 2027.

**Decided 3 Dec (decision 7).** The owner approved the labels, with one row added
and three changes. Approved is not removed: nothing was deleted or changed in
production by this decision, and the removals are Phase 6 work.

- **Row 38 added, MEASURE-FIRST:** the history block inside the raw-numbers
  table.
  - The table is 51.9 MB on disk, 14% of the database, for 997 names.
  - Sized as content, the block is 157.3 KB a name and the current values
    3.4 KB. The block is 97.9% of each record: 153.1 MB of 156.5 MB.
  - The two readers of the record (the score and one hand tool) take the
    current values and nothing else. No reader of the block was found in
    `engine/`, `app/`, `scripts/`, `research/` or `tests/`.
  - Not measured: how much space the table would hand back without it.
  - The log of 3 Dec gave 179 KB and 3.8 KB a name. Those came from a
    different way of sizing the saved copy, not kept as a script.
- **Row 11 (historical analyst and news-tone inputs): CUT stands, but
  removal waits** until WS-05 and WS-10 have reported, in case they reuse the
  code.
- **Row 10 (the track-record note): it will say plainly that there is no
  current result.** A separate small production change, made now on its own
  branch and shown to the owner before merge. Where its result should come from
  is still decided in Phase 1.
- **A "demo value" column is added to the audit table:** how much a row helps
  a person who is shown the site understand the project. High 7, Medium 7,
  Low 9, None 15. These are judgements, under a rule written after the usage
  figures were known.
  - The mid-January re-read of the page-view rows weighs it beside the view
    counts, because the site has one active user.
  - The guest demo can open five pages (Dashboard, Holdings, Health,
    Backtest, Assistant). The Screener, Validation and Trading Bot pages,
    all graded High, are closed to it. Reported, not a proposal.
  - **That was measured on the morning of 3 Dec.** The same evening the owner had
    those three pages opened to the guest demo, read-only (Section 15), so
    the guest demo now opens eight pages. The grades and the "closed" notes
    in the audit table are left as measured.

(`raw_numbers_parts.py` -> `raw_numbers_parts.json`; `GUEST_PAGES` in
`engine/auth.py`; registry `WS00-A1`, `demo_value_rule` and
`decided_3_dec_2026`.)

## 6. Bot audit

Full audit: [`bot_audit.md`](../workstreams/ws-00/results/bot_audit.md).
Read-only throughout.

### 6.1 Live, 31 Aug to 1 Dec 2026 (65 sessions)

SPY returned -3.41% with dividends over the same sessions.

| Bot | Return | Against SPY | Largest fall |
|---|---|---|---|
| Golden cross | -3.00% | +0.41 | -11.5% |
| Strong Buy | -5.98% | -2.57 | -14.7% |
| Top decile | -6.52% | -3.11 | -13.7% |
| Top 15 | -13.43% | -10.02 | -24.5% |
| Creator | -14.46% | -11.05 | -28.6% |

(`bot_live_audit.py` -> `bot_live_audit.json`.)

- **Golden cross has never traded.** It shares one Alpaca account with the SPY
  test harness. The account's only order is the harness's $10,000 SPY buy of
  1 Sep. It holds 100% SPY, not the 95% its rule gives, and received no SPY
  dividend.
- **Fills cost 17.9 basis points on average** against the official open (224
  fills; median 2.0). Filled inside the first minute: 7.2. Filled later: 32.0.
- **The bot page's SPY line** starts a day late and leaves out dividends. The
  effect is up to 0.7 points on a bot's gap to SPY. No bot's standing changes.
  **Decided 3 Dec (decision 10):** a note goes under the chart now, in the owner's
  wording, and the line itself is fixed in Phase 5. The note: "This SPY line
  is price-only and starts at the 1 Sep close. On a total-return basis from
  the 31 Aug close, SPY returned -3.41% over the same period, against -2.98%
  shown." Because the two figures are fixed measurements, the page adds that
  both are to 1 Dec 2026.
- **No decision used information from the future.** The look-ahead is in the
  score's history, not in the live bots.

**Decided 3 Dec (decision 8): leave the golden cross account as it is.** No
order is placed. Recorded:

1. Golden cross's live result is not counted for or against its rule until it
   places its first order of its own.
2. The harness stays off. The SPY benchmark bot planned for WS-15 gets its
   own new paper account.
3. The bot page should say the position came from the launch-day test. That
   is a production wording change, on the Phase 6 list for separate approval.
4. A guard in code, added by the owner: the harness cannot be switched on while
   its keys are shared with an active bot. A small production change on its
   own branch, shown to him before merge (Section 15).

**Dividends, checked 3 Dec at the owner's request.** Alpaca does credit dividends
to the paper accounts, but it did not credit SPY's.

| Account | Dividend payments | Paid |
|---|---|---|
| Top 15 | 4 | $15.48 |
| Strong Buy | 4 | $7.48 |
| Top decile | 17 | $14.96 |
| Creator | 0 | $0 |
| The SPY account (golden cross) | 0 | $0 |

- 25 payments, $37.92 in all, since the bots were funded.
- Alpaca's own list has one SPY dividend in the window: ex-date 18 Sep,
  payable 30 Oct, $1.888834 a share. The account held 13.125418 shares, so
  $24.79 was due. That is 0.25 points on $10,000. It had not been paid 34
  days after the payable date.
- So a stock bot's equity already includes the dividends it was paid, and the
  SPY account's does not include SPY's.
- **One rule, decided by the owner on 3 Dec.** Every account is measured on total
  return. Any dividend an account was owed and not paid is added back in the
  measurement, not in the account.
  - Before Phase 5, the dividends owed to the three stock-holding bots are
    checked against the dividends paid.
  - This replaces a two-part rule I had first recorded (stock bots against
    SPY with dividends; an account holding SPY against SPY without).
  - No number in this report changes. Its main SPY figure is total return
    (-3.41%), and the bot audit shows the price-only figure beside it
    (-3.65%).
  - Under the rule, the SPY account's -3.00% would have $24.79 added back,
    0.25 points. That sum is not done here: owed-against-paid is checked for
    every account first.
- Not checked: why SPY's was not paid; whether every stock dividend owed was
  paid; whether the creator bot was owed any.

(`dividend_credit_check.py` -> `dividend_credit_check.json`. Read-only.)

### 6.2 The simulator reproduces the live bots

It drives the real strategy and order code; only the broker and the journal
are simulated.

- Decisions: golden cross 130 of 131 runs; top 15, Strong Buy and top decile
  6 of 6 each; creator 42 of 42. The one miss is the harness's launch-day
  order under an older rule.
- Path against Alpaca's official daily equity: largest gap +0.271%, inside the
  0.50% tolerance.

(`bot_decision_check.py` -> `bot_decision_check.json`; `bot_path_check.py` ->
`bot_path_check.json`.)

### 6.3 Backtests

- **Golden cross, 11 Nov 1993 to 2 Dec 2026:** 9.21% a year against SPY's
  10.68%. Largest fall -32.3% against -55.2%. 16 round trips.
  (`bt_golden_cross.py` -> `bt_golden_cross.json`.)
- **Top 15, Strong Buy, top decile, 58 months to 31 Jul 2026.** SPY grew 13.4%
  a year. On the platform's scores the runs grew 17.2% to 25.7% a year. On
  corrected scores and true members: 5.9% to 18.9%. Corrected is lower in all
  8 pairs, by 8.6 points a year on average.
- **Nothing clears the luck bar.** 16 runs were counted. The highest Deflated
  Sharpe Ratio is 0.88 on the platform's scores and 0.18 on corrected ones.
  The bar is 0.95.
  (`bt_score_bots.py` -> `bt_score_bots.json`.)
- **Creator, 10 Jul to 1 Dec 2026:** -10.8% against SPY's -1.9%. One channel
  and five months: not evidence. (`bt_creator.py` -> `bt_creator.json`.)
- **Live against backtest.** Golden cross, Strong Buy and top decile sit
  inside their backtests' 5th-to-95th range. **Top 15 is at the 1% point,
  outside.**

These are four-factor backtests of six-factor bots. They are a proxy.

**Decided 3 Dec (decision 9): Top 15 is left running.** No Stop and no order.
Its live result is 10.0 points behind SPY over 64 sessions. The backtest's
5th-to-95th range over stretches of that length is 6.9 behind to 18.3 ahead.
Live sits at the 1% point, and at the 2% point against the corrected-score
backtest.

Six possible reasons, written down before any is tested:

1. The live bot scores on six factors; the backtest on four.
2. Fifteen names is a concentrated book.
3. Six of the 15 names held on 2 Dec are mid caps, where the score showed
   less.
4. The backtest is still too kind.
5. The live bot and the backtest may not use the same universe (6 of 15 live
   holdings are mid caps). **Checked first, as soon as Phase 5 starts.**
6. A live bug before 29 Nov cannot be ruled out. The decision check covers
   29 Nov to 2 Dec only, because earlier leaderboards were overwritten.

- The investigation is the first job of Phase 5.
- The tournament rules written then must say what "paused" does with the
  positions a bot holds. Today's Stop button stops trading and does not
  sell.

### 6.4 The predictions written beforehand

Held: 2 (golden cross grows less than SPY and falls less), 3 (corrected no
better than platform; none clears 0.95), 5 (creator too short to say).
Not held: 1 (fill cost was not "a few basis points"), 4 (top 15 is outside
its range).

## 7. Snapshot job proposal

Full proposal: [`snapshot_proposal.md`](../workstreams/ws-00/results/snapshot_proposal.md).
Design only. Nothing is built or scheduled.

- **Lost every week today:** 898 leaderboard rows (overwritten) and about
  20,000 headlines (deleted after 10 days; 20,045 in the week of 23 Nov).
- **A year of snapshots is about 185 MB as files,** or about 50 MB without
  headline web addresses.
- **The database is ruled out.** Headlines alone would need about 1.3 GB a
  year there, and it has 137 MB free.
- **Recommended store:** a private Hugging Face dataset (94 of 105), then a
  private GitHub repository (81), then Supabase Storage (65).
- **Proposed:** a sixth job, read-only against the database, twice a week
  (Monday and Thursday, 4:30am NZ), one dated file per thing, never
  overwritten.
- **Each week that passes loses that week's scores.** The next leaderboards
  are written on 6 and 7 Dec NZ time.

(`snapshot_sizes.py` -> `snapshot_sizes.json`.)

**Decided by the owner on 3 Dec 2026: build it, as advised on all five points.**
A private Hugging Face dataset, headlines with their web addresses, the raw
numbers kept, twice a week. It is built outside the research branch, with
tests first, a code review and a deploy checklist, and shown to the owner before
it goes live. His additions:

1. Each snapshot also saves today's index member lists, each name's six
   factor scores, and the score's code version and as-of time.
2. A Hugging Face token that can write to this one dataset only. The database
   is read with the existing least-privilege role.
3. It fails loudly: on an empty file, on row counts well below the last
   run's, and it reads back what it wrote before it reports success.
4. Once a month the dataset is copied to a second place, because the same
   Hugging Face account hosts the site.

**A correction to the proposal, measured 3 Dec.** The proposal guessed the
raw numbers at under 100 KB a week and said so was not measured. Measured
from today's copy: Finnhub's block of current values is 126 numbers a name,
and all 997 names come to 3.8 MB, or 0.69 MB compressed, per snapshot. The
stored record also carries a long history block (200 MB for all names). The
snapshot will keep the current values and leave the history block out.
(Measured again on 3 Dec for the feature audit's row 38: 200 MB is the saved
copy of the whole table. Sized as content, the block is 153.1 MB of 156.5 MB.)

**Until the job is live, copies are taken by hand.** One was taken on 3 Dec
at 4:38pm NZ, read-only: both leaderboards (written 28 and 29 Nov), 49,782
headlines, the raw numbers for 997 names, analyst recommendations and
profiles for 1,052. It is on this PC only and is not in git.
(`snapshot_prod.py --weekly`; manifest in
`research/data/raw/prod_snapshot/2026-12-03/`.)

## 8. The one-time 2016-2021 test: pre-registration

The full entry is `WS00-H2016` in `research/registry/ws-00.yaml`. **Nothing has
been computed for it.**

**Approved by the owner on 3 Dec 2026,** with the 90% gate as written and two
additions. They are marked "added at approval" below, and logged in
`research/archive/CHANGELOG-archive.md`.

**Status of the period: it may have been seen.**
PROGRAM.md says the 2016-2021 holdout "has been looked at twice". The search
found no trace of any evaluation on those dates in the git history, the
experiment log, the stored results or the scripts. The only first-hand record
says the holdout was never touched. But the search cannot prove there was
none. The owner's answer was "not sure: treat as untouched".
([`holdout_2016_2021_search.md`](../workstreams/ws-00/results/holdout_2016_2021_search.md).)

So the test is registered like this:

- **A pass is supporting evidence. It is not a clean holdout** and must not be
  written up as one. Live forward data stays the decisive test.
- **What is tested:** the four-factor composite exactly as the Phase 0
  baseline defines it: true members on each date, corrected market cap, total
  return, monthly grid, 21 trading days. Each index on its own.
- **Dates:** from 31 Dec 2015, or the first later month-end that passes the
  gates, to the last month-end whose holding period ends before that index's
  stored window starts. No overlap with the years already measured.
- **First, a price-source test (added at approval).** Before anything else
  is computed, the 10-name Alpaca source test of Section 3.5 is repeated on
  companies that left either index in 2016-2020. The sample follows the same
  rule as before: in each index, the 3 most recent takeovers and the 3 most
  recent failures or distressed removals in those five years. Every sampled
  name must return its own daily bars to its last trading day. If one does
  not, the work stops and goes back to the owner. No paid source, and no other
  source, is used without his say.
  **Run on 3 Dec 2026, in Phase 0, on the owner's instruction: passed, 8 of 8**
  (Section 3.5). Bar dates only.
  **Extended the same day to the 3 earliest leavers of each index: 5 of 6.**
  ACE did not pass (Section 3.5).
  **The owner's ruling:** 5 of 6 accepted; ACE is a change-log quirk and can never
  enter this test. That sample was replaced by names that were members
  through 2016 and left in 2017-2018: **6 of 6 covered** (Section 3.5).
- **Gates, checked before any return is read:** the membership count within 5
  of 500 and 12 of 400; and at least 90% of true members scored and priced on
  the date. 90% is the platform's own completeness rule. A date that fails is
  listed and left out. If more than 20% of an index's dates fail, the result
  is "not reliable", not a result.
- **A comparability check (added at approval).** A stock counts as scored
  with a factor missing, so early months could test a different mix of
  factors. Two limits, per index, checked before any return is read:
  - valuation coverage under 60% of scored name-dates (2021-26 had 76% in the
    S&P 500 and 80% in the S&P 400 on the platform's scores, 77% and 81% on
    the baseline; `step4_panel_tests.json`, M1); or
  - momentum missing for more than 20% of scored names in more than 20% of
    months.

  If either is hit, the main result is labelled "not comparable to the
  baseline", whatever its sign. The number is still shown, under that label.
- **One number per index:** the composite's mean IC and its t, against
  Student's t at the number of dates.
- **A secondary test (added at approval):** the composite on names with all
  four factors present. It cannot rescue the main test.
- **Predicted:** positive in both, no larger than the 2021-26 baseline
  (+0.027 and +0.023). No prediction that it clears the bar.
- **The reading, fixed now:** positive and beyond the bar is supporting
  evidence. Positive and inside the bar is "consistent, still unproven".
  Negative is evidence against, reported with the same weight. The two periods
  are not pooled to claim significance.
- **Run once,** in Phase 1, after the Phase 1 harness reproduces the Phase 0
  baseline and the owner says go.

**Limits known now, any of which can stop it being run honestly:**

1. In 2016 the engine can give all three fundamental factors to 59% of names,
   and the missing ones are not a random sample (Section 3.4).
2. The S&P 400 change log, read back to 2016, leaves 25 unresolved rows (420
   names instead of 400). It needs more alias work
   (`research/archive/LOG-archive.md`, Step 3; no result file holds this
   count).
3. Alpaca's history starts on 4 Jan 2016 (measured 3 Dec, Section 3.5). So
   there is no price for the planned first date, 31 Dec 2015, and no 12-month
   momentum score before about January 2017. The comparability check's
   momentum limit will decide what that does to the result. The 8 sampled
   2016-2020 leavers all had prices; a company that failed in 2016-2018 was
   not in the sample.
4. Sectors are today's labels.
5. **Before 2021, identity rests on the change log alone.** There are no
   dated SEC ticker lists before January 2021. So for this test, which
   company a ticker meant cannot be checked against a company number. A name
   is asked for only as of days when the log says it was a member, and the
   answers must be one series. A ticker reused inside 2016-2020 by a company
   the log does not name would not be seen.

If a gate fails, the test is reported as not run, with the reason.

## 9. Priced options for paid delisted data

**The decision:** whether to pay for price history that includes delisted
companies. There is no deadline. **Not being decided here:** paid analyst,
earnings or fundamentals data, which later workstreams will price.

**What was found.** Alpaca's free data returned daily history for all 10
delisted names in the source test and for all 254 past index members. No paid
source is needed for 2021-26. The open question is the 2016-2021 test.

Every price below was read from the provider's own page on **3 Dec 2026 (NZ)**.
Nothing was signed up for.

| Provider | Free plan | Cheapest plan with enough history | Price history | Delisted US stocks, as its own pages say |
|---|---|---|---|---|
| Alpaca (in use) | Free | n/a | Since 2016 (its page, via `LIMITS.md`) | Not stated. Tested: 254 of 254 past members of 2021-26 |
| EODHD | 20 calls a day, 1 year | $19.99 a month; annual billing saves two months | 30+ years | Yes. Delisted tickers keep their history to the delisting date. Prices only for names delisted before 2018 |
| Tiingo | 50 requests an hour, 1,000 a day, 500 symbols a month | $30 a month or $300 a year | 30+ years | Not stated on its pricing page, product page or price documentation |
| FMP | 250 calls a day, 5 years | Premium: $69 a month, or $49 a month billed yearly | 30+ years | "Select US companies" only. The connector refused both names tried |
| Massive (PROGRAM.md's "Polygon/Massive") | 5 calls a minute, 2 years | Developer $79 a month (10 years); Advanced $199 a month (20+ years) | By plan | Not stated on the pricing page. Its documentation page did not load |
| Sharadar, through Nasdaq Data Link | None | **Price not read:** the page shows it only to a signed-in account | From January 1998 | Yes: "more than 21,000 active and delisted tickers", with delisting reasons and ticker changes |
| Financial Datasets | None | $20 for 1,000 requests; $200 a month for 100,000 | "3+ years of price history" | Yes, by its page. Untested: no plan, zero balance |

Also on EODHD's page: an add-on for S&P 500, 400 and 600 members "on any date
since 2022", with the dated history of additions and removals, at $29.99 a
month. That would be an independent check on the membership rebuild, which
the S&P 400 lacks.

**Dealbreakers** (an option that hits one is out, whatever its total):

1. Price history must reach back before 2016.
2. The price must be readable without creating an account.
3. Coverage of delisted names must be either tested by us or stated on the
   provider's own page.

| Option | Verdict |
|---|---|
| Financial Datasets | **Out** on 1: its page says 3+ years of price history |
| Sharadar | **Cannot be scored** on 2. On coverage it looks the strongest. The owner would have to look at the price himself |
| Massive | **Out for now** on 3: not stated where read. At $199 a month for enough history it is also the dearest |
| Stay free (Alpaca), EODHD, Tiingo, FMP | Scored below. Tiingo and FMP pass 3 only weakly and are scored low for it |

**Criteria and weights (1 to 5).** My proposal, from what the program says
matters. Change any weight and I will rescore.

| Criterion | Weight |
|---|---|
| Stays inside the free-tier rule | 5 |
| Delisted coverage shown, by test or by the provider's page | 5 |
| History reaches the years the 2016-2021 test needs | 4 |
| Useful extras (membership history, raw and adjusted prices) | 2 |
| Little new setup | 2 |

**Scores (1 to 5), with the reason for each.**

| Criterion | Stay free (Alpaca) | EODHD, $19.99 a month | Tiingo, $30 a month | FMP Premium, $69 a month |
|---|---|---|---|---|
| Free-tier rule | 5: free, keys in use | 2: paid, the cheapest | 2: paid | 1: paid, the dearest of the four |
| Delisted coverage shown | 4: tested for 2021-26, and on 8 leavers of 2016-2020 (added 3 Dec) | 4: stated plainly on its page; not tested by us | 2: not stated where read | 2: "select" companies; refused both names tried |
| History reaches 2016-2021 | 3: starts 4 Jan 2016 (measured 3 Dec), so the first year is thin | 5: 30+ years | 5: 30+ years | 5: 30+ years |
| Extras | 2: reused tickers need care (SN, TLN) | 3: membership add-on, at extra cost | 2 | 3: already connected |
| Little setup | 5: nothing new | 3: new account, new client | 3: new account, new client | 4: connector exists |
| **Weighted total (of 90)** | **71** | **62** | **50** | **49** |

Arithmetic for the first column: 5x5 + 4x5 + 3x4 + 2x2 + 5x2 = 25 + 20 + 12 +
4 + 10 = 71.

**Where the scores come from.**

| Score | Evidence |
|---|---|
| Alpaca covered 10 of 10 and 254 of 254 | `delisted_price_test.json`; `past_members_pull.json` (no name without bars) |
| Alpaca history since 2016 | Alpaca's page, as recorded in `LIMITS.md` on 2 Dec 2026. Measured 3 Dec: the first bar is 4 Jan 2016 for every sampled name listed before then (`delisted_price_test_2016_2020.json`) |
| Every price, and each provider's wording on delisted names | The provider's own page, read 3 Dec 2026. Addresses are in Section 12 |
| FMP refused both names | `delisted_price_test.json` |
| Setup and extras | My judgement, not measured |

**What would flip it.**

- **One test result.** If Alpaca turns out to have no prices for companies
  that left an index in 2016-2020, its coverage score falls from 4 to 2 and
  its total to 61. EODHD (62) is then ahead.
  **Tested 3 Dec: it did not happen.** Alpaca covered 8 of 8 sampled leavers
  (Section 3.5). The score stays at 4, not 5, because the sample is small and
  mostly from 2020.
- **One weight.** If the free-tier rule is weighted 2 instead of 5, the two
  tie at 56. At 1, EODHD leads 54 to 51.
- Nothing puts Tiingo or FMP first without evidence they hold delisted names.

**Recommendation: stay free.** It is what the measured window needed, and it
keeps the platform's rule.

**A first step that can be undone:** in Phase 1, before the 2016-2021 test,
repeat the registered 10-name source test on members that left in 2016-2020,
using Alpaca. It is free and read-only. If it fails, one month of EODHD at
$19.99 is the cheapest fix whose own page states the coverage. Its page says
there is no commitment past one month. That would be the owner's call at the time.

The recommendation is mine. The decision is the owner's.

**Decided by the owner on 3 Dec 2026: stay free.** The first step above was run
the same day and passed. If a later price gap appears, it goes back to the owner
before any paid source is used.

## 10. Corrections to PROGRAM.md

| PROGRAM.md says | What Phase 0 measured | Source |
|---|---|---|
| The multi-factor bar "was raised to t = 2.58" | The stored run used 2.76. 2.58 is the four-factor bar at 60 monthly dates | `gate2a.json`; `factor_tables.json`, `bars` |
| "15 data-source clients" | 14 files in `engine/data_sources/` | The folder |
| The 2016-2021 holdout "has been looked at twice" | Nothing in the repo supports it. The sentence entered the file on 2 Dec 2026. The experiment log says the holdout was never touched | `holdout_2016_2021_search.md` |
| Golden cross is "level with SPY" | True only because its account is the SPY harness's. It has never placed an order of its own | `bot_live_audit.json` |
| "Each trades its own $10k Alpaca paper account" | Four do. Golden cross and the SPY harness open the same account | `bot_audit.md` |
| "All five trail SPY (-3.8%) ... creator at -17.1%" | Figures for an earlier day. On 1 Dec: SPY -3.41% with dividends, creator -14.46%. A figure needs its date | `bot_live_audit.json` |
| "1,674 tests" | pytest collects 1,699 outside `tests/research` on this branch. `main` has 24 more since the page-view counter | `feature_usage_audit.md`; `research/archive/HANDOFF-archive.md` ("Phase 0 hand-over") for the 24 (no result file) |
| Usable filings "from about 2010" | For the existing score, 59% of names have all three fundamental factors in 2016 | `step4_panel_tests.json`, X1 |
| Mid caps "did not replicate" | Reproduced as stored (+0.015, t 0.72). The cause was the universe, not the market | `gate2b_sp400.json`; `step4_panel_tests.json`, M1 |
| "Valuation alone clears its stricter bar (t = 3.12)" | Reproduced as stored. t 1.05 once both errors are fixed | `gate2a.json`; `s1_split_test.json` |

Right as written: t = 2.05 against 2.09, 30,027 points, 499 names, valuation
t = 3.12 (`gate2a.json`); Sharpe error about +-2.0 (`bot_live_audit.json`:
+-1.98 to 1.99); about a third of the IC is sector lean
(`factor_tables.json`).

Two lines in `CLAUDE.md` are also out of date. It says 1,687 tests. And it
says `.env`'s `DATABASE_URL` is local SQLite: on this PC it is a Postgres
address (`research/archive/LOG-archive.md`, Step 0; no result file). That one
matters for
safety, because `scripts/check_fills.py` creates tables on whatever it is
pointed at.

## 11. Decisions waiting on the owner

1. **This report and the cleanup list** (the Phase 0 gate). Phase 1 waits.
   **Parked by the owner on 3 Dec** until the other ten are answered.
   **Accepted by the owner on 3 Dec,** with five items to finish first. All five
   are done (Section 14).
2. **The `WS00-H2016` pre-registration** (Section 8). In particular the 90%
   coverage gate and the rule that no observation overlaps the stored windows.
   **Decided 3 Dec:** approved, with the 90% gate as written and two
   additions (a comparability check; an Alpaca source test on 2016-2020
   leavers that comes first).
3. **Paid delisted data** (Section 9). My recommendation is to stay free.
   **Decided 3 Dec:** stay free. The Alpaca source test on 2016-2020 leavers
   was run the same day: 8 of 8 covered (Section 3.5).
4. **S&P 400 window.** Each index was run on its own stored window (S&P 400
   from 28 Jul 2021, S&P 500 from 1 Sep 2021). Asked twice, not answered.
   **Decided 3 Dec:** confirmed for Phase 0. From Phase 1 on, all new
   measurements use one shared month-end calendar for both indexes. The
   2016-2021 test stays as registered. Two follow-ups on the source test were
   done the same day (Section 3.5): the identity rule with all 254 past
   members re-checked, and the test extended to the earliest leavers.
   **ACE, ruled 3 Dec:** 5 of 6 accepted; ACE is a change-log quirk. The
   sample was replaced (6 of 6 covered), the two splices were measured, the
   padding rule is in code, and the pre-registration has the pre-2021
   identity limit (Sections 3.5 and 8).
5. **Finnhub.** `LIMITS.md` said research does not call it. The lead relaxed
   that once: 254 paced calls for past members' sectors, plus 6 test calls.
   Flagged, no objection yet. Not called again without asking.
   **Decided 3 Dec:** the one pull is accepted, and "ask first" stays the
   rule. A future request must give the call count, a pace no faster than 30
   a minute (half the limit), and a time window away from the live jobs'
   scheduled runs.
   **Checked the same day: no live job ran while the pull ran.**
   - The pull ran from 9:36pm to 9:57pm NZ on 2 Dec (08:36 to 08:57 UTC): 254
     calls in 20.7 minutes, 12.3 a minute. The pull recorded no error of its
     own.
   - The last job before it finished at 7:01pm NZ. The next began at 10:39pm
     NZ, 42 minutes after the pull ended.
   - The logs of all 15 jobs from the evening before to the evening after
     have no Finnhub rate-limit line and no Finnhub error line.
   - Not seen: the website's own logs, and the time of the six test calls. A
     job that swallowed an error would have printed nothing.

   (`finnhub_pull_check.py` -> `finnhub_pull_check.json`.)
6. **The snapshot proposal's five answers:** build it or not; where to keep
   it; headlines with or without web addresses; whether to keep the raw
   numbers the score read; twice a week or daily. The next leaderboards are
   written on 6 and 7 Dec NZ time.
   **Decided 3 Dec:** build it, all five as advised, with four additions
   (end of Section 7). A by-hand copy was taken the same day.
7. **The feature audit's 37 labels.** Nothing is acted on until each is
   approved. The one that touches an honesty feature is the expired
   track-record note.
   **Decided 3 Dec:** approved, with row 38 added as MEASURE-FIRST (the
   raw-numbers table's history block) and three changes (end of Section 5).
   The historical analyst and news-tone inputs stay CUT, but removal waits
   until WS-05 and WS-10 have reported. The track-record note is changed now
   to say plainly that there is no current result, on its own branch, shown
   to the owner before merge. A "demo value" column is added to the audit table.
8. **Golden cross sharing the harness's account.** A bot matter. Nothing was
   changed.
   **Decided 3 Dec:** leave the account as it is; no order. Golden cross's
   live result is not counted until its first own trade; the harness stays
   off and WS-15's SPY benchmark bot gets its own account; the bot page's
   wording goes on the Phase 6 list. The owner added a guard in code (the harness
   cannot be switched on while its keys are shared with an active bot) and a
   dividend check. Alpaca credits stock dividends to the bots but did not
   credit SPY's (end of Section 6.1; lists in Section 15).
9. **Top 15 outside its backtest's range.** Reported, not acted on.
   **Decided 3 Dec:** left running. Six possible reasons are recorded (end
   of Section 6.3). Whether the live bot and the backtest use the same
   universe is checked first, as soon as Phase 5 starts. A live bug before
   29 Nov cannot be ruled out. The investigation is the first job of Phase
   5, and the tournament rules must say what "paused" does with held
   positions.
10. **The bot page's SPY line** starts a day late and leaves out dividends.
    **Decided 3 Dec:** a note under the chart now (branch `spy-line-note`);
    the line itself is fixed in Phase 5.
11. **A public-repo check before any push of this branch.** The feature audit
    gave counts and dates for individual accounts. No tickers or amounts.
    **Decided 3 Dec:** all of it comes out.
    - The friend's line is removed entirely.
    - The owner's usage figures are replaced by aggregates only: 4 accounts,
      1 active user. The evidence file is reduced the same way
      (`research/lab0/publishable.py`).
    - The full branch is kept as a local tag, `research/phase-0-archive`,
      which is never pushed. The branch that is pushed is one cleaned commit.
      Where this report or the log would have cited an earlier research
      commit, it says "see local archive".
    - A pre-push check runs on every branch and blocks a push that adds a
      token, a database address with a password, a personal email, a user
      folder path, or the archive itself (`scripts/pre_push_check.py`).
    - A scan of what all eight branches add found no token, no account id,
      no personal email, no PC user name and no project database host. The 9
      database addresses on this branch are made-up test addresses.


## 12. Where each number comes from

Scripts are in `research/workstreams/ws-00/`; result files in its `results/`.

| Section | Script | Result file |
|---|---|---|
| 3.1 limits | none (pages read, headers measured) | `research/data/LIMITS.md` |
| 3.2 membership | `membership_stage1.py` | `membership_stage1.json` |
| 3.2 date-added check | none: not reproducible from the repo | `membership_date_added_check.json` |
| 3.2 survivorship | `survivorship_stage2.py`, `survivorship_stage34.py` | `survivorship_stage2.json`, `survivorship_stage34.json` |
| 3.2 past members | `past_members_identity.py`, `pull_past_members.py` | `past_members_identity.json`, `past_members_pull.json` |
| 3.3 sectors | `setup_scratch.py`, `step4_rescored_tests.py` | `sector_coverage.json`, `step4_rescored.json` |
| 3.4, 4.4, 4.7 to 4.10 | `step4_panel_tests.py` | `step4_panel_tests.json` |
| 3.5 delisted prices (the first, 10-name test) | none: not reproducible from the repo | `delisted_price_test.json`, `delisted_sample.json` |
| 3.5 the 2016-2020 leavers | `delisted_source_test_2016_2020.py` | `delisted_sample_2016_2020.json`, `delisted_price_test_2016_2020.json` |
| 3.5 the identity re-check | `past_members_series_check.py` | `past_members_series_check.json` |
| 3.5 the earliest leavers | `delisted_source_test_2016_2020.py` | `delisted_sample_2016_2018_earliest.json`, `delisted_price_test_2016_2018_earliest.json` |
| 3.5 the replacement sample | `delisted_source_test_2016_2020.py` | `delisted_sample_2017_2018_members_through_2016.json`, `delisted_price_test_2017_2018_members_through_2016.json` |
| 3.5 the effect of the two splices | `splice_effect.py` | `splice_effect.json` |
| 3.2 column C, corrected | `survivorship_column_c.py` | `survivorship_column_c.json` |
| 11 the Finnhub check | `finnhub_pull_check.py` | `finnhub_pull_check.json` |
| 3.6 production prices | none for the first file: not reproducible from the repo; `gate2b_fresh_rebuild.py` | `prod_price_cache_check.json`, `gate2b_sp500.json` |
| 4.1 gates | `gate1_loop_equality.py`, `gate2a_stored_points.py`, `gate2b_fresh_rebuild.py` | `gate1.json`, `gate2a.json`, `gate2b_sp500.json`, `gate2b_sp400.json` |
| 4.2, 4.5 counts | `s1_split_test.py`, `check_splits_against_alpaca.py` | `s1_split_test.json`, `s1_splits_crosscheck.json` |
| 4.3 | `build_return_panel.py`, `factor_tables.py` | `return_panel.json`, `factor_tables.json` |
| 4.5 repairs, 4.6 | `step4_rescored_tests.py` | `step4_rescored.json` |
| 5 | `feature_usage_code.py`, `feature_usage_evidence.py`, `feature_usage_paper_orders.py`, `raw_numbers_parts.py`, `gh_runs.py` (rebuilds the job summary from the five stored run lists) | the three `feature_usage_*.json` files, `gh_runs_summary.json`, `raw_numbers_parts.json`, `feature_usage_audit.md` |
| 6 | `pull_bot_accounts.py`, `pull_bot_ledger.py`, `bot_live_audit.py`, `bot_decision_check.py`, `bot_path_check.py`, `bt_golden_cross.py`, `bt_score_bots.py`, `bt_creator.py` | `bot_live_audit.json`, `bot_decision_check.json`, `bot_path_check.json`, `bt_golden_cross.json`, `bt_score_bots.json`, `bt_creator.json`, `bot_audit.md` |
| 6.1 the dividend check | `dividend_credit_check.py` | `dividend_credit_check.json` |
| 7 | `snapshot_sizes.py` | `snapshot_sizes.json`, `snapshot_proposal.md` |
| 8 | none (nothing computed) | `holdout_2016_2021_search.md`, `research/registry/ws-00.yaml` |

Provider pages read on 3 Dec 2026 (NZ) for Section 9:

| Provider | Pages |
|---|---|
| Tiingo | tiingo.com/about/pricing; tiingo.com/products/end-of-day-stock-price-data; tiingo.com/documentation/end-of-day |
| EODHD | eodhd.com/pricing; eodhd.com/financial-apis/delisted-stock-companies-data-2 |
| FMP | site.financialmodelingprep.com/pricing-plans; site.financialmodelingprep.com/developer/docs/stable/delisted-companies |
| Massive | massive.com/pricing (massive.com/docs/rest/stocks/tickers/all-tickers did not load) |
| Sharadar | data.nasdaq.com/databases/SEP; sharadar.com |
| Financial Datasets | financialdatasets.ai/pricing |

## 13. Known gaps

Stated here, not fixed quietly.

**From this report (Step 8)**

- Sharadar's price was not read: it needs an account.
- Massive's delisted coverage was not read: its documentation page did not
  load. Tiingo's is not stated on the three pages read.
- Financial Datasets' pricing page shows two different overage rates for the
  Personal plan ($2 and $10 per 1,000 requests). Not resolved.
- Ten result files had no script in the repo. Settled on 3 Dec (gate item 1):
  - **Six now have one.** `gh_runs.py` rebuilds `gh_runs_summary.json` from
    the five stored run lists with no network: 45 figures, none different
    from the stored summary. The five lists themselves are stored inputs;
    how they were fetched is written in the script, and fetching them again
    would return later runs too.
  - **Four are marked not reproducible from the repo:**
    `delisted_price_test.json`, `delisted_sample.json`,
    `prod_price_cache_check.json` and `membership_date_added_check.json`.
    Every place this report quotes them says so. Nothing later depends on
    them alone: the 254-name pull and the two later source tests have
    scripts, and the production price rows were corrected and re-checked by
    `gate2b_fresh_rebuild.py`.
- Numbers that exist only in the log, the changelog or the hand-over of
  Phase 0 (now `research/archive/LOG-archive.md`, `CHANGELOG-archive.md` and
  `HANDOFF-archive.md`), in no result file: the corrected S&P 400 level
  returns (Section 3.2); the 25
  unresolved S&P 400 rows back to 2016 (Section 8); the test counts on `main`
  (Section 10); the `.env` finding (Section 10).
- Rows in and rows out are reported per result file, not repeated for every
  number here.

**From the 2016-2020 source test (3 Dec)**

- The sample is 8 names, not 12, and its takeovers are all from 2020.
- The last trading day is judged from the log's removal date. There is no
  second source for it.
- Phase 0 pulled past members' prices by keeping the longest of three
  answers. The identity rule replaces that from here on. The saved Phase 0
  files and panels were not rebuilt. The effect of the two splices that
  reach a member date was measured (Section 3.5); the report's other numbers
  are as first computed.
- In the survivorship table, column C counted a past member as "still
  trading" when its saved series ran to today. Healthcare Realty, WestRock,
  IHS Markit and SunPower were counted that way, though each had left.
  Corrected on 3 Dec (Section 3.2). The saved panels and
  `survivorship_stage34.json` still hold the first figures.
- The Finnhub check could not see the website's own logs, or the time of the
  six test calls. A job that swallowed an error would have printed nothing.
- The measurement ends the two series on dates read from the change log and
  `extra_changes.csv`. Those are index dates, taken as the day after the last
  trade.
- The identity rule knows a company's listing dates only to the nearest SEC
  copy. The copies are 9 to 109 days apart, so a splice shorter than that
  gap can pass. Healthcare Realty shows it: the rule dates the foreign bars
  from 4 Oct 2022, though the company left on 21 Jul 2022.
- The rule cannot see a splice in a name whose number is still on the newest
  SEC copy. Before 2021 there are no dated SEC copies on disk at all, so the
  2016-2020 names rest on the change log and on answers agreeing.
- What the later bars of Healthcare Realty, WestRock and SunPower are is
  read from names and dates, not from prices.
- The earliest-leavers sample is six names that all left by 1 Feb 2016. It
  was replaced. The replacement holds no failure, and no name that left in
  2018.
- The reading of the change log's reasons was tightened once during this
  work (a long reason that mentions the removed company only later is no
  longer a takeover). Both earlier samples were unchanged by it.

**From Steps 2 to 4**

- The registered membership overlap check was not done (no free dated
  holdings list). The S&P 400's membership rests on the count check alone.
- John Wiley has no return on 9 dates. Signature Bank's price after its
  failure is not believable; it is unscored. Talen has no total return on 36
  rows.
- First Republic, Signature Bank and Cadence Bank have no SEC filings, so
  they are in no IC.
- The repairs in Section 4.5, the sector-threshold test and the filled-sector
  test were run on the monthly grid only.
- The sector-matched repeat of the holdings test was not done.
- Whether sector labels changed over time was not measured.
- The corrected market cap still uses the engine's share count, however old.

**From Step 5**

- No page views existed when the audit was made. "Fixes" is a count of commit
  subjects, not of faults.
- The manual paper account was read through the `.env` keys. A different
  account under the owner's stored keys would not be counted.
- Per-account usage figures are not in this report or its evidence file
  (decision 11). The labels were decided with them; they can be re-read in
  the local archive.
- Still in the audit, flagged to the owner: the manual paper account's order count
  and dates, the number of tickers whose earnings were opened, and the number
  of tickers on the home page's earnings list. They are traces of use, not
  counts of what anyone holds.
- The demo-value grades are judgements, and their rule was written after the
  usage figures were known.
- Row 38: the search for a reader of the history block covered this repo
  only. How much space the table would hand back without the block was not
  measured.
- The track-record note's change is on its own branch and is not merged, so
  the live page still prints "Not validated yet".

**From Step 6**

- The backtests are four-factor proxies of six-factor bots.
- The score bots' decision check covers four days of runs (29 Nov to 2 Dec),
  because earlier leaderboards were overwritten. Strong Buy's path check
  covers 2 sessions.
- The creator bot's replayed window holds no order.
- Score-bot backtests use monthly scores; Strong Buy acts once a month there.
- Full-history score-bot backtests wait for the 2016-2021 test.
- The dividend check counts what was paid. It does not show that every
  dividend owed was paid, or why SPY's was not. The creator bot's $0 was not
  checked against what it held.
- The harness guard is on its own branch and is not merged. Until it is,
  nothing in the code stops both rows being switched on.

**From Step 7**

- Short interest is believed to be fetchable later from FINRA. Not checked.
- Two GitHub facts in the proposal are from memory, not re-read that day.

## 14. What happens next

**Phase 0 is accepted (the owner, 3 Dec 2026).** The gate had five items. Each is
done:

1. **The ten result files without scripts:** six now rebuild from stored
   inputs (`gh_runs.py`); four are marked not reproducible from the repo wherever
   they are quoted (Sections 3.2, 3.5, 3.6, 12 and 13).
2. **The S&P 400 91-day t of 2.12** is stated in Section 4.3 to be one of
   about 40 cells and not a result.
3. **Phase 1 plan items** are in Section 15: market cap from a share count
   dated at the as-of date; the trailing-twelve-month fix on the Phase 4 list
   whatever it does to the IC.
4. **Section 10's corrections are applied** to `research/PROGRAM.md`, and its
   Section 6.3 (time splits) is rewritten from the filing-depth findings.
   `CLAUDE.md`'s two statements about `.env` are corrected on the branch
   that carries the push check to `main`; its test count is left until the
   waiting branches are merged, because each merge changes it.
5. **The pre-push check's installer** is on its own branch for `main`
   (`pre-push-hook`).

Phase 1 starts in a fresh session. It begins with the plan items in Section
15 and the one-time 2016-2021 test (Section 8).

## 15. Lists carried forward from the review

Added 3 Dec as the owner answered the decisions. Nothing on these lists is merged
or live unless it says so.

**Production changes ahead of Phase 6, in merge order.** Each is on its own
branch, cut from `main`, and is shown to the owner before merge. He merges and
deploys. On 3 Dec all seven were merged in this order in a throwaway working
copy: no conflict, and the whole suite passed on the result (1,863 passed, 12
skipped).

| Order | Change | From | Branch | State on 3 Dec |
|---|---|---|---|---|
| 1 | The snapshot job | Decision 6 | `snapshot-job` (`bd91a86`) | Approved for deploy. The owner's deploy steps are in its checklist. Wanted live by Thursday 10 Dec NZ |
| 2 | Tests: no test can reach a real broker; the price-history test no longer needs Alpaca keys | Found in the guard's review | `test-broker-keys` (`bd80282`) | Built. Tests only |
| 3 | The Screener says plainly when a ticker has no current track record | Decision 7 | `track-record-note` (`c7d91e6`) | Built. The owner checks it in a local run |
| 4 | Two switched-on bots can never trade one Alpaca account; the bot page warns when two clash | Decision 8 | `harness-guard` (`4b577fd`) | Built and reviewed: 8 findings, 7 fixed, the race left as it is on the owner's call |
| 5 | The projection's lean is locked off until the monthly validation uses the corrected method | Decision 7 follow-up | `lean-lock` (`3fd5556`) | Built. **Must be merged and deployed to the website before the next monthly validation: 1 Jan 2027, 5:00pm NZ** |
| 6 | A note under the bot page's chart saying what the SPY line leaves out | Decision 10 | `spy-line-note` (`2d7a048`) | Built. The owner: keep "(Both figures are to 1 Dec 2026.)" |
| 7 | The Screener, Validation and Trading Bot pages open to the guest demo, read-only | Decision 7 | `guest-readonly-pages` (`7147906`) | Built. The page cache is kept apart by viewer. Screenshots shown to the owner |

Why this order: the snapshot job has a date; the test change makes every
later merge's test run safe; the next four are small and independent; the
guest pages touch the most files and go last.

**Changed by the owner with the acceptance (3 Dec).** An eighth branch,
`pre-push-hook`, carries the push check to `main`. The lead merges into
`main`, running the whole suite after each merge and stopping if anything
fails, and pushes nothing. The owner does every push to GitHub and to the
website. The validation page's audit line shows to every viewer, and the
remaining usage traces stay.

**Merged into `main` on 3 Dec, not pushed.** The whole suite passed after
each merge.

| Merge | Branch | Suite on `main` afterwards |
|---|---|---|
| 1 | `test-broker-keys` | 1,717 passed, 10 skipped |
| 2 | `harness-guard` | 1,744 passed, 10 skipped |
| 3 | `lean-lock` | 1,749 passed, 10 skipped |
| 4 | `spy-line-note` | 1,751 passed, 10 skipped |
| 5 | `pre-push-hook` | 1,787 passed, 10 skipped |
| 5b | `pre-push-hook` again, for a fix to its installer found once it was on `main` | 1,789 passed, 10 skipped |

**The last three, merged on 3 Dec on the owner's word, not pushed.** He had done
the snapshot job's deploy steps 1 to 6 and checked `track-record-note` in a
local run. The whole suite passed after each merge.

| Merge | Branch | Suite on `main` afterwards |
|---|---|---|
| 6 | `snapshot-job` | 1,867 passed, 12 skipped |
| 7 | `track-record-note` | 1,872 passed, 12 skipped |
| 8 | `guest-readonly-pages` | 1,901 passed, 12 skipped |
| 9 | `docs-after-merges` (the test count in `CLAUDE.md`; the checklist's done steps) | 1,901 passed, 12 skipped |

- The snapshot job's first real run was the owner's, from his PC, at 10:14pm NZ on
  3 Dec: 7 files written, read back and matched, and a second run said
  "already taken". That closes the code review's one open finding (the
  Hugging Face store had never met the real service).
- The second copy in his personal OneDrive holds the run: 7 of 7 data files
  match the hashes in the run's record.
- `CLAUDE.md` now gives the suite's size: 1,913 tests on 3 Dec 2026.
- **Still the owner's:** every push; the two timer entries for the snapshot job;
  one manual run on GitHub; the monthly copy's scheduled task.
- **Done by the owner the same evening:** `main` pushed to GitHub and to the
  website (both at `f371230`); all ten timers in place, two of them the
  snapshot job's; one manual run on GitHub (it said "already taken", so the
  secret's write permission is first proven by the timed run on Monday 7
  Dec); the scheduled task created.
- **`research/phase-0` merged into `main`** on his word, after those pushes:
  2,176 passed, 15 skipped. Phase 1 is cut from `main`.

**Phase 1 plan items** (set by the owner on 3 Dec, with the acceptance).

1. Market cap is computed from a share count dated at the as-of date. Phase 0
   corrected the split error but still used the engine's share count however
   old: 13.3% and 14.7% of name-dates use a count over 400 days old, and 19%
   of names have none (Section 4.5).
2. One shared month-end calendar for both indexes (decision 4).
3. A price series is used only if it passes the identity rule (decision 4).
4. The one-time 2016-2021 test runs as pre-registered (Section 8), before
   any new feature is explored on those years.
5. The time splits in `research/PROGRAM.md` Section 6.3 are confirmed or
   changed before the protocol is frozen.

**Phase 4 list.**

1. The trailing-twelve-month fix goes in **regardless of what it does to the
   IC** (the owner, 3 Dec). The engine's "twelve months" skips the fourth quarter
   on 84.0% of S&P 500 name-dates. Repairing it changes most scores by about
   5 points and does not move the measured IC (Section 4.5). It is a
   correctness fix, not a candidate to be judged by its IC.

**Before Phase 5 starts.**

1. Check the dividends owed to the three stock-holding bots (top 15, Strong
   Buy, top decile) against the dividends paid (decision 8).

**Phase 5 list (WS-15, the bots).**

1. **First job: why Top 15 is outside its backtest's range** (decision 9).
   Six possible reasons are recorded at the end of Section 6.3. Check first
   whether the live bot and the backtest use the same universe.
2. The tournament rules say what "paused" does with the positions a bot
   holds (decision 9).
3. Golden cross's live result is not counted for or against its rule until
   its first order of its own (decision 8).
4. The SPY benchmark bot gets its own new Alpaca paper account. The owner creates
   it; the harness's keys are not reused (decision 8).
5. Every account is measured on total return. A dividend owed and not paid
   is added back in the measurement, not in the account (decision 8). Find
   out why SPY's was not paid.
6. Fix the bot page's SPY line: total return, from the day each bot's money
   arrived (decision 10). It means recomputing stored history. The note
   under the chart comes out in the same change.

**Phase 6 list (cleanup).** The feature audit's suggested order stands
(Section 5), with these added:

1. The bot page says golden cross's position came from the launch-day test,
   not from its own signal. A production wording change; needs its own
   approval.

**The projection's lean, checked 3 Dec at the owner's request.** It is off for
every viewer today. The lean is decided by one stored result, the S&P 500
validation, and by nothing about who is looking. That result is IC +0.05, t
2.05 on 20 independent dates, below the bar of 2.09, so none of the 500 S&P
500 names gets a lean, and no name outside the index ever does. It is not
locked off: a later monthly run above the bar would switch it on for
everyone. (`lean_check.py` -> `lean_check.json`, on the 3 Dec copy of the
stored results.)

**Decided by the owner the same day:** lock the lean off in config until the
monthly validation uses the corrected method. Built on branch `lean-lock`.
The lock is lifted in the same change that moves the monthly validation to
the corrected method, not before.
