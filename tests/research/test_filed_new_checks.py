"""
The two checks of the filed figures added on 24 Dec 2026 (research/workstreams/phase_2/filed_check_no_lookahead.py and
filed_check_extremes.py), on made-up facts. No data file is read here. Each is shown a fault it must see, beside one it lets through.
"""
from __future__ import annotations

from datetime import date

import pandas as pd

from research.lab import filed_figures as filed
from research.workstreams.phase_2 import filed_check_extremes as extremes
from research.workstreams.phase_2 import filed_check_no_lookahead as ahead

D = date.fromisoformat


def fact(start, end, val, filed_on, accn=None):
    return {**({"start": start} if start else {}), "end": end, "val": val, "filed": filed_on, "accn": accn or filed_on, "form": "10-Q"}


def facts(**tags):
    return {"facts": {"us-gaap": {tag: {"units": {"USD": rows}} for tag, rows in tags.items()}}}


COMPANY = facts(NetIncomeLoss=[fact("2021-01-01", "2021-12-31", 100.0, "2022-02-20"), fact("2021-01-01", "2021-03-31", 20.0, "2021-05-01"),
                               fact("2022-01-01", "2022-03-31", 26.0, "2022-05-01"), fact("2021-01-01", "2021-03-31", 5.0, "2023-05-01")],
                Assets=[fact(None, "2021-12-31", 7.0, "2022-02-20"), fact(None, "2022-03-31", 8.0, "2022-05-01")])


def table(found=COMPANY, accepted=None):
    rows = filed.table_rows(found, accepted or {})
    return pd.DataFrame(rows, columns=[name for name in filed.COLUMNS if name != "filings"])


# --- no lookahead --------------------------------------------------------------------------------------------

def test_only_the_filings_public_by_the_day_are_left_by_their_acceptance_day_too():
    left = ahead.public_by(COMPANY, {"2022-02-20": D("2022-03-04")}, D("2022-03-03"))
    after = ahead.public_by(COMPANY, {"2022-02-20": D("2022-03-04")}, D("2022-03-04"))

    assert [row["filed"] for row in left["facts"]["us-gaap"]["NetIncomeLoss"]["units"]["USD"]] == ["2021-05-01"]
    assert [row["val"] for row in after["facts"]["us-gaap"]["Assets"]["units"]["USD"]] == [7.0]


def test_the_table_equals_the_one_built_on_each_day_and_a_figure_dated_too_early_is_seen():
    finished, days = table(), [D("2022-02-19"), D("2022-02-20"), D("2022-05-01"), D("2024-01-01")]

    got = ahead.compare(COMPANY, {}, finished, days)
    assert [one["different"] for one in got] == [0, 0, 0, 0] and [one["rows"] for one in got][-1] == len(finished)
    assert [one["left_out"] for one in got] == [3, 2, 1, 0] and all(one["spoiled_seen"] for one in got[:2])

    early = finished.assign(date=[D("2022-02-19") if day == D("2022-02-20") else day for day in finished["date"]])
    assert ahead.compare(COMPANY, {}, early, days)[0]["different"] > 0


def test_a_figure_a_later_filing_took_away_is_seen():
    """As if the version of 2023 had blanked the twelve months of May 2022."""
    finished = table()
    gone = finished[~((finished["item"] == "net_income") & (finished["kind"] == filed.TWELVE))]

    assert ahead.compare(COMPANY, {}, gone, [D("2022-05-31")])[0]["different"] == 1


def test_a_day_is_drawn_from_every_year_and_the_draw_is_the_same_each_time():
    labels = [f"{year}-{month:02d}" for year in range(2016, 2025) for month in range(1, 13)]

    one = ahead.drawn(labels, "sp500")
    assert [label[:4] for label in one] == [str(year) for year in range(2016, 2025)] and one == ahead.drawn(labels, "sp500") != ahead.drawn(labels, "sp400")


# --- what is still extreme -------------------------------------------------------------------------------------

def handed(item, ratios, **more):
    return pd.DataFrame([{"index": "sp500", "month": "2020-01", "key": f"K{k}", "filings": f"{k:03d}", "item": item, "tag": "T", "period_end": D("2019-12-31"),
                          "known_on": D("2020-02-01"), "value": ratio, "over": 1.0, "ratio": ratio, "stands_in": False, **more} for k, ratio in enumerate(ratios)])


def test_the_strangest_are_far_from_their_own_items_usual_values_and_not_just_large():
    """An item that is usually near 50 is not strange at 51. One that is usually near 0.1 is at 5."""
    usual = handed("revenue", [50 + k / 100 for k in range(200)])
    odd = handed("cash", [0.1 + k / 10000 for k in range(199)] + [5.0])

    got = extremes.strangest(pd.concat([usual, odd], ignore_index=True), most=1)
    assert [(one["item"], one["filings"], one["ratio"]) for one in got] == [("cash", "199", 5.0)]


def test_a_company_is_taken_once_and_an_item_twice_at_most():
    base = [0.1 + k / 10000 for k in range(300)]
    cash, plant = handed("cash", base + [9.0, 8.0, 7.0]), handed("plant", base + [6.0])

    got = extremes.strangest(pd.concat([cash, plant], ignore_index=True), most=10)
    assert [(one["item"], one["filings"]) for one in got][:2] == [("cash", "300"), ("cash", "301")] and ("plant", "300") not in [(one["item"], one["filings"]) for one in got]
    assert sum(one["item"] == "cash" for one in got) == 2 and len({one["filings"] for one in got}) == len(got)


def test_the_largest_and_smallest_name_each_company_once():
    both = pd.concat([handed("cash", [1.0, 2.0, 3.0, 4.0]), handed("cash", [0.5, 2.5, 9.0, 3.9], month="2020-02")], ignore_index=True)

    got = extremes.ends(both, many=2)["cash"]
    assert [one["ratio"] for one in got["largest"]] == [9.0, 4.0] and [one["ratio"] for one in got["smallest"]] == [0.5, 2.0]


def test_what_a_figure_was_made_of_is_listed_with_every_filing_that_gave_it():
    got = extremes.behind(COMPANY, {}, "NetIncomeLoss", D("2022-03-31"), "USD")

    assert {(one["period"], one["value"]) for one in got} == {("2021-01-01 to 2021-12-31", 100.0), ("2021-01-01 to 2021-03-31", 20.0), ("2021-01-01 to 2021-03-31", 5.0),
                                                              ("2022-01-01 to 2022-03-31", 26.0)}
