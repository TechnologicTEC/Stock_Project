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
    # a red team's result files (the owner, 25 Dec 2026)
    [("A", "research/reviews/ws_02/results/compare_sp500.json"), ("A", "research/reviews/ws_02/results/compare_sp500.md")],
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
    # a red team's code, wherever it is, and a result of its own that is changed or gone
    [("A", "research/reviews/ws_02/compare.py")], [("M", "research/reviews/ws_02/compare.py")],
    [("A", "research/reviews/ws_02/results/compare.py")],
    [("A", "research/reviews/ws_02/results/compare_sp500.json"), ("A", "research/reviews/ws_02/compare.py")],
    [("M", "research/reviews/ws_02/results/compare_sp500.json")], [("D", "research/reviews/ws_02/results/compare_sp500.json")],
    [("A", "research/reviews/ws_02/results/table.csv")], [("A", "research/reviews/ws_02/results/deep/x.json")],
    [("A", "research/reviews/ws_02/claim_ledger.json")],                              # not in the results folder
    [("A", "research/reviews/filed_figures/results/words.json")],                     # the lead's review, no workstream's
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


# --- a findings report's own tests, and a closed workstream's (the owner, 24 Dec 2026) ----------------------------------------

FINDINGS = "tests/research/ws_06/test_findings.py"


def _picked(changes, before=None, after=None, there=lambda path: True) -> str:
    return " ".join(hook_set.picked(changes, lambda path: before, lambda path: after, there)[1])


@pytest.mark.parametrize("path", ["research/findings/ws_06.md", "research/workstreams/ws_06/findings_words.md",
                                  "research/literature/ws-06-additions.md", "research/workstreams/ws_06/CANDIDATES.md"])
def test_a_findings_report_its_words_and_the_notes_it_copies_from_run_its_own_tests_with_the_short_set(path):
    assert _picked([("M", path)]) == " ".join((*hook_set.SHORT, FINDINGS))


def test_a_result_recorded_and_a_run_files_commit_run_them_too():
    assert _picked([("M", "research/registry/ws_06.yaml")], ENTRY, RECORDED).endswith(FINDINGS)
    assert _picked([("A", f"{RESULTS}.json")]).endswith(FINDINGS)
    assert _picked([("A", "research/reviews/ws_06/results/power_check.json")]) == " ".join((*hook_set.SHORT, FINDINGS))    # it quotes them


def test_the_short_set_alone_where_no_workstream_with_a_findings_test_is_touched():
    assert _picked([("M", "research/LOG.md"), ("M", "research/CHANGELOG.md")]) == " ".join(hook_set.SHORT)
    assert _picked([("M", "research/findings/ws_02.md")], there=lambda path: path == FINDINGS) == " ".join(hook_set.SHORT)
    assert _picked([("M", "research/literature/methods.md")]) == " ".join(hook_set.SHORT)


def test_the_findings_tests_of_two_workstreams_are_each_named_once():
    got = _picked([("M", "research/findings/ws_06.md"), ("M", "research/workstreams/ws_06/LOG.md"), ("M", "research/findings/ws_02.md")])
    assert got == " ".join((*hook_set.SHORT, "tests/research/ws_02/test_findings.py", FINDINGS))


WITHOUT_06 = "tests/research --ignore=tests/research/ws_06"
WITHOUT_BOTH = f"{WITHOUT_06} --ignore=tests/research/ws_02"
WITHOUT_ALL = f"{WITHOUT_BOTH} --ignore=tests/research/ws_18"


@pytest.mark.parametrize("path", [
    "research/lab/features/ws_02/accruals.py", "research/workstreams/ws_02/run_entry.py", "tests/research/ws_02/test_accruals.py",
    "research/registry/ws_02.yaml", "research/workstreams/ws_02/HANDOFF.md"])
def test_ws_02s_own_files_run_its_tests_and_not_ws_06s(path):
    assert _picked([("M", path)]) == WITHOUT_06


def test_ws_02s_tests_run_for_ws_06s_files_too_since_they_read_one_of_them():
    assert hook_set.can_be_read_by("ws_02", "research/workstreams/ws_06/findings.py") and not hook_set.can_be_read_by("ws_06", "research/workstreams/ws_02/findings.py")
    assert not hook_set.can_be_read_by("ws_02", "research/workstreams/ws_01/findings.py")


@pytest.mark.parametrize("path", [
    # its own files
    "research/lab/features/ws_18/rdm.py", "research/workstreams/ws_18/power.py", "tests/research/ws_18/test_power.py", "research/registry/ws_18.yaml", "research/reviews/ws_18/days.py",
    "research/requests/ws_18_share_count_reports.md",
    # the files of others that its tests were seen to open on 30 Dec 2026 (447 tests, watched by Python's own audit hook)
    "research/LOG.md", "research/literature/ws-01-valuation.md", "research/literature/ws-07-capital.md", "research/plans/next-workstream.md", "research/reports/02b-filed-figures.md",
    "research/reports/02c-market-caps.md", "research/reports/02d-returns.md", "research/workstreams/phase_2/next_workstream_ideas.csv",
    "research/workstreams/phase_2/results/returns_baseline_compare.json", "research/workstreams/ws-00/results/factor_tables.json"])
def test_ws_18s_tests_run_for_its_own_files_and_for_what_they_read_of_others(path):
    assert _picked([("A", "research/plans/a_new_plan.py"), ("M", path)]) == WITHOUT_BOTH


