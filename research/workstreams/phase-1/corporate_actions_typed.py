"""Alpaca's own typed list of corporate actions, as a HINT for sorting the
split-list events (the owner, 7 Dec 2026: "Yes, pull Alpaca's typed
corporate-actions list (about 30 read-only calls, inside the window, dry run
first) as a hint for sorting. Filings decide every ruling."). Written and
committed before it is run.

WHAT IT ASKS. One read-only question of Alpaca's market-data corporate
actions, for every symbol the lab holds a price file under, 1 January 2016 to
30 November 2026, a hundred symbols a call, these types together in one call:
forward and reverse splits, unit splits, stock dividends, spin-offs, the
three kinds of merger, name changes, redemptions, worthless removals and
rights distributions. Cash dividends are already saved and are not asked
again. One more call for each further 1,000 rows of an answer. The script
stops, saving nothing, if it would pass 40 calls.

WHAT IT DOES WITH THE ANSWER. Nothing is ruled. For each event the count
sent on to the filings (results/split_list_count.json) it lists what Alpaca
has for the key's symbols within five days of the event, by type, with the
rates. For each split-like jump with no listed event (the opposite fault,
within 10%) it lists any split, stock dividend or merger Alpaca has between
30 days before the earlier count's day and 30 days after the later one's.
The list is keyed by symbol and has no "as of": a symbol that was reused
answers for every company that had it. That is why it is a hint.

No price, no price change, no return, no score.

    RESEARCH_DATA_ROOT=<data> python research/workstreams/phase-1/corporate_actions_typed.py --dry-run
    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/corporate_actions_typed.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

DRY_RUN = "--dry-run" in sys.argv

from research.lab import paths, pull  # noqa: E402
from research.lab0 import guard  # noqa: E402

if DRY_RUN:
    guard.use_scratch(paths.scratch_db())      # no keys are read for a dry run
else:
    pull.start_up()

import json  # noqa: E402
import os  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date, datetime, timedelta, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import engine_pin, results, split_lists  # noqa: E402
from research.lab0 import manifest  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "corporate_actions_typed.json"
COUNTED = HERE / "results" / "split_list_count.json"
REPO_RAW = HERE.parents[1] / "data" / "raw"
START, END = "2016-01-01", "2026-11-30"
SAVED = "typed_2016-01-01_to_2026-11-30.json"
SYMBOLS_PER_CALL = 100
MOST_CALLS = 40
PULLS = ("phase1_2016", "phase1_2016_earlier")
TYPES = ("forward_split", "reverse_split", "unit_split", "stock_dividend", "spin_off", "cash_merger", "stock_merger",
         "stock_and_cash_merger", "name_change", "redemption", "worthless_removal", "rights_distribution")
SHARE_KINDS = ("forward_splits", "reverse_splits", "unit_splits", "stock_dividends")
MERGERS = ("cash_mergers", "stock_mergers", "stock_and_cash_mergers")
NEAR_AN_EVENT_DAYS = 5
NEAR_A_JUMP_DAYS = 30
SYMBOL_FIELDS = ("symbol", "source_symbol", "new_symbol", "acquirer_symbol", "acquiree_symbol", "old_symbol")
KEPT = ("ex_date", "process_date", "symbol", "source_symbol", "new_symbol", "old_rate", "new_rate", "source_rate", "rate",
        "acquirer_symbol", "acquiree_symbol", "acquirer_rate", "acquiree_rate", "old_symbol")


def folder() -> Path:
    return paths.raw("alpaca", "corporate_actions")


def symbols_of_keys() -> dict[str, set[str]]:
    """{key: the symbols its price files were asked as}, from the raw files of the two pulls."""
    out: dict[str, set[str]] = {}
    for pull_name in PULLS:
        for path in sorted(paths.must_exist(paths.raw("alpaca", pull_name, "raw")).glob("*.json")):
            if path.name == manifest.MANIFEST:
                continue
            payload = json.loads(path.read_text(encoding="utf-8"))
            out.setdefault(payload["key"], set()).add(payload["symbol"])
    return out


def brief(kind: str, row: dict) -> dict:
    return {"type": kind, **{field: row[field] for field in KEPT if row.get(field) is not None}}


def main() -> int:
    of_key = symbols_of_keys()
    symbols = sorted({symbol for found in of_key.values() for symbol in found})
    saved = folder() / SAVED
    batches = -(-len(symbols) // SYMBOLS_PER_CALL)
    now = datetime.now(timezone.utc)
    print(f"keys with a price file: {len(of_key)} | symbols: {len(symbols)} | types asked together: {len(TYPES)} | calls to make now: "
          f"{0 if saved.is_file() else f'at least {batches} (one for each {SYMBOLS_PER_CALL} symbols, and one more for each further 1,000 rows of an answer); never more than {MOST_CALLS}'}")
    print(f"now {now.astimezone(pull.NZ):%a %d %b %H:%M} NZ | inside the noon-to-midnight window: {pull.in_window(now)}")
    if DRY_RUN:
        print("dry run: no key was read and no call was made")
        return 0

    made = 0
    if not saved.is_file():
        if not pull.in_window(now):
            print("outside the window: nothing asked")
            return 3
        import requests

        from engine.data_sources import alpaca_client

        key, secret = alpaca_client._require_keys()
        pacer = pull.Pacer()
        answer: dict[str, list[dict]] = {}
        for i in range(0, len(symbols), SYMBOLS_PER_CALL):
            if not pull.in_window(datetime.now(timezone.utc)):
                print("the window closed part-way: nothing saved")
                return 3
            params = {"symbols": ",".join(symbols[i:i + SYMBOLS_PER_CALL]), "start": START, "end": END,
                      "types": ",".join(TYPES), "limit": 1000}
            while True:
                if pacer.calls >= MOST_CALLS:
                    print(f"STOP: {MOST_CALLS} calls made and the list is not complete. Nothing is saved.")
                    return 2
                pacer.wait()
                response = requests.get(alpaca_client._CORPORATE_ACTIONS_URL, params=params, timeout=30,
                                        headers={"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": secret})
                response.raise_for_status()          # an outage, or a type Alpaca does not know, must not read as "nothing"
                body = response.json()
                for kind, rows in (body.get("corporate_actions") or {}).items():
                    answer.setdefault(kind, []).extend(rows or [])
                token = body.get("next_page_token")
                if not token:
                    break
                params = {**params, "page_token": token}
            print(f"  symbols {i + 1} to {min(i + SYMBOLS_PER_CALL, len(symbols))}: {pacer.calls} calls so far, "
                  f"{sum(len(rows) for rows in answer.values())} rows", flush=True)
        made = pacer.calls
        n_rows = sum(len(rows) for rows in answer.values())
        partial = saved.with_name(saved.name + ".part")
        partial.write_text(json.dumps({"asked_utc": now.isoformat(), "start": START, "end": END, "types": list(TYPES),
                                       "symbols_asked": len(symbols), "calls": made, "corporate_actions": answer}), encoding="utf-8")
        os.replace(partial, saved)
        home = REPO_RAW / "alpaca" / "corporate_actions"
        kept = json.loads((home / manifest.MANIFEST).read_text(encoding="utf-8"))["files"]
        entries = [{"file": f["file"], "rows": f["rows"], "query": f["query"]} for f in kept if f["file"] != SAVED]
        entries.append({"file": SAVED, "rows": n_rows,
                        "query": f"types={','.join(TYPES)}, start={START}, end={END}, {len(symbols)} symbols, {made} calls"})
        recorded = manifest.record(folder(), pulled_at=datetime.now(timezone.utc),
                                   source="Alpaca corporate actions (cash dividends; the typed list of splits, spin-offs, mergers "
                                          "and the like) and the raw closes of the days before ex-dates, read only, by "
                                          "research/workstreams/phase-1",
                                   entries=entries)
        if home.resolve() != folder().resolve():
            os.replace(recorded, home / manifest.MANIFEST)

    held = json.loads(saved.read_text(encoding="utf-8"))
    by_symbol: dict[str, list[tuple[date, str, dict]]] = {}
    seen = set()
    by_type = Counter()
    for kind, rows in held["corporate_actions"].items():
        for row in rows:
            if (kind, row.get("id")) in seen:
                continue
            seen.add((kind, row.get("id")))
            by_type[kind] += 1
            day = row.get("ex_date") or row.get("process_date")
            if not day:
                continue
            for symbol in {row[field] for field in SYMBOL_FIELDS if row.get(field)}:
                by_symbol.setdefault(symbol, []).append((date.fromisoformat(day), kind, row))

    def near(key: str, lo: date, hi: date, kinds=None) -> list[dict]:
        found = [(day, brief(kind, row)) for symbol in sorted(of_key.get(key, ())) for day, kind, row in by_symbol.get(symbol, [])
                 if lo <= day <= hi and (kinds is None or kind in kinds)]
        unique = {json.dumps(item, sort_keys=True): (day, item) for day, item in found}
        return [item for _, item in sorted(unique.values(), key=lambda pair: (pair[0], pair[1]["type"]))]

    counted = json.loads(COUNTED.read_text(encoding="utf-8"))
    events = []
    for row in counted["events_each"]:
        day = date.fromisoformat(row["day"])
        hints = near(row["key"], day - timedelta(days=NEAR_AN_EVENT_DAYS), day + timedelta(days=NEAR_AN_EVENT_DAYS))
        events.append({"key": row["key"], "day": row["day"], "factor": row["factor"], "verdict": row["verdict"],
                       "goes_to_the_filings": row["goes_to_the_filings"], "alpaca_within_5_days": hints,
                       "alpaca_types": sorted({hint["type"] for hint in hints})})
    jumps = []
    for item in counted["the_opposite_fault"]["each_within_20_percent"]:
        if item["off"] > split_lists.SPLIT_LIKE_WITHIN + 1e-9:
            continue
        lo = date.fromisoformat(item["before"]["on"]) - timedelta(days=NEAR_A_JUMP_DAYS)
        hi = date.fromisoformat(item["after"]["on"]) + timedelta(days=NEAR_A_JUMP_DAYS)
        hints = [hint for key in item["keys"] for hint in near(key, lo, hi, kinds=SHARE_KINDS + MERGERS)]
        jumps.append({**{field: item[field] for field in ("keys", "company", "source", "before", "after", "ratio", "nearest", "band", "a_member_then")},
                      "alpaca_between_the_counts": hints, "alpaca_types": sorted({hint["type"] for hint in hints})})

    def tally(rows: list[dict]) -> dict:
        return dict(Counter(" + ".join(row["alpaca_types"]) or "nothing" for row in rows).most_common())

    to_read = [row for row in events if row["goes_to_the_filings"]]
    out = {"run": engine_pin.stamp(), "what_this_is": "a hint for sorting; it rules nothing. Keyed by symbol with no as-of: a reused symbol answers for every company that had it",
           "asked": {"start": START, "end": END, "types": list(TYPES), "symbols": len(symbols), "calls_made_this_run": made,
                     "calls_when_pulled": held["calls"], "asked_utc": held["asked_utc"]},
           "rows_by_type": dict(by_type.most_common()),
           "events": {"all": len(events), "what_alpaca_has_within_5_days": tally(events),
                      "that_go_to_the_filings": len(to_read), "of_those_what_alpaca_has": tally(to_read),
                      "by_verdict": {verdict: tally([row for row in events if row["verdict"] == verdict])
                                     for verdict in sorted({row["verdict"] for row in events})}},
           "the_opposite_fault_within_10_percent": {"jumps": len(jumps), "what_alpaca_has_between_the_counts": tally(jumps),
                                                    "of_a_member_then": tally([row for row in jumps if row["a_member_then"]])},
           "events_each": events, "jumps_each": jumps}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())

    print(f"calls made this run: {made} | rows by type: {out['rows_by_type']}")
    print(f"EVENTS: {out['events']['all']}; what Alpaca has within 5 days: {out['events']['what_alpaca_has_within_5_days']}")
    for verdict, got in out["events"]["by_verdict"].items():
        print(f"   {verdict}: {got}")
    print("\nEVERY EVENT THAT GOES TO THE FILINGS, with Alpaca's hint:")
    for row in sorted(to_read, key=lambda row: (row["verdict"], row["day"])):
        hints = "; ".join(f"{h['type']} {h.get('ex_date', '')} " + " ".join(f"{k}={v}" for k, v in h.items() if k not in ("type", "ex_date", "process_date"))
                          for h in row["alpaca_within_5_days"]) or "nothing"
        print(f"   {row['key']:10s} {row['day']} f={row['factor']:.4f} {row['verdict'][:16]:16s} | {hints}")
    print(f"\nTHE OPPOSITE FAULT (within 10%): {out['the_opposite_fault_within_10_percent']}")
    for row in jumps:
        if row["alpaca_types"]:
            hints = "; ".join(f"{h['type']} {h.get('ex_date', '')} " + " ".join(f"{k}={v}" for k, v in h.items() if k not in ("type", "ex_date", "process_date"))
                              for h in row["alpaca_between_the_counts"])
            print(f"   {'/'.join(row['keys']):14s} {row['source']:10s} {row['before']['on']} -> {row['after']['on']} x{row['ratio']:.4f} | {hints}")
    print(f"\nwrote {OUT.name}")
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main())
