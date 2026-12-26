"""
The lab's market cap, version 1 (the owner, 5 Dec 2026; registry
phase_1_decisions: share_count_rule, share_count_acceptance, share_classes).

The share count on a day:
  - the newer of the cover-page count and the engine's tag, at most 200 days
    old, as before; a count of ZERO is no count;
  - a count that jumps beyond 2x or 0.5x of the last ACCEPTED count is
    pending (rule C with his change), and until it is accepted the last
    accepted count is used while that is in age;
  - a name with more than one class of share gets the count its ruling gives
    (research.lab.share_classes), and no ordinary count;
then scaled for any split since, times the close as traded. Last, his
plausibility check: a market cap outside $0.2 billion to $20 trillion is no
market cap, and the unchecked figure is kept beside it.
"""
from __future__ import annotations

from datetime import date

import pytest

from research.lab import market_cap, share_classes


def _count(on, value, filed):
    return {"on": date.fromisoformat(on), "filed": date.fromisoformat(filed), "value": float(value)}


JAN = _count("2019-01-25", 100_000_000, "2019-01-28")
APR = _count("2019-04-25", 101_000_000, "2019-04-27")
APR_WRONG = _count("2019-04-25", 100_000_000_000, "2019-04-27")
JUL = _count("2019-07-25", 102_000_000, "2019-07-27")


def _counts(cover=(), engine=(), splits=()):
    return market_cap.accepted_counts({"cover page": list(cover), "engine tag": list(engine)}, list(splits))


def _on(day, counts, close=50.0, **more):
    return market_cap.v1_on_day(counts=counts, as_of=date.fromisoformat(day), raw_close=close, splits=more.pop("splits", []), **more)


def test_an_accepted_count_gives_the_market_cap_with_where_it_came_from():
    got = _on("2019-05-31", _counts(cover=[JAN, APR]))

    assert got == {"market_cap": 50.0 * 101_000_000, "market_cap_unchecked": 50.0 * 101_000_000, "shares": 101_000_000.0,
                   "source": "cover page", "how": "the newest count, accepted", "counted_on": date(2019, 4, 25),
                   "filed": date(2019, 4, 27), "age_days": 36, "split_since_the_count": 1.0, "why": None}


def test_while_a_jump_is_pending_there_is_no_market_cap_and_the_row_still_shows_the_last_accepted_count():
    """The owner, 25 Dec 2026: "no market cap while a count waits". Until then the last accepted count was used."""
    got = _on("2019-05-31", _counts(cover=[JAN, APR_WRONG, JUL]))

    assert got["market_cap"] is None and got["why"] == market_cap.A_COUNT_WAITS
    assert got["market_cap_unchecked"] == 50.0 * 100_000_000 and got["counted_on"] == date(2019, 1, 25)
    assert got["how"] == "the last accepted count: the newest is pending" and got["age_days"] == 126


def test_a_pending_count_with_the_last_accepted_one_out_of_age_gives_no_market_cap_and_says_why():
    got = _on("2019-08-14", _counts(cover=[JAN, APR_WRONG]))

    assert got == {"market_cap": None, "why": "the newest count is pending and the last accepted count is over 200 days old"}


def test_the_rule_is_rule_c_with_the_shell_step_and_one_walk_is_one_companys_counts():
    assert (market_cap.ACCEPTANCE_RULE, market_cap.SHELL_UNDER) == ("C", 100_000)
    shell, real = _count("2019-01-25", 100, "2019-01-28"), _count("2019-04-25", 551_000_000, "2019-04-27")

    got = _on("2019-05-31", _counts(cover=[shell, real]))

    assert got["shares"] == 551_000_000.0 and got["how"] == "the newest count, accepted"


def test_a_count_of_zero_is_no_count_and_the_count_before_it_stays_in_use():
    zero = _count("2019-04-25", 0, "2019-04-27")

    got = _on("2019-05-31", _counts(cover=[JAN, zero]))

    assert (got["shares"], got["counted_on"], got["how"]) == (100_000_000.0, date(2019, 1, 25), "the newest count, accepted")
    assert _on("2019-05-31", _counts(cover=[zero])) == {"market_cap": None, "why": "no count filed by the day under either source"}


