"""
The placebo bar (the owner, 8 Dec 2026; registry phase-1.yaml,
decisions_added_8_dec_2026_evening and gate P1-G8).

On the 2021-24 history 7.25% of sticky noise features clear the Student's
bar at 21 trading days, where 5% is honest. So a figure is held to TWO bars:
the exact Student's t, and THE NOISE BAR, the |t| that 5% of 4,000 sticky
noise features are beyond on the same months and returns. It clears the bar
only if it clears both.
"""
from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd
import pytest

from research.lab import calibration, placebo, stats

LABELS = [f"2023-{month:02d}" for month in range(1, 9)]
NAMES = [f"N{i:02d}" for i in range(30)]
MEMBERS = {label: list(NAMES) for label in LABELS}


def _table(labels=LABELS, members=MEMBERS, seed: int = 5) -> pd.DataFrame:
    """One row a member a month with a made-up return: what the returns door hands the harness."""
    rng = np.random.default_rng(seed)
    rows = [{"month": label, "date": date(int(label[:4]), int(label[5:7]), 2), "key": key, "ret": float(rng.normal(0.0, 5.0))}
            for label in labels for key in members[label]]
    return pd.DataFrame(rows)


# --- the two bars ---------------------------------------------------------------------------------------------

def test_the_noise_bar_is_the_t_that_5pct_of_the_noise_features_are_beyond():
    ts = [float(t) for t in np.linspace(-3.0, 3.0, 1001)] + [None]

    got = placebo.noise_bar(ts)

    want = stats.t_that_a_share_are_beyond(ts, 0.05)
    assert got == {"noise_bar": want["abs_t"], "interval": want["interval"], "features": 1002, "features_with_a_t": 1001, "share": 0.05}
    assert got["noise_bar"] == pytest.approx(2.85, abs=0.01)              # 5% of the |t|'s from 0 to 3 are above 2.85


def test_with_no_t_among_the_noise_there_is_no_noise_bar():
    assert placebo.noise_bar([None, None])["noise_bar"] is None
    assert placebo.noise_bar([])["noise_bar"] is None


@pytest.mark.parametrize("t, students, noise, clears", [
    (2.30, 2.04, 2.20, True),
    (-2.30, 2.04, 2.20, True),            # two-sided, as the ordinary bar is
    (2.10, 2.04, 2.20, False),            # above the Student's bar only
    (2.25, 2.262, 2.21, False),           # above the noise bar only
    (2.20, 2.04, 2.20, False),            # on a bar is not above it
    (None, 2.04, 2.20, False),            # no t clears nothing
    (2.30, None, 2.20, False),            # no Student's bar (no degrees of freedom): nothing clears it
    (2.30, 2.04, None, False),            # no noise bar: nothing clears both
])
def test_a_figure_clears_both_only_when_its_t_is_above_each_bar(t, students, noise, clears):
    assert placebo.clears_both(t, students, noise) is clears


def test_the_share_of_the_noise_beyond_a_t_is_of_the_features_that_have_one():
    ts = [0.5, -1.0, 2.0, -3.0, None]

    assert placebo.share_beyond(ts, 1.5) == 0.5                           # 2.0 and -3.0, of the four with a t
    assert placebo.share_beyond(ts, -1.5) == 0.5                          # the sign of the figure's t does not matter
    assert placebo.share_beyond(ts, 2.0) == 0.25                          # beyond, not on
    assert placebo.share_beyond(ts, None) is None and placebo.share_beyond([None], 1.0) is None


def test_a_judged_figure_carries_both_bars_its_t_the_verdict_and_the_two_shares():
    ts = [float(t) for t in np.linspace(-3.0, 3.0, 1001)]

    got = placebo.judged(2.9, 2.04, ts)

    bar = placebo.noise_bar(ts)
    assert got == {"t": 2.9, "students_bar": 2.04, "noise_bar": bar["noise_bar"], "noise_bar_interval": bar["interval"],
                   "noise_features": 1001, "noise_features_with_a_t": 1001, "share_of_noise_beyond": 0.05, "clears_both": True,
                   "share_of_noise_beyond_the_t": placebo.share_beyond(ts, 2.9),
                   "share_of_noise_beyond_the_students_bar": placebo.share_beyond(ts, 2.04)}
    assert placebo.judged(2.5, 2.04, ts)["clears_both"] is False          # above 2.04 and under the noise bar of 2.85
    assert placebo.judged(None, 2.04, ts)["clears_both"] is False and placebo.judged(None, 2.04, ts)["share_of_noise_beyond_the_t"] is None


