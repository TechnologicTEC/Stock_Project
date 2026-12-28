"""Report 02d, part D: its tables and the figures of its words are held to the result files, figure by figure."""
from __future__ import annotations

import json
import math
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
RESULTS = REPO / "research" / "workstreams" / "phase_2" / "results"
PART = (REPO / "research" / "reports" / "02d-returns.md").read_text(encoding="utf-8").partition("\n# Part D")[2]
WORDS = " ".join(PART.split())


def result(name: str) -> dict:
    return json.loads((RESULTS / f"{name}.json").read_text(encoding="utf-8"))


def tables(heading: str) -> list[list[list[str]]]:
    """Every table under a heading, without its head."""
    out, some = [], []
    for line in (PART.partition(f"\n## {heading}")[2].partition("\n## ")[0] + "\n").splitlines() + [""]:
        if line.startswith("|"):
            some.append([cell.strip() for cell in line.strip().strip("|").split("|")])
        elif some:
            out.append(some[2:])
            some = []
    return out


def test_the_seventh_build_name_by_name():
    from research.workstreams.phase_2 import market_caps_seventh_changes as seventh

    found = result("market_caps_seventh_changes")
    want = []
    for name, one in sorted(found["by_name"].items(), key=lambda item: (item[0].split()[0] != "sp500", item[0])):
        low, high = (f"{ratio:.2f}" for ratio in one["shares_new_over_old"])
        blank = one["what"] == {"no market cap now": one["months"]}
        want.append([*name.split(), "returns" if one["put_down_to"] == [seventh.BY_RETURNS] else "count", str(one["months"]), str(one["in_the_test_window"]), "Blank" if blank else low if low == high else f"{low} to {high}"])
    assert tables("D.2")[0] == want and found["passes"] and found["changed"] == 115 and "115 of its 119,347 rows" in WORDS and found["rows"] == 119347


@pytest.mark.parametrize("name", ["rebuild", "average", "close", "filings"])
def test_the_four_checks_passed_on_the_table_in_use(name):
    assert result(f"market_caps_check_{name}_build7")["passes"]
    assert {index: one["sha256"] for index, one in result("feature_tables")["sic_codes"].items()} == result("market_caps_seventh_changes")["hashes"]["after"]
    assert result("market_caps_check_average_build7")["found"]["known to be wrong, for the seventh build"]["by_name"] == {"CZR": 1}


def test_the_control_table():
    found = result("returns_d_controls")
    for row, index in zip(tables("D.3")[0], ("sp500", "sp400")):
        one = found["indexes"][index]
        assert [int(cell.replace(",", "")) for cell in row[1:]] == [one["rows"], one["changed"], one["changed_in_a_control"], one["momentum"], one["valuation"]]
        assert one["growth"] == one["profitability"] == 0
    assert found["passes"] and found["without_a_cause"] == [] and found["causes"] == {"a ruled day of the returns": 1221, "UAA's closes": 10} and len(found["by_name"]) == 34
    assert "1,221 rows by a ruled day" in WORDS and "10 by UAA's closes" in WORDS and "412 of its 91,353 rows" in WORDS and sum(one["changed_in_a_control"] for one in found["indexes"].values()) == 412


@pytest.mark.parametrize("at, index", [(0, "sp500"), (1, "sp400")])
def test_the_bound_entry_by_entry(at, index):
    entries = result("returns_d_bound")["indexes"][index]["entries"]
    rows = {row[0]: row[1:] for row in tables("D.4")[at]}
    assert list(rows) == list(entries)
    for name, row in rows.items():
        head = entries[name]["headline_21"]
        low, high = head["t_lowest"], head["t_highest"]
        reach = "Any" if math.isinf(float(low)) else f"{low:+.2f} to {high:+.2f}"
        assert row == [f"{head['mean_ic']:+.4f}", f"{head['the_mean_moves_by_at_most']:.4f}", f"{head['of_it_from_the_returns']:.4f}", f"{head['t']:+.2f}", reach, "Yes" if head["the_verdict_could_change"] else "No"], name


