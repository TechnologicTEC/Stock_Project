"""WS-18, the check of the share counts before registration (rulings F9 and F11): the entry's value worked out by hand on made-up filings, what
blanks it, how the twenty are drawn, and what the check says of them. No data file and no return is read here."""
from __future__ import annotations

import gzip
import json
from datetime import date
from types import SimpleNamespace

import pandas as pd
import pytest

from research.lab import calendar, filed_figures
from research.lab.features import filed, interface
from research.workstreams.ws_18 import share_counts as sc

D = date.fromisoformat
AS_OF, LATER = D("2022-05-31"), D("2022-06-01")
MONTH = calendar.Month("2022-06", AS_OF, LATER)
COVER, ENGINE = "EntityCommonStockSharesOutstanding", "CommonStockSharesOutstanding"


def company(cover: dict | None = None, engine: dict | None = None) -> dict:
    """SEC's facts of one company: {day counted: (shares, day filed)} for the cover's count and the balance sheet's."""
    def rows(counts):
        return [{"end": end, "val": value, "filed": known, "accn": f"{end}-{known}", "form": "10-Q"} for end, (value, known) in (counts or {}).items()]

    return {"facts": {"dei": {COVER: {"units": {"shares": rows(cover)}}}, "us-gaap": {ENGINE: {"units": {"shares": rows(engine)}}}}}


def values(companies: dict, codes: dict | None = None, splits: dict | None = None) -> pd.DataFrame:
    rows = [{**one, "filings": name} for name, facts in companies.items() for one in filed_figures.table_rows(facts, {})]
    codes = {name: "3571" for name in companies} | (codes or {})
    tables = {"filed_figures": pd.DataFrame(rows, columns=list(filed_figures.COLUMNS)),
              "filed_for": pd.DataFrame([{"date": AS_OF, "key": name, "filings": name} for name in companies]),
              "sic_codes": pd.DataFrame([{"date": AS_OF, "key": name, "sic": code} for name, code in codes.items() if code], columns=["date", "key", "sic"])}
    source = SimpleNamespace(name=lambda key, day, entry: SimpleNamespace(splits=tuple((splits or {}).get(key, ()))))
    view = interface.Panel(source, [MONTH], {MONTH.label: list(companies)}, universe="sp500", tables=tables).at(AS_OF)
    return sc.nsi(filed.figures(view, "shares_cover_page"), filed.figures(view, "shares_engine_tag"), sc.codes_of(view))


NOW, BEFORE = "2022-04-29", "2021-04-30"
COVER_90 = {NOW: (90.0, "2022-05-05"), BEFORE: (100.0, "2021-05-06")}
ENGINE_80 = {"2022-03-31": (80.0, "2022-05-05"), "2021-03-31": (100.0, "2021-05-06")}


def test_fewer_shares_is_a_higher_value_and_the_cover_comes_first():
    got = values({"AAA": company(COVER_90, ENGINE_80)}).loc["AAA"]
    assert got["value"] == pytest.approx(0.10) and got["item"] == "shares_cover_page"
    assert (got["period_end"], got["before_period_end"], got["now"], got["before"]) == (D(NOW), D(BEFORE), 90.0, 100.0)


def test_where_the_cover_lacks_either_count_the_balance_sheet_gives_both():
    one_cover = {NOW: (90.0, "2022-05-05")}
    got = values({"AAA": company(one_cover, ENGINE_80), "BBB": company(one_cover, {"2022-03-31": (80.0, "2022-05-05")})})
    assert got.at["AAA", "value"] == pytest.approx(0.20) and got.at["AAA", "item"] == "shares_engine_tag"
    assert pd.isna(got.at["BBB", "value"]) and got.at["BBB", "why_blank"] == "no item has both counts"


def test_a_count_filed_after_the_day_is_not_seen():
    late = {**COVER_90, "2022-05-30": (50.0, "2022-06-01"), "2021-05-31": (100.0, "2021-06-01")}
    assert values({"AAA": company(late)}).at["AAA", "value"] == pytest.approx(0.10)


@pytest.mark.parametrize("now, why", [(200.0, None), (50.0, None), (200.1, "more than double or less than half"), (49.9, "more than double or less than half"),
                                      (0.0, "a count of zero")])
