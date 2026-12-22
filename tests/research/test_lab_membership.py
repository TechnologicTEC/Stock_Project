"""
Index membership for the lab (plan task 2.6).

The replay of a change log is Phase 0's (research.lab0.membership, tested
there). The lab adds: reading alias and extra-row files from more than one
place, counting companies and not tickers, the registered gate, and a check for
moves between the two indexes that the two logs date differently.
"""
from __future__ import annotations

from datetime import date

import pytest

from research.lab import calendar, membership
from research.lab0.membership import Alias, Change


def _write(path, text):
    path.write_text(text, encoding="utf-8")
    return path


# --- reading the alias and extra-row files ----------------------------------------------

def test_aliases_are_read_from_every_file_for_one_index(tmp_path):
    first = _write(tmp_path / "a.csv", "index,ticker,canonical,on,side,evidence\n"
                                       "sp400,SATS,ECHO,,,same company\n"
                                       "sp500,WLTW,WTW,,,rename\n")
    second = _write(tmp_path / "b.csv", "index,ticker,canonical,on,side,evidence\n"
                                        "sp400,HR,HR@2022-07-21,2016-03-07,added,the acquired company\n")

    got = membership.read_aliases([first, second], "sp400")

    assert got == [Alias("SATS", "ECHO"), Alias("HR", "HR@2022-07-21", date(2016, 3, 7), "added")]


def test_extra_rows_are_read_with_a_blank_side_as_none(tmp_path):
    path = _write(tmp_path / "x.csv",
                  "index,date,added,added_name,removed,removed_name,reason,evidence\n"
                  "sp400,2018-06-04,,,GME,GameStop,Moved to the S&P SmallCap 600,press release\n"
                  "sp500,2024-07-08,SW,Smurfit Westrock,WRK,WestRock,merger,date added\n")

    got = membership.read_extra_changes([path], "sp400")

    assert got == [Change(date(2018, 6, 4), None, None, "GME", "GameStop", "Moved to the S&P SmallCap 600")]


def test_a_file_that_is_not_there_is_an_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        membership.read_aliases([tmp_path / "missing.csv"], "sp400")
    with pytest.raises(FileNotFoundError):
        membership.read_extra_changes([tmp_path / "missing.csv"], "sp400")


# --- companies, not tickers; the gate ----------------------------------------------------

def test_a_second_share_class_is_not_a_second_company():
    members = {"GOOGL", "GOOG", "FOXA", "TFCF", "NWSA", "NWS", "AAPL"}

    assert membership.company_count(members) == 4          # Alphabet, Fox, News Corp, Apple


@pytest.mark.parametrize("index, companies, ok", [
    ("sp500", 500, True), ("sp500", 505, True), ("sp500", 506, False), ("sp500", 494, False),
    ("sp400", 412, True), ("sp400", 413, False), ("sp400", 388, True), ("sp400", 387, False),
])
def test_the_gate_is_within_5_of_500_and_within_12_of_400(index, companies, ok):
    assert membership.within_gate(index, companies) is ok


def test_an_index_is_not_reliable_when_more_than_a_fifth_of_its_months_fail():
    assert membership.reliable(n_failing=13, n_months=68) is True       # 19.1%
    assert membership.reliable(n_failing=14, n_months=68) is False      # 20.6%
    assert membership.reliable(n_failing=0, n_months=0) is False        # nothing was checked


# --- moves the two logs date differently --------------------------------------------------

def _months(*labels_as_of_entry):
    return [calendar.Month(label, as_of, entry) for label, as_of, entry in labels_as_of_entry]


GRID = _months(("2016-07", date(2016, 6, 30), date(2016, 7, 1)),
               ("2016-08", date(2016, 7, 29), date(2016, 8, 1)),
               ("2020-03", date(2020, 2, 28), date(2020, 3, 2)))


def test_a_name_that_leaves_the_400_a_day_before_it_joins_the_500_is_in_neither_at_that_month_end():
    logs = {"sp500": [Change(date(2016, 7, 1), "LNT", "Alliant Energy", "X", "X Corp", "")],
            "sp400": [Change(date(2016, 6, 30), "Y", "Y Corp", "LNT", "Alliant Energy", "")]}

    got = membership.moves_dated_differently(logs, GRID)

    assert got == [{"key": "LNT", "move": "up to the S&P 500", "sp500_date": "2016-07-01",
                    "sp400_date": "2016-06-30", "days_apart": 1, "months_between": ["2016-07"],
                    "on_those_months": "in neither index"}]


def test_a_name_that_joins_the_400_before_it_leaves_the_500_is_in_both():
    logs = {"sp500": [Change(date(2020, 3, 3), "A", "A Corp", "XEC", "Cimarex", "")],
            "sp400": [Change(date(2020, 2, 27), "XEC", "Cimarex", "B", "B Corp", "")]}

    got = membership.moves_dated_differently(logs, GRID)

    assert [(row["key"], row["move"], row["months_between"], row["on_those_months"]) for row in got] == [
        ("XEC", "down to the S&P 400", ["2020-03"], "in both indexes")]


def test_a_move_dated_the_same_day_or_long_apart_is_not_reported():
    logs = {"sp500": [Change(date(2016, 7, 1), "SAME", None, None, None, ""),
                      Change(date(2016, 7, 1), "LATER", None, None, None, "")],
            "sp400": [Change(date(2016, 7, 1), None, None, "SAME", None, ""),
                      Change(date(2018, 7, 1), None, None, "LATER", None, "")]}      # a different event

    assert membership.moves_dated_differently(logs, GRID) == []


def test_a_gap_with_no_month_end_inside_is_reported_with_no_months():
    logs = {"sp500": [Change(date(2016, 7, 12), "Z", None, None, None, "")],
            "sp400": [Change(date(2016, 7, 8), None, None, "Z", None, "")]}

    got = membership.moves_dated_differently(logs, GRID)

    assert len(got) == 1 and got[0]["months_between"] == []
