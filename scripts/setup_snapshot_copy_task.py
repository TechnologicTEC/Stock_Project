"""
Set up the monthly second copy of the snapshots as a Windows scheduled task.

The task runs scripts/mirror_snapshots.py on the first of each month, as the
signed-in user, with no extra rights. If the PC was off or asleep at that time,
Windows runs it as soon as it can afterwards ("run task as soon as possible
after a scheduled start is missed"). Each run adds one dated line to a log
file. If a run fails, Windows tries it again an hour later, up to three times.

The task holds no secret. The copy script reads SNAPSHOT_DATASET and
HF_SNAPSHOT_READ_TOKEN from the PC's .env file.

    python scripts/setup_snapshot_copy_task.py --to <folder>             # preview: changes nothing
    python scripts/setup_snapshot_copy_task.py --to <folder> --apply     # create or replace the task, then read it back
    python scripts/setup_snapshot_copy_task.py --to <folder> --status    # read the task back
    python scripts/setup_snapshot_copy_task.py --to <folder> --remove    # delete the task

Exit code: 0 when the task is as asked (or the preview was shown), 1 when it is
not.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

TASK_NAME = "Stock_Project snapshot copy"
START_TIME = "10:00:00"          # this PC's local time
NS = {"t": "http://schemas.microsoft.com/windows/2004/02/mit/task"}
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December")


def task_xml(*, python: str, repo: str, copy_to: str, log: str, start_day: date | None = None) -> str:
    """The task's definition, in the form Windows imports."""
    start_day = start_day or date.today()
    arguments = f'scripts/mirror_snapshots.py --to "{copy_to}" --log "{log}"'
    months = "".join(f"<{month} />" for month in MONTHS)
    return f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Description>Copies the Stock_Project snapshot dataset to a second place once a month and checks every file. Set up by scripts/setup_snapshot_copy_task.py.</Description>
  </RegistrationInfo>
  <Triggers>
    <CalendarTrigger>
      <StartBoundary>{start_day.isoformat()}T{START_TIME}</StartBoundary>
      <Enabled>true</Enabled>
      <ScheduleByMonth>
        <DaysOfMonth>
          <Day>1</Day>
        </DaysOfMonth>
        <Months>{months}</Months>
      </ScheduleByMonth>
    </CalendarTrigger>
  </Triggers>
  <Principals>
    <Principal id="Author">
      <LogonType>InteractiveToken</LogonType>
      <RunLevel>LeastPrivilege</RunLevel>
    </Principal>
  </Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RestartOnFailure>
      <Interval>PT1H</Interval>
      <Count>3</Count>
    </RestartOnFailure>
    <ExecutionTimeLimit>PT1H</ExecutionTimeLimit>
    <Enabled>true</Enabled>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>{escape(python)}</Command>
      <Arguments>{escape(arguments)}</Arguments>
      <WorkingDirectory>{escape(repo)}</WorkingDirectory>
    </Exec>
  </Actions>
</Task>
"""


def run(command: list[str]) -> tuple[int, str]:
    """Run one command; (exit code, what it printed)."""
    try:
        done = subprocess.run(command, capture_output=True, text=True, errors="replace")
    except FileNotFoundError:
        return 1, f"{command[0]} was not found. This needs Windows."
    return done.returncode, ((done.stdout or "") + (done.stderr or "")).strip()


def _facts(xml: str) -> dict:
    """The parts of a definition this script cares about."""
    root = ET.fromstring(xml)
    action = root.find("t:Actions/t:Exec", NS)

    def text(node, path):
        return (node.findtext(path, namespaces=NS) or "").strip() if node is not None else ""

    return {
        "catches up after a missed start": text(root, "t:Settings/t:StartWhenAvailable") == "true",
        "days of the month": [d.text for d in root.findall("t:Triggers/t:CalendarTrigger/t:ScheduleByMonth/t:DaysOfMonth/t:Day", NS)],
        "command": text(action, "t:Command"),
        "arguments": text(action, "t:Arguments"),
        "folder it runs in": text(action, "t:WorkingDirectory"),
    }


def _read_back() -> tuple[dict | None, str]:
    code, out = run(["schtasks", "/Query", "/TN", TASK_NAME, "/XML"])
    if code != 0:
        return None, out
    try:
        return _facts(out[out.index("<?xml"):] if "<?xml" in out else out), out
    except ET.ParseError as exc:
        return None, f"the task's definition could not be read: {exc}"


def _show(facts: dict) -> None:
    for name, value in facts.items():
        if isinstance(value, bool):
            value = "yes" if value else "NO"
        print(f"  {name}: {value}", flush=True)


def _differences(wanted: dict, found: dict) -> list[str]:
    return [f"{name}: asked for {wanted[name]!r}, Windows has {found.get(name)!r}"
            for name in wanted if found.get(name) != wanted[name]]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Set up the monthly second copy as a Windows scheduled task.")
    parser.add_argument("--to", required=True, help="the folder that holds the second copy")
    parser.add_argument("--log", help="the log file (default: Stock_Project_snapshot_copy_log.txt beside that folder)")
    parser.add_argument("--python", default=sys.executable, help="the Python the task runs (default: this one)")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--apply", action="store_true", help="create or replace the task")
    action.add_argument("--status", action="store_true", help="read the task back")
    action.add_argument("--remove", action="store_true", help="delete the task")
    args = parser.parse_args(argv)

    repo = str(Path(__file__).resolve().parents[1])
    log = args.log or str(Path(args.to).parent / "Stock_Project_snapshot_copy_log.txt")
    xml = task_xml(python=args.python, repo=repo, copy_to=args.to, log=log)
    wanted = _facts(xml)

    if args.remove:
        code, out = run(["schtasks", "/Delete", "/TN", TASK_NAME, "/F"])
        print(out, flush=True)
        return 0 if code == 0 else 1

    if args.status:
        found, out = _read_back()
        if found is None:
            print(f'There is no such task as "{TASK_NAME}", or it could not be read: {out}', flush=True)
            return 1
        print(f'Task "{TASK_NAME}", as Windows has it:', flush=True)
        _show(found)
        differences = _differences(wanted, found)
        for line in differences:
            print(f"  DIFFERENT {line}", flush=True)
        print(f"Its log: {log}", flush=True)
        return 1 if differences else 0

    if not args.apply:
        print(f'Would create the task "{TASK_NAME}": the first of each month at {START_TIME[:5]} on this PC\'s clock.',
              flush=True)
        _show(wanted)
        print(f"  copy goes to: {args.to}", flush=True)
        print(f"  log file: {log}", flush=True)
        print("Nothing was changed. Run again with --apply to create it.", flush=True)
        return 0

    with tempfile.TemporaryDirectory() as folder:
        definition = Path(folder) / "task.xml"
        definition.write_text(xml, encoding="utf-16")
        code, out = run(["schtasks", "/Create", "/TN", TASK_NAME, "/XML", str(definition), "/F"])
    if code != 0:
        print(f"TASK NOT SET UP AS ASKED: Windows refused it: {out}", flush=True)
        return 1
    found, out = _read_back()
    if found is None:
        print(f"TASK NOT SET UP AS ASKED: it could not be read back: {out}", flush=True)
        return 1
    differences = _differences(wanted, found)
    if differences:
        print("TASK NOT SET UP AS ASKED: " + "; ".join(differences), flush=True)
        return 1
    print(f'Task "{TASK_NAME}" created, read back and matched:', flush=True)
    _show(found)
    print(f"  log file: {log}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
