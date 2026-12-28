"""
Part B of the market caps (25 Dec 2026): the SEC calls the rulings name (research/workstreams/phase_2/market_caps_filings.py), and a second result under a
name of its own. Made-up figures only: no file of data is read and no call is made.
"""
from __future__ import annotations

import json
from datetime import date

import pytest

from research.workstreams.phase_2 import feature_tables_record as record
from research.workstreams.phase_2 import market_caps_average_rows as average_rows
from research.workstreams.phase_2 import market_caps_checks as checks
from research.workstreams.phase_2 import market_caps_deals as deals
from research.workstreams.phase_2 import market_caps_table_changes as changes
from research.workstreams.phase_2 import market_caps_filings as filings
from research.workstreams.phase_2 import market_caps_ic_bound as bound


def d(text):
    return date.fromisoformat(text)


# --- a second result under a name of its own ----------------------------------------------------------------------

def test_a_result_keeps_its_name_unless_another_is_given():
    assert deals.result_path([], deals.RESULT) == deals.RESULT
    assert deals.result_path(["as=market_caps_deals_full_lists"], deals.RESULT) == deals.RESULT.with_name("market_caps_deals_full_lists.json")


@pytest.mark.parametrize("words", [["full"], ["as="], ["as=../x"], ["as=a", "as=b"]])
def test_a_word_the_script_does_not_know_stops_it(words):
    with pytest.raises(SystemExit):
        deals.result_path(words, deals.RESULT)


def test_the_bound_for_under_armour_alone_takes_a_name_too():
    assert bound.asked([]) == (False, bound.RESULT)
    assert bound.asked(["UAA"]) == (True, bound.RESULT.with_name("market_caps_ic_bound_uaa.json"))
    assert bound.asked(["UAA", "as=market_caps_ic_bound_uaa_run2"]) == (True, bound.RESULT.with_name("market_caps_ic_bound_uaa_run2.json"))
    with pytest.raises(SystemExit):
        bound.asked(["DWDP"])


# --- the changed rows, each put down to one ruling, and the standing checks ----------------------------------------

def row(ticker="A", day="2020-01-31", **more):
    return {"date": d(day), "ticker": ticker, "close": 10.0, "adv_dollar": 5.0, "sector": None, "market_cap": 100.0, "share_count_on": d("2019-12-31"), **more}


def test_a_blank_is_the_same_as_a_blank_and_a_number_the_same_within_a_hair():
    assert changes.differs(row(), row(market_cap=100.0 * (1 + 1e-13), sector=float("nan"))) == []
    assert changes.differs(row(), row(market_cap=None, share_count_on=d("2020-01-01"))) == ["market_cap", "share_count_on"]


def test_only_the_columns_of_the_market_cap_may_change_and_under_armours_close_on_its_eight_days():
    moved = ["market_cap", "close", "adv_dollar"]
    assert changes.not_allowed(row("UAA", "2016-04-29"), moved) == changes.not_allowed(row("UAA", "2016-11-30"), moved) == []
    assert changes.not_allowed(row("UAA", "2017-01-31"), moved) == changes.not_allowed(row("A", "2016-04-29"), moved) == ["close", "adv_dollar"]
    assert changes.not_allowed(row("UAA", "2016-04-29"), ["sector"]) == ["sector"]


def test_a_row_is_put_down_to_the_last_ruling_that_changed_it():
    states = [row(), row(), row(market_cap=90.0), row(market_cap=90.0), row(market_cap=None)]
    assert changes.put_down(states, ["one", "two", "three", "four"]) == ("four", ["two", "four"])
    assert changes.put_down([row(), row()], ["one"]) == (None, [])


def test_what_a_change_is_called():
    none = row(market_cap=None)
    assert [changes.kind(*pair) for pair in ((row(), none), (none, row()), (row(), row(market_cap=5.0)), (none, none), (row(), row(close=1.0)))] == [
        changes.BLANK, changes.NOW_THERE, changes.ANOTHER, changes.SAME, changes.SAME]


def test_the_groups_hold_every_key_once():
    keys = {f"K{n}" for n in range(65)}
    groups = changes.in_groups(keys)
    assert [len(group) for group in groups] == [30, 30, 5] and {key for group in groups for key in group} == keys


# --- ruling F: a month at another scale, and the months let through one by one --------------------------------------

