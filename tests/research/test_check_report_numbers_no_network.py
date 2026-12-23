"""
The number check runs with the network closed (the owner, 14 Dec 2026, his word on session C1's reading 4:
"check_report_numbers.py: yes, bring it in line (with pull.no_network(): around its main), tests first; it comes off
the list."). Every session runs it at its start; it reads JSON, CSV and text only, so it has no business on the network.
"""
from __future__ import annotations

import importlib.util
import socket
from pathlib import Path

import pytest

from research.lab import pull

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "research" / "workstreams" / "phase-1" / "check_report_numbers.py"


def _load():
    spec = importlib.util.spec_from_file_location("check_report_numbers_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_a_check_that_reaches_for_the_network_is_refused(monkeypatch):
    module = _load()

    def reaches():
        socket.create_connection(("example.test", 80))

    monkeypatch.setattr(module, "SECTIONS", [reaches])

    with pytest.raises(pull.DryRunCallError):
        module.main()


def test_the_network_is_open_again_after_the_check():
    module = _load()
    original = socket.create_connection
    module.SECTIONS = []

    assert module.main() == 0
    assert socket.create_connection is original
