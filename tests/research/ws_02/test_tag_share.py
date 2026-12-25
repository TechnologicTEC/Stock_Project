"""The count of the tags that WS02-NOA's short-term investments came from (research/workstreams/ws_02/tag_share.py), on made-up filings."""
from __future__ import annotations

import pandas as pd
import pytest

from research.workstreams.ws_02 import tag_share
from tests.research.ws_02.made_up import company, view


def test_a_figure_has_its_tag_a_zero_has_none_and_a_name_with_no_value_is_not_counted():
    got = tag_share.one_month(view({"A": company(), "ZERO": company(without=("short_term_investments",)), "BANK": company(), "EMPTY": {}}, {"BANK": "6021"}))
    assert got["A"] == "ShortTermInvestments" and pd.isna(got["ZERO"]) and list(got.index) == ["A", "ZERO"]


def test_the_shares_are_of_the_figures_and_the_zeros_are_counted_apart():
    got = tag_share.shares([pd.Series(["One", None, "Two"], dtype=object), pd.Series(["One", "One"], dtype=object)])
    assert got == {"values": 5, "read_as_a_figure": 4, "read_as_zero": 1, "share_of_the_figures_by_tag": {"One": 75.0, "Two": 25.0}, "figures_by_tag": {"One": 3, "Two": 1}}


def _on_file(values=5, figures=4, zeros=1) -> tuple[dict, dict]:
    return ({"coverage": {"after": {"each": {"WS02-NOA": {"name_months": values}}}}},
            {"how_noa_is_made": {"short-term investments: figure": figures, "short-term investments: zero": zeros}})


def test_counts_other_than_those_on_file_stop_the_run():
    got = tag_share.shares([pd.Series(["One", None, "Two", "One", "One"], dtype=object)])
    tag_share.hold(got, *_on_file())
    for wrong in ({"values": 6}, {"figures": 3}, {"zeros": 2}):
        with pytest.raises(RuntimeError, match="not those on file"):
            tag_share.hold(got, *_on_file(**wrong))
