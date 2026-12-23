"""The comparison that shows only the owner's name moved in the results files (the owner, 23 Dec 2026). Made-up texts, and a
made-up name."""
from __future__ import annotations

import json

import pytest

from research.workstreams.phase_2 import results_words_compare as script

OLD = {"why": "ruled (Rosa, 4 Dec 2026)", "ROSA'S RULING": True, "by_rosas_ruling": 1, "ic": 0.0275, "rows": [1, 2.0, None]}
NEW = {"why": "ruled (the owner, 4 Dec 2026)", "THE OWNER'S RULING": True, "by_the_owners_ruling": 1, "ic": 0.0275, "rows": [1, 2.0, None]}


def _json(old, new):
    return script.compare("a/results/x.json", json.dumps(old), json.dumps(new))


def test_the_name_alone_is_named_as_that_and_every_figure_is_held():
    got = _json(OLD, NEW)

    assert got.differs == [] and got.by_the_name == 3 and got.words == {"rosa"}
    assert got.equal == 9                                            # four keys' values, two keys, three rows


@pytest.mark.parametrize("change", [{"ic": 0.0276}, {"rows": [1, 2, None]}, {"rows": [1, 2.0]}, {"THE OWNER'S RULING": 1},
                                    {"why": "ruled (the owner, 5 Dec 2026)"}, {"why": "ruled (the owner, 4 Dec 2026) more"}])
def test_anything_else_that_moved_is_found(change):
    assert len(_json(OLD, {**NEW, **change}).differs) == 1


def test_a_key_that_is_gone_or_out_of_order_is_found():
    assert _json(OLD, {key: value for key, value in NEW.items() if key != "ic"}).differs
    assert _json({"a": 1, "b": 2}, {"b": 2, "a": 1}).differs


def test_two_different_words_swapped_are_two_words():
    assert _json({"a": "Rosa", "b": "Theo"}, {"a": "the owner", "b": "the owner"}).words == {"rosa", "theo"}


def test_a_text_that_said_the_owner_already_is_not_a_second_name():
    assert script.words_swapped("Rosa, the owner", "the owner, the owner") == {"rosa"}


def test_code_is_held_as_code_and_its_comments_as_lines():
    old = 'def f(x):\n    """Rosa\'s rule."""\n    return x + 1  # Rosa, 4 Dec\n'
    new = 'def f(x):\n    """The owner\'s rule."""\n    return x + 1  # the owner, 4 Dec\n'

    assert script.compare("engine/a.py", old, new).differs == []
    assert script.compare("engine/a.py", old, new.replace("x + 1", "x + 2")).differs
    assert script.compare("engine/a.py", old, new.replace("x + 1", "x - 1")).differs
    assert script.compare("engine/a.py", old, new.replace("4 Dec", "5 Dec")).differs


def test_the_places_it_holds():
    for path in ("research/workstreams/phase-1/results/a.json", "research/workstreams/phase-1/audit2/results/b.md", "engine/bot/risk.py",
                 "research/lab0/prod_read.py", "research/data/raw/alpaca/x/MANIFEST.json"):
        assert script.HELD.fullmatch(path), path
    assert not script.HELD.fullmatch("research/lab/results.py")
