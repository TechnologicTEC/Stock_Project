"""
The changes proposed to the item list (research/workstreams/phase_2/filed_items_proposals.py): how a balance is made from
two, and how the list as it stands is held to the one proposed, on made-up facts. No data file is read here.
"""
from __future__ import annotations

from datetime import date

import pytest

from research.workstreams.phase_2 import filed_items_proposals as proposals
from research.workstreams.phase_2 import filings_coverage as cover


def _row(end, val, filed):
    return {"end": end, "val": val, "filed": filed, "form": "10-Q", "accn": "a"}


def test_a_balance_made_from_two_is_of_one_day_and_dated_by_the_later():
    total, part = [_row("2020-12-31", 100.0, "2021-02-01")], [_row("2020-12-31", 10.0, "2021-02-20")]

    steps = cover.balances(proposals.made_rows(total, part, sign=-1))

    assert cover.known(steps, date(2021, 2, 19)) is None                    # the second piece is not filed yet
    assert cover.known(steps, date(2021, 2, 20)) == (date(2020, 12, 31), 90.0)


def test_a_balance_is_not_made_from_two_days():
    assert proposals.made_rows([_row("2020-12-31", 100.0, "2021-02-01")], [_row("2020-09-30", 10.0, "2020-11-01")], sign=1) == []


def test_each_piece_of_a_made_balance_is_as_first_filed():
    total = [_row("2020-12-31", 105.0, "2022-02-01"), _row("2020-12-31", 100.0, "2021-02-01")]

    got = proposals.made_rows(total, [_row("2020-12-31", 10.0, "2021-02-01")], sign=1)

    assert [(one["end"], one["val"], one["filed"]) for one in got] == [("2020-12-31", 110.0, "2021-02-01")]


def test_a_period_belongs_to_the_first_tag_that_has_it():
    got = proposals.by_tag_used({"first": {"p1": 1.0}, "second": {"p1": 2.0, "p2": 3.0}, "third": {"p1": 9.0}})

    assert got == {"first": {"p1": 1.0}, "second": {"p2": 3.0}, "third": {}}


@pytest.mark.parametrize("now, proposed, expected", [
    ((0, "d", 100.0), (1, "d", 100.5), {"now", "proposed"}),                # under 1%: not moved
    ((0, "d", 100.0), (1, "d", 120.0), {"now", "proposed", "moved"}),
    ((0, "d", 100.0), None, {"now"}),
    (None, (0, "d", 5.0), {"proposed"}),
    (None, None, set())])
def test_a_member_month_is_covered_by_each_list_or_not_and_moved_where_both_have_a_figure(now, proposed, expected):
    assert proposals.compared_months(now, proposed) == expected


def test_every_proposed_tag_is_on_the_list_today_or_made_from_two_that_are():
    lists = {**cover.FLOWS, **cover.BALANCES}

    for item, tags in proposals.PROPOSED.items():
        for tag in tags:
            pieces = proposals.MADE[tag][:2] if tag in proposals.MADE else (tag,)
            assert all(piece in set().union(*lists.values()) for piece in pieces), (item, tag)
            assert tag in proposals.MADE or tag in lists[item], (item, tag)
