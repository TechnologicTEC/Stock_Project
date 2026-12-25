"""
The three measurements made before the market cap table is changed (25 Dec 2026):
research/workstreams/phase_2/market_caps_deals.py, market_caps_returns.py and market_caps_ic_bound.py. Each test is one
line of the method written at the head of its script. Made-up figures only: no file of data is read.
"""
from __future__ import annotations

import itertools
import math
from datetime import date

import pytest

from research.workstreams.phase_2 import market_caps_deals as deals
from research.workstreams.phase_2 import market_caps_ic_bound as bound
from research.workstreams.phase_2 import market_caps_returns as back
from research.workstreams.phase_2 import market_caps_returns_more as more


def d(text):
    return date.fromisoformat(text)


# --- the deal rules ----------------------------------------------------------------------------------------------

@pytest.mark.parametrize("form, items, is_one", [
    ("8-K", "2.01,9.01", True), ("8-K", "1.01, 2.01", True), ("8-K12B", "2.01,3.03", True), ("8-K12G3", "2.01", True),
    ("8-K", "2.02,9.01", False), ("8-K", "12.01", False), ("8-K", "", False), ("8-K", None, False),
    ("8-K/A", "2.01,9.01", False), ("10-Q", "2.01", False), ("6-K", "2.01", False)])
def test_a_completed_deal_is_an_8k_with_item_2_01_and_not_an_amendment(form, items, is_one):
    assert deals.is_deal(form, items) is is_one


def test_an_amendment_is_a_deal_only_where_it_is_asked_for():
    assert deals.is_deal("8-K/A", "2.01", amendments=True)
    assert not deals.is_deal("8-K/A", "9.01", amendments=True)


def test_a_deal_counts_from_the_day_after_the_counts_day_to_the_as_of_day():
    filed = [d("2020-01-31"), d("2020-02-01"), d("2020-02-28"), d("2020-02-29")]
    assert deals.between(filed, d("2020-01-31"), d("2020-02-28")) == [d("2020-02-01"), d("2020-02-28")]


def test_an_s4_counts_on_the_deals_day_and_a_year_before_and_not_a_day_more():
    assert deals.after_an_s4(d("2020-06-30"), [d("2020-06-30")], 365)
    assert deals.after_an_s4(d("2020-06-30"), [d("2019-07-01")], 365)
    assert not deals.after_an_s4(d("2020-06-30"), [d("2019-06-30")], 365)       # 366 days: 2020 is a leap year
    assert not deals.after_an_s4(d("2020-06-30"), [d("2020-07-01")], 365)       # filed after the deal: not public on the day
    assert deals.after_an_s4(d("2020-06-30"), [d("2019-06-30")], 730)


def test_a_page_of_the_filing_list_that_is_not_on_disk_is_seen_where_it_overlaps():
    pages = [(d("2005-01-01"), d("2017-10-01"))]
    assert deals.not_on_disk(pages, d("2017-09-30"), d("2017-12-31"))
    assert not deals.not_on_disk(pages, d("2017-10-01"), d("2017-12-31"))       # the days after the count's day are what is read


@pytest.mark.parametrize("ratio, word", [(1.0, deals.RIGHT), (1.05, deals.RIGHT), (1 / 1.05, deals.RIGHT), (1.06, deals.NEAR), (1.25, deals.NEAR),
                                         (0.8, deals.NEAR), (1.26, deals.WRONG), (0.79, deals.WRONG), (2.0, deals.WRONG), (None, deals.CANNOT_SAY)])
def test_a_figure_is_right_within_5_percent_and_wrong_beyond_a_quarter(ratio, word):
    assert deals.judged(ratio) == word


def test_the_judge_is_the_earliest_count_that_describes_the_deals_day_or_later():
    counts = [{"on": d("2020-03-31"), "value": 100.0}, {"on": d("2020-06-30"), "value": 250.0}, {"on": d("2020-09-30"), "value": 260.0}]
    over = lambda count: count["value"] / 100.0  # noqa: E731
    assert deals.judge(counts, d("2020-06-30"), over)["on"] == d("2020-06-30")
    assert deals.judge(counts, d("2020-07-01"), over)["on"] == d("2020-09-30")
    assert deals.judge(counts, d("2020-10-01"), over) is None
    assert deals.judge(counts, d("2019-01-01"), over) is None                    # over 400 days on: too late to judge by


