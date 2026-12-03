"""
Feature usage audit, part 1: what each feature costs to keep (WS00-A1, Step 5).

Reads the repository only. No database, no network. For every feature it
measures:

- code lines (non-blank, non-comment) and the files that make it up;
- test cases pytest collects for it;
- third-party packages it imports, and which of those NOTHING else imports
  (so dropping the feature could drop the package);
- how many files outside the feature import it (how tangled it is);
- commits that touched it, how many of those read as fixes (a rough proxy:
  see research/lab0/usage.is_fix), and the date of the last change.

Every Python file under app/, engine/, scripts/ and db/, and every test file
under tests/ (outside tests/research/), must belong to exactly one feature. The
script stops with the list if any file is unassigned or assigned twice, so a
file cannot fall out of the table without anyone noticing.

Run from the repo root:
    python research/workstreams/ws-00/feature_usage_code.py
Writes research/workstreams/ws-00/results/feature_usage_code.json
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()

import json  # noqa: E402
import subprocess  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab0 import usage  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "results" / "feature_usage_code.json"

DS = "engine/data_sources/"
BOT = "engine/bot/"
STRAT = "engine/bot/strategies/"

# feature -> (code files, test files). Fixed before any usage figure was read.
FEATURES: dict[str, tuple[list[str], list[str]]] = {
    "Home dashboard": (
        ["app/main.py"],
        ["tests/test_main_page.py"]),
    "Holdings, wallet, currency": (
        ["app/pages/1_portfolio.py", "engine/portfolio.py", "engine/currency.py",
         DS + "frankfurter_client.py"],
        ["tests/test_portfolio.py", "tests/test_portfolio_page.py", "tests/test_currency.py"]),
    "Screener and score engine": (
        ["app/pages/2_screener.py", "engine/screener.py", "scripts/inspect_metrics.py"],
        ["tests/test_screener.py", "tests/test_screener_page.py"]),
    "Weekly leaderboard": (
        ["scripts/screen_universe.py", "engine/universe.py"],
        ["tests/test_screen_universe.py", "tests/test_universe.py"]),
    "Watchlist": (
        ["engine/watchlist.py"],
        ["tests/test_watchlist.py"]),
    "Portfolio Health": (
        ["app/pages/3_health.py", "engine/health.py"],
        ["tests/test_health.py", "tests/test_health_page.py"]),
    "Projection": (
        ["engine/projections.py"],
        ["tests/test_projections.py"]),
    "News and FinBERT sentiment": (
        ["app/pages/4_news.py", "engine/news.py", "engine/sentiment.py", DS + "rss_client.py"],
        ["tests/test_news.py", "tests/test_news_page.py", "tests/test_sentiment.py"]),
    "Earnings and 8-K figures": (
        ["engine/earnings.py"],
        ["tests/test_earnings.py"]),
    "Cross-signal summary": (
        ["engine/signals.py"],
        ["tests/test_signals.py"]),
    "Backtesting page": (
        ["app/pages/5_backtest.py", "engine/backtest.py"],
        ["tests/test_backtest.py", "tests/test_backtest_page.py"]),
    "Validation (page, engine, monthly job)": (
        ["app/pages/6_validation.py", "engine/screener_validation.py",
         "engine/screener_history.py", DS + "edgar_fundamentals.py",
         "scripts/validate_universe.py"],
        ["tests/test_screener_validation.py", "tests/test_screener_history.py",
         "tests/test_validation_page.py", "tests/test_validate_universe.py",
         "tests/test_edgar_fundamentals.py"]),
    "Historical analyst and news-tone inputs": (
        [DS + "analyst_history.py", DS + "gdelt_client.py"],
        ["tests/test_analyst_history.py", "tests/test_gdelt_client.py"]),
    "Paper Trading page (manual orders)": (
        ["app/pages/7_paper_trading.py", "engine/paper_trading.py"],
        ["tests/test_paper_trading.py", "tests/test_paper_trading_page.py"]),
    "Assistant": (
        ["app/pages/8_chat.py", "engine/chat.py", "engine/chat_tools.py", "engine/chat_llm.py"],
        ["tests/test_chat.py", "tests/test_chat_llm.py", "tests/test_chat_page.py",
         "tests/test_chat_tools.py", "tests/test_chat_tools_extra.py"]),
    "Settings and key vault": (
        ["app/pages/9_settings.py", "engine/credentials.py"],
        ["tests/test_credentials.py", "tests/test_settings_page.py"]),
    "Creator Signals (page, pipeline, digest)": (
        ["app/pages/10_creator_signals.py", "engine/creator_signals.py",
         "engine/creator_digest.py", "engine/mailer.py", "engine/sponsorship.py",
         "engine/ticker_extraction.py", DS + "youtube_client.py", DS + "youtube_data_api.py",
         DS + "supadata_client.py", DS + "sec_tickers.py", "scripts/scan_creators.py"],
        ["tests/test_creator_signals.py", "tests/test_creator_signals_page.py",
         "tests/test_creator_digest.py", "tests/test_mailer.py", "tests/test_sponsorship.py",
         "tests/test_ticker_extraction.py", "tests/test_youtube_client.py",
         "tests/test_youtube_data_api.py", "tests/test_supadata_client.py",
         "tests/test_sec_tickers.py", "tests/test_scan_creators.py"]),
    "Trading bots: page": (
        ["app/pages/11_bot.py", "app/_bot_panels.py", BOT + "live.py", BOT + "positions.py",
         BOT + "performance.py", BOT + "decile_spread.py"],
        ["tests/test_bot_page.py", "tests/test_bot_live_view.py", "tests/test_bot_positions.py",
         "tests/test_bot_performance.py", "tests/test_bot_account_view_cache.py"]),
    "Trading bots: runner, rails, journal": (
        ["scripts/run_bot.py", "scripts/seed_bot_config.py", "scripts/check_fills.py",
         BOT + "__init__.py", BOT + "accounts.py", BOT + "corporate_actions.py",
         BOT + "equity_sync.py", BOT + "executor.py", BOT + "fill_sync.py", BOT + "journal.py",
         BOT + "liquidity.py", BOT + "risk.py", STRAT + "__init__.py", STRAT + "spy_harness.py"],
        ["tests/test_bot_harness.py", "tests/test_bot_runner_journal.py",
         "tests/test_bot_corporate_actions.py", "tests/test_bot_equity_sync.py",
         "tests/test_bot_fill_sync.py", "tests/test_bot_liquidity.py",
         "tests/test_check_fills.py"]),
    "Bot strategy: golden cross": (
        [STRAT + "golden_cross.py"], ["tests/test_bot_golden_cross.py"]),
    "Bot strategies: top 15, Strong Buy, shared": (
        [STRAT + "composite_rebalance.py", STRAT + "score_threshold.py",
         STRAT + "screener_common.py"],
        ["tests/test_bot_screener_strategies.py"]),
    "Bot strategy: top decile": (
        [STRAT + "top_decile_long.py"], ["tests/test_bot_top_decile.py"]),
    "Bot strategy: creator conviction": (
        [STRAT + "creator_conviction.py"], ["tests/test_bot_creator_conviction.py"]),
    "Sign-in, roles, database access": (
        ["app/_auth.py", "engine/auth.py", "db/session.py", "db/models.py", "db/__init__.py",
         "scripts/setup_app_role.py", "scripts/check_app_role.py"],
        ["tests/test_auth.py", "tests/test_multiuser.py", "tests/test_app_role_postgres.py",
         "tests/test_db_session.py", "tests/test_describe_connection.py",
         "tests/test_models.py"]),
    "Price and data cache, nightly refresh": (
        ["engine/cache.py", "engine/price_history.py", "engine/spinoffs.py",
         DS + "alpaca_client.py", DS + "finnhub_client.py", DS + "yfinance_client.py",
         DS + "edgar_client.py", DS + "fred_client.py", DS + "__init__.py",
         "scripts/warm_cache.py", "scripts/repair_spinoffs.py", "scripts/verify_setup.py"],
        ["tests/test_cache.py", "tests/test_price_history.py",
         "tests/test_price_history_consistency.py", "tests/test_spinoffs.py",
         "tests/test_alpaca_client.py", "tests/test_data_sources.py",
         "tests/test_edgar_client.py", "tests/test_warm_cache.py"]),
    "Job timer (Supabase pg_cron and guard)": (
        ["scripts/setup_github_timer.py", "scripts/timer_guard.py"],
        ["tests/test_github_timer.py", "tests/test_workflows.py"]),
    "Shared page plumbing (theme, page cache, time)": (
        ["app/_theme.py", "app/_cache.py", "engine/time_utils.py", "engine/config.py",
         "engine/__init__.py"],
        ["tests/test_theme_labels.py", "tests/test_theme_market_clock.py",
         "tests/test_nz_time.py", "tests/test_cold_start.py", "tests/__init__.py",
         "tests/conftest.py"]),
}


def _all_files() -> tuple[set[str], set[str]]:
    code = set()
    for top in ("app", "engine", "scripts", "db"):
        code |= {p.relative_to(ROOT).as_posix() for p in (ROOT / top).rglob("*.py")
                 if "__pycache__" not in p.parts}
    tests = {p.relative_to(ROOT).as_posix() for p in (ROOT / "tests").glob("*.py")}
    return code, tests


def _check_every_file_is_assigned_once() -> None:
    code, tests = _all_files()
    seen: dict[str, str] = {}
    twice = []
    for name, (code_files, test_files) in FEATURES.items():
        for f in code_files + test_files:
            if f in seen:
                twice.append(f"{f}: {seen[f]} and {name}")
            seen[f] = name
    missing = sorted((code | tests) - set(seen))
    ghosts = sorted(f for f in seen if not (ROOT / f).exists())
    if missing or twice or ghosts:
        raise SystemExit(f"Feature map is wrong.\n  unassigned: {missing}\n  assigned twice: "
                         f"{twice}\n  not on disk: {ghosts}")


def _module_name(path: str) -> str:
    return path[:-3].replace("/", ".").removesuffix(".__init__")


def _git_subjects(files: list[str]) -> list[tuple[str, str, str]]:
    """(hash, date, subject) of every commit that touched any of `files`."""
    out = subprocess.run(
        ["git", "log", "--format=%H%x09%ad%x09%s", "--date=short", "--"] + files,
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout
    return [tuple(line.split("\t", 2)) for line in out.splitlines() if line.strip()]


def main() -> int:
    _check_every_file_is_assigned_once()

    collected = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q", "tests",
         "--ignore=tests/research"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout
    cases = usage.tests_by_file(collected)

    sources = {f: (ROOT / f).read_text(encoding="utf-8")
               for name in FEATURES for f in FEATURES[name][0]}
    imports = {f: usage.imports_of(src) for f, src in sources.items()}
    deps = {f: usage.third_party(src) for f, src in sources.items()}
    owner = {f: name for name, (code_files, _) in FEATURES.items() for f in code_files}

    rows = []
    for name, (code_files, test_files) in FEATURES.items():
        modules = {_module_name(f) for f in code_files}
        outside_importers = sorted(
            f for f, found in imports.items() if owner[f] != name and found & modules)
        own_deps = set().union(*(deps[f] for f in code_files))
        other_deps = set().union(*(deps[f] for f in sources if owner[f] != name))
        history = _git_subjects(code_files)
        rows.append({
            "feature": name,
            "files": len(code_files),
            "code_lines": sum(usage.code_lines(sources[f]) for f in code_files),
            "test_files": len([t for t in test_files if t.startswith("tests/test_")]),
            "test_cases": sum(cases.get(t, 0) for t in test_files),
            "third_party": sorted(own_deps),
            "third_party_only_here": sorted(own_deps - other_deps),
            "imported_by_other_features": sorted({owner[f] for f in outside_importers}),
            "n_outside_importers": len(outside_importers),
            **usage.commit_summary([subject for _, _, subject in history]),
            "first_commit": min((d for _, d, _ in history), default=None),
            "last_commit": max((d for _, d, _ in history), default=None),
            "code_files": code_files,
        })

    total = {
        "features": len(rows),
        "code_lines": sum(r["code_lines"] for r in rows),
        "test_cases_in_table": sum(r["test_cases"] for r in rows),
        "test_cases_collected": sum(cases.values()),
        "code_files": sum(r["files"] for r in rows),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"total": total, "rows": rows}, indent=1), encoding="utf-8")

    print(f"{'feature':<48}{'lines':>7}{'tests':>7}{'commits':>9}{'fixes':>7}  last change")
    for r in sorted(rows, key=lambda r: -r["code_lines"]):
        print(f"{r['feature']:<48}{r['code_lines']:>7}{r['test_cases']:>7}"
              f"{r['commits']:>9}{r['fixes']:>7}  {r['last_commit']}")
    print(total)
    if total["test_cases_in_table"] != total["test_cases_collected"]:
        print("WARNING: test cases in the table do not add up to the cases collected.")
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
