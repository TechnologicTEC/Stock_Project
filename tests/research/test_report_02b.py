"""
Report 02b's tables (research/reports/02b-filed-figures.md) held to the result files they are copied from, each cell to its exact path (RULES.md, 14 Dec
2026, 5.3). A table made again moves a printed share by a tenth here and there, and nobody sees it by eye.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "research" / "reports" / "02b-filed-figures.md"
RESULTS = ROOT / "research" / "workstreams" / "phase_2" / "results"
YEARS = ("2016", "2017", "2018", "2019", "2020", "2022", "2024", "all")
INDEXES = ("sp500", "sp400")


@lru_cache(maxsize=None)
def result(name: str) -> dict:
    return json.loads((RESULTS / f"{name}.json").read_text(encoding="utf-8"))


def tables(heading: str) -> list[list[list[str]]]:
    """The tables under a heading, each a list of rows, each a list of cells; the header row first."""
    part = REPORT.read_text(encoding="utf-8").split(f"\n## {heading}", 1)[1].split("\n## ", 1)[0]
    out = []
    for block in re.findall(r"(?:^\|.*\n)+", part + "\n", flags=re.M):
        rows = [[cell.strip().strip("*") for cell in line.strip().strip("|").split("|")] for line in block.splitlines()]
        out.append([row for row in rows if not set("".join(row)) <= set("-: ")])
    return out


def table_with(heading: str, words: str) -> list[list[str]]:
    return next(rows[1:] for rows in tables(heading) if words in " | ".join(rows[0]))


def number(text: str) -> float:
    return float(text.replace(",", "").rstrip("%"))


@pytest.mark.parametrize("heading, place, path", [("2. ", 0, "covered"), ("2. ", 1, "covered"), ("3. ", 0, "signals"), ("3. ", 1, "signals")])
def test_coverage_is_the_newest_tables(heading, place, path):
    index, shares = INDEXES[place], result("filed_check_two_ways")[path]
    wrong = []
    for name, *cells in tables(heading)[place][1:]:
        name = name.replace(" (new)", "")
        mine = shares.get(name) or shares[name[0].lower() + name[1:]]
        wrong += [(name, year, cell, mine[index][year]) for year, cell in zip(YEARS, cells, strict=True) if number(cell.split(">")[-1]) != mine[index][year]]
    assert wrong == []


def test_what_the_first_rulings_blank_is_the_newest_tables():
    got = result("filed_check_two_ways")
    paths = ("blank_for_two_bases", "no_second_version", "no_second_version_of_those_put_together")
    rows = table_with("5. ", "Blank for two bases")
    assert len(rows) == 18
    assert [(name, path) for name, *cells in rows for path, cell in zip(paths, cells, strict=True)
            if [number(one) for one in cell.split(",")] != [got[path][name][index]["all"] for index in INDEXES]] == []

    below = {name: tuple(int(re.search(r"\((\d+)\)", cell)[1]) for cell in cells) for name, *cells in table_with("5. ", "S&P 500 | S&P 400")}
    assert below == {name: tuple(got["blank_below_zero_member_months"][name][index] for index in INDEXES) for name in got["blank_below_zero_member_months"]}


def _of(cell: str) -> tuple[int, int, float]:
    lost, of, share = re.fullmatch(r"([\d,]+) of ([\d,]+) \(([\d.]+)%\)", cell).groups()
    return int(number(lost)), int(number(of)), float(share)


def test_the_zeros_held_back_are_the_counts():
    from research.lab import filed_figures

    count = result("filed_decisions_count")["indexes"]
    rows = table_with("7. ", "Zeros held back")
    assert {row[0] for row in rows} == filed_figures.MAY_BE_ZERO
    for name, *cells in rows:
        for index, (held, by_rule) in zip(INDEXES, (cells[:2], cells[2:]), strict=True):
            window = count[index]["the test window"]
            mine = next(row for row in window["zeros held back"] if row["item"] == name)
            by = {row["decision"][:2]: row["lost"] for row in window["lost"] if row["item"] == name and row["what"] == "may be zero"}
            assert _of(held) == (mine["held back"], mine["of"], round(100 * mine["held back"] / mine["of"], 1)), (name, index)
            assert [int(number(one)) for one in by_rule.split(";")] == [by.get(rule, 0) for rule in ("17", "19", "14")], (name, index)


def test_the_years_before_that_were_blanked_are_the_counts():
    count, shares = result("filed_decisions_count")["indexes"], result("filed_check_two_ways")["with_a_year_before"]
    rows = table_with("7. ", "The year before")
    lost = {index: {row["item"]: row for row in count[index]["the test window"]["lost"] if row["decision"].startswith("15")} for index in INDEXES}
    assert {row[0] for row in rows} == set(lost["sp500"]) | set(lost["sp400"])
    for name, *cells in rows:
        for index, (cell, now) in zip(INDEXES, (cells[:2], cells[2:]), strict=True):
            mine = lost[index][name]
            assert _of(cell) == (mine["lost"], mine["of"], round(100 * mine["lost"] / mine["of"], 2)) and number(now) == shares[name][index]["all"], (name, index)


def test_the_five_names_whose_year_before_can_be_another_business_are_the_counts():
    there = {name: tuple(int(cell) for cell in cells) for name, _, *cells in table_with("7. ", "Still handed")}
    count = result("filed_decisions_count")["indexes"]

    assert there == {name: (one["months"], one["blank now"], one["still handed"]) for index in INDEXES for name, one in count[index]["another business's assets a year before"].items()}
