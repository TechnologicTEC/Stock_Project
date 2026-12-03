# Stock_Project: Signal Research & Platform Rebuild Program

> **How to use this file (for Delta):** commit it to the repo as `research/PROGRAM.md`. Every Claude Code session in this program starts by reading it. Section 11 has the kickoff prompts to paste into each session. Run Phase 0 and Phase 1 first, in one lead session. Only after their gates pass, open the parallel workstream sessions.

---

## 1. Your role and mission

You are a senior quantitative researcher and senior software engineer working with Delta (Tane), who designs and directs this platform. Delta makes the design decisions. You propose, build, measure, and report honestly.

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
- About 17,100 lines of engine code across 63 modules, 14 data-source clients, and 1,723 tests on `main` with external calls mocked (counted 3 Dec 2026; the number moves with every merge).
- **Screener:** explainable six-factor score (valuation, growth, profitability, momentum, sentiment, analyst) mapped to Strong Buy … Strong Sell, with per-factor reasons and sector-adjusted thresholds.
- **Weekly live-scored leaderboard of about 900 stocks** (S&P 500 plus S&P 400 mid caps), with its own measured track record. Stocks with stale prices (over 14 days old, e.g. after a merger) are named and held out, not scored on old data.
- **Point-in-time history:** every historical score is rebuilt from raw SEC XBRL filings by filing date, not later revised figures.
- **Monthly automatic validation:** 499-name S&P 500 universe, 30,027 point-in-time reconstructions over five years. IC steady at about +0.05, positive on about 70% of dates, but t = 2.05 against a bar of 2.09, so the app labels it "not statistically significant". About two-thirds stock selection, one-third sector tilt.
- **Mid caps did not replicate:** the same test on the S&P 400 gave IC +0.015 (t = 0.72). Reported as a failure. Phase 0 reproduced that figure as stored and found its cause was the universe (today's index list, which leaves out the companies that left), not the market.
- **Valuation alone** clears its stricter bar (t = 3.12), but over the same years as before, so it is a re-measurement, not a replication. Weights were not changed. Phase 0 reproduced 3.12 as stored; with the survivorship and market-cap errors fixed it is t = 1.05.
- **Two pre-registered improvements** were tested against a 2016–2021 holdout. Both failed, one significantly. Results kept.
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
3. **Count every test.** Each signal variant, horizon, universe and parameter you try is a test. Log it, including the ones you abandon. Multiple-testing corrections (Section 6) use the full count.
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
- **One period is still untouched for the existing score.** The 2016–2021 years have not been looked at. An earlier draft of this file said they had been looked at twice; nothing in the repo supports that, and the experiment log says the holdout was never touched. They are kept for one pre-registered test of the existing score (WS00-H2016, in the Phase 0 audit). The recent five years are re-measured monthly. So for the *existing* factors the clean tests left are that one test and live forward data. For *new* features, all periods are fresh, so a proper lockbox can still be set (Section 6.3).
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

### Phase 0: Audit and baseline autopsy

Deliver `research/reports/00-audit.md` containing:

1. **Data audit.** For each of the 14 clients: what it provides, history depth, point-in-time or not, rate limits, failure modes, and coverage %. Confirm or rule out survivorship in both universes. Confirm how sectors are assigned historically and how many historical scores were affected by blank sectors. Establish exactly how far back usable point-in-time XBRL history goes.
2. **Baseline autopsy of the six-factor score** (WS-00, Section 7).
3. **Feature usage audit.** Using database records, logs, job history and code references, produce a table: feature, evidence of use (counts, last used), maintenance cost (lines, tests, external dependencies, failure history), value to the core purpose, and a recommendation: KEEP / MERGE / SIMPLIFY / CUT / MEASURE-FIRST. Do **not** delete anything in Phase 0. Delta decides.
4. **Bot audit.** For each of the five bots, using its decision log, Alpaca fills and execution grades: strategy logic, every trade and refused trade, realised return vs SPY over the same dates, volatility, max drawdown, turnover, cost drag, and whether any decision used information not available at the time. Then **backtest each strategy as-is over the full point-in-time history** to get the long record three months can't give, and say whether its live results so far sit inside the backtest's expected range.
5. **Start collecting what can't be backfilled.** On free tiers, some data can't be rebuilt later: analyst targets and recommendation snapshots, news headlines, short interest snapshots, our own daily scores and factor values. Propose (and on Delta's approval, add) a daily `pg_cron`-triggered snapshot job that appends these to an immutable, timestamped store, using the same on-the-minute scheduling as the existing jobs. Every week it runs is future point-in-time research data.

### Phase 1: Build the Factor Lab

Build under `research/lab/`. It is the one shared tool every workstream uses.

- **Storage:** Parquet files queried with DuckDB (or Polars). Keep research data out of the production Postgres and within free-tier limits.
- **Universe table:** `(date, cik, ticker, universe [SP500 | SP400], in_universe, sector, industry, market_cap, adv_dollar, price_stale)` with historical membership and delisted names. Key on SEC CIK, not ticker, because tickers get reused. Apply the same 14-day stale-price hold-out rule the leaderboard uses.
- **Prices and returns:** daily adjusted prices, including delisted names and their final return. Forward excess returns at 21, 63, 126 and 252 trading days, relative to (a) the equal-weighted universe and (b) the stock's sector.
- **Fundamentals:** reuse the existing SEC XBRL point-in-time pipeline, keyed by acceptance timestamp.
- **Feature interface:** each feature is a pure function `compute(panel, as_of) -> Series[cik -> value]` with metadata: `id`, `workstream`, `inputs`, `lag_rule`, `expected_sign`, `literature_ref`. These live in a shared package that production will import in Phase 4.
- **Evaluation harness:** `evaluate(feature_id, config) -> report` that produces every metric in Section 6.2 as a standard Markdown and JSON report with charts. It refuses to evaluate new features on lockbox dates unless run in `lockbox` mode by the lead with Delta's approval. It reuses (or replaces, with Delta's approval) the monthly validation's statistics so both agree.
- **Registry:** `research/registry/<workstream>.yaml` (one file per workstream to avoid merge conflicts; the lead compiles them). Each entry: `id`, `hypothesis`, `predicted_sign`, `horizon`, `universe`, `prior_evidence`, `status` (pre-registered / tested / exploratory / promoted / rejected / watchlist), `n_variants_tried`, `result_summary`, `report_path`.
- **Gate checks:** reproduce the monthly validation's numbers (IC about +0.05, t about 2.05 on S&P 500; +0.015, t about 0.72 on S&P 400) within noise, then show both on the survivorship-corrected universes. Write tests for the harness itself, including a planted-lookahead test (a feature built from future returns must trip an alarm).

**Price data with delisted stocks is the hardest free-tier gap.** yfinance generally lacks delisted tickers. Alpha Vantage `LISTING_STATUS` (state=delisted) already gives the list of delisted symbols with delisting dates in one call; what's missing is their price history. First test the connected sources (Financial Datasets `get_stock_prices`, FMP, Alpha Vantage) on a sample of delisted former S&P 500 and S&P 400 members, then look for other free routes (public historical-constituent lists, SEC filings for merger terms and final prices). If none is good enough, list paid options (for example Tiingo, EODHD, Nasdaq Data Link / Sharadar, Polygon/Massive, Financial Modeling Prep) with cost, history and delisting coverage, and let Delta decide. If we stay without delisted prices, measure and state the likely bias.

---

## 6. Evaluation protocol (frozen once Phase 1 ends)

Changes to this section after Phase 1 need Delta's written approval and a note in `research/CHANGELOG.md`.

### 6.1 Setup

- **Rebalance:** monthly, on the first trading day, using information available at the prior close.
- **Universes:** (U1) point-in-time S&P 500 members; (U2) point-in-time S&P 400 members. Report each separately. U2 is a **replication universe**: a factor that works in both is far more credible than one that works in one. A factor that works in only one must have a stated reason (for example analyst coverage is thinner in mid caps), pre-registered, not invented afterwards.
- **Horizons:** 1, 3, 6, 12 months. The 1-month horizon is primary because monthly sampling makes its observations non-overlapping.
- **Transforms:** cross-sectional rank or winsorised z-score per date. Report raw, sector-neutral, and size-neutral versions.

### 6.2 Metrics every report must include

1. Mean rank IC, its t-statistic (Newey-West standard errors with lag at least the overlap length), the effective number of independent observations, the Student's t critical value at those degrees of freedom, and the share of positive dates.
2. IC information ratio (mean IC / std IC), annualised.
3. Quintile forward excess returns, with a monotonicity check and top-minus-bottom spread.
4. **Long-only top-quintile excess return over the equal-weighted universe and over SPY**, because the bots are long-only.
5. IC decay across horizons (how fast the signal fades; this sets rebalance frequency).
6. Turnover of the top quintile and estimated cost drag (start at 10 bps per side for S&P 500 names and more for mid caps; refine using the bots' graded fills).
7. **Incremental value:** IC after regressing out existing and already-promoted features (or Fama-MacBeth with controls). A factor that only repeats momentum or valuation adds nothing.
8. **Stability:** results by sub-period (each 3-year block), by sector, by universe, and in up vs down markets.
9. Coverage % by date and sector, and the effect of missing-data handling.
10. Exposure to standard factors (market, size, value, profitability, investment, momentum from the Kenneth French Data Library), so we know whether the "alpha" is just a known factor.

### 6.3 Time splits

Rewritten on 3 Dec 2026 from what Phase 0 measured. The first version assumed usable point-in-time filings from about 2010. That was too early.

**What the history really is** (Phase 0 audit, Sections 3.4, 3.5 and 8):

- **Filings.** The share of names for which the engine can compute all three fundamental factors on 1 January: 37% in 2012, 59% in 2016, 71% in 2021, 79% in 2026. Valuation is the short one every year: the share-count tag is missing for 19% of names.
- **Prices.** The free price history starts on 4 January 2016. Twelve-month momentum therefore starts in January 2017.
- **Who was in the index.** Membership is rebuilt from the change log. Before 2021 there are no dated company lists to check a price series against, so identity rests on the change log alone.
- **So usable history runs from January 2016, not 2010,** and its first year has no momentum.

**The splits, by the rule this section always carried** ("if Phase 0 finds history is shorter, shift the boundaries proportionally and record the change"). The first plan gave discovery 108 months of 203 (53%), validation 48 (24%) and the lockbox 47 (23%). Applied to the 131 months from January 2016 to November 2026:

- **Discovery:** January 2016 to October 2021 (70 months). Free to explore for new features.
- **Validation:** November 2021 to May 2024 (31 months). Used to confirm discovery results, never to search.
- **Lockbox (new features only):** June 2024 to the latest complete month (30 months on 3 Dec 2026). **No one computes any new feature's result on these dates until Phase 3.** The harness enforces this. The existing monthly validation keeps running on the existing score as before, but must not be extended to report new candidate features.
- **Live forward:** the snapshot store, the weekly leaderboard and the bots are the only truly unseen data for the existing score. Use them as they accumulate.

**These dates are the proportional rule's answer, not yet a decision.** Delta confirms or changes them in Phase 1, before the protocol is frozen.

**Two things come first on the discovery years:**

- The one-time 2016–2021 test of the *existing* score (WS00-H2016) runs before any new feature is explored on those years. Until it has run, no score-versus-return number is computed before each index's stored window.
- From Phase 1 on, both indexes use one shared month-end calendar. The two stored windows (S&P 500 from 1 September 2021, S&P 400 from 28 July 2021) are used only to reproduce old results.

The lockbox is short, so its power is low. A candidate doesn't need to be significant in the lockbox alone. It must not reverse sign, and its lockbox IC must sit inside a range stated in advance from its validation IC.

### 6.4 Promotion thresholds

Two tiers, because prior evidence matters. All t-statistics are judged against Student's t at the effective degrees of freedom, as in principle 8.

- **Tier A, literature-backed** (published and replicated, for example in the Open Source Asset Pricing dataset): promote if it has the predicted sign in discovery and validation, clears the 5% two-sided critical value at its effective degrees of freedom on the 1-month horizon over discovery+validation, has positive incremental IC, does not reverse in U2, and survives Benjamini-Hochberg FDR at 10% across all tests in the program.
- **Tier B, novel** (our own idea, alternative data, LLM-derived): the same, but at the 0.5% two-sided critical value (in the spirit of Harvey, Liu & Zhu, 2016, who argue for about t ≥ 3.0 for new factors), and it must work in both U1 and U2 or have a pre-registered reason why not.
- Everything else is **rejected** or **watchlist** (promising, not proven; keep collecting live data).
- For any backtested strategy Sharpe ratio, also report the Deflated Sharpe Ratio (Bailey & López de Prado, 2014) using the number of strategies tried, and the Sharpe standard error the bots page already shows.

---

## 7. Research workstreams

Each workstream runs in its own session, git worktree and branch (`research/ws-XX-name`). It writes only inside `research/workstreams/ws-XX/`, its own registry file, and its findings report. Shared lab code changes go through the lead.

All workstreams carry equal weight; none is a priority over another. Hypothesis lists below are starting points, not limits. Each workstream should also **brainstorm at least 10 more ideas of its own**, pre-register the best ones, and record why the rest weren't tested. Citations are pointers; verify each before relying on it.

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
- Keep the test suite (1,723 tests on `main` on 3 Dec 2026, minus tests for removed features) green; follow TDD for every change.

### WS-17: Literature map (can run in claude.ai deep research, in parallel)
- For each workstream, a short literature review: key papers, effect sizes, whether the effect survived out of sample and post-publication, and whether it differs between large and mid caps.
- Use the Open Source Asset Pricing project (Chen & Zimmermann) as the master list of published predictors with replication code and monthly long-short returns.
- Output feeds the "prior evidence" field in each registry entry and the Tier A / Tier B decision.

### Red team (runs throughout, separate sessions)
A reviewer that has not seen the work being produced. For every findings report it checks: lookahead (timestamps, restated data, sector labels, index membership), survivorship, data snooping (how many variants were really tried?), the effective-sample and t-distribution handling, coverage gaps (especially sectors) that bias the result, U1/U2 consistency, and whether the conclusion is stronger than the evidence. It writes `research/reviews/ws-XX-review.md`. A workstream's results can't be promoted until its review is resolved.

---

## 8. Findings report template

Every workstream submits `research/findings/ws-XX.md` in exactly this shape so the synthesis can compare like with like:

```
# WS-XX: <name> — Findings

## Bottom line (3–5 sentences)
What works, what doesn't, how confident we are, what to do about it.

## Hypotheses tested
| ID | Hypothesis | Pred. sign | Tier | Variants tried | IC 1m (U1) | t / df (U1) | IC 1m (U2) | t / df (U2) | Incremental IC | Sector-neutral IC | Verdict |

## What worked (promote / watchlist)
Per factor: definition, data source, lag rule, metrics table, stability charts, cost drag, correlation with existing factors.

## What didn't work (rejected)
Per factor: same metrics, plus a short note on why we think it failed.

## Data
Sources used, history, coverage, free or paid, gaps, and what more data would settle the open questions.

## Ideas not tested and why

## Risks to these conclusions
Known biases, low power, anything the red team should look at hard.

## Recommendation for production
Which features to add, drop or change in the screener and bots, with expected effect and uncertainty.
```

---

## 9. Orchestration rules for multi-session work

- **Lead session** (use the strongest model available, for example Claude Fable 5.2 for design, synthesis and red-team work) owns `research/PROGRAM.md`, `research/lab/`, the compiled registry, the protocol, the lockbox, and all merges.
- **Workstream sessions** each get a git worktree and branch. They may add features under `research/lab/features/ws-XX/` and analysis under `research/workstreams/ws-XX/`. They may not edit the harness, the protocol, or another workstream's files. If they need a harness change, they write a request in `research/requests/`.
- **Shared data:** raw downloads are cached once under `research/data/raw/<source>/` with a manifest (source, date pulled, query, row count). Workstreams read from the cache and add new sources through the lead's client layer so everyone benefits.
- **Use subagents inside a session** for independent sub-tasks (for example one subagent per hypothesis family, or one to verify citations), following the `dispatching-parallel-agents` and `subagent-driven-development` skills.
- **Progress log:** each session appends to `research/LOG.md`: date, workstream, what was done, what's next, blockers. Keep entries short.
- **Secrets:** never commit API keys. Use the existing secrets pattern. The `.env` leak lesson applies.
- **Free tiers first:** respect rate limits; cache everything; never re-download what's cached; spread large SEC pulls over time within EDGAR's fair-access limits. Report paid-data options with prices for Delta rather than signing up for anything.
- **Don't disturb live systems:** research jobs must not share the production database's free-tier quotas in a way that could slow or break the live app, the bots or the scheduled jobs.

### Useful libraries (verify current versions before adding)
`duckdb`, `polars` or `pandas`, `pyarrow`, `statsmodels` (Newey-West), `scipy`, `alphalens-reloaded` (factor tear sheets), `empyrical-reloaded`, `lightgbm`, `shap`, `edgartools` (SEC filings, Form 4, 13F), `fredapi`, `pandas-market-calendars`, `matplotlib` or `plotly` for charts.

---

## 9A. Tools: skills, plugins and connectors

These are installed on Delta's account. At the start of every session, run `/mcp` and check the skills list to confirm what this session can actually see. If a connector is missing in Claude Code, say so and fall back to the platform's own API clients. Don't guess at tool names.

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
| WS-17 and every workstream's lit review | `deep-research`, `exa:search`, `exa:exa-agent` | Finding the papers and data sources for an area |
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

- **GitHub plugin / connector:** branches and pull requests for each workstream, PR reviews, and checking scheduled job runs. The YAML registry in the repo stays the source of truth; GitHub issues may mirror it but don't replace it.
- **Exa:** finding papers, datasets and data providers. Search results are leads, not evidence. Read the source.
- **Research Desk:** see the skills table above.
- **browser-use:** only for public pages with no API that a workstream truly needs (for example historical index-change announcements). Check the site's terms first, never sign in on Delta's behalf, never get around a paywall or a block, and cache what you read with the URL and date.

### 9A.3 Data connectors (MCP)

Delta has three market-data connectors and GitHub connected. They are useful, but they come with three hard rules:

1. **Rate limits are tight on free keys.** The Alpha Vantage free key allows **25 requests per day and about 1 per second** (confirmed from its own rate-limit message). FMP and Financial Datasets have plan limits too, and some Financial Datasets endpoints (KPI guidance) cost 2 to 8 standard calls each. Check each provider's limits in Phase 0, write them into `research/data/LIMITS.md`, and plan pulls to fit. Ask Delta before any call that uses paid credits.
2. **Connectors are for exploring and checking, not for building the research panel.** In a session, use them to look at what a source offers, spot-check our own data, and pull single bulk lists. Any data that feeds a backtest must be fetched by code through the platform's client layer into `research/data/raw/` with a manifest, so the result can be rerun. A number seen only in a chat tool call is not research data.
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

```
Read research/PROGRAM.md in full, then research/reports/00-audit.md and the lab's
README. You are the session for WS-XX: <name>.

Work in a git worktree on branch research/ws-XX-<name>. Write only inside the paths
Section 9 allows for your workstream.

0. Run /mcp and check the skills list. Use the tools Section 9A assigns to your
   workstream, including the data connectors in its table, within the limits in
   research/data/LIMITS.md. Connectors are for exploring and spot-checking; data
   that feeds a backtest goes through the client layer into the cache.
1. Read the WS-17 literature notes for your area if they exist. If not, use
   exa:search or deep-research to find the key papers, and research-desk:research-litnote
   to write a note on each.
2. Brainstorm (superpowers:brainstorming): take the starting hypotheses in Section 7
   and add at least 10 of your own. Use superpowers:dispatching-parallel-agents to
   explore hypothesis families in parallel if useful. Use the evaluate-factor skill
   if it exists.
3. Pre-register the ones worth testing in research/registry/ws-XX.yaml BEFORE
   computing any result. Record every variant you try.
4. Build features through the lab's feature interface and evaluate them only with the
   harness, on discovery and validation dates, in both the S&P 500 and S&P 400
   universes. Never touch the lockbox.
5. Write research/findings/ws-XX.md in the Section 8 template. Include the failures.
   Run research-desk:citation-check on it and verification-before-completion on
   every number before you hand it over.
6. Append a short entry to research/LOG.md and open a PR for your branch with the
   GitHub tools.

If you need data we don't have, check if it is free and point-in-time. If it costs
money, stop and list the options and prices for me. If you need a harness change,
write a request in research/requests/ instead of editing the harness.
```

### 11.3 Red-team session

```
Read research/PROGRAM.md, Sections 3, 4 and 6 especially. You are the red team. You
did not produce the work you are reviewing.

Review research/findings/ws-XX.md and the code and registry behind it. Try to break
every positive result: check timestamps and lag rules, restated data, historical
sector and index membership, sector coverage, delisted coverage, how many variants
were really tried, the effective-sample and Student's t handling, S&P 500 vs S&P 400
consistency, and whether conclusions outrun the evidence. Rerun the key numbers
yourself from the harness.

Use research-desk:paper-critique on the report, writing-quality:claim-boundary-checker
to separate supported from unsupported claims, research-desk:citation-check on the
references, and engineering:code-review on the feature code. Spot-check a sample of
the workstream's data against a second source (SEC EDGAR or one of the data
connectors), within the limits in research/data/LIMITS.md.

Write research/reviews/ws-XX-review.md with each issue, its severity, and what would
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
Pre-register the strategies and tournament rules in research/registry/ws-15.yaml,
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
