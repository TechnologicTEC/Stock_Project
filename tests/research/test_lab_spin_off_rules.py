"""
The owner's rules of 8 Dec 2026 for the close a spin-off's factor is worked out
from (registry phase-1.yaml, decisions_added_8_dec_2026_evening).

BARS BEFORE THE LISTED DAY: "Bars up to 10 trading days before the listed day
are taken as trading in the shares before issue and ignored. The listed day's
close is used if it passes the identity rule."

A COMPANY THAT ALREADY TRADES IS HANDED OUT: "its close on the distribution
day times the cited shares per parent share"; the identity rule applies to
that company's bar.

A GAP TOO BIG TO TAKE ON TRUST: "a 5.5% gap is too big to take on trust".
"""
from __future__ import annotations

from datetime import date

import pandas as pd
import pytest

from research.lab import spin_off_rules as rules

MARKET = list(pd.bdate_range("2019-03-01", "2019-04-30").date)        # weekdays stand in for the market's days
LISTED = date(2019, 4, 2)


def _rows(days, close=50.0, volume=1000.0):
    return [[day.isoformat(), close, volume, close] for day in days]


def _days(first: str, last: str) -> list[date]:
    return [day for day in MARKET if date.fromisoformat(first) <= day <= date.fromisoformat(last)]


# --- bars before the listed day ---------------------------------------------------------------------------------

def test_bars_up_to_twenty_trading_days_before_the_listed_day_are_trading_before_issue():
    """The owner, 8 Dec 2026, that night: "The limit for bars with volume is 20 trading days." (10 until then.)"""
    days = _days("2019-03-26", "2019-04-09")                               # five trading days before 2 April, as DOW's answer has

    got = rules.early_bars(days, LISTED, MARKET)

    assert got == {"bars_before_the_listed_day": 5, "first_bar": date(2019, 3, 26), "trading_days_before_the_listed_day": 5,
                   "within": True, "most": 20}


def test_a_bar_exactly_twenty_trading_days_before_is_inside_and_one_twenty_one_before_is_not():
    twenty, twenty_one = date(2019, 3, 5), date(2019, 3, 4)                # 2 April is the 20th and the 21st trading day after them

    assert rules.early_bars([twenty, LISTED], LISTED, MARKET)["within"] is True
    assert rules.early_bars([twenty, LISTED], LISTED, MARKET)["trading_days_before_the_listed_day"] == 20
    got = rules.early_bars([twenty_one, LISTED], LISTED, MARKET)
    assert got["within"] is False and got["trading_days_before_the_listed_day"] == 21


def test_with_no_bar_before_the_listed_day_there_is_nothing_to_ignore():
    got = rules.early_bars(_days("2019-04-02", "2019-04-09"), LISTED, MARKET)

    assert got["bars_before_the_listed_day"] == 0 and got["trading_days_before_the_listed_day"] == 0 and got["within"] is True


def test_a_bar_on_a_day_the_market_did_not_trade_is_an_error_not_a_guess():
    with pytest.raises(ValueError, match="2019-03-30"):
        rules.early_bars([date(2019, 3, 30), LISTED], LISTED, MARKET)       # a Saturday


# --- two answers, one series --------------------------------------------------------------------------------------

def test_two_answers_are_one_series_when_they_hold_the_same_bars_on_the_days_they_share():
    first = _rows(_days("2019-03-26", "2019-04-09"))
    second = _rows(_days("2019-03-04", "2019-04-16"))                      # asked over a longer window

    got = rules.one_series(first, second)

    assert got == {"one_series": True, "days_compared": 11, "from": "2019-03-26", "to": "2019-04-09", "differ": []}


def test_a_close_or_a_volume_that_differs_on_a_shared_day_is_not_one_series():
    first = _rows(_days("2019-03-26", "2019-04-09"))
    other_close = [row if row[0] != "2019-04-02" else [row[0], 51.0, row[2], row[3]] for row in _rows(_days("2019-03-04", "2019-04-16"))]
    other_volume = [row if row[0] != "2019-04-02" else [row[0], row[1], 7.0, row[3]] for row in _rows(_days("2019-03-04", "2019-04-16"))]

    assert rules.one_series(first, other_close)["one_series"] is False and rules.one_series(first, other_close)["differ"] == ["2019-04-02"]
    assert rules.one_series(first, other_volume)["differ"] == ["2019-04-02"]


