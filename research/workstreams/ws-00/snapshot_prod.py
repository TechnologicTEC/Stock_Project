"""
One read-only copy of what production holds today and overwrites tomorrow.

The weekly leaderboard, the analyst recommendation blobs and the validation
results are each stored as "latest only". This saves one dated copy under
research/data/raw/prod_snapshot/<UTC date>/ with a manifest, so Phase 0 has
something fixed to measure and the week is not lost. It reads; it never writes
to production (research/lab0/prod_read.py).

Run from the repo root:
    python research/workstreams/ws-00/snapshot_prod.py
    python research/workstreams/ws-00/snapshot_prod.py --weekly

`--weekly` (added 3 Dec 2026) also copies the two tables the snapshot job will
keep once it is live: the headlines (deleted from production after 10 days) and
the raw numbers the live score read for each name. It is the by-hand stopgap
until that job runs.
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, ".")

from sqlalchemy import text  # noqa: E402

from research.lab0 import manifest, prod_read  # noqa: E402

RAW = Path(__file__).resolve().parents[2] / "data" / "raw" / "prod_snapshot"

# api_cache rows, by key prefix. Not copied: edgar_pit_v2 (re-pulled from the SEC
# itself), prices, quotes, news markers and other short-lived working rows.
CACHE_PREFIXES = [
    "leaderboard", "leaderboard_partial", "universe_validation", "wf_points",
    "pooled_validation", "validation_ic", "reco", "insider", "analyst_ratings",
    "profile", "spinoff_adjustments", "price_mode", "pricefloor", "capability",
]
CACHE_QUERY = ("select cache_key, value_json, fetched_at from api_cache "
               "where cache_key = :exact or cache_key like :pattern order by cache_key")

# Shared (not per-user) tables the bot audit and the creator replay need.
TABLES = ["bot_config", "bot_decisions", "bot_equity_snapshots",
          "creators", "creator_videos", "video_mentions"]
WEEKLY_TABLES = ["news_cache", "fundamentals_cache"]


def main() -> int:
    pulled_at = datetime.now(timezone.utc)
    folder = RAW / pulled_at.date().isoformat()
    if folder.exists() and any(folder.iterdir()):
        print(f"{folder} already holds a snapshot. Not overwriting it.")
        return 1

    entries = []
    with prod_read.read_only(application_name="lab0-phase0-snapshot") as conn:
        who = conn.execute(text("select current_user")).scalar()
        print(f"connected as {who}, transaction read-only")
        for prefix in CACHE_PREFIXES:
            params = {"exact": prefix, "pattern": f"{prefix}:%"}
            prod_read.assert_read_statement(CACHE_QUERY)
            rows = [dict(r) for r in conn.execute(text(CACHE_QUERY), params).mappings().all()]
            entries.append(manifest.write_rows(
                folder, f"api_cache.{prefix}", rows, query=f"{CACHE_QUERY}  -- {params}"))
            print(f"  api_cache {prefix:22} {len(rows):>6} rows")
        for table in TABLES + (WEEKLY_TABLES if "--weekly" in sys.argv[1:] else []):
            query = f'select * from "{table}" order by 1'
            prod_read.assert_read_statement(query)
            rows = [dict(r) for r in conn.execute(text(query)).mappings().all()]
            entries.append(manifest.write_rows(folder, f"table.{table}", rows, query=query))
            print(f"  table     {table:22} {len(rows):>6} rows")

    path = manifest.record(folder, source="production Supabase Postgres, read-only transaction",
                           entries=entries, pulled_at=pulled_at)
    empty = [e["file"] for e in entries if e["rows"] == 0]
    total_mb = sum(p.stat().st_size for p in folder.iterdir()) / 1_048_576
    print(f"\n{len(entries)} files, {sum(e['rows'] for e in entries)} rows, {total_mb:.1f} MB -> {folder}")
    print(f"manifest: {path}")
    print(f"empty (0 rows): {', '.join(empty) if empty else 'none'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
