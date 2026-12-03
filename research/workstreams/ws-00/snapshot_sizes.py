"""
Step 7: how big would a snapshot be? (Design only; nothing is built or scheduled.)

Measures, for each thing that is overwritten or pruned today, how many rows a
snapshot would hold and how many bytes it takes as a compressed Parquet file
and, for comparison, as rows in the production database.

Sources: the 2 Dec 2026 read-only copy of production already on disk (the
leaderboards, analyst recommendations, company profiles), and READ-ONLY
queries to production for the headline table (counts, lengths, and a sample of
5,000 public headlines to measure how well they compress). Nothing is written
to production.

Run from the repo root:
    python research/workstreams/ws-00/snapshot_sizes.py
Writes research/workstreams/ws-00/results/snapshot_sizes.json
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()

import io  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab0 import manifest, prod_read  # noqa: E402

RAW = Path(__file__).resolve().parents[2] / "data" / "raw"
COPY = RAW / "prod_snapshot" / "2026-12-02"
OUT = Path(__file__).resolve().parent / "results" / "snapshot_sizes.json"
APP = "lab0-phase0-snapshot-sizes"


def parquet_bytes(frame: pd.DataFrame) -> int:
    buffer = io.BytesIO()
    frame.to_parquet(buffer, compression="zstd", index=False)
    return buffer.getbuffer().nbytes


def leaderboards() -> dict:
    rows = []
    for row in manifest.read_rows(COPY, "api_cache.leaderboard"):
        blob = json.loads(row["value_json"])
        for r in blob["rows"]:
            rows.append({"snapshot": blob["generated_at"], "universe": blob["universe"],
                         "ticker": r["ticker"], "rank": r["rank"], "score": r["score"],
                         "recommendation": r["recommendation"], **r["factor_scores"]})
    frame = pd.DataFrame(rows)
    return {"rows_per_week": len(frame), "columns": list(frame.columns),
            "parquet_bytes_per_week": parquet_bytes(frame),
            "stored_json_chars": sum(len(r["value_json"])
                                     for r in manifest.read_rows(COPY, "api_cache.leaderboard"))}


def blobs(name: str) -> dict:
    """A family of per-ticker cache blobs, flattened one row per list item."""
    source = manifest.read_rows(COPY, f"api_cache.{name}")
    rows, shapes = [], {}
    for row in source:
        value = json.loads(row["value_json"])
        ticker = row["cache_key"].split(":", 1)[1]
        items = value if isinstance(value, list) else [value]
        for item in items:
            if isinstance(item, dict):
                rows.append({"ticker": ticker, "fetched_at": row["fetched_at"],
                             **{k: (json.dumps(v) if isinstance(v, (dict, list)) else v)
                                for k, v in item.items()}})
        shapes[type(value).__name__] = shapes.get(type(value).__name__, 0) + 1
    frame = pd.DataFrame(rows)
    return {"blobs": len(source), "rows_flattened": len(frame), "blob_shapes": shapes,
            "columns": list(frame.columns)[:14],
            "parquet_bytes": parquet_bytes(frame) if len(frame) else 0,
            "stored_json_chars": sum(len(r["value_json"]) for r in source)}


def headlines() -> dict:
    by_week = prod_read.fetch(
        "select to_char(date_trunc('week', published_at), 'YYYY-MM-DD') as week, count(*) as n_rows, "
        "count(distinct ticker) as tickers, count(sentiment_score) as scored "
        "from news_cache where published_at >= date '2026-10-26' group by 1 order by 1",
        application_name=APP)
    lengths = prod_read.fetch(
        "select count(*) as n_rows, avg(length(headline)) as headline, avg(length(url)) as url, "
        "avg(length(source)) as source, min(published_at) as oldest, max(published_at) as newest "
        "from news_cache", application_name=APP)[0]
    sample = prod_read.fetch(
        "select ticker, published_at, source, headline, url, sentiment_score from news_cache "
        "where published_at >= date '2026-11-01' order by id limit 5000", application_name=APP)
    frame = pd.DataFrame(sample)
    full = parquet_bytes(frame)
    lean = parquet_bytes(frame.drop(columns=["url"]))
    table = prod_read.fetch(
        "select pg_total_relation_size('news_cache') as bytes, "
        "(select count(*) from news_cache) as n_rows", application_name=APP)[0]
    return {"rows_by_week_published": by_week,
            "average_characters": {k: float(lengths[k]) for k in ("headline", "url", "source")},
            "sample_rows": len(frame),
            "parquet_bytes_per_row_with_url": full / len(frame),
            "parquet_bytes_per_row_without_url": lean / len(frame),
            "database_bytes_per_row_today": table["bytes"] / table["n_rows"]}


def main() -> int:
    result = {"leaderboards": leaderboards(), "analyst_recommendations": blobs("reco"),
              "company_profiles": blobs("profile"), "insider": blobs("insider"),
              "validation_results": {
                  "stored_json_chars": sum(len(r["value_json"]) for r in
                                           manifest.read_rows(COPY, "api_cache.universe_validation"))},
              "headlines": headlines()}
    left = prod_read.fetch("select count(*) as n from pg_stat_activity where application_name = :a "
                           "and pid <> pg_backend_pid()", {"a": APP}, application_name=APP)[0]["n"]
    result["connections_left_open"] = left
    OUT.write_text(json.dumps(result, indent=1, default=str), encoding="utf-8")
    print(json.dumps(result, indent=1, default=str)[:5000])
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
