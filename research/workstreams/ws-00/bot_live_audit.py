"""
Step 6, part A: the live audit of the bots (WS00-BT, registered before this ran).

Reads the copy of each paper account made by pull_bot_accounts.py and the 2 Dec
copy of the journal. Fetches one thing: raw (as-traded) daily bars for the
symbols the bots filled, and SPY raw and fully adjusted, from Alpaca's market
data, cached beside the account copy. It places nothing and writes nothing to
production.

Per strategy it reports: decisions by status and rail; return against SPY over
the same sessions (four ways of drawing the SPY line, side by side); volatility,
largest fall, turnover; and the cost of every fill against that session's
official open.

Run from the repo root (after pull_bot_accounts.py):
    python research/workstreams/ws-00/bot_live_audit.py 2026-12-02
Writes research/workstreams/ws-00/results/bot_live_audit.json
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()

import json  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
from datetime import date, datetime  # noqa: E402
from pathlib import Path  # noqa: E402

from engine.bot import performance  # noqa: E402
from research.lab0 import bot_audit, manifest, past_prices  # noqa: E402

RAW = Path(__file__).resolve().parents[2] / "data" / "raw"
SNAPSHOT = RAW / "prod_snapshot" / "2026-12-02"
OUT = Path(__file__).resolve().parent / "results" / "bot_live_audit.json"
FUNDED = date(2026, 8, 31)       # the $10,000 journal entry (JNLC) on each account
OPEN_WINDOW_SECONDS = 60         # scripts/check_fills.py's rule for "an opening fill"
STRATEGIES = ["golden_cross", "composite_rebalance", "score_threshold",
              "creator_conviction", "top_decile_long"]


def _stamp(text: str | None) -> datetime | None:
    return datetime.fromisoformat(text) if text else None


def fetch_bars(symbols: list[str], folder: Path, start: date, end: date) -> dict:
    """{symbol: {date: {"open", "high", "low", "close"}}} of RAW daily bars."""
    from engine.bot import accounts

    cfg = manifest.read_rows(SNAPSHOT, "table.bot_config")
    prefix = next(c["key_env_prefix"] for c in cfg if c["strategy"] == "composite_rebalance")
    _trading, data = accounts.clients_for(prefix)

    def one(symbol: str):
        frame, _mode = past_prices.cached_bars(
            symbol, folder,
            lambda: (past_prices.plain_bars(symbol, start, end, data, adjustment="raw"), "raw"))
        return symbol, frame

    out = {}
    with ThreadPoolExecutor(max_workers=3) as pool:      # 3 stays under 200 calls a minute
        for symbol, frame in pool.map(one, symbols):
            out[symbol] = {row["date"]: row for row in _rows(folder, symbol)}
    return out


def _rows(folder: Path, symbol: str) -> list[dict]:
    path = folder / f"{past_prices.file_stem(symbol)}.json"
    rows = json.loads(path.read_text(encoding="utf-8"))["rows"]
    return [{**r, "date": date.fromisoformat(r["date"])} for r in rows]


def spy_adjusted(folder: Path, start: date, end: date) -> dict:
    from engine.bot import accounts

    cfg = manifest.read_rows(SNAPSHOT, "table.bot_config")
    prefix = next(c["key_env_prefix"] for c in cfg if c["strategy"] == "composite_rebalance")
    _trading, data = accounts.clients_for(prefix)
    past_prices.cached_bars(
        "SPY@all", folder,
        lambda: (past_prices.plain_bars("SPY", start, end, data, adjustment="all"), "all"))
    return {r["date"]: r["close"] for r in _rows(folder, "SPY@all")}


def main(pull_day: str) -> int:
    folder = RAW / "alpaca_bots" / pull_day
    sessions = [date.fromisoformat(r["session"]) for r in manifest.read_rows(folder, "calendar")]
    session_set = set(sessions)
    journal = manifest.read_rows(SNAPSHOT, "table.bot_decisions")
    snapshots = manifest.read_rows(SNAPSHOT, "table.bot_equity_snapshots")

    orders = {s: manifest.read_rows(folder, f"{s}.orders") for s in STRATEGIES}
    symbols = sorted({o["symbol"] for rows in orders.values() for o in rows
                      if o["status"] == "filled"} | {"SPY"})
    bars = fetch_bars(symbols, folder / "bars_raw", date(2026, 8, 25), date.fromisoformat(pull_day))
    no_bars = [s for s in symbols if not bars[s]]
    spy_raw = {d: r["close"] for d, r in bars["SPY"].items()}
    spy_all = spy_adjusted(folder / "bars_raw", date(2026, 8, 25), date.fromisoformat(pull_day))

    result = {"pulled": pull_day, "symbols_with_fills": len(symbols) - 1,
              "symbols_without_bars": no_bars, "strategies": {}}
    all_graded = []
    for name in STRATEGIES:
        equity = {date.fromisoformat(r["session"]): r["equity"]
                  for r in manifest.read_rows(folder, f"{name}.equity")}
        days = [d for d in sessions if FUNDED <= d and d in equity]
        first, last = days[0], days[-1]
        values = [equity[d] for d in days]

        # --- return, beside SPY drawn four ways -------------------------------
        snaps = sorted((r for r in snapshots if r["strategy"] == name), key=lambda r: r["date"])
        page_bot = snaps[-1]["equity"] / snaps[0]["equity"] - 1.0
        page_spy = snaps[-1]["benchmark_equity"] / 10_000.0 - 1.0
        returns = {
            "first_session": first.isoformat(), "last_session": last.isoformat(),
            "sessions": len(days),
            "bot_from_funding": bot_audit.growth(equity, first, last),
            "spy_price_same_sessions": bot_audit.growth(spy_raw, first, last),
            "spy_total_same_sessions": bot_audit.growth(spy_all, first, last),
            "page_bot_return": page_bot, "page_spy_return": page_spy,
            "page_first_snapshot": snaps[0]["date"][:10], "page_last_snapshot": snaps[-1]["date"][:10],
            "page_first_equity": snaps[0]["equity"],
        }
        returns["bot_minus_spy_total"] = returns["bot_from_funding"] - returns["spy_total_same_sessions"]

        sharpe = performance.annualised_sharpe(values)
        n_ret = len(performance.daily_returns(values))
        risk_block = {
            "annualised_volatility": bot_audit.annualised_volatility(values),
            "max_drawdown": performance.max_drawdown(values),
            "sharpe": sharpe,
            "sharpe_se": performance.sharpe_stderr(n_ret, sharpe) if sharpe is not None else None,
        }

        # --- fills ---------------------------------------------------------------
        graded, intraday, ungraded = [], [], []
        traded = []
        for o in orders[name]:
            if o["status"] != "filled":
                continue
            price, qty = float(o["filled_avg_price"]), float(o["filled_qty"])
            traded.append(price * qty)
            created, filled = _stamp(o["created_at"]), _stamp(o["filled_at"])
            session = bot_audit.session_of(filled)
            bar = bars[o["symbol"]].get(session)
            row = {"symbol": o["symbol"], "side": o["side"], "session": session.isoformat(),
                   "dollars": price * qty, "fill": price,
                   "seconds_after_open": bot_audit.seconds_after_open(filled)}
            if bot_audit.market_was_open(created, session_set):
                intraday.append(row)
                continue
            bps = bot_audit.fill_cost_bps(o["side"], price, bar["open"] if bar else None)
            if bps is None:
                ungraded.append(row)
                continue
            row.update(bps=bps, open=bar["open"],
                       outside_day_range=not (bar["low"] <= price <= bar["high"]))
            graded.append(row)
            all_graded.append({**row, "strategy": name})

        within = [g for g in graded if 0 <= g["seconds_after_open"] <= OPEN_WINDOW_SECONDS]
        fills_block = {
            "filled_orders": len(traded), "dollars_traded": sum(traded),
            "turnover_x_equity": bot_audit.turnover(traded, values) if traded else 0.0,
            "queued_for_the_open": bot_audit.cost_summary(graded),
            "of_which_filled_within_60s": bot_audit.cost_summary(within),
            "filled_later_than_60s": bot_audit.cost_summary(
                [g for g in graded if g["seconds_after_open"] > OPEN_WINDOW_SECONDS]),
            "outside_the_days_range": sum(1 for g in graded if g["outside_day_range"]),
            "placed_while_open_not_graded": len(intraday),
            "no_bar_not_graded": len(ungraded),
            "median_seconds_after_open": (sorted(g["seconds_after_open"] for g in graded)[len(graded) // 2]
                                          if graded else None),
            "worst_five": sorted(({"symbol": g["symbol"], "side": g["side"], "session": g["session"],
                                   "bps": round(g["bps"], 1), "dollars": round(g["dollars"], 2),
                                   "seconds_after_open": round(g["seconds_after_open"])}
                                  for g in graded), key=lambda g: -g["bps"])[:5],
        }
        cost = fills_block["queued_for_the_open"]
        if cost["n"]:
            fills_block["cost_as_share_of_start"] = cost["dollars_lost"] / 10_000.0

        rows = [d for d in journal if d["strategy"] == name]
        decisions = {
            "rows": len(rows), "runs": len({d["run_id"] for d in rows}),
            "by_status": dict(Counter(d["status"] for d in rows)),
            "blocked_by": dict(Counter(d["blocked_by"] for d in rows if d.get("blocked_by"))),
            "order_statuses_at_alpaca": dict(Counter(o["status"] for o in orders[name])),
        }
        # The full ledger (pull_bot_ledger.py). The first pull's ".activities"
        # file stopped at 100 rows of every kind and missed dividends.
        activities = manifest.read_rows(folder.parent / f"{pull_day}-ledger", f"{name}.ledger")
        cash_events = dict(Counter(a.get("activity_type") for a in activities))
        dividends = sum(float(a.get("net_amount") or 0) for a in activities
                        if (a.get("activity_type") or "").startswith("DIV"))
        fees = sum(float(a.get("net_amount") or 0) for a in activities
                   if a.get("activity_type") == "FEE")

        result["strategies"][name] = {
            "returns": returns, "risk": risk_block, "fills": fills_block,
            "decisions": decisions,
            "ledger": {"events": cash_events, "dividends": dividends, "fees": fees},
        }
        r = returns
        print(f"{name:20} bot {r['bot_from_funding']:+.2%}  SPY total {r['spy_total_same_sessions']:+.2%} "
              f"(price {r['spy_price_same_sessions']:+.2%})  gap {r['bot_minus_spy_total']:+.2%} | "
              f"page: bot {r['page_bot_return']:+.2%} SPY {r['page_spy_return']:+.2%} | "
              f"vol {risk_block['annualised_volatility']:.1%} dd {risk_block['max_drawdown']:.1%} | "
              f"fills {len(traded)} turnover {fills_block['turnover_x_equity']:.2f}x | "
              f"open-cost n={cost['n']}"
              + (f" mean {cost['mean_bps']:+.1f}bp wtd {cost['dollar_weighted_bps']:+.1f}bp "
                 f"${cost['dollars_lost']:+.2f}" if cost["n"] else ""))

    result["all_strategies_fill_cost"] = {
        "queued_for_the_open": bot_audit.cost_summary(all_graded),
        "within_60s": bot_audit.cost_summary(
            [g for g in all_graded if 0 <= g["seconds_after_open"] <= OPEN_WINDOW_SECONDS]),
        "later_than_60s": bot_audit.cost_summary(
            [g for g in all_graded if g["seconds_after_open"] > OPEN_WINDOW_SECONDS]),
        "buys": bot_audit.cost_summary([g for g in all_graded if g["side"] == "buy"]),
        "sells": bot_audit.cost_summary([g for g in all_graded if g["side"] == "sell"]),
    }
    OUT.write_text(json.dumps(result, indent=1, default=str), encoding="utf-8")
    c = result["all_strategies_fill_cost"]
    print(f"all fills queued for the open: n={c['queued_for_the_open']['n']} "
          f"mean {c['queued_for_the_open']['mean_bps']:+.1f}bp "
          f"median {c['queued_for_the_open']['median_bps']:+.1f}bp "
          f"dollar-weighted {c['queued_for_the_open']['dollar_weighted_bps']:+.1f}bp "
          f"within 1bp {c['queued_for_the_open']['share_within_1bp']:.0%}")
    print(f"symbols without bars: {no_bars or 'none'}")
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else "2026-12-02"))
