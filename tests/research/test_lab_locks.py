"""
The two locks (plan task 2.3; registry phase-1.yaml, P1-G5 and P1-G6).

1. The lockbox. A new feature gets no return entered from June 2024 on, unless
   the lead runs in lockbox mode with the owner's approval (PROGRAM.md Section 6.3).
2. The pre-September-2021 lock (the owner, 4 Dec 2026). Nothing gets a return whose
   holding period starts before 1 September 2021 until the one-time 2016-2021
   test, WS00-H2016, has a recorded result. That test's own run is the only
   thing let through. A registry that cannot be read means locked.

These are checked where returns are handed out, so nothing can get round them
by skipping the harness.
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest
import yaml

from research.lab import locks
from research.lab import registry as lab_registry
from tests.research.test_lab_registered import _git

BEFORE = date(2021, 8, 2)        # a holding period that starts before the lock date
ON = date(2021, 9, 1)            # the first day that was never locked
IN_VALIDATION = date(2024, 5, 1)
IN_LOCKBOX = date(2024, 6, 3)


def _registry(tmp_path: Path, result: str | None, *, entry_id: str = "WS00-H2016") -> Path:
    entry = {"id": entry_id, "name": "The one-time 2016-2021 test"}
    if result is not None:
        entry["result"] = result
    path = tmp_path / "ws-00.yaml"
    path.write_text(yaml.safe_dump({"workstream": "ws-00", "pre_registered_for_phase_1": [entry]}), encoding="utf-8")
    return path


# --- P1-G6: the pre-September-2021 lock ------------------------------------------------

@pytest.mark.parametrize("purpose", ["new_feature", "existing_score"])
def test_a_return_starting_before_september_2021_is_refused_while_the_test_is_not_run(tmp_path, purpose):
    registry = _registry(tmp_path, "not run")

    with pytest.raises(locks.Locked, match="WS00-H2016"):
        locks.check_entry(BEFORE, universe="sp500", purpose=purpose, registry=registry)


def test_it_is_allowed_once_a_result_is_recorded(tmp_path):
    registry = _registry(tmp_path, "S&P 500: IC +0.0100 (t 0.50), 55 months. S&P 400: ...")

    locks.check_entry(BEFORE, universe="sp500", purpose="new_feature", registry=registry)
    locks.check_entry(BEFORE, universe="sp400", purpose="existing_score", registry=registry)


@pytest.mark.parametrize("make", [
    lambda p: p / "no-such-file.yaml",                                          # no registry
    lambda p: _registry(p, "not run", entry_id="WS00-SOMETHING-ELSE"),          # no such entry
    lambda p: _registry(p, None),                                               # no result field
    lambda p: _registry(p, ""),                                                 # an empty result
    lambda p: _registry(p, "   Not run. See the report."),                      # still "not run"
])
def test_a_registry_that_cannot_be_read_means_locked(tmp_path, make):
    registry = make(tmp_path)

    assert locks.h2016_recorded(registry) is False
    with pytest.raises(locks.Locked):
        locks.check_entry(BEFORE, universe="sp500", purpose="existing_score", registry=registry)


def test_a_registry_that_is_not_yaml_means_locked(tmp_path):
    registry = tmp_path / "ws-00.yaml"
    registry.write_text("pre_registered_for_phase_1: [unclosed", encoding="utf-8")

    assert locks.h2016_recorded(registry) is False


def test_the_first_of_september_2021_was_never_locked(tmp_path):
    registry = _registry(tmp_path, "not run")

    locks.check_entry(ON, universe="sp500", purpose="existing_score", registry=registry)
    locks.check_entry(ON, universe="sp400", purpose="new_feature", registry=registry)
    with pytest.raises(locks.Locked):
        locks.check_entry(date(2021, 8, 31), universe="sp500", purpose="existing_score", registry=registry)


def test_the_tests_own_run_is_the_one_thing_let_through_and_only_once(tmp_path):
    not_run = _registry(tmp_path, "not run")
    locks.check_entry(date(2016, 2, 1), universe="sp400", purpose="h2016", registry=not_run)

    # Its dates all end before the stored windows: it has no business after them.
    with pytest.raises(locks.Locked, match="before 1 September 2021"):
        locks.check_entry(ON, universe="sp500", purpose="h2016", registry=not_run)

    # Once a result is recorded the test has run. It runs once.
    recorded = _registry(tmp_path, "S&P 500: IC +0.0100 (t 0.50)")
    with pytest.raises(locks.Locked, match="once"):
        locks.check_entry(date(2016, 2, 1), universe="sp400", purpose="h2016", registry=recorded)


def test_reproducing_the_stored_sp400_result_may_start_on_its_own_window(tmp_path):
    registry = _registry(tmp_path, "not run")

    locks.check_entry(date(2021, 7, 28), universe="sp400", purpose="reproduce_stored", registry=registry)
    with pytest.raises(locks.Locked):                       # a day before its window
        locks.check_entry(date(2021, 7, 27), universe="sp400", purpose="reproduce_stored", registry=registry)
    with pytest.raises(locks.Locked):                       # the S&P 500's window starts 1 Sep 2021
        locks.check_entry(date(2021, 8, 15), universe="sp500", purpose="reproduce_stored", registry=registry)


def test_the_repos_own_registry_says_the_test_has_run():
    # WS00-H2016's result was recorded on 10 Dec 2026, and this test changed in the same commit, as it said it would.
    # Until then it held the opposite. Now it is a tripwire against the field being emptied or set back by accident:
    # the test runs once, and the lab refuses a second run while a result is recorded.
    assert locks.h2016_recorded() is True
    with pytest.raises(locks.Locked):
        locks.check_entry(date(2016, 1, 4), universe="sp500", purpose="h2016")


# --- P1-G5: the lockbox ----------------------------------------------------------------

def test_a_new_feature_is_refused_on_a_lockbox_date(tmp_path):
    registry = _registry(tmp_path, "S&P 500: IC +0.0100 (t 0.50)")      # the other lock is open

    locks.check_entry(IN_VALIDATION, universe="sp500", purpose="new_feature", registry=registry)
    with pytest.raises(locks.Locked, match="lockbox"):
        locks.check_entry(IN_LOCKBOX, universe="sp500", purpose="new_feature", registry=registry)


def test_the_existing_score_and_lockbox_mode_are_let_into_the_lockbox(tmp_path):
    registry = _registry(tmp_path, "not run")

    locks.check_entry(IN_LOCKBOX, universe="sp500", purpose="existing_score", registry=registry)
    locks.check_entry(IN_LOCKBOX, universe="sp400", purpose="reproduce_stored", registry=registry)
    locks.check_entry(IN_LOCKBOX, universe="sp500", purpose="lockbox", registry=registry)


# THE FREEZE (the owner, 14 Dec 2026, his ruling 4.1 and 6.7 on report 01a): "Under "new_feature" any freeze is refused, at
# the returns door and in the harness, until Phase 3 records one in one place, read as the 2016-2021 lock reads its
# result." Until that day this test asserted the opening as designed for Phase 3: a freeze passed by hand made a lockbox
# month "live" for a new feature. It was changed first, and seen to fail.

#
# READ ONLY FROM A COMMITTED FILE (the owner, 20 Dec 2026, his ruling 2f on report 01c): "the freeze is read only from a file git
# shows committed and unchanged." So the made-up record is committed in a git repository of the test's own.

def _freeze_record(tmp_path: Path, freeze: str | None, *, entry_id: str = "P3-FREEZE", commit: bool = True) -> Path:
    entry = {"id": entry_id, "name": "The Phase 3 freeze"}
    if freeze is not None:
        entry["freeze"] = freeze
    if not (tmp_path / ".git").exists():
        _git(tmp_path, "init", "-q")
        _git(tmp_path, "commit", "-q", "--allow-empty", "-m", "first")
    path = tmp_path / "phase-3.yaml"
    path.write_text(yaml.safe_dump({"workstream": "phase-3", "the_freeze": [entry]}), encoding="utf-8")
    if commit:
        _git(tmp_path, "add", "phase-3.yaml")
        _git(tmp_path, "commit", "-q", "-m", "the freeze recorded")
    return path


def _untracked(p: Path) -> Path:
    return _freeze_record(p, "2024-06", commit=False)


def _staged(p: Path) -> Path:
    path = _freeze_record(p, "2024-06", commit=False)
    _git(p, "add", "phase-3.yaml")
    return path


def _ignored(p: Path) -> Path:
    (p / ".gitignore").write_text("phase-3.yaml\n", encoding="utf-8")
    return _freeze_record(p, "2024-06", commit=False)


def _changed(p: Path) -> Path:
    _freeze_record(p, "2027-03")
    return _freeze_record(p, "2024-06", commit=False)


def _no_repository(p: Path) -> Path:
    path = _freeze_record(p, "2024-06", commit=False)
    (p / ".git").rename(p / "no-longer-git")
    return path


@pytest.mark.parametrize("make", [_untracked, _staged, _ignored, _changed, _no_repository])
def test_a_freeze_git_does_not_show_committed_and_unchanged_is_not_read_and_the_door_stays_shut(tmp_path, monkeypatch, make):
    """Probe F03 of report 01c: an untracked file with a freeze of "2024-06", and the returns door handed a new feature a
    return entered on 1 July 2024."""
    from research.lab import returns

    registry = _registry(tmp_path, "S&P 500: IC +0.0100 (t 0.50)")
    monkeypatch.setattr(locks, "FREEZE_RECORD", make(tmp_path))

    assert locks.recorded_freeze() is None
    with pytest.raises(locks.Locked, match="2024-07-01 is in the lockbox"):
        returns.forward_return([], date(2024, 7, 1), 21, [date(2024, 7, 1)], universe="sp500", purpose="new_feature", registry=registry)


def test_a_freeze_is_read_from_the_moment_it_is_committed_and_no_longer_once_it_is_changed(tmp_path, monkeypatch):
    monkeypatch.setattr(locks, "FREEZE_RECORD", _freeze_record(tmp_path, "2027-03", commit=False))
    assert locks.recorded_freeze() is None

    _git(tmp_path, "add", "phase-3.yaml")                                       # the file itself is not touched by the commit
    _git(tmp_path, "commit", "-q", "-m", "the freeze recorded")
    assert locks.recorded_freeze() == "2027-03"

    _freeze_record(tmp_path, "2026-01-changed", commit=False)
    assert locks.recorded_freeze() is None


def test_git_is_asked_once_about_a_committed_freeze_that_has_not_changed(tmp_path, monkeypatch):
    """The lock is checked for every return: a question to git each time would take hours over a run."""
    monkeypatch.setattr(locks, "FREEZE_RECORD", _freeze_record(tmp_path, "2027-03"))
    asked = []
    real = lab_registry.not_committed
    monkeypatch.setattr(lab_registry, "not_committed", lambda path: asked.append(1) or real(path))

    assert [locks.recorded_freeze() for _ in range(20)] == ["2027-03"] * 20 and len(asked) == 1


@pytest.mark.parametrize("day, freeze", [(date(2027, 3, 1), "2027-03"), (date(2024, 7, 1), "2024-06"), (IN_VALIDATION, "2027-03")])
def test_under_new_feature_a_freeze_is_refused_while_none_is_recorded(tmp_path, monkeypatch, day, freeze):
    registry = _registry(tmp_path, "S&P 500: IC +0.0100 (t 0.50)")
    monkeypatch.setattr(locks, "FREEZE_RECORD", tmp_path / "no-such-phase-3.yaml")

    with pytest.raises(locks.Locked, match="freeze"):
        locks.check_entry(day, universe="sp500", purpose="new_feature", registry=registry, freeze=freeze)


@pytest.mark.parametrize("make", [
    lambda p: p / "no-such-phase-3.yaml",                         # no record
    lambda p: _freeze_record(p, None),                            # the entry has no freeze
    lambda p: _freeze_record(p, "2027-03", entry_id="P3-OTHER"),  # no such entry
    lambda p: _freeze_record(p, "March 2027"),                    # not a month
])
def test_a_freeze_record_that_cannot_be_read_records_no_freeze(tmp_path, monkeypatch, make):
    monkeypatch.setattr(locks, "FREEZE_RECORD", make(tmp_path))

    assert locks.recorded_freeze() is None


def test_once_phase_3_records_a_freeze_the_lock_reads_it_from_the_record(tmp_path, monkeypatch):
    registry = _registry(tmp_path, "S&P 500: IC +0.0100 (t 0.50)")
    monkeypatch.setattr(locks, "FREEZE_RECORD", _freeze_record(tmp_path, "2027-03"))

    assert locks.recorded_freeze() == "2027-03"
    with pytest.raises(locks.Locked, match="lockbox"):
        locks.check_entry(date(2027, 2, 1), universe="sp500", purpose="new_feature", registry=registry)
    locks.check_entry(date(2027, 3, 1), universe="sp500", purpose="new_feature", registry=registry)                    # read, not passed
    locks.check_entry(date(2027, 3, 1), universe="sp500", purpose="new_feature", registry=registry, freeze="2027-03")  # the same: allowed
    with pytest.raises(locks.Locked, match="freeze"):                                                                  # another: refused
        locks.check_entry(date(2027, 4, 1), universe="sp500", purpose="new_feature", registry=registry, freeze="2027-04")


def test_the_one_place_phase_3_records_the_freeze_holds_none_today():
    # registry ws-00.yaml, phase_3_list, the_freeze_in_one_place: the code names the place; nothing is written there now.
    assert locks.FREEZE_RECORD == locks.REGISTRY.parent / "phase-3.yaml"
    assert locks.recorded_freeze() is None
    with pytest.raises(locks.Locked, match="freeze"):
        locks.check_entry(date(2024, 7, 1), universe="sp500", purpose="new_feature", freeze="2024-06")


@pytest.mark.parametrize("recorded", [None, "2027-03"])
def test_the_refusal_of_a_freeze_can_be_pasted_into_a_workstreams_log(tmp_path, monkeypatch, recorded):
    """1.14 of report 01c: the message named the freeze's file and entry, and a workstream that pasted it into its own log
    failed the freeze scan. "the freeze's message says "the freeze's recorded place"" (the owner, 20 Dec 2026, his ruling 2j)."""
    from research.lab import rule_scan

    monkeypatch.setattr(locks, "FREEZE_RECORD", _freeze_record(tmp_path, recorded))
    with pytest.raises(locks.Locked) as refused:
        locks.freeze_for("new_feature", "2024-06")

    assert "the freeze's recorded place" in str(refused.value)
    log = tmp_path / "copy" / "research" / "workstreams" / "ws_06" / "LOG.md"
    log.parent.mkdir(parents=True)
    log.write_text(str(refused.value), encoding="utf-8")
    assert rule_scan.names_the_freeze(tmp_path / "copy") == []


