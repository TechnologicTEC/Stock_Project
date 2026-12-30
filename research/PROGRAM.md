# Stock_Project: Signal Research & Platform Rebuild Program

> **How to use this file (for Delta):** commit it to the repo as `research/PROGRAM.md`. It is the plan for every Claude Code session in this program; a session reads the parts its step needs, not the whole file. What a session reads at its start is set in `research/RULES.md` ("Added on 13 Dec 2026": `RULES.md`, `HANDOFF.md` and the last entry of `LOG.md`; a workstream adds its own `HANDOFF.md` and `LOG.md`). (Corrected 14 Dec 2026 on Delta's ruling on report 01a, 6.15; until then this line said every session starts by reading this file.) Section 11 has the kickoff prompts to paste into each session. Run Phase 0 and Phase 1 first, in one lead session. Only after their gates pass, open the parallel workstream sessions.

---

## 1. Your role and mission

You are a senior quantitative researcher and senior software engineer working with Delta (the owner), who designs and directs this platform. Delta makes the design decisions. You propose, build, measure, and report honestly.

The mission has three parts, in priority order:

1. **Find out what actually predicts US stock returns in our setting**, using a rigorous, shared, point-in-time research lab. Test many ideas, including new data we don't have yet. Keep the negative results.
2. **Rebuild the screener (0–100 score) and the trading bots on the evidence**, so a high score and a bot's buy are backed by measured out-of-sample performance, and the platform says so plainly when they are not.
3. **Make the platform smaller, cleaner, faster and easier to maintain**: remove features nobody uses, merge duplicates, and give research and production one shared definition of every factor.

The core purpose stays the same: an explainable, honest, point-in-time research platform. Explainability, the "not statistically significant" warnings, and the self-disabling projection are features to protect, not overhead to cut.

### Realistic expectations (read this before you start)

- The current score has a steady IC of about +0.05 on the S&P 500 but sits just under its own significance bar, and it showed no edge on mid caps. That is the honest starting point: a borderline signal that may be partly luck or partly specific to one universe.
- In large-cap US stocks, a single factor with a rank IC of +0.02 to +0.05 that holds up out of sample is a good result. A combined model at +0.05 to +0.08 would be excellent. Anything that looks far better is almost certainly a bug, lookahead, or overfitting. Treat it as one until proven otherwise.
- "The bots make money" is not the bar. The bar is **beating SPY buy-and-hold after costs, on risk-adjusted terms, out of sample**. After three months four of the five current bots trail SPY and the fifth, golden cross, is in effect SPY itself (1 Dec 2026), and the platform itself estimates about four years of live data would be needed to tell them apart. So bot decisions must rest mainly on long point-in-time backtests, with live paper results as a check that the backtest is honest.
- Nothing in this program is personalised investment advice, and nothing goes to real money. Paper trading only, unless Delta decides otherwise outside this program.
- **The platform runs entirely on free tiers.** That is the default constraint. Paid data is a decision for Delta, presented with prices and the expected research gain, never assumed.

---

## 2. What exists today

- Live at `delta247-investment-project.hf.space`, multi-user, deployed on Hugging Face Spaces, entirely on free tiers. Streamlit front end, FastAPI-ready modules, Postgres on Supabase.
- About 17,100 lines of engine code across 63 modules, 14 data-source clients, and 1,723 tests on `main` with external calls mocked (counted for Phase 0's report on 3 Dec 2026; `CLAUDE.md` gives 2,191 for the same day, counted after the research merge at 11:11pm NZ. The number moves with every merge: `python -m pytest --collect-only -q` gives today's).
- **Screener:** explainable six-factor score (valuation, growth, profitability, momentum, sentiment, analyst) mapped to Strong Buy … Strong Sell, with per-factor reasons and sector-adjusted thresholds.
- **Weekly live-scored leaderboard of about 900 stocks** (S&P 500 plus S&P 400 mid caps), with its own measured track record. Stocks with stale prices (over 14 days old, e.g. after a merger) are named and held out, not scored on old data.
- **Point-in-time history:** every historical score is rebuilt from raw SEC XBRL filings by filing date, not later revised figures.
- **Monthly automatic validation:** 499-name S&P 500 universe, 30,027 point-in-time reconstructions over five years. IC steady at about +0.05, positive on about 70% of dates, but t = 2.05 against a bar of 2.09, so the app labels it "not statistically significant". About two-thirds stock selection, one-third sector tilt.
- **Mid caps did not replicate:** the same test on the S&P 400 gave IC +0.015 (t = 0.72). Reported as a failure. Phase 0 reproduced that figure as stored and found its cause was the universe (today's index list, which leaves out the companies that left), not the market.
- **Valuation alone** clears its stricter bar (t = 3.12), but over the same years as before, so it is a re-measurement, not a replication. Weights were not changed. Phase 0 reproduced 3.12 as stored; with the survivorship and market-cap errors fixed it is t = 1.05.
- **Two pre-registered improvements** (July 2026) were tested on the 2021–2026 development years. Both failed there, one significantly (t = -2.30), so neither went on to the 2016–2021 holdout (`docs/scoring-experiment-plan.md`, "Verdict: STOP. Holdout never touched."). Results kept. (Corrected 14 Dec 2026 on Delta's ruling on report 01a, 6.15; until then this line said they were tested against the holdout, which Section 4's paragraph on the 2016–2021 years contradicted.)
- **Statistical traps already caught:** overlapping 91-day returns sampled monthly (206 observations, about 56 independent); six factors tested at once means about a 26% false-positive chance, so the multi-factor bar was raised (the stored run used t = 2.76; 2.58 is the four-factor bar at 60 monthly dates); a straight IC comparison had no power, so a paired per-date design was used; measuring on Delta's own holdings flipped three of four factor signs versus a neutral universe; five years holds only about 20 independent dates, so significance uses Student's t with 19 degrees of freedom (bar 2.09), which downgraded a previously "significant" run.
- **Self-warning:** the app warns when evidence doesn't support its recommendation, including when the score has worked against the user for a ticker. The projection's lean switches itself off until a validation run clears the bar.
- **Five autonomous paper-trading bots**, live since 1 Sep 2026: golden cross, top 15 by score, Strong Buy threshold, creator conviction, top decile. Four trade their own $10k Alpaca paper account and golden cross runs on the account the retired SPY harness opened; each runs twice a day, and logs every decision including refused trades and why. Owner-only stop per strategy and a global off switch. Compared against SPY.
- **Bot results after three months (1 Dec 2026):** SPY stood at -3.41% with dividends. Four bots trail it, down to creator conviction at -14.46%. Golden cross is level with SPY only because its account is the SPY harness's: it has never placed an order of its own. Each Sharpe ratio is shown with its error bar (±2.0). A figure here needs its date; earlier drafts quoted another day's.
- **Execution checks:** every fill is recorded from the broker and graded against the next day's open. These checks caught the paper simulator filling at a price that never traded.
- **Scheduling:** jobs are triggered by Supabase `pg_cron` on the minute, with GitHub Actions schedules kept as a backup that stands down (GitHub ran 2–10 hours late). Five scheduled jobs: nightly price refresh, weekly leaderboards, the trading bots, a creator scan every 6 hours, and monthly validation.
- **Security:** Postgres row-level security, ORM-level user scoping, least-privilege runtime role, encrypted per-user API key vault, owner/friend/guest roles (guests get a read-only demo), Google sign-in.
- **Assistant:** deterministic intent router over 17 tools; Gemini is an optional layer, so every core feature works without the model.
- **Other features:** FinBERT headline sentiment; key-figure extraction from SEC 8-K press releases; Creator Signals pipeline (YouTube uploads → transcript → LLM ticker extraction, with sponsored segments kept but never counted as the creator's view, and keyword fallback if the LLM is down → screener → repeat-mention leaderboard → email digest).
- **Known data gaps (free tiers):** Finnhub free has no past earnings actuals; FRED exchange rates lag about 11 days (NZD totals about 1% off); ETFs and non-US filers have no SEC XBRL.
- **Past debugging lessons to respect:** a swallowed exception disguised a bad API key as a network block; a company-name mismatch left sentiment blank with no error; a leaked `.env` broke 33 tests while "did it crash?" checks passed; cloud IPs were blocked by YouTube; RLS with no policy failed silently; the broker's history call silently returned one month when no end date was given; one failed company-profile lookup blanked a stock's sector and mis-scored 9% of the leaderboard. **Rule: every pipeline step must fail loudly or report coverage. "No error" is not "worked".**

---

## 3. Non-negotiable research principles

1. **Point-in-time or it doesn't count.** Every feature value must be computable from information public at its `as_of` timestamp. Use SEC filing *acceptance* time, then trade no earlier than the next session's open. Prices use the close of the day before the signal date. No restated figures, no today's index membership, no today's sector labels applied to the past unless proven stable.
2. **Pre-register before you look.** Every hypothesis gets an ID, a written prediction (sign, rough size, horizon), and a test plan in the registry *before* you compute its result. Results that weren't pre-registered are labelled `exploratory` and can't be promoted without a fresh test.
3. **Count every test.** Each signal variant, horizon, parameter and universe other than the two indexes that you try is a test; one registry entry covers both indexes (Delta, 22 Dec 2026). Log it, including the ones you abandon. Multiple-testing corrections (Section 6) use the full count.
4. **Keep negative results.** A clean "this doesn't work" is a deliverable. Never delete or quietly drop a failed test.
5. **The lockbox is touched once.** See Section 6.3. Nobody looks at lockbox-period performance of any *new* feature until Phase 3, and then only for the shortlisted, frozen candidates.
6. **One definition of each factor.** Research and production import the same feature function. No re-implementing a factor for the app.
7. **Fail loudly, report coverage.** Every data pull and feature build logs rows in, rows out, % missing by date and by sector. A feature with silent gaps gets fixed or dropped. Sector coverage gets its own check, given the past sector-blanking bug.
8. **Use the platform's existing statistics standard.** Significance uses the effective number of independent observations and Student's t at those degrees of freedom, as the monthly validation already does. Don't quietly fall back to 1.96.
9. **Explainability survives.** Whatever model wins must still produce per-factor reasons a user can read. A black box that beats an explainable model by a hair loses.
10. **No invented data, citations or numbers.** If a source can't be reached, say so. Verify every paper you cite exists and says what you claim.
11. **Production stays safe.** Research happens in `research/` and in branches. Nothing touches the live app, the database schema, the bots, or the scheduled jobs until Phase 4/5, through normal TDD and review.

---

## 4. Problems in the current evidence (senior review, check these first)

These are the first things Phase 0 must confirm or rule out. Several of them could change every later number.

- **Survivorship bias.** Check how the 499-name universe is built. If it is *today's* S&P 500 applied to past dates, the backtest only contains companies that survived and grew into the index. That inflates most factors and especially distorts quality, distress and debt research. Fix: historical index membership by date, plus delisted names and their final returns. The same applies to the S&P 400 test.
- **The current score is borderline, not proven.** t = 2.05 against a bar of 2.09 with about 20 independent dates. It might be a real small edge or luck. This is the honest reason to rethink the model rather than tune it.
- **It didn't replicate on mid caps.** +0.015 (t = 0.72) on the S&P 400. Possible explanations, each testable: the S&P 500 result is partly luck; some factors work only in large caps (or only in mid caps) and cancel out in the composite; data quality is worse for mid caps (coverage, sectors, analyst data). WS-00 must diagnose this factor by factor.
- **Valuation's t = 3.12 is a re-measurement.** It needs a genuinely new test: earlier years not yet used, the mid-cap universe, or live forward data.
- **The 2016–2021 years were used once, for the existing score.** An earlier draft of this file said they had been looked at twice; nothing in the repo supports that, and the experiment log says the holdout was never touched before it. They were kept for one pre-registered test of the existing score, WS00-H2016, which ran on 10 Dec 2026: both indexes read "not shown in 2016-2021" (`research/registry/ws-00.yaml`). It is never run again or varied, and the lock on those years is lifted. The recent five years are re-measured monthly. So for the *existing* factors the clean test left is live forward data. For *new* features, all periods are fresh, so a proper lockbox can still be set (Section 6.3). (Reworded 14 Dec 2026 on Delta's ruling on report 01a, 6.13; until then this line said the years had not been looked at.)
- **Low statistical power everywhere.** About 20 independent dates in five years at the 3-month horizon. Ways to buy power honestly: the 1-month horizon (non-overlapping when sampled monthly), longer history back to the start of usable XBRL data, a second universe (S&P 400) as replication rather than as a pooled boost, and prior published evidence.
- **Live bot results cannot decide anything soon.** With Sharpe error bars of ±2.0 after three months, a -14.46% bot and a level-with-SPY bot are not yet statistically different. Strategy choices must come from long backtests; live results check the backtest is honest.
- **Sector tilt is about one-third of the IC.** That may be real sector rotation or a few lucky sector bets. Every factor must be reported raw and sector-neutral.
- **Published factors decay.** Returns of published anomalies shrink out of sample and further after publication (McLean & Pontiff, 2016). Use post-publication periods where possible.

---

## 5. Program structure (phases and gates)

| Phase | What | Who | Gate to pass before moving on |
|---|---|---|---|
| 0 | Audit, baseline autopsy, cleanup plan | Lead session | Delta approves the audit report and cleanup list |
| 1 | Build the Factor Lab (shared data panel, evaluation harness, registry) | Lead session | Harness reproduces the monthly validation's IC and t within noise, then reports the survivorship-corrected numbers |
| 2 | Parallel research workstreams (Section 7) | One session per workstream | Each workstream submits a findings report in the template, reviewed by the red team |
| 3 | Synthesis, combination, single lockbox test | Lead session plus red team | Delta approves the final factor set and model |
| 4 | Integrate the new screener into the platform | Lead session (TDD) | All tests green, shadow-run comparison old vs new for at least 4 weekly cycles |
| 5 | Rebuild the bot strategies on validated signals | Bots session | Strategy rules and tournament criteria pre-registered; backtested; then deployed to the existing paper accounts |
| 6 | Platform cleanup and performance | Platform session (can run alongside Phase 2) | Every removal approved by Delta; tests green; measured speedups |

**Where the phases stand (added 30 Dec 2026).** Phases 0 and 1 passed their gates. Phase 2 ran three workstreams, WS-06, WS-02 and WS-18, and is closed with the search (ruling F3). Phase 3 ended with the closing report, `research/reports/03-closing.md`: nothing was promoted, so it has no factor set and no model to approve (ruling L9). Phases 4, 5 and 6 have not started, and there is no new score for Phase 4 to put in.

### Phase 0: Audit and baseline autopsy

Deliver `research/reports/00-audit.md` containing:

1. **Data audit.** For each of the 14 clients: what it provides, history depth, point-in-time or not, rate limits, failure modes, and coverage %. Confirm or rule out survivorship in both universes. Confirm how sectors are assigned historically and how many historical scores were affected by blank sectors. Establish exactly how far back usable point-in-time XBRL history goes.
2. **Baseline autopsy of the six-factor score** (WS-00, Section 7).
3. **Feature usage audit.** Using database records, logs, job history and code references, produce a table: feature, evidence of use (counts, last used), maintenance cost (lines, tests, external dependencies, failure history), value to the core purpose, and a recommendation: KEEP / MERGE / SIMPLIFY / CUT / MEASURE-FIRST. Do **not** delete anything in Phase 0. Delta decides.
4. **Bot audit.** For each of the five bots, using its decision log, Alpaca fills and execution grades: strategy logic, every trade and refused trade, realised return vs SPY over the same dates, volatility, max drawdown, turnover, cost drag, and whether any decision used information not available at the time. Then **backtest each strategy as-is over the full point-in-time history** to get the long record three months can't give, and say whether its live results so far sit inside the backtest's expected range.
5. **Start collecting what can't be backfilled.** On free tiers, some data can't be rebuilt later: analyst targets and recommendation snapshots, news headlines, short interest snapshots, our own daily scores and factor values. Propose (and on Delta's approval, add) a daily `pg_cron`-triggered snapshot job that appends these to an immutable, timestamped store, using the same on-the-minute scheduling as the existing jobs. Every week it runs is future point-in-time research data.

### Phase 1: Build the Factor Lab

Build under `research/lab/`. It is the one shared tool every workstream uses.

- **Storage:** Parquet files read with pandas and pyarrow (Delta, 4 Dec 2026; both were already installed and Phase 0's panels are Parquet). DuckDB or Polars only if something proves slow. Keep research data out of the production Postgres and within free-tier limits.
- **Universe table:** `(date, cik, ticker, universe [SP500 | SP400], in_universe, sector, industry, market_cap, adv_dollar, price_stale)` with historical membership and delisted names. Key on SEC CIK, not ticker, because tickers get reused. Apply the same 14-day stale-price hold-out rule the leaderboard uses. **One sector source for every name in the lab: SEC industry codes, mapped once** (Delta, 4 Dec 2026). The Finnhub buckets are kept only to reproduce platform numbers, and the lab reports how often the two disagree.
- **Prices and returns:** daily adjusted prices, including delisted names and their final return. Forward excess returns at 21, 63, 126 and 252 trading days, relative to (a) the equal-weighted universe and (b) the stock's sector.
- **Fundamentals:** reuse the existing SEC XBRL point-in-time pipeline, keyed by acceptance timestamp.
- **Feature interface:** each feature is a pure function `compute(panel, as_of) -> Series[cik -> value]` with metadata: `id`, `workstream`, `inputs`, `lag_rule`, `expected_sign`, `literature_ref`. These live in a shared package that production will import in Phase 4.
- **Evaluation harness:** `evaluate(feature_id, config) -> report` that produces every metric in Section 6.2 as a standard Markdown and JSON report. Reports are tables; no charts (Delta, 14 Dec 2026). It refuses to evaluate new features on lockbox dates, under every purpose: Phase 3's one lockbox run needs a code change first, and Delta's approval (registry `ws-00.yaml`, `phase_3_list`). It reuses (or replaces, with Delta's approval) the monthly validation's statistics so both agree.
- **Registry:** `research/registry/<workstream>.yaml` (one file per workstream to avoid merge conflicts; the lead compiles them). Each entry: `id`, `hypothesis`, `definition`, `predicted_sign`, `horizon`, `universe`, `prior_evidence`, `status` (pre-registered / tested / exploratory / promoted / rejected / watchlist), `n_variants_tried`, `result_summary`, `report_path`.
- **Gate checks:** reproduce the monthly validation's numbers (IC about +0.05, t about 2.05 on S&P 500; +0.015, t about 0.72 on S&P 400) within noise, then show both on the survivorship-corrected universes. Write tests for the harness itself, including a planted-lookahead test (a feature built from future returns must trip an alarm) and a calibration test (of 400 random features, about 5% should clear the bar). The tolerances, the alarm's threshold and the calibration's accepted range were fixed on 4 Dec 2026, before any of it ran: `research/registry/phase-1.yaml`.

**Price data with delisted stocks is the hardest free-tier gap.** yfinance generally lacks delisted tickers. Alpha Vantage `LISTING_STATUS` (state=delisted) already gives the list of delisted symbols with delisting dates in one call; what's missing is their price history. First test the connected sources (Financial Datasets `get_stock_prices`, FMP, Alpha Vantage) on a sample of delisted former S&P 500 and S&P 400 members, then look for other free routes (public historical-constituent lists, SEC filings for merger terms and final prices). If none is good enough, list paid options (for example Tiingo, EODHD, Nasdaq Data Link / Sharadar, Polygon/Massive, Financial Modeling Prep) with cost, history and delisting coverage, and let Delta decide. If we stay without delisted prices, measure and state the likely bias.

---

## 6. Evaluation protocol (frozen once Phase 1 ends)

Changes to this section after Phase 1 need Delta's written approval and a note in `research/CHANGELOG.md`.

**Amended on 12 Dec 2026 with what Phase 1 decided, on Delta's written approval of that day** (`research/CHANGELOG.md`, 12 Dec 2026). Each line added names the ruling it comes from. **The section is frozen: Gate 1 passed on 22 Dec 2026** (Delta: "Section 6 is frozen."; registry `phase-1.yaml`, `gate_1`), after the audit had checked it.

**Amended again with Delta's rulings of 14 Dec 2026 on the audit of Phase 1 (report 01a), on his written approval** (`research/CHANGELOG.md`, 14 Dec 2026, session C3; his written approval of 14 Dec 2026). Each line added names the ruling it comes from.

**Amended again with Delta's rulings of 20 and 22 Dec 2026 on the delta check (report 01c), on his written approval** (`research/CHANGELOG.md`, 22 Dec 2026, "THE WORDS").

**Amended again with Delta's ruling of 23 Dec 2026 on what Tier A means (6.4), on his written approval** (`research/CHANGELOG.md`, 23 Dec 2026, "WS-06's 18 PLACES").

### 6.1 Setup

- **Rebalance:** monthly, on the first trading day, using information available at the prior close.
- **Universes:** (U1) point-in-time S&P 500 members; (U2) point-in-time S&P 400 members. Report each separately. U2 is a **replication universe**: a factor that works in both is far more credible than one that works in one. A factor that works in only one must have a stated reason (for example analyst coverage is thinner in mid caps), pre-registered, not invented afterwards.
- **Horizons:** 1, 3, 6, 12 months. The 1-month horizon is primary because monthly sampling makes its observations non-overlapping. In the lab a hold is counted in trading days: 21, 63, 126 and 252. A hold of 21 trading days is the 1-month horizon, and it is the only one judged on every month. At 63 and 126 trading days a figure is judged only on dates whose holds do not overlap: the window's first month and every third or sixth month after it, the offset fixed before any result. The other offsets are shown beside it with no verdict. At 252 trading days there are figures only: the mean IC at each offset, no t and no verdict. (Delta, 8 Dec 2026; registry `phase-1.yaml`, `remedy_for_holds_longer_than_the_step`.)
- **Transforms:** cross-sectional rank or winsorised z-score per date. Report raw, sector-neutral, and size-neutral versions.

### 6.2 Metrics every report must include

1. Mean rank IC, its t-statistic on the effective number of independent dates, that number of dates, and the share of positive dates. A figure that gets a verdict must clear BOTH bars: the exact Student's t critical value at its effective dates less one, and the noise bar, the |t| that 5% of 4,000 sticky noise features are beyond on the same names, months and returns. A sticky noise feature is one random number for each name, held for the whole period, which is closer to how a real factor behaves than fresh noise each month. The report gives both bars, the t, and the share of the noise beyond it. A figure with no noise bar has no verdict. (Delta, 8 Dec 2026; gate P1-G8.) Why both: gate P1-G7 did not pass. On the real returns of the 31 validation months in the S&P 500, 7.25% of 4,000 sticky noise features clear the Student's bar alone at 21 trading days, where 5% is honest. The platform's t and the Newey-West t at a hold longer than 21 trading days are not calibrated, and neither is asked for: the harness keeps both in the result file with no verdict and leaves them out of the written report. Beside the headline every report gives a price-only figure: the rank IC at 21 trading days on the same months, names and values, with each return read from the split-adjusted closes. A figure, with no bar and no verdict. The names its door refused are listed beside it and stop nothing. (Delta, 14 Dec 2026, 1.2: "Every report gives a price-only headline beside the total-return one: a figure, no verdict. One line in Section 6.2."; his word on session C1's reading: "the price-only figure from the split-adjusted closes, no bar, the names its door refused listed and stopping nothing: stands".)
2. IC information ratio (mean IC / std IC), annualised.
3. Quintile forward excess returns, with a monotonicity check and top-minus-bottom spread.
4. **Long-only top-quintile excess return over the equal-weighted universe and over SPY**, because the bots are long-only.
5. IC decay across horizons (how fast the signal fades; this sets rebalance frequency).
6. Turnover of the top quintile and estimated cost drag (10 basis points a side for the S&P 500; 20 for the S&P 400, with the figure at 10 shown beside it; an index with no registered cost is refused, not costed at a default: Delta, 7 Dec 2026, registry `phase-1.yaml`, `decisions_added_7_dec_2026`, `costs`; refine using the bots' graded fills).
7. **Incremental value:** IC after regressing out existing and already-promoted features (or Fama-MacBeth with controls). A factor that only repeats momentum or valuation adds nothing.
8. **Stability:** results by sub-period (each 3-year block), by sector, by universe, and in up vs down markets.
9. Coverage % by date and sector, and the effect of missing-data handling. A feature whose data starts late still runs on every month; months with too few names drop out and its coverage says so. Every report also lists the names the price door refused, with the reasons. (Delta, 14 Dec 2026, 6.2 and 4.6.)
10. Exposure to standard factors (market, size, value, profitability, investment, momentum from the Kenneth French Data Library), so we know whether the "alpha" is just a known factor.

### 6.3 Time splits

Rewritten on 3 Dec 2026 from what Phase 0 measured. The first version assumed usable point-in-time filings from about 2010. That was too early.

**What the history really is** (Phase 0 audit, Sections 3.4, 3.5 and 8):

- **Filings.** The share of names for which the engine can compute all three fundamental factors on 1 January: 37% in 2012, 59% in 2016, 71% in 2021, 79% in 2026. Valuation is the short one every year: the share-count tag is missing for 19% of names.
- **Prices.** The free price history starts on 4 January 2016. Twelve-month momentum therefore starts in January 2017.
- **Who was in the index.** Membership is rebuilt from the change log. Before 2021 there are no dated company lists to check a price series against, so identity rests on the change log alone.
- **So usable history runs from January 2016, not 2010,** and its first year has no momentum.

**The splits, by the rule this section always carried** ("if Phase 0 finds history is shorter, shift the boundaries proportionally and record the change"). The first plan gave discovery 108 months of 203 (53%), validation 48 (24%) and the lockbox 47 (23%). Applied to the 131 months from January 2016 to November 2026:

- **Discovery:** January 2016 to October 2021 (70 months, `2016-01` to `2021-10`). Free to explore for new features.
- **Validation:** November 2021 to May 2024 (31 months, `2021-11` to `2024-05`). Used to confirm discovery results, never to search.
- **Lockbox (new features only):** June 2024 on (`2024-06` on): 30 complete months on 3 Dec 2026. **No one computes any new feature's result on these dates until Phase 3.** The harness enforces this. The lockbox grows with each finished month until the Phase 3 freeze (Section 10, step 4); months after the freeze are live-forward data. The existing monthly validation keeps running on the existing score as before, but must not be extended to report new candidate features.
  - Under "new_feature" any freeze is refused, at the returns door and in the harness, until Phase 3 records one in one place, read as the 2016-2021 lock reads its result. That place is `research/registry/phase-3.yaml`, entry `P3-FREEZE`, field `freeze`; nothing is written there before Phase 3, and no file under `research/workstreams/` names it. (Delta, 14 Dec 2026, 4.1 and 6.7; his word on session B1's first reading: "The freeze's one place, research/registry/phase-3.yaml, entry P3-FREEZE, field freeze: stands. Add to session C's scans: a scan fails if any file under research/workstreams/ names phase-3.yaml or P3-FREEZE.") Recorded for Phase 3: the lockbox run needs a code change first (6.10).
- **Live forward:** the snapshot store, the weekly leaderboard and the bots are the only truly unseen data for the existing score. Use them as they accumulate.

**The dates as the lab uses them** (added 12 Dec 2026). A month is named by the month its return is entered in, at the close of that month's first trading day. `research/lab/calendar.py` puts the months `2016-01` to `2021-10` in discovery, `2021-11` to `2024-05` in validation and `2024-06` on in the lockbox, and `research/lab/run_settings.py` takes a run's months from there. With nothing asked it hands a run discovery and validation: 101 months, which is everything a new feature may be measured on. It hands over the lockbox only when asked by name, and the harness and the returns function still refuse a new feature there. On the lab's tables of 12 Dec 2026 each index has 132 months: 70 of discovery, 31 of validation and 31 of the lockbox (`research/workstreams/phase-1/results/run_settings_check.json`). The 31st lockbox month is December 2026, entered on 1 December: its hold is not finished, and the harness drops such a month.

**Confirmed by Delta on 4 Dec 2026, as written.** Two rules were decided with them:

- **The lockbox's end.** It grows with each finished month until the Phase 3 freeze. It does not stop at November 2026.
- **Boundaries.** A month counts in a split only if its whole holding period ends before the next split starts. A return that starts in one split and finishes in the next is dropped, not moved. How it is read in code (`research/lab/calendar.py`): the holding period's last close is no later than the next split's first entry close, so no part of the return is earned inside a return the next split measures. What it costs, counted on the real calendar on 4 Dec 2026 (`research/workstreams/phase-1/results/split_months.json`): nothing at 21 trading days (October 2021 and May 2024 both end on or before the next split's first entry close), 2 months at each boundary at 63 days, 5 and 6 at 126 days, 12 and 11 at 252 days. Months that count: discovery 70 / 68 / 65 / 58, validation 31 / 29 / 25 / 20, lockbox 30 / 28 / 25 / 19 (at 21 / 63 / 126 / 252 trading days). For a new feature the rule also sits at the returns door: a return whose hold crosses into the next split is refused, with the reason. (Delta, 14 Dec 2026, 6.3: "The boundary rule sits at the returns door for "new_feature": a return whose hold crosses into the next split is refused, with the reason.")

**Two things come first on the discovery years:**

- **The pre-September-2021 lock, now lifted (Delta, 4 and 10 Dec 2026).** Discovery (2016–2021) is also the period of the one-time test of the *existing* score (WS00-H2016). So no return dated before 1 September 2021 was computed or read until that test had its result. The lock lifted on 10 Dec 2026, when the result of WS00-H2016 was recorded (`research/registry/ws-00.yaml`): both indexes "not shown in 2016-2021". Returns and scores dated before 1 September 2021 may be computed and read. WS00-H2016 ran once. It is not run again and not varied, and its result stands with the data it ran on.
- From Phase 1 on, both indexes use one shared month-end calendar. The two stored windows (S&P 500 from 1 September 2021, S&P 400 from 28 July 2021) are used only to reproduce old results.

The lockbox is short, so its power is low. A candidate doesn't need to be significant in the lockbox alone. It must not reverse sign, and its lockbox IC must sit inside a range stated in advance from its validation IC.

### 6.4 Promotion thresholds

Two tiers, because prior evidence matters. All t-statistics are judged against Student's t at the effective degrees of freedom, as in principle 8.

- **Tier A, literature-backed** (published and replicated, for example in the Open Source Asset Pricing dataset): promote if it has the predicted sign in discovery and validation, clears the 5% two-sided critical value at its effective degrees of freedom on the 1-month horizon over discovery+validation, has positive incremental IC, does not reverse in U2, and survives Benjamini-Hochberg FDR at 10% across all tests in the program. Tier A means the idea is a clear or likely predictor in Chen and Zimmermann's Open Source Asset Pricing (Delta, 23 Dec 2026).
- **Tier B, novel** (our own idea, alternative data, LLM-derived): the same, but at the 0.5% two-sided critical value (in the spirit of Harvey, Liu & Zhu, 2016, who argue for about t ≥ 3.0 for new factors), and it must work in both U1 and U2 or have a pre-registered reason why not.
- Everything else is **rejected** or **watchlist** (promising, not proven; keep collecting live data).
- For any backtested strategy Sharpe ratio, also report the Deflated Sharpe Ratio (Bailey & López de Prado, 2014) using the number of strategies tried, and the Sharpe standard error the bots page already shows.

**How the harness reads these rules** (Delta, 8, 11 and 12 Dec 2026; registry `phase-1.yaml`):

- **The headline is judged in the S&P 500 (U1).** "Clears the 5% two-sided critical value ... on the 1-month horizon over discovery+validation" is the headline rank IC at 21 trading days, on every discovery and validation month of the run, in the S&P 500.
- **Where a tier asks for a bar, both bars** (6.2, item 1): the Student's bar and the noise bar, at 5% for Tier A.
- **Tier B's bar** is both bars at 0.5%: the exact two-sided 0.5% Student's t, and the |t| that 0.5% of 20,000 sticky noise features are beyond (gate P1-G10).
- **What an entry registers before its run:** its predicted sign, its tier and its noise seed, a number no other entry has used. The harness takes all three from the registry entry, not from the session, and the S&P 500's report gives the verdict at the registered tier. The entry also gives the rough size and the horizon predicted, the test plan and, for a Tier B entry not expected to work in both indexes, the reason: the registry's check does not require these, and the red team reads them. A variant (another window, transform or lag, or another universe than the two indexes) is an entry of its own; one entry covers both indexes. The verdict is the harness's: a session records it as the report gives it. (Delta, 12 Dec 2026; the added fields and the two indexes, 22 Dec 2026, 4.10 and 4.7.)
- **What the harness refuses, so that no new feature skips the registry** (Delta, 12 Dec 2026; added on his written approval of that evening). A run under the purpose "new_feature", which is anything a workstream tests, is made from the feature's registry entry or not at all. The other purposes accept only the existing score's own features (`research/lab/features/existing.py`); any other feature under another purpose is refused. The entry's own registry file must be clean: known to git, with no uncommitted change. A noise seed is refused if another entry's seed field, or a gate's recorded seed, holds the same number; numbers in words, comments, hashes and results do not block a seed. A workstream's seed is in its own range: `ws_XX.yaml` gives XX,000,001 to XX,999,999, and an entry in a registry file whose name gives no range is refused; the lead's files keep their seeds as registered. (Delta, 14 Dec 2026: "The seed rule, changed: a noise seed is refused if another entry's seed field, or a gate's recorded seed, holds the same number. Numbers in words, comments, hashes and results no longer block a seed."; 6.15: "The harness refuses a seed outside the workstream's range (the file's name gives it)"; his word on session B1's third reading: "A registry file named ws_XX.yaml, phase-N.yaml or ws-00.yaml, and no other: stands.") The lead's files are a fixed list, `phase-1.yaml` to `phase-4.yaml` and `ws-00.yaml` (Delta, 20 Dec 2026, 2g). `ws-00-archive.yaml`, in the same folder, holds the settled records of WS00-H2016 and no entry. No noise seed, Tier B switch or size of noise is passed by hand: the seed is the entry's, Tier B's bar is made in every run, and the noise is the lab's own size (4,000 features for the 5% bar, 20,000 for Tier B's). A harness check is a field of the entry (`harness_check: true`), and only an entry in `phase-1.yaml` to `phase-4.yaml` may carry it.
- **A new feature's run** (Delta, 14 Dec 2026; added on his written approval). Under "new_feature":
  - its Config is exactly what `research.lab.run_settings` makes: the protocol's months, the four holds, a step of 21, the default minimum of names, and the working copy's own registry folder, control result, SPY closes, factor table, sectors, market caps and loader. Anything else is refused, not stamped (6.2, 4.3, 4.2, 1.3, 6.7);
  - it runs from a clean working copy, and its report and the report's Markdown name the commit; a run's stamp is not passed by hand (4.4);
  - one report per entry and index: the harness writes the report itself, `<ENTRY-ID>_<index>`, into `research/workstreams/ws_XX/results/`, after a record of the run written before any return is read. A run counts from its record, so one that stops partway counts, and a second run is refused. A run again is made only on the lead's recorded word, a `runs_again_<date>` line in `phase-1.yaml` to `phase-4.yaml` (4.5; his choice A; Delta, 20 Dec 2026, 2a and 2g). A report stamped "suspect" is recorded as "suspect: with the lead", and under no other status until a `clears_<date>` line in one of those four files clears it (6.9; Delta, 20 Dec 2026, 2h, and 22 Dec 2026);
  - any reason the price door gives for refusing a name, but "no price file", stops the run (4.6);
  - a value that is not a number, an infinite value or a repeated key is refused (4.12);
  - when no month has at least 20 names with a value and at least two different values among them, the run is refused before its record is written, and no run is used (Delta, 22 Dec 2026).
- **Where a tier judges a row by its sign, it is judged by its sign.** "Has the predicted sign in discovery and validation": each of the two split rows reads whether its mean IC is on the side the feature's registration predicts. "Has positive incremental IC": the incremental row reads whether its mean IC is in the predicted direction (its mean times the feature's predicted sign is above zero; the harness does not orient a feature). Each row's noise bar is shown beside it, and no verdict is taken from it (gate P1-G9 checked those bars).
- **What the incremental IC is measured beyond** (Delta, 12 Dec 2026; added on his written approval of that evening). The controls are the existing score's four factors: valuation, growth, profitability and momentum, scored by the engine's own code for every member month of discovery and validation in both indexes and kept in the lab's control table, which every run is handed. "Already-promoted features" (6.2, item 7) is none until Phase 3. A name that lacks any of the four is left out of the incremental row. Under "new_feature", the harness refuses a run whose controls are not the control table held to its hash: no other controls, and not none (Delta, 12 Dec 2026, later that night; added on his written approval). Each report prints the incremental row's coverage (names and months) beside the headline's. (Delta, 12 Dec 2026, session 4: "Each report prints the incremental row's coverage (names and months) beside the headline's"; 13 Dec: "It is written after the audit, with the audit's fixes, before the freeze.")
- **"Does not reverse in U2"** (Delta, 12 Dec 2026): the S&P 400's headline mean IC is on the predicted side. It is judged by its sign. Its bars are shown, and no verdict is taken from them.
- **Tier B's "works in both U1 and U2"** (Delta, 12 Dec 2026): the S&P 400's headline clears both bars at 5%; or, with a reason registered before its run, it does not reverse there.
- **The S&P 400's clause** (Delta, 12 Dec 2026; added on his written approval of that evening). The S&P 400's report gives what this section asks of the S&P 400, under that label, and not the headline's verdict at the tier: for every entry, whether its headline mean IC is on the predicted side, judged by its sign; for a Tier B entry, also whether it clears both bars at 5%. The headline's verdict at the registered tier is the S&P 500's alone.
- **The FDR step** (Delta, 12 Dec 2026): Benjamini-Hochberg at 10%. One test per registered entry, its S&P 500 headline. Every variant and every failure counts. An entry's p is the larger of its Student's p and the share of the 20,000 noise features at or beyond its |t|. A headline with no t has a p of 1 and is never left out (Delta, 22 Dec 2026). An entry registered as a harness check is outside the family.
- **The verdicts at 63 and 126 trading days stay**, by both bars on the fixed offset. They are not part of a tier's rule.
- Every other row of a report (the lockbox's, sector-neutral, size-neutral, by sector, by three-year block, by market direction, every row at 252 trading days, and every offset at 63 and 126 other than the fixed one) is figures with no verdict. A figure with no verdict is not cited as evidence for or against a feature, in a findings report or anywhere else. (Delta, 12 Dec 2026.)

### 6.5 Data, identity and a result that looks too good

Added on 12 Dec 2026, so that the rules the lab enforces are in the frozen text.

- **The identity rule** (Delta, 3 Dec 2026; registry `ws-00.yaml`, `price_series_identity`). Tickers get reused, so the price history that comes back for a ticker is not always one company's. A company is never guessed, and the length of an answer is never the reason to keep it.
  - *From January 2021* there are SEC's dated ticker lists. What is compared: each traded day of the series against the lists. A day is the company's own only if the lists carry the company's SEC number under that ticker on that day. When it fails: the days that fail are not the company's. Where its own bars start and stop is then a ruling that cites its evidence (`series_rulings.csv`, `price_pieces.csv`), and the price function hands out only those bars.
  - *Before January 2021* there are no dated lists, so the check is weaker and rests on the index change log. For a company that left an index, the price source is asked for the ticker's history twice, as of two different days on which the change log says the company was still a member (15 and 45 days before the log removes it). What is compared: the two answers' first bar, last bar and number of bars. If they are the same, the series is taken as the company's. When it fails: neither answer is taken on trust. Both are kept, the name is listed for a person, and it gets a series only by a ruling that cites a filing. Said plainly: this check cannot see a ticker reused by a company the change log does not name.
  - Where two pieces of a history meet and nobody has ruled on the join, no return is handed out across it.
- **The returns door stays on the fully adjusted closes with the ruled fixes; the events stay the check** (Delta, 14 Dec 2026, 1.1; registry `ws-00.yaml`, a dated line under the decision of 4 Dec). Recorded for Phase 3: a new pull re-bases every adjusted close, so before the lockbox run either the door moves to events or every ruled table is checked again on the new pull.
- **One door.** Prices come through `research.lab.prices`, returns through `research.lab.returns`, a run's months, members, sectors and market caps through `research.lab.run_settings`, and a feature reads only what the feature interface hands it, cut off at its as-of day. New data comes in as a panel table with a "date" column, the day it became public, and a feature reads it only through `view.table`. A table's date is a plain calendar date. A feature module never opens a file, and a workstream's feature reaches the lab only through `research.lab.features`, never Phase 0's code, the engine, `db` or the workstreams' scripts. (Delta, 14 Dec 2026, 6.1: "New data comes in as a panel table with a "date" column, the day it became public, and a feature reads it only through view.table. A feature module never opens a file; a scan test fails one that does."; his word on session C1's reading 2: "a plain datetime.date; a workstream's feature reaches the lab only through research.lab.features, never Phase 0's code, the engine, db or the workstreams' scripts: stands".)
- **Data faults found from Phase 2 on: the materiality rule.** An item that touches no member month in the test window, or moves no member hold by more than 1%, is recorded as a known limit without asking; a workstream records its own in its findings report, under "Data" (Delta, 22 Dec 2026, 4.21). An item above that line is brought to Delta, and a fix goes into the lab's tables only after it is recorded with what it touches. The size is read from price levels, never from a return. (Delta, 8 and 10 Dec 2026; registry `phase-1.yaml`, `what_is_brought_to_the_owner`, `the_materiality_rule_for_phase_2`.)
- **A rule, tolerance or sample is written down and committed before the data it judges is read. A result file is never written over.** (`research/RULES.md`.)
- **The suspect stamp.** A mean rank IC of 0.10 or more, either sign, at any holding period is treated as a bug until explained. The harness stamps the report "suspect", and the result cannot be recorded as tested until the lead clears it (6.4). On a stamp the session stops: the second index is not run until Delta rules. (Gate P1-G3; Delta, 20 Dec 2026, 2h.)
- **Scans in the research tests hold the workstreams' code to these rules,** and the pre-commit hook runs them at every commit. They fail: a feature module that opens a file (6.1); a write into a results folder not through the results door, and a script under `research/workstreams/` with neither the scratch start nor `no_network` (4.7, 1.4); a script that asks the engine for bars outside `no_network` (3.3: "Any script that asks the engine for bars runs inside no_network"); a setting passed by hand in a workstream's own files, `run=`, `settings=` and `dataclasses.replace` among them (6.7, with session B2's additions); a file under `research/workstreams/` that names the freeze. A false alarm is never an exemption: the workstream renames its own code, or brings it to the lead. The scripts that ran before the scans are listed as records as they ran, on lists that only shrink. (Delta, 14 Dec 2026, and his word on session C1's readings 3 and 5.)

---

## 7. Research workstreams

Each workstream runs in its own session, git worktree and branch (`research/ws-XX-name`). It writes only inside the paths listed in Section 9, the one list of them. Shared lab code changes go through the lead.

All workstreams carry equal weight; none is a priority over another. Hypothesis lists below are starting points, not limits. Each workstream should also **brainstorm at least 10 more ideas of its own**, pre-register the best ones, and record why the rest weren't tested. Citations are pointers; verify each before relying on it. Each new workstream after WS-06 also registers one combination entry, `WSXX-ALL`, the equal-weight average of all its entries' ranks, in the same commit as them (project decision, 23 Dec 2026; `research/RULES.md`).

### WS-00: Baseline autopsy (Phase 0, lead session)
- Standalone and incremental IC of each of the six current factors, raw and sector-neutral, in U1 and U2 separately.
- Which factor carries the +0.05? How much is valuation (t = 3.12) alone? Does the composite beat valuation alone, or do the other five dilute it?
- **Mid-cap diagnosis:** which factors fail or flip sign in the S&P 400, and is the cause the market or the data (coverage, sectors, analyst data)?
- Do the sector-adjusted thresholds add or subtract value?
- Calibration: does the 0–100 score rank forward returns monotonically? What do "Strong Buy" names actually return vs "Hold"?
- How many historical scores were affected by the blank-sector bug, and does fixing them change the IC?
- The flipped-sign finding on Delta's holdings: show why (small sample, style concentration) so it isn't misread.
- Recompute everything on the survivorship-corrected universes.

### WS-01: Valuation (the current front-runner)
- First, a genuine replication of valuation's t = 3.12: test it on years outside the five-year window, on the S&P 400, and pre-register the live-forward expectation.
- Earnings yield, book-to-market, EV/EBIT, EV/sales, free-cash-flow yield, shareholder yield (dividends + net buybacks).
- Valuation relative to the stock's own history vs relative to sector peers.
- Does value work better combined with quality (avoiding "value traps")?
- Value's weak decade after about 2010: is it dead in large caps or just cyclical?

### WS-02: Profitability and quality
- Gross profitability (Novy-Marx, 2013), ROE, ROIC, operating margins and margin stability.
- Accruals and earnings quality (Sloan, 1996): cash earnings vs accounting earnings.
- Piotroski F-score (2000), "quality minus junk" style composites.
- Earnings volatility and predictability.

### WS-03: Debt, leverage and balance-sheet risk
- Leverage levels: debt/equity, net debt/EBITDA, debt/assets, interest coverage.
- **Changes** in leverage: firms raising debt vs paying it down. Net debt issuance.
- Distress measures: Altman Z, Ohlson O, and a Campbell-Hilscher-Szilagyi style distress score. Test the "distress puzzle" (distressed firms tend to *underperform*, not earn a risk premium).
- Debt maturity and refinancing exposure: short-term debt share, implied interest rate (interest expense / debt) and its change as rates rose after 2022.
- Interaction with the rate environment: does leverage hurt more when rates rise? (Use WS-12 regimes; few independent episodes, so be careful.)
- Cash-rich vs cash-poor firms; net cash as a % of market cap.
- Mid caps carry more leverage than large caps: does debt matter more in U2?
- Sector caveat: banks, insurers and REITs need separate treatment or exclusion for debt metrics.

### WS-04: Earnings, surprises and drift
- Standardised unexpected earnings (SUE) and post-earnings announcement drift (Bernard & Thomas, 1989). Does it still exist in large and mid caps?
- Earnings announcement returns (the stock's 3-day reaction) as a signal for the next months. This needs only prices and filing dates, so it is free.
- Revenue surprises vs earnings surprises, using XBRL actuals against a simple time-series expectation where consensus history isn't free.
- Earnings growth acceleration vs level.
- Guidance raises/cuts, extracted from 8-K press releases (we already extract key figures).
- The earnings-announcement premium: do stocks earn more in the weeks they report?
- List what needs paid data (historical consensus estimates) and what the snapshot store will provide going forward.

### WS-05: Analysts
- Recommendation **levels** vs recommendation **changes** (literature suggests changes and revisions carry more information than levels; Womack, 1996; Jegadeesh et al., 2004).
- Price-target implied upside: does it predict anything, or is high upside a contrarian signal?
- Estimate revision momentum.
- Analyst dispersion (disagreement) and coverage count. Coverage is thinner in mid caps: does that explain part of the mid-cap failure?
- Point-in-time analyst history is mostly paid. Use what free history exists, rely on the Phase 0 snapshot store going forward, and price the paid options for Delta.

### WS-06: Price-based signals
- 12-1 month momentum (Jegadeesh & Titman, 1993), residual momentum, industry momentum.
- Short-term (1-month) reversal.
- 52-week-high proximity (George & Hwang, 2004).
- Low volatility, low beta, betting-against-beta (Frazzini & Pedersen, 2014), idiosyncratic volatility (Ang et al., 2006).
- Momentum crashes: when does momentum fail, and can that be detected in advance?
- **Golden cross and other popular technicals tested honestly**: 50/200-day moving-average crosses (the live golden-cross bot is level with SPY because its account is the launch-day SPY buy: it has not yet traded on its own signal), RSI, MACD, Bollinger bands. Pre-register them. Expect weak results; report whatever comes out.

### WS-07: Investment, issuance and capital allocation
- Asset growth (Cooper, Gulen & Schill, 2008) and capex growth.
- Net share issuance and buybacks (Pontiff & Woodgate, 2008).
- Dividend initiations, increases, cuts.
- M&A activity: acquirers vs non-acquirers.
- R&D intensity, especially for firms where accounting earnings understate value.

### WS-08: Insiders and institutions (new, free data)
- SEC Form 4 insider trades: purchases vs sales, cluster buying, CEO/CFO vs other insiders, routine vs opportunistic trades (Cohen, Malloy & Pomorski, 2012).
- SEC 13F institutional holdings: changes in ownership, crowding, breadth of ownership. 13F has a 45-day reporting lag; use filing date.
- Both are free from SEC EDGAR and point-in-time by filing date.

### WS-09: Text and filings (new, free data, LLM-heavy)
- Year-over-year changes in 10-K and 10-Q text ("Lazy Prices", Cohen, Malloy & Nguyen, 2020): firms that change their filings a lot tend to underperform.
- Risk-factor section changes; new risk factors added.
- MD&A tone, uncertainty and litigation language (Loughran-McDonald dictionaries as a baseline before any LLM).
- 8-K event types (item codes): executive departures, auditor changes, material agreements, impairments.
- LLM-scored features: be strict about point-in-time (the model must not "know" what happened after the filing; a model trained after the period can leak hindsight, so prefer features that measure *change* and *text properties* over asking an LLM whether a company is good). Cache every LLM output with model version and prompt hash so results are reproducible. Respect free-tier LLM limits.

### WS-10: News, sentiment and attention
- Audit FinBERT: does headline sentiment predict returns at any horizon, or only explain same-day moves? Is it worth its compute and maintenance cost?
- News volume and abnormal attention.
- Wikipedia page views (free API) and Google search volume as attention measures (Da, Engelberg & Gao, 2011).
- **Evaluate Creator Signals as a factor.** The creator-conviction bot was -14.46% on 1 Dec 2026, after three months, but that's too noisy to judge alone. Build the full mention history from the creator's back catalogue, point-in-time by upload time, excluding sponsored segments as the pipeline does, and test whether mentioned tickers outperform, underperform, or do nothing over the next 1–3 months. This decides whether the pipeline, its 6-hourly job and the bot stay, shrink, or go.
- Social media and forum mentions, only if a free point-in-time history source exists.

### WS-11: Short interest and positioning (new data)
- FINRA short interest (published twice monthly, free): short interest as % of float, days to cover, changes.
- Options-implied signals (implied volatility skew, put/call ratios) only if a free point-in-time source exists; otherwise document and skip.

### WS-12: Macro and regimes
- Not for picking stocks, but for (a) weighting factors over time and (b) the bots' cash/risk level.
- Yield curve slope, credit spreads, VIX, inflation surprises, rate changes (FRED).
- Factor timing is easy to overfit: few regime changes means few independent observations. Default stance: sceptical, simple rules, very strong evidence required.

### WS-13: Events and calendar
- Index additions and deletions (also relevant to the stale-price hold-outs after mergers), spin-offs, dividend initiations, buyback announcements.
- Turn-of-month, pre-holiday and pre-FOMC drift.
- Secondary offerings, where data allows.

### WS-14: Combining signals (Phase 3, after the others report)
- Not made (added 30 Dec 2026, ruling L9): no signal was promoted, so there is nothing to combine. `research/reports/03-closing.md`, Section 2.
- Compare: equal-weighted z-score composite of promoted factors; IC-weighted; ridge regression; a gradient-boosted ranker (for example LightGBM) with purged, embargoed walk-forward cross-validation (López de Prado).
- The simple equal-weighted composite, and valuation alone, are the baselines every fancier model must beat out of sample by a margin worth its complexity.
- Consider separate weights for U1 and U2 only if WS results support it with a pre-registered reason.
- Whatever wins must output per-factor contributions (SHAP values or linear weights) so the app keeps its explanations.
- Map model output to the 0–100 score so the score is **calibrated**: a score of 80 should mean "historically, names scored around here beat the universe by about X% over the next quarter, with this hit rate". Keep the self-disabling projection logic tied to the new validation.

### WS-15: Portfolio construction and trading bots (Phase 5)
- **Keep the infrastructure; change the strategies.** The bot plumbing (per-strategy Alpaca paper accounts, decision logs with refusals, fill grading, owner stops, global off switch, `pg_cron` timing) is sound. What needs rebuilding is the decision logic.
- Bots become a portfolio layer on top of the validated score, not separate guessers. Each bot is a different, simple, pre-registered way of turning scores into a portfolio, for example:
  - Top-N equal weight, monthly rebalance (matching the signal's measured decay, not twice-daily churn unless the evidence supports it).
  - Score-tilted weights around the index.
  - Top-N with volatility targeting and a cash rule from WS-12 (only if WS-12 found something real).
  - SPY buy-and-hold and an equal-weighted S&P 500 as benchmark bots, alongside the existing SPY comparison.
- Backtest engine requirements: point-in-time inputs, delisted names, transaction costs calibrated from the graded fills, position and sector caps, the same order rules the live bots use, full trade log.
- Retire or keep the current five strategies based on their Phase 0 long backtests, not their three-month live results.
- Tournament rules, pre-registered: success means beating SPY after costs with a Deflated Sharpe Ratio above a stated threshold in backtest; live paper results must stay inside the backtest's expected range, and a bot that falls outside it is paused and investigated. State up front how long live tracking must run before any claim, using the bots page's own estimate of the data needed.

### WS-16: Platform cleanup and performance (Phase 6, can run alongside Phase 2)
- Act on the Phase 0 usage audit **after Delta approves each item**.
- Target structure: `data/` (clients), `features/` (the shared factor package), `scoring/`, `portfolio/` (bots), `app/` (UI and assistant), `jobs/` (scheduled tasks), `research/` (lab, separate from deploy).
- Precompute scores in a scheduled job and serve from a table, instead of computing on page load, if that isn't already the case.
- Consolidate the 14 data clients behind one retry, rate-limit, caching and coverage-logging layer, with explicit date ranges on every history call (the broker history lesson) and loud failures on partial lookups (the sector lesson). Remove clients that only feed cut features.
- Review the five scheduled jobs and the GitHub backup schedule: anything redundant once features are cut?
- Profile the slowest pages and jobs; report before/after timings. Stay within free-tier compute.
- Review the assistant's 17 tools: keep the ones that map to core features, cut the rest.
- Keep the test suite (1,723 tests on `main` on 3 Dec 2026, counted for Phase 0's report; `CLAUDE.md` gives 2,191 for the same day, counted after the research merge at 11:11pm NZ. The number moves with every merge: `python -m pytest --collect-only -q` gives today's. Minus tests for removed features) green; follow TDD for every change.

### WS-17: Literature map (can run in claude.ai deep research, in parallel)
- For each workstream, a short literature review: key papers, effect sizes, whether the effect survived out of sample and post-publication, and whether it differs between large and mid caps.
- Use the Open Source Asset Pricing project (Chen & Zimmermann) as the master list of published predictors with replication code and monthly long-short returns.
- Output feeds the "prior evidence" field in each registry entry and the Tier A / Tier B decision.

### WS-18: The final three (added 30 Dec 2026; project decisions, 27 to 29 Dec 2026)
- The last ideas of the search, two of WS-07's and one of WS-01's, weighed in `research/plans/next-workstream.md` and settled by ruling F1: net share issues over a year (Pontiff & Woodgate, 2008), research spending over market value (Chan, Lakonishok & Sougiannis, 2001), and operating cash flow over market value (Desai, Rajgopal & Venkatachalam, 2004).
- Net share issues was dropped before registration, since its share counts did not pass their check, and was not replaced. The other two and their combination were registered and each ran once in each index.
- After it the search closes. It opens again only for a new source of data or a longer history, by a new ruling (F3, `research/workstreams/ws_18/LOG.md`).
- Closed 30 Dec 2026: `research/findings/ws_18.md`.

### Red team (runs throughout, separate sessions)
A reviewer that has not seen the work being produced. For every findings report it checks: lookahead (timestamps, restated data, sector labels, index membership), survivorship, data snooping (how many variants were really tried?), the effective-sample and t-distribution handling, coverage gaps (especially sectors) that bias the result, U1/U2 consistency, the locks (was any return computed or read by any route other than the lab's returns function; did any new feature get a return entered in the lockbox, from June 2024, before Phase 3? The lock on 2016-2021 was lifted on 10 Dec 2026 with WS00-H2016's result), and whether the conclusion is stronger than the evidence. It writes `research/reviews/ws_XX_review.md`. (The lock's words reworded 14 Dec 2026 on Delta's ruling on report 01a, 6.13.) A workstream's results can't be promoted until its review is resolved.

---

## 8. Findings report template

Every workstream submits `research/findings/ws_XX.md` in exactly this shape so the synthesis can compare like with like. Brought in line with what the harness gives on 14 Dec 2026 (Delta's ruling on report 01a, 6.11): every figure is copied from the harness's report for its entry, with the report's file named; none is worked out by hand. Reports are tables; no charts (Delta, 14 Dec 2026).

```
# WS-XX: <name> — Findings

## Bottom line (3–5 sentences)
What works, what doesn't, how confident we are, what to do about it.

## Hypotheses tested
One row an entry. Each variant is an entry of its own (its n_variants_tried is 1).
| ID | Hypothesis | Pred. sign | Tier | S&P 500: mean rank IC, 21 trading days | t | Student's bar | Noise bar | Verdict at the tier | Price-only mean rank IC | S&P 400: mean rank IC, 21 trading days | The S&P 400's clause | Incremental IC (t) | Sector-neutral IC |
- Verdict at the tier: the harness's own words in the S&P 500's report ("clears both bars" or "not shown"). The S&P 400 gets no verdict at the tier: its report gives the clause, "on the predicted side: yes" or "no".
- Price-only, sector-neutral and incremental: figures, no verdict. (The price-only headline is Delta's ruling 1.2 of 14 Dec 2026; the harness gives it in every report.)
- Promotion is Section 6.4's, not the report's.

## What worked (promote / watchlist)
Per factor: definition, data source, lag rule, and from the harness's report in each index: both bars (Tier B's at 0.5% where it is Tier B), the dates whose holds do not overlap, quintile returns and the long-only top quintile over SPY, IC decay, turnover and cost drag, incremental value beyond the four controls (with the months and name-months it is measured on), stability (the splits, three-year blocks, up and down markets, sector-neutral and size-neutral), coverage, and the known factors.

## What didn't work (rejected)
Per factor: same metrics, plus a short note on why we think it failed.

## Data
Sources used, history, coverage, free or paid, gaps, and what more data would settle the open questions. The workstream's known limits: each data fault below the materiality line (Section 6.5), with what it touches. Low-risk features (low volatility and its like) are judged on plain returns, not on return for the risk taken, which is what their papers are mostly about: a known limit, stated here by a report that has one (Delta, 23 Dec 2026). So is the limit printed with either of the lab's ready-made tables (WS00-L1 for SIC codes), for a feature that reads one.

## Ideas not tested and why

## Risks to these conclusions
Known biases, low power, anything the red team should look at hard.

## Recommendation for production
Which features to add, drop or change in the screener and bots, with expected effect and uncertainty.
```

---

## 9. Orchestration rules for multi-session work

- **Lead session** (use the strongest model available, for example Claude Fable 5.2 for design, synthesis and red-team work) owns `research/PROGRAM.md`, `research/lab/`, the compiled registry, the protocol, the lockbox, and the check of every branch before it is merged.
- **How work reaches `main`** (Delta, 22 Dec 2026): from Phase 2 on, work reaches `main` by pull request, merged with a merge commit, never squashed. One pull request for each finished piece of work. When a piece of work is finished and every ruling on it is carried out, its session may push its own branch and open one pull request (Delta, 26 Dec 2026; until then he did both); Delta decides every merge. Every commit on a branch becomes public with it: `research/RULES.md`, "Where the work happens", says what no commit may hold.
- **Workstream sessions** each get a git worktree and branch (`research/ws-XX-<name>`). **Where a workstream writes: this is the one list** (Delta, 14 Dec 2026, his ruling on report 01a, 6.5; `XX` is the workstream's two digits, and the folders use an underscore so that they import):
  - `research/lab/features/ws_XX/`: its features;
  - `research/workstreams/ws_XX/`: its scripts, tables and results, with its own `HANDOFF.md` and `LOG.md`, and its notes on papers in `literature/` (the lead moves them to `research/literature/` at its merge: Delta, 20 Dec 2026);
  - `research/registry/ws_XX.yaml`: its registry entries;
  - `research/findings/ws_XX.md`: its findings report (Section 8);
  - `tests/research/ws_XX/`: its tests;
  - a request in `research/requests/`, when it needs a harness change or data the lab does not have.

  A request is one file, `ws_XX_<what it asks for>.md`, committed on the workstream's branch and named to the owner. It says what is needed and for which registry entry or hypothesis. For data it also says the source, the names and dates, the day each value became public, whether it is free, and the number of calls if that can be counted. For the harness it says what it does now and what it should do.

  Nothing else. It may not edit the harness, the protocol, or another workstream's files. `research/RULES.md` and prompt 11.2 point here.
- **The red team's own path** (project decision, 24 Dec 2026): a review of a workstream is `research/reviews/ws_XX_review.md`, with its scripts and their results in `research/reviews/ws_XX/`. It comes on the workstream's branch, so the lead's check before the merge allows these two and nothing else outside the list above. The workstream's own session writes neither.
- **Shared data:** raw downloads are cached once under `research/data/raw/<source>/` with a manifest (source, date pulled, query, row count). Workstreams read from the cache. A workstream does not pull data: it writes a request in `research/requests/` and the lead pulls, so the pull rules hold with several workstreams at once (Delta, 20 Dec 2026).
- **Use subagents inside a session** for independent sub-tasks (for example one subagent per hypothesis family, or one to verify citations), following the `dispatching-parallel-agents` and `subagent-driven-development` skills.
- **Progress log:** the lead session appends to `research/LOG.md`: date, what was done, what's next, blockers. Keep entries short. A workstream keeps its own `research/workstreams/ws_XX/HANDOFF.md` and `research/workstreams/ws_XX/LOG.md` and writes nothing to `research/LOG.md` (Delta, 12 Dec 2026). The lead's line there, and the literature notes it moves, go on the workstream's branch as the last commit before its pull request, after the lead has checked that the branch touches only its own paths (Delta, 23 Dec 2026).
- **Secrets:** never commit API keys. Use the existing secrets pattern. The `.env` leak lesson applies.
- **Free tiers first:** respect rate limits; cache everything; never re-download what's cached; spread large SEC pulls over time within EDGAR's fair-access limits. Report paid-data options with prices for Delta rather than signing up for anything.
- **Don't disturb live systems:** research jobs must not share the production database's free-tier quotas in a way that could slow or break the live app, the bots or the scheduled jobs.

### Useful libraries (verify current versions before adding)
`duckdb`, `polars` or `pandas`, `pyarrow`, `statsmodels` (Newey-West), `scipy`, `alphalens-reloaded` (factor tear sheets), `empyrical-reloaded`, `lightgbm`, `shap`, `edgartools` (SEC filings, Form 4, 13F), `fredapi`, `pandas-market-calendars`, `matplotlib` or `plotly` for charts.

---

## 9A. Tools: skills, plugins and connectors

These are installed on Delta's account. At the start of every session, read the session's own list of tools and skills to confirm what it can actually see (`/mcp` is a command a person types). If a connector is missing in Claude Code, say so and fall back to the platform's own API clients. If a skill is missing from the list, read its file: `evaluate-factor` is `.claude/skills/evaluate-factor/SKILL.md`. Don't guess at tool names.

**Off for now (Delta, 14 Dec 2026, his ruling on report 01a, 6.14): Exa and GitHub.** A session does not use `exa:search`, `exa:exa-agent`, the Exa connector or the GitHub plugin or connector, even where one is still offered. **A session opens its own pull request with the `gh` command** (Delta, 26 Dec 2026, on who pushes; Section 9, `research/RULES.md`), so it needs no GitHub plugin or connector for it. **Every merge is Delta's.** The lines below that name them stand as written and are read with this one. **Supabase too** (Delta, 20 Dec 2026): no session of the research program uses the Supabase connector or plugin, even where one is offered. Production is read only as `research/RULES.md` says.

### 9A.1 Skills by phase

| When | Skill | Use it for |
|---|---|---|
| Every session | `superpowers:using-superpowers` | Finding and loading the right skill before acting |
| Every session | `superpowers:verification-before-completion` | Running the check and showing the output before saying anything is done or a number is right |
| Any bug or odd result | `superpowers:systematic-debugging`, `engineering:debug` | Reproduce and isolate before fixing. An IC that looks too good counts as a bug until explained |
| Phase 0 | `superpowers:brainstorming` | Before any design decision or new hypothesis list |
| Phase 0 | `engineering:tech-debt` | The feature usage audit and the KEEP / MERGE / CUT table |
| Phase 0, 3 | `research-desk:decision-matrix` | Weighted choices Delta has to make: paid data vs free, keep vs cut a feature, which model to ship. Show the criteria, the scores and what would flip the result |
| Phase 1 | `engineering:architecture` | An architecture decision record (ADR) for the Factor Lab design (storage, feature interface, harness) |
| Phase 1 | `engineering:system-design`, `engineering:testing-strategy` | Lab structure and how the harness itself gets tested (planted-lookahead test and so on) |
| Phase 1 | `skill-creator` | Turn Section 6 into a project skill, `evaluate-factor`, so every workstream runs the same evaluation in the same way. Proposed to Delta before saving |
| All build work | `superpowers:writing-plans`, `superpowers:executing-plans` | Written plan before multi-step builds |
| All build work | `superpowers:test-driven-development` | Every lab feature, harness change and production change |
| Phase 2 setup | `superpowers:using-git-worktrees` | One worktree and branch per workstream |
| Phase 2 | `superpowers:dispatching-parallel-agents`, `superpowers:subagent-driven-development` | Subagents per hypothesis family inside a workstream |
| WS-17 and every workstream's lit review | `deep-research` (`exa:search` and `exa:exa-agent` are off for now: see above) | Finding the papers and data sources for an area |
| WS-17 | `research-desk:research-litnote`, `research-desk:paper-compare` | One structured note per key paper (effect size, sample, out-of-sample result); comparing papers that disagree |
| Any findings report | `research-desk:citation-check` | Every reference is real and supports the sentence it is attached to |
| Red team | `research-desk:paper-critique` | Reviewing a findings report like a referee: claims vs evidence, missing controls, statistical weak points |
| Red team | `writing-quality:claim-boundary-checker` | Separating what the numbers support from what the report claims |
| Red team, Phase 4 | `engineering:code-review`, `superpowers:requesting-code-review`, `superpowers:receiving-code-review` | Reviewing lab and production code for lookahead, data leaks and silent failures |
| Phase 3 | `research-desk:llm-council` | Independent second opinions on the final factor set and model before Delta decides |
| Phase 4, 5 | `engineering:deploy-checklist`, `superpowers:finishing-a-development-branch` | Shipping the new score and new bot strategies safely, with rollback steps |
| Phase 6 | `engineering:documentation`, `writing-skills:plain-language` | The methodology page users read, and the lab README |
| Phase 3 write-up | `writing-skills:business-writing` | The synthesis report's bottom-line-first summary for Delta |

Not relevant to this program and should not be loaded: career, job-search, design, Figma, website, and character-voice writing skills.

### 9A.2 Plugins

- **GitHub plugin / connector (off for now: see above; Delta opens and merges the pull requests himself):** branches and pull requests for each workstream, PR reviews, and checking scheduled job runs. The YAML registry in the repo stays the source of truth; GitHub issues may mirror it but don't replace it.
- **Exa (off for now: see above):** finding papers, datasets and data providers. Search results are leads, not evidence. Read the source.
- **Research Desk:** see the skills table above.
- **browser-use:** only for public pages with no API that a workstream truly needs (for example historical index-change announcements). Check the site's terms first, never sign in on Delta's behalf, never get around a paywall or a block, and cache what you read with the URL and date.

### 9A.3 Data connectors (MCP)

Delta had three market-data connectors and GitHub connected when this was written. A session may be offered none of them: go by its own tool list. They are useful, but they come with three hard rules:

1. **Rate limits are tight on free keys.** The Alpha Vantage free key allows **25 requests per day and about 1 per second** (confirmed from its own rate-limit message). FMP and Financial Datasets have plan limits too, and some Financial Datasets endpoints (KPI guidance) cost 2 to 8 standard calls each. Check each provider's limits in Phase 0, write them into `research/data/LIMITS.md`, and plan pulls to fit. Ask Delta before any call that uses paid credits.
2. **Connectors are for exploring and checking, not for building the research panel.** In a session, use them to look at what a source offers, spot-check our own data, and pull single bulk lists. Any data that feeds a backtest must be fetched by code through the platform's client layer into `research/data/raw/` with a manifest, so the result can be rerun. The lead does that, on a workstream's request (Section 9). A number seen only in a chat tool call is not research data.
3. **Vendor data is usually not point-in-time.** Most vendor fundamentals are the latest, restated figures with a fiscal period end but not the date the market learned them. Use them to cross-check our SEC XBRL pipeline, never as a point-in-time source, unless the record carries a filing or report date (and then verify it against EDGAR for a sample).

**What each connector is good for here:**

| Connector | Most useful tools | Workstreams | Notes |
|---|---|---|---|
| **Alpha Vantage** | `LISTING_STATUS` (state=delisted, or a past date) | Phase 0/1 survivorship | One call returns about 9,600 delisted US symbols with IPO and delisting dates (tested). It gives symbols and dates, not prices: delisted price history is still the open gap |
| | `EARNINGS`, `EARNINGS_ESTIMATES`, `EARNINGS_CALENDAR` | WS-04, WS-05 | Quarterly actuals with estimates, surprises and report dates; estimate revision history. Can fill the Finnhub "no past actuals" gap, but at 25 calls a day only in slow, cached batches |
| | `EARNINGS_CALL_TRANSCRIPT` | WS-09 | Call transcripts for tone and change measures |
| | `INSIDER_TRANSACTIONS`, `INSTITUTIONAL_HOLDINGS` | WS-08 | Cross-check against SEC Form 4 / 13F, which are free and unlimited |
| | `NEWS_SENTIMENT` | WS-10 | A second sentiment source to compare with FinBERT |
| | `HISTORICAL_PUT_CALL_RATIO`, `HISTORICAL_OPTIONS` | WS-11 | Options positioning, if the free key allows it (check; many options endpoints are premium) |
| | `TREASURY_YIELD`, `FEDERAL_FUNDS_RATE`, `CPI`, `INFLATION`, `UNEMPLOYMENT`, `REAL_GDP` | WS-12 | Macro series in a handful of calls. Note release-date lags; FRED/ALFRED vintages are better for point-in-time macro |
| | `DIVIDENDS`, `SPLITS` | WS-07, WS-13, price checks | Corporate actions |
| **FMP** | `analyst` → `historical-grades` | WS-05 | Monthly counts of Strong Buy / Buy / Hold / Sell / Strong Sell per stock (tested). Gives recommendation *changes* by month; check how far back it goes |
| | `analyst` → `price-target-summary`, `financial-estimates`, `historical-ratings` | WS-05 | Price-target upside and estimates |
| | `insiderTrades`, `secFilings`, `calendar`, `news`, `economics`, `statements` | WS-04, WS-08, WS-10, WS-12 | Cross-checks and calendars |
| | `indexes` | Phase 1 | Index price history. Check whether the plan also gives historical S&P 500 / 400 constituent changes |
| **Financial Datasets** | `get_financials` → `debt_schedules` (or `get_debt_schedule`) | WS-03 | Each bond, note and loan with rate, face value and maturity, as reported, with a `filing_url`. History from 2016. The best source for refinancing risk and implied interest cost |
| | `get_kpi_guidance` | WS-04 | Management guidance from releases and filings. Premium cost per call: ask Delta first |
| | `get_filing_items` | WS-09 | Specific 10-K / 10-Q sections (for example risk factors) for text-change measures |
| | `get_insider_trades`, `get_institutional_holdings`, `get_beneficial_ownership` | WS-08 | Cross-checks |
| | `get_stock_prices` | Phase 1 | Test whether it returns history for delisted tickers. If it does, it may close the survivorship gap; report the cost |
| | `get_interest_rates`, `get_macro_data`, `get_segmented_financials`, `get_news` | WS-12, WS-02, WS-10 | As needed |
| **GitHub** | PRs, reviews, Actions runs | All | See 9A.2 |

**Free and unlimited sources still come first** for anything bulk: SEC EDGAR (XBRL, Form 4, 13F, 10-K text, 8-K items, within EDGAR's fair-access limits), FRED, FINRA short interest, the Kenneth French Data Library, and the Open Source Asset Pricing dataset. Use the connectors to fill specific gaps and to cross-check.

---

## 10. Phase 3 synthesis: how decisions get made

1. Compile all registries. Count total tests. Apply FDR across the whole program.
2. Build the shortlist from promoted factors. Check pairwise correlations; merge near-duplicates.
3. Run WS-14 model comparisons on discovery + validation only, in U1 and U2.
4. Freeze the shortlist, the model, and the expected lockbox range in writing. Commit with a tag.
5. Run the lockbox once. Report everything, good or bad.
6. Write `research/reports/03-synthesis.md`: final factor set, model, calibrated score mapping, expected performance with uncertainty, what was rejected and why, and a plain-English section the app's "methodology" page can use.
7. Delta approves before Phase 4. The monthly validation is then pointed at the new score, and its live-forward record starts from that date.

**How it ended (added 30 Dec 2026, by ruling L9).** Step 1 was made: 65 tests counted, and nothing passes the false-discovery step. Nothing is promoted, so steps 2 to 5 have nothing to work on and are not made: no shortlist, no model comparison (WS-14), no freeze and no lockbox run. The lockbox stays closed and unread for a later search. In place of step 6's report stands the closing report, `research/reports/03-closing.md`. The site's score is not changed on this evidence.

---

## 11. Kickoff prompts (copy and paste)

### 11.1 Lead session: Phase 0 and Phase 1

```
Read research/PROGRAM.md in full. You are the lead session for this program.

Do Phase 0, then Phase 1, as described. Run /mcp and check the skills list first,
and use the tools Section 9A assigns to these phases: brainstorming before design
decisions, engineering:tech-debt for the usage audit, research-desk:decision-matrix
for choices I have to make, engineering:architecture for the lab ADR, writing-plans
and test-driven-development for the lab build, systematic-debugging for any failure,
and verification-before-completion before you claim anything is done. In Phase 1, use
skill-creator to propose an evaluate-factor project skill from Section 6.

Record each data provider's real rate limits in research/data/LIMITS.md first. Use
Alpha Vantage LISTING_STATUS for delisted symbols, and test whether Financial Datasets
get_stock_prices returns history for delisted tickers. The Alpha Vantage free key
allows only 25 calls a day, so spend them deliberately.

Start by confirming or ruling out the survivorship problem in Section 4 for both the
S&P 500 and S&P 400 universes, because it changes every later number. Then do the
WS-00 baseline autopsy (including the mid-cap diagnosis), the feature usage audit, the
bot audit with full-history backtests of the five current strategies, and propose the
snapshot job for data that can't be backfilled.

The platform runs on free tiers: don't sign up for anything paid; list options and
prices for me instead. Do not delete features, change production code, alter the
database schema, change the bots or scheduled jobs, or touch lockbox dates. Ask me
before any of those. Put findings in research/reports/00-audit.md and stop at the
Phase 0 gate for my review before starting Phase 1.
```

### 11.2 Workstream session (fill in XX and the name)

Refreshed on 12 Dec 2026, on Delta's approval of that day (`research/CHANGELOG.md`). The standing rules are in `research/RULES.md`, which the prompt names; they are not repeated here. `RULES.md` calls Delta "the owner". Changed on 14 Dec 2026 on his rulings on report 01a: the workstream's folders and files are written `ws_XX` (6.5, Section 9's list), and the four numbers in the seed ranges already taken are listed (6.15). Changed again on 14 Dec 2026 (session B1) on his seed rule of that day: only real seeds block a seed, and the one in the ranges is named. Changed on 22 Dec 2026 on his rulings on report 01c: a workstream pulls no data, where its notes go, the identity rule before 2021, the literature file's name, and what to do when a skill is not listed.

```
You are the session for WS-XX: <name>. Follow research/RULES.md.

Read these now:
1. research/RULES.md
2. research/HANDOFF.md, all of it
3. research/workstreams/ws_XX/HANDOFF.md and LOG.md (its last entry), if your
   workstream has them yet: where it stands
4. research/PROGRAM.md: Section 3 (principles), Section 6 (the evaluation
   protocol), your workstream's part of Section 7, Section 8 (the findings
   template) and Section 9. Search for each heading; do not read the file whole.
5. research/reports/01-factor-lab.md: "In plain words", "Bottom line" and
   "For Phase 2"
6. research/literature/methods.md and the file in research/literature/ whose
   name starts ws-XX (WS-16 and WS-17 have none)

Work in a git worktree on branch research/ws-XX-<name>, started from main after
the Phase 1 merge, in the main folder's .claude/worktrees/. Write only inside
the paths Section 9 lists for a workstream (its one list), with your two digits
for XX. Do not push before the lead has checked the finished branch and added
its last commit (research/RULES.md, "Who pushes").

Three rules of the lab, in short:
- BOTH BARS. A figure clears the bar only if its |t| is above the exact
  Student's t at its effective dates AND above the noise bar, the |t| that 5%
  of sticky noise features are beyond on the same names, months and returns.
  For Tier B, both bars at 0.5%. A row with no noise bar has no verdict; the
  harness gives the verdict, you do not.
- IDENTITY. A price series is a company's own only while SEC's dated lists
  carry its number under the ticker. The lists start in January 2021; before
  that the check is weaker and rests on the index change log (Section 6.5). A
  company is never guessed: take prices, filings and returns only through the
  lab's doors.
- NOISE SEEDS BY RANGE. WS-XX takes its noise seeds from XX,000,001 to
  XX,999,999 (WS-06: 6,000,001 to 6,999,999), each used once; the harness
  reads your range from your file's name, ws_XX.yaml, and refuses a seed
  outside it (his ruling 6.15, built 14 Dec 2026). One number
  in those ranges is already taken, and the harness refuses it as a seed:
  8,122,026 (WS-08's range), gate P1-G7's second run's seed. The harness
  refuses a seed that another entry's seed field, or a gate's recorded
  seed, holds; a number written in words, a comment, a hash or a result
  does not block one.

The locks: the lock on 2016-2021 is lifted (WS00-H2016 has its result, and it
is never run again or varied). The lockbox is not: no new feature gets a return
entered in a month from June 2024 on until Phase 3. The returns function
refuses one. Do not work around it.

Pulls: you do not pull data. Write a request in research/requests/ (Section 9
says what it holds) and tell the owner: the lead pulls, one pull at a time, because
the limits are shared by every session.

0. Read your own list of tools and skills. If evaluate-factor is not in it, read
   .claude/skills/evaluate-factor/SKILL.md. Use the tools Section 9A assigns to
   your workstream, within the limits in research/RULES.md and
   research/data/LIMITS.md. Connectors are for exploring and spot-checking; data
   that feeds a backtest is a request.
1. Read the literature report for your area (above). If a paper you need is not
   in it, find it and write a note on it in
   research/workstreams/ws_XX/literature/. The lead moves it to
   research/literature/ at your merge.
2. Brainstorm: take the starting hypotheses in Section 7 and add at least 10 of
   your own.
3. Register the ones worth testing in research/registry/ws_XX.yaml, each with
   its definition, its prior evidence, its predicted sign (always +1: a higher
   value is the one predicted to do better), its tier (A or B) and its noise
   seed, BEFORE computing any result. A batch may be registered in one commit;
   the entries are then run one at a time. Record every variant you try, the failures included.
   In that same commit register WSXX-ALL, the combination of all of them, and
   show that every entry gives enough values before the first one runs (the
   evaluate-factor skill, "The combination entry").
4. Build features through the lab's feature interface and evaluate them only
   with the harness (use the evaluate-factor skill), on discovery and validation
   months, in both the S&P 500 and the S&P 400.
5. Write research/findings/ws_XX.md in the Section 8 template. Include the
   failures. Check every number in it against its result file before you hand
   it over.
6. Bring research/workstreams/ws_XX/HANDOFF.md and
   research/workstreams/ws_XX/LOG.md up to date. Write nothing to
   research/LOG.md: the lead adds one line there, on your branch, as its last
   commit before the pull request.

If you need data we don't have, check that it is free and point-in-time, and
write the request. If it costs money, stop and list the options and prices for
the owner. If you need a harness change, write a request in research/requests/
instead of editing the harness. If you find a data fault, apply the materiality rule (Section 6.5):
below the line, record it as a known limit in your findings report, under
"Data"; above it, bring it to the owner.
```

### 11.3 Red-team session

```
Read research/PROGRAM.md, Sections 3, 4 and 6 especially. You are the red team. You
did not produce the work you are reviewing.

Review research/findings/ws_XX.md and the code and registry behind it. Try to break
every positive result: check timestamps and lag rules, restated data, historical
sector and index membership, sector coverage, delisted coverage, how many variants
were really tried, the effective-sample and Student's t handling, S&P 500 vs S&P 400
consistency, and whether conclusions outrun the evidence. Check the locks: no
return may have been computed or read by any route other than the lab's returns
function, and no new feature may have had a return entered in the lockbox (from
June 2024) before Phase 3. (The lock on 2016-2021 was lifted on 10 Dec 2026, with
the result of WS00-H2016 recorded.) Reproduce the key numbers yourself from the
report and the committed code. Do not run the harness again on a registered entry:
the lab refuses a second run, and a run again is made only on the lead's word
(research/RULES.md, "Added on 22 Dec 2026").

Use research-desk:paper-critique on the report, writing-quality:claim-boundary-checker
to separate supported from unsupported claims, research-desk:citation-check on the
references, and engineering:code-review on the feature code. Spot-check a sample of
the workstream's data against a second source (SEC EDGAR or one of the data
connectors), within the limits in research/data/LIMITS.md.

Write research/reviews/ws_XX_review.md with each issue, its severity, and what would
resolve it. Don't fix the workstream's code; report.
```

### 11.4 Synthesis session (Phase 3)

```
Read research/PROGRAM.md, all findings reports, all red-team reviews, and the compiled
registry. You are running Phase 3 as described in Section 10. Use WS-14 for the model
comparison, with valuation alone and the equal-weighted composite as baselines. Before
freezing, run research-desk:llm-council on the proposed factor set and model, and give
me a research-desk:decision-matrix for any choice that is mine to make. Freeze and
tag the shortlist and expected lockbox range before running the lockbox, then run it
once and report everything. Write the report bottom line first
(writing-skills:business-writing). Stop for my approval before Phase 4.
```

### 11.5 Bots session (Phase 5)

```
Read research/PROGRAM.md (especially WS-15), the bot audit in
research/reports/00-audit.md, and research/reports/03-synthesis.md. Keep the existing
bot infrastructure (Alpaca paper accounts, decision logs, fill grading, stops,
pg_cron timing) and rebuild the strategies as a portfolio layer on the approved score.
Pre-register the strategies and tournament rules in research/registry/ws_15.yaml,
include SPY buy-and-hold and equal-weight benchmark bots, and backtest with costs
calibrated from our graded fills and with delisted names before anything replaces a
live strategy. Paper trading only. Use writing-plans, test-driven-development,
engineering:code-review and engineering:deploy-checklist (with rollback steps) before
any live switch. Ask me before switching any live bot.
```

### 11.6 Platform cleanup session (Phase 6)

```
Read research/PROGRAM.md (especially WS-16) and the feature usage audit in
research/reports/00-audit.md. Act only on the items I have marked approved. Use
engineering:tech-debt and engineering:architecture to plan, test-driven-development for
every change, engineering:code-review on each PR, and verification-before-completion
before claiming done. Rewrite the methodology page with engineering:documentation and
writing-skills:plain-language. Stay within free tiers. Report before/after timings and
line counts.
```

---

## 12. Definition of done for the whole program

- A Factor Lab that any future idea can be tested in within a day, with the protocol enforced in code.
- A findings report for every workstream, including every rejected idea, each reviewed by the red team.
- A screener whose 0–100 score is calibrated to measured, out-of-sample forward returns in both universes (or honestly scoped to the one where it works), still explains itself factor by factor, and still warns users when the evidence is weak.
- Bots that are simple, backtested portfolio rules on that score, benchmarked against SPY on paper, with honest live tracking.
- A smaller codebase: unused features removed with Delta's approval, one shared factor package, faster pages, tests green, still on free tiers.
- A methodology write-up that tells users plainly what the platform can and can't do.

**Where each point stands (added 30 Dec 2026)**: `research/reports/03-closing.md`, Section 12. The Factor Lab is met. The findings reports are met for the three workstreams that ran, and no longer asked for the rest, since the search is closed (ruling F3). The other four are not met.
