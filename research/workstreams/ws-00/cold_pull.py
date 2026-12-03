"""
The cold data pull for today's S&P 500 and S&P 400 names.

For every name: its SEC company facts (downloaded once, frozen under
research/data/raw/edgar/companyfacts/) and its daily bars over the stored
validation window of its universe, loaded exactly as the engine loads them (into
the scratch database's price cache). Resumable: a name already on disk or in the
cache is not fetched again.

Writes results/cold_pull_report.json naming every name that came up short.

Run from the repo root:
    python research/workstreams/ws-00/cold_pull.py 2026-12-02
"""
from __future__ import annotations

import json
import os
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()
os.environ["PRICE_HISTORY_SOURCE"] = "alpaca"

from engine import config  # noqa: F401,E402
from engine import screener_validation as validation, universe  # noqa: E402
from research.lab0 import edgar_raw, load, manifest  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gate1_loop_equality import HORIZON, RAW, sec_ticker_listing  # noqa: E402

OUT = Path(__file__).resolve().parent / "results"
BATCH = 25


def main(snapshot_date: str) -> int:
    snapshot = RAW / "prod_snapshot" / snapshot_date
    stored = {r["cache_key"].split(":")[1]: json.loads(r["value_json"])
              for r in manifest.read_rows(snapshot, "api_cache.universe_validation")}
    profile_rows = manifest.read_rows(snapshot, "api_cache.profile")
    ciks = edgar_raw.ticker_map(sec_ticker_listing())
    facts_folder = RAW / "edgar" / "companyfacts"

    report = {}
    for name in ("sp500", "sp400"):
        start = date.fromisoformat(stored[name]["window_start"])
        end = date.fromisoformat(stored[name]["window_end"])
        span_lo = start - timedelta(days=validation._PRICE_WARMUP_DAYS)
        span_hi = min(end + timedelta(days=HORIZON), date.today())
        tickers = list(universe.tickers(name))
        print(f"\n{name}: {len(tickers)} names, prices {span_lo} -> {span_hi}", flush=True)

        total = {"n_requested": 0, "n_loaded": 0, "no_cik": [], "facts_error": {},
                 "no_prices": [], "price_error": {}, "no_profile": [], "short_history": {}}
        began = time.time()
        for i in range(0, len(tickers), BATCH):
            names, part = load.current_names(
                tickers[i:i + BATCH], span_lo, span_hi, cik_by_ticker=ciks,
                profile_rows=profile_rows, edgar_folder=facts_folder)
            for key in ("n_requested", "n_loaded"):
                total[key] += part[key]
            for key in ("no_cik", "no_prices", "no_profile"):
                total[key] += part[key]
            for key in ("facts_error", "price_error"):
                total[key].update(part[key])
            for ticker, data in names.items():
                # a price history that starts well after the span does: a later listing
                if not data.prices.empty and (min(data.prices.index) - span_lo).days > 10:
                    total["short_history"][ticker] = min(data.prices.index).isoformat()
            done = min(i + BATCH, len(tickers))
            rate = done / max(time.time() - began, 1e-9)
            print(f"  {done}/{len(tickers)}  ~{(len(tickers) - done) / rate / 60:.0f} min left", flush=True)
        report[name] = {"window": [start.isoformat(), end.isoformat()],
                        "price_span": [span_lo.isoformat(), span_hi.isoformat()], **total}
        print(f"  loaded {total['n_loaded']} of {total['n_requested']} | no CIK {total['no_cik']} | "
              f"facts errors {len(total['facts_error'])} | no prices {total['no_prices']} | "
              f"price errors {len(total['price_error'])} | later listings {len(total['short_history'])}",
              flush=True)

    pulled_at = datetime.now(timezone.utc)
    files = sorted(p.name for p in facts_folder.iterdir() if p.name.endswith(".json.gz"))
    manifest.record(facts_folder, source="SEC EDGAR companyfacts API (data.sec.gov)", pulled_at=pulled_at,
                    entries=[{"file": f, "rows": 1,
                              "query": f"https://data.sec.gov/api/xbrl/companyfacts/{f[:-8]}.json"}
                             for f in files])
    manifest.record(RAW / "edgar", source="SEC EDGAR", pulled_at=pulled_at,
                    entries=[{"file": "company_tickers.json", "rows": len(ciks),
                              "query": "https://www.sec.gov/files/company_tickers.json"}])
    size_mb = sum((facts_folder / f).stat().st_size for f in files) / 1_048_576
    print(f"\nSEC company facts on disk: {len(files)} files, {size_mb:.0f} MB (manifest written)")

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "cold_pull_report.json").write_text(json.dumps(
        {"snapshot": snapshot_date, "pulled_at": pulled_at.isoformat(),
         "companyfacts_files": len(files), "companyfacts_mb": round(size_mb, 1), **report},
        indent=2), encoding="utf-8")
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
