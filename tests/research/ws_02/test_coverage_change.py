"""What took WS-02's lost values (research/workstreams/ws_02/coverage_change.py) and the ten drawn from them (second_kind_ten.py), on made-up companies put
through the lab's own maker of the table and read by the features themselves. No file of SEC's is opened and no return is read."""
from __future__ import annotations

import json
from datetime import date

import pandas as pd
import pytest

from research.lab import filed_figures as table
from research.lab.features import interface
from research.workstreams.phase_2 import filed_figures_make as make
from research.workstreams.ws_02 import coverage_change as cc
from research.workstreams.ws_02 import second_kind_ten as ten
from tests.research.ws_02 import made_up
from tests.research.ws_02.made_up import company, row

D = date.fromisoformat
NO_DEBT = ("long_term_debt", "debt_due_in_a_year", "short_term_borrowings", "current_debt_all")
OTHER = {tag for tags in table.OTHER_TAGS.values() for tag in tags}


def also(made: dict, **tags) -> dict:
    """The company with more tags: {tag: (this year, the year before)}."""
    more = {tag: [row(tag, f"{year}-12-31", value, f"{year + 1}-02-20") for year, value in zip((2021, 2020), pair) if value is not None] for tag, pair in tags.items()}
    return {**made, **more}


def companies() -> dict:
    plain = company()
    again = {**plain, "Assets": plain["Assets"] + [row("Assets", "2020-12-31", 900.0, "2022-02-20")]}                  # 1,800 a year before, filed again at 900
    return {
        "PLAIN": plain,
        "NAMED": also(company(without=("long_term_debt",)), SeniorLongTermNotes=(400.0, 300.0)),
        "SECOND": also(company(without=("long_term_debt",)), SeniorNotes=(400.0, 300.0)),
        "BOTH": also(company(without=("long_term_debt",)), SeniorNotes=(400.0, 300.0), SeniorLongTermNotes=(350.0, None)),
        "HAD": company(short_term_investments=(None, 40.0)),
        "PAYS": also(company(without=NO_DEBT), InterestExpense=(12.0, 11.0)),
        "PART": also(company(without=("debt_due_in_a_year", "current_debt_all"), short_term_borrowings=(0.0, 0.0)), CommercialPaper=(25.0, None)),
        "AGAIN": again,
        "NEVER": company(without=("short_term_investments", "minority_interest")),
        "BANK": company()}


def facts_of(made: dict) -> dict:
    return {"entityName": "Made Up", "facts": {"us-gaap": {tag: {"units": {"USD": rows}} for tag, rows in made.items() if rows}}}


def side(made: dict, which: str) -> pd.DataFrame:
    """One side's rows. The table of before has no mark by another tag, no figure filed again and no interest cost."""
    view = made_up.view(made, {"BANK": "6022"})
    tables = {name: view.table(name) for name in ("filed_figures", "filed_for", "sic_codes")}
    if which == "before":
        rows = tables["filed_figures"]
        later = rows["kind"].isin((table.AGAIN, table.AGAIN_YEAR, table.ABOVE)) | ((rows["kind"] == table.MARK) & rows["tag"].isin(OTHER))
        tables["filed_figures"] = rows[~later.to_numpy()]
    panel = interface.Panel(None, [made_up.MONTH], {made_up.MONTH.label: list(made)}, universe="sp500", tables=tables)
    return cc.one_month(panel.at(made_up.AS_OF), which)


class Pool:
    """Its map runs here, one job after another."""

    def map(self, work, jobs, chunksize=1):
        return map(work, jobs)


@pytest.fixture
def sides():
    made = companies()
    return made, side(made, "before"), side(made, "after")


def marks_of(made: dict) -> pd.DataFrame:
    rows = made_up.view(made).table("filed_figures")
    return rows[rows["kind"].isin((table.MARK, table.ABOVE)).to_numpy()]