# --- the holds that get a verdict ------------------------------------------------------------------------------

@pytest.mark.parametrize("horizon, verdict", [(21, True), (63, True), (126, True), (252, False), (42, False)])
def test_a_verdict_is_given_at_one_step_and_at_the_two_holds_the_remedy_gives_a_t(horizon, verdict):
    assert placebo.gets_a_verdict(21, horizon) is verdict


# --- the noise features' t's -------------------------------------------------------------------------------------

def test_the_sticky_ts_are_the_calibrations_own_draw_block_by_block_from_the_seed_and_the_block():
    table = _table()

    got = placebo.sticky_ts(77, LABELS, MEMBERS, table, first_month="2023-01", step=21, horizon=21, blocks=2, block=3)

    want = []
    for c in range(2):
        drawn = calibration.draw([77, c], 3, LABELS, MEMBERS)
        want += [one["t"] for one in calibration.summaries(drawn, "sticky", table, step=21, horizon=21)]
    assert got == want and len(got) == 6 and all(t is not None for t in got)


def test_at_a_long_hold_the_sticky_ts_are_the_fixed_offsets_of_the_remedy():
    table = _table()

    got = placebo.sticky_ts(77, LABELS, MEMBERS, table, first_month="2023-01", step=21, horizon=63, blocks=2, block=3)

    want = []
    for c in range(2):
        drawn = calibration.draw([77, c], 3, LABELS, MEMBERS)
        apart = calibration.non_overlapping(drawn, "sticky", table, first_month="2023-01", step=21, horizon=63)
        want += [one["by_offset"][0]["t"] for one in apart]
    assert got == want and len(got) == 6


def test_the_same_features_are_scored_at_every_hold_whatever_months_a_hold_drops():
    """The draw is for the run's months, not for the months a hold's table happens to hold: a sticky feature
    is one number a name, held all period, and it is the same feature at 21 and at 63 trading days."""
    shorter = _table()[lambda frame: frame["month"] <= "2023-06"]          # a longer hold drops the last months

    got = placebo.sticky_ts(77, LABELS, MEMBERS, shorter, first_month="2023-01", step=21, horizon=21, blocks=1, block=3)

    drawn = calibration.draw([77, 0], 3, LABELS, MEMBERS)                 # drawn for all eight months
    assert got == [one["t"] for one in calibration.summaries(drawn, "sticky", shorter, step=21, horizon=21)]


def test_a_seed_given_in_parts_keeps_its_parts_before_the_block():
    table = _table()

    got = placebo.sticky_ts([20162021, 500], LABELS, MEMBERS, table, first_month="2023-01", step=21, horizon=21, blocks=1, block=2)

    drawn = calibration.draw([20162021, 500, 0], 2, LABELS, MEMBERS)
    assert got == [one["t"] for one in calibration.summaries(drawn, "sticky", table, step=21, horizon=21)]


def test_only_the_names_given_as_members_take_part():
    """The noise is scored on the names the figure itself is scored on: a name left out of a month's members
    (the feature has no value for it) has no row, and the draw is for the names that are left."""
    members = {label: NAMES[:25] if label == "2023-03" else list(NAMES) for label in LABELS}
    table = _table(members=members)

    got = placebo.sticky_ts(9, LABELS, members, table, first_month="2023-01", step=21, horizon=21, blocks=1, block=2)

    drawn = calibration.draw([9, 0], 2, LABELS, members)
    assert got == [one["t"] for one in calibration.summaries(drawn, "sticky", table, step=21, horizon=21)]
    assert len(table[table["month"] == "2023-03"]) == 25


def test_a_hold_that_gets_no_verdict_has_no_noise_bar_to_make():
    with pytest.raises(ValueError, match="252"):
        placebo.sticky_ts(77, LABELS, MEMBERS, _table(), first_month="2023-01", step=21, horizon=252, blocks=1, block=2)


# --- the faster path (the owner, 11 Dec 2026: "Build a faster path and prove it gives the same results as the exact path") ---
# The exact path is the harness's own functions, one feature at a time. The faster path ranks every feature of a
# block at once. These tests hold the one to the other on made-up numbers; gate check P1-C4 does it on the real ones.

