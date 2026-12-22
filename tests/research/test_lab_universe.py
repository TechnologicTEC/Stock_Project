"""
The universe table (plan task 2.12; PROGRAM.md Section 5): one row for each
index member each month, keyed on the SEC company number, with its sector,
market cap, dollar volume and a stale-price flag.

A price LEVEL on a day is read here. No price change and no return.
"""
from __future__ import annotations

from datetime import date, timedelta

import pytest

from research.lab import universe


def _bars(last_day: date, n: int, close: float = 10.0, volume: float = 1000.0) -> list[tuple]:
    """n daily bars ending on last_day (every calendar day, for simple arithmetic)."""
    return [(last_day - timedelta(days=n - 1 - i), close, volume) for i in range(n)]


def _count(on, value, filed):
    return {"on": date.fromisoformat(on), "filed": date.fromisoformat(filed), "value": float(value)}


# --- the price on the day ---------------------------------------------------------------------

def test_the_price_is_the_newest_own_bar_on_or_before_the_day():
    bars = [(date(2024, 5, 30), 64.0, 100.0), (date(2024, 5, 31), 65.76, 200.0), (date(2024, 6, 3), 66.5, 300.0)]

    got = universe.price_on(bars, date(2024, 5, 31))

    assert (got["price_day"], got["close"], got["price_stale"]) == (date(2024, 5, 31), 65.76, False)


def test_a_bar_after_the_day_is_never_used():
    got = universe.price_on([(date(2024, 6, 3), 66.5, 300.0)], date(2024, 5, 31))

    assert got == {"price_day": None, "close": None, "price_stale": None, "adv_dollar": None, "adv_days": 0}


def test_the_stale_rule_is_the_leaderboards_fourteen_days():
    from engine import screener

    assert universe.MAX_PRICE_AGE_DAYS == screener.MAX_PRICE_AGE_DAYS == 14
    bars = [(date(2024, 5, 1), 10.0, 100.0)]

    assert universe.price_on(bars, date(2024, 5, 15))["price_stale"] is False        # 14 days old
    assert universe.price_on(bars, date(2024, 5, 16))["price_stale"] is True         # 15


def test_dollar_volume_is_the_average_of_close_times_volume_over_the_last_21_traded_bars():
    bars = _bars(date(2024, 5, 31), 30, close=10.0, volume=1000.0)
    bars[-1] = (date(2024, 5, 31), 20.0, 2000.0)             # the last day: 40,000; the 20 before it: 10,000 each

    got = universe.price_on(bars, date(2024, 5, 31))

    assert got["adv_days"] == 21
    assert got["adv_dollar"] == pytest.approx((20 * 10_000 + 40_000) / 21)


def test_dollar_volume_over_fewer_bars_says_how_many():
    got = universe.price_on(_bars(date(2024, 5, 31), 5), date(2024, 5, 31))

    assert (got["adv_days"], got["adv_dollar"]) == (5, pytest.approx(10_000.0))


def test_a_stale_name_has_no_dollar_volume():
    got = universe.price_on(_bars(date(2024, 4, 30), 30), date(2024, 5, 31))

    assert got["price_stale"] is True and got["adv_dollar"] is None and got["close"] == 10.0


# --- one row ------------------------------------------------------------------------------------

from research.lab import market_cap, share_classes  # noqa: E402

WALMART_SPLITS = [(date(2024, 2, 26), 3.0)]
WALMART_SOURCES = {"cover page": [_count("2024-03-13", 8058048674, "2024-03-15")],
                   "engine tag": [_count("2012-01-31", 3418000000, "2012-03-27")]}
WALMART = dict(key="WMT", universe="sp500", month="2024-06", as_of=date(2024, 5, 31), cik="0000104169", sic="5331",
               industry="Retail-Variety Stores", counts=market_cap.accepted_counts(WALMART_SOURCES, WALMART_SPLITS),
               bars=_bars(date(2024, 5, 31), 30, close=65.76, volume=1_000_000.0), splits=WALMART_SPLITS)


