"""Part A of the returns (26 Dec 2026): the arithmetic of what the lab carries, the other keys, the three ways and the opposite. Made-up figures only."""
from __future__ import annotations

import re
from datetime import date

import pandas as pd
import pytest

from research.workstreams.phase_2 import returns_carried as carried
from research.workstreams.phase_2 import returns_events as events
from research.workstreams.phase_2 import returns_indexes as indexes
from research.workstreams.phase_2 import returns_opposite as opposite
from research.workstreams.phase_2 import returns_same_company as same
from research.workstreams.phase_2 import returns_small_splits as small
from research.workstreams.phase_2 import returns_ways as ways


def d(text):
    return date.fromisoformat(text)


def stretch(closes, ends="the last", link=None):
    return {"closes": pd.Series({d(day): value for day, value in closes.items()}), "ends": ends, "link": link}


# --- what the lab carries on a day -------------------------------------------------------------------------------

def test_a_hand_out_the_series_does_not_carry_leaves_nothing_and_shows_a_fall():
    raw = {d("2020-01-02"): 100.0, d("2020-01-03"): 60.0}

    row = carried.rows_of(raw, [stretch({"2020-01-02": 100.0, "2020-01-03": 60.0})], {}, {})[0]

    assert row["carried"] == pytest.approx(1) and row["left"] == pytest.approx(1) and row["step"] == pytest.approx(0.6)


def test_a_hand_out_the_series_carries_is_what_is_left():
    raw = {d("2020-01-02"): 100.0, d("2020-01-03"): 60.0}

    row = carried.rows_of(raw, [stretch({"2020-01-02": 60.0, "2020-01-03": 60.0})], {}, {})[0]

    assert row["carried"] == pytest.approx(100 / 60) and row["left"] == pytest.approx(100 / 60)


def test_a_split_and_a_dividend_are_taken_out_of_what_is_left():
    """Two for one, and a dividend of 1 on a close of 100: the closes before are halved and brought down by a hundredth."""
    raw = {d("2020-01-02"): 100.0, d("2020-01-03"): 50.0}
    adjusted = stretch({"2020-01-02": 100.0 / 2 * 0.99, "2020-01-03": 50.0})

    row = carried.rows_of(raw, [adjusted], {d("2020-01-03"): 2.0}, {d("2020-01-03"): [1.0]})[0]

    assert row["left"] == pytest.approx(1) and row["dividend"] == 1.0 and row["step"] == pytest.approx(1.0)


def test_a_dividend_on_the_list_twice_and_carried_once_leaves_nothing():
    assert carried.nearest(100 / 98, [2.0, 2.0], 100.0) == (pytest.approx(100 / 98), 2.0)
    assert carried.nearest(100 / 96, [2.0, 2.0], 100.0) == (pytest.approx(100 / 96), 4.0)
    assert carried.nearest(1.5, [], 100.0) == (1.0, 0.0)


# --- other keys of one company -----------------------------------------------------------------------------------

def test_keys_are_one_company_by_a_shared_number_or_a_pair():
    found = same.groups({"DD": {"1", "2"}, "DWDP": {"2"}, "OAS": {"3"}, "CHRD": {"4"}, "X": {"5"}}, [("OAS", "CHRD"), ("X", "not a key")])

    assert found == [["CHRD", "OAS"], ["DD", "DWDP"]]


def test_a_ruling_the_other_key_lacks_is_told_apart_from_one_it_does_not_need():
    mine, other = {"carried": 0.44}, {"carried": 1.0}

    assert same.state(mine, other, False) == "LACKS THE ROW AND CARRIES ANOTHER AMOUNT"
    assert same.state(mine, {"carried": 0.44}, False) == "lacks the row and carries the same"
    assert same.state(mine, None, False) == "no bars of its own across the day"
    assert same.state(mine, {"carried": 0.44}, True) == "has the row"


# --- the opposite ------------------------------------------------------------------------------------------------

