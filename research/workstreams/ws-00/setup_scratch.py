"""
Set up the scratch database and check the research environment can do its job.

1. Point the app at research/data/scratch/lab.db (and refuse anything else).
2. Seed it with the sector profiles, spin-off adjustments and price mode copied
   from production, so rebuilt prices and sectors match production's.
3. Preflight, loudly: market calendar bars, one SEC filing history, and the
   sector of every name in both universes.

Run from the repo root, after snapshot_prod.py:
    python research/workstreams/ws-00/setup_scratch.py <snapshot date, e.g. 2026-12-02>

Exit code 0 only if every check passes.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()                                   # before any engine import
os.environ["PRICE_HISTORY_SOURCE"] = "alpaca"         # as the monthly validation job sets it

from engine import config  # noqa: F401,E402  (loads API keys from .env; DATABASE_URL already set)
from engine import price_history, universe  # noqa: E402
from engine.data_sources import edgar_fundamentals  # noqa: E402
from research.lab0 import manifest, sectors, seed  # noqa: E402

# Names known to have no industry in a given snapshot, each with what was measured.
# A name with no industry that is NOT listed here still fails the preflight.
KNOWN_NO_INDUSTRY = {
    "2026-12-02": {
        "BKH": "profile row is all nulls (fetched 28 Nov 2026); the 28 Nov S&P 400 "
               "leaderboard lists BKH and NWE under stale_price and scored 398 of 400",
    },
}

RAW = Path(__file__).resolve().parents[2] / "data" / "raw" / "prod_snapshot"
OUT = Path(__file__).resolve().parent / "results"


def main(snapshot_date: str) -> int:
    folder = RAW / snapshot_date
    problems: list[str] = list(manifest.verify(folder))

    rows = []
    for name in ("api_cache.profile", "api_cache.spinoff_adjustments", "api_cache.price_mode"):
        rows += manifest.read_rows(folder, name)
    counts = seed.seed_api_cache(rows)
    print(f"scratch database: {guard.SCRATCH_DB}")
    print(f"seeded: {counts}")

    # --- keys the rebuild cannot do without ---------------------------------
    for key in ("EDGAR_USER_AGENT", "ALPACA_API_KEY", "ALPACA_SECRET_KEY"):
        if not (os.environ.get(key) or "").strip():
            problems.append(f"{key} is not set: every ticker would be dropped silently")

    # --- market calendar ----------------------------------------------------
    end = date.today() - timedelta(days=1)
    start = end - timedelta(days=45)
    spy = price_history.get_history_df("SPY", start, end)
    print(f"SPY bars {start} -> {end}: {len(spy)} (source {price_history.canonical_source()})")
    if len(spy) < 25:
        problems.append(f"only {len(spy)} SPY bars in a 45-day window (expected about 30)")

    # --- one SEC filing history ----------------------------------------------
    facts = edgar_fundamentals.get_pit_fundamentals("AAPL")
    per_metric = {metric: len(series) for metric, series in (facts or {}).items()}
    print(f"SEC facts for AAPL: {per_metric}")
    if not facts or not all(per_metric.values()):
        problems.append(f"SEC filing history for AAPL is empty or partial: {per_metric}")

    # --- sector of every name in both universes -------------------------------
    profile_rows = manifest.read_rows(folder, "api_cache.profile")
    report = {}
    for name in ("sp500", "sp400"):
        found = sectors.sector_coverage(universe.tickers(name), profile_rows)
        report[name] = found
        n = found["n_tickers"]
        general = found["buckets"].get("General", 0)
        print(f"\n{name}: {n} names | no profile {len(found['no_profile'])} | "
              f"no industry {len(found['no_industry'])} | "
              f"industry not matched to a sector {len(found['unmatched_industry'])} | "
              f"on generic curves in total {general} ({general / n:.1%})")
        print(f"  buckets: {dict(sorted(found['buckets'].items(), key=lambda kv: -kv[1]))}")
        if found["no_profile"]:
            print(f"  no profile: {found['no_profile']}")
            problems.append(f"{name}: {len(found['no_profile'])} names have no profile row")
        known = KNOWN_NO_INDUSTRY.get(snapshot_date, {})
        for ticker in found["no_industry"]:
            if ticker in known:
                print(f"  no industry (known): {ticker}: {known[ticker]}")
            else:
                print(f"  no industry (NEW): {ticker}")
                problems.append(f"{name}: {ticker} has a profile with no industry and is not a known case")
        unmatched: dict[str, int] = {}
        for industry in found["unmatched_industry"].values():
            unmatched[industry] = unmatched.get(industry, 0) + 1
        print(f"  unmatched industries: {dict(sorted(unmatched.items(), key=lambda kv: -kv[1]))}")

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "sector_coverage.json").write_text(
        json.dumps({"snapshot": snapshot_date, **report}, indent=2), encoding="utf-8")

    guard.assert_scratch()
    print()
    if problems:
        print(f"PREFLIGHT FAILED, {len(problems)} problem(s):")
        print("\n".join(f"  - {p}" for p in problems))
        return 1
    print("Preflight passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else date.today().isoformat()))
