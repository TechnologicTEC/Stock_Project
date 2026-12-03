"""
Are the saved price series of the 254 past index members (2021-26) each the
company's own? (Follow-up to the 2016-2020 source test, 3 Dec 2026.)

Phase 0 pulled each past member's bars by asking Alpaca as of three dates and
keeping the longest answer (pull_past_members.py). The source test showed that
an answer asked after the last trade can be a different series. This script
replaces "longest" with the identity rule in research/lab0/identity.py:

    a series is the company's own only if its traded bars fall on dates when
    SEC's dated ticker lists carry that company's number (CIK).

Two steps:

    python research/workstreams/ws-00/past_members_series_check.py saved
    python research/workstreams/ws-00/past_members_series_check.py ask

`saved` reads only files already on disk: the saved bars (dates and volumes),
SEC's dated ticker lists, past_members.csv and the change logs. No network.
Every past member is judged, whatever its exit reason.

`ask` goes to Alpaca only for the names `saved` did not find to be the
company's own. Each is asked again as of the middle of its member span, a date
on which SEC's lists say the ticker meant this company, and the new answer is
judged the same way.

`assets` reads Alpaca's asset list once and records why its asset ID cannot be
the identity key (no dates; many past members have no record).

    python research/workstreams/ws-00/past_members_series_check.py assets

Dates and volumes only. No price is read; no return, score or IC is computed.
Writes results/past_members_series_check.json.
"""
from __future__ import annotations

import csv
import json
import os
import sys
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()
os.environ["PRICE_HISTORY_SOURCE"] = "alpaca"

from research.lab0 import identity, membership, past_prices  # noqa: E402

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[1] / "data" / "raw"
RESULT_FILE = HERE / "results" / "past_members_series_check.json"
WIKI_DATE = "2026-12-02"
PAGES = {"sp500": "sp500_changes.wikitext", "sp400": "sp400.wikitext"}
LOG_ROW_WITHIN_DAYS = 45                 # a removal is logged up to this long after the last member date
OTHER, NO_ROW = "other reason (size, spin-off, rename)", "no removal row found"
LONGEST_HORIZON_DAYS = 365               # 252 trading days, the longest Phase 0 horizon, in calendar days


def past_members() -> list[dict]:
    with open(HERE / "past_members.csv", encoding="utf-8", newline="") as handle:
        return [row for row in csv.DictReader(handle) if row["status"] == "ok"]


def removal_rows() -> dict[str, list[membership.Change]]:
    out = {}
    for index, page in PAGES.items():
        text = (RAW / "wikipedia" / WIKI_DATE / page).read_text(encoding="utf-8")
        out[index] = [c for c in membership.parse_changes(text) if c.removed]
    return out


def exit_reason(row: dict, removals: dict[str, list[membership.Change]]) -> tuple[str, str | None]:
    """(how it left, the log's removal date) for a past member, from the change
    log row that removed its ticker soon after its last member date."""
    last = date.fromisoformat(row["last_member"])
    for index in row["indexes"].replace(";", ",").replace("|", ",").split(","):
        for change in removals.get(index.strip(), []):
            same = change.removed.replace(".", "-") == row["ticker"].replace(".", "-")
            if same and last <= change.date <= last + timedelta(days=LOG_ROW_WITHIN_DAYS):
                return membership.exit_kind(change) or OTHER, change.date.isoformat()
    return NO_ROW, None


def saved_bars(key: str) -> tuple[list[tuple[date, float | None]], str | None]:
    path = RAW / "alpaca" / "past_members" / f"{past_prices.file_stem(key)}.json"
    if not path.is_file():
        return [], None
    saved = json.loads(path.read_text(encoding="utf-8"))
    return [(date.fromisoformat(r["date"]), r.get("volume")) for r in saved["rows"]], saved["mode"]


def iso(value):
    return value.isoformat() if isinstance(value, date) else value


