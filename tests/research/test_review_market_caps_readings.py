"""
The choices of the red team's reading, each moved to the lab's (research/reviews/market_caps/readings.py): the lines
that move one, on rows made here. No file of data is read.
"""
from __future__ import annotations

from datetime import date

import pytest

from research.reviews.market_caps import own_caps as O
from research.reviews.market_caps import readings as R


def d(text):
    return date.fromisoformat(text)


def count(filed, end, value, source="cover", accn="a"):
    return O.Count(filed=d(filed), end=d(end), value=float(value), source=source, accn=accn)


def test_periodic_keeps_annual_and_quarterly_reports_and_their_amendments_alone():
    rows = [("2020-01-01", None, "2019-12-31", 1.0, "a", form) for form in ("10-K", "10-Q/A", "10-KT", "8-K", "20-F", "40-F/A", "10-QT/A", None)]
    assert [row[-1] for row in R.periodic(rows)] == ["10-K", "10-Q/A", "20-F", "40-F/A"]


def test_first_filed_keeps_the_first_value_of_a_day():
    counts = [count("2020-02-01", "2020-01-25", 100), count("2020-02-20", "2020-01-25", 90), count("2020-05-01", "2020-04-25", 120)]
    assert [(row.end, row.value) for row in R.first_filed(counts)] == [(d("2020-01-25"), 100.0), (d("2020-04-25"), 120.0)]


def test_the_labs_average_is_the_first_filed_and_the_shortest_period_ending_a_day():
    rows = [O.Average(filed=d("2020-05-01"), start=d("2020-01-01"), end=d("2020-03-31"), value=50.0, accn="q"),
            O.Average(filed=d("2020-06-01"), start=d("2020-01-01"), end=d("2020-03-31"), value=55.0, accn="q/a"),
            O.Average(filed=d("2020-05-01"), start=d("2019-10-01"), end=d("2020-03-31"), value=70.0, accn="half")]
    assert [(row.value, row.accn) for row in R.shortest_first_filed(rows)] == [(50.0, "q")]


def test_a_split_on_or_before_the_filing_day_is_not_applied_where_the_count_stands_on_it():
    series = [count("2022-04-27", "2022-03-31", 660), count("2022-07-27", "2022-06-30", 13_078)]
    splits = [(d("2022-07-18"), 20.0)]
    assert R.not_in_the_count(series[1], series, splits, d("2022-07-29")) == []
    still_old = [series[0], count("2022-07-27", "2022-06-30", 655)]
    assert R.not_in_the_count(still_old[1], still_old, splits, d("2022-07-29")) == splits


def test_a_split_after_the_filing_day_is_always_applied_and_so_is_one_with_no_count_before():
    series = [count("2022-04-27", "2022-03-31", 660), count("2022-07-12", "2022-06-30", 13_078)]
    splits = [(d("2022-07-18"), 20.0)]
    assert R.not_in_the_count(series[1], series, splits, d("2022-07-29")) == splits
    alone = [count("2022-07-27", "2022-06-30", 13_078)]
    assert R.not_in_the_count(alone[0], alone, splits, d("2022-07-29")) == splits


def test_a_step_as_found_is_not_set_to_a_fraction_and_a_step_under_one_percent_is_none():
    days = [d("2021-03-%02d" % at) for at in range(1, 21)]
    raw = [31.01, 32.02, 33.04, 34.05, 35.06, 36.08, 37.1, 38.11, 39.13, 40.15] + [41.0 + at for at in range(10)]
    adjusted = [round(price / 3, 2) for price in raw[:10]] + raw[10:]              # kept to cents, as the price files keep them
    found = R.splits_as_found(list(zip(days, raw)), list(zip(days, adjusted)))
    assert [day for day, _ in found] == [d("2021-03-11")] and found[0][1] == pytest.approx(3.0, abs=0.002) and found[0][1] != 3.0
    small = [price / 1.005 for price in raw[:10]] + raw[10:]
    assert R.splits_as_found(list(zip(days, raw)), list(zip(days, small))) == []