def test_a_row_has_the_tables_columns():
    got = universe.row(**WALMART)

    assert list(got) == list(universe.COLUMNS)
    assert (got["date"], got["cik"], got["ticker"], got["universe"], got["in_universe"]) == (
        date(2024, 5, 31), "0000104169", "WMT", "sp500", True)
    assert (got["sector"], got["sic"], got["industry"]) == ("Retail / Consumer", "5331", "Retail-Variety Stores")
    assert got["market_cap"] == got["market_cap_unchecked"] == pytest.approx(65.76 * 8058048674)
    assert (got["share_count_source"], got["share_count_age_days"], got["no_market_cap_why"]) == ("cover page", 79, None)
    assert got["share_count_how"] == "the newest count, accepted"
    assert got["adv_dollar"] == pytest.approx(65.76 * 1_000_000.0) and got["price_stale"] is False


def test_the_market_cap_is_version_1_the_plausibility_check_included():
    # A close of one cent: 80 million dollars, under the $0.2 billion line.
    got = universe.row(**{**WALMART, "bars": _bars(date(2024, 5, 31), 30, close=0.01, volume=1_000_000.0)})

    assert got["market_cap"] is None and got["market_cap_unchecked"] == pytest.approx(0.01 * 8058048674)
    assert got["no_market_cap_why"] == "price x count is outside $0.2 billion to $20 trillion"
    assert got["shares"] == 8058048674 and got["share_count_source"] == "cover page"
    unchecked = universe.row(**{**WALMART, "bars": _bars(date(2024, 5, 31), 30, close=0.01, volume=1_000_000.0), "plausible": None})
    assert unchecked["market_cap"] == pytest.approx(0.01 * 8058048674) and unchecked["no_market_cap_why"] is None


def test_a_name_with_more_than_one_class_of_share_gets_its_rulings_count():
    count = {"value": 9_000_000_000.0, "on": date(2024, 3, 31), "filed": date(2024, 4, 30), "age_days": 61,
             "source": share_classes.AVERAGE, "split_since_the_count": 1.0}

    got = universe.row(**{**WALMART, "class_ruling": "average", "class_count": count})

    assert got["market_cap"] == pytest.approx(65.76 * 9_000_000_000) and got["share_count_source"] == share_classes.AVERAGE
    assert got["share_count_how"] == "the ruling for names with more than one class of share"
    assert universe.row(**{**WALMART, "class_ruling": "none"})["no_market_cap_why"] == share_classes.NO_MARKET_CAP


def test_a_name_with_no_company_number_keeps_its_row_and_says_what_is_missing():
    got = universe.row(**{**WALMART, "cik": None, "sic": None, "industry": None, "counts": None})

    assert got["cik"] is None and got["sector"] is None
    assert (got["market_cap"], got["no_market_cap_why"]) == (None, "no SEC company number or no facts file")
    assert got["close"] == 65.76                                   # the price is still there


def test_a_stale_price_gives_no_market_cap():
    got = universe.row(**{**WALMART, "bars": _bars(date(2024, 4, 30), 30, close=60.0)})

    assert got["price_stale"] is True
    assert (got["market_cap"], got["no_market_cap_why"]) == (None, "the price is over 14 days old")


def test_no_share_count_in_age_gives_no_market_cap_and_the_rules_reason():
    only_the_old_one = market_cap.accepted_counts({"cover page": [], "engine tag": WALMART_SOURCES["engine tag"]}, WALMART_SPLITS)
    got = universe.row(**{**WALMART, "counts": only_the_old_one})

    assert (got["market_cap"], got["no_market_cap_why"]) == (None, "the newest count is over 200 days old")


def test_an_industry_code_that_is_not_a_code_is_sector_unknown_not_general():
    got = universe.row(**{**WALMART, "sic": None})

    assert got["sector"] is None