def judge(bars, row: dict, span: dict | None) -> dict:
    if span is None:
        return {"verdict": "no SEC record", "bars": len(bars)}
    verdict = identity.series_verdict(bars, date.fromisoformat(row["first_member"]),
                                      date.fromisoformat(row["last_member"]), span)
    # Where the series stops being the company's own, and how far that is from
    # its last member date: nearer than the longest horizon, a Phase 0 forward
    # return could have read it.
    bad_from = verdict["first_foreign_bar"]
    if verdict["verdict"] == identity.PADDED:
        bad_from = next(day for day, _ in sorted(bars) if day > verdict["last_traded"])
    if bad_from:
        gap = (bad_from - date.fromisoformat(row["last_member"])).days
        verdict["not_its_own_from"] = bad_from
        verdict["days_after_last_member_date"] = gap
        verdict["inside_the_longest_horizon"] = gap <= LONGEST_HORIZON_DAYS
    return {k: iso(v) for k, v in verdict.items()}


def check_saved() -> int:
    history = identity.load_history(RAW / "sec_ticker_history")
    removals = removal_rows()
    rows = []
    for row in past_members():
        bars, mode = saved_bars(row["key"])
        span = identity.listed_span(row["cik"], history)
        how, removed = exit_reason(row, removals)
        verdict = judge(bars, row, span)
        last_traded = verdict.get("last_traded")
        rows.append({"key": row["key"], "ticker": row["ticker"], "cik": row["cik"], "name": row["log_name"],
                     "indexes": row["indexes"], "first_member": row["first_member"], "last_member": row["last_member"],
                     "how_it_left": how, "removed": removed, "saved_mode": mode,
                     "sec_listed": {k: iso(v) for k, v in span.items()} if span else None,
                     "last_trade_before_last_member_date": bool(last_traded and last_traded < row["last_member"]),
                     "saved": verdict})
    by_verdict = Counter(r["saved"]["verdict"] for r in rows)
    by_reason = {how: dict(Counter(r["saved"]["verdict"] for r in rows if r["how_it_left"] == how))
                 for how in sorted({r["how_it_left"] for r in rows})}
    out = {"made_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "rule": "identity.series_verdict: traded bars must fall on dates when SEC's dated lists carry the company number",
           "what_was_read": "bar dates and volumes, SEC's dated ticker lists, the change logs; no price, return, score or IC",
           "sec_copies": len(history), "sec_first_copy": history[0][0].isoformat(), "sec_last_copy": history[-1][0].isoformat(),
           "summary": {"names": len(rows), "saved_series_by_verdict": dict(by_verdict), "by_how_it_left": by_reason,
                       "asked_after_the_last_trade": sum(1 for r in rows if r["last_trade_before_last_member_date"])},
           "rows": rows}
    RESULT_FILE.write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    guard.assert_scratch()
    print(f"{len(rows)} past members judged from saved files. By verdict: {dict(by_verdict)}")
    for how, counts in by_reason.items():
        print(f"   {how:40} {counts}")
    print("   last trade before the last member date (so one as-of date was after the last trade):",
          out["summary"]["asked_after_the_last_trade"])
    for r in rows:
        if r["saved"]["verdict"] != identity.OWN:
            s = r["saved"]
            print(f"   {s['verdict']:11} {r['key']:16} {r['how_it_left'][:22]:22} member to {r['last_member']} | "
                  f"last traded {s.get('last_traded')} | last bar {s.get('last')} | padded {s.get('padded_bars')} | "
                  f"traded before/after listing {s.get('traded_before_listing')}/{s.get('traded_after_listing')} | "
                  f"SEC listed to {r['sec_listed']['last_seen'] if r['sec_listed'] else None} | "
                  f"not its own from {s.get('not_its_own_from')} ({s.get('days_after_last_member_date')} days after)")
    return 0


