"""The checking session's count of figures taken from the first tag where the second has a newer one
(research/reviews/ws_18/first_tag_older.py), on made-up rows."""
from datetime import date

from research.reviews.ws_18 import first_tag_older as older

FIRST, SECOND = "NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"
DAY = date(2016, 11, 30)


def test_the_first_tags_older_figure_beside_the_seconds_newer_one():
    rows = [(date(2016, 11, 22), FIRST, date(2016, 6, 30), "twelve months", 107.0), (date(2016, 11, 22), SECOND, date(2016, 9, 30), "full year", 142.0)]
    first, second = older.older_than_the_second(rows, (FIRST, SECOND), DAY)
    assert (first.value, first.period_end, second.value, second.period_end) == (107.0, date(2016, 6, 30), 142.0, date(2016, 9, 30))


def test_nothing_is_counted_where_the_second_is_not_newer_or_the_first_has_none():
    same = [(date(2016, 11, 22), FIRST, date(2016, 9, 30), "full year", 140.0), (date(2016, 11, 22), SECOND, date(2016, 9, 30), "full year", 142.0)]
    assert older.older_than_the_second(same, (FIRST, SECOND), DAY) is None
    only = [(date(2016, 11, 22), SECOND, date(2016, 9, 30), "full year", 142.0)]
    assert older.older_than_the_second(only, (FIRST, SECOND), DAY) is None                 # the second tag is the figure: nothing older is taken
    later = [(date(2016, 11, 22), FIRST, date(2016, 6, 30), "twelve months", 107.0), (date(2016, 12, 1), SECOND, date(2016, 9, 30), "full year", 142.0)]
    assert older.older_than_the_second(later, (FIRST, SECOND), DAY) is None                # not public yet on the day


def test_a_blanked_first_figure_beside_a_newer_second_is_counted_as_blanked():
    rows = [(date(2016, 8, 3), FIRST, date(2016, 6, 30), "two bases", float("nan")), (date(2016, 11, 22), SECOND, date(2016, 9, 30), "full year", 142.0)]
    first, second = older.older_than_the_second(rows, (FIRST, SECOND), DAY)
    assert first.state == "blanked" and second.value == 142.0