def test_ws_18s_tests_run_for_ws_06s_and_ws_02s_files_and_not_for_the_rest_of_a_workstream_it_reads_one_note_of():
    assert hook_set.can_be_read_by("ws_18", "research/workstreams/ws_06/findings.py") and hook_set.can_be_read_by("ws_18", "research/workstreams/ws_02/power.py")
    assert not any(hook_set.can_be_read_by("ws_18", path) for path in ("research/workstreams/ws_01/findings.py", "research/literature/ws-03-debt.md", "research/workstreams/ws-00/a_script.py"))
    assert not hook_set.can_be_read_by("ws_06", "research/workstreams/ws_18/power.py") and not hook_set.can_be_read_by("ws_02", "research/workstreams/ws_18/power.py")


@pytest.mark.parametrize("path", [
    "research/lab/features/ws_01/value.py", "research/registry/ws_01.yaml",
    "research/RULES.md","research/HANDOFF.md", ".claude/skills/evaluate-factor/SKILL.md", "research/workstreams/phase_2/a_script.py",
    "app/main.py", "tests/test_screener.py", "README.md", "research/registry/phase-1.yaml"])
def test_a_closed_workstreams_tests_are_left_out_where_the_commit_touches_nothing_they_read(path):
    assert _picked([("M", path)]) == WITHOUT_ALL


@pytest.mark.parametrize("path", [
    # its own files
    "research/lab/features/ws_06/parts.py", "research/workstreams/ws_06/findings.py", "tests/research/ws_06/made_up.py",
    "research/registry/ws_06.yaml", "research/reviews/ws_06/power_check.py", "research/workstreams/ws_06/HANDOFF.md",
    # the lab
    "research/lab/stats.py", "research/lab/features/interface.py", "research/lab/features/phase_1/known_null_4.py", "research/lab0/splits.py",
    "research/lab/engine_sector_snapshot.json", "research/__init__.py",
    # the engine, and what it stands on
    "engine/screener.py", "engine/data/sp500.txt", "db/models.py",
    # the shared test files
    "tests/conftest.py", "tests/__init__.py", "tests/research/test_lab_prices.py", "pytest.ini",
    # the requirements
    "requirements.txt", "requirements-dev.txt", "research/requirements.txt",
    # what its findings report quotes
    "research/PROGRAM.md"])
def test_a_closed_workstreams_tests_run_where_the_commit_touches_what_they_read(path):
    assert _picked([("M", path)]) == "tests/research"
    assert _picked([("D", path), ("M", "README.md")]) == "tests/research"                 # deleted, and beside another file


def test_no_import_of_a_closed_workstreams_tests_reaches_a_file_the_hook_would_not_see():
    """The list above held to the code: every module of the project that WS-06's tests, scripts and features import, as deep as it
    goes, is a file whose change runs those tests."""
    import ast

    def imported(path: Path) -> set[Path]:
        names = set()
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                names |= {alias.name for alias in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
                names |= {node.module} | {f"{node.module}.{alias.name}" for alias in node.names}
        out = set()
        for name in names:
            parts = name.split(".")
            for n in range(1, len(parts) + 1):                                         # a package's own __init__ is run too
                at = REPO.joinpath(*parts[:n])
                out |= {one for one in (at.with_suffix(".py"), at / "__init__.py") if one.is_file()}
        return out

    for folder in hook_set.CLOSED:
        left, seen = list((REPO / "tests" / "research" / folder).glob("*.py")), set()
        while left:
            path = left.pop()
            if path not in seen:
                seen.add(path)
                left += imported(path)
        reached = sorted(path.relative_to(REPO).as_posix() for path in seen)
        assert len(reached) > 40 and any(one.startswith("engine/") for one in reached)
        assert [one for one in reached if not hook_set.can_be_read_by(folder, one)] == []


def test_a_closed_workstream_has_its_findings_report_and_no_entry_left_to_run():
    from research.lab import registry

    assert hook_set.CLOSED == ("ws_06", "ws_02", "ws_18")
    for folder in hook_set.CLOSED:
        assert (REPO / "research" / "findings" / f"{folder}.md").is_file() and (REPO / "tests" / "research" / folder).is_dir()
        data, _ = registry._read(REPO / "research" / "registry" / f"{folder}.yaml")
        assert all(registry._status(entry) not in ("pre-registered", "suspect") for _, _, entry in registry.entries(data))


def test_in_any_doubt_a_closed_workstreams_tests_run_too():
    assert _picked([]) == "tests/research"


def test_asked_of_real_git_a_closed_workstreams_tests_are_left_out_unless_everything_is_asked_for(tmp_path):
    _git(tmp_path, "init", "-q")
    _write(tmp_path, "README.md", "one\n")
    _git(tmp_path, "commit", "-q", "-m", "a commit")
    _write(tmp_path, "research/lab/features/ws_02/x.py", "x = 1\n")

    assert _says(tmp_path) == WITHOUT_06
    assert _says(tmp_path, RESEARCH_HOOK="all") == "tests/research"
    _write(tmp_path, "engine/x.py", "x = 1\n")
    assert _says(tmp_path) == "tests/research"


def test_a_merge_being_finished_runs_everything(tmp_path):
    _git(tmp_path, "init", "-q")
    _write(tmp_path, "README.md", "one\n")
    _git(tmp_path, "commit", "-q", "-m", "a commit")
    _git(tmp_path, "checkout", "-q", "-b", "other")
    _write(tmp_path, "research/LOG.md", "theirs\n")
    _git(tmp_path, "commit", "-q", "-m", "theirs")
    _git(tmp_path, "checkout", "-q", "-")
    _write(tmp_path, "research/CHANGELOG.md", "ours\n")
    _git(tmp_path, "commit", "-q", "-m", "ours")
    _git(tmp_path, "merge", "-q", "--no-commit", "--no-ff", "other")

    assert _says(tmp_path) == "tests/research"
