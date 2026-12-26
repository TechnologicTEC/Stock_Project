"""
The red team's planted faults (research/reviews/market_caps/plant.py): each test is a line of plants_rule.md, on rows
made here. No file of data is read.
"""
from __future__ import annotations

import copy
from datetime import date, timedelta

import pytest

from research.reviews.market_caps import plant as P


def d(text):
    return date.fromisoformat(text)


def fact(end, val, accn, filed, form="10-Q"):
    return {"end": end, "val": val, "accn": accn, "filed": filed, "form": form}


def facts_of(cover, sheet):
    return {"facts": {"dei": {"EntityCommonStockSharesOutstanding": {"units": {"shares": cover}}},
                      "us-gaap": {"CommonStockSharesOutstanding": {"units": {"shares": sheet}}}}}


def weekdays(first, last):
    day, out = d(first), []
    while day <= d(last):
        if day.weekday() < 5:
            out.append(day)
        day += timedelta(days=1)
    return out


COVER = [fact("2019-10-25", 1000e6, "q3", "2019-10-30"), fact("2020-01-24", 1010e6, "k", "2020-01-31", "10-K"),
         fact("2020-04-24", 1020e6, "q1", "2020-04-30"), fact("2020-07-24", 1030e6, "q2", "2020-07-31")]
SHEET = [fact("2019-09-30", 1001e6, "q3", "2019-10-30"), fact("2019-12-31", 1009e6, "k", "2020-01-31", "10-K"),
         fact("2018-12-31", 990e6, "k", "2020-01-31", "10-K"), fact("2019-12-31", 1009e6, "q1", "2020-04-30"),
         fact("2020-03-31", 1019e6, "q1", "2020-04-30"), fact("2020-06-30", 1029e6, "q2", "2020-07-31")]


def name_of(cover=COVER, sheet=SHEET, scale=1.0):
    facts = facts_of([{**row, "val": row["val"] * scale} for row in cover], [{**row, "val": row["val"] * scale} for row in sheet])
    bars = [(day, 50.0 * scale + at, 1e6) for at, day in enumerate(weekdays("2019-10-01", "2020-10-30"))]
    return P.a_name("ME", facts, bars, [])


def cover_of(facts):
    return [(row["end"], row["val"], row["filed"]) for row in P.rows_of(facts, "cover page")]


def sheet_of(facts):
    return [(row["end"], row["val"], row["filed"]) for row in P.rows_of(facts, "engine tag")]


def changed(before, after):
    return {i: (a, b) for i, (a, b) in enumerate(zip(before, after, strict=True)) if a != b}


# --- F0, F1 and S -------------------------------------------------------------------------------------------------

def test_f0_is_the_first_filing_of_2020_with_a_cover_count_and_f1_the_next():
    name = name_of(cover=list(reversed(COVER)))
    assert (name["f0"]["accn"], name["f0"]["filed"], name["f0"]["on"], name["f0"]["value"]) == ("k", d("2020-01-31"), d("2020-01-24"), 1010e6)
    assert name["f1"]["accn"] == "q1"


def test_a_filing_the_lab_does_not_read_is_not_f0():
    name = name_of(cover=[fact("2020-01-03", 5.0, "8k", "2020-01-06", "8-K"), *COVER])
    assert name["f0"]["accn"] == "k"


def test_a_name_with_no_filing_in_2020_has_no_f0():
    name = name_of(cover=COVER[:1])
    assert name["f0"] is None and name["f1"] is None and name["s"] is None
    assert P.planted("A1", name) is None


def test_s_is_the_eleventh_trading_day_after_the_day_the_cover_count_describes():
    # 24 January 2020 is a Friday: the 27th is the first trading day after it, 10 February the eleventh
    assert name_of()["s"] == d("2020-02-10")


# --- the plants: each changes what the rule says and nothing else ---------------------------------------------------

def test_no_plant_changes_what_it_is_handed():
    name, other = name_of(), name_of(scale=3.0)
    kept = copy.deepcopy((name, other))
    for code in P.PLANTS:
        P.planted(code, name, other)
    assert (name, other) == kept


