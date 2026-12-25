"""
The tables of report 02c (research/reports/02c-market-caps.md) held to the result files, each figure by the exact path it is on (RULES.md, 14 Dec 2026, 5.3).
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
RESULTS = REPO / "research" / "workstreams" / "phase_2" / "results"
REPORT = (REPO / "research" / "reports" / "02c-market-caps.md").read_text(encoding="utf-8")


def _file(name: str) -> dict:
    return json.loads((RESULTS / f"{name}.json").read_text(encoding="utf-8"))


def _rows(starts_with: str) -> list[list[str]]:
    return [[cell.strip() for cell in line.strip("|\n").split("|")] for line in REPORT.splitlines() if line.startswith(f"| {starts_with}")]


@pytest.mark.parametrize("label, at, which", [("every month", 0, "of_the_44"), ("in the test window", 1, "of_the_44")])
@pytest.mark.parametrize("starts, rule", [("(a)", "a"), ("(b) ", "b"), ("(b), with 24", "b, two years")])
def test_the_two_tables_of_the_deal_rules(label, at, which, starts, rule):
    got = [index["rules"][label][rule] for index in _file("market_caps_deals")["indexes"].values()]
    total = lambda *path: sum(_at(one, path) for one in got)  # noqa: E731
    want = [total("member_months_blanked"), *(total("of_the_blanked", word) for word in ("right", "near", "wrong", "cannot say")), total(which, "caught"), total("of_the_170_jumps", "caught")]
    assert [int(cell.replace(",", "")) for cell in _rows(starts)[at][1:]] == want


def _at(node, path):
    for step in path:
        node = node[step]
    return node


def test_the_words_beside_the_deal_rules():
    indexes = _file("market_caps_deals")["indexes"].values()
    every = lambda rule, *path: sum(_at(one["rules"]["every month"][rule], path) for one in indexes)  # noqa: E731
    assert every("a", "of") == 115181 and "115,181" in REPORT
    assert [every(rule, "of_the_44", "caught_by_it_or_issue_2") for rule in ("a", "b", "b, two years")] == [41, 36, 39]
    assert every("a, amendments too", "member_months_blanked") - every("a", "member_months_blanked") == 111
    assert every("a", "member_months_blanked") - every("a, by the report's day", "member_months_blanked") == 126
    assert sum(one["part_of_the_filing_list_is_not_on_disk"]["every month"]["member_months"] for one in indexes) == 11687
    assert sum(one["the_ruling_on_issue_2_by_itself"]["every month"]["member_months"] for one in indexes) == 88


@pytest.mark.parametrize("starts, hold", [("21 trading", 21), ("63 |", 63), ("126 |", 126), ("252 |", 252)])
def test_under_armours_table(starts, hold):
    found = _file("market_caps_returns")["1_under_armour"]
    rows = [one for one in found["holds"] if one["hold"] == hold and one["lab_less_right"] is not None]
    largest = max(rows, key=lambda one: abs(one["lab_less_right"]))
    row = _rows(starts)[0]
    assert (int(row[1]), float(row[2])) == (len(rows), round(abs(largest["lab_less_right"]), 1))
    assert largest["entry"] == "2016-12-01" and f"{largest['lab_pct']:+.2f}% and {largest['right_pct']:+.2f}%" in row[3]
    assert found["member_holds_touched"] == 44 and found["different"] == 32


@pytest.mark.parametrize("key", ["DWDP", "ENOV", "VYX", "YUM", "CTXS", "PNR", "ASH", "SNX", "XPO", "ZD", "WYN"])
def test_the_table_of_other_names(key):
    row = _rows(f"{key} |")[0]
    step = next(one["adjusted_step"] for one in _file("market_caps_returns_more")["7_a_handout_the_series_does_not_carry"]["candidates"] if one["key"] == key)
    index = "sp500" if row[1] == "S&P 500" else "sp400"
    holds = _file("market_caps_ic_bound")["indexes"][index]["holds_with_a_wrong_day_in_them"]
    assert row[3] == f"x {step:.2f}"
    assert [int(n) for n in row[4].split(",")] == [holds.get(f"{key} {hold}", 0) for hold in (21, 63, 126, 252)]


def test_the_bound():
    alone, wide = _file("market_caps_ic_bound_uaa")["indexes"]["sp500"], _file("market_caps_ic_bound")["indexes"]
    most = {name: one["headline_21"]["the_mean_moves_by_at_most"] for name, one in alone["entries"].items()}
    spread = lambda names: (round(min(most[name] for name in names), 4), round(max(most[name] for name in names), 4))  # noqa: E731
    apart = ("WS06-REVIND", "WS06-INDMOM")
    assert alone["summary"]["headline_verdicts_that_could_change"] == [] and alone["summary"]["verdicts"] == 26
    assert spread([name for name in most if name.startswith("WS02")]) == (0.0003, 0.0013)
    assert spread([name for name in most if name.startswith("WS06") and name not in apart]) == (0.0015, 0.0024)
    assert spread([name for name in most if "NULL" in name.upper()]) == (0.0002, 0.0002)
    assert [round(most[name], 4) for name in (*apart, "WS00-H2016")] == [0.0092, 0.0116, 0.0043]
    assert set(wide["sp500"]["summary"]["headline_verdicts_that_could_change"]) == {"WS02-NOA", "WS06-SEASON", *apart, "P1-KNOWN-NULL-3"}
    assert wide["sp400"]["summary"]["headline_verdicts_that_could_change"] == ["WS00-H2016"]


@pytest.mark.parametrize("starts, index, name, end", [("WS02-NOA", "sp500", "WS02-NOA", "t_highest"), ("WS06-SEASON", "sp500", "WS06-SEASON", "t_lowest"),
                                                      ("P1-KNOWN-NULL-3", "sp500", "P1-KNOWN-NULL-3", "t_lowest"), ("WS00-H2016, S&P 400", "sp400", "WS00-H2016", "t_lowest")])
def test_the_table_of_verdicts_that_are_not_excluded(starts, index, name, end):
    row, got = _rows(starts)[0], _file("market_caps_ic_bound")["indexes"][index]["entries"][name]["headline_21"]
    assert row[1:4] == [f"{got['mean_ic']:+.4f}", f"{got['the_mean_moves_by_at_most']:.4f}", f"{got['t']:+.2f}"]
    assert row[4].endswith(f"{got[end]:+.2f}") and row[5] == f"{got['students_bar']:.2f}, {got['noise_bar']:.2f}"


def test_the_filings_needed():
    found = _file("market_caps_returns")["5_filings_needed"]
    assert found["under_armour_calls"] == 2 and all(one["accession"] in REPORT for one in found["under_armour"])
    assert found["carnival_calls_for_every_report"] == 43
