"""
Step 6, part C: creator conviction over the mention history that exists
(WS00-BT). Reported with its length; NOT treated as evidence.

Today's rules (eight slots, the mention clock, the newest-first queue) run over
every scheduled run time since the scan began, with the creator tables as they
stood at each moment: a video only once the scan had processed it, a mention
only once it had been extracted. So a mention is dated by when it was KNOWN,
not when the video was published.

Each run goes through the real creator_conviction.prepare() (against the
scratch database, the engine's clock held at the run's time) and the real
build(), planning, funding and risk code via research/lab0/bot_sim.decide.
Orders fill at the next session's opening price.

Limits, stated:
- About five months of one channel. Nothing can be concluded from it.
- Prices are raw (as traded) bars: no dividends, and a split inside the window
  would be read as a price move (none of the names bought split; checked in
  the output).
- The liquidity screen reads price frames up to the run's date. On a pre-market
  run that includes one bar the live run could not yet have seen.
- Today's code includes a one-off trim dated 27 Oct to 9 Nov 2026. It fires
  here too if a holding has outgrown its slot in those days.
- Run times are the schedule's (12:30 UTC Monday to Friday, 21:45 UTC Sunday to
  Thursday), not the times GitHub actually started each run.

Run from the repo root:
    python research/workstreams/ws-00/bt_creator.py
Writes research/workstreams/ws-00/results/bt_creator.json
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")
sys.path.insert(0, "research/workstreams/ws-00")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()

import json  # noqa: E402
from datetime import date, datetime, time, timedelta, timezone  # noqa: E402
from pathlib import Path  # noqa: E402
from zoneinfo import ZoneInfo  # noqa: E402

import bot_decision_check as check  # noqa: E402
import bot_path_check as path_check  # noqa: E402
from engine import cache  # noqa: E402
from engine.bot import performance, strategies  # noqa: E402
from research.lab0 import bot_audit, bot_sim, manifest, perf  # noqa: E402

OUT = Path(__file__).resolve().parent / "results" / "bt_creator.json"
NY = ZoneInfo("America/New_York")
STRATEGY = "creator_conviction"
END = date(2026, 12, 1)
COSTS = (10.0, 17.0)
START_CASH = 10_000.0


def _utc(day: date, at: time) -> datetime:
    return datetime.combine(day, at, tzinfo=NY).astimezone(timezone.utc).replace(tzinfo=None)


def as_decision(row: dict) -> dict:
    """A simulated journal row as BotDecision columns."""
    return {"run_id": row["run_id"], "strategy": row["strategy"], "ticker": row["ticker"],
            "decided_at": row["decided_at"], "action": row["action"], "reason": row["reason"],
            "inputs_json": json.dumps(row["inputs"], default=str) if row["inputs"] else None,
            "status": row["status"], "blocked_by": row["blocked_by"],
            "client_order_id": row["client_order_id"], "qty": row["qty"],
            "notional": row["notional"], "filled_qty": row["filled_qty"],
            "filled_avg_price": row["filled_avg_price"], "filled_at": row["filled_at"]}


def simulate(config: dict, sessions: list[date], first: datetime, bars, closes, cost_bps: float) -> dict:
    book = bot_sim.Book(cash=START_CASH)
    history, equity, fills, problems = [], {}, [], []
    events = []
    day = first.date()
    while day <= END:
        if day.weekday() <= 4:
            events.append((datetime.combine(day, time(12, 30)), 1, "run", None))    # Mon-Fri
        if day.weekday() in (6, 0, 1, 2, 3):
            events.append((datetime.combine(day, time(21, 45)), 1, "run", None))    # Sun-Thu
        day += timedelta(days=1)
    for d in sessions:
        events.append((_utc(d, time(9, 30)), 0, "open", d))
        events.append((_utc(d, time(16, 0)), 2, "close", d))
    events = sorted((e for e in events if e[0] >= first), key=lambda e: (e[0], e[1]))

    last_close = None
    runs = errors = 0
    for when, _order, kind, what in events:
        if kind == "open":
            opens = {}
            for order, _row in book.queued:
                bar = bars.day(order.ticker.upper(), what)
                opens[order.ticker.upper()] = bar["open"] if bar else None
            for f in book.fill_at_open(opens, when=when, cost_bps=cost_bps):
                fills.append({"session": what.isoformat(), **{k: f[k] for k in ("ticker", "side", "dollars")}})
        elif kind == "close":
            marks = {t: (bars.day(t, what) or {}).get("close") or closes.on_or_before(t, what)
                     for t in book.qty}
            equity[what] = book.equity(marks)
            last_close = what
        else:
            if last_close is None:
                continue
            marks = {t: closes.on_or_before(t, last_close) for t in book.qty}
            try:
                extras = check.creator_extras(config, when.date(), when,
                                              decisions=[as_decision(r) for r in history])
            except strategies.StrategyDataError as exc:
                errors += 1
                problems.append(f"{when:%d %b %H:%M} {str(exc)[:80]}")
                continue
            run = bot_sim.decide(STRATEGY, today=when.date(), now=when, config=config,
                                 cash=book.cash, positions=book.positions(marks),
                                 open_orders=book.open_orders(), extras=extras,
                                 journal_rows=history, run_id=f"bt-{when:%Y%m%dT%H%M}")
            history.extend(run.rows)
            book.queue(run)
            runs += 1
    return {"equity": equity, "fills": fills, "runs": runs, "runs_without_data": errors,
            "first_problems": problems[:5], "cost_paid": book.cost_paid, "traded": book.traded,
            "cancelled": book.cancelled, "held_at_end": sorted(book.qty), "history": history}


def main() -> int:
    configs = {c["strategy"]: c for c in manifest.read_rows(check.JOURNAL, "table.bot_config")}
    videos = [check._typed(v) for v in manifest.read_rows(check.BOARDS, "table.creator_videos")]
    first_known = min(v["mentions_extracted_at"] for v in videos if v["mentions_extracted_at"])
    sessions = [r["date"] for r in cache.get_price_history("SPY", "alpaca", first_known.date(), END)]
    spy = {date.fromisoformat(r["date"]): r["adj_close"]
           for r in manifest.read_rows(check.RAW / "yfinance" / "SPY", "SPY")}
    # Its own price files, from before the first run: the audit's files start on
    # 25 Aug, and with those every earlier order was cancelled for want of a price.
    closes = check.Closes(folder=check.ACCOUNTS / "bars_raw_from_june", start=date(2026, 6, 1))
    bars = path_check.Bars(closes)

    result = {"first_mention_known": first_known.isoformat(), "videos": len(videos),
              "end": END.isoformat(), "runs": {}}
    for cost in COSTS:
        sim = simulate(configs[STRATEGY], sessions, first_known, bars, closes, cost)
        days = sorted(sim["equity"])
        values = [sim["equity"][d] for d in days]
        bench = [spy[d] for d in days]
        rets = performance.daily_returns(values)
        sharpe = performance.annualised_sharpe(values)
        buys = [f for f in sim["fills"] if f["side"] == "buy"]
        block = {
            "first_session": days[0].isoformat(), "last_session": days[-1].isoformat(),
            "sessions": len(days), "runs": sim["runs"], "runs_without_data": sim["runs_without_data"],
            "first_problems": sim["first_problems"],
            "return": values[-1] / START_CASH - 1.0,
            "spy_total_return": bench[-1] / bench[0] - 1.0,
            "annualised_volatility": bot_audit.annualised_volatility(values),
            "sharpe": sharpe,
            "sharpe_se": performance.sharpe_stderr(len(rets), sharpe) if sharpe is not None else None,
            "max_drawdown": performance.max_drawdown(values),
            "buys": len(buys), "sells": len(sim["fills"]) - len(buys),
            "names_bought": sorted({f["ticker"] for f in buys}),
            "cancelled_for_no_open": sim["cancelled"], "held_at_end": sim["held_at_end"],
            "first_fill": sim["fills"][0]["session"] if sim["fills"] else None,
            "cost_paid": sim["cost_paid"],
            "refused_for_cash": sum(1 for r in sim["history"] if r["blocked_by"] == "insufficient_cash"),
            "declined_for_liquidity": sum(1 for r in sim["history"] if r["blocked_by"] == "liquidity"),
        }
        result["runs"][f"{cost:g}bp"] = block
        print(f"cost {cost:g}bp: {block['first_session']} to {block['last_session']} "
              f"({block['sessions']} sessions, {block['runs']} runs, {block['runs_without_data']} "
              f"without data)  return {block['return']:+.1%} vs SPY {block['spy_total_return']:+.1%}  "
              f"fall {block['max_drawdown']:.1%}  buys {block['buys']} sells {block['sells']}  "
              f"names {block['names_bought']}")
        if sim["first_problems"]:
            print("   first problems:", sim["first_problems"][:3])
    OUT.write_text(json.dumps(result, indent=1, default=str), encoding="utf-8")
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
