"""Report 02d, part B: its tables are held to the result files, figure by figure."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RESULTS = REPO / "research" / "workstreams" / "phase_2" / "results"
REPORT = (REPO / "research" / "reports" / "02d-returns.md").read_text(encoding="utf-8")


def result(name: str) -> dict:
    return json.loads((RESULTS / f"returns_{name}.json").read_text(encoding="utf-8"))


def table(heading: str) -> list[list[str]]:
    part = REPORT.partition(f"\n## {heading}")[2].partition("\n## ")[0]
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in part.splitlines() if line.startswith("|")]
    return [row for row in rows if not set(row[0]) <= set("-: ")][1:]


def pct(value: float) -> str:
    return f"{100 * (value - 1):+.1f}%"


def test_every_day_put_right_is_in_the_table_as_the_result_has_it():
    whole = result("b_every_key")
    rows = {(row[0], datetime.strptime(row[1], "%d %b %Y").date().isoformat()): row for row in table("B.2")}
    assert len(rows) == len(whole["each"]) == whole["ruled"] == whole["changed"] == 54 and not any(whole["wrong"].values())
    for one in whole["each"]:
        row = rows[one["key"], one["day"]]
        assert row[2] == one["ruling"] and row[3] == ", ".join(f"{close:.2f}" for close in one["closes_as_traded"]), one["key"]
        assert row[5:] == [pct(one["the_labs_day_before"]), pct(one["the_labs_day_after"]), pct(one["a_holders_day"])], one["key"]


def test_the_holds_are_as_counted():
    holds, rows = result("b_holds"), {(row[0], row[1]): row[2:] for row in table("B.5")}
    assert len(rows) == 8
    for index, name in (("sp500", "S&P 500"), ("sp400", "S&P 400")):
        for hold, one in holds[index]["to_may_2024"].items():
            by = one["by_size"]
            assert rows[name, hold] == [str(one["holds"]), f"{one['worth_more']}, {one['worth_less']}", f"{one['median']:.1%}", f"{one['largest']:.0%}", str(by["over 5%"]), str(by["over 25%"])], (index, hold)


def test_the_checks_and_the_plants_say_what_the_report_says():
    events = result("events_run2")                                                                 # part B's own runs, renamed when the checks were run again on 27 Dec 2026
    assert events["ruled_in"] == 54 and events["ruled_in_and_still_wrong"] == []
    assert not any(row["what"].startswith("TWICE") for row in result("opposite_run2")["listed"])
    assert [len(one["seen_by"]) for one in result("b_plants")["plants"].values()] == [2, 3, 2]
    closes = result("b_first_closes")
    assert closes["calls_made_this_run"] == 26 and [row[0] for row in closes["failed_the_check"]] == ["O"]
    assert result("b_filings_first")["calls"] + result("b_filings_second")["calls"] == 30
    assert "3,256,220 key days" in REPORT and result("b_every_key")["key_days"] == [3256220, 3256220]
