"""
The measures of the study of gate P1-G7's cause (the owner, 8 Dec 2026): the
long-run t with Bartlett and with equal weights, the longer lags, the IC
autocorrelation, the dates whose holds do not overlap, the made-up returns,
and the counts made of them.

What must hold: the Bartlett t here IS the lab's Newey-West t; the equal
weights are Hansen and Hodrick's; a made-up return is the sum of its days and
nothing else, so two holds share exactly the days they overlap; and a count
is of the features beyond the bar as built.
"""
from __future__ import annotations

import math
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from research.lab import calibration, overlap_study, stats

REGISTRY = Path(__file__).resolve().parents[2] / "research" / "registry" / "phase-1.yaml"
SERIES = [0.031, -0.012, 0.044, 0.027, -0.035, 0.018, 0.052, -0.004, 0.009, 0.038, -0.021, 0.015]


# --- the seed --------------------------------------------------------------------------------------------------

def test_the_seed_is_the_registered_one_and_is_not_a_seed_already_drawn_from():
    registered = yaml.safe_load(REGISTRY.read_text(encoding="utf-8"))["decisions_added_8_dec_2026"]["the_cause_of_p1_g7_is_looked_for_on_made_up_noise"]

    assert f"ITS SEED IS {overlap_study.SEED}" in " ".join(registered.split())
    assert overlap_study.SEED not in (calibration.SEED, 20261208)          # P1-G7's, and the planted feature's noise
    assert (overlap_study.N_FEATURES, overlap_study.HOLDS, overlap_study.STEP) == (400, (63, 126, 252), 21)


# --- the long-run t ---------------------------------------------------------------------------------------------

@pytest.mark.parametrize("lag", [0, 1, 2, 5, 11, 40])
def test_with_bartlett_weights_it_is_the_labs_newey_west_t(lag):
    assert overlap_study.long_run_t(SERIES, lag=lag, weights="bartlett") == stats.newey_west_t(SERIES, lag=lag)


def test_with_equal_weights_every_autocovariance_up_to_the_lag_counts_in_full():
    # Hansen and Hodrick: the long-run variance is the variance plus twice each autocovariance up to the lag,
    # none of them weighted down. Worked out here term by term, with the same small-sample correction.
    drifting = [0.010, 0.014, 0.019, 0.016, 0.022, 0.027, 0.021, 0.018, 0.012, 0.015, 0.020, 0.024]      # each value near the last
    n, mean = len(drifting), sum(drifting) / len(drifting)
    gamma = [sum((drifting[t] - mean) * (drifting[t + j] - mean) for t in range(n - j)) / n for j in range(3)]
    by_hand = mean / math.sqrt((gamma[0] + 2 * gamma[1] + 2 * gamma[2]) * n / (n - 1) / n)

    assert overlap_study.long_run_t(drifting, lag=2, weights="equal") == pytest.approx(by_hand, rel=1e-12)
    # Bartlett's counts the same two autocovariances at two thirds and one third, so the two differ
    bartlett = mean / math.sqrt((gamma[0] + 2 * (2 / 3) * gamma[1] + 2 * (1 / 3) * gamma[2]) * n / (n - 1) / n)
    assert overlap_study.long_run_t(drifting, lag=2, weights="bartlett") == pytest.approx(bartlett, rel=1e-12) and bartlett != pytest.approx(by_hand)


def test_at_lag_0_both_weights_give_the_ordinary_t():
    n, mean = len(SERIES), sum(SERIES) / len(SERIES)
    sd = math.sqrt(sum((v - mean) ** 2 for v in SERIES) / (n - 1))

    for weights in overlap_study.WEIGHTS:
        assert overlap_study.long_run_t(SERIES, lag=0, weights=weights) == pytest.approx(mean / (sd / math.sqrt(n)), rel=1e-12)


def test_equal_weights_can_give_a_variance_that_is_not_above_zero_and_then_there_is_no_t():
    # a series that flips sign every date: its first autocovariance is nearly minus its variance
    flipping = [0.011, -0.009, 0.010, -0.010, 0.012, -0.008, 0.009, -0.011]

    assert overlap_study.long_run_t(flipping, lag=1, weights="equal") is None
    assert overlap_study.long_run_t(flipping, lag=1, weights="bartlett") is not None       # Bartlett's never goes below zero


def test_a_weight_that_is_not_one_of_the_two_is_refused():
    with pytest.raises(ValueError, match="bartlett"):
        overlap_study.long_run_t(SERIES, lag=2, weights="parzen")


# --- the longer lags ---------------------------------------------------------------------------------------------