def test_a_count_at_another_scale_is_passed_over_as_a_judge():
    counts = [{"on": d("2020-06-30"), "value": 250000.0}, {"on": d("2020-07-31"), "value": 110.0}]
    assert deals.judge(counts, d("2020-06-30"), lambda count: count["value"] / 100.0)["on"] == d("2020-07-31")


def test_a_count_known_later_that_describes_an_earlier_day_shows_the_one_in_use_was_old():
    counts = [{"on": d("2020-03-31"), "value": 100.0}, {"on": d("2020-06-30"), "value": 250.0}, {"on": d("2020-09-30"), "value": 260.0}]
    over = lambda count: count["value"] / 100.0  # noqa: E731
    assert deals.newest_true(counts, d("2020-03-31"), d("2020-08-31"), over)["on"] == d("2020-06-30")
    assert deals.newest_true(counts, d("2020-03-31"), d("2020-06-29"), over) is None


# --- the returns and the missing splits --------------------------------------------------------------------------

@pytest.mark.parametrize("ratio, like", [(0.2, 0.2), (0.3333, 1 / 3), (2.0004, 2.0), (1.5, 1.5), (1.03, None), (0.9, None), (2.1, None), (1000.0, None)])
def test_a_ratio_like_a_splits(ratio, like):
    got = back.like_a_split(ratio)
    assert got == pytest.approx(like) if like else got is None


def _average(start, end, filed, value, tag="basic"):
    return {"start": start, "end": end, "filed": filed, "val": value, "tag": tag}


def test_an_average_filed_again_at_a_fifth_shows_a_split_between_the_two_filings():
    rows = [_average("2015-01-01", "2015-03-31", "2015-05-01", 273635605), _average("2015-01-01", "2015-03-31", "2016-05-02", 54727121),
            _average("2014-07-01", "2014-09-30", "2014-11-01", 275000000), _average("2014-07-01", "2014-09-30", "2015-11-05", 55000000)]
    got = back.restated(rows)
    assert len(got) == 1
    assert got[0]["ratio"] == pytest.approx(0.2)
    assert (got[0]["after"], got[0]["by"], got[0]["figures"]) == (d("2015-05-01"), d("2015-11-05"), 2)


def test_an_average_filed_again_at_the_same_value_or_a_correction_is_no_split():
    rows = [_average("2015-01-01", "2015-03-31", "2015-05-01", 100), _average("2015-01-01", "2015-03-31", "2016-05-02", 100),
            _average("2015-04-01", "2015-06-30", "2015-08-01", 100), _average("2015-04-01", "2015-06-30", "2016-08-01", 97)]
    assert back.restated(rows) == []


def test_two_splits_of_one_size_years_apart_are_two():
    rows = [_average("2012-01-01", "2012-03-31", "2012-05-01", 100), _average("2012-01-01", "2012-03-31", "2013-05-01", 200),
            _average("2018-01-01", "2018-03-31", "2018-05-01", 300), _average("2018-01-01", "2018-03-31", "2019-05-01", 600)]
    assert [one["by"] for one in back.restated(rows)] == [d("2013-05-01"), d("2019-05-01")]


def test_two_files_that_change_places_are_found_and_two_that_do_not_are_not():
    days = [date.fromordinal(d("2016-04-08").toordinal() + n) for n in range(100)]
    lower, upper = {day: 25.0 for day in days}, {day: 30.0 for day in days}
    crossed = {day: (25.0 if n < 60 else 30.0) for n, day in enumerate(days)}
    other = {day: (30.0 if n < 60 else 25.0) for n, day in enumerate(days)}
    assert back.change_places(crossed, other)["day"] == days[60]
    assert back.change_places(lower, upper) is None
    assert back.change_places(lower, dict(lower)) is None