def test_double_and_half_are_kept_and_more_is_blank_and_no_other_item_is_tried(now, why):
    got = values({"AAA": company({NOW: (now, "2022-05-05"), BEFORE: (100.0, "2021-05-06")}, ENGINE_80)}).loc["AAA"]
    assert (got["why_blank"] == why) if why else (got["value"] == pytest.approx(1 - now / 100) and got["why_blank"] is None)
    assert pd.isna(got["value"]) == bool(why)


def test_property_trusts_are_blank_and_banks_and_names_with_no_code_are_kept():
    got = values({"REIT": company(COVER_90), "BANK": company(COVER_90), "NONE": company(COVER_90)}, codes={"REIT": "6798", "BANK": "6021", "NONE": None})
    assert got["value"].notna().to_dict() == {"REIT": False, "BANK": True, "NONE": True}
    assert got.at["REIT", "why_blank"] == "a property trust"


def test_a_split_between_the_two_counts_is_no_issuance():
    doubled = {NOW: (180.0, "2022-05-05"), "2022-01-31": (90.0, "2022-02-05"), BEFORE: (100.0, "2021-05-06")}
    assert values({"AAA": company(doubled)}, splits={"AAA": [(D("2022-03-01"), 2.0)]}).at["AAA", "value"] == pytest.approx(0.10)


def test_a_count_from_before_the_split_list_is_blank_and_the_first_day_itself_is_not():
    cover = pd.DataFrame({"value": [90.0, 90.0], "before": [100.0, 100.0], "period_end": [D("2017-01-02"), D("2017-01-03")],
                          "before_period_end": [D("2016-01-03"), D("2016-01-04")]}, index=["OLD", "NEW"])
    engine = cover.assign(before_period_end=[D("2016-01-10")] * 2)
    got = sc.nsi(cover, engine, pd.Series({"OLD": "3571", "NEW": "3571"}))
    assert got.at["OLD", "why_blank"] == "a count from before the split list" and got.at["NEW", "value"] == pytest.approx(0.10)


def drawn_from(*rows) -> pd.DataFrame:
    names = ["key", "month", "value", "filings", "item", "period_end", "before_period_end"]
    return pd.DataFrame(rows, columns=names)


def test_the_farthest_are_drawn_either_side_and_a_pair_that_stands_in_several_months_is_one():
    a, b = D("2020-01-31"), D("2019-02-01")
    got = sc.farthest(drawn_from(("CCC", "2020-03", -0.5, "3", "cover", a, b), ("BBB", "2020-03", 0.5, "2", "cover", a, b), ("BBB", "2020-02", 0.5, "2", "cover", a, b),
                                 ("BBB", "2020-06", 0.4, "2", "cover", D("2020-04-30"), b), ("AAA", "2020-03", -0.9, "1", "cover", a, b),
                                 ("DDD", "2020-03", 0.1, "4", "cover", a, b), ("EEE", "2020-03", float("nan"), "5", "cover", a, b)), 4)
    assert list(got["key"]) == ["AAA", "BBB", "CCC", "BBB"] and list(got["value"]) == [-0.9, 0.5, -0.5, 0.4]
    assert list(got["months"]) == [1, 2, 1, 1] and list(got["first_month"]) == ["2020-03", "2020-02", "2020-03", "2020-06"]


@pytest.mark.parametrize("said, verdict", [((100.0, 50.0), "right"), ((100.0, 62.0), "right"), ((100.0, 63.0), "wrong"), ((100.0, 150.0), "wrong"),
                                           ((None, 50.0), "not checked"), ((100.0, None), "not checked")])
def test_a_value_is_right_where_the_filings_change_is_within_a_quarter_of_it(said, verdict):
    assert sc.judged(0.50, *said) == verdict


def test_the_reports_of_a_count_is_the_one_that_first_made_it_public():
    rows = [{"end": NOW, "val": 91.0, "filed": "2022-06-20", "accn": "later", "form": "10-Q/A"}, {"end": NOW, "val": 90.0, "filed": "2022-05-05", "accn": "first", "form": "10-Q"},
            {"end": NOW, "val": 90.0, "filed": "2022-05-01", "accn": "not read", "form": "8-K"}]
    facts = {"facts": {"dei": {COVER: {"units": {"shares": rows}}}}}
    assert sc.report_of(facts, {}, f"dei:{COVER}", D(NOW)) == {"accession": "first", "form": "10-Q", "filed": "2022-05-05", "as_filed": 90.0}


