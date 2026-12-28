"""The review of the returns fixes: how a fault is planted in a copy of the lab's tables (research/reviews/returns/plants.py). The copies are text and JSON in memory."""
import pytest

from research.reviews.returns import plants

TABLE = "key,day,new_symbol,price_series,the_series_step,why\nPNR,2018-05-01,NVT,spin-off factor,0.999900,nVent\nKAR,2019-06-28,IAA,spin-off factor,0.999955,IAA\n"
CLOSES = {"each": [{"key": "KAR", "day": "2019-06-28", "rate_after_the_day": "1", "the_check": {"close_on_the_day": 38.78},
                    "the_series": {"close_as_traded_on_the_day": 25.0}, "the_engines_spin_off_factor": 25.0 / 63.78},
                   {"key": "ZD", "day": "2021-10-08", "rate_after_the_day": "1/3", "the_check": {"close_on_the_day": 64.88},
                    "the_series": {"close_as_traded_on_the_day": 114.1}, "the_engines_spin_off_factor": 114.1 / (114.1 + 64.88 / 3)}]}


def test_one_row_of_a_table_is_rewritten_and_the_others_are_left():
    got = plants.rewritten(TABLE, "PNR,2018-05-01,", "PNR,2018-05-02,")
    assert "PNR,2018-05-02,NVT" in got and "PNR,2018-05-01" not in got and "KAR,2019-06-28,IAA" in got


def test_a_row_that_is_not_there_once_is_an_error():
    with pytest.raises(ValueError):
        plants.rewritten(TABLE, "YUM,2016-11-01,", "YUM,2016-11-02,")


def test_another_close_gives_the_factor_the_pull_would_have_written_from_it():
    got = plants.closes_with(CLOSES, "KAR", "2019-06-28", close=25.0)
    kar = got["each"][0]
    assert kar["the_check"]["close_on_the_day"] == 25.0 and kar["the_engines_spin_off_factor"] == pytest.approx(0.5)
    assert CLOSES["each"][0]["the_check"]["close_on_the_day"] == 38.78            # what is handed in is not changed


def test_another_rate_changes_the_factor_alone_or_the_rate_too_and_a_day_can_be_moved():
    alone = plants.closes_with(CLOSES, "ZD", "2021-10-08", rate="1")["each"][1]
    assert alone["the_engines_spin_off_factor"] == pytest.approx(114.1 / (114.1 + 64.88)) and alone["rate_after_the_day"] == "1/3"
    both = plants.closes_with(CLOSES, "ZD", "2021-10-08", rate="1", in_the_terms=True)["each"][1]
    assert both["rate_after_the_day"] == "1"
    moved = plants.closes_with(CLOSES, "ZD", "2021-10-08", new_day="2021-10-11")["each"][1]
    assert moved["day"] == "2021-10-11" and moved["the_engines_spin_off_factor"] == pytest.approx(114.1 / (114.1 + 64.88 / 3))


def test_a_row_made_wholly_on_another_day_takes_both_closes_of_that_day():
    got = plants.closes_with(CLOSES, "ZD", "2021-10-08", new_day="2021-10-11", close=60.92, parent=113.0)["each"][1]
    assert got["the_series"]["close_as_traded_on_the_day"] == 113.0 and got["the_engines_spin_off_factor"] == pytest.approx(113.0 / (113.0 + 60.92 / 3))