@pytest.mark.parametrize("code, cover, sheet", [
    ("A1", {1: 1000}, {}), ("A2", {1: 1000}, {1: 1000}), ("A3", {1: 1000, 2: 1000}, {}), ("A5", {1: 1 / 1000}, {}), ("A6", {1: 1.9}, {}),
    ("A7", {0: 1000, 1: 1000, 2: 1000, 3: 1000}, dict.fromkeys(range(6), 1000)),
    ("B1", {1: 0.6, 2: 0.6, 3: 0.6}, {}), ("B2", {1: 1.4, 2: 1.4, 3: 1.4}, {})])
def test_the_scale_and_class_plants(code, cover, sheet):
    name = name_of()
    got = P.planted(code, name)
    for rows, by, read in ((COVER, cover, cover_of), (SHEET, sheet, sheet_of)):
        assert read(got["facts"]) == [(row["end"], pytest.approx(row["val"] * by.get(i, 1)), row["filed"]) for i, row in enumerate(rows)]
    assert got["bars"] == name["bars"] and got["splits"] == name["splits"]


def test_a4_is_a3_with_the_balance_sheets_tag_taken_out():
    got = P.planted("A4", name_of())
    assert cover_of(got["facts"]) == cover_of(P.planted("A3", name_of())["facts"]) and sheet_of(got["facts"]) == []


def split_parts(code):
    name = name_of()
    got = P.planted(code, name)
    halved = [bar[0] for bar, was in zip(got["bars"], name["bars"], strict=True) if bar[1] == was[1] / 2]
    same = [bar[0] for bar, was in zip(got["bars"], name["bars"], strict=True) if bar == was]
    cover = {i: b[1] / a[1] for i, (a, b) in changed(cover_of(name["facts"]), cover_of(got["facts"])).items()}
    sheet = {i: b[1] / a[1] for i, (a, b) in changed(sheet_of(name["facts"]), sheet_of(got["facts"])).items()}
    return {"first_halved": min(halved, default=None), "last_same": max(same, default=None), "splits": got["splits"], "cover": cover, "sheet": sheet}


AFTER_S = {"cover": {2: 2, 3: 2}, "sheet": {4: 2, 5: 2}}


def test_c1_halves_the_closes_from_s_lists_the_split_and_doubles_the_counts_that_describe_s_or_later():
    assert split_parts("C1") == {"first_halved": d("2020-02-10"), "last_same": d("2020-02-07"), "splits": [(d("2020-02-10"), 2.0)], **AFTER_S}


def test_c2_is_c1_with_the_split_not_in_the_list():
    assert split_parts("C2") == {**split_parts("C1"), "splits": []}


def test_c3_moves_s_to_the_trading_day_before_f0_was_filed_and_doubles_its_count():
    got = split_parts("C3")
    assert got["splits"] == [(d("2020-01-30"), 2.0)] and got["first_halved"] == d("2020-01-30")
    assert got["cover"] == {1: 2, 2: 2, 3: 2} and got["sheet"] == AFTER_S["sheet"]


def test_f0s_count_is_doubled_once_where_it_describes_the_day_of_the_split_or_later():
    cover = [COVER[0], {**COVER[1], "end": "2020-01-31"}, *COVER[2:]]
    assert cover_of(P.planted("C3", name_of(cover=cover))["facts"])[1][1] == 2 * 1010e6


def test_c4_moves_s_to_the_fifth_trading_day_after_f0_was_filed_and_doubles_its_count():
    got = split_parts("C4")
    assert got["splits"] == [(d("2020-02-07"), 2.0)] and got["cover"] == {1: 2, 2: 2, 3: 2} and got["sheet"] == AFTER_S["sheet"]


def test_c5_is_c1_with_f1s_count_left_as_filed():
    assert split_parts("C5") == {**split_parts("C1"), "cover": {3: 2}}


def test_d1_dates_f1s_rows_the_day_after_f0():
    name = name_of()
    got = P.planted("D1", name)["facts"]
    assert changed(cover_of(name["facts"]), cover_of(got)) == {2: (("2020-04-24", 1020e6, "2020-04-30"), ("2020-04-24", 1020e6, "2020-02-01"))}
    assert sorted(changed(sheet_of(name["facts"]), sheet_of(got))) == [3, 4]


