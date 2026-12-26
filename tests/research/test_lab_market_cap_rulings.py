"""
The rulings of 25 Dec 2026 on the lab's market cap (research/HANDOFF.md, "The rulings on part A" and "Part B's list"). Each test is one line of a ruling, on
made-up figures. Each rule can be left out by name, which is how a changed row is put down to one ruling.
"""
from __future__ import annotations

import hashlib
import json
from datetime import date
from types import SimpleNamespace

import pandas as pd
import pytest

from research.lab import deals, feature_tables, market_cap, share_classes, share_counts, universe
from research.lab.features import filed


def D(text):
    return date.fromisoformat(text)


def fact(on, value, filed_on, form="10-Q", start=None):
    return {"end": on, "val": value, "filed": filed_on, "form": form, **({"start": start} if start else {})}


def facts(cover=(), sheet=(), average=()):
    units = lambda rows: {"units": {"shares": list(rows)}}  # noqa: E731
    return {"facts": {"dei": {"EntityCommonStockSharesOutstanding": units(cover)},
                      "us-gaap": {"CommonStockSharesOutstanding": units(sheet), "WeightedAverageNumberOfSharesOutstandingBasic": units(average)}}}


def values(series):
    return [(str(count["on"]), str(count["filed"]), count["value"]) for count in series]


# --- issue 4: transition reports, for share counts only ----------------------------------------------------------

def test_a_transition_reports_count_is_read_under_both_sources_and_the_average():
    got = facts([fact("2020-01-31", 5, "2020-02-10", "10-KT")], [fact("2020-01-31", 6, "2020-02-10", "10-QT/A")], [fact("2020-01-31", 7, "2020-02-10", "10-QT", "2019-11-01")])
    assert {name: values(series) for name, series in market_cap.counts_from(got).items()} == {
        "cover page": [("2020-01-31", "2020-02-10", 5.0)], "engine tag": [("2020-01-31", "2020-02-10", 6.0)]}
    assert values(share_classes.quarters_average(got)) == [("2020-01-31", "2020-02-10", 7.0)]


def test_the_engines_own_reading_still_leaves_a_transition_report_out():
    from engine.data_sources import edgar_fundamentals

    assert edgar_fundamentals.pit_series_from_facts(facts(sheet=[fact("2020-01-31", 6, "2020-02-10", "10-QT")]))["shares"] == []


# --- issue 5: a count dated after the day it was filed ------------------------------------------------------------

def test_a_count_dated_after_its_filing_day_is_not_read_and_one_dated_that_day_is():
    rows = [fact("2020-09-09", 5, "2019-09-11"), fact("2019-12-05", 6, "2019-12-05")]
    got = market_cap.counts_from(facts(rows, rows))
    assert values(got["cover page"]) == values(got["engine tag"]) == [("2019-12-05", "2019-12-05", 6.0)]


# --- issue 3: an amendment filed by the day replaces the first value ----------------------------------------------

AMENDED = [fact("2018-05-01", 49, "2018-05-09", "10-K"), fact("2018-05-01", 33, "2018-05-16", "10-K/A")]


def test_an_amendments_value_stands_from_the_day_it_was_filed_and_not_before():
    for name in market_cap.SOURCES:
        series = market_cap.counts_from(facts(AMENDED, AMENDED))[name]
        assert share_counts.as_of(series, D("2018-05-15"))["value"] == 49.0 and share_counts.as_of(series, D("2018-05-16"))["value"] == 33.0


def test_a_later_report_that_is_no_amendment_does_not_replace_the_first_value():
    series = market_cap.counts_from(facts([AMENDED[0], fact("2018-05-01", 98, "2018-08-01", "10-Q")]))["cover page"]
    assert values(series) == [("2018-05-01", "2018-05-09", 49.0)]


def test_an_amendment_that_says_the_same_adds_nothing_and_one_filed_the_same_day_wins():
    assert len(market_cap.counts_from(facts([AMENDED[0], fact("2018-05-01", 49, "2018-05-16", "10-K/A")]))["cover page"]) == 1
    assert values(market_cap.counts_from(facts([AMENDED[0], fact("2018-05-01", 33, "2018-05-09", "10-K/A")]))["cover page"]) == [("2018-05-01", "2018-05-09", 33.0)]


def test_an_average_is_replaced_by_its_amendment_too():
    rows = [fact("2018-03-31", 10, "2018-05-01", start="2018-01-01"), fact("2018-03-31", 12, "2018-06-01", "10-Q/A", "2018-01-01")]
    series = share_classes.quarters_average(facts(average=rows))
    assert [share_counts.as_of(series, D(day))["value"] for day in ("2018-05-31", "2018-06-01")] == [10.0, 12.0]


