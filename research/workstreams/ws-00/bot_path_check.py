"""
Step 6, part B: does the simulator follow the live accounts over many days?
(WS00-BT, the path check; tolerances registered before this ran.)

From each account's real state at the start of 4 Nov 2026 (UTC) it simulates
every live run that followed, at the time it really ran, with bot_sim.decide
(the real strategy, planning, funding and risk code), fills each simulated
order at the next session's official opening price with no cost, and compares
each session's simulated closing equity with Alpaca's official daily equity.

Inputs taken from the broker's records and applied on their own dates, because
the simulator does not model them: share changes from splits and renames, and
cash from dividends and fees (the account's ledger).

Limits, stated:
- Position values at a run are shares x the last official close, not the
  pre-market or after-hours mark the live run saw.
- The only leaderboards that exist are those of 28-29 Nov (earlier weeks were
  overwritten). Runs before 29 Nov are given them anyway. For the two monthly
  strategies that only changes the wording of "held" reasons and whether a
  refused November buy is retried; it is flagged where it matters.
- Strong Buy re-reads the ranking on every run, so its path is checked only
  from 29 Nov 21:00 UTC, as registered.
- Creator conviction is not in this script (its mention table has to be
  rebuilt as it stood at each run).

Reads only. Run from the repo root:
    python research/workstreams/ws-00/bot_path_check.py
Writes research/workstreams/ws-00/results/bot_path_check.json
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")
sys.path.insert(0, "research/workstreams/ws-00")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()

import json  # noqa: E402
from collections import defaultdict  # noqa: E402
from datetime import date, datetime, time, timedelta, timezone  # noqa: E402
from pathlib import Path  # noqa: E402
from statistics import median  # noqa: E402
from zoneinfo import ZoneInfo  # noqa: E402

import bot_decision_check as check  # noqa: E402
from engine.bot import executor, journal  # noqa: E402
from engine.data_sources.alpaca_client import from_alpaca, to_alpaca  # noqa: E402
from research.lab0 import bot_sim, manifest, past_prices, seed  # noqa: E402

OUT = Path(__file__).resolve().parent / "results" / "bot_path_check.json"
NY = ZoneInfo("America/New_York")
START = {"golden_cross": datetime(2026, 11, 4), "composite_rebalance": datetime(2026, 11, 4),
         "top_decile_long": datetime(2026, 11, 4), "score_threshold": datetime(2026, 11, 29, 21, 0)}
END_SESSION = date(2026, 12, 1)
MEDIAN_TOLERANCE, MAX_TOLERANCE = 0.0010, 0.0050


def _utc(day: date, at: time) -> datetime:
    """A New York wall-clock time on `day`, as naive UTC."""
    return datetime.combine(day, at, tzinfo=NY).astimezone(timezone.utc).replace(tzinfo=None)


class Bars:
    """Raw daily bars per ticker, cached beside the account copy."""

    def __init__(self, closes: check.Closes):
        self.closes, self._rows = closes, {}

    def day(self, ticker: str, session: date) -> dict | None:
        if ticker not in self._rows:
            self.closes.series(ticker)                       # fetches and caches if needed
            path = self.closes.folder / f"{past_prices.file_stem(to_alpaca(ticker))}.json"
            rows = json.loads(path.read_text(encoding="utf-8"))["rows"]
            self._rows[ticker] = {date.fromisoformat(r["date"]): r for r in rows}
        return self._rows[ticker].get(session)


def main() -> int:
    seed.seed_api_cache(manifest.read_rows(check.BOARDS, "api_cache.leaderboard"))
    configs = {c["strategy"]: c for c in manifest.read_rows(check.JOURNAL, "table.bot_config")}
    sessions = [date.fromisoformat(r["session"]) for r in manifest.read_rows(check.ACCOUNTS, "calendar")]
    closes = check.Closes()
    bars = Bars(closes)
    result = {}

    for strategy, start in START.items():
        account = check.Account(strategy)
        live_rows = check.journal_rows(strategy)
        official = {date.fromisoformat(r["session"]): r["equity"]
                    for r in manifest.read_rows(check.ACCOUNTS, f"{strategy}.equity")}

        cash, qty = account.state(start)
        book = bot_sim.Book(cash=cash, qty=dict(qty))
        for o in account.unfilled(start, set()):
            order = executor.Order(ticker=o["ticker"], side=o["side"], reason="open at the start",
                                   notional=o["notional"], qty=None)
            book.queued.append((order, {"status": journal.SUBMITTED}))
        history = [r for r in live_rows if r["decided_at"] < start]

        runs = defaultdict(list)
        for r in live_rows:
            if r["decided_at"] >= start:
                runs[r["run_id"]].append(r)
        run_times = sorted((rows[0]["decided_at"], run_id) for run_id, rows in runs.items()
                           if not all(x["status"] == journal.DRY_RUN for x in rows))

        days = [d for d in sessions if start.date() <= d <= END_SESSION
                and _utc(d, time(16, 0)) > start]
        events = [(t, 1, "run", run_id) for t, run_id in run_times
                  if t <= _utc(END_SESSION, time(16, 0))]
        for d in days:
            events.append((_utc(d, time(9, 30)), 0, "open", d))
            events.append((_utc(d, time(16, 0)), 2, "close", d))
        events.sort(key=lambda e: (e[0], e[1]))

        ledger_by_day = defaultdict(list)
        for row in account.ledger:
            ledger_by_day[date.fromisoformat(row["date"])].append(row)
        applied = set()

        def apply_ledger(through: date):
            for day in sorted(ledger_by_day):
                if day in applied or day > through or day < start.date():
                    continue
                # Rows dated before the start are already inside the start state.
                if day == start.date() and _utc(day, time(0, 0)) < start:
                    pass
                for row in ledger_by_day[day]:
                    if row["activity_type"] in ("SPLIT", "NC", "SPIN", "REORG", "MA"):
                        ticker = from_alpaca(row["symbol"])
                        book.qty[ticker] = book.qty.get(ticker, 0.0) + float(row["qty"] or 0)
                        if abs(book.qty[ticker]) < 1e-9:
                            del book.qty[ticker]
                    book.cash += float(row["net_amount"] or 0)
                applied.add(day)

        # The start state already holds every ledger row up to the start's New York date.
        from research.lab0 import bot_audit
        for day in ledger_by_day:
            if day <= bot_audit.session_of(start.replace(tzinfo=timezone.utc)):
                applied.add(day)

        gaps, sim_fills, problems, last_close = [], [], [], None
        for when, _order, kind, what in events:
            if kind == "open":
                apply_ledger(what)
                opens = {}
                for order, _row in book.queued:
                    bar = bars.day(order.ticker.upper(), what)
                    opens[order.ticker.upper()] = bar["open"] if bar else None
                for f in book.fill_at_open(opens, when=when):
                    sim_fills.append((what.isoformat(), f["ticker"], f["side"]))
            elif kind == "close":
                marks = {}
                for ticker in book.qty:
                    bar = bars.day(ticker, what)
                    marks[ticker] = bar["close"] if bar else closes.on_or_before(ticker, what)
                equity = book.equity(marks)
                last_close = what
                if what in official:
                    gaps.append({"session": what.isoformat(), "simulated": round(equity, 2),
                                 "official": official[what],
                                 "gap": equity / official[what] - 1.0})
            else:
                session = last_close or max(d for d in sessions if _utc(d, time(16, 0)) <= when)
                marks = {t: closes.on_or_before(t, session) for t in book.qty}
                try:
                    extras = check.extras_for(strategy, when.date(), when, history)
                except Exception as exc:
                    problems.append(f"{when:%d %b %H:%M} inputs: {type(exc).__name__}: {exc}")
                    continue
                run = bot_sim.decide(
                    strategy, today=when.date(), now=when, config=configs[strategy],
                    cash=book.cash, positions=book.positions(marks),
                    open_orders=book.open_orders(), extras=extras, journal_rows=history,
                    run_id=what)
                history.extend(run.rows)
                book.queue(run)

        live_fills = sorted(
            (check.bot_audit.session_of(o["filled_at"].replace(tzinfo=timezone.utc)).isoformat(),
             o["ticker"], o["side"])
            for o in account.orders
            if o["status"] == "filled" and o["filled_at"] >= start
            and check.bot_audit.session_of(o["filled_at"].replace(tzinfo=timezone.utc)) <= END_SESSION)
        sim_set, live_set = set(sim_fills), set(live_fills)
        absolute = [abs(g["gap"]) for g in gaps]
        worst = max(gaps, key=lambda g: abs(g["gap"]))
        verdict = {
            "from": start.isoformat(), "sessions": len(gaps), "runs_simulated": len(run_times),
            "median_abs_gap": median(absolute), "largest_abs_gap": max(absolute),
            "largest_gap_session": worst["session"], "largest_gap": worst["gap"],
            "last_session_gap": gaps[-1]["gap"],
            "within_tolerance": median(absolute) <= MEDIAN_TOLERANCE and max(absolute) <= MAX_TOLERANCE,
            "sessions_over_max_tolerance": [g for g in gaps if abs(g["gap"]) > MAX_TOLERANCE],
            "fills_live": len(live_set), "fills_simulated": len(sim_set),
            "fills_only_live": sorted(live_set - sim_set), "fills_only_simulated": sorted(sim_set - live_set),
            "cancelled_for_no_open": book.cancelled, "problems": problems, "daily": gaps,
        }
        result[strategy] = verdict
        print(f"{strategy:20} sessions {len(gaps):>2}  median gap {median(absolute):.3%}  "
              f"largest {worst['gap']:+.3%} on {worst['session']}  last {gaps[-1]['gap']:+.3%}  "
              f"fills live {len(live_set)} sim {len(sim_set)}  "
              f"{'WITHIN' if verdict['within_tolerance'] else 'OUTSIDE'} tolerance")
        for label, rows in (("only live", verdict["fills_only_live"]),
                            ("only simulated", verdict["fills_only_simulated"])):
            if rows:
                print(f"    fills {label}: {rows[:8]}{' ...' if len(rows) > 8 else ''}")
        for g in verdict["sessions_over_max_tolerance"][:6]:
            print(f"    over {MAX_TOLERANCE:.2%}: {g}")
        for p in problems[:4]:
            print(f"    problem: {p}")

    OUT.write_text(json.dumps(result, indent=1, default=str), encoding="utf-8")
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
