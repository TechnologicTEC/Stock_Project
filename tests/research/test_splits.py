"""
Splits read off two price series: the raw close and the split-adjusted close.

Their ratio is flat between splits and steps at each one. A 2-for-1 split means
every earlier adjusted price is half the raw one, so the ratio is 2 before the
split and 1 from it on: the step is the split factor (2). A 1-for-10 reverse
split steps from 0.1 to 1: factor 0.1.

`factor_between(events, after, upto)` is what a share count dated `after` must
be multiplied by to be on the share basis of `upto`.
"""
from __future__ import annotations

from datetime import date

import pandas as pd
import pytest

from research.lab0 import splits

DAYS = list(pd.bdate_range("2022-01-03", "2022-03-31").date)


def _series(values):
    return pd.Series(values, index=DAYS[:len(values)], dtype="float64")


def _with_split(on: date, factor: float, raw_after: float = 100.0):
    """Raw and adjusted closes for a flat stock that splits `factor`-for-1 on `on`."""
    raw = _series([raw_after * factor if d < on else raw_after for d in DAYS])
    adjusted = _series([raw_after] * len(DAYS))
    return raw, adjusted


def test_no_split_gives_no_events():
    flat = _series([50.0] * len(DAYS))

    assert splits.split_events(flat, flat) == []


def test_a_forward_split_is_dated_on_its_first_day_with_its_factor():
    raw, adjusted = _with_split(date(2022, 2, 15), 2.0)

    assert splits.split_events(raw, adjusted) == [(date(2022, 2, 15), pytest.approx(2.0))]


def test_a_reverse_split_has_a_factor_below_one():
    raw, adjusted = _with_split(date(2022, 2, 15), 0.1)

    assert splits.split_events(raw, adjusted) == [(date(2022, 2, 15), pytest.approx(0.1))]


def test_two_splits_come_back_in_order():
    raw = _series([600.0 if d < date(2022, 1, 20) else 200.0 if d < date(2022, 3, 1) else 100.0 for d in DAYS])
    adjusted = _series([100.0] * len(DAYS))

    events = splits.split_events(raw, adjusted)

    assert events == [(date(2022, 1, 20), pytest.approx(3.0)), (date(2022, 3, 1), pytest.approx(2.0))]


def test_rounding_noise_in_the_adjusted_price_is_not_a_split():
    raw = _series([10.0] * len(DAYS))
    adjusted = _series([10.0 + (0.01 if i % 2 else -0.01) for i in range(len(DAYS))])    # 0.1% wobble

    assert splits.split_events(raw, adjusted) == []


def test_a_one_day_bad_tick_is_not_a_split():
    raw = _series([100.0] * len(DAYS))
    adjusted = _series([100.0] * len(DAYS))
    adjusted.iloc[20] = 50.0

    assert splits.split_events(raw, adjusted) == []


def test_the_factor_is_taken_from_the_levels_either_side_not_from_one_noisy_day():
    raw, adjusted = _with_split(date(2022, 2, 15), 2.0)
    adjusted.iloc[DAYS.index(date(2022, 2, 14))] *= 1.004                 # noise the day before

    (_, factor), = splits.split_events(raw, adjusted)

    assert factor == pytest.approx(2.0, rel=1e-3)


def test_days_missing_from_one_series_are_ignored():
    raw, adjusted = _with_split(date(2022, 2, 15), 2.0)

    assert splits.split_events(raw.drop(index=DAYS[10]), adjusted.drop(index=DAYS[30])) == [
        (date(2022, 2, 15), pytest.approx(2.0))]


EVENTS = [(date(2022, 1, 20), 3.0), (date(2022, 3, 1), 2.0)]


def test_factor_between_counts_splits_after_the_first_date_up_to_and_including_the_second():
    assert splits.factor_between(EVENTS, date(2022, 1, 19), date(2022, 1, 20)) == 3.0   # split on `upto` counts
    assert splits.factor_between(EVENTS, date(2022, 1, 20), date(2022, 2, 28)) == 1.0   # split on `after` does not
    assert splits.factor_between(EVENTS, date(2022, 1, 3), date(2022, 3, 31)) == 6.0
    assert splits.factor_between(EVENTS, date(2022, 3, 2), date(2022, 3, 31)) == 1.0


def test_factor_after_is_every_later_split():
    assert splits.factor_after(EVENTS, date(2022, 1, 3)) == 6.0
    assert splits.factor_after(EVENTS, date(2022, 2, 1)) == 2.0
    assert splits.factor_after(EVENTS, date(2022, 3, 1)) == 1.0