def test_a_fix_is_matched_on_its_own_day():
    listed = [(d("2016-05-02"), 0.25), (d("2016-10-06"), 0.125)]
    fixes = [{"day": d("2016-05-02"), "count_scaling": "none"}, {"day": d("2016-10-06"), "count_scaling": "1/3"}, {"day": d("2017-05-30"), "count_scaling": "2"}]
    assert R.fixes_on_their_day(listed, fixes) == [(d("2016-10-06"), pytest.approx(1 / 3)), (d("2017-05-30"), 2.0)]


@pytest.mark.parametrize("kinds, word", [
    ({"as committed": "agree"}, "agrees as committed"),
    ({"as committed": "within 2%", "forms": "agree"}, "forms"),
    ({"as committed": "within 2%", "forms": "agree", "bars": "agree: both none"}, "any of: forms, bars"),
    ({"as committed": "within 2%", "all eight": "agree"}, "no one choice; all eight together"),
    ({"as committed": "within 2%"}, "left with all eight moved")])
def test_what_a_difference_is_put_down_to(kinds, word):
    assert R.put_down_to({name: kinds.get(name, "over 2 times") for name in R.READINGS}) == word


def test_a_blank_that_comes_back_from_a_table_as_not_a_number_is_a_blank():
    """The first run's flaw: none on both sides was counted as "the lab has one, this side none"."""
    import pandas as pd

    labs = pd.DataFrame({"lab": [None, 1e9, None]})["lab"].tolist()          # a blank comes back as not-a-number
    assert labs[0] != labs[0]
    assert R.kinds_of([None, 1e9, 2e9], labs) == ["agree: both none", "agree", "this side has one, the lab none"]
    assert R.kinds_of([float("nan")], [float("nan")]) == ["agree: both none"]


# --- the five measurements -------------------------------------------------------------------------------------------

def test_the_bands_of_a_count_beside_the_average():
    from research.reviews.market_caps import measures as M

    assert [M.band(ratio) for ratio in (0.49, 0.5, 0.79, 0.8, 1.0, 1.24, 1.25, 2.0, 2.01)] == [
        "under 0.5", "0.5 to 0.8", "0.5 to 0.8", "0.8 to 1.25", "0.8 to 1.25", "0.8 to 1.25", "1.25 to 2", "1.25 to 2", "over 2"]
    assert M.off_by(0.25) == 4.0 and M.off_by(3.0) == 3.0


def test_what_became_of_a_pending_count():
    from research.reviews.market_caps import measures as M

    def entry(day, what, value):
        return {"day": d(day), "what": what, "count": {"value": float(value)}}

    first = entry("2020-11-09", "accepted", 107)
    waiting = entry("2021-02-22", "pending", 249)
    assert M.became([first, waiting, entry("2021-05-10", "accepted", 250)], d("2021-02-22")) == M.ACCEPTED_LATER       # the change was real
    assert M.became([first, waiting, entry("2021-05-10", "accepted", 108)], d("2021-02-22")) == M.DROPPED              # back at the old level
    assert M.became([first, waiting, entry("2021-05-10", "pending", 900)], d("2021-02-22")) == M.DROPPED               # another count waits in its place
    held = [first, waiting, entry("2021-05-10", "pending", 251), entry("2021-08-10", "accepted", 252)]                 # a repeat that was contradicted, then accepted
    assert M.became(held, d("2021-02-22")) == M.ACCEPTED_LATER
    assert M.became([first, waiting], d("2021-02-22")) == M.NOT_SETTLED
    # the first run's flaw: two levels 2 times apart, and the next count back at the old one, within 2 times of both
    wrong = [entry("2023-05-01", "accepted", 3752), entry("2023-08-01", "pending", 1823), entry("2023-10-30", "accepted", 3640)]
    assert M.became(wrong, d("2023-08-01")) == M.DROPPED


def test_the_tables_facts_a_market_cap_far_from_the_names_own_median_and_the_ages():
    from research.reviews.market_caps import table_facts as F

    assert F.far_from_its_own_median([1.0, 1.1, 0.9, 8.5, 0.12, 1.0, 1.0]) == [3, 4]
    assert F.far_from_its_own_median([1.0, 8.0, 0.125]) == []                       # the line itself is not far
    assert F.shares_by_age([10.0, 150.0, 250.0, None, float("nan")]) == {
        "member_months": 3, "median_days": 150.0, "over_100_days_pct": 66.7, "over_200_days_pct": 33.3, "oldest_days": 250.0}
    assert F.shares_by_age([]) == {"member_months": 0}


