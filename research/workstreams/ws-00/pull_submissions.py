"""
Pull each universe company's SEC filing index once (former names, SIC code,
filing acceptance times) into research/data/raw/edgar/submissions/.

Run from the repo root:
    python research/workstreams/ws-00/pull_submissions.py
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()

from engine import config  # noqa: F401,E402
from engine import universe  # noqa: E402
from research.lab0 import edgar_raw, manifest  # noqa: E402

RAW = Path(__file__).resolve().parents[2] / "data" / "raw" / "edgar"


def main() -> int:
    ciks = edgar_raw.ticker_map(json.loads((RAW / "company_tickers.json").read_text(encoding="utf-8")))
    folder = RAW / "submissions"
    tickers = sorted(set(universe.constituents("sp500")) | set(universe.constituents("sp400")))
    errors, no_cik = {}, []
    for i, ticker in enumerate(tickers, start=1):
        cik = ciks.get(ticker)
        if not cik:
            no_cik.append(ticker)
            continue
        try:
            edgar_raw.submissions_path(cik, folder)
        except Exception as exc:  # noqa: BLE001 - named in the report
            errors[ticker] = f"{type(exc).__name__}: {exc}"
        if i % 100 == 0:
            print(f"  {i}/{len(tickers)}", flush=True)
    files = sorted(p.name for p in folder.iterdir() if p.name.endswith(".json.gz"))
    manifest.record(folder, source="SEC EDGAR submissions API (data.sec.gov)",
                    pulled_at=datetime.now(timezone.utc),
                    entries=[{"file": f, "rows": 1,
                              "query": f"https://data.sec.gov/submissions/{f.split('.')[0]}.json"} for f in files])
    size = sum((folder / f).stat().st_size for f in files) / 1_048_576
    print(f"{len(files)} files, {size:.0f} MB | no CIK: {no_cik} | errors: {errors}")
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
