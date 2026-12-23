"""
The lab's statistics (plan task 2.15): every metric of PROGRAM.md Section 6.2,
each against an example worked by hand in the test.

The numbers that decide anything use the platform's own standard: a per-date
rank IC, the effective number of independent dates, and Student's t at those
dates less one. Never 1.96.

THE BAR IS THE EXACT STUDENT'S T (the owner, 8 Dec 2026: "The lab's own tests use
the exact Student's t at every degree of freedom. P1-G1 keeps the engine's
function, since it copies production."). The engine's function
(engine.screener_validation.t_critical) says of itself that it holds "from df
5 up"; below that it is short, and with no degrees of freedom it returns the
normal's 1.96.
"""
from __future__ import annotations

import math
from datetime import date
from pathlib import Path

import pandas as pd
import pytest
from scipy import stats as scipy_stats

from engine import screener_validation as validation
from research.lab import stats


def _frame(rows) -> pd.DataFrame:
    return pd.DataFrame(rows, columns=["date", "key", "value", "ret"])


D1, D2, D3, D4 = date(2022, 1, 3), date(2022, 2, 1), date(2022, 3, 1), date(2022, 4, 1)


# --- 1. the rank IC, its t, the independent dates, the bar, the share of positive dates -------------

def test_a_rank_ic_is_the_spearman_correlation_of_values_and_returns():
    # ranks 1,2,3,4 against 1,3,2,4: d = 0,1,1,0; 1 - 6 x 2 / (4 x 15) = 0.8
    assert stats.rank_ic([1, 2, 3, 4], [10, 30, 20, 40], min_names=4) == pytest.approx(0.8)
    assert stats.rank_ic([1, 2, 3, 4], [40, 30, 20, 10], min_names=4) == pytest.approx(-1.0)


def test_a_name_with_no_value_or_no_return_is_left_out_of_the_ic_and_too_few_names_is_no_ic():
    assert stats.rank_ic([1, 2, 3, 4, None], [10, 30, 20, 40, 50], min_names=4) == pytest.approx(0.8)
    assert stats.rank_ic([1, 2, 3, 4, 5], [10, 30, 20, 40, float("nan")], min_names=4) == pytest.approx(0.8)
    assert stats.rank_ic([1, 2, 3, 4], [10, 30, 20, 40]) is None                 # under 20 names: the platform's minimum
    assert stats.rank_ic([1, 1, 1, 1], [10, 30, 20, 40], min_names=4) is None    # no spread in the values: no correlation


def test_the_lab_ic_is_the_engines_own_number():
    values, returns = list(range(25)), [((7 * i) % 25) + 0.5 * i for i in range(25)]
    points = [{"date": D1, "ticker": str(i), "score": float(v), "forward_return_pct": float(r)} for i, (v, r) in enumerate(zip(values, returns))]

    assert stats.rank_ic(values, returns) == pytest.approx(validation.per_date_ics(points)[0], abs=1e-12)


def test_an_ic_for_each_date_from_a_table():
    rows = [(D1, k, v, r) for k, v, r in zip("abcd", [1, 2, 3, 4], [10, 30, 20, 40])] + \
           [(D2, k, v, r) for k, v, r in zip("abcd", [1, 2, 3, 4], [40, 30, 20, 10])] + [(D3, "a", 1, 1)]

    got = stats.ic_by_date(_frame(rows), min_names=4)

    assert got == {D1: pytest.approx(0.8), D2: pytest.approx(-1.0)}              # the date with one name has no IC


def test_the_summary_of_four_monthly_ics_worked_by_hand():
    ics = {D1: 0.1, D2: 0.3, D3: -0.1, D4: 0.1}
    # mean 0.1; squared deviations 0, 0.04, 0.04, 0: sample variance 0.08 / 3; sd 0.163299
    got = stats.summarise(ics, step=21, horizon=21)

    assert (got["n_dates"], got["n_dates_eff"]) == (4, 4.0)
    assert got["mean"] == pytest.approx(0.1) and got["sd"] == pytest.approx(0.1632993)
    assert got["t"] == pytest.approx(0.1 / (0.1632993 / 2.0))                   # 1.2247
    assert got["t_bar"] == pytest.approx(3.1824, abs=5e-5)                      # Student's t, two-sided 5%, 3 degrees of freedom
    assert got["share_positive"] == 0.75
    assert got["ic_ir"] == pytest.approx(0.1 / 0.1632993)
    assert got["ic_ir_annual"] == pytest.approx(0.1 / 0.1632993 * math.sqrt(12))  # 252 trading days / 21 a step
    assert got["significant"] is False


def test_overlapping_holds_count_as_fewer_independent_dates():
    ics = {D1: 0.1, D2: 0.3, D3: -0.1, D4: 0.1}

    got = stats.summarise(ics, step=21, horizon=63)

    assert got["n_dates_eff"] == pytest.approx(4 / 3)
    assert got["t"] == pytest.approx(0.1 / (0.1632993 / math.sqrt(4 / 3)))      # 0.7071: a third of the dates, in effect
    assert got["t_bar"] == pytest.approx(float(scipy_stats.t.ppf(0.975, 4 / 3 - 1)), rel=1e-12)   # a third of a degree of freedom
    assert got["newey_west_lag"] == 2                                            # a 63-day hold sampled every 21 overlaps the next two


