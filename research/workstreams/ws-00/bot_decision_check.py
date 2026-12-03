"""
Step 6, part B: does the simulator make the decisions the live bots made?
(WS00-BT, the decision check; tolerances registered before this ran.)

For each live run in the window it rebuilds what the run saw, hands that to
research/lab0/bot_sim.decide (which calls the real strategy, planning, funding
and risk code), and compares the simulated orders with the journal's rows for
that run.

What each run saw is rebuilt from:
- positions and cash: Alpaca's own fills and cash ledger before the run's time
  (checked first: rebuilt to the pull time, they must equal the account read);
- unfilled orders: Alpaca orders created before the run and not yet done;
- equity: the figure the run journalled, where it journalled one; otherwise
  cash plus positions at the last close;
- position values: shares x the raw close of the last finished session. The
  live run saw after-hours or pre-market marks, which are not recoverable this
  way; where that changes an order it is reported, not hidden;
- the strategy's own history: the journal rows before the run;
- the ranking: the two leaderboards copied on 2 Dec, loaded and merged by the
  engine's own screener_common.load_leaderboard from the scratch cache;
- SPY closes for golden cross: the scratch price cache, up to the last finished
  session at the run's time (never the run day's own bar before its close).

Reads only. Nothing is placed, and production is not touched.

Run from the repo root:
    python research/workstreams/ws-00/bot_decision_check.py
Writes research/workstreams/ws-00/results/bot_decision_check.json
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()

import json  # noqa: E402
from collections import defaultdict  # noqa: E402
from datetime import date, datetime, timedelta  # noqa: E402
from pathlib import Path  # noqa: E402

from engine.bot import executor, journal  # noqa: E402
from engine.data_sources.alpaca_client import from_alpaca  # noqa: E402
from engine.time_utils import latest_closed_session  # noqa: E402
from research.lab0 import bot_audit, bot_sim, manifest, past_prices, seed  # noqa: E402

RAW = Path(__file__).resolve().parents[2] / "data" / "raw"
ACCOUNTS = RAW / "alpaca_bots" / "2026-12-02"
LEDGER = RAW / "alpaca_bots" / "2026-12-02-ledger"
JOURNAL = RAW / "prod_snapshot" / "2026-12-03-bots"
BOARDS = RAW / "prod_snapshot" / "2026-12-02"
OUT = Path(__file__).resolve().parent / "results" / "bot_decision_check.json"

SCREENER = ("composite_rebalance", "score_threshold", "top_decile_long")
# Registered windows (UTC). Golden cross: every run since launch.
WINDOWS = {
    "golden_cross": (datetime(2026, 9, 1), datetime(2026, 12, 2, 13, 0)),
    "composite_rebalance": (datetime(2026, 11, 29, 21, 0), datetime(2026, 12, 2, 13, 0)),
    "score_threshold": (datetime(2026, 11, 29, 21, 0), datetime(2026, 12, 2, 13, 0)),
    "top_decile_long": (datetime(2026, 11, 29, 21, 0), datetime(2026, 12, 2, 13, 0)),
    "creator_conviction": (datetime(2026, 11, 4), datetime(2026, 12, 2, 13, 0)),
}
BUY_TOLERANCE_DOLLARS, BUY_TOLERANCE_SHARE = 1.00, 0.001
QTY_TOLERANCE = 1e-6


def _naive(text: str | None) -> datetime | None:
    if not text:
        return None
    stamp = datetime.fromisoformat(text)
    return stamp.replace(tzinfo=None) if stamp.tzinfo is None else stamp.astimezone(
        __import__("datetime").timezone.utc).replace(tzinfo=None)


class Account:
    """One paper account's history, from Alpaca's own records."""

    def __init__(self, strategy: str):
        self.orders = manifest.read_rows(ACCOUNTS, f"{strategy}.orders")
        for o in self.orders:
            for key in ("created_at", "filled_at", "canceled_at", "expired_at"):
                o[key] = _naive(o[key])
            o["ticker"] = from_alpaca(o["symbol"])
        self.ledger = manifest.read_rows(LEDGER, f"{strategy}.ledger")

    def state(self, at: datetime) -> tuple[float, dict]:
        """(cash, {ticker: shares}) just before `at`."""
        day = bot_audit.session_of(at.replace(tzinfo=__import__("datetime").timezone.utc))
        cash, qty = 0.0, defaultdict(float)
        for row in self.ledger:
            if date.fromisoformat(row["date"]) > day:
                continue
            kind = row["activity_type"]
            if kind in ("SPLIT", "NC", "SPIN", "REORG", "MA"):
                qty[from_alpaca(row["symbol"])] += float(row["qty"] or 0)
            cash += float(row["net_amount"] or 0)
        for o in self.orders:
            if o["status"] != "filled" or o["filled_at"] >= at:
                continue
            shares, price = float(o["filled_qty"]), float(o["filled_avg_price"])
            sign = 1.0 if o["side"] == "buy" else -1.0
            qty[o["ticker"]] += sign * shares
            cash -= sign * shares * price
        return cash, {t: q for t, q in qty.items() if abs(q) > 1e-9}

    def unfilled(self, at: datetime, own_ids: set) -> list[dict]:
        """Orders the broker was still holding when the run looked. `own_ids`
        are the run's own orders: the journal row for an order is written
        after Alpaca has accepted it, so the run's first row can carry a time
        later than its own first order's, and that order must not be read as
        one that was already waiting."""
        out = []
        for o in self.orders:
            if o["created_at"] >= at or o["client_order_id"] in own_ids:
                continue
            done = o["filled_at"] or o["canceled_at"] or o["expired_at"]
            if done is None or done > at:
                out.append({"ticker": o["ticker"], "side": o["side"],
                            "notional": float(o["notional"]) if o["notional"] else None})
        return out


class Closes:
    """Raw closes for marking positions, fetched once per symbol and cached."""

    def __init__(self, folder: Path | None = None, start: date = date(2026, 8, 25),
                 end: date = date(2026, 12, 2)):
        # One folder per span: a cached file is never re-asked, so a longer span
        # must not share a folder with files that stop short of it.
        self.folder = folder or ACCOUNTS / "bars_raw"
        self.start, self.end = start, end
        self._data = None
        self._cache: dict = {}

    def _client(self):
        if self._data is None:
            from engine.bot import accounts
            cfg = manifest.read_rows(BOARDS, "table.bot_config")
            prefix = next(c["key_env_prefix"] for c in cfg if c["strategy"] == "composite_rebalance")
            self._data = accounts.clients_for(prefix)[1]
        return self._data

    def series(self, ticker: str) -> dict:
        if ticker not in self._cache:
            from engine.data_sources.alpaca_client import to_alpaca
            symbol = to_alpaca(ticker)
            past_prices.cached_bars(
                symbol, self.folder,
                lambda: (past_prices.plain_bars(symbol, self.start, self.end,
                                                self._client(), adjustment="raw"), "raw"))
            rows = json.loads((self.folder / f"{past_prices.file_stem(symbol)}.json")
                              .read_text(encoding="utf-8"))["rows"]
            self._cache[ticker] = {date.fromisoformat(r["date"]): r["close"] for r in rows}
        return self._cache[ticker]

    def on_or_before(self, ticker: str, day: date) -> float | None:
        usable = [d for d in self.series(ticker) if d <= day]
        return self.series(ticker)[max(usable)] if usable else None

    def last_trades(self, tickers: list[str], since: datetime, at: datetime) -> dict:
        """{ticker: price of its last one-minute bar in (since, at]}, extended
        hours included. This is the nearest thing to the mark the broker showed
        the run. A name that did not trade in that span is simply absent."""
        from alpaca.data.requests import StockBarsRequest
        from alpaca.data.timeframe import TimeFrame

        from engine.data_sources.alpaca_client import to_alpaca

        key = f"minute@{at:%Y%m%dT%H%M}"
        path = self.folder.parent / "minute_marks" / f"{key}.json"
        have = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
        missing = [t for t in tickers if t not in have]
        if missing:
            symbols = {to_alpaca(t): t for t in missing}
            bars = self._client().get_stock_bars(StockBarsRequest(
                symbol_or_symbols=list(symbols), timeframe=TimeFrame.Minute, start=since,
                end=at, adjustment="raw", feed="sip")).data
            for symbol, ticker in symbols.items():
                rows = bars.get(symbol) or []
                have[ticker] = float(rows[-1].close) if rows else None
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(have), encoding="utf-8")
        return {t: have[t] for t in tickers if have.get(t) is not None}


def journal_rows(strategy: str) -> list[dict]:
    rows = []
    for d in manifest.read_rows(JOURNAL, "table.bot_decisions"):
        if d["strategy"] != strategy:
            continue
        rows.append({
            "run_id": d["run_id"], "strategy": d["strategy"], "ticker": d["ticker"],
            "decided_at": datetime.fromisoformat(d["decided_at"]), "action": d["action"],
            "reason": d["reason"], "status": d["status"], "blocked_by": d["blocked_by"],
            "qty": d["qty"], "notional": d["notional"], "filled_qty": d["filled_qty"],
            "filled_avg_price": d["filled_avg_price"],
            "filled_at": datetime.fromisoformat(d["filled_at"]) if d["filled_at"] else None,
            "inputs": json.loads(d["inputs_json"]) if d["inputs_json"] else None,
            "client_order_id": d["client_order_id"],
        })
    return sorted(rows, key=lambda r: r["decided_at"])


def spy_closes(session: date):
    """SPY closes up to `session`, read from the scratch cache the way
    price_history.get_history_df builds its frame, without its fetch."""
    import pandas as pd

    from engine import cache
    from engine.bot.strategies import golden_cross

    start = session - timedelta(days=golden_cross.LOOKBACK_DAYS)
    history = cache.get_price_history("SPY", "alpaca", start, session)
    return pd.DataFrame(history).set_index("date").sort_index()["close"]


_DATETIME_COLUMNS = {"published_at", "processed_at", "mentions_extracted_at", "screened_at",
                     "added_at", "decided_at", "filled_at"}


def _typed(row: dict) -> dict:
    return {k: (datetime.fromisoformat(v) if k in _DATETIME_COLUMNS and v else v)
            for k, v in row.items()}


def creator_extras(config: dict, today: date, at: datetime,
                   decisions: list[dict] | None = None) -> dict:
    """What creator_conviction.prepare() returned at `at`, by running the real
    prepare() against the scratch database holding the creator tables and the
    strategy's journal AS THEY STOOD at that moment: a video only once the
    scan had processed it, its mentions only once they had been extracted, a
    journal row only once it had been written. The engine's clock is held at
    `at` while it runs. `decisions`, when given, are used as the strategy's
    journal instead of the live one (a backtest's own simulated rows, as
    BotDecision columns). Price frames for names waiting to be bought are
    fetched by the engine's own liquidity.fetch_frames."""
    from sqlalchemy import delete

    from db.models import BotDecision, Creator, CreatorVideo, VideoMention
    from db.session import get_session
    from engine import creator_signals
    from engine.bot.strategies import creator_conviction

    guard.assert_scratch()
    videos = [_typed(v) for v in manifest.read_rows(BOARDS, "table.creator_videos")]
    known = [v for v in videos if v["processed_at"] <= at]
    extracted = {v["video_id"] for v in known
                 if v["mentions_extracted_at"] and v["mentions_extracted_at"] <= at}
    mentions = [_typed(m) for m in manifest.read_rows(BOARDS, "table.video_mentions")
                if m["video_id"] in extracted]
    if decisions is None:
        decisions = [_typed(d) for d in manifest.read_rows(JOURNAL, "table.bot_decisions")
                     if d["strategy"] == "creator_conviction"
                     and datetime.fromisoformat(d["decided_at"]) < at]
    with get_session() as session:
        for model in (VideoMention, CreatorVideo, Creator):
            session.execute(delete(model))
        session.execute(delete(BotDecision).where(BotDecision.strategy == "creator_conviction"))
        session.flush()
        for row in manifest.read_rows(BOARDS, "table.creators"):
            session.add(Creator(**_typed(row)))
        for row in known:
            session.add(CreatorVideo(**row))
        for row in mentions:
            session.add(VideoMention(**row))
        for row in decisions:
            session.add(BotDecision(**row))

    real_clock = creator_signals.utcnow
    creator_signals.utcnow = lambda: at
    try:
        extras = creator_conviction.prepare(config, today)
    finally:
        creator_signals.utcnow = real_clock
    extras["_slice"] = {"videos": len(known), "mentions": len(mentions)}
    return extras


