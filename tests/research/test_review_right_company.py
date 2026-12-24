"""The red team's screen of whose filings each month hands over, on made-up companies: each kind of slip is planted once, with a
clean case beside it. No file of the data folder is read."""
import pytest

from research.reviews.filed_figures import right_company as rc

A, B, C = "0000000001", "0000000002", "0000000003"
DAYS = ["2020-10-30", "2020-11-30", "2020-12-31", "2021-01-29", "2021-02-26", "2021-03-31"]


def record(name, *, former=(), reports=(), notices=(), first="2000-01-01", whole=True):
    return {"name": name, "former": list(former), "reports": [(day, "10-Q", end) for day, end in reports], "notices": list(notices),
            "first_filing": first, "whole": whole, "has_facts": True}


@pytest.mark.parametrize("one, other, expected", [
    ("PENNEY J C CO INC", "J. C. Penney", "same"),
    ("AETNA INC /PA/", "Aetna", "same"),
    ("Lowe's", "LOWES COMPANIES INC", "same"),
    ("Dow Chemical", "DOW INC.", "within"),
    ("JPMorgan Chase", "JPMORGAN", "within"),
    ("Coherent, Inc.", "II-VI INC", "none"),
    ("American Financial Group", "AMERICAN INTERNATIONAL GROUP", "none"),
    ("First Energy", "FIRST", "none"),
    ("Healthcare Trust of America", "Healthcare Realty Trust", "none"),
    ("Willis Group", "Willis Towers Watson", "shares a word"),
    ("", "Aetna", "none"),
])
def test_two_names_are_graded(one, other, expected):
    assert rc.grade(one, other) == rc.grade(other, one) == expected


def test_secs_name_on_a_day_is_the_former_one_until_its_last_day():
    company = record("Third", former=[("Second", "2015-01-01", "2020-12-31"), ("First", "2001-01-01", "2014-12-31")])
    assert [rc.name_on(company, day) for day in ("2014-12-31", "2015-06-01", "2020-12-31", "2021-01-01")] == ["First", "Second", "Second", "Third"]
    assert rc.name_on(None, "2020-01-01") is None


def test_a_set_of_filings_is_read_and_anything_else_refused():
    assert rc.parts_of(f"{A}+{B} to 2020-01-31") == [(A, None), (B, "2020-01-31")]
    with pytest.raises(ValueError):
        rc.parts_of("Alphabet")


def test_the_structure_names_changes_shared_companies_and_a_reused_ticker():
    table = {"sp500": {(DAYS[0], "X"): A, (DAYS[1], "X"): f"{B}+{A} to 2020-10-31", (DAYS[0], "Y"): C, (DAYS[2], "Y"): A,
                       (DAYS[0], "Z"): C}, "sp400": {(DAYS[1], "X"): B}}
    counts, lists, by_key = rc.structure(table, DAYS)
    assert [run["filings"] for run in lists["changes"]["X"]] == [A, f"{B}+{A} to 2020-10-31"]
    assert lists["back_with_another_company"] == [{"key": "Y", "left_after": DAYS[0], "with": C, "back_on": DAYS[2], "now": A}]
    assert {row["company"]: row["as_of_days_with_two_keys"] for row in lists["companies_of_more_than_one_key"]} == {A: 0, C: 1}
    assert counts["joined sets"] == counts["keys with two sets on one day"] == 1


def test_the_ticker_lists_tell_agreement_another_ticker_and_another_company():
    copies = [("2021-01-03", {"X": {A}, "OLD": {B}, "NEW": {C}, "Z": {C}, "ZOLD": {A}}), ("2021-03-01", {"X": {A}, "Z": {B}})]
    table = {"sp500": {(day, key): number for day in DAYS for key, number in (("X", A), ("NEW", B), ("Z", B), ("GONE", A))}}
    by_key = rc.structure(table, DAYS)[2]
    counts, rows = rc.by_ticker_list(table, by_key, copies, {"NEW": {"OLD"}}, DAYS)
    assert counts["sp500"] == {"before the first copy": 12, "agrees": 4, "agrees, other ticker": 2, "differs": 2, "not in the list": 4}
    wrong = next(row for row in rows if row["key"] == "Z")
    assert (wrong["first"], wrong["last"], wrong["months"]) == (DAYS[3], DAYS[4], 2)
    assert wrong["sec_gives"] == {C: "never the key's"} and wrong["next_copy_agrees"] is True
    assert next(row for row in rows if row["key"] == "NEW" and row["verdict"].startswith("agrees"))["the_companys_tickers"] == ["OLD"]