def test_a_day_one_answer_holds_and_the_other_lacks_inside_the_shared_span_is_not_one_series():
    first = _rows(_days("2019-03-26", "2019-04-09"))
    second = [row for row in _rows(_days("2019-03-04", "2019-04-16")) if row[0] != "2019-03-28"]

    got = rules.one_series(first, second)

    assert got["one_series"] is False and got["differ"] == ["2019-03-28"]


def test_an_empty_answer_or_no_shared_day_is_not_one_series():
    assert rules.one_series([], _rows(_days("2019-03-26", "2019-04-09")))["one_series"] is False
    assert rules.one_series(_rows(_days("2019-03-04", "2019-03-08")), _rows(_days("2019-04-01", "2019-04-09")))["one_series"] is False


# --- the bar on the day ---------------------------------------------------------------------------------------------

def test_the_bar_on_a_day_gives_its_close_its_volume_and_its_open_or_nothing():
    rows = [["2019-04-01", 49.0, 0.0, 49.5], ["2019-04-02", 53.5, 14000000.0, 52.75]]

    assert rules.bar_on(rows, LISTED) == {"close": 53.5, "volume": 14000000.0, "open": 52.75, "traded": True}
    assert rules.bar_on(rows, date(2019, 4, 1))["traded"] is False          # a bar with no volume is not trading
    assert rules.bar_on(rows, date(2019, 4, 3)) is None
    assert rules.bar_on([["2019-04-02", 53.5, 100.0]], LISTED)["open"] is None   # a saved answer that holds no open


# --- a gap too big to take on trust ----------------------------------------------------------------------------------

def test_the_gap_is_how_far_the_engines_factor_times_the_listed_factor_is_from_one():
    assert rules.gap(0.7443, 1.417) == pytest.approx(0.0547, abs=1e-4)     # PKY
    assert rules.gap(0.9891, 1.011) == pytest.approx(0.0, abs=1e-3)


@pytest.mark.parametrize("the_gap, trusted", [(0.0292, True), (0.0544, True), (0.0546, False), (0.055, False), (0.0858, False), (None, False)])
def test_a_gap_of_five_and_a_half_percent_or_more_is_not_taken_on_trust(the_gap, trusted):
    """His figure was PKY's gap to one decimal place of a percent (1.0546: "a 5.5% gap"), so a gap is read the
    same way: 5.46% is 5.5% and is not taken on trust; 5.44% is 5.4% and is."""
    assert rules.taken_on_trust(the_gap) is trusted


# --- does the series' own factor use the new company's open? (the owner, 8 Dec 2026, that night) --------------------------------

def test_the_price_the_series_factor_implies_is_what_it_takes_off_the_parents_close_the_day_before_for_one_new_share():
    # a parent at 100 the day before; the series multiplies the closes before the day by 0.9; 0.4 of a new share a parent share
    assert rules.implied_price(100.0, 0.9, 0.4) == pytest.approx(25.0)
    with pytest.raises(ValueError):
        rules.implied_price(100.0, 1.0, 0.4)                                        # a factor of one hands nothing out
    with pytest.raises(ValueError):
        rules.implied_price(100.0, 0.9, 0.0)


def test_the_rounding_of_a_step_measured_from_four_closes_is_half_a_cent_on_each():
    assert rules.step_rounding(100.0, 50.0, 100.0, 50.0) == pytest.approx(0.005 * (0.01 + 0.02 + 0.01 + 0.02))


def test_the_implied_price_reads_as_the_open_when_it_is_within_one_percent_of_it_and_nearer_it_than_the_close():
    got = rules.reads_as_the_open(25.0, open_=25.1, close=23.9)

    assert got["reads"] == "the open" and got["off_the_open"] == pytest.approx(0.004, abs=1e-4)
    assert got["off_the_close"] == pytest.approx(0.044, abs=1e-3) and got["line"] == pytest.approx(0.01)


