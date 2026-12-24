"""The four counts the review cites (research/reviews/ws_02/loose_ends.py), on made-up filings. No return is read."""
from __future__ import annotations

import pandas as pd

from research.reviews.ws_02 import compare, loose_ends
from research.reviews.ws_02 import own_version as own
from tests.research.ws_02 import made_up
from tests.research.ws_02.test_review_what_is_read import OneMonth


def test_the_four_counts_on_made_up_filings():
    companies = {"PLAIN": made_up.company(), "NO_CODE": made_up.company(times=2), "SHELL": made_up.company(assets=(2000.0, 1.0)),
                 "FLAT": made_up.company(inventory=(120.0, 120.0)), "NIL": made_up.company(net_income=(0.0, 80.0))}
    view = made_up.view(companies, {"NO_CODE": None})
    label = made_up.MONTH.label
    tables = own.Tables(view.table("filed_figures"), view.table("filed_for"),
                        pd.DataFrame([(label, made_up.AS_OF, name) for name in companies], columns=["month", "as_of", "key"]),
                        pd.DataFrame([(label, name, "3571") for name in companies if name != "NO_CODE"], columns=["month", "key", "sic"]))
    features, _ = compare.the_workstreams()
    got = loose_ends.read([made_up.MONTH], OneMonth(view), tables, features)
    assert list(got["names_with_no_code"]) == ["NO_CODE"]
    assert got["names_with_no_code"]["NO_CODE"]["member_months"] == 1 and got["names_with_no_code"]["NO_CODE"]["name_months_with_a_value"] == 1
    assert got["names_with_no_code"]["NO_CODE"]["rows_of_figures_in_the_table"] > 0
    large = got["very_large_values"]["WS02-NOA"]
    assert large["name_months"] == 1 and list(large["names"]) == ["SHELL"] and large["names"]["SHELL"]["assets_it_was_divided_by"] == [1.0]
    assert got["very_large_values"]["WS02-GPA"]["name_months"] == 0
    assert got["two_balance_sheets"] == {"name_months_with_assets_a_year_before": 5, "apart_by_over_1_percent": 0, "apart_by_over_5_percent": 0,
                                         "the_middle_one_apart_by": None}
    assert got["exactly_nil"]["values"]["WS02-INVCH"] == 1 and got["exactly_nil"]["name_months_with_a_net_income_of_nil"] == {"NIL": 1}
