"""The script that checks SPY's series as a run is handed it and writes the new result
(research/workstreams/phase-1/spy_series_check.py; the owner, 12 Dec 2026, session 4: "Any new result goes in a new file:
pull_spy.json is not written over"). The script is loaded without being run."""
from __future__ import annotations

import importlib.util
from datetime import date
from pathlib import Path

import pytest

from research.lab import spy, spy_record

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "research" / "workstreams" / "phase-1" / "spy_series_check.py"


@pytest.fixture(scope="module")
def script():
    spec = importlib.util.spec_from_file_location("spy_series_check", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_script_makes_no_call_runs_from_a_clean_working_copy_and_writes_a_new_file(script):
    text = SCRIPT.read_text(encoding="utf-8")
    code = " ".join(text.split()).split('"""', 2)[2]

    assert "use_scratch(" not in text.split("def main(")[0]
    assert "with pull.no_network():" in code and "working_copy.require_clean(" in code
    assert "results.write_new(OUT, " in code and script.OUT == spy.SERIES_RESULT and script.OUT.name != spy.RESULT.name
    assert "spy.check_handed(" in code and "spy.read_rulings(spy.RULINGS)" in code
    assert "yfinance" not in code.replace('paths.raw("yfinance", "SPY", "SPY.jsonl")', "")      # Yahoo: the market's days only


def test_the_table_in_git_takes_two_dividends_out_and_names_one_known_limit():
    rows = spy.read_rulings(spy.RULINGS)

    assert [(row["ex_date"], row["ruling"]) for row in rows] == [(date(2016, 3, 18), spy.TAKE_OUT), (date(2018, 6, 15), spy.TAKE_OUT),
                                                                 (date(2026, 3, 20), spy.KNOWN_LIMIT)]
    # The table is held to its hash, so who ruled is written there as it was on that day: the ruling's date is what is asked for.
    assert all("State Street" in row["cites"] and "sha256" in row["cites"] and ", 12 Dec 2026" in row["cites"] for row in rows[:2])
    assert ", 12 Dec 2026" in rows[2]["cites"] and "known limit" in rows[2]["cites"]


def _rulings() -> list[dict]:
    return [{"ex_date": date(2016, 3, 18), "amount": 1.049604, "ruling": spy.TAKE_OUT, "the_series_step": None, "cites": "the record"},
            {"ex_date": date(2026, 3, 20), "amount": 1.796999, "ruling": spy.KNOWN_LIMIT, "the_series_step": 1.00277, "cites": "the owner"}]


def _record() -> list[dict]:
    return [{"ex_date": date(2016, 3, 18), "amount": 1.049604, "amount_as_printed": "1.049604", "decimals": 6, "capital_gain": 0.0},
            {"ex_date": date(2026, 3, 20), "amount": 1.796999, "amount_as_printed": "1.796999", "decimals": 6, "capital_gain": 0.0}]


def _compared(*, carry_on: bool = True, not_listed=("2016-03-18",)) -> dict:
    return {"what_follows": {"carry_on": carry_on, "stops": []},
            "held": {"not_listed": [{"ex_date": day, "record": "1.049604"} for day in not_listed],
                     "listed": [{"ex_date": "2026-03-20", "listed": 1.796999, "record": "1.796999", "reads": spy_record.AGREES}]}}


def _pulled(step: float = 1.00277) -> dict:
    return {"check": {"c_every_listed_dividend_is_taken_out_once": {"not_once": [{"ex_date": "2026-03-20", "rate": 1.796999, "the_step": step}]}}}


def test_a_table_whose_every_row_is_what_the_record_and_the_pull_hold_has_nothing_wrong(script):
    assert script.not_the_records(_rulings(), _record(), _compared(), _pulled()) == []


@pytest.mark.parametrize("change, says", [
    (lambda r, rec, c, p: (r, [{**rec[0], "amount": 1.05, "amount_as_printed": "1.050000"}, rec[1]], c, p), "is not the record's"),
    (lambda r, rec, c, p: (r, rec[1:], c, p), "holds no distribution"),
    (lambda r, rec, c, p: (r, rec, _compared(not_listed=()), p), "not listed"),
    (lambda r, rec, c, p: (r, rec, _compared(carry_on=False), p), "did not let the work carry on"),
    (lambda r, rec, c, p: (r, rec, c, _pulled(step=1.0031)), "is not the step the pull measured"),
    (lambda r, rec, c, p: (r, rec, c, {"check": {"c_every_listed_dividend_is_taken_out_once": {"not_once": []}}}), "did not fail on"),
])
def test_a_row_that_is_not_what_the_record_or_the_pull_holds_is_named(script, change, says):
    got = script.not_the_records(*change(_rulings(), _record(), _compared(), _pulled()))

    assert len(got) >= 1 and any(says in line for line in got)
