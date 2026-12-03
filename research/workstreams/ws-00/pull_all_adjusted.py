"""
Return panel, step 1: fully adjusted closes ("all": splits, dividends and the
spin-offs Alpaca knows) for every name, for total returns.

Each name is asked for exactly as its raw and split-adjusted closes were
(pull_split_bars.py): same symbol, same "as of" date, same span. Only the
adjustment differs, so the three series are the same company by construction.

Saved one file per name under research/data/raw/alpaca/all_adjusted/. A name
already saved is skipped. Nothing is computed here.

Run from the repo root, after pull_split_bars.py:
    python research/workstreams/ws-00/pull_all_adjusted.py 2026-12-02
"""
from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from pathlib import Path

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()
os.environ["PRICE_HISTORY_SOURCE"] = "alpaca"

from engine import config  # noqa: F401,E402
from engine.data_sources import alpaca_client  # noqa: E402
from research.lab0 import manifest, past_prices  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pull_past_members import RAW, wide_span  # noqa: E402

SOURCE = RAW / "alpaca" / "raw_and_split"
FOLDER = RAW / "alpaca" / "all_adjusted"
WORKERS = 3


def main(snapshot_date: str) -> int:
    lo, hi = wide_span(RAW / "prod_snapshot" / snapshot_date)
    FOLDER.mkdir(parents=True, exist_ok=True)
    client = alpaca_client._data_client()
    jobs = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(SOURCE.glob("*.json"))
            if p.name != manifest.MANIFEST]
    print(f"{len(jobs)} names | fully adjusted closes {lo} -> {hi}", flush=True)
    errors, empty = {}, []

    def pull(job) -> None:
        key = job["key"]
        path = FOLDER / f"{past_prices.file_stem(key)}.json"
        if path.is_file():
            return
        try:
            asof = date.fromisoformat(job["asof"]) if job["asof"] else None
            frame = past_prices.plain_bars(job["symbol"], lo, hi, client, adjustment="all", asof=asof)
            if frame.empty:
                empty.append(key)
            partial = path.with_name(path.name + ".part")
            partial.write_bytes(json.dumps(
                {"key": key, "symbol": job["symbol"], "asof": job["asof"], "columns": ["date", "all_close"],
                 "rows": [[d.isoformat(), float(c)] for d, c in zip(frame.index, frame["close"])]},
                separators=(",", ":")).encode("utf-8"))
            os.replace(partial, path)
        except Exception as exc:  # noqa: BLE001 - named in the report
            errors[key] = f"{type(exc).__name__}: {str(exc)[:120]}"

    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for i, _ in enumerate(pool.map(pull, jobs), start=1):
            if i % 100 == 0:
                print(f"  {i}/{len(jobs)}", flush=True)

    files = sorted(p.name for p in FOLDER.glob("*.json") if p.name != manifest.MANIFEST)
    manifest.record(FOLDER, source="Alpaca daily closes, adjustment=all, same request as raw_and_split otherwise",
                    pulled_at=datetime.now(timezone.utc),
                    entries=[{"file": f, "rows": 1, "query": f"StockBarsRequest(adjustment=all, {lo}..{hi})"}
                             for f in files])
    print(f"{len(files)} files | empty: {empty} | errors: {errors}")
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
