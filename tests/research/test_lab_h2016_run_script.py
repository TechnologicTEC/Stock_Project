"""The run script of WS00-H2016, read as text: what its two stages share.

WHY. On 10 Dec 2026 stage 2 of the one-time test stopped with an error. Its
data check asked the script's World for `ticker_of`, which was only set inside
`World.source()`. Stage 1 calls `source()`; stage 2, in a process of its own,
never does. The smoke had run both stages on ONE World in one process, so its
stage 2 found what its stage 1 had left behind, and it passed.

The real stages share the files stage 1 writes and nothing else. These tests
hold the script to that by reading its text. They import nothing of it (the
script starts on the scratch database as it is imported) and read no data.
What they cannot show, the smoke does: it is two commands now, the second a
new process that is given only the folder the first wrote to.
"""
from __future__ import annotations

import ast
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "research" / "workstreams" / "phase-1" / "ws00_h2016_run.py"
TREE = ast.parse(SCRIPT.read_text(encoding="utf-8"))

# What a stage may ask a World for: only what a World has from the moment it is made, from the data and the tables alone.
# `not_loaded` is the names a World itself could not load, kept as it loads them: stage 2's is its own, filled by its own loading.
A_NEW_WORLD_HAS = {"files", "days", "months", "members", "no_return", "load_total", "load_price_only", "ticker_of", "not_loaded"}
# What only stage 1 fills (the lab's source for scoring, and where each scored name's sector came from): stage 2 has these
# from the scores file and the gates file, never from a World.
ONLY_STAGE_1_FILLS = {"source", "_source", "profile_source"}
# Every function stage 2 runs that is handed a World.
STAGE_2 = ("the_months", "returns_of", "the_failures", "data_check", "stage_run", "do_run", "smoke_ends")


def _functions(tree=TREE) -> dict:
    return {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}


def _world() -> ast.ClassDef:
    return next(node for node in TREE.body if isinstance(node, ast.ClassDef) and node.name == "World")


def _set_on_self(function: ast.FunctionDef) -> set[str]:
    """The attributes a method sets on self (self.x = ..., self.x: T = ..., self.x += ...). Filling a dict that is already
    there (self.x[key] = ...) is not setting the attribute."""
    found = set()
    for node in ast.walk(function):
        targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, (ast.AnnAssign, ast.AugAssign)) else []
        for target in targets:
            for one in ast.walk(target) if isinstance(target, (ast.Tuple, ast.List)) else [target]:
                if isinstance(one, ast.Attribute) and isinstance(one.value, ast.Name) and one.value.id == "self":
                    found.add(one.attr)
    return found


def _asked_of(function: ast.FunctionDef, name: str) -> set[str]:
    """Every attribute a function (and the functions inside it) asks of the variable `name`."""
    return {node.attr for node in ast.walk(function) if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == name}


def _calls(function: ast.FunctionDef) -> set[str]:
    return {node.func.id for node in ast.walk(function) if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)}


def test_a_world_sets_no_attribute_for_the_first_time_outside_its_making():
    methods = {node.name: node for node in _world().body if isinstance(node, ast.FunctionDef)}
    made = _set_on_self(methods["__init__"])

    later = {name: sorted(_set_on_self(method) - made) for name, method in methods.items() if name != "__init__"}

    assert {name: found for name, found in later.items() if found} == {}, (
        "a World attribute is first set by a method, so a stage that never calls that method does not have it")


def test_stage_2_asks_a_world_only_for_what_a_newly_made_world_has():
    functions = _functions()
    methods = {node.name: node for node in _world().body if isinstance(node, ast.FunctionDef)}
    made = _set_on_self(methods["__init__"])

    assert not [name for name in STAGE_2 if name not in functions], "a function of stage 2 named here is not in the script"
    asked = {name: _asked_of(functions[name], "world") for name in STAGE_2}

    assert {name: sorted(found - A_NEW_WORLD_HAS) for name, found in asked.items() if found - A_NEW_WORLD_HAS} == {}
    # everything on the list is set as a World is made, or is one of its two loaders (a method that keeps only what it loaded)
    assert A_NEW_WORLD_HAS - made - {"load_total", "load_price_only"} == set()
    assert not A_NEW_WORLD_HAS & ONLY_STAGE_1_FILLS
    # and the two loaders ask their World for nothing a stage fills
    for loader in ("load_total", "load_price_only", "_load"):
        assert not _asked_of(methods[loader], "self") & ONLY_STAGE_1_FILLS


def test_the_two_stages_are_never_run_in_one_command():
    """Stage 1's work is called from one function and stage 2's from another, the script's main chooses ONE of the two, and
    no function calls both: there is no path on which stage 2 could find what stage 1 left in memory."""
    functions = _functions()
    calling = {name: _calls(function) for name, function in functions.items()}

    assert sorted(name for name, found in calling.items() if "stage_gates" in found) == ["do_gates"]
    assert sorted(name for name, found in calling.items() if "stage_run" in found) == ["do_run"]
    assert sorted(name for name, found in calling.items() if "do_gates" in found) == ["main"]
    assert sorted(name for name, found in calling.items() if "do_run" in found) == ["main"]
    # main hands back whichever it called: each call is the whole of a `return`
    returned = [node.value.func.id for node in ast.walk(functions["main"])
                if isinstance(node, ast.Return) and isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Name)]
    assert sorted(name for name in returned if name in ("do_gates", "do_run")) == ["do_gates", "do_run"]
    # stage 2 never sets up scoring
    for name in STAGE_2:
        assert "source" not in _asked_of(functions[name], "world")


def test_the_scripts_tag_is_the_second_one_and_the_first_stays_the_record_of_the_first_attempt():
    tags = [node.value.value for node in TREE.body if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "TAG" for t in node.targets)]

    assert tags == ["research/ws00-h2016-run-2"]
