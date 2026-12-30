"""The checking session's planted faults (research/reviews/ws_18/planted_faults.py): each is put in place and put back,
and a run's words are read. The faults themselves are run by the script, a process each, and not here."""
import importlib

import pytest

from research.reviews.ws_18 import planted_faults as faults


@pytest.mark.parametrize("name", list(faults.FAULTS))
def test_a_fault_changes_what_it_names_and_is_put_back(name):
    before = {(module, attribute): getattr(importlib.import_module(module), attribute) for module, attribute, _ in faults.FAULTS[name]()}
    with faults.planted(name) as changed:
        assert changed == list(before) and changed
        for module, attribute in changed:
            assert getattr(importlib.import_module(module), attribute) is not before[(module, attribute)]
    for (module, attribute), original in before.items():
        assert getattr(importlib.import_module(module), attribute) is original


def test_a_fault_is_put_back_after_an_error_too():
    from research.lab.features import filed

    original = filed.market_caps
    with pytest.raises(RuntimeError):
        with faults.planted("the first market cap in the table, not the day's"):
            raise RuntimeError("stopped")
    assert filed.market_caps is original


def test_what_a_run_said_is_read():
    output = "....F..\nFAILED tests/research/ws_18/test_the_two.py::test_a_filed_zero_is_zero[RDM] - assert 1\nFAILED tests/research/ws_18/test_the_two.py::test_a_filed_zero_is_zero[OCFP]\n2 failed, 46 passed in 3.1s\n"
    assert faults.said(output) == {"failed": 2, "passed": 46, "tests_that_failed": ["test_a_filed_zero_is_zero"], "read": True}
    assert faults.said("48 passed in 2.9s\n") == {"failed": 0, "passed": 48, "tests_that_failed": [], "read": True}
    assert faults.said("Traceback: no tests ran\n")["read"] is False
