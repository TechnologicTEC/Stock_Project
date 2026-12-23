"""
The equal-weight combination of a workstream's entries (research/plans/combination-entry-design.md, approved 23 Dec 2026;
built 24 Dec 2026): the plain average of every entry's rank, each on a scale from -0.5 to +0.5.

    1. an entry with fewer than 20 names that month counts as blank for all;
    2. a blank adds nothing, and the sum is divided by the number of entries, blanks included;
    3. a name with a rank in fewer than half of the entries has no value;
    4. the average is rounded to 12 decimals before anything ranks it (the owner, 24 Dec 2026).

On made-up numbers; nothing is read from a file. Beside each refusal is a control that gets through.
"""
from __future__ import annotations

from datetime import date

import pandas as pd
import pytest

from research.lab import calendar, stats
from research.lab.features import combination, interface

KEYS = [f"N{i:02d}" for i in range(21)]                         # 21 names: neighbouring ranks are 0.05 apart
MONTH = calendar.Month("2020-03", date(2020, 2, 28), date(2020, 3, 2))


def _view(keys=tuple(KEYS), tables=None):
    return interface.Panel(None, [MONTH], {"2020-03": list(keys)}, universe="sp500", tables=tables).at(MONTH.as_of)


def _member(entry_id: str, values: dict, sign: int = 1) -> interface.Feature:
    label = interface.Label(entry_id, "ws-02", ("made-up numbers",), "none", sign, "none")
    return interface.Feature(label, lambda view, as_of: pd.Series(values, dtype=float))


def _in_order(keys=tuple(KEYS)) -> dict:
    return {key: float(i) for i, key in enumerate(keys)}


def _ranks(**at) -> pd.Series:
    return pd.Series(at, dtype=float)


# --- one entry's ranks ---------------------------------------------------------------------------------------------

def test_the_lowest_name_is_at_minus_a_half_the_highest_at_a_half_and_the_middle_at_zero():
    got = combination.scaled_ranks(pd.Series(_in_order()), KEYS)

    assert (got["N00"], got["N10"], got["N20"]) == (-0.5, 0.0, 0.5)
    assert got["N01"] == pytest.approx(-0.45)


def test_a_rank_is_of_the_order_and_not_of_the_size():
    far = {**_in_order(), "N20": 1e9}

    assert combination.scaled_ranks(pd.Series(far), KEYS)["N20"] == 0.5
    pd.testing.assert_series_equal(combination.scaled_ranks(pd.Series(far), KEYS), combination.scaled_ranks(pd.Series(_in_order()), KEYS))


def test_equal_values_share_a_rank():
    got = combination.scaled_ranks(pd.Series({**_in_order(), "N05": 6.0}), KEYS)          # N05 and N06 are both 6

    assert got["N05"] == got["N06"] == pytest.approx(-0.5 + 5.5 / 20)


def test_ranks_are_taken_over_the_names_that_have_a_value_and_the_others_are_blank():
    values = pd.Series({**_in_order(), "N00": float("nan")})
    got = combination.scaled_ranks(values, KEYS)

    assert pd.isna(got["N00"]) and list(got.index) == KEYS
    assert (got["N01"], got["N20"]) == (-0.5, 0.5)


def test_an_entry_with_19_names_is_blank_for_all_and_one_with_20_is_not():
    nineteen, twenty = (pd.Series(_in_order(KEYS[:n])) for n in (19, 20))

    assert combination.scaled_ranks(nineteen, KEYS).isna().all()
    assert combination.scaled_ranks(twenty, KEYS).notna().sum() == 20


@pytest.mark.parametrize("wrong, said", [(float("inf"), "infinite"), ("1.5", "not a number")])
def test_a_members_value_the_harness_would_refuse_is_refused_here_too(wrong, said):
    """The harness checks the values of the entry it runs, and never sees a member's."""
    bad = pd.Series({**_in_order(), "N03": wrong}, dtype=object)

    with pytest.raises(ValueError, match=f"WS02-ONE.*N03.*{said}"):
        combination.scaled_ranks(bad, KEYS, who="WS02-ONE")
    assert combination.scaled_ranks(pd.Series({**_in_order(), "N03": None}, dtype=object), KEYS, who="WS02-ONE").notna().sum() == 20


def test_a_member_that_gives_a_name_twice_is_refused():
    twice = pd.concat([pd.Series(_in_order()), pd.Series({"N03": 7.0})])

    with pytest.raises(ValueError, match="WS02-ONE.*N03.*twice"):
        combination.scaled_ranks(twice, KEYS, who="WS02-ONE")


# --- the average ---------------------------------------------------------------------------------------------------

def test_the_sum_is_divided_by_the_number_of_entries_with_the_blanks_in_it():
    got = combination.average([_ranks(A=0.5, B=0.5), _ranks(A=0.3, B=None), _ranks(A=0.1, B=0.1), _ranks(A=0.1, B=None)])

    assert got["A"] == 0.25                                      # 1.0 over 4
    assert got["B"] == 0.15                                      # 0.6 over 4, not over 2


