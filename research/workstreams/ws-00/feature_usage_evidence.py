"""
Feature usage audit, part 2: evidence of use, from production (WS00-A1, Step 5).

READ-ONLY, through research/lab0/prod_read.py. Each query opens a read-only
transaction, reads, and closes. Nothing is written to production.

It reads counts and dates only: never a holding, a ticker a person owns, an
email, a user id or a stored key. People are grouped by role (owner, friend,
guest), never named. The output file is safe to quote in a public repo.

What a row can and cannot prove is written beside each query. In short:
a row proves a WRITE on that date; no table records that a page was opened.

Run from the repo root:
    python research/workstreams/ws-00/feature_usage_evidence.py
Writes research/workstreams/ws-00/results/feature_usage_evidence.json
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()

import json  # noqa: E402
from datetime import date, datetime, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab0 import prod_read  # noqa: E402

OUT = Path(__file__).resolve().parent / "results" / "feature_usage_evidence.json"
APP = "lab0-phase0-usage-audit"

# name -> (what it can prove, SQL). Aggregates only.
QUERIES: dict[str, tuple[str, str]] = {
    "users_by_role": (
        "last_login_at is stamped on every sign-in (engine/auth.ensure_user), "
        "including each guest visit to the shared demo account",
        "select role, count(*) as users, min(created_at) as first_created, "
        "max(last_login_at) as last_sign_in, "
        "count(*) filter (where last_login_at >= now() at time zone 'utc' - interval '30 days') "
        "as signed_in_30d, "
        "count(*) filter (where last_login_at >= now() at time zone 'utc' - interval '90 days') "
        "as signed_in_90d from users group by role order by role"),
    "holdings": (
        "purchase_date is the date the person typed, not the day they typed it",
        "select u.role, count(*) as n_rows, count(distinct h.user_id) as users, "
        "min(h.purchase_date) as first_date, max(h.purchase_date) as last_date "
        "from holdings h join users u on u.id = h.user_id group by u.role order by u.role"),
    "transactions": (
        "date is the trade date the person typed; a row is one buy or sell entered by hand "
        "or by CSV import",
        "select u.role, t.type, count(*) as n_rows, count(distinct t.user_id) as users, "
        "min(t.date) as first_date, max(t.date) as last_date "
        "from transactions t join users u on u.id = t.user_id "
        "group by u.role, t.type order by u.role, t.type"),
    "cash_flows": (
        "wallet deposits and withdrawals; date as typed",
        "select u.role, c.type, count(*) as n_rows, count(distinct c.user_id) as users, "
        "min(c.date) as first_date, max(c.date) as last_date "
        "from cash_flows c join users u on u.id = c.user_id "
        "group by u.role, c.type order by u.role, c.type"),
    "wallet": (
        "updated_at is a real write time: the last buy, sell, deposit or withdrawal",
        "select u.role, count(*) as n_rows, max(w.updated_at) as last_write "
        "from wallet w join users u on u.id = w.user_id group by u.role order by u.role"),
    "watchlist": (
        "added_at is a real write time",
        "select u.role, count(*) as n_rows, count(distinct w.user_id) as users, "
        "min(w.added_at) as first_write, max(w.added_at) as last_write "
        "from watchlist w join users u on u.id = w.user_id group by u.role order by u.role"),
    "screener_scores": (
        "written only by the Screener page's 'Save today's scores' button; date is the save day",
        "select u.role, count(*) as n_rows, count(distinct s.user_id) as users, "
        "count(distinct s.date) as save_days, min(s.date) as first_date, max(s.date) as last_date "
        "from screener_scores s join users u on u.id = s.user_id group by u.role order by u.role"),
    "backtest_runs": (
        "written only by the Backtesting page's 'Save this run' button; an unsaved run "
        "leaves no row",
        "select u.role, count(*) as n_rows, count(distinct b.user_id) as users, "
        "min(b.created_at) as first_write, max(b.created_at) as last_write "
        "from backtest_runs b join users u on u.id = b.user_id group by u.role order by u.role"),
    "user_credentials": (
        "which kinds of key people stored on the Settings page (key NAMES only, never values)",
        "select u.role, c.key_name, count(*) as n_rows, max(c.updated_at) as last_saved, "
        "max(c.last_validated_at) as last_validated "
        "from user_credentials c join users u on u.id = c.user_id "
        "group by u.role, c.key_name order by u.role, c.key_name"),
    "api_cache_families": (
        "rows are written by scheduled jobs AND by people opening pages, so a fresh row is "
        "not proof a person looked; an OLD newest row does show nothing has asked since",
        "select split_part(cache_key, ':', 1) as family, count(*) as n_rows, "
        "min(fetched_at) as oldest, max(fetched_at) as newest, "
        "sum(length(value_json)) as chars from api_cache group by 1 order by 1"),
    "price_cache": (
        "filled by the nightly job and on demand",
        "select count(*) as n_rows, count(distinct ticker) as tickers, max(date) as last_bar, "
        "max(fetched_at) as last_fetch from price_cache"),
    "price_cache_sources": (
        "which provider each cached bar came from",
        "select source, count(*) as n_rows, count(distinct ticker) as tickers, "
        "max(fetched_at) as last_fetch from price_cache group by source order by source"),
    "news_cache": (
        "headlines; a sentiment_score means FinBERT scored it",
        "select count(*) as n_rows, count(distinct ticker) as tickers, "
        "count(sentiment_score) as scored, min(published_at) as oldest, "
        "max(published_at) as newest from news_cache"),
    "news_cache_recent": (
        "headlines by month published, to see whether the cache is still filling",
        "select to_char(published_at, 'YYYY-MM') as month, count(*) as n_rows, "
        "count(distinct ticker) as tickers, count(sentiment_score) as scored "
        "from news_cache where published_at >= date '2026-06-01' group by 1 order by 1"),
    "fundamentals_cache": (
        "current fundamentals per ticker",
        "select count(*) as n_rows, min(fetched_at) as oldest, max(fetched_at) as newest "
        "from fundamentals_cache"),
    "creators": (
        "channels being followed; added through the Creator Signals page (owner only)",
        "select count(*) as n_rows, count(*) filter (where active) as active, "
        "min(added_at) as first_added, max(added_at) as last_added from creators"),
    "creator_videos": (
        "one row per video the 6-hourly scan saw",
        "select transcript_status, count(*) as n_rows, min(published_at) as first_published, "
        "max(published_at) as last_published, max(processed_at) as last_processed "
        "from creator_videos group by transcript_status order by transcript_status"),
    "video_mentions": (
        "stock mentions extracted from transcripts",
        "select sponsored, count(*) as n_rows, count(distinct ticker) as tickers, "
        "count(distinct video_id) as videos, max(screened_at) as last_screened "
        "from video_mentions group by sponsored order by sponsored"),
    "bot_decisions": (
        "every decision each strategy logged",
        "select strategy, count(*) as n_rows, count(distinct run_id) as runs, "
        "min(decided_at) as first_decision, max(decided_at) as last_decision, "
        "count(*) filter (where status = 'filled') as filled, "
        "count(*) filter (where status = 'blocked') as blocked, "
        "count(*) filter (where status = 'error') as errors "
        "from bot_decisions group by strategy order by strategy"),
    "bot_config": (
        "which strategies are switched on; updated_at is the last change to the row",
        "select strategy, enabled, killed, updated_at from bot_config order by strategy"),
    "bot_equity_snapshots": (
        "one row per strategy per trading day",
        "select strategy, count(*) as n_rows, min(date) as first_day, max(date) as last_day "
        "from bot_equity_snapshots group by strategy order by strategy"),
    "table_sizes": (
        "database space each table takes (the free plan stops at 500 MB)",
        "select c.relname as table_name, pg_total_relation_size(c.oid) as bytes, "
        "c.reltuples::bigint as est_rows from pg_class c "
        "join pg_namespace n on n.oid = c.relnamespace "
        "where n.nspname = 'public' and c.relkind = 'r' order by 2 desc"),
    "database_size": (
        "whole database",
        "select pg_database_size(current_database()) as bytes"),
    "timer_jobs": (
        "the Supabase timers that start each workflow",
        "select jobname, schedule, active from cron.job order by jobname"),
    "timer_runs": (
        "what the Supabase timer recorded for each job (it keeps a limited history)",
        "select j.jobname, d.status, count(*) as runs, min(d.start_time) as first_run, "
        "max(d.start_time) as last_run from cron.job_run_details d "
        "join cron.job j on j.jobid = d.jobid group by j.jobname, d.status "
        "order by j.jobname, d.status"),
}


def _plain(value):
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if value is not None and not isinstance(value, (int, float, str, bool)):
        return float(value) if hasattr(value, "__float__") else str(value)
    return value


def main() -> int:
    pulled_at = datetime.now(timezone.utc)
    results, failures = {}, {}
    for name, (proves, sql) in QUERIES.items():
        try:
            rows = prod_read.fetch(sql, application_name=APP)
        except Exception as exc:  # report it; never read "failed" as "empty"
            failures[name] = f"{type(exc).__name__}: {str(exc).splitlines()[0][:200]}"
            print(f"FAILED {name}: {failures[name]}")
            continue
        results[name] = {"proves": proves, "sql": sql,
                         "rows": [{k: _plain(v) for k, v in row.items()} for row in rows]}
        print(f"ok     {name}: {len(rows)} row(s)")

    still_open = prod_read.fetch(
        "select count(*) as n from pg_stat_activity where application_name = :a "
        "and pid <> pg_backend_pid()", {"a": APP}, application_name=APP)[0]["n"]

    # Published results keep aggregates only: nothing per account (research/lab0/publishable.py).
    from research.lab0 import publishable

    results = publishable.aggregates_only(results)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "pulled_at_utc": pulled_at.isoformat(),
        "source": "production Supabase Postgres, read-only transactions, aggregates only",
        "queries_run": len(results), "queries_failed": failures,
        "connections_left_open": still_open, "results": results}, indent=1), encoding="utf-8")
    print(f"{len(results)} of {len(QUERIES)} queries answered; {len(failures)} failed; "
          f"connections left open: {still_open}")
    guard.assert_scratch()
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