def extras_for(strategy: str, today: date, at: datetime, history: list[dict],
               config: dict | None = None) -> dict:
    if strategy == "creator_conviction":
        return creator_extras(config, today, at)
    if strategy == "golden_cross":
        return {"closes": {"SPY": spy_closes(latest_closed_session(
            at.replace(tzinfo=__import__("datetime").timezone.utc)))}}
    from engine.bot.strategies import screener_common

    payload = screener_common.load_leaderboard(today)
    return {"leaderboard": payload, "rows": payload["rows"],
            "decisions": bot_sim.recent(history, screener_common.DECISION_LOOKBACK)}


def compare(sim: bot_sim.Run, live: list[dict]) -> dict:
    """Simulated orders against the journal's rows for the same run."""
    placed = (journal.SUBMITTED, journal.FILLED, journal.CANCELLED)
    live_orders = {(r["ticker"], r["action"]): r for r in live
                   if r["status"] in placed and r["action"] in ("buy", "sell")}
    sim_orders = {(o.ticker.upper(), o.side): o for o in sim.submitted}
    problems = []
    for key in sorted(set(live_orders) - set(sim_orders)):
        row = live_orders[key]
        problems.append(f"live {key[1]} {key[0]} (${row['notional']}, qty {row['qty']}) "
                        "not in the simulation")
    for key in sorted(set(sim_orders) - set(live_orders)):
        o = sim_orders[key]
        problems.append(f"simulated {key[1]} {key[0]} (${o.notional}, qty {o.qty}) not in the journal")
    worst_gap = 0.0
    for key in sorted(set(sim_orders) & set(live_orders)):
        o, row = sim_orders[key], live_orders[key]
        if row["notional"] is not None and o.notional is not None:
            gap = abs(o.notional - row["notional"])
            worst_gap = max(worst_gap, gap)
            if gap > max(BUY_TOLERANCE_DOLLARS, BUY_TOLERANCE_SHARE * row["notional"]):
                problems.append(f"{key[1]} {key[0]}: ${o.notional:,.2f} simulated, "
                                f"${row['notional']:,.2f} live")
        elif row["qty"] is not None and o.qty is not None:
            if abs(o.qty - row["qty"]) > QTY_TOLERANCE:
                problems.append(f"{key[1]} {key[0]}: {o.qty} shares simulated, {row['qty']} live")
        else:
            problems.append(f"{key[1]} {key[0]}: one side is in dollars and the other in shares")
    live_refused = sorted(r["ticker"] for r in live if r["blocked_by"] == "insufficient_cash")
    if sorted(sim.refused) != live_refused:
        problems.append(f"refused for cash: simulated {sorted(sim.refused)}, live {live_refused}")
    live_waiting = sorted(r["ticker"] for r in live if r["blocked_by"] == "pending_order")
    if sorted(sim.held_back) != live_waiting:
        problems.append(f"held for an unfilled order: simulated {sorted(sim.held_back)}, "
                        f"live {live_waiting}")
    live_error = any(r["status"] == journal.ERROR for r in live)
    if bool(sim.error) != live_error:
        problems.append(f"data error: simulated {sim.error!r}, live {live_error}")
    return {"orders_live": len(live_orders), "orders_simulated": len(sim_orders),
            "largest_dollar_gap": round(worst_gap, 2), "problems": problems}