def test_it_does_not_read_as_the_open_when_it_is_further_than_the_line_or_nearer_the_close():
    assert rules.reads_as_the_open(25.0, open_=25.8, close=23.0)["reads"] == "not the open"        # 3.2% off the open
    assert rules.reads_as_the_open(25.0, open_=26.0, close=25.2)["reads"] == "not the open"        # nearer the close


def test_an_open_and_a_close_too_near_each_other_cannot_be_told_apart():
    assert rules.reads_as_the_open(25.0, open_=25.05, close=25.3)["reads"] == "too close to tell"  # 1% apart: under twice the line


def test_a_step_whose_rounding_alone_is_over_one_percent_of_the_implied_price_is_too_small_to_tell():
    got = rules.reads_as_the_open(25.0, open_=25.1, close=23.9, rounding=0.012)

    assert got["reads"] == "too small to tell" and got["line"] == pytest.approx(0.022)


def test_rounding_under_one_percent_widens_the_line_and_no_open_or_close_reads_as_nothing():
    assert rules.reads_as_the_open(25.0, open_=25.4, close=23.0, rounding=0.008)["reads"] == "the open"   # 1.6% off, the line is 1.8%
    assert rules.reads_as_the_open(25.0, open_=None, close=23.0)["reads"] == "no open"


# --- a new listing with bars before the day -----------------------------------------------------------------------------

def test_a_new_listings_close_on_the_listed_day_is_used_when_its_early_bars_are_within_the_limit_and_the_two_answers_agree():
    first = _rows(_days("2019-03-26", "2019-04-09"))
    second = _rows(_days("2019-03-26", "2019-04-16"))                      # the longer window shows nothing earlier

    got = rules.a_new_listing(first, second, LISTED, MARKET)

    assert got["passes"] is True and got["close_on_the_day"] == 50.0 and got["why_not"] == []
    assert got["early"]["bars_before_the_listed_day"] == 5 and got["two_answers"]["one_series"] is True


def test_a_bar_with_no_volume_never_counts_however_far_before_the_listed_day():
    """The owner, 8 Dec 2026, that night: "Bars with no volume never count (the padded-bar rule)." Dow's answer holds a
    bar on every one of the 21 trading days before its listed day, none with volume."""
    first = _rows(_days("2019-03-26", "2019-04-09"))
    padded = _rows(_days("2019-03-01", "2019-04-01"), volume=0.0) + _rows(_days("2019-04-02", "2019-04-16"))
    first_padded = [row if row[0] >= "2019-04-02" else [row[0], row[1], 0.0, row[3]] for row in first]

    got = rules.a_new_listing(first_padded, padded, LISTED, MARKET)

    assert got["passes"] is True and got["close_on_the_day"] == 50.0
    assert got["early"]["bars_before_the_listed_day"] == 0 and got["early"]["trading_days_before_the_listed_day"] == 0
    assert got["early"]["bars_with_no_volume_before_the_listed_day"] == 22          # counted, and they decide nothing


def test_bars_with_volume_fifteen_trading_days_before_pass_and_the_padded_one_before_them_is_not_counted():
    """Brighthouse: bars from 15 trading days before its listed day, the first of them with no volume."""
    days = _days("2019-03-12", "2019-04-16")                                        # 12 March is 15 trading days before 2 April
    rows = [row if row[0] != "2019-03-12" else [row[0], row[1], 0.0, row[3]] for row in _rows(days)]

    got = rules.a_new_listing(rows, rows, LISTED, MARKET)

    assert got["passes"] is True
    assert got["early"]["bars_before_the_listed_day"] == 14 and got["early"]["trading_days_before_the_listed_day"] == 14
    assert got["early"]["bars_with_no_volume_before_the_listed_day"] == 1


