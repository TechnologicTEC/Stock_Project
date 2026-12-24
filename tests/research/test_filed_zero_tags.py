"""
The other tags a line is filed under (filed-figures-design.md, rules 17 and 18): the search by plain words and the test of one tag, on made-up facts. No data
file is read here.
"""
from __future__ import annotations

import re

import pytest

from research.lab import filed_figures as filed
from research.workstreams.phase_2 import filed_investments_tag as one_tag
from research.workstreams.phase_2 import filed_zero_tags_search as search


def facts(form="10-Q", unit="USD", **tags):
    return {"facts": {"us-gaap": {tag: {"units": {unit: [{**({"start": start} if start else {}), "end": "2021-12-31", "val": val, "filed": "2022-02-20", "accn": "a", "form": form}]}}
                                  for tag, (start, val) in tags.items()}}}


# --- the search ---------------------------------------------------------------------------------------------------

def test_it_has_words_for_every_item_that_may_be_zero():
    assert set(search.WORDS) == filed.MAY_BE_ZERO


def test_a_tag_is_listed_by_its_words_its_kind_and_a_figure_other_than_zero():
    found = facts(InventoryGross=(None, 5.0), InventoryRawMaterials=(None, 0.0), IncreaseDecreaseInInventories=("2021-01-01", 5.0), InventoryNet=(None, 5.0), Assets=(None, 5.0))

    assert search.tags_with_the_words(found, "inventory") == {"InventoryGross"}


def test_a_proxy_statement_another_currency_and_a_dropped_tag_are_not_listed():
    assert search.tags_with_the_words(facts(InventoryGross=(None, 5.0)), "inventory") == {"InventoryGross"}                                  # the control
    assert search.tags_with_the_words(facts(form="DEF 14A", InventoryGross=(None, 5.0)), "inventory") == set()
    assert search.tags_with_the_words(facts(unit="EUR", InventoryGross=(None, 5.0)), "inventory") == set()
    dropped = filed.DROPPED["buybacks"][0]
    assert re.search(search.WORDS["buybacks"], dropped) and search.tags_with_the_words(facts(**{dropped: ("2021-01-01", 5.0)}), "buybacks") == set()


@pytest.mark.parametrize("item, tag", [("long_term_debt", "LongTermNotesPayable"), ("long_term_debt", "DebtAndCapitalLeaseObligations"), ("short_term_borrowings", "CommercialPaper"),
                                       ("short_term_borrowings", "BankOverdrafts"), ("short_term_investments", "AvailableForSaleSecuritiesCurrent"),
                                       ("minority_interest", "RedeemableNoncontrollingInterestEquityCarryingAmount")])
def test_the_words_find_the_tags_the_check_of_ws_02_found(item, tag):
    assert re.search(search.WORDS[item], tag)


# --- the test of one tag --------------------------------------------------------------------------------------------

@pytest.mark.parametrize("companies, apart, expected", [(30, 3, True), (30, 4, False), (29, 0, False), (0, 0, False)])
def test_the_pass_rule_is_the_owners(companies, apart, expected):
    """One case a company: 3 of 30 is just 10%."""
    assert one_tag.judge({k: [0.5 if k < apart else 0.01] for k in range(companies)} | {"none": []})["passes"] is expected


def test_the_share_is_taken_exactly_and_not_as_rounded():
    """1,004 of 10,000 is 10.0% to one decimal."""
    cases = {k: [0.02 if k * 100 + j < 1004 else 0.0 for j in range(100)] for k in range(100)}

    assert one_tag.judge(cases)["over_1_percent_apart"] == 1004 and not one_tag.judge(cases)["passes"]


def test_a_company_is_measured_on_the_days_it_filed_both(monkeypatch):
    lines = facts(AvailableForSaleSecuritiesCurrent=(None, 98.0), MarketableSecuritiesCurrent=(None, 100.0))
    monkeypatch.setattr(one_tag.cover, "_facts_file", lambda cik: lines)
    assert one_tag.one_company("1") == ([-0.02], 0)

    monkeypatch.setattr(one_tag.cover, "_facts_file", lambda cik: facts(AvailableForSaleSecuritiesCurrent=(None, 98.0)))
    assert one_tag.one_company("1") == ([], 0)
