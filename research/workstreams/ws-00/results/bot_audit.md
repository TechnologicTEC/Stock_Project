# Bot audit and backtests (Phase 0, Step 6, WS00-BT)

Measured 3 Dec 2026. Read-only throughout: no order was placed, changed or
cancelled, and no `bot_config` row was touched. Registered in
`research/registry/ws-00.yaml` before any number below was computed.

## Bottom line

- **All five bots trail SPY after three months.** SPY returned -3.41% with
  dividends over the same 65 sessions. The bots: golden cross -3.00%, Strong Buy
  -5.98%, top decile -6.52%, top 15 -13.43%, creator -14.46%.
- **Golden cross has never traded.** It shares one Alpaca account with the SPY
  test harness. That account's only order is the harness's $10,000 SPY buy on
  1 Sep. So "golden cross is level with SPY" is true by construction: it is SPY.
- **Fills cost more than a backtest would assume.** Against the official opening
  price, the 224 orders queued for the open cost 17.9 basis points on average
  (median 2.0). Orders that filled more than a minute after the bell cost 32.
- **The simulator reproduces the live bots.** It calls the real strategy and
  order code. Every replayed live run matches the journal for all five bots,
  bar one launch-day order made under an older rule.
- **The corrections matter as much for the bots as for the score.** On the
  platform's own scores the three score bots backtest at 17% to 26% a year. On
  corrected scores and true index members they backtest at 6% to 19%, against
  SPY's 13.4%. The correction takes off 8.6 points a year on average.
- **Nothing here is distinguishable from luck.** The best Deflated Sharpe Ratio
  on corrected scores is 0.18; the bar is 0.95. Every Sharpe ratio carries an
  error of +-0.46 over this window.
- **Top 15's live result is outside its backtest's range.** Its -10.0 points
  against SPY is worse than 99% of same-length stretches in the backtest. The
  other bots are inside their ranges.

These are four-factor backtests of six-factor bots. They are a proxy.

## A. Live audit

Window: funded 31 Aug 2026, last settled session 1 Dec 2026, 65 sessions.
Source: Alpaca's own orders, official daily equity and cash ledger for each
paper account (`pull_bot_accounts.py`, `pull_bot_ledger.py`), and the journal.

### Results

| Bot | Return | Against SPY (-3.41%) | Largest fall | Volatility a year | Sharpe (+- error) | Fills | Turnover |
|---|---|---|---|---|---|---|---|
| Golden cross | -3.00% | +0.41 | -11.5% | 19.8% | -0.51 (+-1.98) | 1 | 1.0x |
| Strong Buy | -5.98% | -2.57 | -14.7% | 22.4% | -0.97 (+-1.99) | 50 | 1.7x |
| Top decile | -6.52% | -3.11 | -13.7% | 20.4% | -1.20 (+-1.99) | 179 | 3.4x |
| Top 15 | -13.43% | -10.02 | -24.5% | 33.9% | -1.51 (+-1.99) | 53 | 2.5x |
| Creator | -14.46% | -11.05 | -28.6% | 44.6% | -1.15 (+-1.99) | 15 | 2.4x |

Turnover is dollars traded over average equity, for the three months.

### How SPY is drawn

| SPY line | Return | Note |
|---|---|---|
| Total return, same sessions | -3.41% | The fair comparison. Used above. |
| Price only, same sessions | -3.65% | Dividends are worth 0.24 points here. |
| The bot page's line | -2.98% | Starts at the 1 Sep close, price only. |
| The SPY account itself | -3.00% | Bought at the 1 Sep open; received no dividend. |

The page's line starts a day later than the money arrived and leaves out
dividends. The effect is up to 0.7 points on a bot's gap to SPY. No bot's
standing changes.

### Golden cross is the SPY harness

- `golden_cross` and `spy_harness` open the same Alpaca account (the two key
  names hold the same key).
- The account has one order: `spy_harness-2026-09-01-SPY-buy`, $10,000,
  filled 1 Sep. The journal row was later filed under golden cross.
- Since then golden cross has logged 126 "nothing to do" rows. The 50-day
  average has been above the 200-day at every run, so its own rule has never
  had to act.
- It holds 100% SPY, not the 95% the sizing rule gives, because it inherited
  the position and its rule leaves a held position alone.