def test_the_longer_lags_are_the_ones_written_in_the_changelog_before_the_run():
    assert overlap_study.longer_lags(21, 63) == [3, 4, 5, 8, 11]
    assert overlap_study.longer_lags(21, 126) == [8, 10, 11, 17, 23]
    assert overlap_study.longer_lags(21, 252) == [17, 22, 23, 35, 47]
    assert overlap_study.longer_lags(21, 21) == []                               # no overlap: nothing longer to try
    for hold in overlap_study.HOLDS:
        assert min(overlap_study.longer_lags(21, hold)) > stats.newey_west_lag(21, hold)


# --- the autocorrelation -----------------------------------------------------------------------------------------

def test_an_autocorrelation_is_the_autocovariance_at_the_lag_over_the_variance():
    # 1 to 5: the centred values are -2, -1, 0, 1, 2; their squares add to 10
    got = overlap_study.autocorrelations([1, 2, 3, 4, 5], lags=6)

    assert got[:4] == pytest.approx([0.4, -0.1, -0.4, -0.4])
    assert got[4:] == [None, None]                                                # no pair of dates that far apart


def test_a_series_with_no_spread_has_no_autocorrelation():
    assert overlap_study.autocorrelations([0.02] * 8, lags=3) == [None, None, None]


def test_the_overlap_alone_gives_a_straight_fall_to_zero_at_the_hold():
    assert overlap_study.overlap_alone(21, 63) == pytest.approx([2 / 3, 1 / 3, 0, 0, 0, 0])
    assert overlap_study.overlap_alone(21, 126) == pytest.approx([5 / 6, 4 / 6, 3 / 6, 2 / 6, 1 / 6, 0])
    assert overlap_study.overlap_alone(21, 21) == [0.0] * 6


# --- the dates whose holds do not overlap ---------------------------------------------------------------------

def _monthly(labels: list[str]) -> tuple[dict, dict]:
    days = [date(int(label[:4]), int(label[5:]), 1) for label in labels]
    return {day: 0.01 * n for n, day in enumerate(days)}, dict(zip(days, labels))


def test_every_kth_month_is_taken_for_each_offset_and_every_date_is_in_one_of_them():
    ics, month_of = _monthly(["2022-11", "2022-12", "2023-01", "2023-02", "2023-03", "2023-04", "2023-05"])

    got = overlap_study.by_offset(ics, month_of, 3)

    assert [[month_of[day] for day in part] for part in got] == [["2022-11", "2023-02", "2023-05"], ["2022-12", "2023-03"], ["2023-01", "2023-04"]]
    assert sum(len(part) for part in got) == len(ics) and all(part[day] == ics[day] for part in got for day in part)


def test_an_offset_is_counted_in_calendar_months_so_a_missing_month_does_not_shift_the_rest():
    ics, month_of = _monthly(["2022-11", "2022-12", "2023-02", "2023-03"])           # January 2023 has no IC

    got = overlap_study.by_offset(ics, month_of, 3)

    assert [[month_of[day] for day in part] for part in got] == [["2022-11", "2023-02"], ["2022-12", "2023-03"], []]


# --- made-up returns ------------------------------------------------------------------------------------------

def test_a_made_up_return_is_the_sum_of_the_days_of_its_hold_and_nothing_else():
    cumulative = overlap_study.made_up_cumulative(7, 3, 120, 5)
    daily = np.random.default_rng([7, 1, 3]).standard_normal((120, 5))             # the order written in the module

    assert cumulative.shape == (121, 5) and not cumulative[0].any()
    entry_at, name_at = np.array([0, 21, 42, 0]), np.array([2, 2, 2, 4])
    got = overlap_study.made_up_returns(cumulative, entry_at, name_at, 21, np.array([1.0, 1.0, 1.0, 1.0]))
    assert got == pytest.approx([daily[0:21, 2].sum(), daily[21:42, 2].sum(), daily[42:63, 2].sum(), daily[0:21, 4].sum()])
    # so a hold of 63 days is its three months, and shares with the next month's hold exactly the 42 days they overlap
    long = overlap_study.made_up_returns(cumulative, np.array([0, 21]), np.array([2, 2]), 63, np.array([1.0, 1.0]))
    assert long[0] == pytest.approx(got[0] + got[1] + got[2])
    assert long[1] - daily[63:84, 2].sum() == pytest.approx(long[0] - daily[0:21, 2].sum())


def test_a_cell_with_no_real_return_has_no_made_up_one():
    cumulative = overlap_study.made_up_cumulative(7, 0, 60, 3)

    got = overlap_study.made_up_returns(cumulative, np.array([0, 0, 0]), np.array([0, 1, 2]), 21, np.array([2.5, np.nan, -1.0]))

    assert np.isnan(got[1]) and not np.isnan(got[0]) and not np.isnan(got[2])


