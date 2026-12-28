"""Report 02d's tables and figures, held to the result files they are copied from (part A of the returns, 26 Dec 2026)."""
from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
REPORT = (REPO / "research/reports/02d-returns.md").read_text(encoding="utf-8")
RESULTS = REPO / "research/workstreams/phase_2/results"
MOMENTUM = "momentum (the score, the control table)"


def result(name: str) -> dict:
    """Part A's own result: the first run of a check that part B ran again."""
    first = RESULTS / f"returns_{name}_run1.json"
    return json.loads((first if first.is_file() else RESULTS / f"returns_{name}.json").read_text(encoding="utf-8"))


def section(heading: str) -> str:
    start = REPORT.index(heading)
    following = re.search(r"\n## ", REPORT[start + 5:])
    return REPORT[start:start + 5 + following.start()] if following else REPORT[start:]


def cells(text: str) -> list[list[str]]:
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in text.splitlines() if line.startswith("|")]
    return [row for row in rows if not set(row[0]) <= set("-: ")]


def day_of(text: str) -> str:
    return datetime.strptime(text, "%d %b %Y").date().isoformat()


def reach(event: dict, name: str) -> int:
    return sum(event[index]["to_may_2024"]["features"].get(name, 0) for index in ("sp500", "sp400") if index in event)


def holds(event: dict) -> str:
    return ", ".join(str(sum(event[index]["to_may_2024"]["holds"][length] for index in ("sp500", "sp400") if index in event)) for length in ("21", "63", "126", "252"))


EVENTS = {(one["key"], one["day"]): one for one in result("events")["events"]}
TABLE = [row for row in cells(section("## 2. ")) if len(row) == 7 and row[0] != "Key"]


def test_every_event_that_touches_something_is_in_the_table_once_and_the_rest_are_named():
    shown = [(row[0], day_of(row[1])) for row in TABLE]

    assert len(shown) == len(set(shown)) and set(shown) == {at for at, one in EVENTS.items() if one["touches"] != "nothing"}
    line = next(line for line in section("## 2. ").splitlines() if line.startswith("- **Ten touch nothing"))
    nothing = [key for (key, _), one in EVENTS.items() if one["touches"] == "nothing"]
    assert len(nothing) == 10 and all(key in line for key in nothing)


@pytest.mark.parametrize("row", TABLE, ids=lambda row: f"{row[0]} {row[1]}")
def test_each_row_is_its_events(row):
    event = EVENTS[row[0], day_of(row[1])]
    size = f"{event['size'] * 100:.1f}%"

    assert row[3] == event["class"], row
    assert row[4] == {"the step": f"~{size}", "the most it can be": f"under {size}"}.get(event["size_from"], size), row
    assert row[5] == holds(event), row
    assert row[6] == f"{reach(event, MOMENTUM)}, {reach(event, 'WS06-RESMOM')}", row


def test_the_counts_of_the_bottom_line():
    found = result("events")
    top = section("## Bottom line")

    assert found["count"]["missing, confirmed"] == 26 and found["count"]["missing, likely"] == 24 and found["count"]["missing, cannot be said"] == 1
    assert "**51 events are missing**: 26 confirmed in filings, 24 likely, and 1 that cannot be said" in top
    assert found["touch"] == {"holds": 45, "features alone": 9, "nothing": 10} and "45 of the 64 rows cross a member hold" in top
    assert found["holds_to_may_2024"] == {"21": 41, "63": 121, "126": 235, "252": 479} and "41, 121, 235 and 479" in top
    assert found["alpaca_calls"] == 15 and found["sec_calls"] == 25 and "25 calls at SEC and 15 at Alpaca" in top
    assert sum(one["class"] == "confirmed" and one["group"] == "another amount" for one in EVENTS.values()) == 9


def test_the_measure_of_the_three_ways():
    found = result("ways")["measure"]
    rows = {row[0]: row[1] for row in cells(section("## 3. ")) if len(row) == 2}

    assert rows["Known events, one for each company and day"] == str(found["events"]) == "63"
    assert rows["A, the spin-off tag"] == str(found["A"]) and rows["B, item 2.01 within the days"] == str(found["B"]) and rows["C, Form 10-12B"] == str(found["C"])
    assert rows["B with a fall of 10% or more"] == str(found["B_and_a_fall_of_10%"]) and rows["None of the three"] == str(found["none_of_the_three"])
    assert rows["Alpaca's typed list"] == str(found["typed"])


def test_what_is_not_read_and_the_indexes():
    ways, indexes, text = result("ways"), result("indexes"), section("## 3. ")

    assert ways["deals"]["reports_read"] == 1957 and "1,957" in text
    assert len({one["accession"] for one in ways["deals"]["each"]}) == 969 and "969" in text
    assert ways["deals"]["keys_with_a_page_missing"] == 33 and "33 keys" in text
    assert indexes["companies"] == 322 and "322 companies" in text and f"{indexes['filings']:,}" in text


def test_the_other_keys_and_the_opposite():
    same, opposite = result("same_company"), result("opposite")

    assert (len(same["groups"]), same["rulings_that_act"], same["rulings_held_to_another_key"]) == (17, 310, 8)
    assert "17 companies" in section("## 4. ") and "310 rulings" in section("## 4. ")
    assert opposite["left_over_1_percent"] == 411 and "411" in section("## 5. ") and f"{opposite['key_days_read']:,}" in section("## 5. ")
    large = {(row[0], day_of(row[1])): row[3] for row in cells(section("## 5. ")) if len(row) == 4 and row[0] != "Key"}
    assert large == {(one["key"], one["day"]): f"{one['the_series_is_over_a_holders_figure_by'] * 100:+.1f} points" for one in opposite["a_large_dividend_on_a_smaller_base"]}


def test_the_43_days():
    assert result("events")["days_43"] == {"a real move": 25, "an event": 18}
    assert "18 are events and 25 are real moves" in section("## 6. ")