def test_an_adjustment_the_close_does_not_show_did_not_happen():
    assert opposite.did_not_happen(1.10, 0.92) is False
    assert opposite.did_not_happen(1.10, 1.01) is True
    assert opposite.did_not_happen(0.5, 1.95) is False
    assert opposite.did_not_happen(1.02, 1.00) is None


def test_a_result_takes_what_an_event_is_from_the_older_tables_and_not_their_notes():
    ruled = opposite.ruled_events()

    assert len(ruled) > 60 and not any(re.search(r";|\bDec\b", row["why"]) for row in ruled.values())
    assert "spin-off" in ruled["DHR", d("2016-07-05")]["why"]


def test_what_is_left_is_known_as_a_dividend_only_beside_one_the_company_files():
    rate = opposite.implied(100 / 97, 100.0)

    assert rate == pytest.approx(3)
    assert opposite.filed_as(rate, d("2020-05-01"), [(d("2020-06-30"), 3.0)]) == 3.0
    assert opposite.filed_as(rate, d("2020-05-01"), [(d("2022-06-30"), 3.0), (d("2020-06-30"), 2.0)]) is None


# --- the three ways ----------------------------------------------------------------------------------------------

def test_a_line_of_an_index_is_read_and_a_heading_is_not():
    line = "10-12B/A         Yum China Holdings, Inc.                                      1673358     2016-10-06  edgar/data/1673358/0001193125-16-732119.txt         "

    assert indexes.row_of(line) == {"form": "10-12B/A", "company": "Yum China Holdings, Inc.", "cik": "0001673358", "filed": "2016-10-06", "file": "edgar/data/1673358/0001193125-16-732119.txt"}
    assert indexes.row_of("Form Type   Company Name    CIK    Date Filed  File Name") is None
    assert indexes.accession("edgar/data/1673358/0001193125-16-732119.txt") == "0001193125-16-732119"


def test_only_a_company_that_filed_a_form_10_12b_is_listed_with_its_certificate():
    def row(form, filed, cik="1"):
        return {"form": form, "company": "New Co", "cik": cik, "filed": filed, "file": f"edgar/data/1/{form.replace('/', '')}-{filed}.txt"}

    found = indexes.companies([row("CERTNYS", "2016-10-10"), row("10-12B", "2016-05-04"), row("10-12B/A", "2016-10-06"), row("8-K", "2016-01-01"), row("8-K", "2016-11-01"), row("CERTNYS", "2016-10-10", "2")])

    assert len(found) == 1 and found[0]["first"] == "2016-05-04" and found[0]["last"] == "2016-10-06"
    assert found[0]["certificates"] == ["2016-10-10"] and found[0]["first_reports"]["8-K"] == "2016-11-01"


def test_an_episode_is_the_shortest_period_with_a_value_as_first_filed():
    def fact(start, end, val, filed):
        return {"start": start, "end": end, "val": val, "filed": filed, "accn": filed}

    found = ways.episodes([fact("2020-01-01", "2020-12-31", 5, "2021-02-01"), fact("2020-10-01", "2020-12-31", 5, "2021-02-01"), fact("2020-10-01", "2020-12-31", 6, "2022-02-01"),
                           fact("2018-01-01", "2020-12-31", 5, "2021-02-01"), fact("2017-01-01", "2017-03-31", 0, "2017-05-01")])

    assert [(one["start"], one["value"]) for one in found] == [(d("2020-10-01"), 5)]
    assert ways.holding(found, d("2021-01-05")) and ways.holding(found, d("2021-01-09")) is None


def test_a_report_speaks_for_a_day_a_week_before_to_three_days_after():
    deals = [{"report_day": d("2020-01-02")}, {"report_day": d("2020-01-10")}]

    assert ways.report_near(deals, d("2020-01-08")) == deals[1] and ways.report_near(deals, d("2020-01-20")) is None
    assert ways.days_after([d("2020-01-02"), d("2020-01-03"), d("2020-01-06"), d("2020-01-07")], d("2020-01-02")) == [d("2020-01-02"), d("2020-01-03"), d("2020-01-06")]
    assert [ways.fall_reaches(one) for one in (0.85, 0.94, 0.985, 1.0)] == [0.10, 0.05, 0.01, None]