def test_a_name_in_half_of_the_entries_has_a_value_and_one_in_fewer_has_none():
    four = [_ranks(HALF=0.2, LESS=0.2), _ranks(HALF=0.2, LESS=None), _ranks(HALF=None, LESS=None), _ranks(HALF=None, LESS=None)]
    three = [_ranks(HALF=0.3, LESS=0.3), _ranks(HALF=0.3, LESS=None), _ranks(HALF=None, LESS=None)]       # 2 of 3, and 1 of 3

    for got in (combination.average(four), combination.average(three)):
        assert pd.notna(got["HALF"]) and pd.isna(got["LESS"])


def test_equal_totals_reached_by_different_members_share_a_rank():
    """The owner, 24 Dec 2026: "the average is rounded to 12 decimals before it is ranked". 0.1, 0.2 and 0.3 add up to
    another last digit in another order, so two names with the same total would be ranked apart."""
    ranks = [_ranks(A=0.1, B=0.3, C=0.0), _ranks(A=0.2, B=0.2, C=0.0), _ranks(A=0.3, B=0.1, C=0.0)]
    unrounded = sum(ranks) / 3
    assert unrounded["A"] != unrounded["B"]                      # the control: without the rule they do not tie

    got = combination.average(ranks)

    assert got["A"] == got["B"] == 0.2
    assert list(got.rank()) == [2.5, 2.5, 1.0]


def test_totals_that_differ_at_the_smallest_step_ranks_can_make_stay_apart():
    """1,000 names and 100 entries: a step of 0.5 / 999 / 100. Rounding joins equal totals and no others."""
    got = combination.average([_ranks(A=0.1, B=0.1 + 0.5 / 999)] + [_ranks(A=0.0, B=0.0)] * 99)

    assert got["B"] > got["A"]


# --- the feature ---------------------------------------------------------------------------------------------------

def test_the_feature_ranks_each_members_own_values_on_the_view_it_is_handed():
    up, down = _in_order(), {key: -value for key, value in _in_order().items()}
    feature = combination.of("WS02-ALL", "ws-02", [_member("WS02-ONE", up), _member("WS02-TWO", up), _member("WS02-THREE", down)])

    got = feature.values(_view())

    assert (got["N20"], got["N00"]) == (round(0.5 / 3, 12), round(-0.5 / 3, 12))
    assert list(got.index) == KEYS


def test_the_label_names_the_members_as_what_it_reads_and_predicts_plus_one():
    feature = combination.of("WS02-ALL", "ws-02", [_member("WS02-ONE", {}), _member("WS02-TWO", {})])

    assert (feature.label.id, feature.label.workstream, feature.label.expected_sign) == ("WS02-ALL", "ws-02", 1)
    assert feature.label.inputs == ("WS02-ONE", "WS02-TWO") == tuple(one.label.id for one in feature.members)
    assert isinstance(feature, interface.Feature)


def test_a_member_that_asks_past_the_day_stops_the_combination():
    def ahead(view, as_of):
        return pd.Series({key: 1.0 for key in view.at(date(2020, 3, 31)).keys()})

    bad = interface.Feature(interface.Label("WS02-TWO", "ws-02", ("x",), "none", 1, "none"), ahead)
    with pytest.raises(interface.Lookahead):
        combination.of("WS02-ALL", "ws-02", [_member("WS02-ONE", _in_order()), bad]).values(_view())


@pytest.mark.parametrize("entry_id, members, said", [
    ("WS02-MIX", ("WS02-ONE", "WS02-TWO"), "WS02-ALL"),
    ("WS02-ALL", (), "no member"),
    ("WS02-ALL", ("WS02-ONE", "WS02-ONE"), "twice"),
    ("WS02-ALL", ("WS02-ONE", "WS02-ALL"), "itself"),
    ("WS02-ALL", ("WS02-ONE", "WS03-TWO"), "WS03-TWO")])
def test_a_combination_that_is_not_one_of_its_own_workstreams_entries_is_refused(entry_id, members, said):
    with pytest.raises(ValueError, match=said):
        combination.of(entry_id, "ws-02", [_member(one, {}) for one in members])
    assert combination.of("WS02-ALL", "ws-02", [_member("WS02-ONE", {}), _member("WS02-TWO", {})])


def test_a_member_whose_higher_value_is_not_the_better_one_is_refused():
    with pytest.raises(ValueError, match="WS02-TWO.*predicted sign"):
        combination.of("WS02-ALL", "ws-02", [_member("WS02-ONE", {}), _member("WS02-TWO", {}, sign=-1)])


def test_the_minimum_of_names_is_the_harnesss_own():
    assert combination.MIN_NAMES == stats.MIN_NAMES


def test_the_definition_says_each_rule_with_the_numbers_the_code_uses():
    said = " ".join(combination.DEFINITION.split())

    for words in ("-0.5 (lowest) to +0.5 (highest)", "equal values share a rank", f"fewer than {combination.MIN_NAMES} names",
                  "divided by the number of entries", "blanks included", "fewer than half of the entries has no value",
                  f"rounded to {combination.DECIMALS} decimals"):
        assert words in said, words