def main() -> int:
    boards = manifest.read_rows(BOARDS, "api_cache.leaderboard")
    seed.seed_api_cache(boards)
    configs = {c["strategy"]: c for c in manifest.read_rows(JOURNAL, "table.bot_config")}
    closes = Closes()
    result, not_replayed = {}, []

    for strategy, (start, end) in WINDOWS.items():
        account = Account(strategy)
        rows = journal_rows(strategy)

        # Built-in check of the rebuild itself: to the pull time it must equal
        # what the account read at that time.
        pulled = datetime.fromisoformat(manifest.read_rows(ACCOUNTS, f"{strategy}.account")[0]
                                        ["read_at"]).replace(tzinfo=None)
        cash, qty = account.state(pulled)
        real = {p["ticker"]: p["qty"] for p in manifest.read_rows(ACCOUNTS, f"{strategy}.positions")}
        real_cash = manifest.read_rows(ACCOUNTS, f"{strategy}.account")[0]["cash"]
        rebuild = {
            "cash_rebuilt": round(cash, 2), "cash_at_alpaca": round(real_cash, 2),
            "names_rebuilt": len(qty), "names_at_alpaca": len(real),
            "names_differing": sorted(t for t in set(qty) | set(real)
                                      if abs(qty.get(t, 0.0) - real.get(t, 0.0)) > 1e-6),
        }

        runs = defaultdict(list)
        for r in rows:
            runs[r["run_id"]].append(r)
        checked = []
        for run_id, live in sorted(runs.items(), key=lambda kv: kv[1][0]["decided_at"]):
            at = live[0]["decided_at"]
            if not (start <= at <= end):
                continue
            if all(r["status"] == journal.DRY_RUN for r in live):
                continue                                   # a rehearsal placed nothing
            if any(r["status"] == journal.DRY_RUN for r in live):
                not_replayed.append({"strategy": strategy, "run": run_id, "at": at.isoformat(),
                                     "why": "mixed dry-run and live rows"})
                continue
            if any(r["blocked_by"] in ("global_switch", "strategy_disabled", "strategy_killed")
                   for r in live):
                continue                                   # stopped before any decision
            today = at.date()
            cash, qty = account.state(at)
            session = latest_closed_session(at.replace(tzinfo=__import__("datetime").timezone.utc))
            marks, unmarked = {}, []
            for ticker in qty:
                price = closes.on_or_before(ticker, session)
                if price is None:
                    unmarked.append(ticker)
                marks[ticker] = price
            fresher = {}
            if strategy in SCREENER and not unmarked:
                # From that session's 4pm close (21:00 UTC in winter) to the run.
                since = datetime.combine(session, datetime.min.time()) + timedelta(hours=21)
                if since < at:
                    fresher = closes.last_trades(sorted(qty), since, at)
                marks.update(fresher)
            if unmarked:
                not_replayed.append({"strategy": strategy, "run": run_id, "at": at.isoformat(),
                                     "why": f"no close to mark {unmarked}"})
                continue
            positions = [executor.Position(t, q, q * marks[t]) for t, q in sorted(qty.items())]
            said = [r["inputs"]["equity"] for r in live
                    if r["inputs"] and r["inputs"].get("equity") is not None]
            before = [r for r in rows if r["decided_at"] < at]
            try:
                extras = extras_for(strategy, today, at, before, configs[strategy])
            except Exception as exc:
                not_replayed.append({"strategy": strategy, "run": run_id, "at": at.isoformat(),
                                     "why": f"inputs not rebuilt: {type(exc).__name__}: {exc}"})
                continue
            sim = bot_sim.decide(
                strategy, today=today, now=at, config=configs[strategy], cash=cash,
                positions=positions,
                open_orders=account.unfilled(at, {r["client_order_id"] for r in live
                                                  if r["client_order_id"]}),
                extras=extras,
                journal_rows=before, run_id=run_id, equity=said[0] if said else None)
            verdict = compare(sim, live)
            verdict.update(run=run_id, at=at.isoformat(), equity_from="journal" if said else "marks",
                           names_held=len(qty), names_marked_after_the_close=len(fresher),
                           equity_marked=round(cash + sum(p.market_value for p in positions), 2),
                           equity_used=round(sim.equity, 2))
            checked.append(verdict)

        clean = [c for c in checked if not c["problems"]]
        result[strategy] = {"rebuild_check": rebuild, "runs_checked": len(checked),
                            "runs_matching": len(clean),
                            "orders_live": sum(c["orders_live"] for c in checked),
                            "runs_not_matching": [c for c in checked if c["problems"]],
                            "runs": checked if len(checked) <= 12 else "see runs_not_matching"}
        print(f"{strategy:20} rebuild cash {rebuild['cash_rebuilt']} vs {rebuild['cash_at_alpaca']}, "
              f"names differing {rebuild['names_differing'] or 'none'} | runs {len(checked)}, "
              f"matching {len(clean)}, live orders {result[strategy]['orders_live']}")
        for c in checked:
            for p in c["problems"]:
                print(f"    {c['at'][:16]}  {p}")

    result["not_replayed"] = not_replayed
    OUT.write_text(json.dumps(result, indent=1, default=str), encoding="utf-8")
    print(f"not replayed: {len(not_replayed)}")
    for n in not_replayed[:10]:
        print("   ", n)
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
