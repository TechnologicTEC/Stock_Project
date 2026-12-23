"""
Research code cannot reach Yahoo Finance, or any price source it has not
named (the owner, 7 Dec 2026).

Why. On 7 Dec 2026 a research script asked the engine for bars without saying
which source. The engine's rule for that is its no-key fallback, Yahoo
Finance: it fetched four tickers and wrote 7,203 rows to the scratch database
under the source "yfinance". Nobody had counted those calls, and the script's
comparison read Yahoo's bars as if they were Phase 0's.

Each test here runs a small script in a FRESH interpreter, the way a research
script runs: on a scratch database, nothing named unless the test names it.
The engine's Yahoo client is replaced by a recorder that returns nothing, and
the whole run is inside research.lab.pull.no_network(), so a test that fails
shows the recorder was reached without any call leaving this computer.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

START = """
import json, os, sys
from datetime import date
from research.lab import paths, price_source, pull
from research.lab0 import guard
guard.use_scratch(paths.scratch_db())                    # what every research script does first
out = {"asked_yahoo": [], "error": None, "value": None}
with pull.no_network():
    from engine import price_history
    from engine.data_sources import yfinance_client
    def recorder(ticker, start, end):
        out["asked_yahoo"].append(ticker)
        return []
    yfinance_client.get_historical_ohlcv = recorder      # nothing can leave: the engine's Yahoo client is a recorder
    try:
"""
END = """
    except Exception as exc:
        out["error"] = type(exc).__name__ + ": " + str(exc)
print("RESULT " + json.dumps(out, default=str))
"""


def _run(body: str, tmp_path, *, source: str | None) -> dict:
    """Run `body` (indented under a try) as a research script would run, and give back what it reported."""
    env = {key: value for key, value in os.environ.items() if key not in ("PRICE_HISTORY_SOURCE", "DATABASE_URL", "ADMIN_DATABASE_URL")}
    env.update({"RESEARCH_DATA_ROOT": str(tmp_path), "PYTHONPATH": str(REPO)})
    if source is not None:
        env["PRICE_HISTORY_SOURCE"] = source
    script = START + "".join(f"        {line}\n" for line in body.strip().splitlines()) + END
    done = subprocess.run([sys.executable, "-c", script], cwd=REPO, env=env, capture_output=True, text=True, timeout=180)
    lines = [line for line in done.stdout.splitlines() if line.startswith("RESULT ")]
    assert lines, f"the script did not finish:\n{done.stdout[-1500:]}\n{done.stderr[-3000:]}"
    return json.loads(lines[-1][len("RESULT "):])


ASK = 'out["value"] = len(price_history.get_history_df("AAPL", date(2024, 1, 2), date(2024, 1, 31)))'


def test_a_research_script_that_names_no_price_source_is_refused_and_yahoo_is_not_asked(tmp_path):
    got = _run(ASK, tmp_path, source=None)

    assert got["asked_yahoo"] == [], "the engine fell back to Yahoo Finance for a script that named no source"
    assert got["error"] and got["error"].startswith("NoPriceSourceNamed"), got
    assert "PRICE_HISTORY_SOURCE" in got["error"]


def test_yahoo_is_not_a_source_a_research_script_may_name(tmp_path):
    got = _run(ASK, tmp_path, source="yfinance")

    assert got["asked_yahoo"] == []
    assert got["error"] and got["error"].startswith("NoPriceSourceNamed"), got


def test_a_script_that_names_alpaca_reads_its_stored_bars_and_still_cannot_reach_yahoo(tmp_path):
    body = """
out["value"] = {"source": price_history.canonical_source(), "bars": len(price_history.get_history_df("AAPL", date(2024, 1, 2), date(2024, 1, 31)))}
refused = []
for attempt in (lambda: price_history._fetch_bars("AAPL", date(2024, 1, 2), date(2024, 1, 31), "yfinance"),
                lambda: yfinance_client.yf.download("AAPL"),
                lambda: yfinance_client.yf.Ticker("AAPL")):
    try:
        attempt()
        refused.append(False)
    except price_source.NoPriceSourceNamed:
        refused.append(True)
out["value"]["refused"] = refused
"""
    got = _run(body, tmp_path, source="alpaca")

    assert got["error"] is None, got
    assert got["value"] == {"source": "alpaca", "bars": 0, "refused": [True, True, True]}      # no key here: nothing fetched, nothing stored
    assert got["asked_yahoo"] == []


def test_outside_a_research_run_the_engine_is_left_as_it_is(monkeypatch):
    # The app's own tests pin Yahoo and stub its client. The guard acts only in a process whose database
    # is a research scratch file, so it must be idle here.
    from research.lab import price_source

    assert price_source.is_scratch_file("sqlite", "C:/data/scratch/lab.db") is True
    assert price_source.is_scratch_file("sqlite", "C:\\data\\scratch\\lab.db") is True
    assert price_source.is_scratch_file("sqlite", "C:/somewhere/else/app.db") is False
    assert price_source.is_scratch_file("sqlite", ":memory:") is False and price_source.is_scratch_file("sqlite", None) is False
    assert price_source.is_scratch_file("postgresql", "production/scratch/lab.db") is False
    # The live engine decides, not the setting: a test that pointed the app at a scratch file leaves the
    # setting behind (that is how the first version of this guard broke 56 of the app's tests).
    monkeypatch.setenv("DATABASE_URL", "sqlite:///C:/data/scratch/lab.db")
    assert price_source.active() is False                       # this test's own database is not a scratch file


# THE GUARD FAILS CLOSED (the owner, 14 Dec 2026, his ruling 4.8 on report 01a: "catch the import error alone"). Until then
# `active()` answered "not a research run" on ANY error asking the live engine, so a fault there switched the guard off
# in silence. Now only a process without the app's database module is "not a research run"; any other error is raised.

def test_an_error_asking_the_live_engine_is_raised_not_read_as_not_a_research_run(monkeypatch):
    import pytest
    from db import session as db_session

    from research.lab import price_source

    def broken():
        raise RuntimeError("the engine cannot be made")

    monkeypatch.setattr(db_session, "get_engine", broken)
    with pytest.raises(RuntimeError, match="cannot be made"):
        price_source.active()


def test_a_process_without_the_apps_database_module_is_not_a_research_run(monkeypatch):
    import db

    from research.lab import price_source

    monkeypatch.delattr(db, "session", raising=False)
    monkeypatch.setitem(sys.modules, "db.session", None)          # `from db import session` raises ImportError
    assert price_source.active() is False


def test_the_guard_is_in_place_as_soon_as_the_lab_is_imported():
    import research.lab  # noqa: F401
    from research.lab import price_source

    assert price_source.installed() is True
