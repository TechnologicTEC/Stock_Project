"""The second half of the returns (28 Dec 2026): every key day held to part B's last save, and the control table made again."""
from datetime import date

import pandas as pd
import pytest

from research.workstreams.phase_2 import returns_d_bound as bound
from research.workstreams.phase_2 import returns_d_controls as controls_again
from research.workstreams.phase_2 import returns_d_same as same_days


def days(**changes):
    rows = [{"key": "A", "day": "d1", "returns": 1.01, "momentum": 1.0, "count": 1.0}, {"key": "A", "day": "d2", "returns": None, "momentum": 0.5, "count": 2.0}]
    return pd.DataFrame([{**rows[0], **changes}, rows[1]])


def test_the_same_days_hold_and_a_figure_missing_on_both_sides_is_the_same():
    got = same_days.same(days(), days())
    assert same_days.holds(got) and got["differ"] == {"returns": 0, "momentum": 0, "count": 0}


@pytest.mark.parametrize("figure", ["returns", "momentum", "count"])
def test_the_smallest_difference_is_a_difference(figure):
    old = days()
    got = same_days.same(old, days(**{figure: old.loc[0, figure] * (1 + 1e-15)}))
    assert not same_days.holds(got) and got["differ"][figure] == 1 and got["first"][0]["key"] == "A"


def test_a_figure_gone_and_a_day_gone_are_differences():
    assert not same_days.holds(same_days.same(days(), days(returns=None)))
    got = same_days.same(days(), days().iloc[:1])
    assert got["on_one_side_alone"] == 1 and not same_days.holds(got)


# --- the bound with the confirmed events only (ruling L4) ---------------------------------------------------------------

def test_the_places_really_moved_are_counted_one_name_at_a_time():
    before = {"A": 1.0, "B": 2.0, "C": 3.0, "D": 4.0, "E": None}
    assert bound.one_by_one(before, {**before, "A": 3.5}) == [("A", 2)]
    assert bound.one_by_one(before, {**before, "A": 3.5, "B": 3.7}) == [("A", 2), ("B", 2)]          # A has moved by then: B passes C and A
    assert bound.one_by_one(before, before) == [] and bound.one_by_one(before, {**before, "A": 1.0 + 1e-12}) == []


def test_a_change_that_passes_nobody_is_no_place_and_one_with_no_return_on_a_side_is_end_to_end():
    before = {"A": 1.0, "B": 2.0, "C": 3.0}
    assert bound.one_by_one(before, {**before, "A": 1.5}) == [("A", 0)]
    assert bound.one_by_one(before, {**before, "A": None}) == [("A", None)] and bound.one_by_one({**before, "A": None}, before) == [("A", None)]


def test_the_change_in_the_ic_is_never_over_the_bound_for_any_ranking_of_five_names():
    from itertools import permutations

    from research.workstreams.phase_2.market_caps_ic_bound import largest_change

    before, after = {"A": 1.0, "B": 2.0, "C": 3.0, "D": 4.0, "E": 5.0}, {"A": 3.5, "B": 0.5, "C": 3.0, "D": 4.0, "E": 5.0}
    most = sum(largest_change(5, m) for _, m in bound.one_by_one(before, after))

    def ic(ranks, returns):
        order = sorted(returns, key=returns.get)
        return 1 - 6 * sum((ranks[key] - order.index(key)) ** 2 for key in returns) / (5 * 24)

    worst = max(abs(ic(dict(zip("ABCDE", some)), after) - ic(dict(zip("ABCDE", some)), before)) for some in permutations(range(5)))
    assert 0 < worst <= most + 1e-12


def test_a_day_reaches_a_feature_only_where_the_closes_it_reads_changed():
    changes = [{"key": "YUM", "day": "2016-11-01", "momentum_before": 0.7, "momentum_after": 1.0}, {"key": "VC", "day": "2016-01-25", "momentum_before": 0.6, "momentum_after": 0.6}]
    d = date.fromisoformat
    assert bound.reaches(changes, ("UAA", (d("2016-04-08"), d("2016-12-06")))) == [("UAA", (d("2016-04-08"), d("2016-12-06"))), ("YUM", (d("2016-11-01"), d("2016-11-01")))]


# --- the control table made again: every changed row has a named cause (ruling L3) ------------------------------------

def scores(**changes):
    return {"status": "scored", "sector_bucket": "Energy", "valuation": 50.0, "growth": 25.0, "profitability": 75.0, "momentum": 10.0, "valuation_engine": 50.0, **changes}


OLD = scores()


def test_what_moved_is_every_column_but_rounding_and_a_blank_on_both_sides():
    assert controls_again.moved(OLD, scores(momentum=10.0 + 1e-12)) == []
    assert controls_again.moved(OLD, scores(momentum=11.0, status="no_score")) == ["status", "momentum"]
    assert controls_again.moved(scores(growth=None), scores(growth=float("nan"))) == [] and controls_again.moved(OLD, scores(growth=None)) == ["growth"]


def put(states, new, key="YUM", cap_changed=False):
    return controls_again.cause(key=key, old=OLD, new=new, states=states, ruled_keys={"YUM"}, cap_changed=cap_changed)


NEW = scores(momentum=12.0)


def test_a_row_is_put_down_to_the_step_that_changed_it():
    assert put([OLD, OLD, NEW], NEW) == controls_again.RULED_DAY
    assert put([OLD, NEW, NEW], NEW, key="UAA") == controls_again.UAAS


def test_a_row_the_steps_do_not_give_back_has_no_cause():
    other = scores(growth=99.0)
    assert put([OLD, OLD, OLD], NEW) is None                                 # nothing the lab changed makes the new row
    assert put([other, other, NEW], NEW) is None                             # the old row is not what the old tables give
    assert put([OLD, OLD, NEW], NEW, key="XYZ") is None                      # no day of this key was ruled
    assert put([OLD, NEW, NEW], NEW, key="YUM") is None                      # UAA's closes are UAA's


def test_a_market_cap_changed_since_12_dec_explains_the_valuation_alone():
    cheaper = scores(valuation=60.0)
    assert put([cheaper] * 3, cheaper, key="XYZ", cap_changed=True) == controls_again.MARKET_CAP
    assert put([cheaper] * 3, cheaper, key="XYZ", cap_changed=False) is None
    both = scores(valuation=60.0, momentum=11.0)
    assert put([both] * 3, both, key="XYZ", cap_changed=True) is None