@pytest.mark.parametrize("ratio, scale", [(1000.0, 1e3), (801.0, 1e3), (1249.0, 1e3), (799.0, None), (1251.0, None), (0.001, 1e-3), (1.1e6, 1e6), (0.9e-6, 1e-6), (1.0, None), (1.5, None), (30.0, None)])
def test_another_scale_is_about_a_thousand_or_a_million_times_within_the_checks_own_band(ratio, scale):
    assert checks.scale_of(ratio) == scale


def test_a_count_is_in_line_with_the_companys_other_filed_counts_by_their_middle_one():
    assert checks.in_line(100.0, [90.0, 101.0, 100_000.0]) is True
    assert checks.in_line(100_000.0, [90.0, 101.0, 100_000.0]) is False
    assert checks.in_line(100.0, [100.0, 100.0]) is False                        # two others are too few to say it


def test_earnings_per_share_say_which_of_the_two_is_at_fault():
    assert checks.sides_with_the_average(98.0, 100.0, 0.1) is False
    assert checks.sides_with_the_average(0.098, 100.0, 0.1) is True
    assert checks.sides_with_the_average(None, 100.0, 0.1) is False              # nothing filed to ask: the ruling's two conditions decide


def month(**more):
    return {"ratio": 1000.0, "shares": 100.0, "average": 0.1, "others": [99.0, 100.0, 101.0], "by_earnings": 100.0, **more}


def test_a_month_passes_as_another_scale_only_where_the_average_is_the_one_at_fault():
    assert checks.another_scale(month()) is True
    assert checks.another_scale(month(ratio=1.5)) is False                       # not another scale: read
    assert checks.another_scale(month(others=[0.1, 0.1, 0.1])) is False          # the lab's count is the one out of line
    assert checks.another_scale(month(others=[])) is False
    assert checks.another_scale(month(by_earnings=0.1)) is False                 # every count of the file is a thousand times off, and the earnings say so
    assert checks.another_scale(month(by_earnings=None)) is True


def test_the_count_that_earnings_per_share_give_is_for_the_averages_own_quarter():
    def fact(value, start="2020-01-01", end="2020-03-31", filed="2020-05-01"):
        return {"start": start, "end": end, "filed": filed, "form": "10-Q", "val": value}

    facts = {"facts": {"us-gaap": {"NetIncomeLoss": {"units": {"USD": [fact(500.0), fact(900.0, start="2019-10-01")]}},
                                   "EarningsPerShareBasic": {"units": {"USD/shares": [fact(5.0), fact(9.0, start="2019-10-01")]}}}}}
    average = {"on": d("2020-03-31"), "days": 91, "value": 0.1, "filed": d("2020-05-01")}
    assert checks.implied_by_earnings(facts, average) == 100.0
    assert checks.implied_by_earnings(facts, {**average, "days": 60}) is None
    facts["facts"]["us-gaap"]["EarningsPerShareBasic"]["units"]["USD/shares"][0]["val"] = 0.0
    assert checks.implied_by_earnings(facts, average) is None


def read_row(**more):
    return {"index": "sp400", "key": "A", "cik": "1", "first_as_of": "2020-01-31", "last_as_of": "2020-03-31", "months": "3", "ratio_from": "1.30", "ratio_to": "1.40", **more}


def place(day, key="A", cik="1", ratio=1.35, index="sp400"):
    return {"index": index, "key": key, "cik": cik, "as_of": day, "ratio": ratio}


def test_a_month_is_let_through_by_name_number_and_months_and_no_other():
    good = [place(day) for day in ("2020-01-31", "2020-02-28", "2020-03-31")]
    assert checks.let_through(good, [read_row()]) == ([], [])
    for other in (place("2020-04-30"), place("2020-02-28", key="B"), place("2020-02-28", cik="2"), place("2020-02-28", index="sp500"),
                  place("2020-02-28", ratio=1350.0), place("2020-02-28", ratio=1.29)):
        left, _ = checks.let_through([*good, other], [read_row()])
        assert left == [other]


def test_a_row_opens_exactly_the_months_it_says():
    two = [place("2020-01-31"), place("2020-02-28")]
    left, misfits = checks.let_through(two, [read_row()])
    assert left == [] and misfits == [{"index": "sp400", "key": "A", "first_as_of": "2020-01-31", "last_as_of": "2020-03-31", "months": 3, "found": 2}]


