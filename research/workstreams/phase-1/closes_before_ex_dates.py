"""The factor each confirmed dividend implies (registry phase-1.yaml, P1-C1,
rule for run 3; the owner, 4 Dec 2026).

For a name with a cash dividend that went ex between Phase 0's price pull and
the lab's (results/dividends_between_pulls.json), the factor is

    1 - rate / P

with `rate` the dividend a share as Alpaca's corporate actions give it and P
the RAW close of the last trading day before the ex-date. The factors of more
than one dividend are multiplied.

The lab's price files stop on 30 November 2026 and the ex-dates are 2, 3 and 4
December, so P is not in them. This script asks Alpaca once for the raw daily
bars of 1 to 3 December 2026 for those names, saves the answer, and writes the
factors. One call, read only, in the window, by the rules of every pull
(research/lab/pull.py).

NO RETURN IS COMPUTED. One close of one day is read for each dividend.

    RESEARCH_DATA_ROOT=<data> python research/workstreams/phase-1/closes_before_ex_dates.py --dry-run
    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/closes_before_ex_dates.py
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
from datetime import datetime, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import engine_pin  # noqa: E402
from research.lab0 import manifest, past_prices  # noqa: E402

HERE = Path(__file__).resolve().parent
DIVIDENDS = HERE / "results" / "dividends_between_pulls.json"
OUT = HERE / "results" / "closes_before_ex_dates.json"
REPO_RAW = HERE.parents[1] / "data" / "raw"
SAVED = "raw_closes_2026-12-01_to_2026-12-03.json"
FIRST, LAST = "2026-12-01", "2026-12-03"


def folder() -> Path:
    return paths.raw("alpaca", "corporate_actions")


def main() -> int:
    names = json.loads(DIVIDENDS.read_text(encoding="utf-8"))["names"]
    symbol_of = {}
    for key in names:
        raw = json.loads((paths.raw("alpaca", "phase1_2016", "raw") / f"{past_prices.file_stem(key)}.json").read_text(encoding="utf-8"))
        symbol_of[key] = raw["symbol"]
    saved = folder() / SAVED
    calls = 0 if saved.is_file() else 1
    now = datetime.now(timezone.utc)
    print(f"names with a confirmed dividend between the pulls: {len(names)} | calls to make now: {calls} "
          f"(one request for all their symbols, raw daily bars {FIRST} to {LAST})")
    print(f"now {now.astimezone(pull.NZ):%a %d %b %H:%M} NZ | inside the noon-to-midnight window: {pull.in_window(now)}")
    if DRY_RUN:
        print("dry run: no key was read and no call was made")
        return 0

    if not saved.is_file():
        if not pull.in_window(now):
            print("outside the window: nothing asked")
            return 3
        from alpaca.data.requests import StockBarsRequest
        from alpaca.data.timeframe import TimeFrame

        from engine.data_sources import alpaca_client

        symbols = sorted(set(symbol_of.values()))
        request = StockBarsRequest(symbol_or_symbols=symbols, timeframe=TimeFrame.Day,
                                   start=datetime(2026, 12, 1), end=datetime(2026, 12, 3, 23, 59), adjustment="raw")
        got = alpaca_client._data_client().get_stock_bars(request).data
        rows = {symbol: [[bar.timestamp.date().isoformat(), float(bar.close), float(bar.volume)] for bar in got.get(symbol, [])]
                for symbol in symbols}
        partial = saved.with_name(saved.name + ".part")
        partial.write_text(json.dumps({"asked_utc": now.isoformat(), "adjustment": "raw", "span": [FIRST, LAST],
                                       "columns": ["date", "close", "volume"], "rows": rows}, indent=1), encoding="utf-8")
        os.replace(partial, saved)
        home = REPO_RAW / "alpaca" / "corporate_actions"
        kept = json.loads((home / manifest.MANIFEST).read_text(encoding="utf-8"))["files"]
        entries = [{"file": f["file"], "rows": f["rows"], "query": f["query"]} for f in kept if f["file"] != SAVED]
        entries.append({"file": SAVED, "rows": sum(len(v) for v in rows.values()),
                        "query": f"StockBarsRequest(adjustment=raw, {FIRST}..{LAST}, {len(symbols)} symbols), one call"})
        recorded = manifest.record(folder(), pulled_at=datetime.now(timezone.utc),
                                   source="Alpaca corporate actions (cash dividends) and the raw closes of the days before "
                                          "their ex-dates, read only, by research/workstreams/phase-1",
                                   entries=entries)
        if home.resolve() != folder().resolve():
            os.replace(recorded, home / manifest.MANIFEST)

    closes = json.loads(saved.read_text(encoding="utf-8"))["rows"]
    out_names, problems = {}, []
    for key, dividends in sorted(names.items()):
        bars = {day: close for day, close, _ in closes.get(symbol_of[key], [])}
        factor, parts = 1.0, []
        for dividend in dividends:
            before = [day for day in sorted(bars) if day < dividend["ex_date"]]
            if not before:
                problems.append(f"{key}: no raw close before its ex-date {dividend['ex_date']}")
                factor = None
                break
            price = bars[before[-1]]
            part = 1 - float(dividend["rate"]) / price
            factor *= part
            parts.append({"ex_date": dividend["ex_date"], "rate": dividend["rate"], "close_before": [before[-1], price],
                          "factor": round(part, 6)})
        out_names[key] = {"symbol": symbol_of[key], "dividends": parts, "implied_factor": round(factor, 6) if factor else None}
    out = {"run": engine_pin.stamp(), "alpaca_calls_made_now": calls, "names": len(out_names), "problems": problems,
           "factor": "1 - rate / the raw close of the last trading day before the ex-date; multiplied over dividends",
           "by_name": out_names}
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())
    print(f"Alpaca calls made now: {calls} | names: {len(out_names)} | problems: {problems}")
    for key, got in out_names.items():
        shown = "; ".join(f"ex {p['ex_date']} rate {p['rate']} on the close of {p['close_before'][0]}" for p in got["dividends"])
        print(f"   {key:6s} implied factor {got['implied_factor']} | {shown}")
    print(f"wrote {OUT}")
    return 0 if not problems else 2


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main())
