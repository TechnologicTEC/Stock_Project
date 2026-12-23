"""
Are the dividends in the companies' own SEC filings in the fully adjusted
price series? (Plan task 2.9; registry WS00-H2016, added_4_dec_2026 (b):
"dividends first".)

Three pure steps, tested here:
- the dividends a share a company's filings declare, quarter by quarter;
- the dividends the adjusted series implies: a cash dividend shows as a step
  in the series' dividend factor (fully adjusted close over split-adjusted
  close, the same day) on the first day the shares trade without it;
- matching the one against the other.

The series is read as adjustment FACTORS, one day at a time, and one raw close
for each step. No price change is read and no return.
"""
from __future__ import annotations

from datetime import date, timedelta

import pytest

from research.lab import dividends


def _fact(start, end, value, filed, form="10-Q"):
    return {"start": start, "end": end, "val": value, "filed": filed, "form": form}


# --- what the filings declare ---------------------------------------------------------------

def test_quarterly_facts_are_read_as_quarters():
    facts = [_fact("2016-01-01", "2016-03-31", 0.26, "2016-05-03"), _fact("2016-04-01", "2016-06-30", 0.26, "2016-08-02")]

    got = dividends.filed_quarters(facts)

    assert got == [{"start": date(2016, 1, 1), "end": date(2016, 3, 31), "amount": 0.26, "how": "filed"},
                   {"start": date(2016, 4, 1), "end": date(2016, 6, 30), "amount": 0.26, "how": "filed"}]


def test_the_first_filed_value_of_a_quarter_is_the_one_kept():
    # A later report repeats the quarter, sometimes restated for a split. The value as first reported
    # is the one a holder was paid.
    facts = [_fact("2016-01-01", "2016-03-31", 0.13, "2017-05-03"), _fact("2016-01-01", "2016-03-31", 0.26, "2016-05-03")]

    assert [q["amount"] for q in dividends.filed_quarters(facts)] == [0.26]


def test_half_year_and_nine_month_facts_are_not_quarters():
    facts = [_fact("2016-01-01", "2016-06-30", 0.52, "2016-08-02"), _fact("2016-01-01", "2016-09-30", 0.78, "2016-11-02")]

    assert dividends.filed_quarters(facts) == []


def test_a_fourth_quarter_is_the_year_less_the_three_quarters_filed():
    # An annual report gives the year; the fourth quarter is seldom filed on its own.
    facts = [_fact("2016-01-01", "2016-03-31", 0.25, "2016-05-03"), _fact("2016-04-01", "2016-06-30", 0.25, "2016-08-02"),
             _fact("2016-07-01", "2016-09-30", 0.25, "2016-11-02"), _fact("2016-01-01", "2016-12-31", 1.02, "2017-02-20", "10-K")]

    got = dividends.filed_quarters(facts)

    assert got[-1] == {"start": date(2016, 10, 1), "end": date(2016, 12, 31), "amount": pytest.approx(0.27),
                       "how": "the year less its three filed quarters"}


def test_a_year_with_fewer_than_three_quarters_filed_gives_no_fourth_quarter():
    facts = [_fact("2016-01-01", "2016-03-31", 0.25, "2016-05-03"), _fact("2016-01-01", "2016-12-31", 1.0, "2017-02-20", "10-K")]

    assert [q["how"] for q in dividends.filed_quarters(facts)] == ["filed"]


# --- what the adjusted series implies ---------------------------------------------------------

def _series(n_days=60, *, price=50.0, ex=None, amount=0.0, start=date(2016, 1, 4)):
    """Flat raw and split closes at `price`; the fully adjusted close carries one dividend of `amount`
    with ex-day index `ex` (earlier closes scaled by 1 - amount / price), rounded to cents."""
    days = [start + timedelta(days=i) for i in range(n_days)]
    factor = 1 - amount / price if ex is not None else 1.0
    adjusted = [round(price * (factor if ex is not None and i < ex else 1.0), 2) for i in range(n_days)]
    return days, [price] * n_days, [price] * n_days, adjusted