def test_the_words_of_the_bound():
    found = result("returns_d_bound")
    could = found["a_verdict_could_still_change"]
    assert sum(map(len, could.values())) == 9 and "nine verdicts could still change" in WORDS and could["sp400"] == ["WS00-H2016"]
    entries = found["indexes"]["sp500"]["entries"]
    alone = {name for name in could["sp500"] if entries[name]["headline_21"]["of_it_from_the_features_unknown_moves"] < 1e-12}
    assert alone == {"WS02-ACCR", "WS02-NOA", "P1-KNOWN-NULL-3"}
    noa, accr = entries["WS02-NOA"]["headline_21"], entries["WS02-ACCR"]["headline_21"]
    assert noa["t_lowest"] > 0 and not noa["its_side_could_change"] and round(noa["the_noise_bar_moves_by_at_most"], 2) == 1.06 and accr["t_highest"] < 0 and not accr["its_side_could_change"]
    assert found["days_put_right"] == 57 and found["days_that_reach_a_feature"] == 47
    for index, holds, places in (("sp500", "29, 72, 137 and 261", "69, 64, 42 and 34"), ("sp400", "23, 63, 113 and 241", "82, 50, 35 and 28")):
        moved = list(found["indexes"][index]["member_holds_whose_return_differs"].values())
        for text, figures in ((holds, [one["holds"] for one in moved]), (places, [math.floor(one["middle_places"] + 0.5) for one in moved])):
            assert [int(word) for word in text.replace(" and", ",").split(", ")] == figures and text in WORDS


def could(head: dict, low: float, high: float, noise_moves: float) -> bool:
    from research.workstreams.phase_2.market_caps_ic_bound import could_change

    return could_change(low, high, students_bar=head["students_bar"], noise_bar=head["noise_bar"], noise_moves=noise_moves, clears=head["clears_both"])


def test_noas_t_is_above_both_of_its_bars_as_they_stand():
    head = result("returns_d_bound")["indexes"]["sp500"]["entries"]["WS02-NOA"]["headline_21"]
    recorded = json.loads((REPO / "research/workstreams/ws_02/results/WS02-NOA_sp500.json").read_text(encoding="utf-8"))["verdict_at_the_registered_tier"]
    assert (head["students_bar"], head["noise_bar"]) == (recorded["students_bar"], recorded["noise_bar"])
    assert f"{head['t_highest']:.2f}, {head['students_bar']:.2f}, {head['noise_bar']:.2f}" == "2.49, 1.98, 2.25" and head["t_highest"] > max(head["students_bar"], head["noise_bar"])
    assert "At +2.49 it is above both of its bars as they stand, the Student's of 1.98 and the noise bar of 2.25" in WORDS
    assert "returns alone**, and only with its noise bar" not in WORDS and "1.06 is the most that its noise bar could itself move" in WORDS


def test_all_nine_could_change_with_the_bars_as_they_stand():
    found = result("returns_d_bound")
    heads = {(index, name): found["indexes"][index]["entries"][name]["headline_21"] for index, names in found["a_verdict_could_still_change"].items() for name in names}
    assert len(heads) == 9 and all(could(head, float(head["t_lowest"]), float(head["t_highest"]), 0.0) for head in heads.values())
    assert "All nine could change with their bars as they stand" in WORDS
    cleared = [(index, name) for index, one in found["indexes"].items() for name, entry in one["entries"].items() if entry["headline_21"]["clears_both"]]
    assert cleared == [("sp500", "P1-KNOWN-NULL-3")] and "or at its highest for the one that cleared, P1-KNOWN-NULL-3" in WORDS


