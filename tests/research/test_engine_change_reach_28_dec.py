"""The part of the engine search of 28 Dec 2026 that is new (phase_2/engine_change_reach_28_dec.py): the names a list gained and lost, and which modules import
changed code. Made-up code and lists only. The two searches it calls have tests of their own (test_engine_change_reach.py)."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

FOLDER = Path(__file__).resolve().parents[2] / "research" / "workstreams" / "phase_2"


@pytest.fixture(scope="module")
def reach():
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(sys, "path", [*sys.path])
        spec = importlib.util.spec_from_file_location("engine_change_reach_28_dec", FOLDER / "engine_change_reach_28_dec.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    return module


def test_a_lists_names_gained_and_lost_are_named_and_its_comments_are_not_names(reach):
    got = reach.names_moved("# as of November\nAAA\nBBB\n", "# as of December\n\nAAA\nCCC\nDDD\n")

    assert got == {"names_before": 2, "names_after": 3, "gained": ["CCC", "DDD"], "lost": ["BBB"]}


def test_a_module_that_imports_changed_code_through_others_is_named_with_the_chain(reach):
    graph = {"research.lab.a": {"research.lab0.b"}, "research.lab0.b": {"engine.bot.executor"}, "research.lab.c": {"engine.screener"},
             "engine.screener": {"engine.cache"}, "engine.bot.executor": set(), "engine.cache": set(), "scripts.run_bot": {"engine.bot.executor"}}

    assert reach.importers(graph, {"engine.bot.executor"}) == {"research.lab.a": ["research.lab.a", "research.lab0.b", "engine.bot.executor"],
                                                               "research.lab0.b": ["research.lab0.b", "engine.bot.executor"]}


def test_imports_that_go_round_in_a_ring_end(reach):
    assert reach.importers({"research.a": {"research.b"}, "research.b": {"research.a"}}, {"engine.x"}) == {}


def test_only_code_files_are_modules(reach):
    assert reach.engine_modules(["bot/executor.py", "data/sp400.txt"]) == {"engine.bot.executor"}