def test_a_keys_own_tickers():
    assert [rc.own_tickers(key) for key in ("COR@2021-12-28", "VSCO (NOW VSXY)", "UA/UAA", "BRK-B")] == [["COR"], ["VSCO", "VSXY"], ["UA", "UAA"], ["BRK-B"]]


def test_the_two_ends_of_a_stay():
    events = [("2015-01-01", "added", "Old Name"), ("2020-12-15", "removed", "New Name"), ("2021-02-01", "added", "Another")]
    assert rc.ends(events, "Today", "2020-11-30") == ("Old Name", "New Name")
    assert rc.ends(events, "Today", "2021-02-26") == ("Another", "Today")
    assert rc.ends([], None, "2021-02-26") == (None, None)


def test_names_find_a_later_company_handed_too_soon_and_leave_a_renaming_apart():
    records = {A: record("Newco"), B: record("Vertex", former=[("Zenith", "2001-01-01", "2020-12-15")]), C: record("Plain")}
    table = {"sp500": {(day, key): number for day in DAYS for key, number in (("X", A), ("R", B), ("P", C), ("U", C))}}
    events = {("sp500", "X"): [("2010-01-01", "added", "Oldco")], ("sp500", "R"): [("2010-01-01", "added", "Zenith")]}
    today = {("sp500", "X"): "Newco", ("sp500", "R"): "Vertex", ("sp500", "P"): "Plain"}
    counts, lists = rc.by_name(table, events, today, records.get, DAYS)
    assert counts["sp500"] == {"differs / day": 6, "day / other": 2, "other / day": 4, "absent / day": 6, "absent / absent": 6}
    assert [(row["key"], row["months"]) for row in lists["differs"]] == [("X", 6)]
    assert {row["key"] for row in lists["agrees_by_another_name_of_the_company"]} == {"R"}
    assert [row["key"] for row in lists["no_name_to_check"]] == ["U"]


def test_a_press_release_gives_a_name_beside_a_ticker():
    text = "NEW YORK / PRNewswire / -- LGI Homes Inc. (NASD:LGIH) will replace Krispy Kreme Doughnuts Inc. (NYSE: KKD) in the S&P 600, and eBay Inc. (NASD: EBAY) stays"
    assert rc.mentions(text) == [("LGI Homes Inc.", "LGIH"), ("Krispy Kreme Doughnuts Inc.", "KKD"), ("eBay Inc.", "EBAY")]
    table = {"sp500": {(DAYS[0], "LGIH"): A, (DAYS[0], "KKD"): B}}
    said = [("2020-10-20", "LGI Homes Inc.", "LGIH"), ("2020-10-20", "Krispy Kreme Doughnuts Inc.", "KKD"), ("2010-01-01", "LGI Homes", "LGIH"),
            ("2020-10-20", "Other", "OTH")]
    records = {A: record("LGI HOMES, INC."), B: record("Dunkin")}
    counts, rows = rc.by_press(table, said, {"LGIH": {"LGIH"}, "KKD": {"KKD"}}, records.get, DAYS)
    assert counts == {"agrees": 1, "differs": 1, "no as-of day near": 1, "not a member then": 1}
    assert rows[0]["ticker"] == "KKD"