def test_six_of_the_nine_could_not_change_on_the_returns_alone():
    from research.workstreams.phase_2.market_caps_ic_bound import H2016_NAMES, NO_RETURN, TIES, largest_change, t_range

    found, alone = result("returns_d_bound"), []
    for index, names in found["a_verdict_could_still_change"].items():
        for name in names:
            entry, places = found["indexes"][index]["entries"][name], found["indexes"][index]["every_place_moved"]
            head = entry["headline_21"]
            if name == "WS00-H2016":
                ic = json.loads((REPO / "research/workstreams/phase-1/results/ws00_h2016.json").read_text(encoding="utf-8"))["indexes"][index]["primary_test"]
                first, last = entry["months_from_to"]
                counts = {place.split()[0]: H2016_NAMES[index] for place in places if place.endswith(" 21") and first <= place.split()[0] <= last}
                dates = ic["n_dates"]
            else:
                folder = {"WS06": "ws_06", "WS02": "ws_02"}.get(name[:4], "phase-1")
                report = json.loads((REPO / f"research/workstreams/{folder}/results/{name}_{index}.json").read_text(encoding="utf-8"))
                ic = report["by_horizon"]["21"]["ic"]
                counts, dates = {day: report["coverage"]["by_date"][day]["with_a_value"] - NO_RETURN for day in ic["by_date"]}, ic["n_dates_eff"]
            changes = [TIES * sum(largest_change(n, m) for _, m in places.get(f"{day} 21", [])) for day, n in counts.items()]
            changes += [0.0] * (head["months"] - len(changes))
            assert sum(changes) / len(changes) == pytest.approx(head["of_it_from_the_returns"], abs=1e-12), name
            if could(head, *t_range(head["mean_ic"], ic["sd"], len(changes), dates, changes), head["the_noise_bar_moves_by_at_most"]):
                alone.append((index, name))
    assert alone == [("sp500", "WS02-ACCR"), ("sp500", "WS02-NOA"), ("sp500", "P1-KNOWN-NULL-3")]
    assert "Six of the nine are there because how far a feature itself moved is not known" in WORDS and "The other three turn on the returns alone" in WORDS


def test_what_ruling_l6_settled_and_what_it_leaves_as_a_limit():
    found = result("returns_d_bound")
    entries, last = found["indexes"]["sp500"]["entries"], " ".join(PART.partition("\n## D.6")[2].split())
    unknown = [name for name in found["a_verdict_could_still_change"]["sp500"] if name.startswith("WS06")]
    assert unknown == ["WS06-INDMOM", "WS06-RESMOM", "WS06-REVIND", "WS06-SEASON"] and "for WS06-INDMOM, RESMOM, REVIND and SEASON the bound settles nothing" in last
    assert f"{entries['WS06-SEASON']['headline_21']['t_highest']:+.2f}" == "+0.98" and "SEASON's t reaches +0.98 at most" in last
    assert "the 21 entries of WS-06 and WS-02 are not run again" in last and "ruling L6" in last and "is open (D.6)" not in WORDS and "**Open:" not in WORDS


def test_the_baseline():
    found = result("returns_baseline_compare")
    first, second = found["rule_1"], found["rule_2"]
    assert found["passes"] and (first["equal"], first["leaves"]) == (2902, 2905) and second["moved_and_no_ruled_day"] == []
    both = [second["tables"][f"{index} with_the_returns_too"] for index in ("sp500", "sp400")]
    rows = tables("D.5")[0]
    for at, row in ((0, rows[1]), (1, rows[2])):
        assert row[1:] == [f"{one['figures']['composite']['mean_ic'][at]:+.4f}, {one['figures']['composite']['t'][at]:.2f}" for one in both]
    assert rows[0][1:] == rows[1][1:] and [one["months_moved_in_all"] for one in both] == [19, 57] and "19 of the S&P 500's 60 months and 57 of the S&P 400's 59" in WORDS
    largest = max(abs(one["figures"][factor]["mean_ic"][1] - one["figures"][factor]["mean_ic"][0]) for one in both for factor in ("valuation", "growth", "profitability", "momentum"))
    assert round(largest, 4) == 0.0002 and all(abs(one["figures"][factor]["t"][1]) < one["figures"][factor]["bar"] for one in both for factor in one["figures"])
    left = second["tables"]["sp400 with_a_past_members_rows_that_were_not_re_scored_left_out_too"]["figures"]["composite"]
    assert f"{left['mean_ic'][1]:+.4f} (t {left['t'][1]:.2f})" in WORDS


def test_no_key_day_differed_after_main_came_in():
    found = result("returns_d_same")
    assert found["passes"] and found["key_days"] == [3256220, 3256220] and "of 3,256,220, none differs" in WORDS
