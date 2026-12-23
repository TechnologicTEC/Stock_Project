"""
All long-term debt made from its two parts (research/workstreams/phase_2/filed_debt_total.py), on made-up facts. No data
file is read here.
"""
from __future__ import annotations

import pytest

from research.workstreams.phase_2 import filed_debt_total as total

DAY, OTHER = (None, "2020-12-31"), (None, "2021-12-31")


def test_the_two_parts_are_both_without_leases_or_both_with():
    assert total.PAIRS == (("LongTermDebtNoncurrent", "LongTermDebtCurrent"),
                           ("LongTermDebtAndCapitalLeaseObligations", "LongTermDebtAndCapitalLeaseObligationsCurrent"))
    assert all(("Lease" in later) == ("Lease" in due) for later, due in total.PAIRS)


def test_the_total_is_the_first_pair_with_both_parts_on_the_day():
    without, with_leases = ({DAY: 90.0}, {DAY: 10.0}), ({DAY: 95.0, OTHER: 80.0}, {DAY: 12.0, OTHER: 8.0})

    assert total.made_total([without, with_leases]) == {DAY: 100.0, OTHER: 88.0}


def test_one_part_of_each_pair_makes_nothing():
    """Later part without leases, part due soon with them: a blank, not a mixture. The control beside it has both."""
    assert total.made_total([({DAY: 90.0}, {}), ({}, {DAY: 12.0})]) == {}
    assert total.made_total([({DAY: 90.0}, {DAY: 12.0}), ({}, {})]) == {DAY: 102.0}


@pytest.mark.parametrize("companies, off, expected", [(20, 10.0, True), (20, 10.1, False), (19, 1.0, False), (0, None, False)])
def test_the_pass_rule_is_the_rule_as_written(companies, off, expected):
    assert total.passes({"companies": companies, "off_by_over_1_percent": off}) is expected
