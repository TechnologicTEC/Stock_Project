"""WS-06, before anything is registered: the ideas' values, worked out by hand on made-up closes, and the counts made of them.
Nothing here reads a price file or a return."""
from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pandas as pd
import pytest

from research.workstreams.ws_06 import candidate_shapes as shapes


def _days(n: int, last: date) -> list[date]:
    """n weekdays ending on `last`."""
    out, day = [], last
    while len(out) < n:
        if day.weekday() < 5:
            out.append(day)
        day -= timedelta(days=1)
    return out[::-1]


def _closes(values, last=date(2020, 2, 28)) -> pd.Series:
    return pd.Series([float(v) for v in values], index=_days(len(values), last))


AS_OF = date(2020, 2, 28)


def test_the_month_before_is_read_from_month_end_to_month_end():
    closes = pd.Series([90.0, 100.0, 104.0, 110.0], index=[date(2020, 1, 30), date(2020, 1, 31), date(2020, 2, 3), AS_OF])

    assert shapes.values(closes, AS_OF, spy=None)["REV1M"] == pytest.approx(-0.10)


def test_a_name_with_no_close_before_the_month_has_no_reversal():
    closes = pd.Series([104.0, 110.0], index=[date(2020, 2, 3), AS_OF])

    assert np.isnan(shapes.values(closes, AS_OF, spy=None)["REV1M"])


def test_an_old_series_gives_nothing():
    closes = _closes(np.linspace(50, 60, 300), last=date(2020, 2, 13))              # 15 days before the as-of day
    assert all(np.isnan(value) for value in shapes.values(closes, AS_OF, spy=None).values())

    closes = _closes(np.linspace(50, 60, 300), last=date(2020, 2, 14))              # 14 days: kept
    assert shapes.values(closes, AS_OF, spy=None)["HIGH52"] == 1.0


def test_the_year_long_ideas_need_253_closes():
    rising = np.linspace(50, 100, 253)
    enough, short = shapes.values(_closes(rising), AS_OF, spy=None), shapes.values(_closes(rising[1:]), AS_OF, spy=None)

    for name in ("LOWVOL", "HIGH52", "STEADY", "MOM"):
        assert not np.isnan(enough[name]) and np.isnan(short[name]), name
    assert enough["STEADY"] == 1.0                                                  # every day of the window is up
    assert enough["MOM"] == pytest.approx(rising[-22] / rising[0] - 1)


def test_the_high_and_the_two_averages():
    values = [100.0] * 100 + [200.0] + [100.0] * 152
    got = shapes.values(_closes(values), AS_OF, spy=None)
    assert got["HIGH52"] == 0.5

    values = [100.0] * 203 + [120.0] * 50
    got = shapes.values(_closes(values), AS_OF, spy=None)
    assert got["GOLDEN"] == pytest.approx(120.0 / 105.0 - 1) and got["MAD"] == pytest.approx(120.0 / 105.0 - 1)


def test_rsi_macd_and_the_band_point_the_way_people_use_them():
    up, down = _closes(np.linspace(50, 100, 120)), _closes(np.linspace(100, 50, 120))
    assert shapes.values(up, AS_OF, spy=None)["RSI"] == pytest.approx(-100.0)        # overbought: a low value
    assert shapes.values(down, AS_OF, spy=None)["RSI"] == pytest.approx(0.0)         # oversold: the highest value

    turned_up = _closes([100.0] * 110 + [101.0, 103.0, 106.0, 110.0])
    got = shapes.values(turned_up, AS_OF, spy=None)
    assert got["MACD"] > 0 and got["BOLL"] < 0


def test_a_low_beta_name_scores_above_a_high_beta_one_and_the_rest_is_its_own():
    rng = np.random.default_rng(6)
    market = np.cumprod(1 + rng.normal(0, 0.01, 260)) * 300
    steps = market[1:] / market[:-1] - 1
    spy = _closes(market)
    twice, half = _closes(np.r_[50, 50 * np.cumprod(1 + 2 * steps)]), _closes(np.r_[50, 50 * np.cumprod(1 + 0.5 * steps)])

    assert shapes.values(twice, AS_OF, spy)["LOWBETA"] == pytest.approx(-2.0)
    assert shapes.values(half, AS_OF, spy)["LOWBETA"] == pytest.approx(-0.5)
    assert shapes.values(twice, AS_OF, spy)["LOWIVOL"] == pytest.approx(0.0, abs=1e-12)


def test_the_same_month_a_year_before():
    days = pd.bdate_range("2019-01-02", AS_OF)
    level = {(2019, 2): 100.0, (2019, 3): 107.0}                                     # the hold is March 2020: March 2019 is asked for
    closes = pd.Series([level.get((d.year, d.month), 107.0 if d >= pd.Timestamp("2019-03-01") else 95.0) for d in days], index=[d.date() for d in days])

    assert shapes.values(closes, AS_OF, spy=None)["SEASON"] == pytest.approx(0.07)


def test_residual_momentum_needs_37_month_ends():
    rng = np.random.default_rng(7)
    days = [d.date() for d in pd.bdate_range("2017-01-31", AS_OF)]                   # January 2017 to February 2020: 38 month ends
    spy = pd.Series(300 * np.cumprod(1 + rng.normal(0, 0.01, len(days))), index=days)
    own = pd.Series(50 * np.cumprod(1 + rng.normal(0, 0.01, len(days))), index=days)
    assert np.isfinite(shapes.values(own, AS_OF, spy)["RESMOM"])

    late = own[[d >= date(2017, 3, 1) for d in own.index]]                           # 36 month ends
    assert np.isnan(shapes.values(late, AS_OF, spy)["RESMOM"])


def test_within_an_industry_a_name_is_measured_against_the_others():
    frame = pd.DataFrame({"key": list("ABCDEF"), "group": ["X"] * 5 + ["Y"], "REV1M": [0.1, 0.0, 0.0, 0.0, 0.0, 0.3], "PAST6": [1.0, 2, 3, 4, 5, 9]})

    got = shapes.with_groups(frame).set_index("key")
    assert got.loc["A", "REVIND"] == pytest.approx(0.08)                             # less the mean of its five
    assert np.isnan(got.loc["F", "REVIND"]) and np.isnan(got.loc["F", "INDMOM"])     # a group under five names has none
    assert got.loc["A", "INDMOM"] == 3.0


def test_the_months_that_count_have_20_names():
    frame = pd.DataFrame({"month": ["2016-02"] * 19 + ["2016-03"] * 20, "REV1M": np.arange(39.0)})

    got = shapes.months_kept(frame, "REV1M", ["2016-01", "2016-02", "2016-03"])
    assert (got["months"], got["lost"], got["first_month"]) == (1, 2, "2016-03")


def test_two_ideas_that_rank_alike_are_named():
    frame = pd.DataFrame({"month": ["2016-02"] * 30, "A": np.arange(30.0), "B": np.arange(30.0) ** 3, "C": -np.arange(30.0)})

    got = shapes.alike(frame, ["A", "B", "C"])
    assert got["A"]["B"] == pytest.approx(1.0) and got["A"]["C"] == pytest.approx(-1.0)


def test_how_much_of_the_top_fifth_is_new():
    names = [f"N{i:02d}" for i in range(50)]
    first, second = dict(zip(names, range(50))), dict(zip(names, reversed(range(50))))
    frame = pd.DataFrame([{"month": m, "key": k, "A": float(v)} for m, vs in (("2016-02", first), ("2016-03", second)) for k, v in vs.items()])

    assert shapes.top_fifth_new(frame, "A") == 1.0
