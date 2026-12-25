"""How long the commit hook's whole run takes, by test file and by test, and what else the PC was doing.

THE RUN is the hook's own, as research/lab/pre-commit.sh makes it (tests/research, four workers, no cache), with one
option more, which makes pytest write each test's seconds down. A test's seconds are its set-up, the test itself and its
clearing up, together, and seconds set up once and shared are in the first test that asked for them.

WHAT ELSE WAS RUNNING is measured, not remembered: over the run, the processor seconds every other program used, and
whether another Python ran at its start or its end. No program is named. The machine's own swing shows in two runs of the same commit,
so a before and an after are each run more than once, turn about.

    (from the working copy's top) python -m research.workstreams.phase_2.hook_times <name of the run>

It writes results/hook_times_<name>.json, and never over one that is there.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from research.lab import pull, results

REPO = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "results"
AS_THE_HOOK = ("tests/research", "-q", "-rfE", "-n", "4", "-p", "no:cacheprovider")
SLOWEST = 30


def by_test(xml: str) -> list[tuple[str, str, float]]:
    """[(the test file, the test, its seconds)] of a run, from the file pytest writes (--junitxml)."""
    found = []
    for case in ET.fromstring(xml).iter("testcase"):
        parts = case.get("classname", "").split(".")
        while len(parts) > 1 and not parts[-1].startswith("test_"):              # a test inside a class
            parts.pop()
        found.append(("/".join(parts) + ".py", case.get("name", ""), float(case.get("time") or 0.0)))
    return found


def summed(tests: list[tuple[str, str, float]]) -> dict:
    """The run's work, each file's share of it with the most first, and the slowest tests."""
    work = sum(seconds for _, _, seconds in tests)
    files: dict[str, list[float]] = defaultdict(list)
    for file, _, seconds in tests:
        files[file].append(seconds)
    most_first = sorted(files.items(), key=lambda one: (-sum(one[1]), one[0]))
    return {"work_seconds": round(work, 1), "tests": len(tests),
            "files": [{"file": file, "tests": len(each), "seconds": round(sum(each), 1), "pct_of_the_work": round(100 * sum(each) / work, 1) if work else 0.0}
                      for file, each in most_first],
            "slowest_tests": [{"file": file, "test": test, "seconds": round(seconds, 1)}
                              for file, test, seconds in sorted(tests, key=lambda one: (-one[2], one[0], one[1]))[:SLOWEST]]}


def _processes() -> dict:
    """{(process, when it started): (its name, the processor seconds it has used)}; {} where psutil is not installed."""
    try:
        import psutil
    except ImportError:
        return {}
    found = {}
    for one in psutil.process_iter():
        try:
            if one.pid:                                                          # 0 is the idle time itself
                used = one.cpu_times()
                found[(one.pid, one.create_time())] = (one.name().lower(), used.user + used.system)
        except psutil.Error:
            continue
    return found


def beside(before: dict, after: dict, own: int) -> dict:
    """What the other programs did between two looks. Those that both started and ended between them are not seen."""
    if not before or not after:
        return {"measured": False, "why": "psutil is not installed"}
    used = sum(seconds - before.get(key, ("", 0.0))[1] for key, (_, seconds) in after.items() if key[0] != own)
    pythons = {key for look in (before, after) for key, (name, _) in look.items() if name.startswith(("python", "pytest")) and key[0] != own}
    return {"measured": True, "processor_seconds_of_other_programs": round(max(used, 0.0), 1), "other_pythons_at_the_start_or_the_end": len(pythons)}


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()


def main(name: str) -> int:
    out = OUT / f"hook_times_{name}.json"
    if out.exists():
        raise results.ResultExistsError(f"{out.name} is already there")          # before the minutes are spent
    with pull.no_network(), tempfile.TemporaryDirectory() as folder:
        xml = Path(folder) / "times.xml"
        changed = [line[3:] for line in _git("status", "--porcelain").splitlines()]
        before, started = _processes(), datetime.now().astimezone()
        clock = time.perf_counter()
        ran = subprocess.run([sys.executable, "-m", "pytest", *AS_THE_HOOK, f"--junitxml={xml}"], cwd=REPO, capture_output=True, text=True,
                             encoding="utf-8", errors="replace")
        wall = time.perf_counter() - clock
        after = _processes()
        lines = ran.stdout.strip().splitlines() or [""]
        failed = [line for line in lines if re.match(r"FAILED|ERROR", line)]
        found = {"what_it_is": __doc__.split("\n\n")[0], "run": name, "commit": _git("rev-parse", "HEAD"), "not_committed": changed,
                 "started": started.isoformat(timespec="seconds"), "seconds": round(wall, 1), "pytests_exit": ran.returncode, "pytests_last_line": lines[-1],
                 "failed": failed, "beside_it": beside(before, after, os.getpid()), **summed(by_test(xml.read_text(encoding="utf-8")))}
    results.write_new(out, found)
    print(f"{name}: {found['seconds']} s, {found['work_seconds']} s of work, {found['tests']} tests; {lines[-1]}; beside it: {found['beside_it']}")
    for line in failed:
        print(line)
    for one in found["files"][:12]:
        print(f"{one['seconds']:>7} s {one['pct_of_the_work']:>5}%  {one['tests']:>4}  {one['file']}")
    return ran.returncode


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
