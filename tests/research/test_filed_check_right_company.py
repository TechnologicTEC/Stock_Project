"""
Check 6 of the filed figures (research/workstreams/phase_2/filed_check_right_company.py): whose filings each month hands over, on made-up companies. No
data file is read here. A wrong company is planted beside a table that is right.
"""
from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from research.workstreams.phase_2 import filed_check_right_company as right

OLD, NEW, C = "0000000001", "0000000002", "0000000003"
DAYS = ["2020-10-30", "2020-11-30", "2020-12-31", "2021-01-29", "2021-02-26", "2021-03-31"]


def record(name, *, former=(), reports=(), notices=()):
    return {"name": name, "former": list(former), "reports": [(day, "10-Q", None) for day in reports], "notices": list(notices), "first_filing": "2000-01-01", "whole": True,
            "has_facts": True}


RECORDS = {OLD: record("Oldco Inc", reports=("2020-08-05", "2020-11-05")), NEW: record("Zenith Corp", reports=("2020-09-05", "2021-02-10")),
           C: record("Steady Inc", reports=("2020-08-05", "2020-11-05", "2021-02-05"))}


def sources():
    """X was Oldco until a merger in January 2021, and has been Zenith since. S has always been Steady."""
    return SimpleNamespace(record_of=RECORDS.get, copies=[("2021-01-03", {"X": {OLD}, "S": {C}}), ("2021-02-01", {"X": {NEW}, "S": {C}})], other={}, said=[],
                           events={("sp500", "X"): [("2010-01-01", "added", "Oldco"), ("2021-02-01", "removed", "Oldco"), ("2021-02-02", "added", "Zenith")]},
                           today={("sp500", "X"): "Zenith", ("sp500", "S"): "Steady"}, numbers={}, calendar=DAYS)


def table(**whose):
    """{index: {(day, key): set}}: X by its six months, O for Oldco, N for Zenith, - for no row."""
    said = {"O": OLD, "N": NEW, "S": C}
    return {"sp500": {(day, key): said[letter] for key, letters in {"S": "SSSSSS", **whose}.items() for day, letter in zip(DAYS, letters) if letter != "-"}}


UNIVERSE = {"sp500": {(day, key): None for day in DAYS for key in ("X", "S")}}
NO_RULING: dict = {}


def cases(which):
    return right.cases_of(right.screen(which, UNIVERSE, sources()), DAYS)


READ = cases(table(X="OOOONN"))


def test_the_right_table_gives_nothing_new_and_a_company_in_the_wrong_months_does():
    assert right.unread(cases(table(X="OOOONN")), READ, NO_RULING, DAYS) == []

    for wrong in ("NNNNNN", "NNNONN", "OOOOOO", "OOONNN"):
        assert right.unread(cases(table(X=wrong)), READ, NO_RULING, DAYS), wrong


def test_the_name_or_the_ticker_list_is_what_tells():
    """Before 2021 there is no dated ticker list: the name is all there is."""
    kinds = {case[0] for case in right.unread(cases(table(X="NNNONN")), READ, NO_RULING, DAYS)}

    assert "name: differs" in kinds and not any(kind.startswith("SEC's ticker list") for kind in kinds)


def test_a_month_with_no_row_is_a_case_until_it_is_ruled_blank():
    blank = {"X": [{"key": "X", "first_as_of": DAYS[0], "last_as_of": DAYS[1], "ruling": "blank", "cik": ""}]}
    got = cases(table(X="--OONN"))

    assert [case[:4] for case in right.unread(got, READ, NO_RULING, DAYS) if case[0] == "no row"] == [("no row", "sp500", "X", DAYS[0]), ("no row", "sp500", "X", DAYS[1])]
    assert right.unread(got, READ, blank, DAYS) == []
    one_day = right.unread(got, READ, {"X": [{**blank["X"][0], "last_as_of": DAYS[0]}]}, DAYS)
    assert [case[3] for case in one_day if case[0] == "no row"] == [DAYS[1]]


def test_a_ruled_company_is_let_through_where_the_sources_agree_with_it_and_not_where_they_differ():
    """The table read had X as Zenith two months early. The ruling gives it Oldco there, and one that named Steady would be seen."""
    read = cases(table(X="OONNNN"))
    ruled = lambda cik: {"X": [{"key": "X", "first_as_of": DAYS[2], "last_as_of": DAYS[3], "ruling": "own company", "cik": cik}]}  # noqa: E731

    assert right.unread(cases(table(X="OOOONN")), read, ruled(OLD), DAYS) == []
    assert right.unread(cases(table(X="OOSSNN")), read, ruled(C), DAYS)


HEAD = "case,index,key,as_of,filings,form,filed,accession,evidence\n"


def test_a_case_read_since_is_let_through_for_its_own_name_month_and_company_and_no_other():
    """X's name in the last month is Zenith, and it is handed Oldco in the last two."""
    got = right.unread(cases(table(X="OOOOOO")), READ, NO_RULING, DAYS)
    one = next(case for case in got if case[0] == "name: differs" and case[3] == DAYS[5])

    left = right.unread(cases(table(X="OOOOOO")), READ, NO_RULING, DAYS, since={one})
    assert set(got) - set(left) == {one} and any(case[0] == "name: differs" and case[3] == DAYS[4] for case in left)
    assert one in right.unread(cases(table(X="OOOOOO")), READ, NO_RULING, DAYS, since={(*one[:4], C), (*one[:3], DAYS[4], one[4])})


