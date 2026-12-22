"""
Where the lab's data is (plan task 2.1).

Code lives in a working copy; the research data lives in one folder on one PC.
One setting says where. A folder that is not there is an error, never an empty
answer: an empty answer would look like "no data" and be reported as coverage.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from research.lab import paths

REPO = Path(__file__).resolve().parents[2]


def test_with_no_setting_it_is_the_repos_own_data_folder(monkeypatch):
    monkeypatch.delenv(paths.ENV, raising=False)

    assert paths.data_root() == REPO / "research" / "data"


def test_the_setting_moves_every_folder(monkeypatch, tmp_path):
    monkeypatch.setenv(paths.ENV, str(tmp_path))

    assert paths.data_root() == tmp_path
    assert paths.raw("edgar", "facts") == tmp_path / "raw" / "edgar" / "facts"
    assert paths.panels("phase1") == tmp_path / "panels" / "phase1"
    assert paths.scratch_db() == tmp_path / "scratch" / "lab.db"


def test_a_setting_that_points_nowhere_is_an_error(monkeypatch, tmp_path):
    monkeypatch.setenv(paths.ENV, str(tmp_path / "not-here"))

    with pytest.raises(paths.DataMissingError, match="not-here"):
        paths.data_root()


def test_a_blank_setting_is_treated_as_no_setting(monkeypatch):
    monkeypatch.setenv(paths.ENV, "   ")

    assert paths.data_root() == REPO / "research" / "data"


def test_reading_a_folder_that_is_not_there_is_an_error_not_an_empty_answer(monkeypatch, tmp_path):
    monkeypatch.setenv(paths.ENV, str(tmp_path))
    (tmp_path / "raw" / "edgar").mkdir(parents=True)

    assert paths.must_exist(paths.raw("edgar")) == tmp_path / "raw" / "edgar"
    with pytest.raises(paths.DataMissingError, match="alpaca"):
        paths.must_exist(paths.raw("alpaca"))
