"""Gate 1's comparison of the 2021-26 baseline (research/workstreams/phase-1/audit2/gate1_baseline_compare.py): the owner, 22 Dec
2026: "Only the commit stamp, and fields the code has added since, may differ. Name each one." Made-up files only."""
from __future__ import annotations

import copy
import importlib.util
import sys
from pathlib import Path

import pytest

FOLDER = Path(__file__).resolve().parents[2] / "research" / "workstreams" / "phase-1" / "audit2"
SAVED = {"run": {"repo_commit": "a", "engine_tree": "t", "on_pinned_engine": True}, "tables": {"sp500": {"mean_ic": 0.0275, "months": 60}}}


@pytest.fixture(scope="module")
def judge():
    from research.lab0 import guard

    # Part 3's comparison starts on the lab's scratch database when it is imported. The suite's own database stays as it is.
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(guard, "use_scratch", lambda *args, **kwargs: None)
        patch.setattr(sys, "path", [str(FOLDER), *sys.path])
        spec = importlib.util.spec_from_file_location("gate1_baseline_compare", FOLDER / "gate1_baseline_compare.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    return module.judge


def _new(**changes) -> dict:
    new = copy.deepcopy(SAVED)
    new["run"]["repo_commit"] = "b"
    for path, value in changes.items():
        *into, last = path.split("__")
        place = new
        for part in into:
            place = place[part]
        if value is None:
            del place[last]
        else:
            place[last] = value
    return new


def test_the_commit_and_an_added_field_may_differ_and_each_is_named(judge):
    got = judge(SAVED, _new(run__membership="m"))

    assert got["the_rule_passes"] is True and got["differ"] == []
    assert [item["path"] for item in got["the_commit_stamp"]] == ["run/repo_commit"]
    assert [item["path"] for item in got["added_since"]] == ["run/membership"]


@pytest.mark.parametrize("change", [{"tables__sp500__mean_ic": 0.0276}, {"tables__sp500__months": 60.0}, {"tables__sp500__months": None}])
def test_a_figure_that_moved_changed_type_or_is_gone_fails(judge, change):
    got = judge(SAVED, _new(**change))

    assert got["the_rule_passes"] is False
    assert got["differ_not_known_before_the_run"] == [next(iter(change)).replace("__", "/")]


def test_the_engines_fields_are_known_before_the_run_and_are_not_excused(judge):
    got = judge(SAVED, _new(run__engine_tree="u", run__on_pinned_engine=False))

    assert got["the_rule_passes"] is False and got["differ_not_known_before_the_run"] == []
    assert sorted(got["differ_known_before_the_run"]) == ["run/engine_tree", "run/on_pinned_engine"]
