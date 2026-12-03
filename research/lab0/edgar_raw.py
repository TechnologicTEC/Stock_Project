"""
The raw SEC cache: each company's XBRL facts, downloaded once and frozen.

The engine caches only the nine extracted series, in the database, for 24 hours
(engine/data_sources/edgar_fundamentals.py:37). Research wants something else:

- the whole companyfacts file, because later workstreams need tags the engine
  does not extract;
- frozen, so a run that takes days sees one consistent set of filings and a
  result can be rerun on exactly the data it was computed from;
- keyed by CIK, not ticker, because a past index member's ticker may be gone or
  reused, and the engine's ticker lookup would miss it or return another company.

Files are gzip JSON, research/data/raw/edgar/companyfacts/CIK<10 digits>.json.gz
(git-ignored; the folder's MANIFEST.json is tracked).

The extraction itself is the engine's own (`pit_series_from_facts`, `_to_usd`),
so a series read here is the series the engine would have built.
"""
from __future__ import annotations

import gzip
import json
import os
from pathlib import Path


def ticker_map(listing: dict) -> dict[str, str]:
    """{TICKER: 10-digit CIK} from SEC's company_tickers.json (already parsed)."""
    return {str(entry["ticker"]).upper(): str(entry["cik_str"]).zfill(10)
            for entry in listing.values()}


def _cached(path: Path, fetch) -> Path:
    """`path`, written from `fetch()` only if it is not already there. A failed
    download leaves nothing behind."""
    if path.is_file():
        return path
    payload = fetch()
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_name(path.name + ".part")
    try:
        # mtime=0 so the same content always gives the same bytes (and the same hash)
        with open(partial, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as packed:
            packed.write(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
        os.replace(partial, path)
    finally:
        if partial.exists():
            partial.unlink()
    return path


def companyfacts_path(cik: str, folder: Path, *, fetch=None) -> Path:
    """The cached companyfacts file for `cik`, downloading it only if absent.

    `fetch(cik) -> dict` defaults to the engine's throttled client
    (edgar_client.get_company_facts: 0.11 s between calls, declared User-Agent)."""
    if fetch is None:
        from engine.data_sources import edgar_client
        fetch = edgar_client.get_company_facts
    return _cached(Path(folder) / f"CIK{cik}.json.gz", lambda: fetch(cik))


def _fetch_submissions(cik: str) -> dict:
    from engine.data_sources import edgar_client
    return edgar_client._throttled_get(f"https://data.sec.gov/submissions/CIK{cik}.json").json()


def submissions_path(cik: str, folder: Path, *, fetch=None) -> Path:
    """The cached filing index for `cik` (data.sec.gov/submissions): the company's
    current and former names, its SIC industry code, and its recent filings with
    the time each was accepted. Downloaded only if absent, through the same
    throttled client."""
    fetch = fetch or _fetch_submissions
    return _cached(Path(folder) / f"CIK{cik}.submissions.json.gz", lambda: fetch(cik))


def read_json(path: Path):
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        return json.load(handle)


def pit_from_file(path: Path) -> dict:
    """The engine's first-filed, USD series for the facts in `path`."""
    from engine.data_sources import edgar_fundamentals

    return edgar_fundamentals._to_usd(edgar_fundamentals.pit_series_from_facts(read_json(path)))