def test_the_company_numbers_of_a_set_of_filings():
    assert sc.parts_of("0000000001") == (("0000000001", None),)
    assert sc.parts_of("0000000001 to 2019-08-01+0000000002") == (("0000000001", D("2019-08-01")), ("0000000002", None))


def test_a_document_is_on_disk_and_an_index_page_or_a_filing_list_is_not_one(tmp_path, monkeypatch):
    monkeypatch.setenv("RESEARCH_DATA_ROOT", str(tmp_path))
    root = tmp_path / "raw" / "edgar_phase1"
    for name in ("annual_reports/CIK0000000001_0000000001-20-000001.head.htm", "filings_read/CIK0000000001_0000000001-20-000002_a_b.htm",
                 "filings_read/CIK0000000001_0000000001-20-000002_index.json", "filings_read/more/CIK0000000002_0000000002-20-000001_whole.txt",
                 "filings_read/more/CIK0000000002-submissions-001.json", "filings_read/more/MANIFEST.json"):
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text("x", encoding="utf-8")
    assert sc.documents() == {"0000000001": {"0000000001-20-000001": ["annual_reports/CIK0000000001_0000000001-20-000001.head.htm"],
                                             "0000000001-20-000002": ["filings_read/CIK0000000001_0000000001-20-000002_a_b.htm"]},
                              "0000000002": {"0000000002-20-000001": ["filings_read/more/CIK0000000002_0000000002-20-000001_whole.txt"]}}


def test_a_filing_list_is_read_from_the_recent_page_and_the_older_ones(tmp_path, monkeypatch):
    monkeypatch.setenv("RESEARCH_DATA_ROOT", str(tmp_path))

    def page(number: str) -> dict:
        return {"accessionNumber": [number], "form": ["10-Q"], "filingDate": ["2020-05-01"], "primaryDocument": [f"{number}.htm"], "size": [7]}

    for name, body in (("edgar/submissions/CIK0000000001.submissions.json.gz", {"filings": {"recent": page("new")}}),
                       ("edgar_phase1/submissions_older/CIK0000000001-submissions-001.submissions.json.gz", page("old"))):
        path = tmp_path / "raw" / name
        path.parent.mkdir(parents=True)
        path.write_bytes(gzip.compress(json.dumps(body).encode()))
    got = sc.filing_list("0000000001")
    assert sorted(got) == ["new", "old"] and got["old"] == {"form": "10-Q", "filed": "2020-05-01", "main_document": "old.htm", "bytes": 7}


def verdicts(right: int, wrong: int, unchecked: int) -> list[str]:
    return ["right"] * right + ["wrong"] * wrong + ["not checked"] * unchecked


@pytest.mark.parametrize("one, other, says", [
    ((15, 0, 5), (10, 5, 5), {"goes on": True, "fewer than fifteen held": [], "more than five wrong": []}),
    ((14, 0, 6), (20, 0, 0), {"goes on": False, "fewer than fifteen held": ["sp500"], "more than five wrong": []}),
    ((20, 0, 0), (14, 6, 0), {"goes on": False, "fewer than fifteen held": [], "more than five wrong": ["sp400"]}),
    ((3, 6, 11), (0, 0, 20), {"goes on": False, "fewer than fifteen held": ["sp500", "sp400"], "more than five wrong": ["sp500"]})])
def test_what_the_check_says(one, other, says):
    assert sc.outcome({"sp500": verdicts(*one), "sp400": verdicts(*other)}) == says


def test_the_request_names_each_missing_report_once():
    here = {"accession": "a", "on_disk": ["a.htm"]}
    gone, other = {"accession": "b", "on_disk": []}, {"accession": "c", "on_disk": []}
    values_ = [{"verdict": "not checked", "report_now": gone, "report_before": here}, {"verdict": "not checked", "report_now": other, "report_before": gone},
               {"verdict": "right", "report_now": {"accession": "d", "on_disk": []}, "report_before": here}]
    assert [one["accession"] for one in sc.missing(values_)] == ["b", "c"]