def test_a_dividend_shows_as_one_step_on_its_ex_day_with_its_amount():
    days, raw, split, adjusted = _series(ex=30, amount=0.50)

    got = dividends.implied(days, raw, split, adjusted)

    assert [(d["ex_date"], d["amount"]) for d in got] == [(days[30], pytest.approx(0.50, abs=0.011))]


def test_a_series_with_no_dividend_implies_none():
    assert dividends.implied(*_series()) == []


def test_cent_rounding_alone_is_not_a_dividend():
    days, raw, split, _ = _series()
    adjusted = [50.0 if i % 2 else 49.99 for i in range(len(days))]          # a cent of noise, no step

    assert dividends.implied(days, raw, split, adjusted) == []


def test_a_split_is_not_a_dividend():
    # A 2-for-1 split on day 30: the raw close halves; the split and fully adjusted closes do not move.
    days = [date(2016, 1, 4) + timedelta(days=i) for i in range(60)]
    raw = [100.0 if i < 30 else 50.0 for i in range(60)]

    assert dividends.implied(days, raw, [50.0] * 60, [50.0] * 60) == []


def test_a_dividend_before_a_later_split_is_given_per_share_as_then_traded():
    # 0.50 a share on day 20 while the share traded at 100; a 2-for-1 split on day 40.
    days = [date(2016, 1, 4) + timedelta(days=i) for i in range(60)]
    raw = [100.0 if i < 40 else 50.0 for i in range(60)]
    split = [50.0] * 60
    adjusted = [round(50.0 * (0.995 if i < 20 else 1.0), 2) for i in range(60)]

    got = dividends.implied(days, raw, split, adjusted)

    assert [(d["ex_date"], d["amount"]) for d in got] == [(days[20], pytest.approx(0.50, abs=0.021))]


def test_a_step_says_how_far_a_later_split_magnifies_its_rounding():
    # After a 4-for-1 split the adjusted closes are a quarter of the price then traded, so a cent of
    # rounding in them is four cents in the implied dividend. The step carries that factor.
    days = [date(2016, 1, 4) + timedelta(days=i) for i in range(60)]
    raw = [200.0] * 60
    split = [50.0] * 60                                   # a 4-for-1 split after the last of these days
    adjusted = [round(50.0 * (0.995 if i < 20 else 1.0), 2) for i in range(60)]

    got = dividends.implied(days, raw, split, adjusted)

    assert got[0]["split_factor"] == pytest.approx(4.0)
    assert got[0]["amount"] == pytest.approx(1.0, abs=0.05)


# --- the years the filings give (an extension, 4 Dec 2026) --------------------------------------

def test_a_year_in_the_filings_is_read_as_one_period_first_filed_value_kept():
    facts = [_fact("2017-01-01", "2017-12-31", 2.08, "2018-02-20", "10-K"), _fact("2017-01-01", "2017-12-31", 1.04, "2019-02-20", "10-K"),
             _fact("2017-01-01", "2017-06-30", 1.04, "2017-08-01")]

    got = dividends.filed_years(facts)

    assert got == [{"start": date(2017, 1, 1), "end": date(2017, 12, 31), "amount": 2.08, "how": "a year, as filed"}]


# --- matching ---------------------------------------------------------------------------------

def test_a_dividend_paid_in_a_quarter_went_ex_before_it_was_paid():
    # The filings of some companies give what was PAID in a quarter, not what was declared. Its ex-date
    # is weeks before the payment and can fall in the quarter before.
    paid = [_quarter("2019-01-01", "2019-03-31", 0.67)]
    steps = [_implied("2018-12-06", 0.668)]

    assert dividends.matched(paid, steps)["missing"] == paid                 # the window for declared dividends
    got = dividends.matched(paid, steps, days_before=75, days_after=0)       # the window for paid ones

    assert got["missing"] == [] and got["matched"][0]["ex_date"] == date(2018, 12, 6)

def _quarter(start, end, amount, how="filed"):
    return {"start": date.fromisoformat(start), "end": date.fromisoformat(end), "amount": amount, "how": how}


def _implied(day, amount):
    return {"ex_date": date.fromisoformat(day), "amount": amount}