def test_a_row_without_a_ratio_lets_a_month_through_by_name_number_and_months():
    row = {name: value for name, value in read_row(months="1").items() if not name.startswith("ratio")}
    one = {name: value for name, value in place("2020-02-28").items() if name != "ratio"}
    assert checks.let_through([one], [row]) == ([], [])


def test_a_row_that_leaves_something_out_is_refused(tmp_path):
    path = tmp_path / "read.csv"
    path.write_text("key,accession\nA,0001-20-1\n", encoding="utf-8")
    assert checks.read_rows(path, ("key", "accession")) == [{"key": "A", "accession": "0001-20-1"}]
    path.write_text("key,accession\nA,\n", encoding="utf-8")
    with pytest.raises(ValueError):
        checks.read_rows(path, ("key", "accession"))


def test_a_wrong_count_at_another_scale_is_caught_in_a_plain_month_a_passed_one_and_one_let_through_by_name():
    plain = {**place("2020-02-28", ratio=1.0), "shares": 100.0, "average": 100.0, "others": [99.0, 100.0, 101.0], "by_earnings": 100.0}
    passed = {**plain, "ratio": 1000.0, "average": 0.1}
    read = {**plain, "ratio": 1.35, "average": 100.0 / 1.35}
    hides = ["a thousand times too small"]                    # the average is itself a thousand times too small: the two agree, and the run names the month
    for month_now, rows, missed in ((plain, [], []), (passed, [], hides), (read, [read_row(months="1")], [])):
        assert not checks.is_caught(month_now, rows)
        planted = checks.planted_counts(month_now, 3.0)
        assert [name for name, one in planted.items() if not checks.is_caught(one, rows)] == missed, month_now


def test_a_file_whose_every_count_is_a_thousand_times_off_is_told_by_the_earnings_alone():
    plain = {**place("2020-02-28", ratio=1.0), "shares": 100.0, "average": 100.0, "others": [99.0, 100.0, 101.0], "by_earnings": 100.0}
    whole = "every count filed a thousand times too large"
    assert checks.is_caught(checks.planted_counts(plain, None)[whole], [])
    assert not checks.is_caught(checks.planted_counts({**plain, "by_earnings": None}, None)[whole], [])


def test_the_parts_for_the_workers_hold_every_row_once_and_split_no_company():
    rows = [{"cik": str(n % 7), "n": n} for n in range(50)]
    parts = checks.by_company(rows, 3)
    assert sorted(row["n"] for part in parts for row in part) == list(range(50)) and len(parts) == 3
    assert all(not {row["cik"] for row in one} & {row["cik"] for row in two} for one in parts for two in parts if one is not two)
    assert all([row["cik"] for row in part] == sorted((row["cik"] for row in part), key=[row["cik"] for row in part].index) for part in parts)
    assert checks.by_company([], 3) == []


def test_the_words_after_the_scripts_name():
    here = checks.HERE / "results"
    assert checks.asked(["average", "build6"]) == ("average", "_build6", here / "market_caps_check_average_build6.json")
    assert checks.asked(["close"]) == ("close", "", here / "market_caps_check_close.json")
    assert checks.asked(["close", "build6", "as=second_one"]) == ("close", "_build6", here / "second_one.json")
    for words in ([], ["other"], ["close", "a", "b"], ["close", "as=../x"]):
        with pytest.raises(SystemExit):
            checks.asked(words)


def test_the_two_records_of_what_was_read_fill_in_every_field():
    assert isinstance(checks.read_rows(checks.AVERAGE_READ, checks.AVERAGE_FIELDS), list)
    assert isinstance(checks.read_rows(checks.FILINGS_READ, checks.FILINGS_FIELDS), list)


def line(**more):
    after = {"ends": "2020-06-30", "the_count_over_it": 1.02, "filing": {"form": "10-Q", "filed": "2020-08-01", "accn": "0001-20-2"}}
    return {"index": "sp400", "key": "A", "cik": "1", "first_as_of": "2020-02-28", "last_as_of": "2020-04-30", "months": 3, "ratio_from": 1.4, "ratio_to": 1.4, "count_on": "2020-02-10",
            "count_filing": {"form": "10-K", "filed": "2020-02-20", "accn": "0001-20-1"}, "first_whole_quarter_after_the_count": after,
            "deals_reported_from_the_averages_quarter_to_the_count": ["2020-01-05"], **more}