def test_the_days_flag_a_later_company_too_early_an_earlier_one_too_long_and_the_time_between():
    old = record("Old", reports=[("2020-08-05", "2020-06-30"), ("2020-11-05", "2020-09-30")])

    def flags(new, last_day_of_the_old):
        table = {"sp500": {(day, "X"): A if day <= last_day_of_the_old else B for day in DAYS}}
        _, lists, by_key = rc.structure(table, DAYS)
        _, rows = rc.at_changes(lists["changes"], by_key, {A: old, B: new}.get)
        return [(row["months_later_too_early"], row["months_earlier_too_long"], row["months_in_between"]) for row in rows]

    new = record("New", reports=[("2021-02-10", "2020-12-31")], notices=["2020-12-01"])
    assert flags(new, "2021-01-29") == [(0, 0, 2)]
    assert flags(new, "2020-11-30") == [(2, 0, 0)]
    assert flags(new, "2021-02-26") == [(0, 1, 2)]


def test_every_month_says_no_report_yet_old_and_what_cannot_be_said():
    records = {A: record("Fine", reports=[("2020-08-05", None), ("2020-11-05", None), ("2021-02-05", None)]),
               B: record("Late", reports=[("2020-12-15", None)]), C: {**record("Short", first="2021-06-01", whole=False), "has_facts": False}}
    table = {"sp500": {(day, key): number for day in DAYS for key, number in (("F", A), ("L", B), ("S", C))}}
    by_key = rc.structure(table, DAYS)[2]
    counts, rows = rc.every_month(by_key, table, records.get, DAYS)
    assert counts["sp500"] == {"in order": 10, "no report yet": 2, "not said": 6}
    assert [(row["key"], row["said"], row["months"]) for row in rows] == [("L", "no report yet", 2), ("S", "not said", 6)]
    older = {"sp500": {("2021-03-31", "O"): A}}
    records[A]["reports"] = [("2020-08-05", "10-Q", None)]
    assert rc.every_month(None, older, records.get, DAYS)[0]["sp500"] == {"old report": 1}


def test_an_earlier_companys_report_after_the_day_does_not_count_for_a_joined_set():
    records = {A: record("New"), B: record("Old", reports=[("2020-01-05", None), ("2021-02-05", None)])}
    table = {"sp500": {("2021-02-26", "X"): f"{A}+{B} to 2020-10-31"}}
    assert rc.every_month(None, table, records.get, DAYS)[1][0]["newest_report"] == "2020-01-05"


def test_a_successor_notice_inside_the_months_of_one_company_is_listed():
    records = {A: record("New", reports=[("2021-02-10", None)], notices=["2020-12-01"]), B: record("Steady", notices=["2010-01-01"])}
    by_key = {"X": {day: A for day in DAYS}, "Y": {day: B for day in DAYS}}
    assert [(row["key"], row["as_of_days_before_it"]) for row in rc.missed_notices(by_key, records.get)] == [("X", 2)]


def test_a_joined_set_shows_a_period_from_both_and_a_report_read_by_neither():
    records = {A: record("New", reports=[("2021-02-10", "2020-12-31")]),
               B: record("Old", reports=[("2020-08-05", "2020-06-30"), ("2020-11-20", "2020-09-30"), ("2021-02-11", "2020-12-31")])}
    row = rc.joined_days([{"filings": f"{A}+{B} to 2020-10-31", "keys": ["X"], "first": DAYS[1], "last": DAYS[5]}], records.get)[0]
    assert (row["earlier_last_report_read"], row["later_first_report"], row["how_many_after"]) == ("2020-08-05", "2021-02-10", 2)
    assert row["earlier_reports_read_by_neither"] == ["2020-11-20"]
    assert row["one_period_from_both"] == [{"period_end": "2020-12-31", "earlier_filed": "2021-02-11", "later_filed": "2021-02-10", "earlier_is_read": False}]


def test_runs_of_the_same_facts_are_one_row_and_a_gap_splits_them():
    rows = [{"day": day, "key": "X", "index": "sp500"} for day in (DAYS[0], DAYS[1], DAYS[3])]
    assert [(row["first"], row["last"], row["months"]) for row in rc.collapse(rows, DAYS)] == [(DAYS[0], DAYS[1], 2), (DAYS[3], DAYS[3], 1)]