def held(made: dict, before: pd.DataFrame, after: pd.DataFrame, monkeypatch) -> list[dict]:
    monkeypatch.setattr(make, "read_parts", lambda parts: (facts_of(made[parts[0][0]]), {}))
    return cc.with_what_holds_them(cc.cases_of(before, after), marks_of(made), Pool())


def test_the_needs_written_out_say_what_the_features_say_on_both_sides(sides):
    _, before, after = sides
    cc.hold_the_needs(before, "before")
    cc.hold_the_needs(after, "after")
    after.loc[after["key"] == "PLAIN", cc.NOA] = float("nan")                                       # a feature that says otherwise stops the run
    with pytest.raises(RuntimeError, match="after, WS02-NOA.*1 name-months.*PLAIN"):
        cc.hold_the_needs(after, "after")


def test_a_new_holding_company_with_no_assets_a_year_before_has_no_value_to_lose():
    """BKR in 2018: total assets a year before were filed, as exactly nil. The entry divides by them, so it has no value on either side."""
    made = {"PLAIN": company(), "SHELL": company(assets=(2000.0, 0.0)), "NOTHING": company(assets=(0.0, 0.0))}
    for which in cc.SIDES:
        frame = side(made, which)
        cc.hold_the_needs(frame, which)
        rows = {row_["key"]: row_ for row_ in frame.to_dict("records")}
        assert cc.unmet(cc.NOA, rows["SHELL"]) == ["assets"] and cc.unmet(cc.ACCR, rows["SHELL"]) == []                      # the average of the two is above nil
        assert cc.unmet(cc.NOA, rows["NOTHING"]) == cc.unmet(cc.ACCR, rows["NOTHING"]) == ["assets"] and cc.unmet(cc.NOA, rows["PLAIN"]) == []


def test_before_a_blank_was_zero_by_the_labs_older_rule_and_now_it_is_not(sides):
    _, before, after = (one.set_index("key") if isinstance(one, pd.DataFrame) else one for one in sides)
    for name in ("NAMED", "SECOND", "PAYS"):
        assert (before.at[name, "long_term_debt state"], after.at[name, "long_term_debt state"]) == (cc.NIL, cc.NONE)
    assert (before.at["HAD", "short_term_investments state"], after.at["HAD", "short_term_investments state"]) == (cc.NIL, cc.NONE)
    assert before.at["NEVER", "short_term_investments state"] == after.at["NEVER", "short_term_investments state"] == cc.NIL      # truly none: still a zero
    assert before[cc.NOA].drop("BANK").notna().all() and pd.isna(before.at["BANK", cc.NOA])
    assert sorted(after.index[after[cc.NOA].notna()]) == ["NEVER", "PART", "PLAIN"]


def test_each_lost_value_is_put_down_to_its_line_and_its_rule(sides, monkeypatch):
    made, before, after = sides
    got = {(case["entry"], case["key"], case["line"]): case["holds"]["first"] if case["rule"] == cc.HELD else case["rule"] for case in held(made, before, after, monkeypatch)}
    noa = {key: (line, why) for (entry, key, line), why in got.items() if entry == cc.NOA}
    assert noa == {"NAMED": ("long_term_debt", cc.NAMED), "SECOND": ("long_term_debt", cc.SECOND), "BOTH": ("long_term_debt", cc.NAMED), "HAD": ("short_term_investments", cc.LAST_YEAR),
                   "PAYS": ("long_term_debt", cc.INTEREST), "AGAIN": ("assets", cc.YEAR_BEFORE)}
    accr = {(key, line): why for (entry, key, line), why in got.items() if entry == cc.ACCR}
    assert accr[("HAD", "short_term_investments")] == cc.LAST_YEAR and accr[("AGAIN", "assets")] == cc.YEAR_BEFORE
    assert accr[("PAYS", "debt_due_in_a_year")] == accr[("PAYS", "short_term_borrowings")] == cc.INTEREST                 # one value, two lines
    assert accr[("PART", "debt_due_in_a_year")] == cc.SECOND and ("PART", "short_term_borrowings") not in accr              # commercial paper is not debt falling due