def test_the_names_whose_largest_market_cap_is_over_the_line():
    from research.reviews.market_caps import largest_caps as G

    rows = [("A", d("2020-01-31"), 150e9), ("A", d("2020-02-28"), 250e9), ("A", d("2020-03-31"), 180e9), ("B", d("2020-01-31"), 199e9), ("C", d("2020-01-31"), 900e9)]
    got = G.over_the_line(rows)
    assert [(one["key"], one["largest"], one["on"], one["median"], one["member_months"]) for one in got] == [
        ("C", 900e9, "2020-01-31", 900e9, 1), ("A", 250e9, "2020-02-28", 180e9, 3)]
    assert G.over_the_line([("B", d("2020-01-31"), 200e9)])[0]["key"] == "B"         # the line itself is listed


def test_a_count_a_thousand_times_the_average_is_counted_apart():
    from research.reviews.market_caps import measures as M

    assert [M.where_beside(ratio) for ratio in (1000.0, 960.0, 0.00102, 1_040_000.0, 1e-6)] == [M.ANOTHER_SCALE] * 5
    assert [M.where_beside(ratio) for ratio in (0.745, 1.0, 1.5, 300.0, 0.01)] == ["0.5 to 0.8", "0.8 to 1.25", "1.25 to 2", "over 2", "under 0.5"]


def test_the_count_pending_on_a_day():
    from research.reviews.market_caps import measures as M

    log = [{"day": d("2020-11-09"), "what": "accepted", "why": "the first count"}, {"day": d("2021-02-22"), "what": "pending", "why": "far"},
           {"day": d("2021-05-10"), "what": "accepted", "why": "the next filing repeats it"}]
    assert M.pending_since(log, d("2021-02-21")) is None
    assert M.pending_since(log, d("2021-04-30"))["day"] == d("2021-02-22")
    assert M.pending_since(log, d("2021-05-10")) is None


def test_jumps_beyond_each_line_and_the_close_of_the_as_of_day():
    import math

    from research.reviews.market_caps import measures as M

    assert M.beyond([math.log(1.3), math.log(1.6), math.log(2.5), 0.0]) == {"beyond 1.25 times": 3, "beyond 1.5 times": 2, "beyond 2.0 times": 1}
    day = d("2016-01-29")
    assert M.after_the_close("2016-01-29T22:05:53.000Z", day) == "accepted at or after 4pm New York on the as-of day"      # 5:05pm in New York
    assert M.after_the_close("2016-01-29T20:59:00.000Z", day) == "accepted before the close"                               # 3:59pm
    assert M.after_the_close("2016-01-27T00:01:05.000Z", day) == "accepted before the close"                               # an evening two days before
    assert M.after_the_close("2021-07-30T20:00:00.000Z", d("2021-07-30")) == "accepted at or after 4pm New York on the as-of day"   # summer: 4:00pm
    assert M.after_the_close(None, day) == "no acceptance time on disk"


# --- the table made again --------------------------------------------------------------------------------------------

def test_a_cell_made_again_is_held_to_the_cell_on_disk():
    from research.reviews.market_caps import rebuild as B

    assert B.same(None, float("nan")) and B.same(float("nan"), None) and not B.same(1.0, None) and not B.same(None, "x")
    assert B.same(1e9, 1e9 * (1 + 1e-13)) and not B.same(1e9, 1e9 * (1 + 1e-9))
    assert B.same(d("2020-01-31"), "2020-01-31") and not B.same("0000004281", "0000833444")
    assert B.same(True, True) and not B.same(True, False)


def test_the_rows_that_differ_are_listed_by_column():
    import pandas as pd

    from research.reviews.market_caps import rebuild as B

    made = pd.DataFrame({"cik": ["1", "2", None], "market_cap": [1e9, 2e9, None]})
    kept = pd.DataFrame({"cik": ["1", "9", None], "market_cap": [1e9, 2.5e9, 3e9]})
    assert B.differing(made, kept, ["cik", "market_cap"]) == {"cik": [1], "market_cap": [1, 2]}
