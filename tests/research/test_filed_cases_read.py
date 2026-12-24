"""
The differences between two readings of the filed figures that were read and let through one by one (research/workstreams/phase_2/filed_cases_read.py), for
checks 1 and 7. The owner, 24 Dec 2026: "Record each one by itself, never by loosening a check".
"""
from __future__ import annotations

from datetime import date

import pytest

from research.workstreams.phase_2 import filed_cases_read as cases
from research.workstreams.phase_2 import filed_check_right_company as right

D = date.fromisoformat
HEAD = "index,key,filings,item,what,first_as_of,last_as_of,member_months,lab,other,cause,filing,filed,evidence\n"
ROW = "sp400,X,0000000001,assets,the year before,2020-05-29,2020-07-31,3,8.5,blank,two filings on one day,0000000001-19-000002,2019-05-07,Why it is right.\n"


@pytest.fixture
def one(tmp_path):
    path = tmp_path / "read.csv"
    path.write_text(HEAD + ROW, encoding="utf-8")
    return cases.read(path)


ASKED = dict(index="sp400", filings="0000000001", day=D("2020-06-30"), item="assets", what="the year before", lab=8.5, other=None)


def test_the_case_read_is_covered_on_each_of_its_days(one):
    assert [cases.case_of(one, **{**ASKED, "day": D(day)}) is not None for day in ("2020-05-28", "2020-05-29", "2020-07-31", "2020-08-31")] == [False, True, True, False]


@pytest.mark.parametrize("change", [{"index": "sp500"}, {"filings": "0000000002"}, {"item": "equity"}, {"what": "the figure"}, {"lab": 8.6}, {"lab": None}, {"other": 8.5}, {"other": 0.0}])
def test_anything_else_is_not_covered_and_neither_is_the_case_once_a_value_moves(one, change):
    assert cases.case_of(one, **ASKED) is not None and cases.case_of(one, **{**ASKED, **change}) is None


@pytest.mark.parametrize("name", ["filing", "filed", "evidence", "cause", "other", "lab"])
def test_a_case_names_its_filing_both_values_and_why(tmp_path, name):
    fields = dict(zip(HEAD.strip().split(","), ROW.strip().split(",")))
    path = tmp_path / "read.csv"
    path.write_text(HEAD + ",".join({**fields, name: ""}.values()) + "\n", encoding="utf-8")

    with pytest.raises(ValueError, match="names its filing"):
        cases.read(path)


def test_rows_are_split_into_those_nobody_read_and_those_that_were(one):
    rows = [{"n": 1, "asked": ASKED}, {"n": 2, "asked": {**ASKED, "lab": 9.0}}]

    left, let_through = cases.split(rows, one)
    assert [row["n"] for row in left] == [2] and [(row["n"], row["read"]) for row in let_through] == [(1, "Why it is right.")]
    assert "asked" not in {**left[0], **let_through[0]}


def test_the_cases_on_record_are_single_figures_of_different_causes_and_touch_10_member_months_at_most():
    """The owner's four conditions, 24 Dec 2026, those that a file can show. Check 6's one case counts too."""
    there = cases.read()

    assert [(row["key"], row["item"], row["what"], row["lab"], row["other"], row["member_months"]) for row in there][:1] == [("PZZA", "operating_income", "the year before", 8572000.0, None, 3)]
    assert len({(row["key"], row["item"]) for row in there}) == len({row["cause"] for row in there}) == len(there)
    assert sum(row["member_months"] for row in there) + len(right.read_since(right.READ_SINCE)) <= cases.MOST == 10
