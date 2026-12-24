"""The seven features of WS-02 and their combination (registry ws_02.yaml), by step 4 of the evaluate-factor skill: what each gives on figures
worked out by hand, what a blank, a bank and another day do to it, that equal inputs give equal values, and that nothing filed after
the scoring day moves it. Made-up filings only (made_up.py)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from research.lab import feature_tables, registry
from research.lab.features import combination
from research.lab.features.ws_02 import accr, cfoa, combined, dgpa, gpa, invch, noa, pacc
from tests.research.ws_02.made_up import AS_OF, LATER, TAG, WHOLE_GROUP, company, row, view

FEATURES = {"GPA": gpa.FEATURE, "NOA": noa.FEATURE, "INVCH": invch.FEATURE, "PACC": pacc.FEATURE, "ACCR": accr.FEATURE, "CFOA": cfoa.FEATURE,
            "DGPA": dgpa.FEATURE}
EVERY = pytest.mark.parametrize("name", list(FEATURES))
BY_HAND = {"GPA": 400 / 2000, "NOA": -(500 + 20 + 800 - 100 - 40) / 1800, "INVCH": -30 / 1900, "PACC": 30 / 100,
           "ACCR": -(100 - 20 - 40 + 10 - 30) / 1900, "CFOA": 130 / 2000, "DGPA": 400 / 2000 - 340 / 1800}
NEEDS = {"GPA": ("gross_profit", "assets"), "NOA": ("equity", "cash", "assets"), "INVCH": ("inventory", "assets"),
         "PACC": ("net_income", "operating_cash_flow", "assets"), "ACCR": ("current_assets", "cash", "current_liabilities", "depreciation", "assets"),
         "CFOA": ("operating_cash_flow", "assets"), "DGPA": ("gross_profit", "assets")}
A_YEAR_BACK = {"NOA": ("assets",), "INVCH": ("inventory", "assets"), "ACCR": ("current_assets", "cash", "current_liabilities", "assets"),
               "DGPA": ("gross_profit", "assets")}
ENTRIES = {entry["id"]: entry for entry in yaml.safe_load((registry.FOLDER / "ws_02.yaml").read_text(encoding="utf-8"))["questions"]}


def _of(name: str, *, codes=None, **changed) -> float:
    return FEATURES[name].values(view({"A": company(**changed)}, codes))["A"]


@EVERY
def test_the_value_by_hand(name):
    assert _of(name) == pytest.approx(BY_HAND[name], rel=1e-12)


@EVERY
def test_a_name_with_no_filings_is_blank_and_stays_in_the_answer(name):
    got = FEATURES[name].values(view({"A": company(), "EMPTY": {}}))
    assert list(got.index) == ["A", "EMPTY"] and np.isfinite(got["A"]) and np.isnan(got["EMPTY"])


# --- equal inputs give equal values -----------------------------------------------------------------------

ODD = {"gross_profit": (1_234_567_891.0, 1_134_567_893.0), "assets": (7_654_321_987.0, 7_154_321_983.0), "inventory": (333_333_337.0, 313_333_331.0),
       "net_income": (223_456_789.0, 213_456_781.0), "operating_cash_flow": (423_456_787.0, 400_000_009.0), "depreciation": (98_765_431.0, 91_765_433.0),
       "current_assets": (1_600_000_033.0, 1_500_000_001.0), "current_liabilities": (900_000_011.0, 870_000_017.0), "equity": (2_800_000_027.0, 2_750_000_029.0)}


@EVERY
def test_two_companies_with_the_same_figures_have_the_same_value_to_the_last_digit(name):
    got = FEATURES[name].values(view({"A": company(**ODD), "OTHER": company(), "Z": company(**ODD)}))
    assert got["A"] == got["Z"] and np.isfinite(got["A"]) and got["A"] != got["OTHER"]


@EVERY
@pytest.mark.parametrize("times", [3, 7, 11])
def test_a_company_of_another_size_with_the_same_proportions_has_the_same_value_to_the_last_digit(name, times):
    """The sums are of whole dollars, and there is one division at the end of each: so nothing is rounded before it."""
    got = FEATURES[name].values(view({"A": company(**ODD), "B": company(times, **ODD)}))
    assert got["A"] == got["B"] and np.isfinite(got["A"])


def test_the_same_total_made_of_other_parts_is_the_same_value_to_the_last_digit():
    noa_ = FEATURES["NOA"].values(view({"A": company(), "B": company(long_term_debt=(413.0, 520.0), minority_interest=(107.0, 20.0)),
                                        "C": company(cash=(33.0, 90.0), short_term_investments=(107.0, 30.0))}))
    accr_ = FEATURES["ACCR"].values(view({"A": company(), "B": company(current_assets=(607.0, 500.0), current_liabilities=(307.0, 260.0)),
                                          "C": company(debt_due_in_a_year=(28.0, 20.0), short_term_borrowings=(12.0, 10.0))}))
    assert noa_.nunique() == 1 and accr_.nunique() == 1 and len(noa_) == len(accr_) == 3


def test_no_change_is_nil_and_shares_a_rank_with_any_other_nil():
    same = company(gross_profit=(400.0, 360.0), inventory=(150.0, 150.0))
    much_larger = company(1000, gross_profit=(400.0, 360.0), inventory=(150.0, 150.0))
    for name in ("DGPA", "INVCH"):
        assert (FEATURES[name].values(view({"A": same, "B": much_larger})) == 0).all()


def test_equal_companies_share_a_place_in_the_combination():
    many = {f"N{i:02d}": company(gross_profit=(400.0 + i, 340.0), inventory=(150.0 + i, 120.0), net_income=(100.0 + i, 80.0)) for i in range(22)}
    got = combined.FEATURE.values(view({**many, "TWIN1": company(**ODD), "TWIN2": company(3, **ODD)}))
    assert got["TWIN1"] == got["TWIN2"] and got.notna().all() and got.rank()["TWIN1"] == got.rank()["TWIN2"]


# --- financial companies -----------------------------------------------------------------------------------

@EVERY
@pytest.mark.parametrize("code, kept", [("6000", False), ("6022", False), ("6999", False), ("5999", True), ("7000", True), ("0600", True), (None, True)])
def test_a_financial_company_has_no_value_and_one_with_no_code_is_kept(name, code, kept):
    got = FEATURES[name].values(view({"A": company(), "CONTROL": company()}, {"A": code}))
    assert np.isfinite(got["CONTROL"]) and np.isfinite(got["A"]) == kept


@EVERY
def test_the_code_read_is_the_scoring_days_own(name):
    other_days = [{"date": AS_OF.replace(day=1), "key": "A", "sic": "6022"}, {"date": LATER, "key": "A", "sic": "6022"}]
    assert np.isfinite(FEATURES[name].values(view({"A": company()}, extra=other_days))["A"])


# --- blanks ------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("name, item", [(name, item) for name, items in NEEDS.items() for item in items])
def test_a_line_that_is_needed_and_not_filed_leaves_a_blank_and_never_a_zero(name, item):
    assert np.isnan(_of(name, without=(item,))) and np.isfinite(_of(name))


@pytest.mark.parametrize("name, item", [(name, item) for name, items in A_YEAR_BACK.items() for item in items])
def test_so_does_the_year_before_where_it_is_needed(name, item):
    this_year = {"assets": 2000.0, "gross_profit": 400.0, "inventory": 150.0, "current_assets": 600.0, "cash": 100.0, "current_liabilities": 300.0}[item]
    assert np.isnan(_of(name, **{item: (this_year, None)})) and np.isfinite(_of(name, **{item: (this_year, this_year)}))


@pytest.mark.parametrize("item, value", [("long_term_debt", -680 / 1800), ("minority_interest", -1160 / 1800), ("short_term_investments", -1220 / 1800)])
def test_noa_reads_a_line_never_filed_as_zero_and_only_beside_a_cash_flow(item, value):
    alone = (item, "debt_due_in_a_year") if item == "long_term_debt" else (item,)              # no part of long-term debt, so no total is made
    assert _of("NOA", without=alone) == pytest.approx(value)
    assert np.isnan(_of("NOA", without=(*alone, "operating_cash_flow")))


def test_a_line_filed_during_the_year_is_no_zero():
    filed = company(without=("short_term_investments",))
    filed["ShortTermInvestments"] = [row("ShortTermInvestments", "2021-06-30", 40.0, "2021-08-01")]
    got = FEATURES["NOA"].values(view({"A": filed, "NEVER": company(without=("short_term_investments",))}))
    assert np.isnan(got["A"]) and np.isfinite(got["NEVER"])


def test_accr_reads_its_three_lines_as_zero_this_year_and_the_year_before():
    assert _of("ACCR", without=("short_term_investments",)) == pytest.approx(-(100 - 10 - 40 + 10 - 30) / 1900)
    assert _of("ACCR", without=("short_term_borrowings",)) == pytest.approx(-(100 - 20 - 40 + 5 - 30) / 1900)
    assert _of("ACCR", without=("debt_due_in_a_year", "short_term_borrowings")) == pytest.approx(-(100 - 20 - 40 - 30) / 1900)


def test_accr_has_no_value_where_the_lab_does_not_let_the_debt_due_be_zero():
    """The lab says no zero for long-term debt falling due where short-term borrowings are filed (research.lab.filed_figures)."""
    assert np.isnan(_of("ACCR", without=("debt_due_in_a_year",))) and np.isfinite(_of("ACCR"))


def test_accr_takes_all_the_current_debt_as_one_line_where_both_years_have_it():
    assert _of("ACCR", current_debt_all=(47.0, 31.0)) == pytest.approx(-(100 - 20 - 40 + 16 - 30) / 1900)
    assert _of("ACCR", current_debt_all=(47.0, None)) == pytest.approx(BY_HAND["ACCR"])


def test_noa_takes_the_total_of_debt_where_the_part_due_later_is_blank():
    total = company(without=("long_term_debt", "debt_due_in_a_year"))
    total["LongTermDebt"] = [row("LongTermDebt", "2021-12-31", 525.0, "2022-02-20")]
    assert FEATURES["NOA"].values(view({"A": total}))["A"] == pytest.approx(-(525 + 20 + 800 - 100 - 40) / 1800)


def test_noa_does_not_count_the_minority_holders_twice():
    whole = company(without=("equity",))
    whole[WHOLE_GROUP] = [row(WHOLE_GROUP, "2021-12-31", 820.0, "2022-02-20")]
    assert FEATURES["NOA"].values(view({"A": whole}))["A"] == pytest.approx(BY_HAND["NOA"])


def test_pacc_at_a_loss_and_at_nil():
    assert _of("PACC", net_income=(-50.0, 80.0)) == pytest.approx(180 / 50)
    assert _of("PACC", net_income=(0.0, 80.0)) == pytest.approx(130 / 0.01)


@pytest.mark.parametrize("name, assets", [("GPA", (0.0, 1800.0)), ("CFOA", (0.0, 1800.0)), ("NOA", (2000.0, 0.0)), ("DGPA", (2000.0, 0.0)), ("DGPA", (0.0, 1800.0)),
                                          ("INVCH", (0.0, 0.0)), ("ACCR", (0.0, 0.0))])
def test_what_a_value_is_divided_by_is_above_zero_or_there_is_none(name, assets):
    assert np.isnan(_of(name, assets=assets)) and np.isfinite(_of(name, assets=tuple(max(one, 1.0) for one in assets)))


# --- days --------------------------------------------------------------------------------------------------

@EVERY
def test_figures_of_two_days_are_not_put_together(name):
    newer = company()
    newer["Assets"].append({**row("Assets", "2022-03-31", 2100.0, "2022-05-01"), "form": "10-Q"})
    got = FEATURES[name].values(view({"A": newer, "CONTROL": company()}))
    assert np.isnan(got["A"]) and np.isfinite(got["CONTROL"])


def _filed_again(when: str) -> dict:
    """A company whose every line for a newer day is filed on `when`, at other amounts and not in proportion."""
    made = company()
    for place, item in enumerate(TAG):
        if TAG[item] in made:
            made[TAG[item]].append(row(TAG[item], "2022-04-30", 5000.0 + 977 * place * place, when))
    return made


@EVERY
def test_what_is_filed_after_the_scoring_day_changes_nothing_and_on_the_day_it_does(name):
    seen, later = _of(name), FEATURES[name].values(view({"A": _filed_again("2022-06-01")}))["A"]
    on_the_day = FEATURES[name].values(view({"A": _filed_again("2022-05-31")}))["A"]
    assert seen == later and np.isfinite(seen)
    assert np.isnan(on_the_day) or on_the_day != seen


# --- the combination, and the entries ---------------------------------------------------------------------

def test_the_combination_is_the_labs_own_of_the_seven_in_the_entrys_order():
    made = combined.FEATURE
    assert isinstance(made, combination.Combination) and made.label.id == "WS02-ALL"
    assert [one.label.id for one in made.members] == ENTRIES["WS02-ALL"]["combines"] == [f"WS02-{name}" for name in FEATURES]
    assert all(one is feature for one, feature in zip(made.members, FEATURES.values()))


def test_a_name_needs_four_of_the_seven():
    many = {f"N{i:02d}": company(gross_profit=(400.0 + i, 340.0)) for i in range(25)}
    four = company(without=("gross_profit", "inventory"))                                         # NOA, PACC, ACCR, CFOA
    three = company(without=("gross_profit", "inventory", "current_assets"))                      # NOA, PACC, CFOA
    got = combined.FEATURE.values(view({**many, "FOUR": four, "THREE": three, "BANK": company()}, {"BANK": "6022"}))
    assert np.isfinite(got["FOUR"]) and np.isnan(got["THREE"]) and np.isnan(got["BANK"]) and got.notna().sum() == 26


@pytest.mark.parametrize("name", [*FEATURES, "ALL"])
def test_the_label_is_the_entrys(name):
    label, entry = (FEATURES[name] if name in FEATURES else combined.FEATURE).label, ENTRIES[f"WS02-{name}"]
    assert (label.id, label.workstream, label.expected_sign) == (entry["id"], "ws-02", entry["predicted_sign"])


def test_the_tables_the_combination_asks_for_are_all_its_members_read_and_the_labs_own():
    assert set(combined.TABLES) == {"filed_figures", "filed_for", "market_caps", "sic_codes"} <= set(feature_tables.NAMES)


def test_no_module_of_the_workstream_is_without_a_test_here():
    there = {path.stem for path in Path(gpa.__file__).parent.glob("*.py")}
    assert there == {"__init__", "parts", "combined", *(name.lower() for name in FEATURES)}


def test_the_values_are_numbers_keyed_by_name():
    for feature in [*FEATURES.values(), combined.FEATURE]:
        got = feature.values(view({"A": company(), "B": company()}))
        assert isinstance(got, pd.Series) and got.dtype == float and list(got.index) == ["A", "B"]
        assert got.notna().all() or feature is combined.FEATURE                                    # under 20 names, the combination is blank