def test_the_bar_is_students_t_never_1_96():
    twenty = {date(2020 + i // 12, i % 12 + 1, 1): (0.05 if i % 2 else 0.01) for i in range(20)}

    got = stats.summarise(twenty, step=21, horizon=21)

    assert got["t_bar"] == pytest.approx(2.09, abs=0.005) and got["t_bar"] > 1.96


def test_the_bar_is_the_exact_students_t_at_every_degree_of_freedom():
    # The owner, 8 Dec 2026. The textbook figures: 12.706 at 1 degree of freedom, 3.182 at 3, 2.042 at 30.
    assert stats.students_t_bar(1) == pytest.approx(12.7062, abs=5e-5)
    assert stats.students_t_bar(3) == pytest.approx(3.1824, abs=5e-5)
    assert stats.students_t_bar(30) == pytest.approx(2.0423, abs=5e-5)
    for df in (0.67, 1, 3, 3.17, 9, 30, 400):                                   # whole or not
        assert stats.students_t_bar(df) == pytest.approx(float(scipy_stats.t.ppf(0.975, df)), rel=1e-12)
    assert stats.students_t_bar(9, alpha=0.05 / 4) == pytest.approx(float(scipy_stats.t.ppf(1 - 0.05 / 8, 9)), rel=1e-12)
    # where the engine's function is short (measured 8 Dec 2026: 11.30 for 12.71 at 1 degree of freedom, and 28.54 for
    # 43.98 at two thirds of one, which is 20 months at 252 trading days: 20 x 21 / 252 - 1)
    assert validation.t_critical(0.05, 1) == pytest.approx(11.30, abs=0.005)
    assert validation.t_critical(0.05, 2 / 3) == pytest.approx(28.54, abs=0.005) and stats.students_t_bar(2 / 3) == pytest.approx(43.98, abs=0.005)


def test_no_degrees_of_freedom_is_no_bar():
    assert stats.students_t_bar(0) is None and stats.students_t_bar(-0.5) is None and stats.students_t_bar(None) is None


def test_a_summary_names_the_engines_bar_beside_the_exact_one():
    got = stats.summarise({D1: 0.1, D2: 0.3, D3: -0.1, D4: 0.1}, step=21, horizon=21)

    assert got["bar"] == "exact" and got["t_bar"] == got["t_bar_exact"] == pytest.approx(3.1824, abs=5e-5)
    assert got["t_bar_engine"] == pytest.approx(validation.t_critical(0.05, 3.0))


def test_the_engines_bar_can_be_named_for_what_copies_production():
    ics = {D1: 0.1, D2: 0.3, D3: -0.1, D4: 0.1}

    got = stats.summarise(ics, step=30, horizon=91, bar="engine")               # the stored validation's grid, as P1-G1 uses it

    assert got["bar"] == "engine" and got["t_bar"] == got["t_bar_engine"] == pytest.approx(validation.t_critical(0.05, 4 * 30 / 91 - 1))
    assert got["t_bar_exact"] == pytest.approx(float(scipy_stats.t.ppf(0.975, 4 * 30 / 91 - 1)), rel=1e-12)
    with pytest.raises(ValueError, match="exact or engine"):
        stats.summarise(ics, step=21, horizon=21, bar="normal")


def test_a_summary_with_no_degrees_of_freedom_has_no_bar_and_clears_nothing():
    # three monthly dates at 63 trading days count as ONE independent date: no degrees of freedom
    got = stats.summarise({D1: 0.1, D2: 0.3, D3: 0.2}, step=21, horizon=63)

    assert got["n_dates_eff"] == 1.0 and got["t"] is not None and got["t_newey_west"] is not None
    assert got["t_bar"] is None and got["significant"] is False and got["significant_newey_west"] is False
    assert got["t_bar_engine"] == pytest.approx(1.96, abs=0.005)                 # the engine's function returns the normal's there


def test_p1_g1_keeps_the_engines_bar():
    # P1-G1 copies production, so the one summary gate_checks.py makes for it names the engine's function.
    text = (Path(__file__).resolve().parents[2] / "research" / "workstreams" / "phase-1" / "gate_checks.py").read_text(encoding="utf-8")
    g1 = text[text.index("def g1("):text.index("def g2(")]

    assert g1.count("stats.summarise(") == 1 and 'stats.summarise(ics, step=STEP_DAYS, horizon=HORIZON_DAYS, bar="engine")' in g1


def test_one_date_or_none_has_no_t():
    assert stats.summarise({D1: 0.1}, step=21, horizon=21)["t"] is None
    assert stats.summarise({}, step=21, horizon=21)["mean"] is None


def test_the_newey_west_t_worked_by_hand():
    # 1, 2, 3, 4: mean 2.5. With no lag it is the ordinary t: sd 1.290994, t = 2.5 / (1.290994 / 2) = 3.8730.
    assert stats.newey_west_t([1, 2, 3, 4], lag=0) == pytest.approx(3.872983)
    # Lag 1: g0 = 5 / 4 = 1.25; g1 = (0.75 - 0.25 + 0.75) / 4 = 0.3125; weight 1 - 1/2. Long-run variance
    # 1.25 + 2 x 0.5 x 0.3125 = 1.5625, times 4 / 3 (the same small-sample correction the ordinary t has)
    # = 2.083333. Variance of the mean 2.083333 / 4; se 0.721688; t = 2.5 / 0.721688 = 3.4641.
    assert stats.newey_west_t([1, 2, 3, 4], lag=1) == pytest.approx(3.464102)
    assert stats.newey_west_t([1.0], lag=0) is None and stats.newey_west_t([2, 2, 2], lag=1) is None


def test_the_lag_is_at_least_the_overlap():
    assert [stats.newey_west_lag(21, h) for h in (21, 63, 126, 252)] == [0, 2, 5, 11]
    assert stats.newey_west_lag(30, 91) == 3                                     # the stored validation's grid: 91 days every 30


def test_the_lag_is_never_under_the_later_dates_whose_hold_overlaps():
    # The owner, 7 Dec 2026: "The Newey-West lag is at least the overlap of the hold in months (at least 2 at 63
    # days on monthly dates)." The overlap is counted here one date at a time: a hold entered on day 0 runs
    # to day `hold`; the date k steps later is entered on day k x step, inside that hold while k x step < hold.
    for step in (5, 21, 30, 63):
        for hold in range(1, 301):
            later_dates_that_overlap = sum(1 for k in range(1, hold + 1) if k * step < hold)
            assert stats.newey_west_lag(step, hold) >= later_dates_that_overlap, (step, hold)
    assert stats.newey_west_lag(21, 63) >= 2


# --- the remedy for a hold longer than the step: only dates whose holds do not overlap ---------------
#
# The owner, 8 Dec 2026: "At 63 and 126 trading days: only dates whose holds do not overlap. The offset is fixed
# now, before any result: holds that start in the window's first month. The other offsets are shown beside
# it, with no verdict from them. The bar is the exact Student's t at those dates less one. At 252 trading
# days: figures only. The mean IC at each offset, no t, no verdict."

def _months_of(year: int, values: list, first: int = 1) -> dict:
    """{the first day of each month from `first` on: a value}; None leaves the month out."""
    return {date(year + (first - 1 + i) // 12, (first - 1 + i) % 12 + 1, 1): v for i, v in enumerate(values) if v is not None}


def test_at_63_days_the_figure_is_made_on_every_third_month_from_the_windows_first():
    ics = _months_of(2022, [0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09])

    got = stats.non_overlapping(ics, first_month="2022-01", step=21, horizon=63)

    assert (got["every"], got["first_month"], got["fixed_offset"], got["t_given"]) == (3, "2022-01", 0, True)
    assert [one["offset"] for one in got["by_offset"]] == [0, 1, 2]
    assert [one["first_month"] for one in got["by_offset"]] == ["2022-01", "2022-02", "2022-03"]
    assert [one["n_dates"] for one in got["by_offset"]] == [3, 3, 3]
    assert [one["mean"] for one in got["by_offset"]] == pytest.approx([0.04, 0.05, 0.06])       # Jan Apr Jul; Feb May Aug; Mar Jun Sep
    assert got["by_offset"][0]["dates"] == [date(2022, 1, 1), date(2022, 4, 1), date(2022, 7, 1)]


def test_the_fixed_offsets_t_is_the_ordinary_one_against_the_exact_bar_at_its_dates_less_one():
    # Jan, Apr, Jul, Oct: 0.1, 0.3, -0.1, 0.1. Mean 0.1, sd 0.163299, t = 0.1 / (0.163299 / 2) = 1.2247; the bar at 3
    # degrees of freedom is 3.1824: it does not clear.
    quiet = _months_of(2022, [0.1, 9, 9, 0.3, 9, 9, -0.1, 9, 9, 0.1])
    fixed = stats.non_overlapping(quiet, first_month="2022-01", step=21, horizon=63)["by_offset"][0]
    assert (fixed["n_dates"], fixed["mean"]) == (4, pytest.approx(0.1)) and fixed["sd"] == pytest.approx(0.1632993)
    assert fixed["t"] == pytest.approx(1.2247449) and fixed["t_bar"] == pytest.approx(3.1824, abs=5e-5) and fixed["significant"] is False

    # 0.10, 0.11, 0.09, 0.10: mean 0.1, sd 0.008165, t = 0.1 / (0.008165 / 2) = 24.49: it clears.
    steady = _months_of(2022, [0.10, 9, 9, 0.11, 9, 9, 0.09, 9, 9, 0.10])
    fixed = stats.non_overlapping(steady, first_month="2022-01", step=21, horizon=63)["by_offset"][0]
    assert fixed["t"] == pytest.approx(24.494897) and fixed["significant"] is True


def test_the_other_offsets_are_shown_with_a_t_and_get_no_bar_and_no_verdict():
    ics = _months_of(2022, [0.10, 0.2, -0.3, 0.11, 0.1, 0.3, 0.09, 0.3, -0.3, 0.10])

    got = stats.non_overlapping(ics, first_month="2022-01", step=21, horizon=63)

    for other in got["by_offset"][1:]:
        assert other["mean"] is not None and other["t"] is not None
        assert other["t_bar"] is None and other["significant"] is None
    assert got["by_offset"][1]["t"] == pytest.approx(0.2 / (0.1 / math.sqrt(3)))               # Feb May Aug: 0.2, 0.1, 0.3


def test_a_month_with_no_ic_is_not_replaced_by_its_neighbour():
    ics = _months_of(2022, [0.01, 0.02, 0.03, None, 0.05, 0.06, 0.07, 0.08, 0.09])              # April has no IC

    got = stats.non_overlapping(ics, first_month="2022-01", step=21, horizon=63)

    assert got["by_offset"][0]["dates"] == [date(2022, 1, 1), date(2022, 7, 1)]                 # not May in April's place
    assert got["by_offset"][1]["dates"] == [date(2022, 2, 1), date(2022, 5, 1), date(2022, 8, 1)]


def test_the_windows_first_month_is_given_not_read_from_the_ics():
    ics = _months_of(2022, [0.02, 0.03, 0.04, 0.05, 0.06, 0.07], first=2)                       # the window opens in January; its IC is missing

    got = stats.non_overlapping(ics, first_month="2022-01", step=21, horizon=63)

    assert got["by_offset"][0]["dates"] == [date(2022, 4, 1), date(2022, 7, 1)]
    assert got["by_offset"][1]["dates"] == [date(2022, 2, 1), date(2022, 5, 1)]
    with pytest.raises(ValueError, match="before the window's first month"):
        stats.non_overlapping(ics, first_month="2022-03", step=21, horizon=63)


def test_at_126_days_it_is_every_sixth_month_and_the_year_turns_over():
    ics = _months_of(2021, [0.01 * i for i in range(1, 15)], first=11)                          # November 2021 to December 2022

    got = stats.non_overlapping(ics, first_month="2021-11", step=21, horizon=126)

    assert got["every"] == 6 and got["t_given"] is True and len(got["by_offset"]) == 6
    assert got["by_offset"][0]["dates"] == [date(2021, 11, 1), date(2022, 5, 1), date(2022, 11, 1)]
    assert got["by_offset"][0]["t_bar"] == pytest.approx(float(scipy_stats.t.ppf(0.975, 2)), rel=1e-12)
    assert got["by_offset"][5]["dates"] == [date(2022, 4, 1), date(2022, 10, 1)]


def test_at_252_days_there_are_figures_only_the_mean_ic_at_each_offset_and_no_t():
    ics = _months_of(2022, [0.01 * i for i in range(1, 31)])                                    # 30 months

    got = stats.non_overlapping(ics, first_month="2022-01", step=21, horizon=252)

    assert got["every"] == 12 and got["t_given"] is False and len(got["by_offset"]) == 12
    assert got["by_offset"][0]["n_dates"] == 3 and got["by_offset"][0]["mean"] == pytest.approx((0.01 + 0.13 + 0.25) / 3)
    for one in got["by_offset"]:
        assert one["mean"] is not None and one["t"] is None and one["t_bar"] is None and one["significant"] is None


def test_a_t_is_given_only_at_the_two_holds_the_calibration_tests():
    ics = _months_of(2022, [0.01 * i for i in range(1, 31)])

    assert stats.T_GIVEN_AT == ((21, 63), (21, 126))
    for step, horizon in ((21, 42), (21, 84), (21, 189), (30, 91), (5, 63)):                    # any other overlapping hold: figures only
        got = stats.non_overlapping(ics, first_month="2022-01", step=step, horizon=horizon)
        assert got["t_given"] is False and all(one["t"] is None and one["significant"] is None for one in got["by_offset"])


def test_holds_that_do_not_overlap_need_no_remedy():
    ics = _months_of(2022, [0.01, 0.02, 0.03])

    assert stats.non_overlapping(ics, first_month="2022-01", step=21, horizon=21) is None
    assert stats.non_overlapping(ics, first_month="2022-01", step=21, horizon=10) is None


def test_an_offset_with_one_date_or_none_has_a_mean_or_nothing_and_no_t():
    ics = _months_of(2022, [0.01, 0.02, None, 0.04])

    got = stats.non_overlapping(ics, first_month="2022-01", step=21, horizon=63)

    assert (got["by_offset"][1]["n_dates"], got["by_offset"][1]["mean"], got["by_offset"][1]["t"]) == (1, 0.02, None)
    assert (got["by_offset"][2]["n_dates"], got["by_offset"][2]["mean"], got["by_offset"][2]["t"]) == (0, None, None)
    two = got["by_offset"][0]                                                                   # January and April: 1 degree of freedom
    assert two["n_dates"] == 2 and two["t_bar"] == pytest.approx(12.7062, abs=5e-5)


def test_each_offset_names_the_first_month_that_has_a_value_and_the_offsets_do_not_move():
    """The owner, 23 Dec 2026, his ruling 18 on WS-06's places: "The table names the first month that has a value." WS06-REV1M's
    table named January 2016, and the feature has no value there: its first such date is April 2016."""
    ics = {date(2022, month, 1): 0.01 * month for month in (3, 4, 5, 6, 7)}                     # January and February have none

    got = stats.non_overlapping(ics, first_month="2022-01", step=21, horizon=63)

    assert [one["first_month_with_a_value"] for one in got["by_offset"]] == ["2022-04", "2022-05", "2022-03"]
    assert [one["first_month"] for one in got["by_offset"]] == ["2022-01", "2022-02", "2022-03"]
    assert [one["n_dates"] for one in got["by_offset"]] == [2, 1, 2] and got["fixed_offset"] == 0


def test_an_offset_with_no_value_in_any_month_names_none():
    got = stats.non_overlapping({date(2022, 1, 3): 0.01}, first_month="2022-01", step=21, horizon=63)

    assert [one["first_month_with_a_value"] for one in got["by_offset"]] == ["2022-01", None, None]


# --- 3 and 4. quintiles, monotonicity, top minus bottom, the long-only top quintile -----------------

def _ten(day, returns=None) -> list:
    returns = returns or list(range(1, 11))
    return [(day, f"n{i:02d}", float(i), float(r)) for i, r in zip(range(1, 11), returns)]


def test_quintile_excess_returns_worked_by_hand():
    # Ten names valued 1 to 10 whose return is their value. Pairs: 1.5, 3.5, 5.5, 7.5, 9.5; everyone 5.5.
    got = stats.quintiles(_frame(_ten(D1) + _ten(D2)), min_names=10)

    assert got["excess_by_group"] == pytest.approx([-4.0, -2.0, 0.0, 2.0, 4.0])
    assert got["top_minus_bottom"] == pytest.approx(8.0) and got["n_dates"] == 2
    assert (got["rises_group_by_group"], got["falls_group_by_group"]) == (True, False)


def test_quintiles_that_do_not_rise_in_order_say_so():
    got = stats.quintiles(_frame(_ten(D1, [1, 2, 9, 10, 5, 6, 7, 8, 3, 4])), min_names=10)

    assert got["excess_by_group"] == pytest.approx([-4.0, 4.0, 0.0, 2.0, -2.0])
    assert (got["rises_group_by_group"], got["falls_group_by_group"]) == (False, False)


def test_the_long_only_top_quintile_against_the_universe_and_against_spy():
    spy = {D1: 5.0, D2: 6.0}

    got = stats.top_quintile(_frame(_ten(D1) + _ten(D2)), spy=spy, min_names=10)

    assert got["over_universe"] == pytest.approx(4.0)                             # 9.5 less 5.5
    assert got["over_spy"] == pytest.approx((4.5 + 3.5) / 2) and got["dates_with_spy"] == 2


def test_a_date_spy_has_no_return_for_is_counted_not_guessed():
    got = stats.top_quintile(_frame(_ten(D1) + _ten(D2)), spy={D1: 5.0}, min_names=10)

    assert got["over_spy"] == pytest.approx(4.5) and got["dates_with_spy"] == 1 and got["n_dates"] == 2


# --- equal values at the edge of a fifth (the owner, 23 Dec 2026, his ruling 2 on WS-06's places) ------------
# "Ties: change no figure. The report says in how many months equal values cross the edge of a fifth." The fifths put equal
# values in order by ticker, so where equal values lie on both sides of an edge the ticker decides who is in which fifth.

def _valued(day, values, returns=None) -> list:
    return [(day, f"n{i:02d}", value, ret) for i, (value, ret) in enumerate(zip(values, returns or [1.0] * len(values)), start=1)]


def test_the_months_in_which_equal_values_cross_an_edge_are_counted_worked_by_hand():
    # Ten names, five pairs. D1: no two alike. D2: n02 and n03 alike, across the first edge. D3: n08 and n09 alike, across
    # the top fifth's. D4: n01 and n02 alike, inside the first pair: no edge is crossed.
    frame = _frame(_valued(D1, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]) + _valued(D2, [1, 2, 2, 4, 5, 6, 7, 8, 9, 10])
                   + _valued(D3, [1, 2, 3, 4, 5, 6, 7, 8, 8, 10]) + _valued(D4, [1, 1, 3, 4, 5, 6, 7, 8, 9, 10]))

    assert stats.ties_at_the_edges(frame, min_names=10) == {"n_dates": 4, "any_edge": 2, "top_edge": 1}


def test_a_yes_or_no_feature_crosses_an_edge_every_month_and_two_edges_crossed_are_one_month():
    frame = _frame(_valued(D1, [0, 0, 0, 0, 0, 1, 1, 1, 1, 1]) + _valued(D2, [0, 0, 0, 0, 0, 0, 0, 0, 1, 1]))

    assert stats.ties_at_the_edges(frame, min_names=10) == {"n_dates": 2, "any_edge": 2, "top_edge": 1}      # D2's top pair is whole


def test_ties_are_counted_on_the_names_the_fifths_are_made_of():
    # The name that ties across the top edge has no return: the quintiles leave it out, the turnover does not.
    frame = _frame(_valued(D1, [1, 2, 3, 4, 5, 6, 7, 8, 9, 9, 11], [1.0] * 8 + [None, 1.0, 1.0]))

    assert stats.ties_at_the_edges(frame, min_names=10) == {"n_dates": 1, "any_edge": 0, "top_edge": 0}
    # eleven names: 2, 2, 2, 2 and 3; the top three are n09 (9), n10 (9) and n11: the edge is between 8 and 9
    assert stats.ties_at_the_edges(frame, min_names=10, with_a_return=False) == {"n_dates": 1, "any_edge": 0, "top_edge": 0}
    wider = _frame(_valued(D1, [1, 2, 3, 4, 5, 6, 7, 9, 9, 10, 11], [1.0] * 7 + [None, 1.0, 1.0, 1.0]))
    assert stats.ties_at_the_edges(wider, min_names=10)["top_edge"] == 0
    assert stats.ties_at_the_edges(wider.drop(columns="ret"), min_names=10, with_a_return=False)["top_edge"] == 1


def test_a_month_with_too_few_names_has_no_fifths_and_no_ties():
    frame = _frame(_valued(D1, [1, 1, 1, 1]))

    assert stats.ties_at_the_edges(frame, min_names=10) == {"n_dates": 0, "any_edge": 0, "top_edge": 0}


# --- 6. turnover and what it costs --------------------------------------------------------------------

def test_turnover_of_the_top_quintile_and_its_cost_worked_by_hand():
    # Top two of ten. Month 1: n09, n10. Month 2: n08 takes n09's place (half replaced). Month 3: unchanged.
    second = [(D2, f"n{i:02d}", float(v), 1.0) for i, v in zip(range(1, 11), [1, 2, 3, 4, 5, 6, 7, 9.5, 8, 10])]
    third = [(D3, key, value, 1.0) for _, key, value, _ in second]

    got = stats.turnover(_frame(_ten(D1) + second + third), min_names=10, step=21, cost_bps_per_side=10)

    assert got["by_date"] == {D2: pytest.approx(0.5), D3: pytest.approx(0.0)}
    assert got["mean"] == pytest.approx(0.25)
    # a quarter replaced a month: sold and bought, 10 basis points each way = 5 basis points a month, 60 a year
    assert got["cost_drag_pct_a_year"] == pytest.approx(0.60)


# --- 7. what a feature adds beyond others ---------------------------------------------------------------

def test_the_part_of_a_feature_its_controls_do_not_explain_worked_by_hand():
    # Ranks: control 1,2,3,4; value 2,1,4,3. Slope 3 / 5 = 0.6, intercept 1. Residuals 0.4, -1.2, 1.2, -0.4.
    frame = _frame([(D1, k, v, r) for k, v, r in zip("abcd", [20, 10, 40, 30], [1, 2, 3, 4])])
    frame["control"] = [1.0, 2.0, 3.0, 4.0]

    got = stats.residual(frame, controls=["control"])

    assert list(got["value"]) == pytest.approx([0.4, -1.2, 1.2, -0.4])
    assert list(got["ret"]) == [1, 2, 3, 4] and list(got["key"]) == list("abcd")


def test_a_name_missing_a_control_is_left_out_and_a_feature_that_is_its_control_adds_nothing():
    frame = _frame([(D1, k, v, r) for k, v, r in zip("abcde", [1, 2, 3, 4, 5], [1, 2, 3, 4, 5])])
    frame["control"] = [1.0, 2.0, 3.0, 4.0, None]

    got = stats.residual(frame, controls=["control"])

    assert list(got["key"]) == list("abcd") and list(got["value"]) == pytest.approx([0.0, 0.0, 0.0, 0.0], abs=1e-9)


# --- 8. stability ----------------------------------------------------------------------------------------

def test_dates_are_put_in_three_year_blocks_from_the_first():
    days = [date(2016, 1, 4), date(2018, 12, 3), date(2019, 1, 2), date(2021, 12, 1), date(2022, 1, 3)]

    assert stats.three_year_blocks(days) == {days[0]: "2016-2018", days[1]: "2016-2018", days[2]: "2019-2021",
                                             days[3]: "2019-2021", days[4]: "2022-2024"}


def test_ics_are_summarised_by_group_of_dates():
    ics = {D1: 0.1, D2: 0.3, D3: -0.1, D4: 0.1}

    got = stats.by_group(ics, {D1: "up", D2: "up", D3: "down", D4: "down"}, step=21, horizon=21)

    assert got["up"]["mean"] == pytest.approx(0.2) and got["down"]["mean"] == pytest.approx(0.0)
    assert got["up"]["n_dates"] == 2


def test_up_and_down_markets_are_told_by_the_universes_own_mean_return():
    rows = [(D1, "a", 1, 2.0), (D1, "b", 2, 4.0), (D2, "a", 1, -3.0), (D2, "b", 2, 1.0), (D3, "a", 1, None)]

    assert stats.market_direction(_frame(rows)) == {D1: "up", D2: "down"}


def test_an_ic_inside_each_sector_needs_enough_names_in_the_sector():
    rows = [(D1, f"t{i}", float(i), float(i)) for i in range(4)] + [(D1, f"u{i}", float(i), float(-i)) for i in range(4)] + [(D1, "x", 1.0, 1.0)]
    frame = _frame(rows)
    frame["sector"] = ["Tech"] * 4 + ["Utilities"] * 4 + ["Energy"]

    got = stats.ic_by_sector(frame, min_names=4)

    assert got["Tech"] == {D1: pytest.approx(1.0)} and got["Utilities"] == {D1: pytest.approx(-1.0)}
    assert got["Energy"] == {}                                                   # one name: no IC, and it is not hidden


# --- sector-neutral and size-neutral versions (Section 6.1) ---------------------------------------------

def test_inside_groups_values_are_ranked_and_returns_are_measured_against_the_group():
    # Two groups of three. Inside each: ranks scaled 0, 0.5, 1; returns less the group's mean.
    rows = [(D1, "a", 1.0, 1.0), (D1, "b", 2.0, 2.0), (D1, "c", 3.0, 6.0), (D1, "d", 10.0, 10.0), (D1, "e", 20.0, 20.0),
            (D1, "f", 30.0, 60.0), (D1, "g", 5.0, 5.0)]
    frame = _frame(rows)
    frame["sector"] = ["X"] * 3 + ["Y"] * 3 + ["Z"]

    got, left_out = stats.neutral(frame, by="sector", min_group=3)

    assert list(got["value"]) == pytest.approx([0.0, 0.5, 1.0, 0.0, 0.5, 1.0])
    assert list(got["ret"]) == pytest.approx([-2.0, -1.0, 3.0, -20.0, -10.0, 30.0])
    assert left_out == 1                                                          # the name alone in its group


def test_size_groups_are_fifths_of_the_names_by_market_cap_on_the_date():
    frame = _frame(_ten(D1))
    frame["market_cap"] = [10.0, 9.0, 8.0, 7.0, 6.0, 5.0, 4.0, 3.0, 2.0, None]

    got = stats.size_groups(frame)

    # nine sized names in parts of 1, 2, 2, 2, 2 from the smallest: n09 alone is group 1
    assert list(got) == [5, 5, 4, 4, 3, 3, 2, 2, 1, None]


# --- 9. coverage ----------------------------------------------------------------------------------------

def test_coverage_is_the_share_of_the_months_names_with_a_value_by_date_and_by_sector():
    frame = _frame([(D1, "a", 1.0, 1.0), (D1, "b", None, 1.0), (D1, "c", 3.0, 1.0), (D1, "d", 4.0, None), (D2, "a", None, 1.0)])
    frame["sector"] = ["X", "X", "Y", "Y", "X"]

    got = stats.coverage(frame)

    assert got["by_date"] == {D1: {"names": 4, "with_a_value": 3, "pct": 75.0}, D2: {"names": 1, "with_a_value": 0, "pct": 0.0}}
    assert got["by_sector"] == {"X": {"names": 3, "with_a_value": 1, "pct": pytest.approx(33.3, abs=0.05)},
                                "Y": {"names": 2, "with_a_value": 2, "pct": 100.0}}
    assert got["all"] == {"names": 5, "with_a_value": 3, "pct": 60.0}


# --- 10. exposure to known factors -----------------------------------------------------------------------

def test_exposure_to_known_factors_is_a_least_squares_fit_worked_by_hand():
    days = [D1, D2, D3, D4]
    factors = {D1: {"Mkt-RF": 1.0, "SMB": 0.0}, D2: {"Mkt-RF": 2.0, "SMB": 1.0}, D3: {"Mkt-RF": 3.0, "SMB": -1.0}, D4: {"Mkt-RF": 4.0, "SMB": 2.0}}
    series = {day: 0.5 + 2.0 * factors[day]["Mkt-RF"] - 1.0 * factors[day]["SMB"] for day in days}

    got = stats.factor_exposure(series, factors)

    assert got["alpha"] == pytest.approx(0.5) and got["betas"] == {"Mkt-RF": pytest.approx(2.0), "SMB": pytest.approx(-1.0)}
    assert got["n_dates"] == 4 and got["r_squared"] == pytest.approx(1.0)


def test_exposure_is_not_computed_without_the_factors_or_with_too_few_dates():
    assert stats.factor_exposure({D1: 1.0}, None) == {"computed": False, "why": "no factor file"}
    assert stats.factor_exposure({D1: 1.0, D2: 2.0}, {D1: {"Mkt-RF": 1.0}, D2: {"Mkt-RF": 2.0}})["computed"] is False


# --- the alarm (registry phase-1.yaml, P1-G3) -------------------------------------------------------------

def test_the_alarm_trips_at_a_mean_ic_of_0_10_either_sign_at_any_holding_period():
    assert stats.alarm({21: 0.04, 63: 0.05}) == {"tripped": False, "at": []}
    assert stats.alarm({21: 0.04, 63: 0.10})["tripped"] is True
    assert stats.alarm({21: -0.12, 63: 0.01}) == {"tripped": True, "at": [21]}
    assert stats.alarm({21: None}) == {"tripped": False, "at": []}
    assert stats.ALARM_AT == 0.10


# --- a share with its interval, and the t that a share are beyond (the measurement of 8 Dec 2026) ---------
#
# The owner: "report the share clearing the bar with its 95% interval, and the t that 5% of each kind clears."

def test_the_interval_of_a_share_is_the_exact_binomial_one():
    low, high = stats.binomial_interval(200, 4000)
    theirs = scipy_stats.binomtest(200, 4000).proportion_ci(0.95, method="exact")

    assert (low, high) == (pytest.approx(theirs.low, abs=1e-12), pytest.approx(theirs.high, abs=1e-12))
    assert low < 200 / 4000 < high and high - low == pytest.approx(0.0138, abs=0.0005)     # about 0.7 of a point either side


def test_the_interval_of_a_share_at_none_and_at_all_is_one_sided():
    low, high = stats.binomial_interval(0, 10)
    assert low == 0.0 and high == pytest.approx(1 - 0.025 ** 0.1)                          # 0.975 = (1 - high) to the tenth
    low, high = stats.binomial_interval(10, 10)
    assert high == 1.0 and low == pytest.approx(0.025 ** 0.1)


def test_a_share_of_nothing_has_no_interval():
    with pytest.raises(ValueError, match="no tries"):
        stats.binomial_interval(0, 0)


def test_the_t_that_a_share_are_beyond_is_the_point_that_share_of_the_absolute_ts_exceed():
    ts = [float(i) * (-1) ** i for i in range(1, 101)]                                      # |t| is 1, 2, ..., 100

    got = stats.t_that_a_share_are_beyond(ts + [None, None], share=0.05)

    assert got["features_with_a_t"] == 100
    assert got["abs_t"] == pytest.approx(95.05)                                             # numpy's rule between the 95th and 96th
    assert sum(abs(t) > got["abs_t"] for t in ts) == 5


def test_its_interval_is_two_ranks_of_the_values_and_assumes_no_shape():
    ts = [float(i) for i in range(1, 4001)]

    got = stats.t_that_a_share_are_beyond(ts, share=0.05, level=0.95)

    low_rank = int(scipy_stats.binom.ppf(0.025, 4000, 0.95))
    high_rank = int(scipy_stats.binom.ppf(0.975, 4000, 0.95)) + 1
    assert got["ranks"] == [low_rank, high_rank] and got["interval"] == [float(low_rank), float(high_rank)]
    assert got["interval"][0] < got["abs_t"] < got["interval"][1]


def test_with_no_t_at_all_there_is_no_such_point():
    assert stats.t_that_a_share_are_beyond([None, None]) == {"features_with_a_t": 0, "abs_t": None, "interval": None, "ranks": None}


# --- the Student's p (PROGRAM.md Section 6.4, the FDR step: "the larger of its Student's p and the share of the 20,000
# noise features at or beyond its |t|") ------------------------------------------------------------------------------

def test_the_students_p_is_two_sided_and_exact_at_the_degrees_of_freedom():
    assert stats.students_p(2.0, 100) == pytest.approx(2 * scipy_stats.t.sf(2.0, 100))
    assert stats.students_p(-2.0, 100) == stats.students_p(2.0, 100)
    assert stats.students_p(0.0, 30.5) == pytest.approx(1.0)


def test_a_t_on_the_students_bar_has_a_p_of_the_bars_level():
    for alpha in (0.05, 0.005):
        assert stats.students_p(stats.students_t_bar(67.0, alpha=alpha), 67.0) == pytest.approx(alpha)


def test_with_no_t_or_no_degrees_of_freedom_there_is_no_p():
    assert stats.students_p(None, 100) is None and stats.students_p(2.0, 0) is None and stats.students_p(2.0, None) is None


def test_every_quote_the_module_gives_as_programs_words_is_in_program_md():
    """The owner, 14 Dec 2026, 6.15 of report 01a: "Fix stats.py's quote". It quoted "At least the overlap length" from
    Section 6.2, whose words changed on 12 Dec 2026 (a3bbc2f). A quote given as PROGRAM.md's must be there, word for word
    (a line's end read as a space)."""
    import re

    source = " ".join(Path(stats.__file__).read_text(encoding="utf-8").split())
    program = " ".join((Path(__file__).resolve().parents[2] / "research" / "PROGRAM.md").read_text(encoding="utf-8").split())
    quoted = re.findall(r'"([^"]+)" \(PROGRAM\.md', source)

    assert [quote for quote in quoted if quote not in program] == []
