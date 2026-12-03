"""
Step 6, part A: one read-only copy of what Alpaca holds for each bot's paper
account (WS00-BT).

READS ONLY. It places, changes and cancels nothing, and it does not touch
bot_config. Per strategy, with that strategy's own paper keys:

- every order since 25 Aug 2026 (with what filled, at what price, and when);
- the official daily equity record (explicit end date: without one Alpaca
  returns a single month; the end is exclusive);
- the positions and cash now;
- the account's non-trade activities (dividends, fees, splits it applied);
- the broker's trading calendar over the same span.

Saved under research/data/raw/alpaca_bots/<UTC date>/ with a manifest. The data
is git-ignored; only the manifest is tracked. No account number is saved.

Run from the repo root:
    python research/workstreams/ws-00/pull_bot_accounts.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()

import json  # noqa: E402
from datetime import date, datetime, timedelta, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab0 import manifest  # noqa: E402

RAW = Path(__file__).resolve().parents[2] / "data" / "raw"
SNAPSHOT = RAW / "prod_snapshot" / "2026-12-02"
START = date(2026, 8, 25)          # a week before the first bot run (1 Sep 2026)
PAGE = 500                         # Alpaca's maximum orders per call


def _plain(value):
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    return str(getattr(value, "value", value))


def _order(o) -> dict:
    keep = ("id", "client_order_id", "symbol", "side", "type", "time_in_force", "status",
            "qty", "notional", "filled_qty", "filled_avg_price", "created_at", "submitted_at",
            "filled_at", "canceled_at", "expired_at", "failed_at", "extended_hours")
    return {k: _plain(getattr(o, k, None)) for k in keep}


def all_orders(client) -> list[dict]:
    """Every order since START, oldest first, walking forward a page at a time."""
    from alpaca.trading.enums import QueryOrderStatus
    from alpaca.trading.requests import GetOrdersRequest

    out, seen = [], set()
    after = datetime(START.year, START.month, START.day, tzinfo=timezone.utc)
    while True:
        page = client.get_orders(filter=GetOrdersRequest(
            status=QueryOrderStatus.ALL, limit=PAGE, after=after, direction="asc"))
        fresh = [o for o in page if str(o.id) not in seen]
        if not fresh:
            return out
        for o in fresh:
            seen.add(str(o.id))
            out.append(_order(o))
        if len(page) < PAGE:
            return out
        after = max(o.submitted_at for o in fresh)


def main() -> int:
    from engine.bot import accounts, equity_sync
    from engine.data_sources.alpaca_client import all_positions, from_alpaca

    pulled_at = datetime.now(timezone.utc)
    folder = RAW / "alpaca_bots" / pulled_at.date().isoformat()
    if folder.exists() and any(folder.iterdir()):
        print(f"{folder} already holds a pull. Not overwriting it.")
        return 1
    folder.mkdir(parents=True, exist_ok=True)

    configs = manifest.read_rows(SNAPSHOT, "table.bot_config")
    end = pulled_at.date() + timedelta(days=1)       # exclusive
    entries, calendar_done = [], False
    for cfg in sorted(configs, key=lambda c: c["strategy"]):
        name = cfg["strategy"]
        client, _data = accounts.clients_for(cfg["key_env_prefix"])
        accounts.assert_paper(client)

        orders = all_orders(client)
        entries.append(manifest.write_rows(
            folder, f"{name}.orders", orders,
            query=f"get_orders(status=all, after={START}, asc), paged by {PAGE}"))

        official = equity_sync.fetch_official(client, START, end)
        entries.append(manifest.write_rows(
            folder, f"{name}.equity",
            [{"session": d.isoformat(), "equity": v} for d, v in sorted(official.items())],
            query=f"get_portfolio_history(1D, start={START}, end={end} exclusive)"))

        account = client.get_account()
        positions = [{"ticker": from_alpaca(p.symbol), "qty": float(p.qty or 0),
                      "market_value": float(p.market_value or 0),
                      "avg_entry_price": float(p.avg_entry_price or 0),
                      "exchange": _plain(getattr(p, "exchange", None))}
                     for p in all_positions(client)]
        entries.append(manifest.write_rows(
            folder, f"{name}.positions", positions, query="all_positions(client)"))
        entries.append(manifest.write_rows(
            folder, f"{name}.account",
            [{"equity": float(account.equity or 0), "cash": float(account.cash or 0),
              "last_equity": float(account.last_equity or 0),
              "status": _plain(account.status), "read_at": pulled_at.isoformat()}],
            query="get_account() (equity, cash, last_equity, status only)"))

        try:
            acts = client.get("/account/activities", {"after": START.isoformat(),
                                                      "direction": "asc", "page_size": 100})
            acts = [a for a in (acts or []) if a.get("activity_type") != "FILL"]
            note = "GET /v2/account/activities (non-FILL), first page of 100"
        except Exception as exc:      # report it; an unread ledger is not an empty one
            acts, note = [], f"FAILED: {type(exc).__name__}: {str(exc)[:120]}"
        entries.append(manifest.write_rows(folder, f"{name}.activities", acts, query=note))

        if not calendar_done:
            sessions = sorted(equity_sync.fetch_sessions(client, START, pulled_at.date()))
            entries.append(manifest.write_rows(
                folder, "calendar", [{"session": d.isoformat()} for d in sessions],
                query=f"get_calendar({START}..{pulled_at.date()})"))
            calendar_done = True

        filled = sum(1 for o in orders if o["status"] == "filled")
        print(f"{name:22} orders {len(orders):>4} (filled {filled:>4})  equity days "
              f"{len(official):>3}  positions {len(positions):>3}  activities {len(acts):>3}  "
              f"{'' if 'FAILED' not in note else note}")

    path = manifest.record(folder, source="Alpaca paper accounts, one per strategy, read-only",
                           entries=entries, pulled_at=pulled_at)
    print(f"{len(entries)} files -> {folder}\nmanifest: {path}")
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
