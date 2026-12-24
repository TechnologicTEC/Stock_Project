"""
The red team's comparison and its sample (research/reviews/market_caps/compare.py, sample.py): the rule of each, on
rows made here. No file of data is read.
"""
from __future__ import annotations

import math
import random
from datetime import date

import pandas as pd

from research.reviews.market_caps import compare as C
from research.reviews.market_caps import sample as S


def own_row(key, market_cap, close=10.0, shares=1e8, count_on=date(2020, 1, 25), unchecked=None):
    return {"date": date(2020, 2, 28), "key": key, "close": close, "price_day": date(2020, 2, 28), "shares": shares, "count_on": count_on,
            "count_filed": date(2020, 2, 1), "count_accn": "a", "split_factor": 1.0,
            "count_source": "cover", "how": "newest", "why": None, "unchecked": market_cap if unchecked is None else unchecked, "market_cap": market_cap}


def lab_row(key, market_cap, close=10.0, shares=1e8, count_on=date(2020, 1, 25), unchecked=None):
    return {"date": date(2020, 2, 28), "ticker": key, "cik": "1", "close": close, "price_day": date(2020, 2, 28), "market_cap": market_cap,
            "market_cap_unchecked": market_cap if unchecked is None else unchecked, "shares": shares, "share_count_source": "cover",
            "share_count_how": "newest", "share_count_on": count_on, "no_market_cap_why": None}


def test_each_member_month_gets_its_kind_and_its_parts():
    own = pd.DataFrame([own_row("A", 1e9), own_row("B", 1.5e9, shares=1.5e8), own_row("C", None, unchecked=1e7), own_row("D", 1e9, close=10.5)])
    lab = pd.DataFrame([lab_row("A", 1e9), lab_row("B", 1e9), lab_row("C", None, unchecked=1e7), lab_row("D", 1e9, count_on=date(2020, 1, 24))])
    both = C.compared(own, lab).set_index("key")
    assert both["kind"].to_dict() == {"A": "agree", "B": "2% to 2 times", "C": "agree: both none", "D": "agree"}
    assert both.loc["C", "kind_unchecked"] == "agree"
    assert both["shares_are"].to_dict() == {"A": C.SAME, "B": C.OTHER, "C": C.SAME, "D": C.SAME}
    assert both.loc["D", "close_is"] == C.OTHER and both.loc["A", "close_is"] == C.SAME
    assert both.loc["D", "count_day_is"] == C.OTHER and both.loc["A", "count_day_is"] == C.SAME


def test_a_member_month_on_one_side_only_stops_the_comparison():
    own = pd.DataFrame([own_row("A", 1e9)])
    lab = pd.DataFrame([lab_row("A", 1e9), lab_row("B", 1e9)])
    try:
        C.compared(own, lab)
    except ValueError as error:
        assert "same member months" in str(error)
    else:
        raise AssertionError("a member month the red team's table lacks was let through")


def test_the_summary_counts_every_month_and_the_window_apart():
    own = pd.DataFrame([own_row("A", 1e9), own_row("B", 1.5e9)])
    lab = pd.DataFrame([lab_row("A", 1e9), lab_row("B", 1e9)])
    late = {"date": date(2025, 1, 31)}
    own = pd.concat([own, pd.DataFrame([{**own_row("A", 3e9), **late}])], ignore_index=True)
    lab = pd.concat([lab, pd.DataFrame([{**lab_row("A", 1e9), **late}])], ignore_index=True)
    out = C.summary(C.compared(own, lab))
    assert out["every month"]["market_cap"] == {"agree": 1, "2% to 2 times": 1, "over 2 times": 1}
    assert out["in the test window"]["market_cap"] == {"agree": 1, "2% to 2 times": 1}
    assert out["differences"]["over 2 times"]["member_months"] == 1 and out["differences"]["over 2 times"]["in_the_test_window"] == 0
    assert out["differences"]["2% to 2 times"]["what_the_sides_say"][0]["rows_to_read"][0]["key"] == "B"


# --- the sample ------------------------------------------------------------------------------------------------------

def test_the_draw_is_by_the_seed_after_sorting():
    rows = [{"date": date(2020, 1, 31), "ticker": name} for name in "EDCBA"]
    first = S.drawn(rows, random.Random(S.SEED), 2)
    again = S.drawn(list(reversed(rows)), random.Random(S.SEED), 2)
    assert first == again and len(first) == 2
    assert first == random.Random(S.SEED).sample(sorted(rows, key=lambda row: row["ticker"]), 2)


def test_a_jump_is_what_neither_the_price_nor_a_split_explains():
    days = [date(2020, 1, 31), date(2020, 2, 28), date(2020, 3, 31), date(2020, 4, 30)]
    rows = [{"date": days[0], "ticker": "A", "close": 100.0, "market_cap": 1e9},
            {"date": days[1], "ticker": "A", "close": 110.0, "market_cap": 1.1e9},          # the price alone
            {"date": days[2], "ticker": "A", "close": 55.0, "market_cap": 1.1e9},           # a two for one: the count doubles
            {"date": days[3], "ticker": "A", "close": 55.0, "market_cap": 3.3e9},           # the count triples: a jump
            {"date": days[0], "ticker": "B", "close": 10.0, "market_cap": 1e9},
            {"date": days[2], "ticker": "B", "close": 10.0, "market_cap": 9e9},             # not two months in a row
            {"date": days[3], "ticker": "B", "close": 10.0, "market_cap": None}]
    found = S.jumps(rows, days, lambda key, earlier, later: 2.0 if (key, later) == ("A", days[2]) else 1.0)
    assert [(jump["now"]["ticker"], jump["now"]["date"]) for jump in found] == [("A", days[3]), ("A", days[1]), ("A", days[2])]
    assert math.isclose(found[0]["size"], math.log(3)) and abs(found[1]["size"]) < 1e-12 and abs(found[2]["size"]) < 1e-12


def test_the_largest_jumps_at_most_two_for_one_key():
    found = [{"index": "sp500", "size": size, "now": {"ticker": key, "date": date(2020, 1, at)}}
             for at, (key, size) in enumerate([("A", 9.0), ("A", 8.0), ("A", 7.0), ("B", 6.0), ("C", 5.0)], start=1)]
    assert [(jump["now"]["ticker"], jump["size"]) for jump in S.largest(found, 4, 2)] == [("A", 9.0), ("A", 8.0), ("B", 6.0), ("C", 5.0)]
