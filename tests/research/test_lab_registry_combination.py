"""
The registry check on a workstream's combination entry, WSXX-ALL (research/plans/combination-entry-design.md, "What changes
elsewhere when it is built"): `combines` names every entry of its first commit, all were registered in that commit, none had
run, and the definition has not changed since. A member leaves the list only by a dated line committed before the file's
first run.

Each test makes a small git repository of its own, so that "first commit" is asked of real git. The well-formed file is the
control beside every refusal.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

from research.lab import registry
from research.lab.features import combination
from tests.research.test_lab_registered import _git, _init

FILE = "ws_02.yaml"
RESULTS = "research/workstreams/ws_02/results"


def _entry(short: str, n: int, **more) -> dict:
    return {"id": f"WS02-{short}", "name": short.lower(), "tier": "A", "predicted_sign": 1, "reason_for_one_index": "none", "noise_seed": 2000000 + n,
            "status": "pre-registered", "n_variants_tried": 1, "result": "not run", **more}


def _all(combines=("WS02-ONE", "WS02-TWO", "WS02-THREE"), **more) -> dict:
    return _entry("ALL", 99, **{"tier": "B", "combines": list(combines), "definition": combination.DEFINITION, **more})


def _data(*entries) -> dict:
    return {"workstream": "ws-02", "registered_on": "2026-12-27", "registered_by": "a session", "questions": list(entries)}


def _good() -> dict:
    return _data(_entry("ONE", 1), _entry("TWO", 2), _entry("THREE", 3), _all())


def _put(root: Path, data: dict, *, commit: bool = True) -> Path:
    path = root / "research" / "registry" / FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    if not (root / ".git").exists():
        _init(root)
    if commit:
        _commit(root)
    return path


def _commit(root: Path) -> str:
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "--allow-empty", "-m", "a commit")
    return _git(root, "rev-parse", "HEAD")


def _ran(root: Path, entry_id: str = "WS02-ONE", *, commit: bool = True, at: str | None = None) -> Path:
    """A run's record as the harness leaves one, made from the commit the working copy stands on (or `at`)."""
    path = root / RESULTS / f"{entry_id}_sp500_record1.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"entry": entry_id, "commit": at or _git(root, "rev-parse", "HEAD")}), encoding="utf-8")
    if commit:
        _commit(root)
    return path


def _changed(data: dict, **more) -> dict:
    """The file with fields of its combination entry changed."""
    data["questions"][3].update(more)
    return data


def _without_three(**line) -> dict:
    """THREE taken out by a dated line, as a workstream writes one."""
    return _changed(_good(), combines=["WS02-ONE", "WS02-TWO"],
                    taken_out={"WS02-THREE": {"date": "2026-12-28", "reason": "too few names in the sp400", **line}})


# --- registered ----------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("commit", [False, True])
def test_a_combination_registered_with_every_entry_in_one_commit_has_no_problem(tmp_path, commit):
    """Before its commit too: the hook asks then."""
    assert registry.check_file(_put(tmp_path, _good(), commit=commit)) == []


def test_a_file_with_no_combination_is_not_asked_for_one(tmp_path):
    assert registry.check_file(_put(tmp_path, _data(_entry("ONE", 1)))) == []


@pytest.mark.parametrize("commit", [False, True])
def test_a_list_that_leaves_an_entry_of_the_commit_out_is_named(tmp_path, commit):
    path = _put(tmp_path, _changed(_good(), combines=["WS02-ONE", "WS02-TWO"]), commit=commit)

    assert any("WS02-ALL" in one and "does not name WS02-THREE" in one for one in registry.check_file(path))


@pytest.mark.parametrize("commit", [False, True])
def test_a_combination_registered_after_an_entry_is_named(tmp_path, commit):
    _put(tmp_path, _data(_entry("ONE", 1)))
    path = _put(tmp_path, _good(), commit=commit)

    assert any("WS02-ONE was registered in an earlier commit" in one for one in registry.check_file(path))


@pytest.mark.parametrize("changes, said", [
    ({"combines": None}, "combines is not a list"),
    ({"combines": []}, "combines is not a list"),
    ({"combines": ["WS02-ONE", "WS02-TWO", "WS02-THREE", "WS02-ONE"]}, "names WS02-ONE twice"),
    ({"combines": ["WS02-ONE", "WS02-TWO", "WS02-THREE", "WS02-ALL"]}, "names WS02-ALL, which is not another entry of this file"),
    ({"combines": ["WS02-ONE", "WS02-TWO", "WS02-THREE", "WS06-MOM"]}, "names WS06-MOM, which is not another entry of this file"),
    ({"tier": "A"}, "tier is 'A'"),
    ({"n_variants_tried": 3}, "one test"),
    ({"reason_for_one_index": "small stocks trade too little"}, "a reason for one index"),
    ({"definition": "the plain average of the ranks"}, "definition is not the lab's words"),
    ({"id": "WS02-VALUE-ALL"}, "WS02-VALUE-ALL: a workstream's combination is WS02-ALL"),
    ({"id": "WS02-MIX"}, "WS02-MIX: only WS02-ALL holds combines")])