def test_a_crossing_needs_twenty_days_on_each_side():
    days = [date.fromordinal(d("2016-04-08").toordinal() + n) for n in range(100)]
    one = {day: (25.0 if n < 85 else 30.0) for n, day in enumerate(days)}
    two = {day: (30.0 if n < 85 else 25.0) for n, day in enumerate(days)}
    assert back.change_places(one, two) is None


def test_a_worker_stays_off_the_network_after_it_has_started():
    """The block on the network is lifted when Python throws its holder away, so a worker has to keep hold of it."""
    import subprocess
    import sys
    from pathlib import Path

    code = ("import gc, socket\n"
            "from research.workstreams.phase_2 import market_caps_returns as back\n"
            "back._stay_offline()\n"
            "gc.collect()\n"
            "try:\n"
            "    socket.create_connection(('127.0.0.1', 9), timeout=0.2)\n"
            "except Exception as exc:\n"
            "    print(type(exc).__name__)\n")
    got = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=Path(__file__).resolve().parents[2])
    assert got.stdout.strip().splitlines()[-1:] == ["DryRunCallError"], got.stderr[-500:]


# --- a step one series carries and another does not ---------------------------------------------------------------

def _series(values):
    import pandas as pd

    return pd.Series(values, index=[date.fromordinal(d("2019-05-01").toordinal() + n) for n in range(len(values))])


def test_the_steps_run_inside_a_stretch_and_across_a_join_a_return_crosses_and_not_across_a_cut():
    one, two = _series([10.0, 11.0]), _series([1.0, 1.0, 100.0, 50.0])[2:]
    joined = [{"closes": one, "ends": "joins the next", "link": 1.02}, {"closes": two, "ends": "", "link": None}]
    cut = [{"closes": one, "ends": "no return across", "link": None}, {"closes": two, "ends": "", "link": None}]
    assert {day: round(step, 4) for day, (_, step) in more.steps_of(joined).items()} == {d("2019-05-02"): 1.1, d("2019-05-03"): 1.02, d("2019-05-04"): 0.5}
    assert set(more.steps_of(cut)) == {d("2019-05-02"), d("2019-05-04")}


def test_two_keys_with_one_companys_bars_and_the_day_they_differ():
    days = [date.fromordinal(d("2019-05-01").toordinal() + n) for n in range(30)]
    raw = {day: 30.0 for day in days}
    steps = {day: (before, 1.0) for before, day in zip(days, days[1:])}
    wrong = {**steps, days[20]: (days[19], 2.49)}
    assert more.same_bars(raw, dict(raw)) == days
    assert more.same_bars(raw, {day: 31.0 for day in days}) == []
    assert more.same_bars({day: 30.0 for day in days[:19]}, raw) == []           # 19 days are too few
    assert [one["day"] for one in more.apart(wrong, steps, days)] == [days[20]]
    assert more.apart(steps, steps, days) == []


@pytest.mark.parametrize("step, middle, big", [(0.70, 1.0, True), (0.95, 1.0, False), (0.86, 0.95, False), (0.85, 0.95, True), (2.49, 1.0, True), (1.08, 1.0, False)])
def test_a_move_is_measured_against_the_middle_move_of_the_day(step, middle, big):
    assert more.big_against(step, middle) is big


# --- the bound on a mean IC --------------------------------------------------------------------------------------

def _rho(x, y):
    n, mx, my = len(x), sum(x) / len(x), sum(y) / len(y)
    top = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return top / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y)) if n else 0.0


@pytest.mark.parametrize("places", [1, 2, 3, 4])
def test_the_bound_is_the_largest_change_any_ranking_can_show(places):
    """Every ranking of five names, one name's return moved by `places`: the largest change is the bound, to the last digit."""
    n, before = 5, [1, 2, 3, 4, 5]
    largest = 0.0
    for start in range(1, n - places + 1):
        after = [start + places if r == start else r - 1 if start < r <= start + places else r for r in before]
        for ranks in itertools.permutations(before):
            largest = max(largest, abs(_rho(ranks, after) - _rho(ranks, before)))
    assert bound.largest_change(n, places) == pytest.approx(largest, abs=1e-12)


