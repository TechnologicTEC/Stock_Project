"""WS18-RDM and WS18-OCFP (registry ws_18.yaml), by the tables of the design, Sections 2, 4 and 5: one test or more for each row, on made-up filings worked out by hand. Every value goes through
made_up.values, which adds a report filed after the scoring day and the other days' caps and codes, and holds that none of them is seen and that each could have changed the value."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from research.lab import registry, rule_scan
from research.lab.features import filed
from research.lab.features.ws_18 import ocfp, rdm
from tests.research.ws_18.made_up import AS_OF, CASH, CASH_2, DEPRECIATION, INCOME, RESEARCH, RESEARCH_2, TRUST, panel, part, put_together, values, year

FEATURES = {"RDM": rdm.FEATURE, "OCFP": ocfp.FEATURE}
TAGS = {"RDM": (RESEARCH, RESEARCH_2), "OCFP": (CASH, CASH_2)}
ITEM = {"RDM": "research_and_development", "OCFP": "operating_cash_flow"}
EVERY = pytest.mark.parametrize("name", list(FEATURES))
ENTRIES = {entry["id"]: entry for entry in yaml.safe_load((registry.FOLDER / "ws_18.yaml").read_text(encoding="utf-8"))["questions"]}


def of(name: str, companies: dict, caps: dict | None = None, codes: dict | None = None) -> dict:
    """{name: value} of the names that have one; the rest are in the answer, blank."""
    got = values(FEATURES[name], companies, caps, codes)
    assert list(got.index) == list(companies) and got.dtype == float
    return got.dropna().to_dict()


# --- the figure: Section 4's and 5's first rows, and Section 2's on the filed figures ---------------------

@EVERY
def test_the_value_is_the_twelve_months_over_the_market_cap(name):
    first, _ = TAGS[name]
    assert of(name, {"A": {first: [year(20.0)]}, "B": {first: put_together(again=20.0)}}, {"B": 400.0}) == {"A": 20 / 200, "B": 110 / 400}


@EVERY
def test_the_second_tag_is_used_only_where_the_first_has_no_figure_in_date_even_if_it_is_newer(name):
    first, second = TAGS[name]
    newer, too_old = [year(10.0, "2022-03-31", "2022-05-10")], [year(20.0, "2021-10-31", "2021-12-20")]
    assert of(name, {"BOTH": {first: [year(20.0)], second: newer}, "SECOND": {second: newer}, "OLD": {first: too_old, second: newer}}) == {"BOTH": 0.1, "SECOND": 0.05, "OLD": 0.05}


@EVERY
def test_a_figure_the_lab_blanks_for_two_bases_is_not_filled_by_the_second_tag_or_an_older_period(name):
    first, second = TAGS[name]
    assert of(name, {"TWO": {first: put_together(again=40.0), second: [year(10.0)]}, "ONE": {first: put_together(again=20.0), second: [year(10.0)]}}) == {"ONE": 110 / 200}


@EVERY
def test_no_period_that_ended_over_200_days_before_the_scoring_day(name):
    first, _ = TAGS[name]
    assert of(name, {"IN": {first: [year(20.0, "2021-11-12", "2022-01-10")]}, "OUT": {first: [year(20.0, "2021-11-11", "2022-01-10")]}}) == {"IN": 0.1}


@EVERY
def test_a_figure_is_read_as_soon_as_it_is_public_and_the_newest_is_taken(name):
    first, _ = TAGS[name]
    assert of(name, {"A": {first: [year(20.0), year(30.0, "2022-03-31", "2022-05-31")]}, "B": {first: [year(20.0), year(30.0, "2022-03-31", "2022-06-01")]}}) == {"A": 0.15, "B": 0.1}


@EVERY
def test_a_figure_is_as_first_filed(name):
    """OLDER has a year before it, as almost every real name has. In a month where no name has one and a figure was filed again, the lab's helper stops with a KeyError
    (research/lab/features/filed.py, _with_the_year_before: an empty list of flags is read as a choice of no columns). It is on the lead's list; no real month is like that."""
    first, _ = TAGS[name]
    companies = {"A": {first: [year(20.0), year(90.0, filed="2022-05-20")]}, "OLDER": {first: [year(30.0), year(25.0, "2020-12-31", "2021-02-20")]}}
    assert of(name, companies) == {"A": 0.1, "OLDER": 0.15}


@EVERY
def test_no_line_filed_is_blank_and_never_zero_even_where_the_lab_says_it_may_be(name):
    other = {"RDM": {CASH: [year(5.0)]}, "OCFP": {RESEARCH: [year(5.0)]}}[name]
    companies = {"NONE": other, "NOTHING": {}, "A": {TAGS[name][0]: [year(20.0)]}}
    assert of(name, companies) == {"A": 0.1}
    if name == "RDM":
        assert filed.figures(panel(companies).at(AS_OF), ITEM[name])["may_be_zero"].to_dict() == {"NONE": True, "NOTHING": False, "A": False}


def test_nothing_stands_in_for_a_cash_flow_that_was_not_filed():
    accounts = {INCOME: [year(30.0)], DEPRECIATION: [year(10.0)]}
    assert of("OCFP", {"NONE": accounts, "A": {**accounts, CASH: [year(20.0)]}}) == {"A": 0.1}


@EVERY
def test_a_filed_zero_is_zero(name):
    assert of(name, {"NIL": {TAGS[name][0]: [year(0.0)], TAGS[name][1]: [year(10.0)]}, "A": {TAGS[name][0]: [year(20.0)]}}) == {"NIL": 0.0, "A": 0.1}


