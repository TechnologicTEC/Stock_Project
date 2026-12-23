"""
The market-cap correction (registry WS00-S1).

The engine multiplies a split-adjusted close by a share count as first reported
(engine/screener_history.py:146). The corrected figure is the raw close on the
as-of date times that same share count, with the count multiplied by any split
that took effect after the count's own date and on or before the as-of date.

`correction` returns k = corrected market cap / engine market cap, and says
which kind of split made it differ from 1:
- a split AFTER the as-of date (the engine's close was rewritten by a future
  event: look-ahead);
- a split BETWEEN the share count's date and the as-of date (the count was
  stale on the day; flagged, per the owner's rule).
"""
from __future__ import annotations

from datetime import date

import pytest

from research.lab0 import market_cap

AS_OF = date(2022, 6, 1)
SHARES = [
    {"end": "2021-12-31", "filed": "2022-02-10", "value": 1000.0, "currency": None},
    {"end": "2022-03-31", "filed": "2022-05-05", "value": 1010.0, "currency": None},
    {"end": "2022-06-30", "filed": "2022-08-04", "value": 2040.0, "currency": None},   # not public on AS_OF
]


def test_with_no_split_the_engine_is_already_right():
    got = market_cap.correction(SHARES, AS_OF, [], raw_close=50.0, engine_close=50.0)

    assert got["k"] == 1.0 and got["split_after_as_of"] == 1.0 and got["split_since_share_date"] == 1.0
    assert (got["share_end"], got["share_filed"], got["shares"]) == (date(2022, 3, 31), date(2022, 5, 5), 1010.0)


def test_a_split_after_the_as_of_date_is_look_ahead_and_the_engine_is_low_by_its_factor():
    # 2-for-1 on 15 Jul 2022: the raw close on 1 June was 100, the adjusted close reads 50.
    got = market_cap.correction(SHARES, AS_OF, [(date(2022, 7, 15), 2.0)], raw_close=100.0, engine_close=50.0)

    assert got["k"] == pytest.approx(2.0)
    assert got["split_after_as_of"] == 2.0 and got["split_since_share_date"] == 1.0


def test_a_reverse_split_after_the_as_of_date_makes_the_engine_too_high():
    got = market_cap.correction(SHARES, AS_OF, [(date(2023, 1, 9), 0.1)], raw_close=3.0, engine_close=30.0)

    assert got["k"] == pytest.approx(0.1)


def test_a_split_between_the_share_count_and_the_as_of_date_scales_the_count():
    # 2-for-1 on 16 May 2022: the count (31 March) is pre-split, the price on 1 June is post-split.
    got = market_cap.correction(SHARES, AS_OF, [(date(2022, 5, 16), 2.0)], raw_close=50.0, engine_close=50.0)

    assert got["k"] == pytest.approx(2.0)
    assert got["split_since_share_date"] == 2.0 and got["split_after_as_of"] == 1.0


def test_a_split_before_the_share_count_needs_nothing():
    got = market_cap.correction(SHARES, AS_OF, [(date(2022, 2, 1), 2.0)], raw_close=50.0, engine_close=50.0)

    assert got["k"] == 1.0 and got["split_since_share_date"] == 1.0


def test_the_share_counts_date_can_be_its_filing_date_instead_of_its_period_end():
    # Split on 20 April: after the period end (31 March), before the filing (5 May).
    events = [(date(2022, 4, 20), 2.0)]

    by_end = market_cap.correction(SHARES, AS_OF, events, raw_close=50.0, engine_close=50.0)
    by_filed = market_cap.correction(SHARES, AS_OF, events, raw_close=50.0, engine_close=50.0, share_date="filed")

    assert by_end["k"] == pytest.approx(2.0) and by_filed["k"] == 1.0


def test_both_kinds_of_split_multiply():
    events = [(date(2022, 5, 16), 2.0), (date(2022, 7, 15), 3.0)]

    got = market_cap.correction(SHARES, AS_OF, events, raw_close=150.0, engine_close=50.0)

    assert got["k"] == pytest.approx(6.0)


def test_the_share_count_is_the_one_the_engine_uses():
    from engine import screener_history

    got = market_cap.correction(SHARES, AS_OF, [], raw_close=50.0, engine_close=50.0)

    assert got["shares"] == screener_history._latest_value(SHARES, AS_OF)


def test_no_correction_without_a_share_count_or_a_price():
    assert market_cap.correction([], AS_OF, [], raw_close=50.0, engine_close=50.0) is None
    assert market_cap.correction(SHARES, date(2022, 1, 1), [], raw_close=50.0, engine_close=50.0) is None
    assert market_cap.correction(SHARES, AS_OF, [], raw_close=None, engine_close=50.0) is None
    assert market_cap.correction(SHARES, AS_OF, [], raw_close=50.0, engine_close=None) is None


def test_scaling_touches_the_three_ratios_that_use_market_cap_and_nothing_else():
    metrics = {"peTTM": 20.0, "pbAnnual": 4.0, "psTTM": 5.0, "roeTTM": 18.0, "epsGrowthTTMYoy": 7.0}

    assert market_cap.scale(metrics, 2.0) == {"peTTM": 40.0, "pbAnnual": 8.0, "psTTM": 10.0,
                                              "roeTTM": 18.0, "epsGrowthTTMYoy": 7.0}
    assert metrics["peTTM"] == 20.0                                   # the input is left alone
    assert market_cap.scale({"roeTTM": 18.0}, 2.0) == {"roeTTM": 18.0}