def test_a_combination_that_is_not_as_designed_is_named(tmp_path, changes, said):
    problems = registry.check_file(_put(tmp_path, _changed(_good(), **changes)))

    assert any(said in one for one in problems), problems


def test_a_reason_for_one_index_stands_where_every_member_has_one(tmp_path):
    data = _changed(_good(), reason_for_one_index="as its members'")
    for member in data["questions"][:3]:
        member["reason_for_one_index"] = "small stocks trade too little"

    assert registry.check_file(_put(tmp_path, data)) == []


def test_the_definitions_line_ends_do_not_matter(tmp_path):
    assert registry.check_file(_put(tmp_path, _changed(_good(), definition=" ".join(combination.DEFINITION.split()) + "\n"))) == []


def test_a_file_that_git_cannot_be_asked_about_is_named(tmp_path):
    path = tmp_path / "research" / "registry" / FILE
    path.parent.mkdir(parents=True)
    path.write_text(yaml.safe_dump(_good()), encoding="utf-8")

    assert any("WS02-ALL" in one and "git cannot be asked" in one for one in registry.check_file(path))


# --- after its first commit ----------------------------------------------------------------------------------------

def test_a_definition_changed_since_the_first_commit_is_named_though_it_is_the_labs_words_now(tmp_path):
    _put(tmp_path, _changed(_good(), definition="other words"))
    path = _put(tmp_path, _good())

    assert any("definition has changed since the commit that first added it" in one for one in registry.check_file(path))


def test_a_member_taken_out_by_a_dated_line_before_the_first_run_is_no_problem(tmp_path):
    _put(tmp_path, _good())
    path = _put(tmp_path, _without_three())
    assert registry.check_file(path) == []

    _ran(tmp_path)                                               # and stays none after a run
    assert registry.check_file(path) == []


@pytest.mark.parametrize("data, said", [
    (_changed(_good(), combines=["WS02-ONE", "WS02-TWO"]), "WS02-THREE has left the list with no dated line"),
    (_without_three(date=None), "no date"),
    (_without_three(date="soon"), "no date"),
    (_without_three(reason=" "), "no reason"),
    (_changed(_without_three(), combines=["WS02-ONE", "WS02-TWO", "WS02-THREE"]), "WS02-THREE is taken out and still in the list"),
    (_changed(_good(), taken_out={"WS02-FOUR": {"date": "2026-12-28", "reason": "x"}}), "takes out WS02-FOUR, which was not in it"),
    (_changed(_good(), taken_out=["WS02-THREE"]), "taken_out is not a mapping")])
def test_a_member_that_leaves_any_other_way_is_named(tmp_path, data, said):
    _put(tmp_path, _good())
    problems = registry.check_file(_put(tmp_path, data))

    assert any(said in one for one in problems), problems


def test_a_member_taken_out_stays_in_the_file(tmp_path):
    _put(tmp_path, _good())
    data = _without_three()
    del data["questions"][2]

    assert any("WS02-THREE is no longer in the file" in one for one in registry.check_file(_put(tmp_path, data)))


def test_an_entry_registered_later_is_left_out_of_the_combination(tmp_path):
    _put(tmp_path, _good())
    later = _good()
    later["questions"].append(_entry("FOUR", 4))
    path = _put(tmp_path, later)
    assert registry.check_file(path) == []

    later["questions"][3]["combines"].append("WS02-FOUR")
    assert any("WS02-FOUR joined the list after its first commit" in one for one in registry.check_file(_put(tmp_path, later)))


# --- brought by an unfinished merge (the owner, 25 Dec 2026; test_lab_registry.py has the reports') ----------------------------------

def _brought(root: Path, *versions: dict) -> Path:
    """The registry file as an unfinished merge brings it: the other branch committed these versions of it, one after another."""
    (root / "README.md").parent.mkdir(parents=True, exist_ok=True)
    _init(root)
    (root / "README.md").write_text("one\n", encoding="utf-8")
    _commit(root)
    own = _git(root, "symbolic-ref", "--short", "HEAD")
    _git(root, "checkout", "-q", "-b", "other")
    for version in versions:
        path = _put(root, version)
    _git(root, "checkout", "-q", own)
    _commit(root)
    _git(root, "merge", "-q", "--no-commit", "--no-ff", "other")
    assert (root / ".git" / "MERGE_HEAD").is_file() and path.is_file()
    return path