def test_a_line_the_next_average_settles_gets_a_row_with_that_averages_filing():
    row = average_rows.row_of(line())
    assert set(row) == set(checks.AVERAGE_FIELDS) and (row["accession"], row["cause"], row["months"]) == ("0001-20-2", average_rows.OLDER, 3)
    assert "1.020 times" in row["evidence"] and "2020-01-05" in row["evidence"]


@pytest.mark.parametrize("over", [0.89, 1.11, 1.43, 0.001])
def test_a_line_nothing_settles_stops_the_script(over):
    after = {**line()["first_whole_quarter_after_the_count"], "the_count_over_it": over}
    with pytest.raises(SystemExit):
        average_rows.row_of(line(first_whole_quarter_after_the_count=after))
    with pytest.raises(SystemExit):
        average_rows.row_of(line(first_whole_quarter_after_the_count=None))


# --- ruling I: the months known to be wrong, on the sixth build and on any other ------------------------------------

def known(**more):
    return {"index": "sp400", "key": "A", "cik": "1", "first_as_of": "2020-01-31", "last_as_of": "2020-02-28", "months": "2", "wrong_count": "150", "seventh_build": "100", **more}


def held(shares, cap=1.0, day="2020-01-31"):
    return {"index": "sp400", "key": "A", "cik": "1", "as_of": day, "shares": shares, "market_cap": cap}


def both(shares, cap=1.0):
    return [held(shares, cap), held(shares, cap, "2020-02-28")]


def test_on_the_sixth_build_the_known_months_are_listed_where_they_hold_the_count_that_was_listed():
    listed, bad = checks.known_wrong(both(150.0), [known()], sixth=True)
    assert [one["as_of"] for one in listed] == ["2020-01-31", "2020-02-28"] and bad == []
    assert checks.known_wrong(both(150.0)[:1], [known()], sixth=True)[1] != []              # a month is not there
    listed, bad = checks.known_wrong([held(150.0), held(150_000.0, day="2020-02-28")], [known()], sixth=True)
    assert len(listed) == 1 and [one["as_of"] for one in bad] == ["2020-02-28"]              # another wrong count is not the one that was listed


def test_after_the_sixth_build_a_month_still_wrong_fails_and_none_is_listed():
    assert checks.known_wrong(both(150.0), [known()], sixth=False)[0] == [] and len(checks.known_wrong(both(150.0), [known()], sixth=False)[1]) == 2
    assert checks.known_wrong(both(100.0), [known()], sixth=False) == ([], [])
    assert len(checks.known_wrong(both(130.0), [known()], sixth=False)[1]) == 2              # moved, and not to what was ruled
    assert len(checks.known_wrong(both(100.0, None), [known()], sixth=False)[1]) == 2        # a blank was not ruled here


def test_a_month_ruled_blank_must_be_blank_and_one_left_as_it_is_stays_listed():
    blank, stays = known(seventh_build="blank"), known(seventh_build="as it is")
    assert checks.known_wrong(both(150.0, None), [blank], sixth=False) == ([], [])
    assert len(checks.known_wrong(both(150.0), [blank], sixth=False)[1]) == 2
    listed, bad = checks.known_wrong(both(150.0), [stays], sixth=False)
    assert len(listed) == 2 and bad == []


def test_the_list_of_known_months_is_the_owners_76():
    rows = checks.read_rows(checks.KNOWN_WRONG, checks.KNOWN_FIELDS)
    by_name = {}
    for row in rows:
        by_name[row["key"]] = by_name.get(row["key"], 0) + int(row["months"])
    assert by_name == {"CPAY": 4, "GXO": 3, "JBHT": 3, "RGA": 3, "PCG": 50, "PR": 9, "AA": 3, "CZR": 1}
    assert {row["key"] for row in rows if row["seventh_build"] == "blank"} == {"RGA", "PR", "AA"}
    assert {row["key"] for row in rows if row["seventh_build"] == "as it is"} == {"CZR"}
    read = checks.read_rows(checks.AVERAGE_READ, checks.AVERAGE_FIELDS)
    assert not [one for one in rows for row in read if (one["index"], one["key"]) == (row["index"], row["key"]) and one["first_as_of"] <= row["last_as_of"] and row["first_as_of"] <= one["last_as_of"]]


