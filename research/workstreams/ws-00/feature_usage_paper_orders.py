"""
Feature usage audit, part 3: has the manual Paper Trading page been used?
(WS00-A1, Step 5.)

The page keeps nothing in our database: Alpaca holds the orders. So the only
trace of use is the order list of the manual paper account (the one the base
ALPACA_API_KEY opens; each bot has its own account under its own keys).

READS ONLY: the account's order list. It places, changes and cancels nothing.
It records counts and dates, never a ticker or a quantity.

Run from the repo root:
    python research/workstreams/ws-00/feature_usage_paper_orders.py
Writes research/workstreams/ws-00/results/feature_usage_paper_orders.json
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()

import json  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import datetime, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

from engine.data_sources import alpaca_client  # noqa: E402

OUT = Path(__file__).resolve().parent / "results" / "feature_usage_paper_orders.json"
LIMIT = 500  # Alpaca's maximum for one call


def main() -> int:
    if not alpaca_client.is_configured():
        print("The base Alpaca keys are not set here. Nothing read.")
        return 1
    orders = alpaca_client.get_orders(status="all", limit=LIMIT)
    stamps = sorted(str(o.get("submitted_at") or o.get("created_at") or "") for o in orders)
    stamps = [s for s in stamps if s]
    result = {
        "pulled_at_utc": datetime.now(timezone.utc).isoformat(),
        "account": "manual paper account (base ALPACA_API_KEY); not a bot account",
        "orders": len(orders),
        "hit_the_limit": len(orders) >= LIMIT,
        "by_status": dict(Counter(str(o.get("status")) for o in orders)),
        "by_month": dict(sorted(Counter(s[:7] for s in stamps).items())),
        "first_order": stamps[0][:10] if stamps else None,
        "last_order": stamps[-1][:10] if stamps else None,
        "fields_seen": sorted(orders[0].keys()) if orders else [],
    }
    OUT.write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(json.dumps(result, indent=1))
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
