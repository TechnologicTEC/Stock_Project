"""The review of the returns fixes: the draw of the unread reports and the count of its calls (research/reviews/returns/sample.py)."""
from datetime import date
from math import comb

import pytest

from research.reviews.returns import sample


def test_a_reports_fall_is_the_largest_of_its_rows_against_the_days_middle_move():
    rows = [{"key": "A", "day": "2020-01-02", "accession": "r1"}, {"key": "B", "day": "2020-01-02", "accession": "r1"}, {"key": "A", "day": "2020-01-03", "accession": "r2"}]
    values = {("A", date(2020, 1, 2)): 0.95, ("B", date(2020, 1, 2)): 0.90, ("A", date(2020, 1, 3)): 1.01}
    middle = {date(2020, 1, 2): 1.00, date(2020, 1, 3): 1.02}
    got = sample.falls(rows, values, middle)
    assert got["r1"] == pytest.approx(0.10) and got["r2"] == pytest.approx(1 - 1.01 / 1.02)


def test_a_row_with_no_figure_on_its_day_is_an_error_and_not_a_fall_of_nothing():
    with pytest.raises(KeyError):
        sample.falls([{"key": "A", "day": "2020-01-02", "accession": "r1"}], {}, {date(2020, 1, 2): 1.0})


def test_the_first_group_is_the_largest_falls_and_the_second_is_drawn_by_the_seed_from_the_rest():
    falls = {f"r{n:03d}": n / 1000 for n in range(100)}
    falls["r000"] = falls["r099"]                                          # a tie at the top goes to the smaller accession number
    first, second = sample.draw(falls, seed=20261226, largest=3, at_random=5)
    assert first == ["r000", "r099", "r098"]
    assert len(second) == 5 and not set(first) & set(second)
    assert (first, second) == sample.draw(dict(reversed(list(falls.items()))), seed=20261226, largest=3, at_random=5)        # the order handed in does not matter
    assert second != sample.draw(falls, seed=1, largest=3, at_random=5)[1]


def test_what_clean_draws_leave_room_for_is_the_most_faults_that_would_still_be_missed_one_time_in_twenty():
    most = sample.room_left(949, 20)
    nothing_found = lambda faults: comb(949 - faults, 20) / comb(949, 20)
    assert nothing_found(most) >= 0.05 > nothing_found(most + 1)
    assert sample.room_left(20, 20) == 0


def test_the_calls_are_counted_by_the_tries_written_down_and_the_one_over_the_limit_is_refused(tmp_path):
    assert sample.tries(tmp_path) == 0
    for n in range(1, 4):
        (tmp_path / f"try_{n:02d}_x.json").write_text("{}", encoding="utf-8")
    assert sample.tries(tmp_path) == 3
    sample.allowed(tmp_path, asking=42, most=45)
    with pytest.raises(SystemExit):
        sample.allowed(tmp_path, asking=43, most=45)
