"""WS-02: the count of what SEC's facts on disk hold, on made-up facts. No file is read here."""
from __future__ import annotations

from datetime import date

from research.workstreams.ws_02 import facts_on_disk as fd

D = date.fromisoformat
DAY = D("2022-05-31")


def _facts(tag: str, rows: list) -> dict:
    return {"facts": {"us-gaap": {tag: {"units": {"USD": [{**({"start": s} if s else {}), "end": e, "val": 5.0, "filed": f, "accn": f, "form": "10-K"}
                                                          for s, e, f in rows]}}}}}


def test_a_balance_and_twelve_months_are_read():
    assert fd.figures(_facts("Assets", [(None, "2021-12-31", "2022-02-20")]), "Assets", False) == [(D("2022-02-20"), D("2021-12-31"))]
    year = _facts("NetIncomeLoss", [("2021-01-01", "2021-12-31", "2022-02-20"), ("2021-10-01", "2021-12-31", "2022-02-20")])
    assert fd.figures(year, "NetIncomeLoss", True) == [(D("2022-02-20"), D("2021-12-31"))]                  # a quarter alone is no twelve months


def test_the_years_back_by_its_own_tag_and_by_any():
    new = [(D("2022-02-20"), D("2021-12-31")), (D("2021-02-20"), D("2020-12-31"))]
    old = [(D("2020-02-20"), D("2019-12-31")), (D("2017-02-20"), D("2016-12-31"))]

    assert fd.back([new, old], DAY) == (True, {1}, {1, 2, 5})
    assert fd.back([old], DAY) == (False, set(), set())                                                     # nothing in date
    assert fd.back([new], D("2022-02-19")) == (False, set(), set())                                         # not filed yet


def test_gross_profit_is_made_where_both_parts_have_the_period():
    sales, cost = [(D("2022-02-20"), D("2021-12-31")), (D("2021-02-20"), D("2020-12-31"))], [(D("2022-03-01"), D("2021-12-31"))]

    assert fd.made({"own": [[]], "sales": [sales], "cost": [cost]}) == [[], [(D("2022-03-01"), D("2021-12-31"))]]


def test_the_shares_and_the_two_versions():
    yes, now_only = (True, {1, 2}, {1, 2}), (True, set(), set())
    full = {"gross_profit": yes, "overheads": yes, "receivables": yes, "inventory": yes, "payables": now_only, "accrued costs": yes,
            "change in receivables, cash flow statement": now_only, "change in payables, cash flow statement": now_only}
    got = fd.counted([("2016", full), ("2016", {}), ("2017", {"gross_profit": yes}), ("2017", {})])

    assert got["member_months_not_financial"] == 4
    assert got["lines"]["accrued costs"] == {"now": 25.0, "and_a_year_before": 25.0, "now_by_year": {"2016": 50.0, "2017": 0.0}}
    assert got["depth"]["gross_profit"]["now"] == 50.0 and got["depth"]["gross_profit"]["same_tag"] == {1: 50.0, 2: 50.0, 3: 0.0, 4: 0.0, 5: 0.0}
    cash = got["cash_based_profitability"]
    assert cash["gross_profit_and_overheads"] == 25.0 and cash["cash_flow_version"] == 25.0
    assert cash["balance_sheet_of_those_how_many_of_the_six_changes"][3] == 100.0 and cash["of_those_each_change"]["payables"] == 0.0
