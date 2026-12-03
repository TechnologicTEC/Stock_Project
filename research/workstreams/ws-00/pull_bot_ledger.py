"""
Step 6, part A: each bot account's cash ledger, read properly (WS00-BT).

pull_bot_accounts.py asked for the first 100 activities of every kind, and on
the busy accounts those 100 were nearly all fills, so dividends were missed.
This asks for the non-trade kinds only and follows the pages to the end.

READS ONLY. Saved under research/data/raw/alpaca_bots/<pull day>-ledger/.

Run from the repo root:
    python research/workstreams/ws-00/pull_bot_ledger.py 2026-12-02
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()

from collections import Counter  # noqa: E402
from datetime import datetime, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab0 import manifest  # noqa: E402

RAW = Path(__file__).resolve().parents[2] / "data" / "raw"
SNAPSHOT = RAW / "prod_snapshot" / "2026-12-02"
KINDS = "DIV,DIVCGL,DIVCGS,DIVNRA,DIVROC,DIVTXEX,FEE,INT,JNLC,JNLS,MA,NC,REORG,SPIN,SPLIT,CSD,CSW,PTC"
PAGE = 100


def ledger(client) -> list[dict]:
    out, token = [], None
    while True:
        params = {"activity_types": KINDS, "after": "2026-08-25", "direction": "asc",
                  "page_size": PAGE}
        if token:
            params["page_token"] = token
        page = client.get("/account/activities", params) or []
        out.extend(page)
        if len(page) < PAGE:
            return out
        token = page[-1]["id"]


def main(pull_day: str) -> int:
    from engine.bot import accounts

    pulled_at = datetime.now(timezone.utc)
    folder = RAW / "alpaca_bots" / f"{pull_day}-ledger"
    if folder.exists() and any(folder.iterdir()):
        print(f"{folder} already holds a pull. Not overwriting it.")
        return 1
    folder.mkdir(parents=True, exist_ok=True)
    entries = []
    for cfg in sorted(manifest.read_rows(SNAPSHOT, "table.bot_config"), key=lambda c: c["strategy"]):
        client, _data = accounts.clients_for(cfg["key_env_prefix"])
        rows = [{k: r.get(k) for k in ("activity_type", "date", "net_amount", "symbol", "qty",
                                       "per_share_amount", "description")} for r in ledger(client)]
        entries.append(manifest.write_rows(
            folder, f"{cfg['strategy']}.ledger", rows,
            query=f"GET /v2/account/activities?activity_types={KINDS}, all pages"))
        kinds = Counter(r["activity_type"] for r in rows)
        div = sum(float(r["net_amount"] or 0) for r in rows if (r["activity_type"] or "").startswith("DIV"))
        fee = sum(float(r["net_amount"] or 0) for r in rows if r["activity_type"] == "FEE")
        print(f"{cfg['strategy']:22} {len(rows):>3} rows {dict(kinds)}  dividends ${div:.2f}  fees ${fee:.2f}")
    manifest.record(folder, source="Alpaca paper accounts, non-trade activities, read-only",
                    entries=entries, pulled_at=pulled_at)
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else "2026-12-02"))