def test_no_place_moved_changes_nothing_and_no_name_moves_past_the_last():
    assert bound.largest_change(500, 0) == 0.0
    assert bound.largest_change(500, 9999) == bound.largest_change(500, 499)
    assert bound.largest_change(500, 499) == pytest.approx(6 / 501)


def test_the_places_a_return_moves_are_the_names_between_the_two():
    assert bound.places([1.0, 2.0, 3.0, 4.0], 1.5, 3.5) == 2
    assert bound.places([1.0, 2.0, 3.0, 4.0], 3.5, 1.5) == 2
    assert bound.places([1.0, 2.0, 2.0, 4.0], 2.0, 2.0) == 0
    assert bound.places([1.0, 2.0, 3.0, 4.0], 2.0, 3.0) == 2                     # a name level with either end is counted


def test_the_range_of_t_holds_every_change_within_the_bound():
    ics = [0.1, -0.05, 0.02, 0.07, -0.01, 0.03]
    changes = [0.01, 0.0, 0.02, 0.0, 0.0, 0.005]
    n = len(ics)

    def stats(values):
        mean = sum(values) / n
        sd = math.sqrt(sum((v - mean) ** 2 for v in values) / (n - 1))
        return mean, sd, mean / (sd / math.sqrt(n))

    mean, sd, _ = stats(ics)
    low, high = bound.t_range(mean, sd, n, n, changes)
    for signs in itertools.product((-1, 0, 1), repeat=n):
        t = stats([v + s * c for v, s, c in zip(ics, signs, changes)])[2]
        assert low <= t <= high


def test_no_change_leaves_t_where_it_is():
    low, high = bound.t_range(0.02, 0.1, 100, 100, [0.0] * 100)
    assert low == pytest.approx(2.0) and high == pytest.approx(2.0)


@pytest.mark.parametrize("low, high, students, noise, move, clears, could", [
    (0.40, 0.50, 1.98, 2.18, 0.05, False, False), (1.80, 1.95, 1.98, 2.18, 0.05, False, False),
    (1.80, 2.14, 1.98, 2.18, 0.05, False, True), (2.60, 2.90, 1.98, 2.30, 0.05, True, False),
    (2.33, 2.90, 1.98, 2.30, 0.05, True, True), (-2.40, -2.20, 1.98, 2.10, 0.05, True, False)])
def test_a_verdict_could_change_only_where_the_range_reaches_a_bar(low, high, students, noise, move, clears, could):
    assert bound.could_change(low, high, students_bar=students, noise_bar=noise, noise_moves=move, clears=clears) is could


def test_a_day_is_taken_as_wrong_by_the_two_lines_and_for_both_keys():
    moves = [("AAA", "2016-11-01", 0.71), ("BBB", "2020-12-01", 0.86), ("CCC", "2021-02-01", 1.18), ("DDD", "2021-02-01", 1.17)]
    found = {"7_a_handout_the_series_does_not_carry": {"candidates": [{"key": key, "day": day, "against_the_middle": by} for key, day, by in moves]},
             "6_two_keys_one_companys_bars": {"with_a_step_apart": [{"keys": ["EEE", "FFF"], "steps_apart": [{"day": "2019-06-03", "one": 1.1, "two": 2.5},
                                                                                                             {"day": "2019-07-01", "one": 1.01, "two": 1.0}]}]}}
    assert bound.days_taken_as_wrong(found) == [("AAA", d("2016-11-01")), ("CCC", d("2021-02-01")), ("EEE", d("2019-06-03")), ("FFF", d("2019-06-03"))]


def test_the_months_that_look_back_over_a_day():
    as_of = [d("2016-11-30"), d("2016-12-30"), d("2017-01-31"), d("2017-02-28")]
    span = (d("2016-04-08"), d("2016-12-06"))
    assert bound.looks_back_over(as_of, span, months=2) == [d("2016-11-30"), d("2016-12-30"), d("2017-01-31")]
    assert bound.looks_back_over([d("2016-03-31"), d("2016-04-07")], span, months=13) == []