- The account's ledger shows the funding and a one-cent fee. No SPY dividend
  was paid in, though SPY went ex-dividend in the window.
- **Checked again on 3 Dec (decision 8 of the owner's review).** Alpaca's list has
  the SPY dividend as ex-date 18 Sep, payable 30 Oct, $1.888834 a share. On
  the 13.125418 shares held that is $24.79. It had not been paid 34 days
  after the payable date. The three stock bots were paid 25 dividends
  ($37.92) in the same window, so Alpaca's paper accounts do credit
  dividends; SPY's is the one that is missing.
  (`dividend_credit_check.py` -> `dividend_credit_check.json`.)
- **Decided 3 Dec:** the account is left as it is. Golden cross's live result
  is not counted until its first own trade.

### Cost of fills against the official open

298 orders filled. 224 were placed while the market was closed and are graded
against that session's opening price. 74 were placed during market hours
(launch day and manual runs) and are not graded against the open.

| Group | Fills | Mean | Median | Dollar-weighted | Within 1 basis point |
|---|---|---|---|---|---|
| All queued for the open | 224 | +17.9 | +2.0 | +16.7 | 21% |
| Filled inside the first minute | 127 | +7.2 | 0.0 | +9.0 | 35% |
| Filled later than a minute | 97 | +32.0 | +26.5 | +21.4 | 1% |
| Buys | 119 | +22.5 | +2.4 | +14.8 | 23% |
| Sells | 105 | +12.8 | 0.0 | +20.1 | 18% |

Basis points; positive is worse for the bot. Total cost $131.76.

| Bot | Graded fills | Mean cost | Cost in dollars |
|---|---|---|---|
| Top 15 | 38 | +6.3 | $11.33 |
| Creator | 13 | +14.6 | $37.13 |
| Top decile | 129 | +17.9 | $45.48 |
| Strong Buy | 43 | +29.8 | $39.53 |

7 fills were outside the day's traded range. The paper broker has no opening
auction: it fills from live prices after the bell, sometimes minutes later.

Prediction 1 said "a few basis points, creator worst". Not what was found: the
mean is larger and Strong Buy's is the highest.

### Decisions

| Bot | Runs | Filled | Refused for cash | Waiting on an unfilled order | Launch-day errors | Launch-day cancellations |
|---|---|---|---|---|---|---|
| Golden cross | 131 | 1 | 0 | 4 | 0 | 0 |
| Top 15 | 129 | 53 | 1 | 0 | 24 | 15 |
| Strong Buy | 129 | 50 | 0 | 28 | 14 | 8 |
| Creator | 130 | 15 | 139 | 4 | 0 | 0 |
| Top decile | 130 | 179 | 0 | 0 | 84 | 50 |

Runs are counted to the morning of 2 Dec (the journal copy). Every order error
(122) and cancellation (73) is from launch day, 1 Sep. None since. The creator bot's 139 cash refusals are all from September and October,
before it moved from four slots to eight.

### Did any decision use information from the future?

A live run reads whatever is in the database at that moment, so it cannot see
the future. What was checked:

- All 298 fills are timed after their order was created.
- For each of the creator bot's 10 buys, every mention it could count had been
  extracted before the buy. None was published earlier but still unread.
- Videos become known a median 4.6 hours after they are published; 16 of 70
  took over a day.
- December's rebalance (1 Dec) read leaderboards written on 28 and 29 Nov.
  Earlier weeks' leaderboards were overwritten and cannot be checked.

The look-ahead that matters is not in the live bots. It is in the score's
history (today's index lists, and market cap before a split), which is what
the backtests below correct.

### Found on the way

- On 30 Nov, the day of SanDisk's 8-for-1 split, the equity the bots read at
  run time was low by 3.8% (top 15), 1.8% (Strong Buy) and 1.1% (top decile).
  The official daily record for that day is right, and no order was sized on
  the low figure.
- Dividends paid into the accounts: top 15 $15.48, Strong Buy $7.48, top
  decile $14.96, creator $0, the SPY account $0.

## B. The simulator, and its check

`research/lab0/bot_sim.py` calls the real `strategies.build`,
`strategies.notes`, `executor.plan`, `executor.cushion_for`, `executor.fund`
and `risk.check_order`. Only the broker (orders fill at the next open) and the
journal (a list in the shape the strategies read back) are simulated.

The bot code changed 59 times between 1 Sep and 3 Nov, so today's code is not
expected to reproduce runs made under older rules. The check is made where
today's rules applied and the inputs could be rebuilt.

**Rebuild check.** Positions and cash rebuilt from Alpaca's fills and ledger
equal each account as read, to within 3 cents, with no name differing.

**Decision check.** Tolerance: the same orders by name and side, each buy
within $1.00 or 0.1%.

| Bot | Runs replayed | Matching | Live orders in them | Largest dollar gap |
|---|---|---|---|---|
| Golden cross (since 1 Sep) | 131 | 130 | 1 | n/a |
| Top 15 (29 Nov to 2 Dec) | 6 | 6 | 11 | $0.28 |
| Strong Buy (29 Nov to 2 Dec) | 6 | 6 | 2 | $0.00 |
| Top decile (29 Nov to 2 Dec) | 6 | 6 | 40 | $0.09 |
| Creator (4 Nov to 2 Dec) | 42 | 42 | 0 | n/a |

No run was left unreplayed. The one miss is the harness's launch-day order,
placed at 100% of the account before the 95% rule existed. The window for the
score bots is short because only the leaderboards of 28-29 Nov survive; it
does include December's rebalance.

**Path check.** From each account's real state on 4 Nov, simulated to 1 Dec,
against Alpaca's official daily equity. Tolerance: median gap 0.10%, largest
0.50%.

| Bot | Sessions | Median gap | Largest gap | Result |
|---|---|---|---|---|
| Golden cross | 19 | 0.000% | 0.000% | inside |
| Top 15 | 19 | 0.000% | +0.160% | inside |
| Top decile | 19 | 0.000% | +0.271% | inside |
| Strong Buy | 2 | 0.027% | +0.027% | inside (only 2 sessions) |

The largest gaps are on 1 Dec, when the rebalance filled: the simulation fills
at the open with no cost. In this multi-day replay one small top-up differs
(ADI instead of ARW), because it values holdings at the prior close and the
live run saw pre-market prices; the single-run check, which uses pre-market
prices, gets all 11 orders.

Two faults in my own rebuild were found and fixed before these numbers: an
order placed by the run itself was read as already waiting, and holdings had
to be valued at the last trade before the run.

## C. Backtests

### Golden cross, 1993 to 2026

SPY from yfinance, 29 Jan 1993 to 2 Dec 2026 (8,519 sessions). The first
decision is 11 Nov 1993. The bot's own signal, decided after each close, filled
at the next open, 95% invested, total return, 10 basis points a side.

| | Golden cross | SPY held |
|---|---|---|
| Growth a year | 9.21% | 10.68% |
| $10,000 becomes | $184,149 | $286,260 |
| Volatility a year | 13.1% | 18.7% |
| Sharpe (+- error) | 0.74 (+-0.17) | 0.64 |
| Largest fall | -32.3% | -55.2% |
| Round trips | 16 | 0 |
| Share of days invested | 76% | 100% |

| Decade | Golden cross a year | SPY a year |
|---|---|---|
| 1990s (from 1993) | 17.9% | 22.9% |
| 2000s | 6.1% | -0.9% |
| 2010s | 7.6% | 13.3% |
| 2020s | 8.5% | 14.2% |

- Cost: 0.10 points a year at 10 basis points (9.31% at zero cost, 9.11% at 20).
- The chance its true Sharpe over SPY is positive: 16%.
- It gave up growth in three decades of four and paid for itself in one, the
  2000s. Prediction 2 held: lower growth, smaller falls, rare trades.
- yfinance's close agrees with Alpaca's within 0.19% on all 1,634 shared dates.

### Top 15, Strong Buy, top decile: Oct 2021 to Jul 2026

58 monthly runs (entries 1 Oct 2021 to 1 Jul 2026), valued to 31 Jul 2026, on
rebuilt four-factor scores. No date before either index's stored window.
16 runs, all shown. 10 basis points a side. SPY over the same dates: 13.4% a
year, Sharpe 0.81, largest fall -24%.

"Platform" is today's index list and the engine's score. "Corrected" is members
on the date and the score with market cap corrected.

| Strategy | Scores | Universe | Growth a year | Over SPY | Over the equal-weight universe | Sharpe | Largest fall | Deflated Sharpe |
|---|---|---|---|---|---|---|---|---|
| Top 15 | platform | S&P 500 | 23.8% | +10.4 | +9.1 | 0.99 | -27% | 0.42 |
| Top 15 | platform | merged | 25.6% | +12.2 | +10.7 | 1.04 | -32% | 0.46 |
| Top 15 | corrected | S&P 500 | 8.5% | -4.9 | -1.3 | 0.50 | -24% | 0.01 |
| Top 15 | corrected | merged | 18.9% | +5.5 | +9.5 | 0.90 | -25% | 0.18 |
| Strong Buy | platform | S&P 500 | 24.3% | +10.9 | +9.6 | 0.98 | -27% | 0.40 |
| Strong Buy | platform | merged | 19.0% | +5.6 | +4.1 | 0.82 | -29% | 0.19 |
| Strong Buy | corrected | S&P 500 | 16.1% | +2.7 | +6.3 | 0.84 | -23% | 0.10 |
| Strong Buy | corrected | merged | 14.8% | +1.4 | +5.4 | 0.75 | -24% | 0.07 |
| Top decile | platform | S&P 500 | 25.7% | +12.3 | +11.0 | 1.35 | -20% | 0.88 |
| Top decile | platform | merged | 24.0% | +10.6 | +9.1 | 1.16 | -23% | 0.61 |
| Top decile | corrected | S&P 500 | 16.0% | +2.6 | +6.2 | 0.95 | -19% | 0.12 |
| Top decile | corrected | merged | 16.0% | +2.6 | +6.6 | 0.87 | -21% | 0.10 |
| Strong Buy, matched cut-off | platform | S&P 500 | 17.2% | +3.8 | +2.5 | 0.77 | -26% | 0.12 |
| Strong Buy, matched cut-off | platform | merged | 20.4% | +7.0 | +5.5 | 0.87 | -29% | 0.24 |
| Strong Buy, matched cut-off | corrected | S&P 500 | 5.9% | -7.5 | -3.9 | 0.46 | -16% | 0.00 |
| Strong Buy, matched cut-off | corrected | merged | 14.7% | +1.3 | +5.3 | 0.76 | -24% | 0.07 |

Every Sharpe ratio here has an error of +-0.46.

What the table says:

- **Corrected is lower than platform in all 8 pairs,** by 4.2 to 15.3 points a
  year, 8.6 on average. Prediction 3 held.
- **The universe itself shows the bias.** Today's S&P 500 list at equal weight
  grew 14.7% a year; the true members on each date grew 9.8%.
- **On corrected scores, 6 of 8 runs are above SPY,** by 1.3 to 5.5 points, and
  2 are below, by 4.9 and 7.5. With an error of +-0.46 on each Sharpe ratio
  that is not a finding.
- **No run clears the bar.** The Deflated Sharpe Ratio allows for 16 runs having
  been tried. The best of 16 worthless runs would be expected to show a Sharpe
  over SPY of 0.83. The highest figure is 0.88 of a needed 0.95, on the
  uncorrected scores; the highest corrected one is 0.18.
- **Cost is small beside the rest:** 0.13% to 0.49% of equity a year at 10
  basis points. At the measured 17 it takes a further 0.1 to 0.4 points.
- **The matched cut-off.** 75 on six factors picks 11 of 500 names on the live
  leaderboard; 75 on four factors picks 45. Matching the rank share puts the
  four-factor entry at 82.7 and exit at 74.7 (82.1 and 74.6 merged).

Data notes: no run stopped for missing data. One order in 16 runs was cancelled
for want of a price. Between 2 and 5 holdings per corrected run stopped trading
while held and were turned into cash at their last price; none in the platform
runs, which cannot hold a name that later left the index.

Limits: four factors, not six. Strong Buy acts once a month here; the live bot
checks weekly scores twice a day. Strong Buy has had 30 slots only since 27 Oct
2026. The ranking rule is a little stricter than live (see the change log).

### Creator conviction, Jul to Dec 2026

Today's rules over the mention history that exists, each mention dated by when
the scan had extracted it. 10 Jul to 1 Dec 2026: 101 sessions, 205 runs.

| | Creator backtest | SPY |
|---|---|---|
| Return | -10.8% | -1.9% |
| Largest fall | -24.3% | |
| Buys, sells | 13, 9 | |

One channel and five months. This says nothing about whether mentions predict
returns. That is WS-10's question. Prediction 5 held.

### Do the live results sit inside the backtests' ranges?

Each bot's live return over SPY, placed among the backtest's returns over SPY
on every stretch of the same 64 sessions. "Inside" is between the 5th and 95th
percentile. For the score bots the comparison is the merged, platform-score
run, because that is what they trade.

| Bot | Live, over SPY | Backtest 5th | Median | 95th | Live sits at | Result |
|---|---|---|---|---|---|---|
| Golden cross | +0.4 | -9.0 | -0.2 | +7.9 | 87% | inside |
| Strong Buy | -2.6 | -7.7 | -0.1 | +17.8 | 34% | inside |
| Top decile | -3.1 | -4.7 | +2.2 | +10.3 | 9% | inside |
| Top 15 | -10.0 | -6.9 | +2.0 | +18.3 | 1% | **outside** |

Prediction 4 (all inside) is wrong for top 15. Against the corrected-score
backtests it sits at the 2% point, so the correction does not explain it.
Possible reasons, none tested here: the live bot uses six factors and the
backtest four; 15 names is a concentrated book; 6 of the 15 names it held on
2 Dec are mid caps, where the score showed less; or the backtest is still too
kind.

**Decided 3 Dec (decision 9 of the owner's review): Top 15 is left running.** Six
possible reasons are recorded before any is tested:

1. The live bot scores on six factors; the backtest on four.
2. Fifteen names is a concentrated book.
3. Six of the 15 names held on 2 Dec are mid caps, where the score showed
   less.
4. The backtest is still too kind.
5. The live bot and the backtest may not use the same universe (6 of 15 live
   holdings are mid caps). **Checked first, as soon as Phase 5 starts.**
6. A live bug before 29 Nov cannot be ruled out. The decision check covers
   29 Nov to 2 Dec only, because earlier leaderboards were overwritten.

The investigation is the first job of Phase 5.

Golden cross's "live" figure is SPY bought at one open against SPY from the
prior close. It is not a test of the rule.

## Predictions, as registered

| # | Prediction | Result |
|---|---|---|
| 1 | Fill cost a few basis points; creator worst | Wrong: mean 17.9, Strong Buy worst |
| 2 | Golden cross: lower growth than SPY, smaller falls, rare trades | Held |
| 3 | Corrected no better than platform; none clears 0.95 | Held |
| 4 | Every bot's live result inside its backtest range | Wrong for top 15 |
| 5 | Creator: too short to say anything | Held |

## Not done, or limited

- Full-history score-bot backtests wait for the one-time 2016-2021 test in
  Phase 1.
- The score bots' decision check covers four days of runs, because earlier
  leaderboards were overwritten. This is the gap Step 7's snapshot job closes.
- Strong Buy's path check covers 2 sessions for the same reason.
- The creator bot's replayed window (4 Nov to 2 Dec) contains no order, so its
  check shows the simulator agrees there was nothing to do, not that it sizes
  a creator buy correctly.
- Half days are treated as full days when deciding whether the market was open
  (one in the window, 27 Nov).
- The backtests use monthly scores. Nothing here tests a faster or slower
  rebalance.

## Where each number comes from

| File (under `research/workstreams/ws-00/`) | What |
|---|---|
| `pull_bot_accounts.py`, `pull_bot_ledger.py` | Read-only copies of each paper account |
| `bot_live_audit.py` -> `results/bot_live_audit.json` | Part A |
| `bot_decision_check.py` -> `results/bot_decision_check.json` | Part B, decisions |
| `bot_path_check.py` -> `results/bot_path_check.json` | Part B, path |
| `bt_golden_cross.py` -> `results/bt_golden_cross.json` | Golden cross backtest |
| `bt_score_bots.py` -> `results/bt_score_bots.json` | The 16 score-bot backtests |
| `bt_creator.py` -> `results/bt_creator.json` | Creator backtest |
| `research/lab0/bot_audit.py`, `bot_sim.py`, `perf.py` | The tested library code (55 tests) |
