"""
The measure of what check 5 found (research/workstreams/phase_2/filed_slips.py): figures at another scale, and figures below zero in a
line that cannot be, on made-up facts. No data file is read here.
"""
from __future__ import annotations

from datetime import date

import pytest

from research.workstreams.phase_2 import filed_check_two_ways as two_ways
from research.workstreams.phase_2 import filed_slips as slips

D = date.fromisoformat


def fact(start, end, val, filed_on):
    return {**({"start": start} if start else {}), "end": end, "val": val, "filed": filed_on, "accn": filed_on, "form": "10-Q"}


def facts(**tags):
    return {"facts": {"us-gaap": {tag: {"units": {"USD": rows}} for tag, rows in tags.items()}}}


def judged(rows, day, item="long_term_debt_total", tag="LongTermDebt"):
    found = facts(**{tag: rows})
    return slips.judge(found, two_ways.second_reading(found), item, D(day))


BEFORE, AFTER = fact(None, "2019-09-30", 2_900.0, "2019-11-01"), fact(None, "2020-03-31", 3_000.0, "2020-05-01")
SLIP = fact(None, "2019-12-31", 2_892_000.0, "2020-02-12")


def test_a_figure_a_thousand_times_too_large_is_a_jump_and_a_later_filing_shows_it():
    """Antero Midstream's shape: the debt in thousands of thousands, given again right in April."""
    again = {**SLIP, "val": 2_892.0, "filed": "2020-04-29", "accn": "again"}

    assert judged([BEFORE, SLIP, again], "2020-03-31") == {"jump": True, "shown": True, "below zero": None}
    assert judged([BEFORE, SLIP, AFTER], "2020-03-31") == {"jump": True, "shown": True, "below zero": None}       # by the next period alone
    assert judged([SLIP, again], "2020-03-31") == {"jump": None, "shown": True, "below zero": None}              # nothing before to hold it to


def test_a_company_that_did_grow_a_thousand_times_is_a_jump_that_nothing_shows_to_be_wrong():
    """A holding company's own balance of $10, then the merged company's."""
    shell, merged, later = fact(None, "2019-09-30", 10.0, "2019-11-01"), fact(None, "2019-12-31", 23e9, "2020-02-12"), fact(None, "2020-03-31", 24e9, "2020-05-01")

    assert judged([shell, merged, later], "2020-03-31") == {"jump": True, "shown": False, "below zero": None}
    assert judged([shell, merged, later], "2020-05-31") == {"jump": False, "shown": False, "below zero": None}


def test_a_jump_whose_next_period_does_not_go_back_to_the_last_is_not_shown():
    """The next period is 125 times below it, and 800 times above the last: the company did change."""
    last, now, following = fact(None, "2019-09-30", 0.5, "2019-11-01"), fact(None, "2019-12-31", 50_000.0, "2020-02-12"), fact(None, "2020-03-31", 400.0, "2020-05-01")

    assert judged([last, now, following], "2020-03-31")["shown"] is False
    assert judged([last, now, {**following, "val": 4.0}], "2020-03-31")["shown"] is True


def test_an_ordinary_change_is_no_jump_and_a_later_correction_is_not_used_by_the_day():
    assert judged([BEFORE, {**SLIP, "val": 2_892.0}, AFTER], "2020-03-31") == {"jump": False, "shown": False, "below zero": None}
    late = fact(None, "2019-09-30", 2_900.0, "2020-04-15")
    assert judged([late, SLIP], "2020-03-31")["jump"] is None                                                       # the earlier period was not public yet


@pytest.mark.parametrize("item, tag, expected", [("depreciation", "DepreciationDepletionAndAmortization", "put together"), ("net_income", "NetIncomeLoss", None)])
def test_a_cost_below_zero_is_seen_and_a_loss_is_not(item, tag, expected):
    """Wynn's shape: the year says 4.7 and its own nine months say 841.9. A net income may be below zero."""
    rows = [fact("2021-01-01", "2021-12-31", 4.7, "2022-02-28"), fact("2021-01-01", "2021-09-30", 841.9, "2021-11-09"), fact("2022-01-01", "2022-09-30", 0.0, "2022-11-09")]

    assert judged(rows, "2022-11-30", item, tag)["below zero"] == expected
    assert judged(rows, "2022-11-30", "shares_sold", "ProceedsFromIssuanceOfCommonStock") is None                     # blank by the ruling: nothing is left to count


def test_a_year_filed_with_the_wrong_sign_is_told_from_one_put_together():
    assert judged([fact("2020-10-01", "2021-09-30", -130.7, "2021-11-12")], "2021-11-30", "depreciation", "DepreciationDepletionAndAmortization")["below zero"] == "as filed"


def test_the_share_of_member_months_at_another_scale_is_given_by_item_and_index():
    count = {("a jump that is shown", "assets", "sp500"): 3, ("shown and no jump", "assets", "sp500"): 1, ("a jump that is not", "assets", "sp500"): 90, ("shown and no jump", "cash", "sp400"): 1}

    got = slips.touched(count, {"sp500": 200, "sp400": 400})
    assert (got["assets"], got["cash"]) == ({"sp500": 2.0, "sp400": 0.0}, {"sp500": 0.0, "sp400": 0.25}) and len(got) == 40


def test_a_blank_is_not_judged():
    assert judged([BEFORE], "2021-03-31") is None