def test_the_count_before_is_the_amended_one_where_the_amendment_was_filed_first():
    series = market_cap.counts_from(facts([*AMENDED, fact("2018-08-01", 34, "2018-08-09")]))["cover page"]
    assert market_cap.count_before(series[-1], series)["value"] == 33.0
    late = [*series[:1], {**series[1], "filed": D("2018-12-01")}, series[-1]]
    assert market_cap.count_before(late[-1], late)["value"] == 49.0


def test_with_the_three_rulings_left_out_the_counts_are_read_as_before():
    rows = [*AMENDED, fact("2019-01-31", 5, "2019-02-10", "10-KT"), fact("2020-09-09", 7, "2019-09-11")]
    got = market_cap.counts_from(facts(rows, rows), rulings=frozenset())
    assert values(got["cover page"]) == values(got["engine tag"]) == [("2018-05-01", "2018-05-09", 49.0), ("2020-09-09", "2019-09-11", 7.0)]


# --- issue 2: no market cap while a count waits --------------------------------------------------------------------

def day_of(rows, as_of, **more):
    counts = market_cap.accepted_counts(market_cap.counts_from(facts(rows)), [])
    return market_cap.v1_on_day(counts=counts, as_of=D(as_of), raw_close=10.0, splits=[], **more)


WAITS = [fact("2020-01-31", 100e6, "2020-02-10"), fact("2020-04-30", 300e6, "2020-05-10"), fact("2020-07-31", 301e6, "2020-08-10")]


def test_while_a_count_waits_there_is_no_market_cap_and_the_row_says_why():
    got = day_of(WAITS, "2020-05-29")
    assert got["market_cap"] is None and got["why"] == market_cap.A_COUNT_WAITS and got["market_cap_unchecked"] == 1e9
    assert day_of(WAITS, "2020-04-30")["market_cap"] == 1e9 and day_of(WAITS, "2020-08-31")["market_cap"] == 3.01e9
    assert day_of(WAITS, "2020-05-29", rulings=market_cap.RULINGS - {market_cap.WAITING})["market_cap"] == 1e9


# --- ruling 1: a deal completed since the count, after an S-4 in the 24 months before --------------------------------

def listed(*rows):
    return deals.read([{"form": form, "filed": D(day), "items": items} for form, day, items in rows])


def test_a_deal_after_the_counts_day_with_an_s4_in_two_years_leaves_the_month_blank_until_a_count_describes_a_later_day():
    known = listed(("S-4/A", "2018-06-01", ""), ("8-K", "2020-03-02", "2.01,9.01"))
    one = [fact("2020-01-31", 100e6, "2020-02-10"), fact("2020-04-30", 150e6, "2020-05-10")]
    got = {day: day_of(one, day, deals=known) for day in ("2020-02-28", "2020-03-02", "2020-04-30", "2020-05-29")}
    assert [day for day, row in got.items() if row["market_cap"] is None] == ["2020-03-02", "2020-04-30"]
    assert got["2020-04-30"]["why"] == market_cap.A_DEAL_SINCE and got["2020-04-30"]["shares"] == 100e6
    assert day_of(one, "2020-04-30", deals=known, rulings=market_cap.RULINGS - {market_cap.DEAL})["market_cap"] == 1e9


@pytest.mark.parametrize("rows", [
    [("8-K", "2020-03-02", "2.01")],                                                 # no S-4
    [("S-4", "2018-03-02", ""), ("8-K", "2020-03-02", "2.01")],                      # 731 days before
    [("S-4", "2020-03-03", ""), ("8-K", "2020-03-02", "2.01")],                      # filed after the deal
    [("S-4", "2019-06-01", ""), ("8-K/A", "2020-03-02", "2.01")],                    # an amendment is not a deal
    [("S-4", "2019-06-01", ""), ("8-K", "2020-03-02", "2.02")],
    [("S-4", "2019-06-01", ""), ("8-K", "2020-01-31", "2.01")]])                     # on the count's own day
def test_what_is_not_such_a_deal_blanks_nothing(rows):
    assert day_of([fact("2020-01-31", 100e6, "2020-02-10")], "2020-04-30", deals=listed(*rows))["market_cap"] == 1e9


