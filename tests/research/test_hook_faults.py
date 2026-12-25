"""
The faults planted to show that the faster test files still catch them (research/workstreams/phase_2/hook_faults.py): how a fault is
judged, which tests count as changed, and that a fault is really planted, once and in memory alone.
"""
from __future__ import annotations

import pytest

from research.workstreams.phase_2 import hook_faults

SMALL = "VALUE = 1\n\n\ndef both():\n    return VALUE\n"
ITS_TESTS = "import small\n\n\ndef test_one():\n    assert small.both() == 1\n\n\ndef test_none():\n    assert small.VALUE is not None\n"


def _tree(tmp_path):
    (tmp_path / "small.py").write_text(SMALL, encoding="utf-8")
    (tmp_path / "test_small.py").write_text(ITS_TESTS, encoding="utf-8")
    (tmp_path / "conftest.py").write_text("", encoding="utf-8")
    return tmp_path


def test_a_planted_fault_is_met_by_the_tests_and_no_file_is_changed(tmp_path):
    top = _tree(tmp_path)

    assert hook_faults._run(top, [], ["test_small.py"], before=False) == {"test_small::test_one": False, "test_small::test_none": False}
    assert hook_faults._run(top, [("small.py", "VALUE = 1", "VALUE = 2")], ["test_small.py"], before=False) == {
        "test_small::test_one": True, "test_small::test_none": False}
    assert (top / "small.py").read_text(encoding="utf-8") == SMALL


@pytest.mark.parametrize("change, says", [(("small.py", "VALUE", "X"), "never planted"), (("small.py", "nowhere", "X"), "never planted"),
                                          (("other.py", "a", "b"), "never loaded")])
def test_a_fault_that_cannot_be_planted_stops_the_run_and_is_not_read_as_uncaught(tmp_path, change, says):
    top = _tree(tmp_path)
    (top / "other.py").write_text("a = 1\n", encoding="utf-8")

    with pytest.raises(RuntimeError, match=says):
        hook_faults._run(top, [change], ["test_small.py"], before=False)


def test_a_fault_that_stops_a_module_from_loading_is_not_read_as_caught(tmp_path):
    with pytest.raises(RuntimeError, match="during collection"):
        hook_faults._run(_tree(tmp_path), [("small.py", "VALUE = 1", "VALUE = nobody")], ["test_small.py"], before=False)


@pytest.mark.parametrize("before, after, passes", [
    ({"a": True, "b": False}, {"a": True, "b": False}, True),
    ({"a": True, "b": False}, {"a": True, "b": True, "new": True}, True),               # more catch it now
    ({"a": True, "b": True}, {"a": True, "b": False}, False),                          # one that caught it no longer does
    ({"a": False}, {"a": False}, False), ({"a": False}, {"a": True}, False),           # nobody caught it before
    ({"a": True, "b": False}, {"a": True}, False),                                     # a test is gone
    (None, {"a": True}, True), (None, {"a": False}, False)])
def test_the_rule(before, after, passes):
    assert hook_faults.judged(before, after)["passes"] is passes


def test_a_changed_test_is_one_whose_body_or_marks_differ_and_a_new_one_is_not(tmp_path, monkeypatch):
    texts = {"before": "@mark(1)\ndef test_marks():\n    pass\n\n\ndef test_body():\n    x = 1\n\n\ndef test_same():\n    pass\n\n\ndef helper():\n    return 1\n",
             "after": "@mark(2)\ndef test_marks():\n    pass\n\n\ndef test_body():\n    x = 2\n\n\ndef test_same():\n    pass\n\n\ndef helper():\n    return 2\n\n\n"
                      "def test_new():\n    pass\n"}
    for name, text in texts.items():
        (tmp_path / name / hook_faults.T).mkdir(parents=True)
        (tmp_path / name / hook_faults.RUNS).write_text(text, encoding="utf-8")
    monkeypatch.setattr(hook_faults, "REPO", tmp_path / "after")

    assert hook_faults.changed_tests(tmp_path / "before") == ["test_marks", "test_body"]


def test_every_fault_is_a_change_and_names_its_tests():
    for what, changes, tests in (*hook_faults.FAULTS, *hook_faults.ADDED):
        assert changes and tests and all(hook_faults._in(old, form) != hook_faults._in(new, form) for _, old, new in changes for form in (True, False)), what
    assert len({what for what, _, _ in (*hook_faults.FAULTS, *hook_faults.ADDED)}) == len(hook_faults.FAULTS) + len(hook_faults.ADDED)
