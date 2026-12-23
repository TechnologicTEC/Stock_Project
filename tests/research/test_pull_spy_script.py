"""The script that pulls SPY's closes (research/workstreams/phase-1/pull_spy.py; the owner, 12 Dec 2026, session 3: "do a
dry run with the count and stop for my go"). The script is loaded without being run: no key is read and no call is
made here. A pull is made only on his go."""
from __future__ import annotations

import importlib.util
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from research.lab import pull, spy

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "research" / "workstreams" / "phase-1" / "pull_spy.py"


@pytest.fixture(scope="module")
def script():
    spec = importlib.util.spec_from_file_location("pull_spy", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_loading_the_script_reads_no_key_and_starts_nothing(script, monkeypatch):
    """Its start-up (the scratch database, and for a real pull the two Alpaca keys) is inside main, so that the script
    can be loaded here."""
    text = SCRIPT.read_text(encoding="utf-8")
    top = text.split("def main(")[0]

    assert "pull.start_up()" not in top and "use_scratch(" not in top
    assert "pull.start_up()" in text and "guard.use_scratch(paths.scratch_db())" in text


def test_the_script_keeps_the_pull_rules(script):
    text = " ".join(SCRIPT.read_text(encoding="utf-8").split())
    code = text.split('"""', 2)[2]

    assert "no_network_on_a_dry_run(sys.argv)" in code                    # a dry run cannot reach the network
    assert "pull.in_window(" in code and "pull.Pacer()" in code           # noon to midnight NZ; at most 100 calls a minute
    assert "results.write_new(OUT, " in code and script.OUT.name == "pull_spy.json" and script.OUT == spy.RESULT
    assert "spy.calls_to_make(saved=" in code                             # the dry run and the pull count with one function
    assert "yfinance" not in code.replace('paths.raw("yfinance", "SPY", "SPY.jsonl")', "")      # Yahoo: the market's days only
    assert (script.LO, script.HI) == (pull.FIRST_BAR, date(2026, 11, 30))  # the span of the members' files


def test_the_plan_says_what_is_saved_and_how_many_calls_are_left(script):
    lines = script.plan(saved=set())

    assert any("TO MAKE NOW: 4" in line for line in lines)
    assert any("3 for its daily bars" in line and "1 for its dividend list" in line for line in lines)
    assert any("TO MAKE NOW: 0" in line for line in script.plan(saved={"raw", "split", "all", "dividends"}))
    assert any("TO MAKE NOW: 1" in line for line in script.plan(saved={"raw", "split", "all"}))


def test_a_series_is_saved_in_the_shape_of_a_members_file(script):
    frame = pd.DataFrame({"close": [200.0, 201.5], "volume": [1000.0, 2000.0]}, index=[date(2016, 1, 4), date(2016, 1, 5)])

    raw = script.payload("raw", frame, "2026-12-12T07:00:00+00:00")
    adjusted = script.payload("all", frame, "2026-12-12T07:00:00+00:00")

    assert raw["columns"] == ["date", "close", "volume"] and raw["rows"] == [["2016-01-04", 200.0, 1000.0], ["2016-01-05", 201.5, 2000.0]]
    assert adjusted["columns"] == ["date", "close"] and adjusted["rows"] == [["2016-01-04", 200.0], ["2016-01-05", 201.5]]
    for made in (raw, adjusted):
        assert (made["key"], made["symbol"], made["kind"], made["asof"]) == ("SPY", "SPY", "known", None)
        assert made["span"] == ["2016-01-04", "2026-11-30"] and made["pulled_utc"] == "2026-12-12T07:00:00+00:00"
        assert (made["bars"], made["first"], made["last"]) == (2, "2016-01-04", "2016-01-05")


def test_what_the_pull_wrote_reads_back_through_the_labs_reader(script, tmp_path):
    import json

    frame = pd.DataFrame({"close": [200.0, 201.5], "volume": [1000.0, 2000.0]}, index=[date(2016, 1, 4), date(2016, 1, 5)])
    path = tmp_path / "SPY.json"
    path.write_text(json.dumps(script.payload("all", frame, "2026-12-12T07:00:00+00:00")), encoding="utf-8")

    assert spy.read(path) == {date(2016, 1, 4): 200.0, date(2016, 1, 5): 201.5}
