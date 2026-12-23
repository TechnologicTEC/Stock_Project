"""The search that says whether the lab reaches changed engine code (research/workstreams/phase-1/audit2/engine_change_reach_links.py;
the owner, 22 Dec 2026). "Not reached" proves nothing unless a planted link is found: these plant one of each kind. Made-up code only."""
from __future__ import annotations

import ast
import importlib.util
import sys
from pathlib import Path

import pytest

FOLDER = Path(__file__).resolve().parents[2] / "research" / "workstreams" / "phase-1" / "audit2"
FILES = {"__init__.py": "", "data/__init__.py": "", "data/client.py": "def close():\n    return 1\n",
         "spin.py": "def plan(x=None):\n    if x is None:\n        from engine.data.client import close as x\n    return x()\n\ndef other():\n    return 2\n",
         "door.py": "from engine import spin\n\ndef outer():\n    return inner()\n\ndef inner():\n    return spin.plan()\n"}


@pytest.fixture(scope="module")
def search():
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(sys, "path", [str(FOLDER), *sys.path])
        spec = importlib.util.spec_from_file_location("engine_change_reach_links", FOLDER / "engine_change_reach_links.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    return module


def _links(search, source: str, own: str | None = None) -> set:
    code = {(path, name): node for path, text in FILES.items() for name, node in search.loose.pieces(text).items()}
    tree = ast.parse(source)
    return search.links(tree, own, *search.bindings(tree, own, FILES), FILES, code)


@pytest.mark.parametrize("source", ["from engine.spin import plan\nplan()", "from engine import spin as s\ns.plan()", "import engine.spin\nengine.spin.plan()",
                                    "def f():\n    from engine.spin import plan as p\n    return p()"])
def test_each_way_of_calling_an_engine_function_is_a_link(search, source):
    assert ("spin.py", "plan") in _links(search, source)


def test_a_link_inside_the_engine_is_followed_under_another_name_and_in_its_own_module(search):
    assert ("data/client.py", "close") in _links(search, FILES["spin.py"], "spin.py")
    assert {("door.py", "inner"), ("spin.py", "plan")} <= _links(search, FILES["door.py"], "door.py")


def test_a_word_in_common_is_not_a_link(search):
    assert _links(search, 'mode = {"mode": "plan"}\nplan = 3\nprint(plan)') == set()


def test_only_code_that_differs_is_named_as_changed(search):
    new = {**FILES, "spin.py": FILES["spin.py"].replace("return 2", "return 3").replace("def plan(x=None):\n", 'def plan(x=None):\n    """New words."""\n')}

    assert search.loose.changed(FILES, new) == [{"file": "spin.py", "function": "other", "how": "changed"}]
