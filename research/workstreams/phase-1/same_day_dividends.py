"""Where two cash dividends of one share have the same ex-date, does the fully
adjusted series carry both? (the owner, 4 Dec 2026, after the dividend check found
Cracker Barrel's July 2017 dividends in the series as one step of 1.21 where
its filings give 4.70.)

This is a SEARCH, to count how far the fault goes. Nothing is corrected and no
series is changed.

What it does:
  1. Asks Alpaca's corporate actions for every cash dividend of every symbol
     the lab has a price file for, 2016 to November 2026, and saves the answer
     once. Read only, in the window, no faster than 100 calls a minute
     (research/lab/pull.py). A dry run prints the call count first; the count
     is a floor, because an answer of more than 1,000 rows comes in pages.
  2. Finds every symbol and day with two or more cash dividends.
  3. Reads what the fully adjusted series shows on that day: the step in its
     dividend factor (research.lab.dividends.implied), and says whether the
     step is the two together, one of them, or neither.
  4. As a second count, does the same for every single dividend Alpaca lists.

Alpaca's own list is not the companies' filings. It is used here only to find
the days; whether a dividend was really declared is the filings' to say
(dividend_check_2016.py).

FACTORS ONLY. The series is read as adjustment factors, one day at a time, and
one raw close for each step. No price change is read and no return.

    RESEARCH_DATA_ROOT=<data> python research/workstreams/phase-1/same_day_dividends.py --dry-run
    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/same_day_dividends.py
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
from datetime import date, datetime, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import dividends, engine_pin  # noqa: E402
from research.lab0 import manifest  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "same_day_dividends.json"
REPO_RAW = HERE.parents[1] / "data" / "raw"
START, END = "2016-01-01", "2026-11-30"          # matched by Alpaca against the day a dividend is processed
SAVED = "cash_dividends_2016-01-01_to_2026-11-30.json"
SYMBOLS_PER_CALL = 100
PULLS = ("phase1_2016", "phase1_2016_earlier")
LOCK = date(2021, 9, 1)


def folder() -> Path:
    return paths.raw("alpaca", "corporate_actions")


def price_files() -> list[dict]:
    """One entry for each raw price file of the two pulls: its pull, key and the symbol it was asked as."""
    out = []
    for pull_name in PULLS:
        for path in sorted(paths.must_exist(paths.raw("alpaca", pull_name, "raw")).glob("*.json")):
            if path.name == manifest.MANIFEST:
                continue
            out.append({"pull": pull_name, "path": path})
    return out


def near(amount: float, target: float) -> bool:
    return abs(amount - target) <= max(dividends.WITHIN, dividends.WITHIN_SHARE * target)


def main() -> int:
    files = price_files()
    symbols = set()
    for entry in files:
        payload = json.loads(entry["path"].read_text(encoding="utf-8"))
        entry.update({"key": payload["key"], "symbol": payload["symbol"]})
        symbols.add(payload["symbol"])
    symbols = sorted(symbols)
    saved = folder() / SAVED
    batches = -(-len(symbols) // SYMBOLS_PER_CALL)
    now = datetime.now(timezone.utc)
    print(f"price files: {len(files)} | symbols: {len(symbols)} | calls to make now: "
          f"{0 if saved.is_file() else f'at least {batches} (one for each {SYMBOLS_PER_CALL} symbols, and one more for each further 1,000 rows of an answer)'}")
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
        rows = []
        for i in range(0, len(symbols), SYMBOLS_PER_CALL):
            if not pull.in_window(datetime.now(timezone.utc)):
                print("the window closed part-way: nothing saved")
                return 3
            params = {"symbols": ",".join(symbols[i:i + SYMBOLS_PER_CALL]), "start": START, "end": END,
                      "types": "cash_dividend", "limit": 1000}
            while True:
                pacer.wait()
                response = requests.get(alpaca_client._CORPORATE_ACTIONS_URL, params=params, timeout=30,
                                        headers={"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": secret})
                response.raise_for_status()          # an outage must not read as "no dividends"
                body = response.json()
                rows += (body.get("corporate_actions") or {}).get("cash_dividends") or []
                token = body.get("next_page_token")
                if not token:
                    break
                params = {**params, "page_token": token}
            print(f"  symbols {i + 1} to {min(i + SYMBOLS_PER_CALL, len(symbols))}: {pacer.calls} calls so far, {len(rows)} rows", flush=True)
        made = pacer.calls
        partial = saved.with_name(saved.name + ".part")
        partial.write_text(json.dumps({"asked_utc": now.isoformat(), "start": START, "end": END, "types": "cash_dividend",
                                       "symbols_asked": len(symbols), "calls": made, "rows": rows}), encoding="utf-8")
        os.replace(partial, saved)
        home = REPO_RAW / "alpaca" / "corporate_actions"
        kept = json.loads((home / manifest.MANIFEST).read_text(encoding="utf-8"))["files"]
        entries = [{"file": f["file"], "rows": f["rows"], "query": f["query"]} for f in kept if f["file"] != SAVED]
        entries.append({"file": SAVED, "rows": len(rows),
                        "query": f"types=cash_dividend, start={START}, end={END}, {len(symbols)} symbols, {made} calls"})
        recorded = manifest.record(folder(), pulled_at=datetime.now(timezone.utc),
                                   source="Alpaca corporate actions (cash dividends) and the raw closes of the days before "
                                          "their ex-dates, read only, by research/workstreams/phase-1",
                                   entries=entries)
        if home.resolve() != folder().resolve():
            os.replace(recorded, home / manifest.MANIFEST)

    answer = json.loads(saved.read_text(encoding="utf-8"))
    by_symbol: dict[str, dict[str, list[dict]]] = {}
    seen_ids = set()
    for row in answer["rows"]:
        if row.get("id") in seen_ids:
            continue
        seen_ids.add(row.get("id"))
        by_symbol.setdefault(row.get("symbol", ""), {}).setdefault(row.get("ex_date", ""), []).append(row)

    members: dict[str, set[str]] = {}
    for index in ("sp500", "sp400"):
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        for month, key in zip(table["month"], table["key"]):
            members.setdefault(key, set()).add(month)

    pairs, singles = [], Counter()
    singles_absent = []
    done: set[tuple[str, str]] = set()             # (symbol, ex-date) already judged, from another file with the same bars
    for entry in files:
        listed = by_symbol.get(entry["symbol"])
        if not listed:
            continue
        raw = json.loads(entry["path"].read_text(encoding="utf-8"))["rows"]
        kind = entry["path"].parent.parent
        split = {r[0]: r[1] for r in json.loads((kind / "split" / entry["path"].name).read_text(encoding="utf-8"))["rows"]}
        adjusted = {r[0]: r[1] for r in json.loads((kind / "all" / entry["path"].name).read_text(encoding="utf-8"))["rows"]}
        rows = [r for r in raw if r[0] in split and r[0] in adjusted]
        if len(rows) < 2:
            continue
        days = [date.fromisoformat(r[0]) for r in rows]
        steps = {s["ex_date"].isoformat(): s["amount"]
                 for s in dividends.implied(days, [r[1] for r in rows], [split[r[0]] for r in rows], [adjusted[r[0]] for r in rows])}
        first_day, traded = rows[0][0], {r[0] for r in rows}
        for ex_date, items in sorted(listed.items()):
            if ex_date <= first_day or ex_date not in traded or (entry["symbol"], ex_date) in done:
                continue                      # the step of the file's first day cannot be seen; another company's days are not this file's
            done.add((entry["symbol"], ex_date))
            rates = [float(item["rate"]) for item in items]
            step = steps.get(ex_date)
            if len(items) == 1:
                if rates[0] < dividends.TOO_SMALL:
                    singles["too small to judge"] += 1
                elif step is not None and near(step, rates[0]):
                    singles["in the series"] += 1
                else:
                    singles["not in the series"] += 1
                    singles_absent.append({"key": entry["key"], "symbol": entry["symbol"], "ex_date": ex_date, "rate": rates[0],
                                           "step": round(step, 4) if step is not None else None})
                continue
            total = sum(rates)
            if step is None:
                what = "no step at all"
            elif near(step, total):
                what = "both in the series"
            elif any(near(step, rate) for rate in rates):
                what = "one of them only"
            else:
                what = "a step that fits neither"
            month = ex_date[:7]
            pairs.append({"key": entry["key"], "symbol": entry["symbol"], "pull": entry["pull"], "ex_date": ex_date,
                          "rates": rates, "special": [item.get("special") for item in items], "together": round(total, 4),
                          "step": round(step, 4) if step is not None else None, "what": what,
                          "left_out": round(total - step, 4) if step is not None and what == "one of them only" else None,
                          "an_index_member_that_month": month in members.get(entry["key"], set()),
                          "before_september_2021": date.fromisoformat(ex_date) < LOCK})

    by_what = Counter(pair["what"] for pair in pairs)
    one_only = [pair for pair in pairs if pair["what"] == "one of them only"]
    ex_dates = sorted(day for dates in by_symbol.values() for day in dates if day)
    out = {"run": engine_pin.stamp(), "alpaca_calls_made_now": made, "calls_when_asked": answer.get("calls"),
           "asked_utc": answer["asked_utc"], "asked": {"start": START, "end": END, "symbols": answer["symbols_asked"]},
           "rows": len(seen_ids), "symbols_with_a_dividend": len(by_symbol),
           "ex_dates_run": [ex_dates[0], ex_dates[-1]] if ex_dates else None,
           "dividends_by_ex_year": dict(sorted(Counter(day[:4] for day in ex_dates).items())),
           "two_or_more_on_one_day": {"days": len(pairs), "names": len({pair["key"] for pair in pairs}), "by_what": dict(by_what)},
           "one_of_them_only": {
               "days": len(one_only), "names": sorted({pair["key"] for pair in one_only}),
               "before_september_2021": sum(pair["before_september_2021"] for pair in one_only),
               "before_september_2021_and_an_index_member_that_month":
                   sum(pair["before_september_2021"] and pair["an_index_member_that_month"] for pair in one_only),
               "from_september_2021_and_an_index_member_that_month":
                   sum(not pair["before_september_2021"] and pair["an_index_member_that_month"] for pair in one_only),
               "by_year": dict(sorted(Counter(pair["ex_date"][:4] for pair in one_only).items()))},
           "single_dividends": dict(singles), "single_dividends_not_in_the_series": singles_absent, "pairs": pairs}
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    print(f"Alpaca calls made now: {made} | cash dividends listed: {len(seen_ids)} for {len(by_symbol)} symbols, ex-dates "
          f"{out['ex_dates_run']}")
    print(f"days with two or more dividends of one share: {len(pairs)} in {out['two_or_more_on_one_day']['names']} names | "
          f"what the series shows: {dict(by_what)}")
    print(f"one of them only: {out['one_of_them_only']['days']} days in {len(out['one_of_them_only']['names'])} names | "
          f"before September 2021: {out['one_of_them_only']['before_september_2021']} "
          f"({out['one_of_them_only']['before_september_2021_and_an_index_member_that_month']} while an index member) | "
          f"from September 2021 while a member: {out['one_of_them_only']['from_september_2021_and_an_index_member_that_month']}")
    print(f"single dividends: {dict(singles)}")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main())
