"""Does Alpaca credit dividends to the bots' paper accounts? (review, decision 8)

READS ONLY. For each bot account it asks Alpaca for the dividend entries in the
cash ledger since the bots were funded. For SPY it also asks Alpaca's list of
corporate actions which dividends fell in the window, and compares that with
what the account that holds SPY was paid.

No order is placed, cancelled or changed. No account number is printed or kept.

Run from the repo root:
    python research/workstreams/ws-00/dividend_credit_check.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()

import json  # noqa: E402
from datetime import date, datetime, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

import requests  # noqa: E402

from research.lab0 import manifest  # noqa: E402

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[1] / "data" / "raw"
SNAPSHOT = RAW / "prod_snapshot" / "2026-12-02"
SAVED = RAW / "alpaca_bots" / "2026-12-02"
OUT = HERE / "results" / "dividend_credit_check.json"
KINDS = "DIV,DIVCGL,DIVCGS,DIVNRA,DIVROC,DIVTXEX"
FUNDED_FROM = "2026-08-25"
PAGE = 100


def dividend_rows(client) -> list[dict]:
    out, token = [], None
    while True:
        params = {"activity_types": KINDS, "after": FUNDED_FROM, "direction": "asc", "page_size": PAGE}
        if token:
            params["page_token"] = token
        page = client.get("/account/activities", params) or []
        out.extend(page)
        if len(page) < PAGE:
            return out
        token = page[-1]["id"]


def listed_cash_dividends(symbol: str, start: str, end: str) -> list[dict]:
    from engine.data_sources import alpaca_client

    key, secret = alpaca_client._require_keys()
    params = {"symbols": symbol, "start": start, "end": end, "types": "cash_dividend", "limit": 1000}
    resp = requests.get(alpaca_client._CORPORATE_ACTIONS_URL, params=params, timeout=30,
                        headers={"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": secret})
    resp.raise_for_status()
    found = (resp.json().get("corporate_actions") or {}).get("cash_dividends") or []
    return [{k: a.get(k) for k in ("symbol", "ex_date", "record_date", "payable_date", "rate", "special")}
            for a in found]


def main() -> int:
    from engine.bot import accounts

    pulled_at = datetime.now(timezone.utc)
    today = pulled_at.date().isoformat()
    folder = RAW / "alpaca_bots" / f"{today}-dividends"
    reuse = folder.exists() and any(folder.iterdir())
    if reuse:
        print(f"{folder} already holds today's pull. Reading it; Alpaca is not asked again for the ledgers.")
    folder.mkdir(parents=True, exist_ok=True)

    entries, per_account, seen_prefixes = [], {}, {}
    for cfg in sorted(manifest.read_rows(SNAPSHOT, "table.bot_config"), key=lambda c: c["strategy"]):
        name, prefix = cfg["strategy"], cfg["key_env_prefix"]
        if prefix in seen_prefixes:
            # Two strategies, one account: do not count its dividends twice.
            per_account[name] = {"same_account_as": seen_prefixes[prefix]}
            continue
        seen_prefixes[prefix] = name
        if reuse:
            rows = manifest.read_rows(folder, f"{name}.dividends")
        else:
            client, _data = accounts.clients_for(prefix)
            rows = [{k: r.get(k) for k in ("activity_type", "date", "net_amount", "symbol", "per_share_amount",
                                           "description")} for r in dividend_rows(client)]
            entries.append(manifest.write_rows(folder, f"{name}.dividends", rows,
                                               query=f"GET /v2/account/activities?activity_types={KINDS}, all pages"))
        dates = sorted(r["date"] for r in rows)
        per_account[name] = {
            "dividend_rows": len(rows),
            "dividends_usd": round(sum(float(r["net_amount"] or 0) for r in rows), 2),
            "symbols_paid": sorted({r["symbol"] for r in rows}),
            "first_paid": dates[0] if dates else None,
            "last_paid": dates[-1] if dates else None,
        }
        print(f"{name:22} {len(rows):>3} dividend rows  ${per_account[name]['dividends_usd']:.2f}")
    if not reuse:
        manifest.record(folder, source="Alpaca paper accounts, dividend activities, read-only",
                        entries=entries, pulled_at=pulled_at)

    # SPY: what Alpaca lists, against what the account holding it was paid.
    listed = listed_cash_dividends("SPY", FUNDED_FROM, today)
    spy_account = next(n for n, v in per_account.items() if "same_account_as" not in v
                       and n in ("golden_cross", "spy_harness"))
    positions = manifest.read_rows(SAVED, f"{spy_account}.positions")
    spy_qty = sum(float(p["qty"]) for p in positions if (p.get("ticker") or p.get("symbol")) == "SPY")
    if not spy_qty:
        raise SystemExit("the saved positions hold no SPY: the expected dividend cannot be priced")
    spy_paid = [r for r in manifest.read_rows(folder, f"{spy_account}.dividends") if r["symbol"] == "SPY"]
    for d in listed:
        d["expected_usd_on_the_saved_position"] = round(spy_qty * float(d["rate"]), 2)
        d["payable_date_has_passed"] = bool(d["payable_date"]) and d["payable_date"] <= today
    result = {
        "pulled_at_utc": pulled_at.isoformat(timespec="seconds"),
        "what": "dividend entries in each bot account's cash ledger since the bots were funded; read-only",
        "since": FUNDED_FROM,
        "accounts": per_account,
        "accounts_paid_a_dividend": sorted(n for n, v in per_account.items() if v.get("dividend_rows")),
        "accounts_paid_none": sorted(n for n, v in per_account.items() if v.get("dividend_rows") == 0),
        "spy": {
            "account": spy_account,
            "spy_shares_on_2_dec": round(spy_qty, 6),
            "cash_dividends_alpaca_lists": listed,
            "spy_dividend_rows_in_the_account": len(spy_paid),
            "spy_dividends_paid_usd": round(sum(float(r["net_amount"] or 0) for r in spy_paid), 2),
        },
    }
    OUT.write_text(json.dumps(result, indent=2) + chr(10), encoding="utf-8", newline=chr(10))
    guard.assert_scratch()
    print(json.dumps(result["spy"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
