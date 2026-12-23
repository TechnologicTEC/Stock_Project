"""
A dividend that Alpaca's list holds twice is taken out of the fully adjusted
series twice (found 8 Dec 2026 on Aimco's special dividend of 3 November 2020:
one dividend of 8.20 by its filing, two rows in the list, and a step in the
series of one dividend's squared).

The owner, 8 Dec 2026, that night: "where Alpaca's list holds one dividend twice,
take it out once. Fix the 25 that read as doubled; put the other 20 through
the same check and list any it cannot settle."
"""
from __future__ import annotations

from datetime import date

import pytest

from research.lab import double_dividends as dd


def test_once_is_the_close_the_day_before_over_that_close_less_the_dividend():
    assert dd.once(32.12, 8.20) == pytest.approx(32.12 / 23.92)             # Aimco, 3 November 2020: 1.3428
    with pytest.raises(ValueError):
        dd.once(8.00, 8.20)                                                 # a dividend that is not under the close
    with pytest.raises(ValueError):
        dd.once(8.00, 0.0)


def test_the_step_is_what_the_series_takes_out_on_the_day():
    # 100 as traded the day before, 98 on the day; two dividends of 2 taken out: 100 x 0.98 x 0.98 = 96.04
    assert dd.step(100.0, 96.04, 98.0, 98.0) == pytest.approx(1.0 / 0.9604)
    assert dd.step(100.0, 98.0, 98.0, 98.0) == pytest.approx(dd.once(100.0, 2.0))


def test_the_multiplier_takes_every_repeat_out_and_leaves_one_dividend_in():
    one = dd.once(100.0, 2.0)

    assert dd.multiplier(100.0, 2.0, rows=2) == pytest.approx(one)
    assert dd.multiplier(100.0, 2.0, rows=3) == pytest.approx(one ** 2)
    assert dd.multiplier(100.0, 2.0, rows=1) == 1.0                         # listed once: nothing to take out
    # the series carried it twice (96.04); with the repeat out it carries it once (98.00)
    assert 96.04 * dd.multiplier(100.0, 2.0, rows=2) == pytest.approx(98.0)


def test_rounding_allows_half_a_cent_on_each_of_the_four_closes():
    assert dd.allowed(100.0, 50.0, 100.0, 50.0) == pytest.approx(0.005 * (0.01 + 0.02 + 0.01 + 0.02))


def test_a_step_reads_as_every_row_when_only_that_figure_is_inside_what_rounding_allows():
    one = dd.once(100.0, 2.0)

    assert dd.reading(one ** 2 * 1.0001, one, rows=2, allowed=0.0003) == "every row"
    assert dd.reading(one * 0.9999, one, rows=2, allowed=0.0003) == "once"


def test_a_step_that_is_neither_figure_or_could_be_either_cannot_be_settled():
    one = dd.once(100.0, 2.0)
    small = dd.once(100.0, 0.01)                                            # once and twice are 0.01% apart

    assert dd.reading(1.03, one, rows=2, allowed=0.0003) == "cannot be settled"            # neither
    assert dd.reading(small ** 2, small, rows=2, allowed=0.0003) == "cannot be settled"    # both inside


def test_the_table_is_read_by_key_and_only_a_row_ruled_fixed_changes_a_series(tmp_path):
    path = tmp_path / "dividends_listed_twice.csv"
    path.write_text("key,symbol,ex_day,rate,rows,the_series_step,reads,fix,why\n"
                    "AIV,AIV,2020-11-03,8.2,2,1.802513,every row,take out once,one special dividend by its filing\n"
                    "AAN,AAN,2020-09-16,0.04,2,1.001400,cannot be settled,none,too small to tell\n", encoding="utf-8")

    got = dd.read_table(path)

    assert got["AIV"] == [{"symbol": "AIV", "day": date(2020, 11, 3), "rate": 8.2, "rows": 2, "carried": 2, "the_series_step": 1.802513,
                           "reads": "every row", "fix": True, "why": "one special dividend by its filing"}]
    assert got["AAN"][0]["fix"] is False


def test_a_row_may_say_how_often_the_series_carries_the_dividend_where_that_is_not_the_rows_listed(tmp_path):
    """The owner, 11 Dec 2026: "every real dividend is taken out exactly once, whatever doubled it." DHC's
    dividend of 26 July 2019 is in the list once and in the series twice."""
    path = tmp_path / "dividends_listed_twice.csv"
    path.write_text("key,symbol,ex_day,rate,rows,the_series_step,reads,fix,why,carried\n"
                    "AIV,AIV,2020-11-03,8.2,2,1.802513,every row,take out once,a row of 8 Dec: it has no tenth field\n"
                    "DHC,DHC,2019-07-26,0.15,1,1.037045,twice,take out once,listed once and carried twice,2\n", encoding="utf-8")

    got = dd.read_table(path)

    assert (got["AIV"][0]["rows"], got["AIV"][0]["carried"]) == (2, 2)          # carried as often as it is listed
    assert (got["DHC"][0]["rows"], got["DHC"][0]["carried"]) == (1, 2)
    assert dd.multiplier(8.19, 0.15, rows=got["DHC"][0]["carried"]) == pytest.approx(dd.once(8.19, 0.15))


def test_a_dividend_carried_less_than_once_is_an_error(tmp_path):
    path = tmp_path / "dividends_listed_twice.csv"
    path.write_text("key,symbol,ex_day,rate,rows,the_series_step,reads,fix,why,carried\n"
                    "DHC,DHC,2019-07-26,0.15,1,1.037045,twice,take out once,x,0\n", encoding="utf-8")

    with pytest.raises(ValueError, match="DHC 2019-07-26"):
        dd.read_table(path)


def test_a_fix_the_reader_does_not_know_is_an_error(tmp_path):
    path = tmp_path / "dividends_listed_twice.csv"
    path.write_text("key,symbol,ex_day,rate,rows,the_series_step,reads,fix,why\nAIV,AIV,2020-11-03,8.2,2,1.8,every row,maybe,x\n", encoding="utf-8")

    with pytest.raises(ValueError, match="AIV 2020-11-03"):
        dd.read_table(path)


def test_the_symbol_days_ruled_fixed_are_what_the_list_of_events_counts_once(tmp_path):
    path = tmp_path / "dividends_listed_twice.csv"
    path.write_text("key,symbol,ex_day,rate,rows,the_series_step,reads,fix,why\n"
                    "AIV,AIV,2020-11-03,8.2,2,1.802513,every row,take out once,x\n"
                    "AAN,AAN,2020-09-16,0.04,2,1.001400,cannot be settled,none,x\n", encoding="utf-8")

    assert dd.counted_once(dd.read_table(path)) == {("AIV", date(2020, 11, 3))}
