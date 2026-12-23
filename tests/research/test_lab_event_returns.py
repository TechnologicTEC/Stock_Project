"""
Total returns built from the closes as traded plus events (plan task 2.17,
added by the owner on 4 Dec 2026).

Why: a fully adjusted close depends on the day it is asked for. Every later
dividend rescales it and rounds it to a cent again, so two pulls two days
apart gave different adjusted closes for the same day. The closes as traded
and the events (a dividend, a split, a spin-off) do not change from one pull
to the next. For the one-time 2016-2021 test these returns are a DATA CHECK
beside the adjusted series it is registered on, not a second result.
"""
from __future__ import annotations

from datetime import date

import pandas as pd
import pytest

from research.lab import event_returns


def _day(text: str) -> date:
    return date.fromisoformat(text)


def _raw(pairs) -> pd.Series:
    return pd.Series([close for _, close in pairs], index=[_day(day) for day, _ in pairs], dtype="float64")


DAYS = ["2023-01-03", "2023-01-04", "2023-01-05", "2023-01-06", "2023-01-09"]
FLAT = _raw(list(zip(DAYS, [100.0, 101.0, 102.0, 103.0, 104.0])))


def test_a_name_with_no_event_has_its_raw_price_change():
    got = event_returns.total_return(FLAT, _day("2023-01-03"), _day("2023-01-09"))

    assert got == pytest.approx(4.0)


def test_a_cash_dividend_is_reinvested_at_the_close_before_it_went_ex():
    # 1.02 a share goes ex on 5 January; the close before is 101. The adjusted-series convention: every
    # earlier close is scaled by 1 - 1.02 / 101, so the holder's stake grows by 1 / (1 - 1.02 / 101).
    got = event_returns.total_return(FLAT, _day("2023-01-03"), _day("2023-01-09"), dividends=[(_day("2023-01-05"), 1.02)])

    assert got == pytest.approx((104.0 / 100.0 / (1 - 1.02 / 101.0) - 1) * 100)


def test_a_return_is_the_same_whether_or_not_a_later_dividend_has_gone_ex():
    # The whole point of building from events: what happens after the hold cannot move the number.
    now = event_returns.total_return(FLAT, _day("2023-01-03"), _day("2023-01-05"), dividends=[(_day("2023-01-04"), 0.5)])
    later = event_returns.total_return(FLAT, _day("2023-01-03"), _day("2023-01-05"),
                                       dividends=[(_day("2023-01-04"), 0.5), (_day("2023-01-09"), 3.0)],
                                       splits=[(_day("2023-01-06"), 2.0)])

    assert now == later


def test_an_event_on_the_entry_day_itself_belongs_to_the_holder_before_not_to_this_hold():
    got = event_returns.total_return(FLAT, _day("2023-01-04"), _day("2023-01-09"), dividends=[(_day("2023-01-04"), 5.0)])

    assert got == pytest.approx((104.0 / 101.0 - 1) * 100)


def test_a_split_multiplies_the_shares_held():
    raw = _raw(list(zip(DAYS, [100.0, 102.0, 51.5, 52.0, 53.0])))           # two for one on 5 January

    got = event_returns.total_return(raw, _day("2023-01-03"), _day("2023-01-09"), splits=[(_day("2023-01-05"), 2.0)])

    assert got == pytest.approx((2 * 53.0 / 100.0 - 1) * 100)


def test_a_dividend_and_a_split_on_one_day():
    # Silgan, 30 May 2017: two for one, and 0.09 a share going ex the same day. The rate is a share AS IT
    # TRADES ON THE EX-DAY, the new share: against the close before on the new basis, 62.79 / 2.
    raw = _raw([("2017-05-26", 62.79), ("2017-05-30", 31.47), ("2017-05-31", 31.60)])

    got = event_returns.total_return(raw, _day("2017-05-26"), _day("2017-05-31"), dividends=[(_day("2017-05-30"), 0.09)],
                                     splits=[(_day("2017-05-30"), 2.0)])

    assert got == pytest.approx((2 * 31.60 / 62.79 / (1 - 0.09 / (62.79 / 2)) - 1) * 100)


def test_a_spin_off_counts_what_was_handed_out():
    # Community Health, 2 May 2016: 19.08 before, 15.74 after, with a quarter of a Quorum share at 13.08 for
    # each share. The engine's factor is 15.74 / (15.74 + 0.25 x 13.08) = 0.8280: the day was no crash.
    raw = _raw([("2016-04-29", 19.08), ("2016-05-02", 15.74), ("2016-05-03", 15.50)])
    factor = 15.74 / (15.74 + 0.25 * 13.08)

    got = event_returns.total_return(raw, _day("2016-04-29"), _day("2016-05-03"), spin_offs=[(_day("2016-05-02"), factor)])

    assert got == pytest.approx((15.50 / factor / 19.08 - 1) * 100)
    assert event_returns.total_return(raw, _day("2016-04-29"), _day("2016-05-02"), spin_offs=[(_day("2016-05-02"), factor)]) == pytest.approx(
        ((15.74 + 0.25 * 13.08) / 19.08 - 1) * 100)


def test_a_day_with_no_bar_at_either_end_is_no_return_and_so_is_a_close_of_zero():
    assert event_returns.total_return(FLAT, _day("2023-01-02"), _day("2023-01-09")) is None
    assert event_returns.total_return(FLAT, _day("2023-01-03"), _day("2023-01-10")) is None
    assert event_returns.total_return(_raw([("2023-01-03", 0.0), ("2023-01-04", 5.0)]), _day("2023-01-03"), _day("2023-01-04")) is None