def test_the_deal_rule_covers_a_name_on_its_classes_average_too_and_the_lab_and_the_measurement_read_one_rule():
    count = {"value": 100e6, "on": D("2020-01-31"), "filed": D("2020-02-10"), "age_days": 90, "source": share_classes.AVERAGE, "split_since_the_count": 1.0}
    known = listed(("S-4", "2019-06-01", ""), ("8-K", "2020-03-02", "2.01"))
    got = market_cap.v1_on_day(counts=None, as_of=D("2020-04-30"), raw_close=10.0, splits=[], class_ruling="average", class_count=count, deals=known)
    assert got["market_cap"] is None and got["why"] == market_cap.A_DEAL_SINCE

    from research.workstreams.phase_2 import market_caps_deals as measured
    assert (deals.is_deal, deals.after_an_s4, deals.WITHIN) == (measured.is_deal, measured.after_an_s4, measured.TWO_YEARS)


def test_a_figure_outside_the_plausible_range_keeps_its_own_reason():
    assert day_of([fact("2020-01-31", 1e6, "2020-02-10")], "2020-04-30", deals=listed(("S-4", "2019-06-01", ""), ("8-K", "2020-03-02", "2.01")))["why"] == market_cap.IMPLAUSIBLE


def test_the_universe_row_hands_the_deals_on():
    counts = market_cap.accepted_counts(market_cap.counts_from(facts([fact("2020-01-31", 100e6, "2020-02-10")])), [])
    got = universe.row(key="A", universe="sp500", month="2020-05", as_of=D("2020-04-30"), cik="1", sic="100", industry="", counts=counts, bars=[(D("2020-04-30"), 10.0, 5.0)],
                       splits=[], deals=listed(("S-4", "2019-06-01", ""), ("8-K", "2020-03-02", "2.01")))
    assert got["market_cap"] is None and got["no_market_cap_why"] == market_cap.A_DEAL_SINCE and got["share_count_on"] == D("2020-01-31")


# --- rulings 3 and D: a ruling with a day from which it holds ------------------------------------------------------

HEAD = "key,cik,ruling,name_months_without_a_count,report_read,classes_on_its_cover,evidence"


def test_a_row_with_a_day_holds_from_that_day_and_the_row_without_one_before_it(tmp_path):
    table = tmp_path / "rulings.csv"
    table.write_text(f"{HEAD},from_day\nCCL,1,add the classes up,,,,x,\nCCL,1,not a class matter: one company,,,,x,2026-05-07\nABC,2,add the classes up,,,,x,\n", encoding="utf-8")
    got = share_classes.read_rulings(table)
    assert dict(got) == {"CCL": "average", "ABC": "average"}
    assert [share_classes.ruling_on(got, "CCL", D(day)) for day in ("2026-05-06", "2026-05-07", "2026-09-30")] == ["average", None, None]
    assert share_classes.ruling_on(got, "ABC", D("2026-09-30")) == "average" and share_classes.ruling_on(got, "NONE", D("2026-09-30")) is None
    average = [fact("2026-02-28", 1380, "2026-03-27", start="2025-12-01")]
    count = lambda day: share_classes.count_on("CCL", D(day), rulings=got, companyfacts=facts(average=average), from_reports={}, splits=[])  # noqa: E731
    assert count("2026-04-30")["value"] == 1380.0 and count("2026-05-29") is None


def test_a_table_with_no_day_reads_as_before_with_and_without_the_column(tmp_path):
    rows = ["ABC,2,add the classes up,,,,x", "V,3,by hand: class A as converted,,,,x", "BKR,4,not a class matter: not settled,,,,x"]
    for name, head, tail in (("old", HEAD, ""), ("new", f"{HEAD},from_day", ",")):
        (tmp_path / name).write_text("\n".join([head, *(row + tail for row in rows)]) + "\n", encoding="utf-8")
    assert dict(share_classes.read_rulings(tmp_path / "old")) == dict(share_classes.read_rulings(tmp_path / "new")) == {"ABC": "average", "V": "visa"}


def test_two_rows_of_one_key_that_say_no_day_are_refused(tmp_path):
    (tmp_path / "two").write_text(f"{HEAD},from_day\nABC,2,add the classes up,,,,x,\nABC,2,no market cap,,,,x,\n", encoding="utf-8")
    with pytest.raises(ValueError, match="ABC"):
        share_classes.read_rulings(tmp_path / "two")


# --- the two rulings that are rows of the committed tables ----------------------------------------------------------

LISTS = feature_tables.FILED_FOR_RULINGS.parents[1] / "phase-1"