def test_research_spending_below_zero_is_blank_and_the_second_tag_does_not_fill_it():
    assert of("RDM", {"BELOW": {RESEARCH: [year(-3.0)], RESEARCH_2: [year(10.0)]}, "BELOW2": {RESEARCH_2: [year(-3.0)]}, "A": {RESEARCH: [year(20.0)]}}) == {"A": 0.1}


def test_a_negative_cash_flow_is_kept_and_ranks_lowest():
    got = values(FEATURES["OCFP"], {"BELOW": {CASH: [year(-20.0)]}, "NIL": {CASH: [year(0.0)]}, "A": {CASH: [year(20.0)]}})
    assert got.to_dict() == {"BELOW": -0.1, "NIL": 0.0, "A": 0.1} and got.rank().to_dict() == {"BELOW": 1, "NIL": 2, "A": 3}


# --- the market value ---------------------------------------------------------------------------------------

@EVERY
def test_the_market_cap_is_the_labs_own_of_the_scoring_day_and_a_name_with_none_is_blank(name):
    """made_up.values adds the caps of the scoring days before and after, for the name that has none on the day too."""
    same = {TAGS[name][0]: [year(20.0)]}
    assert of(name, {"SMALL": same, "LARGE": same, "NOCAP": same}, {"SMALL": 50.0, "LARGE": 1000.0, "NOCAP": None}) == {"SMALL": 0.4, "LARGE": 0.02}


# --- the SIC code -------------------------------------------------------------------------------------------

CODES = ["0600", "5999", "6000", "6021", "6311", "6512", "6797", "6798", "6799", "6999", "7000", None]
LEFT_OUT = {"RDM": {"6798"}, "OCFP": {"6000", "6021", "6311", "6512", "6797", "6798", "6799", "6999"}}


@EVERY
def test_who_has_no_value_by_the_code_of_the_scoring_day_and_a_name_with_no_code_is_kept(name):
    """RDM: property trusts (6798) alone, so banks and insurers that file the line are kept. OCFP: 6000 to 6999. made_up.values gives every name another code on the other days."""
    companies = {f"N{code}": {TAGS[name][0]: [year(20.0)]} for code in CODES}
    got = of(name, companies, codes={f"N{code}": code for code in CODES})
    assert got == {f"N{code}": 0.1 for code in CODES if code not in LEFT_OUT[name]} and f"N{TRUST}" not in got


# --- nothing else is done to a value -----------------------------------------------------------------------

@EVERY
def test_nothing_is_trimmed_logged_or_made_relative_to_other_names(name):
    first, _ = TAGS[name]
    amounts = {"A": 1.0, "B": 20.0, "C": 21.0, "D": 5e9}
    assert of(name, {key: {first: [year(amount)]} for key, amount in amounts.items()}) == {key: amount / 200 for key, amount in amounts.items()}
    assert of(name, {"B": {first: [year(20.0)]}}) == {"B": 0.1}                                              # the same with no other name there


@EVERY
@pytest.mark.parametrize("times", [3, 7, 11])
def test_equal_companies_and_one_of_another_size_with_the_same_proportions_have_the_same_value_to_the_last_digit(name, times):
    first, amount, cap = TAGS[name][0], 1_234_567_891.0, 87_654_321_987.0
    got = of(name, {"A": {first: [year(amount)]}, "TWIN": {first: [year(amount)]}, "LARGE": {first: [year(amount * times)]}}, {"A": cap, "TWIN": cap, "LARGE": cap * times})
    assert got["A"] == got["TWIN"] == got["LARGE"] == amount / cap


# --- the entries, and what the modules reach ---------------------------------------------------------------

@EVERY
def test_the_label_is_the_entrys_and_a_higher_value_is_the_one_predicted_to_do_better(name):
    label, entry = FEATURES[name].label, ENTRIES[f"WS18-{name}"]
    assert (label.id, label.workstream, label.expected_sign) == (entry["id"], "ws-18", entry["predicted_sign"]) and label.expected_sign == 1
    assert label.inputs == (ITEM[name], "market_caps", "sic_codes")


def test_the_features_are_these_and_none_opens_a_file_or_reaches_the_lab_another_way():
    folder = Path(rdm.__file__).parent
    assert {path.stem for path in folder.glob("*.py")} == {"__init__", "parts", "rdm", "ocfp", "combined"}
    lab = [line.split()[1] for path in folder.glob("*.py") for line in path.read_text(encoding="utf-8").splitlines() if line.startswith(("from research", "import research"))]
    assert lab and all(module == "research.lab.features" or module.startswith("research.lab.features.") for module in lab)
    root = folder.parents[4]
    assert not any("ws_18" in path for path in rule_scan.features_that_open(root))


def test_a_report_of_part_of_a_year_alone_is_no_twelve_months():
    """The control beside put_together: the first quarter by itself gives nothing."""
    assert of("OCFP", {"PART": {CASH: [part(30.0, "2022-01-01", "2022-03-31", "2022-05-01")]}, "A": {CASH: [year(20.0)]}}) == {"A": 0.1}


def test_the_values_are_a_series_of_numbers_for_every_name():
    got = values(FEATURES["RDM"], {"A": {RESEARCH: [year(20.0)]}, "EMPTY": {}})
    assert isinstance(got, pd.Series) and list(got.index) == ["A", "EMPTY"] and np.isnan(got["EMPTY"]) and got["A"] == 0.1