def test_a_filed_dividend_is_matched_by_a_step_of_that_size_in_or_soon_after_its_quarter():
    filed = [_quarter("2016-01-01", "2016-03-31", 0.26)]

    got = dividends.matched(filed, [_implied("2016-04-12", 0.262)])

    assert got["missing"] == [] and got["matched"][0]["ex_date"] == date(2016, 4, 12)


def test_a_filed_dividend_with_no_step_near_its_size_is_missing():
    filed = [_quarter("2016-01-01", "2016-03-31", 0.26)]

    got = dividends.matched(filed, [_implied("2016-04-12", 0.40)])

    assert [q["amount"] for q in got["missing"]] == [0.26]
    assert [d["amount"] for d in got["not_in_the_filings"]] == [0.40]


def test_a_step_long_after_the_quarter_does_not_count():
    filed = [_quarter("2016-01-01", "2016-03-31", 0.26)]

    got = dividends.matched(filed, [_implied("2016-09-12", 0.26)])

    assert len(got["missing"]) == 1


def test_each_step_answers_one_filed_dividend_only():
    filed = [_quarter("2016-01-01", "2016-03-31", 0.26), _quarter("2016-04-01", "2016-06-30", 0.26)]

    got = dividends.matched(filed, [_implied("2016-05-10", 0.26)])

    assert (len(got["matched"]), len(got["missing"])) == (1, 1)


def test_a_quarter_takes_the_first_step_of_its_size_and_leaves_the_next_for_the_next_quarter():
    # Found on the real data, 4 Dec 2026: with the same dividend every quarter, the step a hair nearer in
    # amount was the NEXT quarter's, and taking it left that quarter with none.
    filed = [_quarter("2017-04-01", "2017-06-30", 0.39), _quarter("2017-07-01", "2017-09-30", 0.39)]
    steps = [_implied("2017-05-31", 0.3880), _implied("2017-08-30", 0.3896)]

    got = dividends.matched(filed, steps)

    assert got["missing"] == []
    assert [m["ex_date"] for m in got["matched"]] == [date(2017, 5, 31), date(2017, 8, 30)]


def test_two_dividends_declared_in_one_quarter_are_matched_by_their_two_steps_together():
    # A filed quarter is the total declared in it: a regular dividend and a special one, say.
    filed = [_quarter("2016-10-01", "2016-12-31", 1.25)]

    got = dividends.matched(filed, [_implied("2016-11-10", 0.25), _implied("2016-12-20", 1.00), _implied("2017-02-10", 0.25)])

    assert got["missing"] == []
    assert (got["matched"][0]["steps"], got["matched"][0]["implied"]) == (2, pytest.approx(1.25))
    assert [d["ex_date"] for d in got["not_in_the_filings"]] == [date(2017, 2, 10)]


def test_a_dividend_too_small_to_see_through_cent_rounding_is_set_aside_not_called_missing():
    filed = [_quarter("2019-01-01", "2019-03-31", 0.01)]

    got = dividends.matched(filed, [])

    assert got["missing"] == [] and [q["amount"] for q in got["too_small_to_judge"]] == [0.01]


def test_a_quarter_with_no_dividend_needs_no_step():
    got = dividends.matched([_quarter("2016-01-01", "2016-03-31", 0.0)], [])

    assert got == {"matched": [], "missing": [], "too_small_to_judge": [], "not_in_the_filings": []}


# --- a period cannot borrow another period's step (the owner, 4 Dec 2026) ------------------------------

def test_a_quarter_cannot_take_the_next_quarters_step_to_make_up_its_total():
    # The fault that hid Cracker Barrel's 2016 and 2018 fourth quarters. The filings give 4.40 for the
    # quarter (a regular and a special dividend); the series has ONE step in July, 3.24. The next quarter
    # declares 1.15 and its step is October's. July's step and October's together come to 4.39, and the
    # matching took the two for the 4.40. October's step is the next quarter's own.
    fourth = _quarter("2016-04-30", "2016-07-29", 4.40)
    next_one = _quarter("2016-07-30", "2016-10-28", 1.15)
    steps = [_implied("2016-07-13", 3.24), _implied("2016-10-12", 1.15)]

    got = dividends.matched([fourth, next_one], steps)

    assert got["missing"] == [fourth]
    assert [(m["start"], m["ex_date"], m["steps"]) for m in got["matched"]] == [(date(2016, 7, 30), date(2016, 10, 12), 1)]
    assert [d["ex_date"] for d in got["not_in_the_filings"]] == [date(2016, 7, 13)]


