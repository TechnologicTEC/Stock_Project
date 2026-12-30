"""The program's false-discovery step (research/workstreams/phase_3/false_discovery.py): its rule on made-up p's, and the table that says what stands for each of WS-00's 41 tests. The step itself is not
made here: a test of the result file is in test_report_03.py."""
from __future__ import annotations

import copy
import json

import numpy as np
import pytest

from research.workstreams.phase_3 import false_discovery as step

# The example of Benjamini and Hochberg (1995), Section 3.2: 15 tests, at 5% the four smallest are rejected.
THEIRS = [0.0001, 0.0004, 0.0019, 0.0095, 0.0201, 0.0278, 0.0298, 0.0344, 0.0459, 0.3240, 0.4262, 0.5719, 0.6528, 0.7590, 1.0000]


def _made_up(name="WS99-X", t=2.0, months=101, share=0.06, **changes) -> dict:
    from research.lab import stats

    students = stats.students_p(t, months - 1)
    out = {"registered": {"id": name, "harness_check": False}, "universe": "sp500", "stamp": None,
           "by_horizon": {"21": {"ic": {"t": t, "n_dates": months, "n_dates_eff": float(months), "mean": 0.02}}},
           "fdr_input": {"outside_the_family": False, "p": max(students, share), "t": t, "students_p": students, "share_of_noise_at_or_beyond_the_t": share}}
    return {**out, **changes}


# --- the rule ----------------------------------------------------------------------------------------------

def test_the_papers_own_example_comes_back():
    found = step.benjamini_hochberg({str(n): p for n, p in enumerate(THEIRS)}, level=0.05)
    assert [name for name, one in found.items() if one["passes"]] == ["0", "1", "2", "3"]
    assert found["3"] == {"p": 0.0095, "rank": 4, "line": pytest.approx(0.05 * 4 / 15), "passes": True}


def test_one_over_its_own_line_passes_where_a_larger_p_is_under_its_line():
    found = step.benjamini_hochberg({"a": 0.06, "b": 0.09, "c": 0.09}, level=0.10)
    assert found["a"]["line"] < found["a"]["p"] and all(one["passes"] for one in found.values())


def test_equal_ps_share_the_highest_rank_and_the_answer():
    found = step.benjamini_hochberg({"a": 0.5, "b": 1.0, "c": 1.0, "d": 1.0}, level=0.10)
    assert [one["rank"] for one in found.values()] == [1, 4, 4, 4] and not any(one["passes"] for one in found.values())


def test_it_agrees_with_scipys_own():
    from scipy.stats import false_discovery_control

    draws = np.random.default_rng(3)
    for _ in range(200):
        ps = np.round(draws.uniform(size=65) ** draws.integers(1, 6), 3)
        found = step.benjamini_hochberg({str(n): float(p) for n, p in enumerate(ps)}, level=0.10)
        assert [one["passes"] for one in found.values()] == list(false_discovery_control(ps) <= 0.10 + 1e-12)


@pytest.mark.parametrize("p", [None, float("nan"), -0.1, 1.1])
def test_a_p_that_is_not_one_is_refused(p):
    with pytest.raises(ValueError, match="not a p"):
        step.benjamini_hochberg({"a": 0.5, "b": p}, level=0.10)


def test_a_smaller_p_for_one_test_never_takes_a_pass_from_another():
    draws = np.random.default_rng(4)
    for _ in range(200):
        before = {str(n): float(p) for n, p in enumerate(draws.uniform(size=30) ** 4)}
        after = {**before, **{str(n): 0.0 for n in range(10)}}
        first, second = step.benjamini_hochberg(before), step.benjamini_hochberg(after)
        assert all(second[name]["passes"] for name in first if first[name]["passes"])


# --- what stands for WS-00's 41 ----------------------------------------------------------------------------

def test_the_table_has_the_registrys_own_count_for_each_entry_of_ws00():
    from research.lab import registry

    data, _ = registry._read(step.REGISTRY / "ws-00.yaml")
    later, _ = registry.later_counts(data)
    want = {}
    for block, _, entry in registry.entries(data):
        tried = entry.get("n_variants_tried")
        count = 0 if registry._tool_block(block, "ws-00.yaml") else tried if registry._is_count(tried) else later.get(entry["id"], (0,))[0]
        if count:
            want[entry["id"]] = count
    rows = step.ws00_rows()
    assert {name: sum(row["entry"] == name for row in rows) for name in want} == want and len(rows) == sum(want.values()) == 41
    assert len({row["test"] for row in rows}) == 41 and all(row["why"] and row["what_was_measured"] for row in rows)


