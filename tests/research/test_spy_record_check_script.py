"""The script that holds Alpaca's 41 listed dividends of SPY against the fund's own record
(research/workstreams/phase-1/spy_record_check.py; the owner, 12 Dec 2026, session 4: "Stop and bring me ... any listed
dividend other than March 2016 and June 2018 that differs from the record"). The script is loaded without being run."""
from __future__ import annotations

import importlib.util
from datetime import date
from pathlib import Path

import pytest

from research.lab import spy_record

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "research" / "workstreams" / "phase-1" / "spy_record_check.py"


@pytest.fixture(scope="module")
def script():
    spec = importlib.util.spec_from_file_location("spy_record_check", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_script_makes_no_call_reads_both_files_by_their_hash_and_writes_through_the_door(script):
    text = SCRIPT.read_text(encoding="utf-8")
    code = " ".join(text.split()).split('"""', 2)[2]

    assert "use_scratch(" not in text.split("def main(")[0]            # it can be loaded here
    assert "with pull.no_network():" in code                           # it is not a pull: it has no business on the network
    assert "results.write_new(OUT, " in code
    assert "spy_record.read(" in code and 'pulled["files"]["dividends"]["sha256"]' in code


def test_the_stated_totals_are_the_eleven_years_and_the_two_halves_each_with_its_filing(script):
    got = script.stated_totals(script.TOTALS)

    assert [(row["period_end"], row["months"]) for row in got if row["months"] == 12] == [(date(year, 9, 30), 12) for year in range(2016, 2027)]
    assert [(row["period_end"], row["months"]) for row in got if row["months"] == 6] == [(date(2016, 3, 31), 6), (date(2026, 3, 31), 6)]
    assert len(got) == 13 and all(row["filing"].startswith("0001193125-") and row["a_unit"] > 0 and row["row_label"] for row in got)


def _filings(figure: str) -> dict:
    return {"documents": [{"accession": "0001-16", "passages": [
        "DISTRIBUTIONS TO UNITHOLDERS FROM NET INVESTMENT INCOME (3,930,525,113 ) (3,768,615,848 )",
        f"Contribution by Trustee 0.03 Less Distributions from: Net investment income ({figure} ) (4.13 ) (3.68 ) Net asset value"]}]}


def test_every_stated_total_is_the_first_figure_after_its_row_label_in_its_own_filing(script):
    stated = [{"period_end": date(2016, 9, 30), "months": 12, "a_unit": 4.42, "filing": "0001-16",
               "row_label": "Less Distributions from: Net investment income"}]

    assert script.not_cited(stated, _filings("4.42")) == []
    assert script.not_cited(stated, _filings("4.24")) == ["0001-16: the filing's row reads 4.24, the table 4.42"]
    assert script.not_cited([{**stated[0], "filing": "0009-99"}], _filings("4.42")) == ["0009-99: no such filing among those read"]
    assert script.not_cited([{**stated[0], "row_label": "Distributions a unit"}], _filings("4.42")) == ["0001-16: its row label is not in the passages read"]


def _held(*, differ=(), not_listed=(("2016-03-18", 0.0), ("2018-06-15", 0.0))) -> dict:
    return {"differ": [{"ex_date": day, "reads": spy_record.ANOTHER_AMOUNT} for day in differ],
            "not_listed": [{"ex_date": day, "record": "1.000000", "capital_gain": gain} for day, gain in not_listed],
            "record_rows_with_a_capital_gain": [day for day, gain in not_listed if gain]}


def test_only_the_two_quarters_not_listed_and_nothing_differing_is_what_lets_the_work_carry_on(script):
    assert script.what_follows(_held()) == {"carry_on": True, "stops": []}


@pytest.mark.parametrize("held, says", [
    (_held(differ=("2020-12-18",)), "differs from the record"),
    (_held(not_listed=(("2016-03-18", 0.0), ("2018-06-15", 0.0), ("2019-06-21", 0.0))), "2019-06-21"),
    (_held(not_listed=(("2018-06-15", 0.0),)), "March 2016"),
    (_held(not_listed=(("2016-03-18", 0.0),)), "June 2018"),
    (_held(not_listed=(("2016-03-18", 0.0), ("2016-03-24", 0.0), ("2018-06-15", 0.0))), "March 2016"),
    (_held(not_listed=(("2016-03-18", 0.01), ("2018-06-15", 0.0))), "capital gain"),
])
def test_anything_else_stops_the_work_and_is_brought_to_him(script, held, says):
    got = script.what_follows(held)

    assert got["carry_on"] is False and any(says in stop for stop in got["stops"])