def test_d2_takes_out_every_count_filed_after_f0():
    got = P.planted("D2", name_of())["facts"]
    assert [row[0] for row in cover_of(got)] == ["2019-10-25", "2020-01-24"]
    assert [row[0] for row in sheet_of(got)] == ["2019-09-30", "2019-12-31", "2018-12-31"]


def test_d3_moves_the_day_f0s_cover_count_describes_one_year_on():
    name = name_of()
    got = P.planted("D3", name)["facts"]
    assert changed(cover_of(name["facts"]), cover_of(got)) == {1: (("2020-01-24", 1010e6, "2020-01-31"), ("2021-01-24", 1010e6, "2020-01-31"))}
    assert sheet_of(got) == sheet_of(name["facts"])


def test_d4_files_f0s_cover_count_again_at_twice_the_value_on_f1s_day():
    name = name_of()
    got = P.planted("D4", name)["facts"]
    assert cover_of(got) == [*cover_of(name["facts"]), ("2020-01-24", 2020e6, "2020-04-30")]


def test_e1_and_e2_put_the_other_companys_rows_in():
    name, other = name_of(), name_of(scale=3.0)
    assert cover_of(P.planted("E1", name, other)["facts"]) == cover_of(other["facts"])
    got = P.planted("E2", name, other)["facts"]
    assert cover_of(got) == cover_of(name["facts"])[:1] + cover_of(other["facts"])[1:]
    assert sheet_of(got) == sheet_of(name["facts"])[:1] + sheet_of(other["facts"])[1:]


def test_e3_puts_the_other_companys_bars_in_from_s_on():
    name, other = name_of(), name_of(scale=3.0)
    got = P.planted("E3", name, other)
    assert got["bars"] == [b for b in name["bars"] if b[0] < name["s"]] + [b for b in other["bars"] if b[0] >= name["s"]]
    assert got["facts"] == name["facts"]


def test_f1_gives_every_bar_the_next_bars_close():
    name = name_of()
    got = P.planted("F1", name)["bars"]
    assert [bar[0] for bar in got] == [bar[0] for bar in name["bars"]]
    assert [bar[1] for bar in got[:-1]] == [bar[1] for bar in name["bars"][1:]] and got[-1] == name["bars"][-1]


def test_f2_is_c1_with_the_closes_before_s_halved_too():
    name, got, split = name_of(), P.planted("F2", name_of()), P.planted("C1", name_of())
    assert [bar[1] for bar in got["bars"]] == [bar[1] / 2 for bar in name["bars"]]
    assert got["facts"] == split["facts"] and got["splits"] == split["splits"]


@pytest.mark.parametrize("code, days", [("F3 (9 days)", 9), ("F3 (12 days)", 12)])
def test_f3_takes_out_the_bars_that_end_on_the_as_of_day(code, days):
    name = {**name_of(), "old_close_day": d("2020-06-30")}
    got = P.planted(code, name)["bars"]
    out = [bar[0] for bar in name["bars"] if bar not in got]
    assert len(out) == days and out[-1] == d("2020-06-30") and out == weekdays(out[0].isoformat(), "2020-06-30")


# --- what a member month is counted as ------------------------------------------------------------------------------

def row(cap, how="the newest count, accepted", why=None):
    return {"market_cap": cap, "share_count_how": how, "no_market_cap_why": why}


PENDING = "the last accepted count: the newest is pending"


def test_a_month_is_put_in_its_class():
    honest = row(1e9)
    assert P.classify(honest, row(1e9 * (1 + 1e-12)), False) == P.NOT_AT_WORK
    assert P.classify(honest, row(1e9), True) == P.HELD
    assert P.classify(honest, row(None, why="too old"), True) == P.NO_CAP
    assert P.classify(honest, row(1.00001e9), True) == P.LET_THROUGH
    assert P.classify(honest, row(1.00001e9), False) == P.LET_THROUGH


def test_another_figure_with_the_row_saying_the_newest_is_pending_is_counted_on_its_own():
    assert P.classify(row(1e9), row(1.01e9, how=PENDING), True) == P.SAID
    # where the honest run says it too, it says nothing of the fault
    assert P.classify(row(1e9, how=PENDING), row(1.01e9, how=PENDING), True) == P.LET_THROUGH


def test_no_market_cap_and_no_reason_is_not_a_catch():
    with pytest.raises(ValueError):
        P.classify(row(1e9), row(None), True)