def test_the_two_with_a_headline_name_a_file_and_a_path_and_no_other_does():
    rows = step.ws00_rows()
    assert [row["test"] for row in rows if row["has_a_headline"] == "yes"] == ["WS00-F1", "WS00-H2016 (the finished run)"]
    assert all(bool(row["file"]) == bool(row["path"]) == (row["has_a_headline"] == "yes") for row in rows)
    assert {row["has_a_headline"] for row in rows} == {"yes", "no"}


def test_a_test_with_no_headline_has_a_p_of_1_and_is_not_left_out():
    found = step.ws00_p({"test": "x", "has_a_headline": "no", "file": "", "path": "", "noise_path": "", "why": "a return"})
    assert found == {"p": 1.0, "why": "a return"}


def test_a_headline_with_no_noise_share_recorded_has_its_students_p_and_one_with_a_share_the_larger(tmp_path):
    from research.lab import stats

    (tmp_path / "r.json").write_text(json.dumps({"a": {"t_stat": 1.5, "n_dates_eff": 60.0, "mean": 0.01}, "b": {"t": -0.4, "n_dates_eff": 60, "mean": -0.01, "share": 0.9}}), encoding="utf-8")
    row = {"test": "x", "has_a_headline": "yes", "file": "r.json", "path": "a", "noise_path": "", "why": "w"}
    one = step.ws00_p(row, root=tmp_path)
    assert one["p"] == one["students_p"] == stats.students_p(1.5, 59) and one["noise_share"] is None and one["t"] == 1.5
    two = step.ws00_p({**row, "path": "b", "noise_path": "b/share"}, root=tmp_path)
    assert two["p"] == two["noise_share"] == 0.9 and two["students_p"] == stats.students_p(-0.4, 59) < 0.9


# --- what is read of an entry --------------------------------------------------------------------------------

def test_the_24_entries_come_from_the_registry_each_with_its_two_reports():
    found = step.entries()
    assert len(found) == 24 and {name[:4] for name in found} == {"WS02", "WS06", "WS18"}
    assert all(one["sp500"].endswith(f"{name}_sp500.json") and one["sp400"].endswith(f"{name}_sp400.json") and one["predicted_sign"] == 1 for name, one in found.items())


def test_an_entrys_p_is_the_reports_and_is_worked_out_again():
    assert step.entry_p("WS99-X", _made_up(share=0.06))["p"] == 0.06
    assert step.entry_p("WS99-X", _made_up(share=0.001))["p"] == pytest.approx(0.0482, abs=1e-4)


@pytest.mark.parametrize("change, says", [
    ({"universe": "sp400"}, "S&P 500"), ({"registered": {"id": "WS99-Y", "harness_check": False}}, "WS99-Y"),
    ({"registered": {"id": "WS99-X", "harness_check": True}}, "harness check"), ({"stamp": "suspect"}, "suspect"),
    ({"fdr_input": {"outside_the_family": False, "p": 0.01, "t": 2.0, "students_p": 0.0482, "share_of_noise_at_or_beyond_the_t": 0.06}}, "larger"),
    ({"by_horizon": {"21": {"ic": {"t": 1.0, "n_dates": 101, "n_dates_eff": 101.0, "mean": 0.02}}}}, "headline")])
def test_a_report_that_is_not_the_entrys_own_or_does_not_agree_with_itself_is_refused(change, says):
    with pytest.raises(ValueError, match=says):
        step.entry_p("WS99-X", _made_up(**copy.deepcopy(change)))


# --- the two readings -----------------------------------------------------------------------------------------

def test_the_second_reading_puts_ws00s_at_0_and_nothing_else():
    ws00, others = {"a": 1.0, "b": 0.4}, {"WS99-X": 0.03, "WS99-Y": 0.9}
    found = step.two_readings(ws00, others)
    assert {name: one["p"] for name, one in found["as_recorded"].items()} == {**ws00, **others}
    assert {name: one["p"] for name, one in found["ws00_at_0"].items()} == {"a": 0.0, "b": 0.0, **others}


def test_an_entry_the_two_readings_part_on_is_named_and_one_of_ws00s_is_not():
    assert step.parted_on(step.two_readings({"a": 1.0, "b": 0.4}, {"WS99-X": 0.03, "WS99-Y": 0.9}), ["WS99-X", "WS99-Y"]) == ["WS99-X"]
    assert step.parted_on(step.two_readings({"a": 1.0, "b": 0.4}, {"WS99-X": 0.2, "WS99-Y": 0.9}), ["WS99-X", "WS99-Y"]) == []


def test_the_t_a_lone_entry_needs_is_ruling_l6s():
    from research.lab import stats

    assert step.lone_entry(66, 101)["t"] == pytest.approx(3.262, abs=5e-4) and stats.students_p(step.lone_entry(65, 101)["t"], 100) == pytest.approx(0.10 / 65)
