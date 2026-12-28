"""The rule the pin's move of 28 Dec 2026 rests on (phase_2/baseline_stock_lists_compare.py): every value of the 2021-26 baseline equal but for four named fields,
each holding what the rule wrote down before the run. Made-up figures only."""
from __future__ import annotations

import copy
import importlib.util
import json
import sys
from pathlib import Path

import pytest

FOLDER = Path(__file__).resolve().parents[2] / "research" / "workstreams" / "phase_2"
LOG = {"commit": "new", "exit_code": 0}


@pytest.fixture(scope="module")
def rule():
    from research.lab0 import guard

    # Part 3's comparison starts on the lab's scratch database when it is imported. The suite's own database stays as it is.
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(guard, "use_scratch", lambda *args, **kwargs: None)
        patch.setattr(sys, "path", [*sys.path])
        spec = importlib.util.spec_from_file_location("baseline_stock_lists_compare", FOLDER / "baseline_stock_lists_compare.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    return module


def _pair(rule) -> tuple[dict, dict]:
    old = {"run": {"repo_commit": "old", **{path.split("/")[1]: values[0] for path, values in rule.MUST_DIFFER.items()}, "pinned_engine_tree": "p",
                   "engine_uncommitted_changes": False, "lab_uncommitted_changes": False, "sector_classification": "unchanged"},
           "tables": {"sp500": {"mean_ic": 0.0275, "months": 60}}}
    new = copy.deepcopy(old)
    new["run"].update({"repo_commit": "new", **{path.split("/")[1]: values[1] for path, values in rule.MUST_DIFFER.items()}})
    return old, new


def test_the_four_named_fields_as_the_rule_has_them_pass(rule):
    got = rule.judge(*_pair(rule), LOG)

    assert got["the_rule_passes"] is True and got["differ_against_the_rule"] == {}
    assert set(got["differ_as_the_rule_says"]) == set(rule.MUST_DIFFER) and got["commit"] == [["old", "new"]]
    assert got["leaves"] == got["equal"] + 4


@pytest.mark.parametrize("where, field, value, named", [
    ("tables", "mean_ic", 0.0276, "tables/sp500/mean_ic"), ("tables", "months", 60.0, "tables/sp500/months"), ("tables", "more", 1, "tables/sp500/more"),
    ("run", "pinned_engine_tree", "q", "run/pinned_engine_tree"), ("run", "lab_uncommitted_changes", True, "run/lab_uncommitted_changes"),
    ("run", "sector_classification", "changed", "run/sector_classification"), ("run", "engine_tree", "a third engine", "run/engine_tree"),
    ("run", "on_pinned_engine", True, "run/on_pinned_engine"), ("run", "repo_commit", "old", "run/repo_commit"), ("run", "repo_commit", "another", "run/repo_commit")])
def test_anything_else_fails_and_is_named(rule, where, field, value, named):
    old, new = _pair(rule)
    (new["run"] if where == "run" else new["tables"]["sp500"])[field] = value

    got = rule.judge(old, new, LOG)
    assert got["the_rule_passes"] is False and list(got["differ_against_the_rule"]) == [named]


def test_a_run_that_stopped_fails(rule):
    assert rule.judge(*_pair(rule), {**LOG, "exit_code": 1})["the_rule_passes"] is False


def test_the_rule_names_the_engine_the_search_looked_at(rule):
    searched = json.loads((FOLDER / "results" / "engine_change_reach_28_dec.json").read_text(encoding="utf-8"))
    assert rule.MUST_DIFFER["run/engine_tree"] == [searched["old_engine_tree"], searched["new_engine_tree"]]