def test_permians_eight_months_on_the_cover_are_marked_as_not_confirmed_in_a_filing():
    """Ruling N: they stay let through on this branch, and no other month carries the mark."""
    marked = [row for row in checks.read_rows(checks.AVERAGE_READ, checks.AVERAGE_FIELDS) if "not confirmed in a filing" in row["cause"]]
    assert [(row["key"], row["first_as_of"], row["months"]) for row in marked] == [("PR", "2023-09-29", "2"), ("PR", "2024-05-31", "3"), ("PR", "2024-08-30", "3")]
    assert [row["accession"] for row in marked] == ["0001658566-23-000079", "0001658566-24-000053", "0001658566-24-000080"]


# --- ruling E, and ruling M ------------------------------------------------------------------------------------------

def test_ruling_e_lets_under_armours_dollar_volume_move_on_30_dec_2016_and_nothing_more():
    day = row("UAA", "2016-12-30")
    assert changes.not_allowed(day, ["market_cap", "adv_dollar"]) == [] and changes.not_allowed(day, ["close"]) == ["close"]
    assert changes.not_allowed(row("UAA", "2017-01-31"), ["adv_dollar"]) == changes.not_allowed(row("UA", "2016-12-30"), ["adv_dollar"]) == ["adv_dollar"]


def test_ruling_m_the_sixth_builds_market_cap_counts_moved_by_exactly_720_blanks_and_6_new_figures():
    """The rule itself went with the sixth build (ruling L1 has the seventh's): its record still says what moved."""
    path = record.BEFORE if record.BEFORE.is_file() else record.BEFORE.with_name("feature_tables.json")
    moved = [one["moved_from_the_fifth_build"] for one in json.loads(path.read_text(encoding="utf-8"))["sic_codes"].values()]
    assert (sum(one["blanked"] for one in moved), sum(one["new"] for one in moved)) == (720, 6)
    assert all(one["rows_the_same"] and one["sectors_the_same"] for one in moved)


def test_the_moves_are_counted_row_by_row():
    import pandas as pd

    before = pd.DataFrame({"date": ["d"] * 4, "ticker": list("ABCD"), "sic": ["1", "2", "3", None], "sector": ["x", "y", "z", None], "market_cap": [1.0, 2.0, None, None]})
    after = before.assign(market_cap=[1.5, None, 3.0, None])
    assert record.moves(before, after) == {"rows_the_same": True, "sectors_the_same": True, "blanked": ["B d"], "new": ["C d"]}
    assert record.moves(before, after.assign(sic=["1", "2", "9", None]))["sectors_the_same"] is False
    assert record.moves(before, after.iloc[:3])["rows_the_same"] is False


def test_a_line_left_for_the_owner_gets_no_row():
    assert average_rows.row_of(line(key="GXO", first_as_of="2023-05-31")) is None
    left = {key for key, _ in average_rows.LEFT}
    assert left == {"CPAY", "GXO", "JBHT", "RGA", "PCG", "PR", "AA"}
    read = {(row["key"], row["first_as_of"]) for row in checks.read_rows(checks.AVERAGE_READ, checks.AVERAGE_FIELDS)}
    assert read & set(average_rows.LEFT) == {("PR", "2023-09-29"), ("PR", "2024-05-31"), ("PR", "2024-08-30")}          # Permian's covers: since the ruling on the 76


# --- ruling G: every case written out, each let through by name, number and months ----------------------------------

def test_the_place_a_case_of_the_sixth_check_speaks_of():
    assert checks.place_of(("name: differs", "sp400", "A", "2020-01-31", "1")) == {"index": "sp400", "key": "A", "as_of": "2020-01-31", "cik": "1"}
    assert checks.place_of(("press release: another name", "2020-01-15", "AA", "A", "1")) == {"index": "a release", "key": "A", "as_of": "2020-01-15", "cik": "1"}
    assert checks.place_of(("today's number: differs", "sp400", "A", "1")) == {"index": "sp400", "key": "A", "as_of": "today", "cik": "1"}


def test_a_close_over_a_tenth_of_a_percent_off_is_told():
    assert checks.closes_off([("a", 100.0, 100.09), ("b", 100.0, 100.2), ("c", 50.0, 100.0)]) == [("b", 100.0, 100.2), ("c", 50.0, 100.0)]