def test_what_is_told_counts_a_value_once_and_says_what_rests_on_the_second_kind_alone(sides, monkeypatch):
    made, before, after = sides
    cases = held(made, before, after, monkeypatch)
    got = cc.told(cases)
    assert got[cc.NOA]["values_lost"] == 6 and got[cc.NOA]["lines"]["long_term_debt"]["values"] == 4
    assert got[cc.NOA]["lines"]["long_term_debt"]["held_back_each_once"] == {cc.NAMED: 2, cc.INTEREST: 1, cc.SECOND: 1}
    by_itself = got[cc.NOA]["lines"]["long_term_debt"]["held_back_by_each_rule_by_itself"]
    assert (by_itself["another tag"], by_itself["another tag: one names the line"], by_itself["another tag: the second kind only"], by_itself["interest cost"]) == (3, 2, 1, 1)
    assert got[cc.NOA]["rest_on_the_second_kind_alone"]["values"] == got[cc.NOA]["rest_on_the_second_kind_alone"]["debt_lines_only"] == 1
    assert got[cc.NOA]["lines"]["long_term_debt"]["the_second_kind_alone_by_tag"] == {"SeniorNotes": 1}
    assert got[cc.ACCR]["by_lines_lost"]["2"] == 1                                                                        # PAYS, once
    rows = cc.alone_rows(cases)
    assert [(one["entry"], one["key"], one["lines"]) for one in rows] == [(cc.ACCR, "PART", {"debt_due_in_a_year": ["CommercialPaper"]}), (cc.NOA, "SECOND", {"long_term_debt": ["SeniorNotes"]})]


def test_a_total_that_stands_in_for_a_zero_is_a_value_kept_and_different():
    made = {"TOTAL": also(company(without=("long_term_debt",)), LongTermDebt=(500.0, 500.0), LongTermDebtCurrent=(None, None)), "PLAIN": company()}
    before, after = side(made, "before"), side(made, "after")
    before.loc[before["key"] == "TOTAL", ["long_term_debt state", cc.NOA]] = [cc.NIL, -0.1]                                  # as if it had been read as zero
    got = cc.moved(before, after)
    assert got[cc.NOA] == {"lost": 0, "gained": 0, "kept": 2, "kept_and_different": 1, "kept_with_the_total_of_debt_in_place_of_a_zero": 1}
    assert got["WS02-GPA"] == {"lost": 0, "gained": 0, "kept": 2, "kept_and_different": 0}


def test_the_facts_and_the_tables_marks_must_say_the_same(sides, monkeypatch):
    made, before, after = sides
    monkeypatch.setattr(make, "read_parts", lambda parts: (facts_of(made["PLAIN"]), {}))                                       # another company's facts
    with pytest.raises(RuntimeError, match="SEC's facts and the table's marks differ"):
        cc.with_what_holds_them(cc.cases_of(before, after), marks_of(made), Pool())


def test_a_line_is_counted_under_the_first_rule_that_holds_it():
    assert cc.holds("long_term_debt", ["SeniorLongTermNotes", "SeniorNotes"], [], True)["first"] == cc.NAMED
    assert cc.holds("long_term_debt", ["SeniorNotes"], ["LongTermDebtNoncurrent"], True)["first"] == cc.LAST_YEAR
    assert cc.holds("long_term_debt", ["SeniorNotes"], ["LongTermDebt"], True)["first"] == cc.INTEREST                           # last year's total is of the second kind
    assert cc.holds("long_term_debt", [], ["LongTermDebt"], False) == {
        "first": cc.SECOND, "second": ["LongTermDebt"], "by itself": {"another tag": False, "another tag: one names the line": False, "another tag: the second kind only": False,
                                                                      "last year's balance": True, "last year's balance: the second kind only": True, "interest cost": False}}
    assert cc.holds("debt_due_in_a_year", [], ["ShortTermBorrowings"], False)["first"] == cc.SECOND                              # another part of debt than the line
    assert cc.holds("long_term_debt", [], [], False)["first"] == cc.NOT_PUT_DOWN


