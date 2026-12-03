"""
Step 6, part C: the golden cross strategy over SPY's full free history
(WS00-BT, registered before this ran).

A price rule, not a score result, so it is not limited to the stored window.

- Data: SPY daily bars from yfinance, as far back as it goes, saved under
  research/data/raw/yfinance/ with a manifest, and checked against Alpaca's
  SPY on the years both have.
- Signal: the bot's own. Each session, after the close, the real
  golden_cross.build (engine.backtest._signal_sma_cross on the closes of the
  last 420 calendar days, exactly the window the live prepare() reads) decides
  through research/lab0/bot_sim.decide. The order fills at the NEXT session's
  open.
- Size: the real sizing rule (95% of the account, one slot), HOLD sizing: bought
  when the cross turns on, left alone, sold in full when it turns off.
- Value: total return. Fills and marks use dividend-adjusted prices
  (open x adjusted close / close), so a held share earns its dividends. Cash
  earns nothing.
- Cost: 10 basis points a side, with 0 and 20 beside it.
- Beside it: SPY bought once and held, total return, over the same sessions.

Run from the repo root:
    python research/workstreams/ws-00/bt_golden_cross.py
Writes research/workstreams/ws-00/results/bt_golden_cross.json
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()

import json  # noqa: E402
from datetime import date, datetime, timedelta, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

import pandas as pd  # noqa: E402

from engine.bot import performance  # noqa: E402
from engine.bot.strategies import golden_cross  # noqa: E402
from research.lab0 import bot_audit, bot_sim, manifest, perf  # noqa: E402

RAW = Path(__file__).resolve().parents[2] / "data" / "raw"
OUT = Path(__file__).resolve().parent / "results" / "bt_golden_cross.json"
CONFIG = {"target_slots": 1, "max_position_pct": 1.0, "max_orders_per_run": 5}
START_CASH = 10_000.0
COSTS = (0.0, 10.0, 20.0)
LIVE_SESSIONS = 64            # daily returns in the live record (31 Aug to 1 Dec 2026)
LIVE_EXCESS = None            # filled from results/bot_live_audit.json


def spy_history() -> pd.DataFrame:
    """SPY bars from yfinance, pulled once and kept."""
    folder = RAW / "yfinance" / "SPY"
    if not (folder / "MANIFEST.json").is_file():
        import yfinance as yf

        pulled_at = datetime.now(timezone.utc)
        frame = yf.download("SPY", start="1990-01-01", auto_adjust=False, progress=False)
        if isinstance(frame.columns, pd.MultiIndex):
            frame.columns = frame.columns.get_level_values(0)
        rows = [{"date": d.date().isoformat(), "open": float(r["Open"]), "close": float(r["Close"]),
                 "adj_close": float(r["Adj Close"])} for d, r in frame.iterrows()]
        entry = manifest.write_rows(folder, "SPY", rows,
                                    query='yfinance.download("SPY", start="1990-01-01", auto_adjust=False)')
        manifest.record(folder, source="Yahoo Finance via yfinance (unofficial)", entries=[entry],
                        pulled_at=pulled_at)
    rows = manifest.read_rows(folder, "SPY")
    frame = pd.DataFrame(rows)
    frame["date"] = [date.fromisoformat(d) for d in frame["date"]]
    return frame.set_index("date").sort_index()


def check_against_alpaca(spy: pd.DataFrame) -> dict:
    """Close against Alpaca's split-adjusted close, and growth of the adjusted
    close against Alpaca's fully adjusted close, on the dates both have."""
    from engine import cache

    lo, hi = date(2020, 6, 1), date(2026, 11, 30)
    alpaca = {r["date"]: r["close"] for r in cache.get_price_history("SPY", "alpaca", lo, hi)}
    both = [d for d in spy.index if d in alpaca]
    gaps = [abs(spy.loc[d, "close"] / alpaca[d] - 1.0) for d in both]
    out = {"dates_in_both": len(both), "first": both[0].isoformat(), "last": both[-1].isoformat(),
           "largest_close_gap": max(gaps), "dates_over_10bp": sum(1 for g in gaps if g > 0.001)}
    path = RAW / "alpaca" / "all_adjusted" / "SPY.json"
    if path.is_file():
        full = {date.fromisoformat(d): c for d, c in json.loads(path.read_text(encoding="utf-8"))["rows"]}
        common = [d for d in both if d in full]
        a, b = common[0], common[-1]
        out["total_return_growth_yfinance"] = spy.loc[b, "adj_close"] / spy.loc[a, "adj_close"] - 1.0
        out["total_return_growth_alpaca"] = full[b] / full[a] - 1.0
        out["total_return_span"] = [a.isoformat(), b.isoformat()]
    else:
        out["total_return_check"] = "no Alpaca fully adjusted SPY series on disk"
    return out


