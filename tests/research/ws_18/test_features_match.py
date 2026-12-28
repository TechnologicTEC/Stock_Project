"""The comparison of WS-18's features with the values measured before registration (features_match.py): that it can say no, that it names what differs, and that it knows whether the values beside
them are those that results/values_only_<index>.json was made from. Made-up filings only."""
from __future__ import annotations

import copy
import json

import numpy as np
import pandas as pd
import pytest

from research.workstreams.ws_18 import features_match as fm
from research.workstreams.ws_18 import values_only as vo
from tests.research.ws_18.made_up import AS_OF, CASH, RESEARCH, RESEARCH_2, panel, year

NAN = float("nan")


def month() -> pd.DataFrame:
    """25 companies, five of which file no research spending, a bank, a property trust, one with no market cap, one below zero in both and one with nothing."""
    companies = {f"N{n:02d}": {CASH: [year(10.0 + n)], **({RESEARCH if n % 2 else RESEARCH_2: [year(90.0 - n)]} if n < 20 else {})} for n in range(25)}
    both = {CASH: [year(20.0)], RESEARCH: [year(20.0)]}
    companies |= {"BANK": both, "TRUST": both, "NOCAP": both, "BELOW": {CASH: [year(-20.0)], RESEARCH: [year(-20.0)]}, "EMPTY": {}}
    return fm.one_month(panel(companies, {"NOCAP": None}, {"BANK": "6021", "TRUST": "6798"}).at(AS_OF), {("2022-06", "N00"): "Energy"})


def recorded(frame: pd.DataFrame) -> dict:
    """What values_only.py would have written of these rows, by way of a file."""
    return json.loads(json.dumps({"tables": {"filed_figures": "aa", "control_table": "cc"}, "months": ["2022-06", "2022-06", 1], "member_months": len(frame), **fm.summed_up(frame, 1)}))


def test_the_features_and_the_values_measured_agree_on_made_up_companies():
    got = fm.compared(month())
    assert got["every_value_is_the_same"] and got["that_differ"] == [] and list(got["each"]) == ["WS18-RDM", "WS18-OCFP", "WS18-ALL"]
    assert {name: (one["with_a_value_in_both"], one["blank_in_both"]) for name, one in got["each"].items()} == {"WS18-RDM": (21, 9), "WS18-OCFP": (26, 4), "WS18-ALL": (27, 3)}
    assert all(one["rows"] == 30 for one in got["each"].values())


@pytest.mark.parametrize("name", ["WS18-RDM", "WS18-OCFP", "WS18-ALL"])
@pytest.mark.parametrize("change", [lambda value: np.nextafter(value, 9.0), lambda value: NAN], ids=["the last digit", "a blank"])
def test_one_value_that_differs_is_seen_and_named(name, change):
    frame = month()
    frame.loc[3, name] = change(frame.at[3, name])
    got = fm.compared(frame)
    assert not got["every_value_is_the_same"] and [(one["entry"], one["month"], one["key"]) for one in got["that_differ"]] == [(name, "2022-06", "N03")]
    assert got["that_differ"][0]["measured"] == frame.at[3, f"measured {name}"] and [one["the_same"] for one in got["each"].values()].count(False) == 1


def test_a_value_where_the_measure_had_none_is_named_and_an_infinite_one_never_passes():
    frame = month()
    frame.loc[frame["key"] == "EMPTY", "WS18-OCFP"] = 0.0
    assert [one["key"] for one in fm.compared(frame)["that_differ"]] == ["EMPTY"]
    frame = month()
    frame.loc[3, ["WS18-OCFP", "measured WS18-OCFP"]] = np.inf
    assert not fm.compared(frame)["every_value_is_the_same"]


def test_the_values_beside_them_are_held_to_what_the_file_says_of_its_own():
    frame, tables = month(), {"filed_figures": "aa"}
    said = recorded(frame)
    assert fm.not_as_recorded(frame, ["2022-06"], tables, said) == []
    assert said["coverage"]["WS18-RDM"]["by_sector"] and said["why_blank"]["WS18-RDM"]["a property trust"] == 1 and len(said["research_spending_by_tag_pct"]) == 2
    for where, wrong in ((("tables", "filed_figures"), "ab"), (("member_months",), 31), (("coverage", "WS18-ALL", "of_all_members"), 1.0), (("why_blank", "WS18-OCFP", "no market cap"), 7),
                         (("research_spending_by_tag_pct", RESEARCH), 1.0), (("alike_among_themselves", "WS18-RDM", "WS18-OCFP"), 0.0), (("months",), ["2022-06", "2022-07", 2])):
        other = copy.deepcopy(said)
        at = other
        for step in where[:-1]:
            at = at[step]
        assert at[where[-1]] != wrong
        at[where[-1]] = wrong
        assert fm.not_as_recorded(frame, ["2022-06"], tables, other) == [where[0]], where


def test_it_reads_the_values_from_the_script_that_made_them():
    assert fm.MEASURED_AT == "6b0fa5a" and fm.NAMES == [*vo.ENTRIES, vo.ALL]
    frame = month()
    assert frame["measured WS18-RDM"].notna().sum() == 21 and set(frame["RDM_tag"].dropna()) == {RESEARCH, RESEARCH_2}


def test_what_is_found_can_be_written_down():
    frame = month()
    frame.loc[3, "WS18-RDM"] = NAN
    assert json.loads(json.dumps(fm.compared(frame)))["that_differ"][0]["feature"] is None