def test_carnivals_rows_give_the_average_to_the_day_the_two_companies_became_one_and_the_cover_count_from_it():
    got = share_classes.read_rulings(LISTS / "share_class_rulings.csv")
    assert [share_classes.ruling_on(got, "CCL", D(day)) for day in ("2016-01-29", "2026-05-06", "2026-05-07", "2026-11-30")] == ["average", "average", None, None]
    assert set(got.dated) == {"CCL"}


def test_under_armours_rows_give_class_a_on_both_sides_and_still_no_return_across_8_april_2016(tmp_path):
    """Made-up closes under the committed rows: class A at 40s in the file asked as UA to 6 Dec 2016 and in the other from 7 Dec, class C at 10s."""
    from research.lab import prices

    between = [date.fromordinal(D("2016-04-11").toordinal() + 20 * n).isoformat() for n in range(12)]           # no gap of over 30 days
    days = ["2016-04-06", "2016-04-07", "2016-04-08", *between, "2016-12-06", "2016-12-07", "2016-12-08"]
    as_ua, own = [41.0, 42.0, 43.0, *[44.0] * 12, 46.0, 17.0, 18.0], [13.0, *[14.0] * 12, 16.0, 47.0, 48.0]
    for folder, closes, on in (("earlier", as_ua, days), ("first", own, days[2:])):
        for kind in ("raw", "all", "split"):
            path = tmp_path / folder / kind / "UAA.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({"key": "UAA", "rows": [[day, close, 5.0] for day, close in zip(on, closes)]}), encoding="utf-8")
    (tmp_path / "none.json").write_text(json.dumps({"each": []}), encoding="utf-8")
    files = prices.Files(first=tmp_path / "first", earlier=tmp_path / "earlier", rulings=LISTS / "series_rulings.csv", pieces=LISTS / "price_pieces.csv",
                         fixes=LISTS / "split_list_fixes.csv", spin_off_factors=tmp_path / "none.json")

    assert [close for _, close, _ in prices.own_bars("UAA", files)] == [41.0, 42.0, 43.0, *[44.0] * 12, 46.0, 47.0, 48.0]
    got = prices.stretches_for("UAA", files)
    assert [(str(min(one["closes"].index)), one["ends"], one["link"]) for one in got] == [
        ("2016-04-06", "no return across", None), ("2016-04-08", "joins the next", 47.0 / 46.0), ("2016-12-07", "end of the bars", None)]
    assert prices.own_splits("UAA", files) == []


# --- issue 12, and what a feature is handed --------------------------------------------------------------------------

def _handed(tmp_path, rows, as_of):
    path = tmp_path / "universe_sp500.parquet"
    pd.DataFrame(rows, columns=["month", "ticker", "sic", "market_cap", "share_count_source", "share_count_age_days"]).to_parquet(path)
    record = tmp_path / "feature_tables.json"
    record.write_text(json.dumps({"sic_codes": {"sp500": {"file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}}}), encoding="utf-8")
    return feature_tables.market_caps(path, record, "sp500", as_of)


def test_johnson_controls_is_blank_through_31_october_2016_and_not_after(tmp_path):
    as_of = {"2016-09": D("2016-08-31"), "2016-10": D("2016-09-30"), "2016-11": D("2016-10-31"), "2016-12": D("2016-11-30")}
    got = _handed(tmp_path, [(month, key, "3585", 7.0, "cover page", 30.0) for month in as_of for key in ("JCI", "ABC")], as_of)
    assert [row.date for row in got.frame.itertuples() if row.key == "JCI"] == [D("2016-11-30")] and sum(got.frame["key"] == "ABC") == 4
    assert got.about["member_months_blank_by_a_ruling"] == 3


def test_a_feature_is_handed_where_a_count_came_from_and_how_old_it_is(tmp_path):
    as_of = {"2020-05": D("2020-04-30")}
    got = _handed(tmp_path, [("2020-05", "A", "1", 7.0, share_classes.AVERAGE, 210.0), ("2020-05", "B", "1", 8.0, "cover page", 12.0)], as_of)
    assert list(got.frame.columns) == ["date", "key", "market_cap", "share_count_source", "share_count_age_days"]
    view = SimpleNamespace(table=lambda name: got.frame, as_of=D("2020-04-30"), keys=lambda: ["A", "B", "NONE"])
    counts = filed.market_cap_counts(view)
    assert list(counts.index) == ["A", "B", "NONE"] and list(filed.market_caps(view))[:2] == [7.0, 8.0]
    assert list(counts["share_count_source"])[:2] == [share_classes.AVERAGE, "cover page"] and list(counts["share_count_age_days"])[:2] == [210.0, 12.0]
    assert counts.loc["NONE"].isna().all()
