"""The comparison of WS-02's features with the list's own script (features_match.py): that it can say no, and that it counts names right."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import pytest

from research.workstreams.ws_02 import features_match as fm
from tests.research.ws_02.made_up import company, view

NAN = float("nan")


def _month() -> pd.DataFrame:
    """25 companies, a bank, one with three of the seven and one with nothing."""
    many = {f"N{i:02d}": company(gross_profit=(400.0 + i, 340.0), net_income=(100.0 + i, 80.0)) for i in range(25)}
    others = {"BANK": company(), "THREE": company(without=("gross_profit", "inventory", "current_assets")), "EMPTY": {}}
    return fm.one_month(view({**many, **others}, {"BANK": "6022"}))


@pytest.mark.parametrize("mine, listed, matches", [
    ((1.0, NAN, 3.0), (1.0, NAN, 3.0 + 1e-10), True), ((1.0, 5e6), (1.0, 5e6 + 1e-4), True), ((1.0, 2.0), (1.0, 2.0 + 1e-8), False),
    ((1.0, NAN), (1.0, 2.0), False), ((1.0, 2.0), (1.0, NAN), False), ((1.0, np.inf), (1.0, np.inf), False), ((NAN, NAN), (NAN, NAN), False)])
def test_a_match_and_what_is_none(mine, listed, matches):
    assert fm.beside(pd.Series(mine), pd.Series(listed))["matches"] is matches


def test_the_features_and_the_lists_script_agree_on_made_up_companies_and_one_changed_value_is_seen():
    frame = _month()
    got = fm.compared(frame)
    assert got["every_feature_matches"] and set(got["each"]) == {*fm.SEVEN, "WS02-ALL"} and len(got["each"]) == 8
    assert got["each"]["WS02-GPA"]["with_a_value_in_both"] == 25 and got["each"]["WS02-CFOA"]["with_a_value_in_both"] == 26

    frame.loc[3, "WS02-NOA"] += 1e-6
    again = fm.compared(frame)
    assert not again["every_feature_matches"] and [name for name, one in again["each"].items() if not one["matches"]] == ["WS02-NOA"]


def test_two_names_of_one_company_must_have_the_same_values():
    frame = _month()
    frame.loc[frame["key"] == "N01", "filings"] = "N00"
    unlike = fm.same_company(frame)                                                               # two companies, passed off as one
    assert unlike["groups_of_names"] == 1 and unlike["keys"] == ["N00", "N01"] and unlike["groups_with_unequal_values"]["WS02-GPA"] == 1 and not unlike["all_equal"]

    frame.loc[frame["key"] == "N01", fm.NAMES] = frame.loc[frame["key"] == "N00", fm.NAMES].to_numpy()
    assert fm.same_company(frame)["all_equal"]
    frame.loc[frame["key"] == "N01", "WS02-CFOA"] = NAN                                           # a blank beside a value
    assert fm.same_company(frame)["groups_with_unequal_values"]["WS02-CFOA"] == 1
    frame.loc[frame["key"] == "N01", "sic"] = "6022"                                              # another code: another case
    assert fm.same_company(frame)["groups_of_names"] == 0


def test_names_with_four_of_the_seven_by_year():
    frame = pd.concat([_month().assign(month=month) for month in ("2022-05", "2022-06", "2023-01")], ignore_index=True)
    got = fm.names_with_four(frame)
    year = got["by_year"]["2022"]
    assert list(got["by_year"]) == ["2022", "2023"] and (year["months"], got["window"]["months"]) == (2, 3)
    assert (year["members_a_month"], year["not_financial_a_month"], year["with_four_a_month"], year["fewest_in_a_month"]) == (28.0, 27.0, 25.0, 25)
    assert (year["with_four_pct_of_all_members"], year["with_four_pct_of_those_not_financial"]) == (89.3, 92.6)
    assert {n: share for n, share in year["how_many_of_the_seven_pct_of_those_not_financial"].items() if share} == {"0": 3.7, "3": 3.7, "7": 92.6}


def test_a_combination_that_does_not_follow_the_count_is_an_error():
    frame = _month()
    frame.loc[0, "WS02-ALL"] = NAN
    with pytest.raises(ValueError, match="four of the seven"):
        fm.names_with_four(frame)


def test_what_is_found_can_be_written_down():
    frame = _month()
    assert json.loads(json.dumps({**fm.compared(frame), **fm.names_with_four(frame)}))["every_feature_matches"] is True
