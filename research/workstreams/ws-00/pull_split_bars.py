"""
Split test (registry WS00-S1), step 1: raw and split-adjusted closes for every
name, side by side.

The corrected market cap needs the raw close (the price that really traded on
the as-of date). And the ratio raw / split-adjusted, day by day, gives every
split and its size without a second data source: the ratio steps on each split.

For today's names the symbol is resolved as of today, as the engine does. For a
past member it is resolved as of its last member date or 15 or 45 days earlier,
whichever gives the longest history (see past_prices.longest_bars).

Saved one file per name under research/data/raw/alpaca/raw_and_split/. A name
already saved is skipped. Nothing is computed here.

Run from the repo root:
    python research/workstreams/ws-00/pull_split_bars.py 2026-12-02
"""
from __future__ import annotations

import csv
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()
os.environ["PRICE_HISTORY_SOURCE"] = "alpaca"

from engine import config  # noqa: F401,E402
from engine import universe  # noqa: E402
from engine.data_sources import alpaca_client  # noqa: E402
from research.lab0 import manifest, past_prices  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pull_past_members import RAW, wide_span  # noqa: E402

HERE = Path(__file__).resolve().parent
FOLDER = RAW / "alpaca" / "raw_and_split"
WORKERS = 3


def save(key: str, symbol: str, asof, frames: dict) -> None:
    days = sorted(set(frames["raw"].index) | set(frames["split"].index))
    rows = [[d.isoformat(),
             float(frames["raw"]["close"][d]) if d in frames["raw"].index else None,
             float(frames["split"]["close"][d]) if d in frames["split"].index else None] for d in days]
    path = FOLDER / f"{past_prices.file_stem(key)}.json"
    partial = path.with_name(path.name + ".part")
    partial.write_bytes(json.dumps({"key": key, "symbol": symbol, "asof": asof.isoformat() if asof else None,
                                    "columns": ["date", "raw_close", "split_close"], "rows": rows},
                                   separators=(",", ":")).encode("utf-8"))
    os.replace(partial, path)


def main(snapshot_date: str) -> int:
    lo, hi = wide_span(RAW / "prod_snapshot" / snapshot_date)
    FOLDER.mkdir(parents=True, exist_ok=True)
    client = alpaca_client._data_client()
    jobs = [(t, alpaca_client.to_alpaca(t), [None])
            for t in sorted(set(universe.tickers("sp500")) | set(universe.tickers("sp400")))]
    with open(HERE / "past_members.csv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["status"] != "ok":
                continue
            last, first = date.fromisoformat(row["last_member"]), date.fromisoformat(row["first_member"])
            asofs = [last] + [d for d in (last - timedelta(days=15), last - timedelta(days=45)) if d >= first]
            jobs.append((row["key"], row["ticker"], asofs))
    print(f"{len(jobs)} names | closes {lo} -> {hi}", flush=True)

    errors, empty = {}, []

    def pull(job) -> None:
        key, symbol, asofs = job
        if (FOLDER / f"{past_prices.file_stem(key)}.json").is_file():
            return
        try:
            best, used = None, None
            for asof in asofs:
                frames = {adjustment: past_prices.plain_bars(symbol, lo, hi, client, adjustment=adjustment, asof=asof)
                          for adjustment in ("raw", "split")}
                if best is None or len(frames["raw"]) > len(best["raw"]):
                    best, used = frames, asof
            if best["raw"].empty:
                empty.append(key)
            save(key, symbol, used, best)
        except Exception as exc:  # noqa: BLE001 - named in the report
            errors[key] = f"{type(exc).__name__}: {str(exc)[:120]}"

    # Each call takes 2 to 3 seconds, so three workers stay near 70 calls a
    # minute, well under Alpaca's 200.
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for i, _ in enumerate(pool.map(pull, jobs), start=1):
            if i % 100 == 0:
                print(f"  {i}/{len(jobs)}", flush=True)

    files = sorted(p.name for p in FOLDER.glob("*.json") if p.name != manifest.MANIFEST)
    manifest.record(FOLDER, source="Alpaca daily closes, raw and split-adjusted, same request otherwise",
                    pulled_at=datetime.now(timezone.utc),
                    entries=[{"file": f, "rows": 1, "query": f"StockBarsRequest(adjustment=raw|split, {lo}..{hi})"}
                             for f in files])
    print(f"{len(files)} files | empty: {empty} | errors: {errors}")
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