def test_a_case_read_since_opens_no_other_month_that_is_ruled_to_the_same_company():
    """Read on 24 Dec, a name that differs lets the same company through in another ruled month. One read since does not."""
    ruled = {"X": [{"key": "X", "first_as_of": DAYS[4], "last_as_of": DAYS[5], "ruling": "own company", "cik": OLD}]}
    differs = [case for case in cases(table(X="OOOOOO")) if case[0] == "name: differs" and case[4] == OLD]
    read, one = READ - set(differs), next(case for case in differs if case[3] == DAYS[5])

    left = right.unread(cases(table(X="OOOOOO")), read, ruled, DAYS, since={one})
    assert one not in left and [case for case in left if case[0] == "name: differs" and case[3] == DAYS[4]]


def test_a_case_read_since_names_its_filing(tmp_path):
    path = tmp_path / "read.csv"
    path.write_text(HEAD + f"name: differs,sp500,X,{DAYS[5]},{OLD},8-K12B,2021-02-05,0000000001-21-000001,Why it is right.\n", encoding="utf-8")
    assert right.read_since(path) == {("name: differs", "sp500", "X", DAYS[5], OLD)}

    for blank in ("8-K12B", "2021-02-05", "0000000001-21-000001", "Why it is right."):
        path.write_text(HEAD + f"name: differs,sp500,X,{DAYS[5]},{OLD},8-K12B,2021-02-05,0000000001-21-000001,Why it is right.\n".replace(blank, ""), encoding="utf-8")
        with pytest.raises(ValueError, match="names its filing"):
            right.read_since(path)


def test_the_one_case_read_since_is_the_one_the_owner_ruled_on():
    """24 Dec 2026: "Record it as read. I add this one case with its filing". Another is his to rule on too."""
    assert right.read_since(right.READ_SINCE) == {("name: differs", "sp400", "ARRS", "2015-12-31", "0001141107")}


def test_every_ruled_month_is_held_to_its_ruling():
    rulings = {"X": [{"key": "X", "first_as_of": DAYS[0], "last_as_of": DAYS[1], "ruling": "blank", "cik": ""}],
               "S": [{"key": "S", "first_as_of": DAYS[5], "last_as_of": DAYS[5], "ruling": "own company", "cik": C}]}

    assert right.not_as_ruled(table(X="--OONN"), UNIVERSE, rulings) == (3, [])
    assert right.not_as_ruled(table(X="-NOONN", S="SSSSSO"), UNIVERSE, rulings) == (3, [("sp500", "X", DAYS[1], NEW), ("sp500", "S", DAYS[5], OLD)])


def test_a_company_under_two_names_in_one_month_is_a_case():
    """As JCI and TYC were: the check the red team's notes asked for."""
    got = right.unread(cases(table(X="OOOONN", T="------") | {}), READ, NO_RULING, DAYS)
    two = right.unread(cases({"sp500": {**table(X="OOOONN")["sp500"], (DAYS[0], "T"): OLD}}), READ, NO_RULING, DAYS)

    assert got == [] and ("one company under two names", OLD, ("T", "X")) in two


def test_a_plant_takes_a_keys_rows_out_of_the_lists():
    months = [SimpleNamespace(as_of=SimpleNamespace(isoformat=lambda day=day: day), label=day) for day in DAYS]
    asked = lambda key, month, source: ((NEW if key not in source.earlier or month.label > DAYS[3] else OLD, None),)  # noqa: E731
    settings = SimpleNamespace(months=months, members={day: ["X", "S"] for day in DAYS})
    source = SimpleNamespace(today={"X": NEW}, earlier={"X": [1], "Y": [2]}, carried=set())

    planted, moved = right.planted("X", "sp500", settings, source, listed_for=asked)
    assert moved == 4 and planted == {"sp500": {(day, "X"): NEW for day in DAYS}} and source.earlier == {"X": [1], "Y": [2]}
    assert right.unread(right.cases_of(right.screen(planted, {"sp500": {(day, "X"): None for day in DAYS}}, sources()), DAYS), READ, NO_RULING, DAYS)


def test_what_the_red_team_read_is_turned_into_the_same_cases(tmp_path):
    """Written to a file and read back, as its result is, the lists give the very cases they gave."""
    path = tmp_path / "lists.json"
    path.write_text(json.dumps(right.screen(table(X="NNNONN"), UNIVERSE, sources())), encoding="utf-8")

    assert right.cases_of(json.loads(path.read_text(encoding="utf-8")), DAYS) == cases(table(X="NNNONN"))


@pytest.mark.parametrize("unread, held, planted, expected", [
    ([], [], [{"seen": True}], True), ([("a",)], [], [{"seen": True}], False), ([], [("a",)], [{"seen": True}], False), ([], [], [{"seen": False}], False), ([], [], [], False)])
def test_the_pass_rule(unread, held, planted, expected):
    """And a check with no plant tested nothing."""
    assert right.passes(unread, held, planted) is expected
