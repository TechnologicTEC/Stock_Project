"""
The engine version the lab is built on (the owner, 4 Dec 2026).

The lab scores names with the engine's own functions. Two things follow:

1. Every lab run records which engine it ran on (`stamp`), and a run that must
   be on the pinned engine says so and is refused otherwise (`require_pin`).
2. The engine's sector classification must not change while the lab depends on
   it. It has a known quirk: every Finnhub "Biotechnology" company is filed
   under "Technology / Software", because "technology" sits inside
   "biotechnology". The one-time 2016-2021 test (WS00-H2016) is registered on
   the score WITH that quirk. So the fix waits until that test's result is
   recorded, and the first test below fails if anyone fixes it sooner.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from engine import screener
from research.lab import engine_pin

REPO = Path(__file__).resolve().parents[2]


# --- the check that fails if the engine's sector classification changes --------------

def test_the_engines_sector_classification_is_the_one_the_lab_was_built_on():
    changes = engine_pin.sector_classification_changes()

    assert changes == [], (
        "engine.screener's sector classification has changed while the lab depends on it:\n  "
        + "\n  ".join(changes)
        + "\nIt must not change until WS00-H2016's result is recorded (research/CHANGELOG.md, 4 Dec 2026). "
          "After that, change it on purpose and rebuild research/lab/engine_sector_snapshot.json.")


def test_the_snapshot_holds_the_biotech_quirk_the_2016_2021_test_is_registered_with():
    snapshot = engine_pin.load_snapshot()

    assert snapshot["industries"]["Biotechnology"] == "Technology / Software"
    assert snapshot["industries"]["Pharmaceuticals"] == "Biotech / Pharma"
    assert screener.classify_sector_bucket("Biotechnology") == "Technology / Software"
    assert len(snapshot["industries"]) == 44          # every Finnhub industry word in the saved profiles


def test_fixing_the_biotech_quirk_is_reported_as_a_change(monkeypatch):
    fixed = {"Biotech / Pharma": screener.SECTOR_KEYWORDS["Biotech / Pharma"],
             **{k: v for k, v in screener.SECTOR_KEYWORDS.items() if k != "Biotech / Pharma"}}
    monkeypatch.setattr(screener, "SECTOR_KEYWORDS", fixed)          # pharma checked before technology

    changes = engine_pin.sector_classification_changes()

    assert any("Biotechnology" in line for line in changes)
    assert any("keyword" in line for line in changes)
    with pytest.raises(engine_pin.EngineChanged, match="Biotechnology"):
        engine_pin.check_sector_classification()


def test_a_new_default_bucket_is_reported_as_a_change(monkeypatch):
    monkeypatch.setattr(screener, "DEFAULT_SECTOR_BUCKET", "Other")

    assert any("default" in line for line in engine_pin.sector_classification_changes())


# --- recording the engine in every run -----------------------------------------------

def _git(*args):
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()


def test_a_stamp_names_the_commit_and_the_engine_it_ran_on():
    stamp = engine_pin.stamp()

    assert stamp["repo_commit"] == _git("rev-parse", "HEAD")
    assert stamp["engine_tree"] == _git("rev-parse", "HEAD:engine")
    assert stamp["engine_last_commit"] == _git("log", "-1", "--format=%H", "--", "engine")
    assert stamp["engine_uncommitted_changes"] is bool(_git("status", "--porcelain", "--", "engine"))
    assert stamp["lab_uncommitted_changes"] is bool(
        _git("status", "--porcelain", "--", "research/lab", "research/lab0"))
    assert stamp["pinned_engine_tree"] == engine_pin.PINNED_ENGINE_TREE
    assert stamp["on_pinned_engine"] is (stamp["engine_tree"] == engine_pin.PINNED_ENGINE_TREE
                                         and not stamp["engine_uncommitted_changes"])
    assert stamp["sector_classification"] == "unchanged"


def test_a_stamp_is_refused_when_the_sector_classification_has_changed(monkeypatch):
    monkeypatch.setattr(screener, "DEFAULT_SECTOR_BUCKET", "Other")

    with pytest.raises(engine_pin.EngineChanged):
        engine_pin.stamp()


def _stamp(**changes):
    base = {"repo_commit": "c" * 40, "engine_tree": engine_pin.PINNED_ENGINE_TREE, "engine_last_commit": "e" * 40,
            "engine_uncommitted_changes": False, "pinned_engine_tree": engine_pin.PINNED_ENGINE_TREE,
            "on_pinned_engine": True, "sector_classification": "unchanged"}
    return {**base, **changes}


def test_a_run_on_the_pinned_engine_passes():
    assert engine_pin.pin_problems(_stamp()) == []
    engine_pin.require_pin(_stamp())


def test_a_run_on_another_engine_is_refused():
    other = _stamp(engine_tree="a" * 40, on_pinned_engine=False)

    assert any("pinned" in line for line in engine_pin.pin_problems(other))
    with pytest.raises(engine_pin.EngineChanged, match="pinned"):
        engine_pin.require_pin(other)


def test_a_run_with_uncommitted_engine_changes_is_refused():
    dirty = _stamp(engine_uncommitted_changes=True, on_pinned_engine=False)

    assert any("uncommitted" in line for line in engine_pin.pin_problems(dirty))
    with pytest.raises(engine_pin.EngineChanged, match="uncommitted"):
        engine_pin.require_pin(dirty)
