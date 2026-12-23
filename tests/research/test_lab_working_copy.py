"""
A run that must be traceable to one commit refuses an unclean working copy
(the owner, 10 Dec 2026, of the WS00-H2016 run: "The script refuses to run with an
unclean working copy, and writes the commit hash into its result.").

Each test makes a small git repository of its own. Nothing here reads the
program's own repository.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from research.lab import working_copy


def _git(repo: Path, *args: str) -> str:
    done = subprocess.run(["git", "-c", "user.name=test", "-c", "user.email=test@example.test", "-c", "core.autocrlf=false", *args],
                          cwd=repo, capture_output=True, text=True, check=True)
    return done.stdout.strip()


def _repo(tmp_path: Path, files: dict[str, str]) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q")
    _commit(repo, files, "first")
    return repo


def _commit(repo: Path, files: dict[str, str], message: str) -> str:
    for name, text in files.items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", message)
    return _git(repo, "rev-parse", "HEAD")


def test_a_clean_working_copy_gives_the_commit_it_stands_on(tmp_path):
    repo = _repo(tmp_path, {"run.py": "print(1)\n"})

    assert working_copy.changes(repo) == []
    assert working_copy.require_clean(repo) == _git(repo, "rev-parse", "HEAD")
    assert len(working_copy.require_clean(repo)) == 40


def test_a_changed_file_is_refused_and_named(tmp_path):
    repo = _repo(tmp_path, {"run.py": "print(1)\n"})
    (repo / "run.py").write_text("print(2)\n", encoding="utf-8")

    assert [line.split()[-1] for line in working_copy.changes(repo)] == ["run.py"]
    with pytest.raises(working_copy.UncleanWorkingCopy, match="run.py"):
        working_copy.require_clean(repo)


def test_an_untracked_file_is_refused_too(tmp_path):
    repo = _repo(tmp_path, {"run.py": "print(1)\n"})
    (repo / "results").mkdir()
    (repo / "results" / "new.json").write_text("{}\n", encoding="utf-8")

    with pytest.raises(working_copy.UncleanWorkingCopy, match="results/"):
        working_copy.require_clean(repo)


# A RUN'S OWN FILES (the owner, 22 Dec 2026): "When a run's own files are what make the working copy unclean, the refusal says
# so, and says to commit them and never to delete, clean, stash or check them out."

RESULTS = "research/workstreams/ws_06/results"
THE_RULE = "commit them; never delete, clean, stash or check them out"


def _refusal(repo: Path) -> str:
    with pytest.raises(working_copy.UncleanWorkingCopy) as refused:
        working_copy.require_clean(repo)
    return str(refused.value)


@pytest.mark.parametrize("staged", [False, True], ids=["untracked", "staged"])
@pytest.mark.parametrize("names", [["WS06-MOM_sp500_record1.json"], ["P2-NULL_sp400.json", "P2-NULL_sp400.md", "P2-NULL_sp400_record2.json"]],
                         ids=["a run that stopped", "a whole run"])
def test_a_runs_own_files_are_named_and_the_refusal_says_to_commit_them(tmp_path, names, staged):
    repo = _repo(tmp_path, {"run.py": "print(1)\n"})                # git holds nothing of the folder: it names the folder alone
    (repo / RESULTS).mkdir(parents=True)
    for name in names:
        (repo / RESULTS / name).write_text("{}\n", encoding="utf-8")
    if staged:
        _git(repo, "add", "-A")

    said = _refusal(repo)
    assert "written by a run of the harness" in said and THE_RULE in said
    assert all(f"{RESULTS}/{name}" in said for name in names)


def test_a_runs_own_files_among_other_changes_are_told_apart(tmp_path):
    repo = _repo(tmp_path, {"run.py": "print(1)\n", f"{RESULTS}/kept.json": "{}\n"})
    (repo / RESULTS / "WS06-MOM_sp500.json").write_text("{}\n", encoding="utf-8")
    (repo / "run.py").write_text("print(2)\n", encoding="utf-8")

    said = _refusal(repo)
    assert "run.py" in said and THE_RULE in said
    assert "run.py" not in said.split("written by a run of the harness")[1]


@pytest.mark.parametrize("name", ["run.py", f"{RESULTS}/other.json", "research/workstreams/ws_06/WS06-MOM_sp500.json", f"{RESULTS}/WS06-MOM_sp600.json"])
def test_other_files_are_refused_without_the_words_for_a_runs_own(tmp_path, name):
    repo = _repo(tmp_path, {"first.py": "print(1)\n"})
    (repo / name).parent.mkdir(parents=True, exist_ok=True)
    (repo / name).write_text("{}\n", encoding="utf-8")

    said = _refusal(repo)
    assert "is not clean" in said and "run of the harness" not in said and "stash" not in said


def test_a_committed_file_of_a_run_changed_or_deleted_by_hand_is_not_told_to_be_committed(tmp_path):
    """Its commit is what it is held to: committing the change would keep the change, not the file."""
    repo = _repo(tmp_path, {f"{RESULTS}/WS06-MOM_sp500.json": "{}\n", f"{RESULTS}/WS06-MOM_sp500.md": "a\n"})
    (repo / RESULTS / "WS06-MOM_sp500.json").write_text("{\"changed\": 1}\n", encoding="utf-8")
    (repo / RESULTS / "WS06-MOM_sp500.md").unlink()

    said = _refusal(repo)
    assert "WS06-MOM_sp500.json" in said and THE_RULE not in said


def test_a_staged_change_is_refused(tmp_path):
    repo = _repo(tmp_path, {"run.py": "print(1)\n"})
    (repo / "run.py").write_text("print(2)\n", encoding="utf-8")
    _git(repo, "add", "run.py")

    with pytest.raises(working_copy.UncleanWorkingCopy):
        working_copy.require_clean(repo)


def test_the_working_copy_is_asked_about_whatever_the_callers_environment_says(tmp_path, monkeypatch):
    """W10 of report 01c: GIT_DIR and GIT_WORK_TREE pointed at another, clean repository, and an unclean working copy read as
    clean, with the other's commit. "the clean check uses the registry's git environment" (the owner, 20 Dec 2026, 2j)."""
    repo = _repo(tmp_path, {"run.py": "print(1)\n"})
    commit = _git(repo, "rev-parse", "HEAD")
    (tmp_path / "elsewhere").mkdir()
    other = _repo(tmp_path / "elsewhere", {"other.py": "print(1)\n"})
    monkeypatch.setenv("GIT_DIR", str(other / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(other))

    assert working_copy.require_clean(repo) == commit
    (repo / "run.py").write_text("print(2)\n", encoding="utf-8")
    with pytest.raises(working_copy.UncleanWorkingCopy, match="run.py"):
        working_copy.require_clean(repo)


def test_an_ignored_file_does_not_make_the_working_copy_unclean(tmp_path):
    repo = _repo(tmp_path, {"run.py": "print(1)\n", ".gitignore": "scratch/\n"})
    (repo / "scratch").mkdir()
    (repo / "scratch" / "db.sqlite").write_text("x", encoding="utf-8")

    assert working_copy.require_clean(repo) == _git(repo, "rev-parse", "HEAD")


def test_the_files_that_differ_between_a_commit_and_this_one_are_listed(tmp_path):
    repo = _repo(tmp_path, {"research/lab/h2016.py": "A = 1\n", "research/CHANGELOG.md": "one\n"})
    first = _git(repo, "rev-parse", "HEAD")
    _commit(repo, {"research/CHANGELOG.md": "one\ntwo\n", "research/workstreams/phase-1/results/ws00_h2016_gates.json": "{}\n",
                   "research/registry/ws-00.yaml": "a: 1\n"}, "records")

    assert working_copy.changed_since(first, repo) == ["research/CHANGELOG.md", "research/registry/ws-00.yaml",
                                                       "research/workstreams/phase-1/results/ws00_h2016_gates.json"]
    assert working_copy.changed_since(first, repo, records=False) == []          # nothing but records and results

    _commit(repo, {"research/lab/h2016.py": "A = 2\n", "research/workstreams/phase-1/split_list_fixes.csv": "key\n"}, "code and a table")

    assert working_copy.changed_since(first, repo, records=False) == ["research/lab/h2016.py", "research/workstreams/phase-1/split_list_fixes.csv"]


def test_what_counts_as_a_record_or_a_result():
    assert working_copy.is_a_record("research/CHANGELOG.md") and working_copy.is_a_record("research/HANDOFF.md")
    assert working_copy.is_a_record("research/registry/ws-00.yaml")
    assert working_copy.is_a_record("research/workstreams/phase-1/results/ws00_h2016_gates.json")
    assert not working_copy.is_a_record("research/lab/h2016.py")
    assert not working_copy.is_a_record("research/workstreams/phase-1/ws00_h2016_run.py")
    assert not working_copy.is_a_record("research/workstreams/phase-1/split_list_fixes.csv")
    assert not working_copy.is_a_record("engine/screener.py") and not working_copy.is_a_record("results/x.py")


def test_a_tag_gives_the_commit_it_points_at_and_a_tag_that_is_not_there_gives_none(tmp_path):
    repo = _repo(tmp_path, {"run.py": "print(1)\n"})
    first = _git(repo, "rev-parse", "HEAD")
    _git(repo, "tag", "research/the-run")
    second = _commit(repo, {"research/CHANGELOG.md": "one\n"}, "a record")

    assert working_copy.tag_commit("research/the-run", repo) == first != second       # the tag stays on the commit it was made on
    assert working_copy.tag_commit("research/no-such-tag", repo) is None


def test_a_commit_git_does_not_know_is_an_error_not_no_change(tmp_path):
    repo = _repo(tmp_path, {"run.py": "print(1)\n"})

    with pytest.raises(RuntimeError):
        working_copy.changed_since("0" * 40, repo)
