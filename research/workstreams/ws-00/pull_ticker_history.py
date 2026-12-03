"""
Pull dated copies of SEC's ticker list (company_tickers.json) from the Internet
Archive, one a month from 2021, into research/data/raw/sec_ticker_history/.

Why: SEC's live list only has companies that trade today. A past index member
(taken over, failed, renamed) is not in it, and its old ticker may now belong to
another company. A copy of the list saved at the time says which company (CIK)
held a ticker then.

No account, no key. One request per file, eight seconds apart (the archive
refuses connections when asked faster). Files already saved are skipped, so a
second run picks up what the first missed.

Run from the repo root:
    python research/workstreams/ws-00/pull_ticker_history.py
"""
from __future__ import annotations

import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()

import requests  # noqa: E402

from research.lab0 import manifest  # noqa: E402

FOLDER = Path(__file__).resolve().parents[2] / "data" / "raw" / "sec_ticker_history"
TARGET = "sec.gov/files/company_tickers.json"
HEADERS = {"User-Agent": "research-client"}


def main() -> int:
    FOLDER.mkdir(parents=True, exist_ok=True)
    listing = requests.get(
        "http://web.archive.org/cdx/search/cdx", timeout=120, headers=HEADERS,
        params={"url": TARGET, "output": "json", "from": "2021", "filter": "statuscode:200",
                "collapse": "timestamp:6"}).json()
    stamps = [row[1] for row in listing[1:]]
    print(f"{len(stamps)} monthly copies listed, {stamps[0][:8]} to {stamps[-1][:8]}", flush=True)
    failed = {}
    for stamp in stamps:
        path = FOLDER / f"{stamp[:8]}.json"
        if path.is_file():
            continue
        try:
            resp = requests.get(f"http://web.archive.org/web/{stamp}id_/https://www.{TARGET}",
                                timeout=120, headers=HEADERS)
            resp.raise_for_status()
            parsed = json.loads(resp.content)            # must be the JSON list, not an error page
            if len(parsed) < 5000:
                raise ValueError(f"only {len(parsed)} entries")
            path.write_bytes(resp.content)
        except Exception as exc:  # noqa: BLE001 - named in the report
            failed[stamp[:8]] = type(exc).__name__
            time.sleep(30)
        time.sleep(8)
    files = sorted(p.name for p in FOLDER.glob("*.json") if p.name != manifest.MANIFEST)
    manifest.record(FOLDER, source="Internet Archive copies of https://www.sec.gov/files/company_tickers.json",
                    pulled_at=datetime.now(timezone.utc),
                    entries=[{"file": f, "rows": len(json.loads((FOLDER / f).read_text(encoding="utf-8"))),
                              "query": f"web.archive.org/web/{f[:8]}id_/https://www.{TARGET}"} for f in files])
    print(f"{len(files)} files saved | failed: {failed}")
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