def test_a_new_listing_fails_on_an_earlier_bar_on_no_volume_on_the_day_and_on_two_answers_that_differ():
    first = _rows(_days("2019-03-26", "2019-04-09"))
    too_early = _rows(_days("2019-03-04", "2019-04-16"))                            # a bar with volume 21 trading days before
    assert rules.a_new_listing(first, too_early, LISTED, MARKET)["why_not"] == ["a bar with volume more than 20 trading days before the listed day"]

    no_volume = [row if row[0] != "2019-04-02" else [row[0], row[1], 0.0, row[3]] for row in first]
    got = rules.a_new_listing(no_volume, no_volume, LISTED, MARKET)
    assert got["passes"] is False and "no traded bar on the listed day" in got["why_not"] and got["close_on_the_day"] is None

    other = [row if row[0] != "2019-04-03" else [row[0], 99.0, row[2], row[3]] for row in _rows(_days("2019-03-26", "2019-04-16"))]
    assert rules.a_new_listing(first, other, LISTED, MARKET)["why_not"] == ["the two answers are not one series"]


def test_from_2021_a_new_listing_is_the_companys_own_by_secs_dated_lists_in_the_place_of_a_second_answer():
    """DT Midstream, 1 July 2021: from 2021 SEC's dated ticker lists stand in the second answer's place, as they
    do for a company that already trades."""
    first = _rows(_days("2019-03-26", "2019-04-09"))
    lists = {"ciks": {"0001842022": 3}, "copies_in_span": 3}

    got = rules.a_new_listing(first, None, LISTED, MARKET, sec_lists=lists, number="0001842022")
    another = rules.a_new_listing(first, None, LISTED, MARKET, sec_lists={"ciks": {"0000000009": 3}, "copies_in_span": 3}, number="0001842022")

    assert got["passes"] is True and got["close_on_the_day"] == 50.0
    assert got["identity"] == "SEC's dated lists carry 0001842022 under the symbol (3 of 3 copies)" and got["two_answers"] is None
    assert another["passes"] is False
    assert another["why_not"] == ["SEC's dated lists do not carry its number, and only its number, under the symbol"]


def test_a_new_listing_with_no_second_answer_and_no_dated_list_has_no_close():
    first = _rows(_days("2019-03-26", "2019-04-09"))

    got = rules.a_new_listing(first, None, LISTED, MARKET)

    assert got["passes"] is False and got["why_not"] == ["no second answer, and no dated SEC list for the day"]


# --- a company that already trades ----------------------------------------------------------------------------------------

def test_a_company_that_already_trades_gives_its_close_on_the_day_when_it_traded_and_the_two_answers_agree():
    first = _rows(_days("2019-03-04", "2019-04-09"), close=22.0)
    second = _rows(_days("2019-03-04", "2019-04-16"), close=22.0)

    got = rules.already_trades(first, second, LISTED)

    assert got["passes"] is True and got["close_on_the_day"] == 22.0 and got["identity"] == "two answers, one series"


def test_before_2021_a_company_that_already_trades_needs_the_second_answer():
    first = _rows(_days("2019-03-04", "2019-04-09"))

    got = rules.already_trades(first, None, LISTED)

    assert got["passes"] is False and got["why_not"] == ["no second answer, and no dated SEC list for the day"]


def test_from_2021_secs_dated_lists_must_carry_the_companys_number_under_the_symbol():
    first = _rows(_days("2019-03-04", "2019-04-09"))

    carried = rules.already_trades(first, None, LISTED, sec_lists={"ciks": {"0001124610": 3}, "copies_in_span": 3}, number="0001124610")
    another = rules.already_trades(first, None, LISTED, sec_lists={"ciks": {"0000000009": 3}, "copies_in_span": 3}, number="0001124610")
    mixed = rules.already_trades(first, None, LISTED, sec_lists={"ciks": {"0001124610": 2, "0000000009": 1}, "copies_in_span": 3}, number="0001124610")
    absent = rules.already_trades(first, None, LISTED, sec_lists={"ciks": {}, "copies_in_span": 3}, number="0001124610")

    assert carried["passes"] is True and carried["identity"] == "SEC's dated lists carry 0001124610 under the symbol (3 of 3 copies)"
    for got in (another, mixed, absent):
        assert got["passes"] is False and got["why_not"] == ["SEC's dated lists do not carry its number, and only its number, under the symbol"]