def test_each_feature_has_its_own_made_up_market_and_it_is_the_same_whenever_it_is_asked():
    one, again, other = (overlap_study.made_up_cumulative(7, i, 60, 3) for i in (0, 0, 1))

    assert np.array_equal(one, again) and not np.allclose(one, other)


def test_a_hold_that_runs_past_the_made_up_days_is_an_error_not_a_shorter_sum():
    cumulative = overlap_study.made_up_cumulative(7, 0, 60, 3)

    with pytest.raises(ValueError, match="60"):
        overlap_study.made_up_returns(cumulative, np.array([45]), np.array([0]), 21, np.array([1.0]))


# --- the IC series of every feature ----------------------------------------------------------------------------

NAMES = [f"N{i:02d}" for i in range(30)]
LABELS = ["2023-01", "2023-02", "2023-03", "2023-04", "2023-05", "2023-06", "2023-07", "2023-08"]
MEMBERS = {label: NAMES for label in LABELS}


def _table(seed: int = 4) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = [{"month": label, "date": date(2023, m + 1, 2), "key": key, "ret": float(rng.normal())} for m, label in enumerate(LABELS) for key in NAMES]
    return pd.DataFrame(rows)


@pytest.mark.parametrize("kind", calibration.KINDS)
def test_the_ic_series_of_a_feature_is_the_harnesss_own_rank_ic_on_each_date(kind):
    drawn, table = calibration.draw(9, 4, LABELS, MEMBERS), _table()

    got = overlap_study.ic_series(drawn, kind, table)

    assert len(got) == 4 and all(sorted(one) == sorted(set(table["date"])) for one in got)
    month_at, name_at = {label: m for m, label in enumerate(LABELS)}, {key: j for j, key in enumerate(NAMES)}
    for i in (0, 3):
        frame = table[["date", "key", "ret"]].copy()
        frame["value"] = [drawn.plain[i, month_at[row.month], name_at[row.key]] if kind == "plain" else drawn.sticky[i, name_at[row.key]]
                          for row in table.itertuples()]
        assert got[i] == stats.ic_by_date(frame)
    # and its summary is the calibration's own, so a count here is a count there
    assert [stats.summarise(one, step=21, horizon=63) for one in got] == calibration.summaries(drawn, kind, table, step=21, horizon=63)


def test_made_up_returns_take_the_place_of_the_real_ones_feature_by_feature():
    drawn, table = calibration.draw(9, 2, LABELS, MEMBERS), _table()
    made_up = [np.random.default_rng(50 + i).standard_normal(len(table)) for i in range(2)]

    got = overlap_study.ic_series(drawn, "sticky", table, ret_of=lambda i: made_up[i])

    for i in range(2):
        frame = table[["date", "key"]].copy()
        frame["ret"], frame["value"] = made_up[i], [drawn.sticky[i, NAMES.index(key)] for key in table["key"]]
        assert got[i] == stats.ic_by_date(frame)
    assert got[0] != overlap_study.ic_series(drawn, "sticky", table)[0]


# --- the measures ------------------------------------------------------------------------------------------------

def _series(n_features: int = 60, n_dates: int = 29, seed: int = 2) -> tuple[list[dict], dict]:
    rng = np.random.default_rng(seed)
    labels = [f"{2021 + (10 + m) // 12}-{(10 + m) % 12 + 1:02d}" for m in range(n_dates)]           # November 2021 on
    days = [date(int(label[:4]), int(label[5:]), 1) for label in labels]
    return [dict(zip(days, rng.normal(0.0, 0.02, n_dates))) for _ in range(n_features)], dict(zip(days, labels))


def test_the_counts_of_the_platforms_t_and_the_newey_west_t_are_the_calibrations_own():
    series, month_of = _series()

    got = overlap_study.measures(series, month_of, step=21, horizon=63)

    own = calibration.counts([stats.summarise(one, step=21, horizon=63, bar="engine") for one in series])   # the bar the study ran with
    assert (got["features"], got["dates"], got["overlap_lag"]) == (60, 29, 2) and got["independent_dates"] == pytest.approx(29 / 3)
    assert got["a_the_platforms_t"]["clear"] == own["platform_t"] and got["b_newey_west_as_built"]["clear"] == own["newey_west_t"]
    assert got["bars"]["as_built"] == pytest.approx(stats.summarise(series[0], step=21, horizon=63, bar="engine")["t_bar"])
    assert got["bars"]["as_built"] == pytest.approx(stats.summarise(series[0], step=21, horizon=63)["t_bar_engine"])