def ask() -> int:
    from engine import config  # noqa: F401  (loads the keys)
    from engine.data_sources import alpaca_client

    out = json.loads(RESULT_FILE.read_text(encoding="utf-8"))
    history = identity.load_history(RAW / "sec_ticker_history")
    client = alpaca_client._data_client()
    by_key = {row["key"]: row for row in past_members()}
    calls = 0
    for r in out["rows"]:
        if r["saved"]["verdict"] == identity.OWN:
            continue
        row = by_key[r["key"]]
        first, last = date.fromisoformat(row["first_member"]), date.fromisoformat(row["last_member"])
        asof = first + (last - first) / 2
        lo, hi = date.fromisoformat(r["saved"]["first"]), date.fromisoformat(r["saved"]["last"])
        try:
            frame = past_prices.plain_bars(row["ticker"], lo, hi, client, adjustment=r["saved_mode"] or "split", asof=asof)
            calls += 1
            bars = [(day, volume) for day, volume in zip(frame.index, frame["volume"])]
            verdict = judge(bars, row, identity.listed_span(row["cik"], history))
            r["asked_again"] = {"asof": asof.isoformat(), **verdict}
        except Exception as exc:  # noqa: BLE001 - recorded
            calls += 1
            r["asked_again"] = {"asof": asof.isoformat(), "error": f"{type(exc).__name__}: {str(exc)[:160]}"}
        a = r["asked_again"]
        print(f"{r['key']:16} saved: {r['saved']['verdict']:11} last bar {r['saved']['last']} | asked again as of {a['asof']}: "
              f"{a.get('verdict', a.get('error'))} bars {a.get('bars')} {a.get('first')} -> {a.get('last')} "
              f"last traded {a.get('last_traded')}", flush=True)
    again = Counter(r["asked_again"].get("verdict", "error") for r in out["rows"] if "asked_again" in r)
    out["summary"]["asked_again"] = {"names": sum(again.values()), "by_verdict": dict(again), "alpaca_calls": calls,
                                     "asked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    RESULT_FILE.write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    guard.assert_scratch()
    print(f"asked again: {sum(again.values())} names, {dict(again)}. Alpaca calls: {calls}.")
    return 0


def assets() -> int:
    """Why Alpaca's asset ID is not the identity key: read its asset list once
    (reference data, read-only) and record what a record holds and how many
    past members have one."""
    from engine import config  # noqa: F401  (loads the keys)
    from engine.data_sources import alpaca_client

    out = json.loads(RESULT_FILE.read_text(encoding="utf-8"))
    client = alpaca_client._trading_client()
    records, counts = {}, {}
    for status in ("active", "inactive"):
        rows = client.get("/assets", {"status": status, "asset_class": "us_equity"})
        counts[status] = len(rows)
        for a in rows:
            records.setdefault(a["symbol"], []).append({"name": a.get("name"), "status": a.get("status")})
        fields = sorted(rows[0].keys())
    tickers = {r["key"]: r["ticker"].replace("-", ".") for r in out["rows"]}
    missing = sorted(key for key, t in tickers.items() if t not in records)
    not_own = {r["key"]: records.get(tickers[r["key"]], []) for r in out["rows"] if r["saved"]["verdict"] != identity.OWN}
    out["summary"]["alpaca_asset_list"] = {
        "read_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "calls": 2,
        "records": counts, "fields_of_a_record": fields,
        "has_a_date_field": any("date" in f or "listed" in f for f in fields),
        "symbols_with_more_than_one_record": sum(1 for v in records.values() if len(v) > 1),
        "past_members_with_no_record": len(missing), "past_members": len(tickers), "names_with_no_record": missing,
        "records_for_the_names_not_found_to_be_own": not_own}
    RESULT_FILE.write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    guard.assert_scratch()
    a = out["summary"]["alpaca_asset_list"]
    print(f"asset records: {counts}; fields: {fields}")
    print(f"date field: {a['has_a_date_field']} | symbols with more than one record: {a['symbols_with_more_than_one_record']} | "
          f"past members with no record: {a['past_members_with_no_record']} of {a['past_members']}")
    for key, recs in not_own.items():
        print(f"   {key:16} {recs}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "assets":
        raise SystemExit(assets())
    if len(sys.argv) == 2 and sys.argv[1] == "saved":
        raise SystemExit(check_saved())
    if len(sys.argv) == 2 and sys.argv[1] == "ask":
        raise SystemExit(ask())
    raise SystemExit(__doc__)