def test_an_event_on_a_day_with_no_bar_inside_the_hold_is_an_error_not_a_silence():
    with pytest.raises(ValueError, match="2023-01-07"):
        event_returns.total_return(FLAT, _day("2023-01-03"), _day("2023-01-09"), dividends=[(_day("2023-01-07"), 1.0)])


# --- which events a name has -------------------------------------------------------------------------------

FIXES = [{"day": _day("2016-05-02"), "price_series": "spin-off factor", "list_factor": 0.25, "count_scaling": None, "why": ""},
         {"day": _day("2016-07-05"), "price_series": "as is", "list_factor": 1.3191, "count_scaling": None, "why": ""},
         {"day": _day("2016-08-01"), "price_series": "remove", "list_factor": 0.5, "count_scaling": None, "why": ""},
         {"day": _day("2017-01-04"), "price_series": "split 1/3 and spin-off factor", "list_factor": 0.4873, "count_scaling": 1 / 3, "why": ""},
         {"day": _day("2020-03-02"), "price_series": "no return across", "list_factor": 0.8824, "count_scaling": None, "why": ""}]


def test_a_spin_off_days_factor_is_the_engines_where_it_was_pulled_and_alpacas_own_where_the_row_is_left_as_is():
    got = event_returns.spin_off_factors(FIXES, engine={_day("2016-05-02"): 0.828, _day("2017-01-04"): 0.693})

    assert got == {"factors": [(_day("2016-05-02"), 0.828), (_day("2016-07-05"), pytest.approx(1 / 1.3191)), (_day("2017-01-04"), 0.693)],
                   "from_alpacas_own_series": [_day("2016-07-05")]}
    # "remove" (no first close passed the check, or a data error) puts nothing in; "no return across" is a cut


def test_a_spin_off_in_no_list_is_an_event_too_the_engines_factor_or_alpacas_own_step():
    """10 Dec 2026: Varex's and DT Midstream's days take the engine's factor; Technip Energies' keeps Alpaca's own."""
    no_list = [{"day": _day("2017-01-30"), "price_series": "spin-off factor", "the_series_step": 1.1402},
               {"day": _day("2021-02-16"), "price_series": "as is", "the_series_step": 1.4279}]

    got = event_returns.spin_off_factors([], engine={_day("2017-01-30"): 0.8767}, no_list=no_list)

    assert got == {"factors": [(_day("2017-01-30"), 0.8767), (_day("2021-02-16"), pytest.approx(1 / 1.4279))],
                   "from_alpacas_own_series": [_day("2021-02-16")]}
    with pytest.raises(ValueError, match="2017-01-30"):
        event_returns.spin_off_factors([], engine={}, no_list=no_list)
    both = event_returns.spin_off_factors(FIXES, engine={_day("2016-05-02"): 0.828, _day("2017-01-04"): 0.693, _day("2017-01-30"): 0.8767}, no_list=no_list)
    assert [day for day, _ in both["factors"]] == sorted(day for day, _ in both["factors"]) and len(both["factors"]) == 5


def test_a_spin_off_ruled_to_get_the_engines_factor_with_none_pulled_is_an_error():
    with pytest.raises(ValueError, match="2016-05-02"):
        event_returns.spin_off_factors(FIXES, engine={})


def test_dividends_are_read_by_symbol_from_alpacas_saved_list():
    rows = [{"symbol": "A", "ex_date": "2016-04-01", "rate": 0.115}, {"symbol": "A", "ex_date": "2016-06-30", "rate": 0.115},
            {"symbol": "B", "ex_date": "2016-04-01", "rate": 1.0}, {"symbol": "A", "ex_date": "2016-04-01", "rate": 0.5}]

    got = event_returns.dividends_by_symbol(rows)

    assert got["A"] == [(_day("2016-04-01"), pytest.approx(0.615)), (_day("2016-06-30"), 0.115)]     # two on one day add up
    assert got["B"] == [(_day("2016-04-01"), 1.0)]


def test_one_dividend_the_list_holds_twice_is_counted_once_where_it_is_ruled_so():
    """The owner, 8 Dec 2026: "where Alpaca's list holds one dividend twice, take it out once." Aimco's special
    dividend of 3 November 2020 is in the list under two CUSIPs. Two DIFFERENT dividends of one day still add up."""
    rows = [{"symbol": "AIV", "ex_date": "2020-11-03", "rate": 8.2}, {"symbol": "AIV", "ex_date": "2020-11-03", "rate": 8.2},
            {"symbol": "AIV", "ex_date": "2020-08-13", "rate": 0.41}, {"symbol": "AIV", "ex_date": "2020-08-13", "rate": 0.41},
            {"symbol": "CBRL", "ex_date": "2017-07-12", "rate": 1.2}, {"symbol": "CBRL", "ex_date": "2017-07-12", "rate": 3.5}]

    got = event_returns.dividends_by_symbol(rows, counted_once={("AIV", _day("2020-11-03"))})

    assert got["AIV"] == [(_day("2020-08-13"), pytest.approx(0.82)), (_day("2020-11-03"), 8.2)]      # only the day ruled
    assert got["CBRL"] == [(_day("2017-07-12"), pytest.approx(4.7))]


def test_a_day_ruled_counted_once_whose_rows_do_not_hold_one_rate_is_an_error():
    rows = [{"symbol": "AIV", "ex_date": "2020-11-03", "rate": 8.2}, {"symbol": "AIV", "ex_date": "2020-11-03", "rate": 0.82}]

    with pytest.raises(ValueError, match="AIV 2020-11-03"):
        event_returns.dividends_by_symbol(rows, counted_once={("AIV", _day("2020-11-03"))})
