"""Report 02d, part C: its tables are held to the result files, figure by figure."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RESULTS = REPO / "research" / "workstreams" / "phase_2" / "results"
PART = (REPO / "research" / "reports" / "02d-returns.md").read_text(encoding="utf-8").partition("\n# Part C")[2]


def result(name: str) -> dict:
    return json.loads((RESULTS / f"returns_{name}.json").read_text(encoding="utf-8"))


def table(heading: str) -> list[list[str]]:
    part = PART.partition(f"\n## {heading}")[2].partition("\n## ")[0]
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in part.splitlines() if line.startswith("|")]
    return [row for row in rows if not set(row[0]) <= set("-: ")][1:]


def pct(value: float) -> str:
    return f"{100 * (value - 1):+.1f}%"


def day(text: str) -> str:
    return datetime.strptime(text, "%d %b %Y").date().isoformat()


def test_the_second_reading_holds_and_the_six_faults_are_seen_in_both_layers():
    reading, plants = result("second_reading"), result("second_reading_plants")["plants"]
    assert reading["ruled_days"] == 57 and reading["differences"] == [] and reading["wrong_days"] == []
    rows = table("C.2")
    assert len(rows) == len(plants) == 6
    for row, one in zip(rows, plants):
        assert row[1] == one["key"] and one["the_control_passes"] and one["says_nothing_new_of_other_keys"] and one["seen_in"] == ["the_tables", "the_labs_days"]
        assert row[2:] == ["Yes", "Yes", "Passes"], one["key"]


def test_aimcos_day_is_as_measured():
    aimco, rows = result("aimco"), {row[0]: row[1:] for row in table("C.3")}
    now = aimco["the_day"]
    assert rows["The day's return"] == [f"{100 * (now['returns'][side] - 1):+.2f}%" for side in ("before", "after")] + ["None"]
    changed = aimco["changed"]["sp500"]
    assert rows["Momentum's day"] == [f"{100 * (now['momentum'][side] - 1):+.2f}%" for side in ("before", "after")] + [str(len(changed["momentum"]))]
    assert rows["What the day does to the share count"] == [f"x {now['share_count'][side]:.4f}" for side in ("before", "after")] + [str(len(changed["shares"]))]
    assert changed["shares"].keys() == changed["market_cap"].keys() and set(aimco["changed"]) == {"sp500"}
    later = aimco["november_2020"]
    assert f"{100 * (later['the_day_as_momentum_reads_it'] - 1):.1f}%" in PART and f"+{100 * (later['the_same_with_the_shares_paid_in_it'] - 1):.1f}%" in PART
    assert later["member_months_whose_momentum_reads_across_it"] == []


def test_the_three_that_went_in_are_as_the_lab_has_them():
    each = {(one["key"], one["day"]): one for one in result("b_every_key_cc")["each"]}
    rows = table("C.4")
    assert len(rows) == 3
    for row in rows:
        one = each[row[0], day(row[1])]
        assert row[2] == ", ".join(f"{close:.2f}" for close in one["closes_as_traded"]) and row[3].endswith(f"at {one['handed_out_close']:.2f}"), row[0]
        assert row[4:] == [pct(one["the_labs_day_before"]), pct(one["the_labs_day_after"]), pct(one["a_holders_day"])], row[0]


def test_kellogg_and_carey_are_as_measured():
    each = {one["key"]: one for one in result("cc_closes")["each"]}
    rows = table("C.5")
    assert {row[0] for row in rows} == {"K", "WPC"}
    for row in rows:
        one = each[row[0]]
        assert row[1] == datetime.fromisoformat(one["day"]).strftime("%d %b %Y").lstrip("0") and row[2] == f"{one['the_check']['close_on_the_day']:.2f}"
        assert row[3:] == [f"{100 * one['measured']['the_labs_day']:+.2f}%", f"{100 * one['measured']['a_holders_day']:+.2f}%", f"{100 * one['measured']['gap']:.2f} points"] and not one["measured"]["over_one_point"]


def test_the_comparison_and_the_four_checks_say_what_the_report_says():
    compare, events, every = result("cc_compare"), result("events"), result("b_every_key_cc")
    assert compare["changed"] == 4 and compare["wrong"] == compare["not_as_the_second_reading"] == compare["without_a_second_reading"] == [] and compare["changed_in"] == {"returns": 3, "momentum": 4, "count": 1}
    assert compare["key_days"] == [3256220, 3256220] and "3,256,220 key days" in PART
    assert events["ruled_in"] == 57 and events["ruled_in_and_still_wrong"] == [] and not any(row["what"].startswith("TWICE") for row in result("opposite")["listed"])
    assert every["changed"] == every["ruled"] == 57 and every["changed_in"] == {"returns": 57, "momentum": 47, "count": 18} and not any(every["wrong"].values())
    assert result("opposite")["by_what"]["NOTHING EXPLAINS IT"] == result("opposite_run2")["by_what"]["NOTHING EXPLAINS IT"]


def test_the_holds_are_as_counted():
    rows = {(row[0], row[1]): row[2:] for row in table("C.8")}
    assert len(rows) == 8
    added, whole = result("b_holds_after_cc"), result("b_holds_before_cc")
    for index, name in (("sp500", "S&P 500"), ("sp400", "S&P 400")):
        for hold in ("21", "63", "126", "252"):
            new, one = added[index]["to_may_2024"][hold], whole[index]["to_may_2024"][hold]
            assert rows[name, hold] == [str(new["holds"]), f"{new['median']:.1%}" if new["holds"] else "None", str(one["holds"]), f"{one['worth_more']}, {one['worth_less']}", f"{one['median']:.1%}", f"{one['largest']:.0%}",
                                        str(one["by_size"]["over 5%"]), str(one["by_size"]["over 25%"])], (index, hold)
    assert [added[index]["momentum_member_months"]["holds"] for index in ("sp500", "sp400")] == [36, 0] and [whole[index]["momentum_member_months"]["holds"] for index in ("sp500", "sp400")] == [179, 231]


def test_duponts_count_is_as_read():
    dupont = result("dupont")
    first = dupont["the_first_month_as_of_after_the_offer"]
    assert dupont["over_10_percent_off"] == [] and first["as_of"] == "2021-02-26" and f"{first['the_tables_count']:,.0f}" in PART and f"{dupont['the_tables_count_falls_by']:,.0f}" in PART
    assert f"{max(abs(one['off']) for one in dupont['each']):.1%}" in PART