def simulate(spy: pd.DataFrame, cost_bps: float) -> dict:
    days = list(spy.index)
    factor = spy["adj_close"] / spy["close"]
    adj_open, adj_close = spy["open"] * factor, spy["adj_close"]
    book = bot_sim.Book(cash=START_CASH)
    equity, invested, trades = {}, {}, []
    first = golden_cross.SLOW - 1                      # the first session with 200 closes
    for i in range(first, len(days)):
        today = days[i]
        if book.queued:                               # yesterday's order fills at today's open
            for f in book.fill_at_open({"SPY": float(adj_open.iloc[i])},
                                       when=datetime.combine(today, datetime.min.time()),
                                       cost_bps=cost_bps):
                trades.append({"session": today.isoformat(), **{k: f[k] for k in ("side", "dollars")}})
        marks = {"SPY": float(adj_close.iloc[i])}
        equity[today] = book.equity(marks)
        invested[today] = bool(book.qty)
        window = spy["close"][spy.index >= today - timedelta(days=golden_cross.LOOKBACK_DAYS)].iloc[: None]
        window = window[window.index <= today]
        run = bot_sim.decide(
            "golden_cross", today=today, now=datetime.combine(today, datetime.min.time()),
            config=CONFIG, cash=book.cash, positions=book.positions(marks),
            open_orders=book.open_orders(), extras={"closes": {"SPY": window}},
            journal_rows=[], run_id=f"bt-{today}")
        if run.error:
            raise RuntimeError(f"{today}: {run.error}")
        book.queue(run)
    return {"equity": equity, "invested": invested, "trades": trades, "cost_paid": book.cost_paid}


def describe(equity: dict, spy_total: dict) -> dict:
    days = sorted(equity)
    values = [equity[d] for d in days]
    bench = [spy_total[d] for d in days]
    rets = performance.daily_returns(values)
    bench_rets = performance.daily_returns(bench)
    excess = [a - b for a, b in zip(rets, bench_rets)]
    sharpe = performance.annualised_sharpe(values)
    return {
        "first_session": days[0].isoformat(), "last_session": days[-1].isoformat(),
        "sessions": len(days),
        "growth_per_year": perf.growth_per_year(values[0], values[-1], days[0], days[-1]),
        "spy_growth_per_year": perf.growth_per_year(bench[0], bench[-1], days[0], days[-1]),
        "annualised_volatility": bot_audit.annualised_volatility(values),
        "spy_annualised_volatility": bot_audit.annualised_volatility(bench),
        "sharpe": sharpe, "sharpe_se": performance.sharpe_stderr(len(rets), sharpe),
        "spy_sharpe": performance.annualised_sharpe(bench),
        "max_drawdown": performance.max_drawdown(values),
        "spy_max_drawdown": performance.max_drawdown(bench),
        "final_value_of_10000": values[-1], "spy_final_value_of_10000": bench[-1] / bench[0] * START_CASH,
        "chance_true_sharpe_over_spy_is_positive": perf.deflated_sharpe(
            excess, n_trials=1, variance_of_trials=0.0),
        "excess_sharpe_annualised": (perf.sharpe_per_period(excess) or 0.0) * 252 ** 0.5,
    }