def test_other_rules_and_one_line_of_debt_that_lost_its_year_before():
    row_ = {f"{item} {what}": value for item in cc.LINES for what, value in (("state", cc.FIGURE), ("both", True), ("there", True))} | {
        "filings": "A", "day": D("2021-12-31"), "whole_group": False, "assets before above nil": True, "average assets above nil": True}
    lost = row_ | {"current_debt_all both": False, "debt_due_in_a_year state": cc.NONE, "debt_due_in_a_year both": False}
    assert cc.lines_lost(cc.ACCR, row_, lost) == ["current_debt_all"] and cc.rule_of("current_debt_all", row_, lost) == cc.YEAR_BEFORE
    assert cc.lines_lost(cc.NOA, row_, lost) == []
    assert cc.rule_of("assets", row_, row_ | {"filings": "B"}) == cc.WHOSE
    assert cc.rule_of("cash", row_, row_ | {"cash state": cc.NONE, "cash both": False}) == cc.NOT_PUT_DOWN                      # a figure that went, with no rule for it


def test_the_tags_seen_are_those_public_by_the_day_and_in_their_days():
    made = also(company(), SeniorNotes=(400.0, 300.0), NotesPayable=(0.0, 5.0))
    found = cc.tags_filed(facts_of(made), {}, "long_term_debt")
    now, last_year = cc.tags_seen(found, D("2021-12-31"), D("2022-05-31"))
    assert "SeniorNotes" in now and "NotesPayable" not in now and "NotesPayable" in last_year                                   # a filed zero is no figure
    assert cc.tags_seen(found, D("2021-12-31"), D("2022-02-19"))[0] == []                                                       # filed the next day


def test_every_tag_said_to_name_a_line_is_on_the_labs_list_for_it():
    for item, tags in cc.NAMES_THE_LINE.items():
        labs = set(table.OTHER_TAGS[item]) | {table.OF_TWO_FIGURES[item][0]} if item in table.OF_TWO_FIGURES else set(table.OTHER_TAGS[item])
        assert set(tags) <= labs and len(set(tags)) == len(tags), item
    assert set(cc.NAMES_THE_LINE) == set(cc.ZERO_LINES)
    assert not set(cc.NAMES_THE_LINE["debt_due_in_a_year"]) & set(cc.NAMES_THE_LINE["short_term_borrowings"])                    # no tag names both


def test_the_name_of_a_set_of_filings_is_read_back():
    for parts in ([("0000354950", None)], [("0001707925", None), ("0000884905", D("2018-10-30"))]):
        assert cc.of_name(table.name_of(parts)) == tuple(parts)


def test_the_coverage_and_the_hold_to_part_2(tmp_path):
    before = side({**{f"N{i:02d}": company() for i in range(23)}, "BARE": company(without=("equity",)), "BANK": company()}, "before")      # the combination needs 20 names
    got = cc.coverage(before)
    assert (got["member_months"], got["not_financial"]) == (25, 24) and got["each"][cc.NOA]["name_months"] == 23
    assert got["each"][cc.NOA]["by_year"] == {"2022": {"name_months": 23, "of_all_members": 92.0, "of_those_not_financial": 95.8}}

    def write(change: int) -> None:
        match = {"each": {name: {"with_a_value_in_both": one["name_months"] + change * (name == cc.NOA)} for name, one in got["each"].items()}}
        listed = {"coverage": {name.removeprefix("WS02-"): {f"{share}_by_year": {year: found[share] for year, found in one["by_year"].items()}
                                                            for share in ("of_all_members", "of_those_not_financial")} for name, one in got["each"].items()}}
        for name, body in (("features_match_sp500_run1", match), ("candidate_values_sp500", listed), ("names_with_four_sp500_run1", cc.fm.names_with_four(before))):
            (tmp_path / f"{name}.json").write_text(json.dumps(body), encoding="utf-8")

    write(0)
    assert all(cc.hold_to_part_2(before, "sp500", tmp_path).values())
    write(1)
    with pytest.raises(RuntimeError, match="WS02-NOA: 23 name-months, and part 2 had 24"):
        cc.hold_to_part_2(before, "sp500", tmp_path)


