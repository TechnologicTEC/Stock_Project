"""WS-18, the second check of the share counts (ruling F13): which values are drawn, one for each company, which reports they lack, and what the check says of them.
No data file and no return is read here."""
from __future__ import annotations

from datetime import date

import pandas as pd
import pytest

from research.workstreams.ws_18 import share_counts_second as second

D = date.fromisoformat
A, B = D("2020-01-31"), D("2019-02-01")


def rows(*each) -> pd.DataFrame:
    return pd.DataFrame(each, columns=["key", "month", "value", "filings", "item", "period_end", "before_period_end"])


def test_only_values_above_zero_are_drawn_the_largest_first():
    got = second.largest(rows(("AAA", "2020-03", -0.9, "1", "cover", A, B), ("BBB", "2020-03", 0.1, "2", "cover", A, B), ("CCC", "2020-03", 0.4, "3", "cover", A, B),
                              ("DDD", "2020-03", 0.0, "4", "cover", A, B), ("EEE", "2020-03", float("nan"), "5", "cover", A, B)))
    assert list(got["key"]) == ["CCC", "BBB"]


def test_a_company_is_drawn_once_with_its_largest_value_and_every_month_it_stands_in():
    got = second.largest(rows(("AAA", "2020-03", 0.30, "1", "cover", A, B), ("AAA", "2020-06", 0.35, "1", "cover", D("2020-04-30"), B), ("AAA", "2020-07", 0.35, "1", "cover", D("2020-04-30"), B),
                              ("BBB", "2020-03", 0.20, "2", "cover", A, B)))
    assert list(got["key"]) == ["AAA", "BBB"] and list(got["value"]) == [0.35, 0.20]
    assert got.loc[0, ["months", "first_month", "last_month"]].tolist() == [2, "2020-06", "2020-07"]


def test_two_tickers_of_one_company_are_one_company_and_so_is_one_ticker_under_two_sets_of_filings():
    got = second.largest(rows(("NEW", "2020-03", 0.40, "0000000001 to 2019-08-01+0000000002", "cover", A, B), ("OLD", "2020-03", 0.39, "0000000002", "cover", A, B),
                              ("SAME", "2020-03", 0.30, "0000000003", "cover", A, B), ("SAME", "2020-05", 0.29, "0000000004", "cover", A, B), ("ZZZ", "2020-03", 0.10, "0000000005", "cover", A, B)))
    assert list(got["key"]) == ["NEW", "SAME", "ZZZ"]


def test_equal_values_go_by_the_key_then_the_month_and_ten_are_drawn():
    many = [(f"K{n:02d}", "2020-03", 0.2, f"{n:010d}", "cover", A, B) for n in range(12, 0, -1)]
    assert list(second.largest(rows(*many))["key"]) == [f"K{n:02d}" for n in range(1, 11)]
    twice = rows(("AAA", "2020-06", 0.2, "1", "cover", D("2020-04-30"), B), ("AAA", "2020-03", 0.2, "1", "cover", A, B))
    assert list(second.largest(twice)["month"]) == ["2020-03"]


def report(number: str, *files: str) -> dict:
    return {"accession": number, "on_disk": list(files), "main_document": f"{number}.htm"}


def test_the_reports_lacked_are_every_drawn_values_two_less_those_on_disk_each_once():
    drawn = [{"report_now": report("b"), "report_before": report("a", "a.htm")}, {"report_now": report("c"), "report_before": report("b")}]
    assert [one["accession"] for one in second.lacked(drawn)] == ["b", "c"]


def verdicts(right: int, wrong: int, unchecked: int) -> list[str]:
    return ["right"] * right + ["wrong"] * wrong + ["not checked"] * unchecked


@pytest.mark.parametrize("one, other, says", [
    ((8, 0, 2), (6, 2, 2), {"goes on": True, "fewer than eight held": [], "more than two wrong": []}),
    ((7, 0, 3), (10, 0, 0), {"goes on": False, "fewer than eight held": ["sp500"], "more than two wrong": []}),
    ((10, 0, 0), (7, 3, 0), {"goes on": False, "fewer than eight held": [], "more than two wrong": ["sp400"]})])
def test_what_the_second_check_says(one, other, says):
    assert second.outcome({"sp500": verdicts(*one), "sp400": verdicts(*other)}) == says


def test_the_months_are_shared_out_with_none_lost_and_none_twice():
    labels = [f"m{n}" for n in range(101)]
    shared = second.shares_of(labels, 3)
    assert [label for part in shared for label in part] == labels and len(shared) == 3