def test_every_measure_of_the_list_is_there_with_its_count_its_spread_and_the_bar_that_would_be_honest():
    series, month_of = _series()

    got = overlap_study.measures(series, month_of, step=21, horizon=63)

    for name in ("a_the_platforms_t", "b_newey_west_as_built", "c_equal_weights_at_the_overlap_lag"):
        assert set(got[name]) == {"clear", "clear_at_students_t_at_the_dates_less_one", "no_t", "sd_of_the_t", "abs_t_that_5pct_are_beyond"}
    assert sorted(got["d_newey_west_at_longer_lags"]) == [3, 4, 5, 8, 11]
    by_hand = [overlap_study.long_run_t(list(one.values()), lag=2, weights="equal") for one in series]
    assert got["c_equal_weights_at_the_overlap_lag"]["clear"] == sum(t is not None and abs(t) > got["bars"]["as_built"] for t in by_hand)
    assert got["c_equal_weights_at_the_overlap_lag"]["no_t"] == sum(t is None for t in by_hand)
    at_4 = [stats.newey_west_t(list(one.values()), lag=4) for one in series]
    assert got["d_newey_west_at_longer_lags"][4]["clear"] == sum(abs(t) > got["bars"]["as_built"] for t in at_4)
    assert got["d_newey_west_at_longer_lags"][4]["sd_of_the_t"] == pytest.approx(float(np.std(at_4, ddof=1)))
    assert got["b_newey_west_as_built"]["abs_t_that_5pct_are_beyond"] == pytest.approx(
        float(np.quantile([abs(stats.newey_west_t(list(one.values()), lag=2)) for one in series], 0.95)))


def test_the_dates_that_do_not_overlap_are_judged_by_the_ordinary_t_at_their_own_number_of_dates():
    series, month_of = _series()

    got = overlap_study.measures(series, month_of, step=21, horizon=63)["e_dates_whose_holds_do_not_overlap"]

    assert [one["dates"] for one in got["by_offset"]] == [10, 10, 9]
    for offset, one in enumerate(got["by_offset"]):
        parts = [overlap_study.by_offset(each, month_of, 3)[offset] for each in series]
        own = [stats.summarise(part, step=63, horizon=63, bar="engine") for part in parts]
        assert one["clear"] == sum(s["significant"] for s in own) and one["bar"] == pytest.approx(own[0]["t_bar"])
        assert one["degrees_of_freedom"] == one["dates"] - 1
    assert got["mean_clear"] == pytest.approx(sum(one["clear"] for one in got["by_offset"]) / 3)


def test_an_offset_with_one_date_has_no_t_and_says_so():
    series, month_of = _series(n_features=10, n_dates=14)

    got = overlap_study.measures(series, month_of, step=21, horizon=252)["e_dates_whose_holds_do_not_overlap"]["by_offset"]

    assert [one["dates"] for one in got] == [2, 2] + [1] * 10
    assert all(one["no_t"] == 10 and one["clear"] == 0 and one["bar"] is None for one in got[2:])


def test_the_autocorrelation_is_summed_up_over_the_features_with_the_overlaps_own_beside_it():
    series, month_of = _series()

    got = overlap_study.measures(series, month_of, step=21, horizon=63)["autocorrelation_of_the_ic_at_lags_1_to_6"]

    each = np.array([overlap_study.autocorrelations(list(one.values())) for one in series], dtype="float64")
    assert got["mean"] == pytest.approx(list(each.mean(axis=0)))
    assert got["median"] == pytest.approx(list(np.median(each, axis=0)))
    assert got["the_overlap_alone_gives"] == pytest.approx([2 / 3, 1 / 3, 0, 0, 0, 0])
    assert len(got["lower_quartile"]) == len(got["upper_quartile"]) == 6


def test_at_a_hold_of_one_step_there_is_nothing_to_correct_and_only_the_plain_t_and_the_autocorrelation_are_given():
    series, month_of = _series()

    got = overlap_study.measures(series, month_of, step=21, horizon=21)

    assert got["overlap_lag"] == 0 and got["a_the_platforms_t"]["clear"] == got["b_newey_west_as_built"]["clear"]
    assert got["d_newey_west_at_longer_lags"] == {} and got["e_dates_whose_holds_do_not_overlap"] is None
    assert got["c_equal_weights_at_the_overlap_lag"]["clear"] == got["a_the_platforms_t"]["clear"]


def test_an_exact_bar_is_counted_beside_the_bar_as_built_when_one_is_given():
    series, month_of = _series()

    got = overlap_study.measures(series, month_of, step=21, horizon=63, exact=lambda df: 99.0)

    assert got["bars"]["exact_students_t_at_the_same_degrees_of_freedom"] == 99.0
    assert all(one["bar_exact"] == 99.0 and one["clear_at_the_exact_bar"] == 0 for one in got["e_dates_whose_holds_do_not_overlap"]["by_offset"])
    assert "bar_exact" not in overlap_study.measures(series, month_of, step=21, horizon=63)["e_dates_whose_holds_do_not_overlap"]["by_offset"][0]