@pytest.mark.parametrize("case, is_one", [(("SEC's ticker list: differs", "sp500", "A"), True), (("name: differs", "sp500", "A"), True), (("press release: ticker", "x"), True),
                                          (("today's number: differs", "sp500"), True), (("reports: none for a year", "sp500"), False), (("change: in_between", "A"), False),
                                          (("no row", "sp500"), False)])
def test_the_lists_that_say_who_a_company_is(case, is_one):
    assert checks.says_who(case) is is_one


# --- which pages of SEC's filing lists are wanted -----------------------------------------------------------------

PAGES = [{"name": "one.json", "filingFrom": "2001-01-01", "filingTo": "2014-01-31"}, {"name": "two.json", "filingFrom": "2014-02-01", "filingTo": "2017-06-30"}]


def test_a_page_is_wanted_where_it_reaches_into_a_months_days():
    assert filings.pages_wanted(PAGES, set(), [(d("2014-01-31"), d("2016-02-29"))]) == ["two.json"]        # the days AFTER the first one
    assert filings.pages_wanted(PAGES, set(), [(d("2014-01-30"), d("2016-02-29"))]) == ["one.json", "two.json"]
    assert filings.pages_wanted(PAGES, set(), [(d("2017-06-30"), d("2019-02-28"))]) == []


def test_a_page_on_disk_is_not_asked_for_again_and_one_two_months_need_is_asked_for_once():
    spans = [(d("2013-01-31"), d("2016-01-29")), (d("2013-02-28"), d("2016-02-29"))]
    assert filings.pages_wanted(PAGES, {"one.json"}, spans) == ["two.json"]


def test_a_months_days_go_back_two_years_before_the_count_and_the_oldest_count_there_can_be_is_280_days_old():
    assert filings.span_of(d("2020-06-30"), d("2020-04-30")) == (date.fromordinal(d("2020-04-30").toordinal() - 730), d("2020-06-30"))
    assert filings.span_of(d("2020-06-30"), None) == (date.fromordinal(d("2020-06-30").toordinal() - 280 - 730), d("2020-06-30"))


# --- the dry run counts what the run fetches ----------------------------------------------------------------------

def _jobs(tmp_path):
    return [{"url": "https://data.sec.gov/a", "path": tmp_path / "a.json", "json": True}, {"url": "https://data.sec.gov/b", "path": tmp_path / "b.json", "json": True},
            {"url": "https://www.sec.gov/c", "path": tmp_path / "c.htm", "json": False}]


def test_the_run_makes_exactly_the_calls_the_count_gives_and_saves_each_once(tmp_path):
    asked = []

    def get(url):
        asked.append(url)
        return json.dumps({"form": []}).encode()

    jobs = _jobs(tmp_path)
    (tmp_path / "b.json").write_text("{}", encoding="utf-8")
    assert [job["url"] for job in filings.to_fetch(jobs)] == ["https://data.sec.gov/a", "https://www.sec.gov/c"]
    done = filings.fetch(jobs, get)
    assert asked == ["https://data.sec.gov/a", "https://www.sec.gov/c"] and [one["file"] for one in done] == ["a.json", "c.htm"]
    assert filings.to_fetch(jobs) == [] and filings.fetch(jobs, get) == [] and not list(tmp_path.glob("*.part"))


def test_an_answer_that_is_not_what_was_asked_for_is_not_kept(tmp_path):
    with pytest.raises(ValueError):
        filings.fetch(_jobs(tmp_path)[:1], lambda url: b"<html>Request rate threshold exceeded</html>")
    with pytest.raises(ValueError):
        filings.fetch(_jobs(tmp_path)[2:], lambda url: b"")
    assert not list(tmp_path.iterdir())


def test_more_calls_than_were_allowed_stops_it_before_the_first(tmp_path):
    with pytest.raises(SystemExit):
        filings.fetch(_jobs(tmp_path), lambda url: pytest.fail("a call was made"), most=2)


def test_the_filings_are_the_ones_the_rulings_name():
    assert {name: len(found) for name, found in filings.FILINGS.items()} == {"under_armour": 2, "carnival": 3}
    urls = [job["url"] for job in filings.filing_jobs("carnival")]
    assert urls[0] == "https://www.sec.gov/Archives/edgar/data/815097/000081509726000037/ccl-20260228.htm"
