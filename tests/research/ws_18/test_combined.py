"""WS18-ALL, the average of the two entries' ranks (registry ws_18.yaml; the design, Sections 6 and 12), on made-up filings worked out by hand. Later rows are added and held to change nothing, as in
test_the_two.py."""
from __future__ import annotations

import numpy as np
import pytest
import yaml

from research.lab import feature_tables, registry
from research.lab.features import combination
from research.lab.features.ws_18 import combined, ocfp, rdm
from tests.research.ws_18.made_up import CASH, RESEARCH, values, year

ENTRY = next(entry for entry in yaml.safe_load((registry.FOLDER / "ws_18.yaml").read_text(encoding="utf-8"))["questions"] if entry["id"] == "WS18-ALL")


def month(with_research: int) -> dict:
    """25 names, N00 to N24, whose cash flow rises with the number; the first `with_research` of them file research spending, which falls with it."""
    return {f"N{n:02d}": {CASH: [year(10.0 + n)], **({RESEARCH: [year(90.0 - n)]} if n < with_research else {})} for n in range(25)}


def all_of(companies: dict, **more):
    return values(combined.FEATURE, companies, each=False, **more)


def test_it_is_the_labs_own_combination_of_the_two_in_the_entrys_order():
    made = combined.FEATURE
    assert isinstance(made, combination.Combination) and made.members == (rdm.FEATURE, ocfp.FEATURE)
    assert [one.label.id for one in made.members] == ENTRY["combines"] == ["WS18-RDM", "WS18-OCFP"]
    assert (made.label.id, made.label.workstream, made.label.expected_sign) == ("WS18-ALL", "ws-18", ENTRY["predicted_sign"])
    assert " ".join(ENTRY["definition"].split()) == " ".join(combination.DEFINITION.split())


def test_the_average_of_the_two_ranks_and_half_of_the_one_where_there_is_one():
    got = all_of(month(21))
    for n in range(25):
        flow, research = n / 24 - 0.5, (20 - n) / 20 - 0.5
        assert got[f"N{n:02d}"] == pytest.approx((flow + research) / 2 if n < 21 else flow / 2, abs=1e-12)


def test_an_entry_with_fewer_than_20_names_is_blank_for_all_and_is_still_counted():
    got = all_of(month(19))
    assert [got[f"N{n:02d}"] for n in range(25)] == pytest.approx([(n / 24 - 0.5) / 2 for n in range(25)], abs=1e-12)


def test_a_bank_has_a_value_only_from_research_spending_and_a_property_trust_none():
    both = {CASH: [year(500.0)], RESEARCH: [year(95.0)]}
    got = all_of({**month(21), "BANK": {CASH: [year(500.0)]}, "BANK_R": both, "TRUST": both, "NONE": {}}, codes={"BANK": "6021", "BANK_R": "6021", "TRUST": "6798"})
    assert got["BANK_R"] == pytest.approx(0.5 / 2) and np.isnan(got[["BANK", "TRUST", "NONE"]]).all()
    assert got.notna().sum() == 26


def test_equal_companies_share_a_place():
    got = all_of({**month(21), "TWIN1": {CASH: [year(15.5)], RESEARCH: [year(80.5)]}, "TWIN2": {CASH: [year(46.5)], RESEARCH: [year(241.5)]}}, caps={"TWIN2": 600.0})
    assert got["TWIN1"] == got["TWIN2"] and np.isfinite(got["TWIN1"]) and got.rank()["TWIN1"] == got.rank()["TWIN2"]


def test_the_tables_are_all_that_its_members_read_and_the_labs_own():
    assert set(combined.TABLES) == {"filed_figures", "filed_for", "market_caps", "sic_codes"} <= set(feature_tables.NAMES) and len(combined.TABLES) == 4