def _awkward_table() -> tuple[pd.DataFrame, dict]:
    """A table with what a real one has: a name with no return, returns that tie, a month with too few names
    with a return, a month some names are not members of, and two controls with gaps and ties."""
    members = {label: (NAMES[:24] if label == "2023-03" else list(NAMES)) for label in LABELS}
    table = _table(members=members, seed=11)
    rng = np.random.default_rng(3)
    table.loc[table.sample(frac=0.08, random_state=1).index, "ret"] = np.nan
    table.loc[(table["month"] == "2023-05") & (table["key"] > "N12"), "ret"] = np.nan        # 13 names left: under the 20
    table.loc[(table["month"] == "2023-06") & (table["key"] < "N06"), "ret"] = 1.25          # a six-way tie
    table["control:size"] = rng.lognormal(3.0, 1.0, len(table))
    table.loc[table.sample(frac=0.10, random_state=2).index, "control:size"] = np.nan
    table["control:other"] = np.round(rng.normal(0.0, 1.0, len(table)), 1)                    # rounded: ties
    return table, members


def _same(a: np.ndarray, b: np.ndarray) -> bool:
    return a.shape == b.shape and bool(np.array_equal(np.isnan(a), np.isnan(b))) and bool(np.allclose(a, b, rtol=0.0, atol=1e-12, equal_nan=True))


@pytest.mark.parametrize("kind", ["sticky", "plain"])
def test_the_faster_path_gives_the_exact_paths_rank_ics_date_by_date(kind):
    table, members = _awkward_table()
    drawn = calibration.draw([41, 0], 7, LABELS, members)

    days_exact, exact = placebo.ics_of(drawn, kind, table, path="exact")
    days_fast, fast = placebo.ics_of(drawn, kind, table, path="fast")

    assert days_fast == days_exact == sorted(set(table["date"]))
    assert exact.shape == (7, 8) and _same(exact, fast)
    assert np.isnan(exact[:, days_exact.index(date(2023, 5, 2))]).all()        # the month with too few names has no IC
    assert not np.isnan(exact[:, 0]).any()


def test_the_exact_path_is_the_harnesss_own_function_one_feature_at_a_time():
    table, members = _awkward_table()
    drawn = calibration.draw([41, 0], 3, LABELS, members)

    days, exact = placebo.ics_of(drawn, "sticky", table, path="exact")

    name_at = {key: j for j, key in enumerate(drawn.names)}
    for i in range(3):
        base = table[["date", "key", "ret"]].assign(value=[drawn.sticky[i, name_at[key]] for key in table["key"]])
        want = stats.ic_by_date(base)
        assert {day: ic for day, ic in zip(days, exact[i]) if ic == ic} == want


@pytest.mark.parametrize("kind", ["sticky", "plain"])
def test_the_faster_path_gives_the_exact_paths_incremental_ics(kind):
    table, members = _awkward_table()
    drawn = calibration.draw([41, 0], 7, LABELS, members)
    controls = ["control:size", "control:other"]

    days_exact, exact = placebo.ics_of(drawn, kind, table, controls=controls, path="exact")
    days_fast, fast = placebo.ics_of(drawn, kind, table, controls=controls, path="fast")

    assert days_fast == days_exact and _same(exact, fast)
    assert not np.isnan(exact[:, 0]).any()


def test_the_exact_incremental_path_is_the_harnesss_own_residual_one_feature_at_a_time():
    table, members = _awkward_table()
    drawn = calibration.draw([41, 0], 2, LABELS, members)
    controls = ["control:size", "control:other"]

    days, exact = placebo.ics_of(drawn, "sticky", table, controls=controls, path="exact")

    name_at = {key: j for j, key in enumerate(drawn.names)}
    for i in range(2):
        base = table[["date", "key", "ret", *controls]].assign(value=[drawn.sticky[i, name_at[key]] for key in table["key"]])
        want = stats.ic_by_date(stats.residual(base, controls=controls))
        assert {day: ic for day, ic in zip(days, exact[i]) if ic == ic} == want


def test_a_path_that_is_neither_is_refused():
    table, members = _awkward_table()
    with pytest.raises(ValueError, match="exact or fast"):
        placebo.ics_of(calibration.draw([41, 0], 2, LABELS, members), "sticky", table, path="quick")