def test_the_count_is_scaled_for_a_split_since_it_was_made():
    splits = [(date(2019, 5, 15), 2.0)]

    got = _on("2019-05-31", _counts(cover=[JAN, APR], splits=splits), close=25.0, splits=splits)

    assert got["shares"] == 202_000_000.0 and got["split_since_the_count"] == 2.0 and got["market_cap"] == 25.0 * 202_000_000


def test_no_close_gives_no_market_cap():
    assert _on("2019-05-31", _counts(cover=[JAN, APR]), close=None) == {"market_cap": None, "why": "no close on the day"}


# --- names with more than one class of share ------------------------------------------------------------------

CLASS_COUNT = {"value": 635_000_000.0, "on": date(2019, 3, 31), "filed": date(2019, 4, 27), "age_days": 61,
               "source": share_classes.AVERAGE, "split_since_the_count": 1.0}


def test_a_name_with_a_class_ruling_gets_the_rulings_count_and_never_its_ordinary_one():
    got = _on("2019-05-31", _counts(cover=[JAN, APR]), class_ruling="average", class_count=CLASS_COUNT)

    assert got["market_cap"] == 50.0 * 635_000_000 and got["source"] == share_classes.AVERAGE
    assert got["how"] == "the ruling for names with more than one class of share" and got["counted_on"] == date(2019, 3, 31)


def test_the_average_always_wins_also_where_it_is_missing():
    got = _on("2019-05-31", _counts(cover=[JAN, APR]), class_ruling="average", class_count=None)

    assert got == {"market_cap": None, "why": "more than one class of share: its ruling gives no count in age on the day"}


def test_a_name_ruled_no_market_cap_has_none():
    got = _on("2019-05-31", _counts(cover=[JAN, APR]), class_ruling="none", class_count=None)

    assert got == {"market_cap": None, "why": share_classes.NO_MARKET_CAP}


# --- the plausibility check -----------------------------------------------------------------------------------

def test_a_market_cap_outside_the_range_is_no_market_cap_and_the_unchecked_figure_is_kept():
    # The upper line is 20 trillion dollars since 7 Dec 2026 (the owner): at 6 trillion it sat 8% above the
    # largest real market cap, and at 20 trillion it flags exactly the same name-months
    # (results/plausibility_upper_line.json).
    assert market_cap.PLAUSIBLE == (200_000_000.0, 20_000_000_000_000.0)

    small = _on("2019-05-31", _counts(cover=[JAN, APR]), close=1.0)                       # 101 million dollars
    huge = _on("2019-05-31", _counts(cover=[_count("2019-01-25", 1_000_000_000_000, "2019-01-28")]), close=70.0)

    assert small["market_cap"] is None and small["market_cap_unchecked"] == 101_000_000.0
    assert small["why"] == "price x count is outside $0.2 billion to $20 trillion" and small["shares"] == 101_000_000.0
    assert huge["market_cap"] is None and huge["market_cap_unchecked"] == 70.0 * 1_000_000_000_000


def test_a_real_company_that_passes_6_trillion_keeps_its_market_cap():
    got = _on("2019-05-31", _counts(cover=[_count("2019-01-25", 100_000_000_000, "2019-01-28")]), close=70.0)

    assert got["market_cap"] == 7e12 and got["why"] is None


def test_a_market_cap_exactly_on_either_line_is_plausible():
    assert _on("2019-05-31", _counts(cover=[JAN]), close=2.0)["market_cap"] == 200_000_000.0
    assert _on("2019-05-31", _counts(cover=[_count("2019-01-25", 200_000_000_000, "2019-01-28")]), close=100.0)["market_cap"] == 2e13


def test_the_check_is_on_a_class_rulings_count_too():
    thousandth = {**CLASS_COUNT, "value": 290_000.0}                    # an average filed in thousands

    got = _on("2019-05-31", None, class_ruling="average", class_count=thousandth)

    assert got["market_cap"] is None and got["market_cap_unchecked"] == 50.0 * 290_000
    assert got["why"] == "price x count is outside $0.2 billion to $20 trillion"


def test_with_the_check_off_the_figure_is_given_as_it_is():
    got = _on("2019-05-31", _counts(cover=[JAN, APR]), close=1.0, plausible=None)

    assert got["market_cap"] == got["market_cap_unchecked"] == 101_000_000.0 and got["why"] is None


def test_a_company_with_no_facts_file_and_no_class_ruling_has_no_market_cap():
    assert _on("2019-05-31", None) == {"market_cap": None, "why": "no SEC company number or no facts file"}