def reached_on(code, day, other=None):
    name = {**name_of(), "old_close_day": d("2020-06-30")}
    return P.reaches(code, name, P.planted(code, name, other))(d(day))


@pytest.mark.parametrize("code, first, last", [
    ("A1", "2020-01-31", "2020-04-29"), ("A3", "2020-01-31", "2020-07-30"), ("A4", "2020-01-31", "2020-07-30"),
    ("C1", "2020-02-10", "2020-04-29"), ("C2", "2020-02-10", "2020-04-29"),
    ("C3", "2020-01-31", "2020-04-29"), ("C5", "2020-04-30", "2020-07-30")])
def test_a_month_is_reached_from_the_day_the_planted_row_is_public_until_a_later_count_is(code, first, last):
    before, after = d(first) - timedelta(days=1), d(last) + timedelta(days=1)
    assert [reached_on(code, day) for day in (before.isoformat(), first, last, after.isoformat())] == [False, True, True, False]


def test_a_count_known_before_the_day_it_describes_no_longer_reaches_the_lab_early():
    """The ruling on issue 5 (25 Dec 2026): a count dated after its filing day is not read. The review ran before it, when this plant reached the months
    from 1 Feb to 29 Apr 2020; now it is out of the lab's reading, and is missed only from the day the honest count was filed."""
    assert [reached_on("D1", day) for day in ("2020-01-31", "2020-02-01", "2020-04-29", "2020-04-30")] == [False, False, False, True]


def test_a_count_filed_a_second_time_never_reaches_the_labs_reading():
    assert not any(reached_on("D4", day) for day in ("2020-01-31", "2020-04-29", "2020-04-30", "2020-07-31"))


def test_a_bar_plant_reaches_the_days_whose_bar_it_changes():
    assert reached_on("F2", "2020-02-07") and not reached_on("F2", "2020-02-10")
    assert reached_on("F3 (9 days)", "2020-06-30") and not reached_on("F3 (9 days)", "2020-07-31")
    assert not reached_on("F3 (9 days)", "2020-05-29")


# --- the summary and the lab's own functions on the made name -------------------------------------------------------

def test_the_months_let_through_are_counted_until_an_honest_count_takes_over():
    kinds = [P.NOT_AT_WORK, P.LET_THROUGH, P.HELD, P.LET_THROUGH, P.NOT_AT_WORK, P.LET_THROUGH]
    assert P.before_an_honest_count(kinds) == {"member_months": 2, "an_honest_count_took_over": True}
    assert P.before_an_honest_count(kinds[:4]) == {"member_months": 2, "an_honest_count_took_over": False}
    assert P.before_an_honest_count([P.NOT_AT_WORK]) == {"member_months": 0, "an_honest_count_took_over": None}


MONTHS = [("2020-02", d("2020-01-31"), "1"), ("2020-03", d("2020-02-28"), "1"), ("2020-04", d("2020-03-31"), "1"), ("2020-05", d("2020-04-30"), "1"),
          ("2020-08", d("2020-07-31"), "1")]


def test_the_labs_own_functions_are_run_on_the_plant():
    name = {**name_of(), "members": MONTHS}
    honest = P.lab_rows(name, name)
    assert [r["market_cap"] for r in honest][:1] == [pytest.approx(1010e6 * next(b[1] for b in name["bars"] if b[0] == d("2020-01-31")))]
    kinds = [kind for kind, _, _ in P.outcomes("C1", name, honest, None)]
    assert kinds == [P.NOT_AT_WORK, P.HELD, P.HELD, P.NOT_AT_WORK, P.NOT_AT_WORK]
    six = P.outcomes("A6", name, honest, None)
    assert [kind for kind, _, _ in six] == [P.LET_THROUGH] * 3 + [P.NOT_AT_WORK] * 2 and six[0][1] == pytest.approx(1.9)


def test_no_ratio_is_given_for_a_plant_whose_ratio_is_a_change_in_the_names_own_price():
    name = {**name_of(), "members": MONTHS, "old_close_day": d("2020-06-30")}
    got = P.outcomes("F1", name, P.lab_rows(name, name), None)
    assert {kind for kind, _, _ in got} == {P.LET_THROUGH} and {ratio for _, ratio, _ in got} == {None}
