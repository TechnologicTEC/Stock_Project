"""
The monthly second copy as a Windows scheduled task
(scripts/setup_snapshot_copy_task.py).

The owner's rules (3 Dec 2026): a scheduled task on the PC, with "run as soon as
possible after a missed start", writing a log file.

No test here touches the real Task Scheduler. The stand-in for `schtasks`
keeps what it is given and prints it back the way the real one was seen to
(3 Dec 2026): `/Query /XML` prints the definition starting with
`<?xml version="1.0" encoding="UTF-16"?>`, and a task that does not exist gives
"ERROR: The system cannot find the file specified." with a failing exit code.
"""
from __future__ import annotations

import importlib.util
import pathlib
import xml.etree.ElementTree as ET

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
NS = {"t": "http://schemas.microsoft.com/windows/2004/02/mit/task"}

PYTHON = "C:/Py311/python.exe"
REPO = "C:/Work/R&D/Stock_Project"          # an ampersand must not break the definition
COPY_TO = "C:/Users/someone/OneDrive/Stock_Project_snapshots"
LOG = "C:/Users/someone/OneDrive/Stock_Project_snapshot_copy_log.txt"


@pytest.fixture
def setup():
    spec = importlib.util.spec_from_file_location("setup_snapshot_copy_task_mod",
                                                  ROOT / "scripts" / "setup_snapshot_copy_task.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _definition(setup) -> ET.Element:
    return ET.fromstring(setup.task_xml(python=PYTHON, repo=REPO, copy_to=COPY_TO, log=LOG))


def test_the_task_catches_up_after_a_missed_start(setup):
    assert _definition(setup).findtext("t:Settings/t:StartWhenAvailable", namespaces=NS) == "true"


def test_the_task_runs_on_the_first_of_every_month(setup):
    schedule = _definition(setup).find("t:Triggers/t:CalendarTrigger/t:ScheduleByMonth", NS)
    assert [day.text for day in schedule.findall("t:DaysOfMonth/t:Day", NS)] == ["1"]
    assert len(schedule.find("t:Months", NS)) == 12


def test_the_task_runs_the_copy_from_the_repo_and_tells_it_where_to_log(setup):
    action = _definition(setup).find("t:Actions/t:Exec", NS)
    assert action.findtext("t:Command", namespaces=NS) == PYTHON
    assert action.findtext("t:WorkingDirectory", namespaces=NS) == REPO
    assert action.findtext("t:Arguments", namespaces=NS) == (
        f'scripts/mirror_snapshots.py --to "{COPY_TO}" --log "{LOG}"')


def test_the_task_runs_as_the_signed_in_user_with_no_extra_rights_and_holds_no_secret(setup):
    xml = setup.task_xml(python=PYTHON, repo=REPO, copy_to=COPY_TO, log=LOG)
    principal = ET.fromstring(xml).find("t:Principals/t:Principal", NS)
    assert principal.findtext("t:LogonType", namespaces=NS) == "InteractiveToken"
    assert principal.findtext("t:RunLevel", namespaces=NS) == "LeastPrivilege"
    assert "TOKEN" not in xml.upper().replace("INTERACTIVETOKEN", "") and "hf_" not in xml


class FakeSchtasks:
    """Keeps the definition it is asked to create and prints it back on a query."""

    def __init__(self, *, keeps=lambda xml: xml, create_fails: str | None = None) -> None:
        self.calls: list[list[str]] = []
        self.stored: dict[str, str] = {}
        self.keeps, self.create_fails = keeps, create_fails

    def __call__(self, command: list[str]) -> tuple[int, str]:
        self.calls.append(command)
        assert command[0] == "schtasks"
        name = command[command.index("/TN") + 1]
        if "/Create" in command:
            if self.create_fails:
                return 1, self.create_fails
            given = pathlib.Path(command[command.index("/XML") + 1]).read_text(encoding="utf-16")
            self.stored[name] = self.keeps(given)
            return 0, f'SUCCESS: The scheduled task "{name}" has successfully been created.'
        if "/Query" in command:
            if name not in self.stored:
                return 1, "ERROR: The system cannot find the file specified."
            return 0, self.stored[name]
        if "/Delete" in command:
            if self.stored.pop(name, None) is None:
                return 1, "ERROR: The system cannot find the file specified."
            return 0, f'SUCCESS: The scheduled task "{name}" was successfully deleted.'
        raise AssertionError(f"unexpected command: {command}")


ARGS = ["--to", COPY_TO, "--log", LOG]


def test_the_preview_registers_nothing_and_shows_what_it_would(setup, monkeypatch, capsys):
    fake = FakeSchtasks()
    monkeypatch.setattr(setup, "run", fake)
    assert setup.main(ARGS) == 0
    out = capsys.readouterr().out
    assert fake.calls == []
    assert "Nothing was changed" in out and "--apply" in out
    assert COPY_TO in out and LOG in out and "first of each month" in out


def test_apply_registers_the_task_and_reads_it_back(setup, monkeypatch, capsys):
    fake = FakeSchtasks()
    monkeypatch.setattr(setup, "run", fake)
    assert setup.main(ARGS + ["--apply"]) == 0
    stored = ET.fromstring(fake.stored[setup.TASK_NAME])
    assert stored.findtext("t:Settings/t:StartWhenAvailable", namespaces=NS) == "true"
    assert [("/Create" in c, "/Query" in c) for c in fake.calls] == [(True, False), (False, True)]
    assert "read back and matched" in capsys.readouterr().out


def test_apply_fails_loudly_when_windows_did_not_keep_the_catch_up_setting(setup, monkeypatch, capsys):
    fake = FakeSchtasks(keeps=lambda xml: xml.replace("<StartWhenAvailable>true", "<StartWhenAvailable>false"))
    monkeypatch.setattr(setup, "run", fake)
    assert setup.main(ARGS + ["--apply"]) == 1
    assert "TASK NOT SET UP AS ASKED" in capsys.readouterr().out


def test_apply_fails_loudly_when_windows_refuses_the_task(setup, monkeypatch, capsys):
    fake = FakeSchtasks(create_fails="ERROR: Access is denied.")
    monkeypatch.setattr(setup, "run", fake)
    assert setup.main(ARGS + ["--apply"]) == 1
    out = capsys.readouterr().out
    assert "TASK NOT SET UP AS ASKED" in out and "Access is denied" in out


def test_status_reads_the_task_back_without_changing_it(setup, monkeypatch, capsys):
    fake = FakeSchtasks()
    monkeypatch.setattr(setup, "run", fake)
    assert setup.main(ARGS + ["--status"]) == 1                      # not set up yet
    assert "no such task" in capsys.readouterr().out
    assert setup.main(ARGS + ["--apply"]) == 0
    fake.calls.clear()
    assert setup.main(ARGS + ["--status"]) == 0
    assert all("/Query" in c for c in fake.calls)
    assert "catches up after a missed start: yes" in capsys.readouterr().out


def test_remove_deletes_only_this_task(setup, monkeypatch, capsys):
    fake = FakeSchtasks()
    fake.stored["someone else's task"] = "<Task/>"
    monkeypatch.setattr(setup, "run", fake)
    setup.main(ARGS + ["--apply"])
    assert setup.main(ARGS + ["--remove"]) == 0
    assert list(fake.stored) == ["someone else's task"]


def test_a_failed_run_is_tried_again_an_hour_later_up_to_three_times(setup):
    retry = _definition(setup).find("t:Settings/t:RestartOnFailure", NS)
    assert (retry.findtext("t:Interval", namespaces=NS), retry.findtext("t:Count", namespaces=NS)) == ("PT1H", "3")


def test_the_schedule_starts_on_the_day_it_is_set_up_so_no_earlier_start_counts_as_missed(setup):
    from datetime import date

    xml = setup.task_xml(python=PYTHON, repo=REPO, copy_to=COPY_TO, log=LOG, start_day=date(2026, 12, 4))
    assert ET.fromstring(xml).findtext("t:Triggers/t:CalendarTrigger/t:StartBoundary", namespaces=NS) == "2026-12-04T10:00:00"