def test_two_steps_still_answer_one_quarter_when_the_next_quarter_has_its_own():
    # The rule that two dividends declared in one quarter show as two steps stands. It may only use
    # steps that no other filed period answers for by itself.
    filed = [_quarter("2016-10-01", "2016-12-31", 1.25), _quarter("2017-01-01", "2017-03-31", 0.25)]
    steps = [_implied("2016-11-10", 0.25), _implied("2016-12-20", 1.00), _implied("2017-02-10", 0.25)]

    got = dividends.matched(filed, steps)

    assert got["missing"] == [] and got["not_in_the_filings"] == []
    assert [(m["ex_date"], m["steps"]) for m in got["matched"]] == [(date(2016, 11, 10), 2), (date(2017, 2, 10), 1)]


def _eight_equal_quarters_with_the_first_step_gone():
    starts = ["2017-01-01", "2017-04-01", "2017-07-01", "2017-10-01", "2018-01-01", "2018-04-01", "2018-07-01", "2018-10-01"]
    ends = ["2017-03-31", "2017-06-30", "2017-09-30", "2017-12-31", "2018-03-31", "2018-06-30", "2018-09-30", "2018-12-31"]
    filed = [_quarter(a, b, 0.50) for a, b in zip(starts, ends)]
    # Each quarter's dividend goes ex in its last month. The first quarter's (March 2017) is not in the series.
    steps = [_implied(day, 0.50) for day in ("2017-06-10", "2017-09-10", "2017-12-10", "2018-03-10", "2018-06-10",
                                              "2018-09-10", "2018-12-10")]
    return filed, steps


def test_matched_one_year_at_a_time_a_missing_dividend_is_hidden_by_the_next_years_step():
    # Why the count is made over a company's whole filed history. Judged on its own, 2017's last quarter
    # takes the step of March 2018, which is 2018's first quarter's, and nothing is short.
    filed, steps = _eight_equal_quarters_with_the_first_step_gone()

    assert dividends.matched(filed[:4], steps)["missing"] == []
    assert dividends.matched(filed[4:], steps)["missing"] == []


def test_matched_over_the_whole_history_a_missing_dividend_leaves_one_period_short():
    # Every filed period competes for the steps and each step answers one period. A period that takes a
    # later period's step leaves a later period short, so the count cannot lose the missing dividend. It
    # can land on a LATER period than the one truly short: here on the last, not the first.
    filed, steps = _eight_equal_quarters_with_the_first_step_gone()

    whole = dividends.matched(filed, steps)
    first_year, second_year = dividends.of_year(whole, 2017), dividends.of_year(whole, 2018)

    assert len(first_year["missing"]) + len(second_year["missing"]) == 1
    assert second_year["missing"] == [filed[-1]]
    assert (len(first_year["matched"]), len(second_year["matched"])) == (4, 3)


def test_the_periods_of_a_year_are_those_that_end_in_it():
    filed = [_quarter("2016-11-01", "2017-01-31", 0.30), _quarter("2017-02-01", "2017-04-30", 0.01),
             _quarter("2017-11-01", "2018-01-31", 0.30)]
    whole = dividends.matched(filed, [_implied("2016-12-05", 0.30)])

    got = dividends.of_year(whole, 2017)

    assert [m["end"] for m in got["matched"]] == [date(2017, 1, 31)]
    assert [q["end"] for q in got["too_small_to_judge"]] == [date(2017, 4, 30)]
    assert got["missing"] == []
    assert [q["end"] for q in dividends.of_year(whole, 2018)["missing"]] == [date(2018, 1, 31)]