def test_the_ts_of_a_row_are_the_harnesss_own_summary_of_the_rows_dates():
    table, members = _awkward_table()
    drawn = calibration.draw([41, 0], 5, LABELS, members)
    days, ics = placebo.ics_of(drawn, "sticky", table, path="exact")
    split_of = {day: ("early" if day < date(2023, 5, 1) else "late") for day in days}

    every = placebo.ts_of(days, ics, step=21, horizon=21)
    early = placebo.ts_of(days, ics, step=21, horizon=21, group_of=split_of, group="early")

    for i in range(5):
        one = {day: ic for day, ic in zip(days, ics[i]) if ic == ic}
        assert every[i] == stats.summarise(one, step=21, horizon=21)["t"]
        assert early[i] == stats.by_group(one, split_of, step=21, horizon=21)["early"]["t"]


def test_the_ts_at_a_long_hold_are_the_fixed_offsets():
    table = _table()
    drawn = calibration.draw([41, 0], 4, LABELS, MEMBERS)
    days, ics = placebo.ics_of(drawn, "sticky", table, path="exact")

    got = placebo.ts_of(days, ics, step=21, horizon=63, first_month="2023-01")

    apart = calibration.non_overlapping(drawn, "sticky", table, first_month="2023-01", step=21, horizon=63)
    assert got == [one["by_offset"][0]["t"] for one in apart]


@pytest.mark.parametrize("horizon", [21, 63])
def test_the_sticky_ts_by_the_faster_path_are_the_exact_paths(horizon):
    table, members = _awkward_table()

    exact = placebo.sticky_ts(77, LABELS, members, table, first_month="2023-01", step=21, horizon=horizon, blocks=2, block=4, path="exact")
    fast = placebo.sticky_ts(77, LABELS, members, table, first_month="2023-01", step=21, horizon=horizon, blocks=2, block=4, path="fast")

    assert len(exact) == len(fast) == 8
    assert all((a is None and b is None) or abs(a - b) <= 1e-9 for a, b in zip(exact, fast))


def test_the_row_ts_give_every_month_each_group_and_the_incremental_row_from_one_draw():
    table, members = _awkward_table()
    split_of = {day: ("early" if day < date(2023, 5, 1) else "late") for day in set(table["date"])}
    controls = ["control:size", "control:other"]

    got = placebo.sticky_row_ts(77, LABELS, members, table, step=21, horizon=21, group_of=split_of, groups=("early", "late"),
                                controls=controls, blocks=2, block=3, path="exact")

    assert sorted(got) == ["every month", "group:early", "group:late", "incremental"]
    assert got["every month"] == placebo.sticky_ts(77, LABELS, members, table, first_month="2023-01", step=21, horizon=21, blocks=2, block=3,
                                                   path="exact")
    want_early, want_inc = [], []
    for c in range(2):
        drawn = calibration.draw([77, c], 3, LABELS, members)
        days, ics = placebo.ics_of(drawn, "sticky", table, path="exact")
        want_early += placebo.ts_of(days, ics, step=21, horizon=21, group_of=split_of, group="early")
        days, ics = placebo.ics_of(drawn, "sticky", table, controls=controls, path="exact")
        want_inc += placebo.ts_of(days, ics, step=21, horizon=21)
    assert got["group:early"] == want_early and got["incremental"] == want_inc and len(want_inc) == 6


def test_the_row_ts_are_for_a_hold_of_one_step_only():
    with pytest.raises(ValueError, match="one step"):
        placebo.sticky_row_ts(77, LABELS, MEMBERS, _table(), step=21, horizon=63, blocks=1, block=2)


# --- the FDR step's share (PROGRAM.md Section 6.4: "the share of the 20,000 noise features at or beyond its |t|") ------

def test_the_share_at_or_beyond_counts_a_noise_t_that_is_on_the_t():
    ts = [0.5, -1.0, 1.0, 2.0, -3.0, None]

    assert placebo.share_at_or_beyond(ts, 1.0) == 4 / 5                   # -1.0, 1.0, 2.0 and -3.0, of the five that have a t
    assert placebo.share_at_or_beyond(ts, -1.0) == 4 / 5                  # two-sided
    assert placebo.share_beyond(ts, 1.0) == 2 / 5                         # "beyond" leaves out the two that are on it
    assert placebo.share_at_or_beyond(ts, 3.5) == 0.0


def test_with_no_t_to_compare_there_is_no_share_at_or_beyond():
    assert placebo.share_at_or_beyond([1.0, 2.0], None) is None and placebo.share_at_or_beyond([None], 1.0) is None