def test_the_hold_rounds_as_part_2_did(tmp_path):
    """1,083 of 2,000 is 54.15 exactly: numpy, which part 2 used, gives 54.2 and Python 54.1. The S&P 400's DGPA in 2024 is that very case."""
    has = [1.0] * 1083 + [float("nan")] * 917
    frame = pd.DataFrame({**{name: has for name in cc.fm.NAMES}, "key": [f"K{i}" for i in range(2000)], "month": "2024-01", "financial": False})
    listed = {"coverage": {name.removeprefix("WS02-"): {f"{share}_by_year": {"2024": 54.2} for share in ("of_all_members", "of_those_not_financial")} for name in cc.fm.SEVEN}}
    match = {"each": {name: {"with_a_value_in_both": 1083} for name in cc.fm.NAMES}}
    for name, body in (("features_match_sp400_run1", match), ("candidate_values_sp400", listed), ("names_with_four_sp400_run1", cc.fm.names_with_four(frame))):
        (tmp_path / f"{name}.json").write_text(json.dumps(body), encoding="utf-8")
    assert all(cc.hold_to_part_2(frame, "sp400", tmp_path).values())


# --- the ten ----------------------------------------------------------------------------------------------------------------

def rows_for(entry: str, n: int, line: str = "long_term_debt") -> list[dict]:
    return [{"entry": entry, "month": f"2016-{1 + i % 12:02d}", "key": f"K{i}", "filings": f"{i // 2:010d}", "day": "2015-12-31", "as_of": "2016-03-31", "lines": {line: ["SeniorNotes"]}}
            for i in range(n)]


def test_the_draw_is_five_of_each_no_company_twice_and_the_same_each_time():
    rows = {"sp500": rows_for(cc.NOA, 30) + rows_for(cc.ACCR, 30, "debt_due_in_a_year"), "sp400": rows_for(cc.NOA, 4) + rows_for(cc.NOA, 20, "minority_interest")}
    got = ten.drawn(rows)
    assert [one["entry"] for one in got] == [cc.NOA] * 5 + [cc.ACCR] * 5 and len({one["filings"] for one in got}) == 10
    assert got == ten.drawn({"sp400": rows["sp400"][::-1], "sp500": rows["sp500"][::-1]})                                      # whatever order the rows come in
    assert all(line in cc.DEBT_LINES for one in got for line in one["lines"])


def test_what_is_laid_beside_a_value_is_what_was_public_by_the_day():
    made = also(company(), SeniorNotes=(400.0, 300.0))
    made["SeniorNotes"].append(row("SeniorNotes", "2021-12-31", 999.0, "2022-08-01"))                                           # filed again later
    made["LongTermDebtMaturitiesRepaymentsOfPrincipalInYearTwo"] = [row("X", "2021-12-31", 70.0, "2022-02-20")]
    got = ten.laid_out({"day": "2021-12-31", "as_of": "2022-05-31", "lines": {}}, facts_of(made), {})
    assert got["on_the_day"]["SeniorNotes"] == 400.0 and got["a_year_before"]["SeniorNotes"] == 300.0 and got["day_a_year_before"] == "2020-12-31"
    assert got["on_the_day"]["Assets"] == 2000.0 and "GrossProfit" not in got["on_the_day"]
    assert got["payments_due"] == {"LongTermDebtMaturitiesRepaymentsOfPrincipalInYearTwo": 70.0}
