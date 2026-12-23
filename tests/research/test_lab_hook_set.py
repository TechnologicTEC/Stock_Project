"""
Which research tests a commit runs (the owner, 23 Dec 2026, his ruling 16b on
WS-06's places): "A commit that changes only run files, registry results or
notes runs a short set in the hook: the registry check, the scans, the clock
and the words. Any code change, and the last commit of a session, runs all of
it." In any doubt: all of it.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from research.lab import hook_set
from tests.research.test_lab_registered import _git

REPO = Path(__file__).resolve().parents[2]
RESULTS = "research/workstreams/ws_06/results/WS06-MOM_sp500"
ENTRY = """workstream: ws-06
registered_on: 2026-12-23
questions:
  - id: WS06-MOM
    name: momentum
    tier: A
    predicted_sign: 1
    noise_seed: 6000001
    status: pre-registered
    n_variants_tried: 1
    result: not run
"""
RECORDED = ENTRY.replace("status: pre-registered", "status: tested (23 Dec 2026)").replace(
    "result: not run\n", f'result: "not shown (t 1.2); the S&P 400, on the predicted side: yes"\n    report_path:\n      - {RESULTS}.json\n')


def _short(changes, before=None, after=None) -> bool:
    return hook_set.why_all(changes, lambda path: before, lambda path: after) is None


@pytest.mark.parametrize("changes", [
    [("A", f"{RESULTS}.json"), ("A", f"{RESULTS}.md"), ("A", f"{RESULTS}_record1.json")],
    [("M", "research/workstreams/ws_06/LOG.md")],
    [("A", "research/workstreams/ws_06/literature/a-paper.md"), ("M", "research/LOG.md"), ("M", "research/CHANGELOG.md")],
    [("A", "research/requests/ws_06_volume.md"), ("M", "research/findings/ws_06.md"), ("M", "research/literature/ws-06-price.md")],
])
def test_run_files_and_notes_run_the_short_set(changes):
    assert _short(changes)


@pytest.mark.parametrize("changes", [
    [("M", "research/lab/stats.py")],
    [("A", f"{RESULTS}.json"), ("A", "research/lab/features/ws_06/mom.py")],          # one code file among run files
    [("M", "tests/research/ws_06/test_mom.py")],
    [("A", "research/workstreams/ws_06/results/helper.py")],                          # code in a results folder
    [("M", f"{RESULTS}.json")],                                                       # a report is never changed
    [("D", f"{RESULTS}.json")],
    [("A", "research/workstreams/ws_06/table.csv")],
    [("M", "engine/screener.py")], [("M", "requirements.txt")], [("M", "pytest.ini")], [("M", "README.md")],
    [("M", "research/RULES.md")], [("M", "research/PROGRAM.md")], [("M", ".claude/skills/evaluate-factor/SKILL.md")],
    [("M", "research/registry/phase-1.yaml")], [("M", "research/registry/ws-00.yaml")],
    [],                                                                               # nothing to judge by
])
def test_anything_else_runs_all_of_it(changes):
    assert not _short(changes, ENTRY, RECORDED)


@pytest.mark.parametrize("name", ["research/HANDOFF.md", "research/workstreams/ws_06/HANDOFF.md"])
def test_the_last_commit_of_a_session_runs_all_of_it(name):
    """A session writes its hand-over once, at its end (RULES.md): the commit that holds it is the last one."""
    assert "hand-over" in hook_set.why_all([("M", name), ("M", "research/LOG.md")], lambda path: None, lambda path: None)


def test_a_result_recorded_in_the_registry_runs_the_short_set():
    assert _short([("M", "research/registry/ws_06.yaml")], ENTRY, RECORDED)
    assert _short([("M", "research/registry/ws_06.yaml")], RECORDED, ENTRY)


@pytest.mark.parametrize("after", [
    RECORDED.replace("predicted_sign: 1", "predicted_sign: -1"), RECORDED.replace("6000001", "6000002"), RECORDED.replace("tier: A", "tier: B"),
    RECORDED + "  - id: WS06-NEW\n    name: a new one\n    status: pre-registered\n    result: not run\n",
    RECORDED + "notes: more\n", RECORDED.replace("workstream: ws-06", "workstream: ws-07"), "questions: [unclosed", "", None,
])
def test_any_other_change_to_a_registry_file_runs_all_of_it(after):
    assert not _short([("M", "research/registry/ws_06.yaml")], ENTRY, after)


def test_a_new_registry_file_runs_all_of_it():
    assert not _short([("A", "research/registry/ws_07.yaml")], None, ENTRY)


def test_the_short_set_is_the_registry_check_the_scans_the_clock_and_the_words_and_each_is_there():
    assert hook_set.SHORT == ("tests/research/test_lab_registry.py", "tests/research/test_lab_rule_scan.py", "tests/research/test_lab_script_scan.py",
                              "tests/research/test_lab_clock_check.py", "tests/research/test_the_words.py",
                              "tests/research/test_evaluate_factor_skill.py")
    assert all((REPO / path).is_file() for path in hook_set.SHORT)
    assert "test_the_programs_own_registry_has_no_problem_and_its_count_is_known" in (REPO / hook_set.SHORT[0]).read_text(encoding="utf-8")


# --- asked of real git, as the hook asks ----------------------------------------------------------------------------------

def _says(repo: Path, **more) -> str:
    import os

    env = {**{key: value for key, value in os.environ.items() if not key.startswith("GIT_") and key != "RESEARCH_HOOK"}, **more}
    got = subprocess.run([sys.executable, str(REPO / "research" / "lab" / "hook_set.py")], cwd=repo, capture_output=True, text=True, env=env)
    assert got.returncode == 0, got.stderr
    return got.stdout.strip()


def _write(repo: Path, relative: str, text: str) -> None:
    path = repo / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    _git(repo, "add", relative)


def test_run_by_the_hook_it_prints_the_tests_for_what_is_staged(tmp_path):
    _git(tmp_path, "init", "-q")
    _write(tmp_path, "research/registry/ws_06.yaml", ENTRY)
    assert _says(tmp_path) == "tests/research"                                        # a first commit: all of it
    _git(tmp_path, "commit", "-q", "-m", "the entry")

    _write(tmp_path, "research/registry/ws_06.yaml", RECORDED)
    _write(tmp_path, f"{RESULTS}.json", "{}")
    assert _says(tmp_path) == " ".join(hook_set.SHORT)
    assert _says(tmp_path, RESEARCH_HOOK="all") == "tests/research"                   # asked for all of it

    _write(tmp_path, "research/lab/stats.py", "x = 1\n")
    assert _says(tmp_path) == "tests/research"


def test_outside_a_repository_it_says_all_of_it(tmp_path):
    assert _says(tmp_path, GIT_CEILING_DIRECTORIES=str(tmp_path.parent)) == "tests/research"