def main() -> int:
    spy = spy_history()
    result = {"data": {"rows": len(spy), "first": spy.index[0].isoformat(),
                       "last": spy.index[-1].isoformat()},
              "against_alpaca": check_against_alpaca(spy), "runs": {}}
    live = json.loads((OUT.parent / "bot_live_audit.json").read_text(encoding="utf-8"))
    live_excess = live["strategies"]["golden_cross"]["returns"]["bot_minus_spy_total"]

    spy_total = {d: float(v) for d, v in spy["adj_close"].items()}
    for cost in COSTS:
        sim = simulate(spy, cost)
        days = sorted(sim["equity"])
        block = describe(sim["equity"], spy_total)
        years = (days[-1] - days[0]).days / 365.25
        buys = [t for t in sim["trades"] if t["side"] == "buy"]
        block.update({
            "cost_bps_per_side": cost, "round_trips": len(buys),
            "trades": len(sim["trades"]),
            "share_of_sessions_invested": sum(sim["invested"].values()) / len(days),
            "turnover_per_year": sum(t["dollars"] for t in sim["trades"])
            / (sum(sim["equity"].values()) / len(days)) / years,
            "cost_paid": sim["cost_paid"],
        })
        values = [sim["equity"][d] for d in days]
        bench = [spy_total[d] for d in days]
        windows = [a - b for a, b in zip(perf.rolling_growth(values, LIVE_SESSIONS),
                                         perf.rolling_growth(bench, LIVE_SESSIONS))]
        ordered = sorted(windows)
        block["rolling_excess_over_spy"] = {
            "window_sessions": LIVE_SESSIONS, "windows": len(windows),
            "p05": ordered[int(0.05 * len(ordered))], "median": ordered[len(ordered) // 2],
            "p95": ordered[int(0.95 * len(ordered))],
            "live_excess": live_excess, "live_percentile": perf.percentile_rank(live_excess, windows),
        }
        if cost == 10.0:
            block["trade_dates"] = [(t["session"], t["side"]) for t in sim["trades"]]
            # by decade, for stability
            by_decade = {}
            for lo in range(1990, 2030, 10):
                span = [d for d in days if lo <= d.year < lo + 10]
                if len(span) > 250:
                    by_decade[f"{lo}s"] = {
                        "strategy": perf.growth_per_year(sim["equity"][span[0]], sim["equity"][span[-1]], span[0], span[-1]),
                        "spy": perf.growth_per_year(spy_total[span[0]], spy_total[span[-1]], span[0], span[-1])}
            block["growth_per_year_by_decade"] = by_decade
        result["runs"][f"{cost:g}bp"] = block
        print(f"cost {cost:>4g}bp: {block['first_session']} to {block['last_session']}  "
              f"growth/yr {block['growth_per_year']:+.2%} (SPY {block['spy_growth_per_year']:+.2%})  "
              f"vol {block['annualised_volatility']:.1%} (SPY {block['spy_annualised_volatility']:.1%})  "
              f"Sharpe {block['sharpe']:.2f}+-{block['sharpe_se']:.2f} (SPY {block['spy_sharpe']:.2f})  "
              f"largest fall {block['max_drawdown']:.1%} (SPY {block['spy_max_drawdown']:.1%})  "
              f"round trips {block['round_trips']}  invested {block['share_of_sessions_invested']:.0%}")
    zero, ten = result["runs"]["0bp"], result["runs"]["10bp"]
    result["cost_drag_per_year_at_10bp"] = zero["growth_per_year"] - ten["growth_per_year"]
    OUT.write_text(json.dumps(result, indent=1, default=str), encoding="utf-8")
    r = ten["rolling_excess_over_spy"]
    print(f"against Alpaca: {result['against_alpaca']}")
    print(f"rolling {LIVE_SESSIONS}-session return over SPY (10bp): 5th {r['p05']:+.2%}, median "
          f"{r['median']:+.2%}, 95th {r['p95']:+.2%}; live {r['live_excess']:+.2%} sits at the "
          f"{r['live_percentile']:.0%} point")
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