# --- small stock dividends ---------------------------------------------------------------------------------------

def averages(ratio, tags=("basic", "diluted"), periods=("2015", "2016")):
    first = [{"tag": tag, "start": f"{year}-01-01", "end": f"{year}-12-31", "filed": "2017-02-01", "accn": "a", "val": 1_000_000 + 1000 * int(year)} for tag in tags for year in periods]
    return first + [{**row, "filed": "2018-02-01", "accn": "b", "val": round(row["val"] * ratio)} for row in first]


def test_a_small_stock_dividend_shows_where_the_averages_move_alike():
    assert [(one["ratio"], one["figures"]) for one in small.restated_small(averages(1.08))] == [(1.08, 4)]
    assert [one["ratio"] for one in small.restated_small(averages(0.9042))] == [0.9042]
    assert small.restated_small(averages(1.0)) == [] and small.restated_small(averages(1.05, tags=("basic",))) == []
    assert [one["ratio"] for one in small.restated_whole(averages(1.05, tags=("basic",)))] == [1.05]
    assert small.restated_whole(averages(1.0437, tags=("basic",))) == []


# --- the list of events ------------------------------------------------------------------------------------------

def test_a_holders_day_counts_what_was_handed_out():
    assert events.holders_day("close", 0.5, 60.0, 1.0, 0.0, 40.0) == 80.0
    assert events.holders_day("close", 1 / 3, 90.0, 1 / 3, 0.0, 30.0) == pytest.approx(40.0)
    assert events.holders_day("ratio", 1.05, 100.0, 1.0, 0.25, None) == pytest.approx(105.25)
    assert events.holders_day("cash", 4.82, 24.51, 1.0, 0.0, None) == pytest.approx(29.33)
    assert events.holders_day("step", None, 60.0, 1.0, 0.0, None) is None


def test_a_hold_is_touched_from_the_day_after_its_entry_to_its_exit_and_a_window_by_what_it_reads():
    days = [date.fromordinal(d("2020-01-01").toordinal() + one) for one in range(300)]
    place = {day: spot for spot, day in enumerate(days)}

    on_entry = events.touched(days[50], [days[49]], [days[50]], place, days)
    on_exit = events.touched(days[71], [days[49]], [days[50]], place, days)
    behind = events.touched(days[40], [days[49]], [days[50]], place, days)

    assert on_entry["holds"][21] == 0 and on_exit["holds"] == {21: 1, 63: 1, 126: 1, 252: 0}
    assert behind["features"]["WS06-REV1M"] == 1 and "momentum (the score, the control table)" not in behind["features"] and "WS06-SEASON" not in behind["features"]


def test_the_tables_read_by_hand_are_whole_and_each_event_is_there_once():
    rows = events.rows_of(events.EVENTS)

    assert len({(row["key"], row["day"]) for row in rows}) == len(rows) and {row["class"] for row in rows} <= set(events.CLASSES) and {row["group"] for row in rows} <= set(events.GROUPS)
    assert len(events.rows_of(events.DAYS)) == 43 and all(row["accession"] and row["says"] for row in events.rows_of(events.SAID))
    cited = {row["subject"] for row in events.rows_of(events.SAID)}
    assert all(row["key"] in cited for row in rows if row["evidence"].startswith("returns_said.csv"))


def test_a_join_a_return_crosses_has_a_row_and_a_cut_has_none():
    raw = {d("2020-01-02"): 10.0, d("2020-01-03"): 11.0, d("2020-01-06"): 12.0}
    joined = [stretch({"2020-01-02": 5.0}, "joins the next", 1.1), stretch({"2020-01-03": 11.0, "2020-01-06": 12.0})]
    cut = [stretch({"2020-01-02": 5.0}, "no return across"), stretch({"2020-01-03": 11.0, "2020-01-06": 12.0})]

    assert [row["day"] for row in carried.rows_of(raw, joined, {}, {})] == [d("2020-01-03"), d("2020-01-06")]
    assert [row["day"] for row in carried.rows_of(raw, cut, {}, {})] == [d("2020-01-06")]