def test_a_member_taken_out_on_the_branch_being_merged_in_is_no_problem(tmp_path):
    path = _brought(tmp_path, _good(), _without_three())
    assert registry.check_file(path) == []

    (tmp_path / ".git" / "MERGE_HEAD").unlink()                  # the control: no merge, so nothing says what was first registered
    assert any("takes out WS02-THREE, which was not in it" in one for one in registry.check_file(path))


@pytest.mark.parametrize("first, now, said", [
    (_changed(_good(), definition="other words"), _good(), "definition has changed since the commit that first added it"),
    (_good(), _changed(_good(), combines=["WS02-ONE", "WS02-TWO"]), "WS02-THREE has left the list with no dated line"),
    (_data(_entry("ONE", 1)), _good(), "WS02-ONE was registered in an earlier commit")])
def test_what_is_wrong_on_the_branch_being_merged_in_is_named_before_the_merge_is_a_commit(tmp_path, first, now, said):
    problems = registry.check_file(_brought(tmp_path, first, now))

    assert any(said in one for one in problems), problems


# --- the first run ends it -----------------------------------------------------------------------------------------

@pytest.mark.parametrize("committed", [False, True])
def test_a_member_taken_out_after_the_first_run_is_named_whether_or_not_the_runs_record_is_committed(tmp_path, committed):
    _put(tmp_path, _good())
    _ran(tmp_path, commit=committed)
    path = _put(tmp_path, _without_three(), commit=False)

    assert any("the list has changed since WS02-ONE_sp500_record1.json" in one for one in registry.check_file(path))


def test_a_member_taken_out_between_a_run_and_its_records_commit_is_named(tmp_path):
    """The run's own commit is asked, not the commit that holds its record."""
    registered = _put(tmp_path, _good()) and _git(tmp_path, "rev-parse", "HEAD")
    path = _put(tmp_path, _without_three())
    _ran(tmp_path, at=registered)

    assert any("the list has changed since WS02-ONE_sp500_record1.json" in one for one in registry.check_file(path))


def test_a_record_taken_out_of_the_folder_is_still_found_in_gits_history(tmp_path):
    _put(tmp_path, _good())
    _ran(tmp_path).unlink()
    _commit(tmp_path)

    assert any("the list has changed since" in one for one in registry.check_file(_put(tmp_path, _without_three())))


def test_a_combination_registered_after_a_run_is_named(tmp_path):
    data = _good()
    _put(tmp_path, _data(*data["questions"][:3]))
    _ran(tmp_path)

    assert any("WS02-ONE_sp500_record1.json ran before WS02-ALL was registered" in one for one in registry.check_file(_put(tmp_path, data)))


def test_a_run_whose_commit_git_does_not_have_is_named(tmp_path):
    path = _put(tmp_path, _good())
    _ran(tmp_path, at="0" * 40)

    assert any("git has no commit" in one for one in registry.check_file(path))


def test_the_run_of_another_workstreams_entry_and_a_file_that_is_no_run_change_nothing(tmp_path):
    _put(tmp_path, _good())
    _ran(tmp_path, "WS06-MOM")
    (tmp_path / RESULTS / "enough_values_sp500.json").write_text("{}", encoding="utf-8")
    _commit(tmp_path)

    assert registry.check_file(_put(tmp_path, _without_three())) == []


# --- its own report ------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("inputs, named", [(["WS02-ONE", "WS02-TWO", "WS02-THREE"], False), (["WS02-ONE", "WS02-TWO"], True), ([], True)])
def test_a_report_of_the_combination_made_from_other_members_is_named(tmp_path, inputs, named):
    _put(tmp_path, _good())
    report = f"{RESULTS}/WS02-ALL_sp500.json"
    (tmp_path / RESULTS).mkdir(parents=True)
    (tmp_path / report).write_text(json.dumps({"feature": {"inputs": inputs}, "universe": "sp500", "registered": {
        "id": "WS02-ALL", "commit": _git(tmp_path, "rev-parse", "HEAD")}}), encoding="utf-8")
    problems = registry.check_file(_put(tmp_path, _changed(_good(), status="tested (28 Dec 2026)", result="not shown", report_path=[report])))

    assert any("was made from other members" in one for one in problems) is named, problems