def test_lockbox_mode_does_not_open_the_other_lock(tmp_path):
    registry = _registry(tmp_path, "not run")

    with pytest.raises(locks.Locked, match="WS00-H2016"):
        locks.check_entry(BEFORE, universe="sp500", purpose="lockbox", registry=registry)


def test_a_purpose_or_universe_the_lab_does_not_know_is_an_error(tmp_path):
    registry = _registry(tmp_path, "not run")

    with pytest.raises(ValueError, match="purpose"):
        locks.check_entry(ON, universe="sp500", purpose="just looking", registry=registry)
    with pytest.raises(ValueError, match="universe"):
        locks.check_entry(ON, universe="nasdaq", purpose="existing_score", registry=registry)


def test_a_registry_that_has_not_changed_is_parsed_once_and_a_changed_one_is_read_again(tmp_path, monkeypatch):
    """The lock is checked for every return. The registry took 0.064 s to parse on 10 Dec 2026, and the one run of
    WS00-H2016 asks for about 350,000 returns: hours of parsing a file that does not change. A file that has changed is
    still read again at once, so the lock says what the registry says."""
    registry = _registry(tmp_path, "not run")
    parsed = []
    real = yaml.safe_load
    monkeypatch.setattr(locks.yaml, "safe_load", lambda text: parsed.append(1) or real(text))

    assert [locks.h2016_recorded(registry) for _ in range(50)] == [False] * 50
    assert len(parsed) == 1
    for _ in range(50):
        locks.check_entry(date(2016, 2, 1), universe="sp400", purpose="h2016", registry=registry)
    assert len(parsed) == 1

    _registry(tmp_path, "S&P 500: IC +0.0100 (t 0.50), 55 months")              # the result is recorded: the file changes
    assert locks.h2016_recorded(registry) is True and len(parsed) == 2
    with pytest.raises(locks.Locked, match="once"):
        locks.check_entry(date(2016, 2, 1), universe="sp400", purpose="h2016", registry=registry)

    registry.unlink()                                                           # a registry that is gone means locked, whatever was read before
    assert locks.h2016_recorded(registry) is False
