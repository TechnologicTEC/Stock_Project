"""
Which research tests the pre-commit hook runs for the commit being made
(the owner, 23 Dec 2026, his ruling 16b on WS-06's places): "A commit that changes
only run files, registry results or notes runs a short set in the hook: the
registry check, the scans, the clock and the words. Any code change, and the
last commit of a session, runs all of it."

THE SHORT SET (`SHORT`) runs only where every file of the commit is one of:
  a run file       a .json or .md ADDED to research/workstreams/ws_XX/results/.
                   One that is changed, renamed or deleted runs everything
  a registry       research/registry/ws_XX.yaml, changed, where only entries'
  result           status, result and report_path differ. A new entry, or any
                   other field, runs everything
  a note           a .md of a workstream's own folder (its LOG.md, its notes on
                   papers), of research/literature/, research/requests/ or
                   research/findings/, and the lead's LOG.md and CHANGELOG.md
Everything else is "any code change": the lab, the features, the tests, every
script and table, the lead's registry files, and the documents a session works
by (RULES.md, PROGRAM.md, the skill).

THE LAST COMMIT OF A SESSION is the one that holds a hand-over (any
HANDOFF.md): a session writes it once, at its end. It runs everything. So does
any commit made with RESEARCH_HOOK=all.

IN ANY DOUBT, EVERYTHING: nothing staged, a first commit, a merge being
finished, a file git cannot show, an error of any kind.

The hook runs this file by its path, before it clears git's own variables
(with `git commit -a` or a path, the files of the commit are in the index
those name), and hands pytest what it prints. It imports nothing of the lab.
What a short run leaves out is run by the session's last commit, and by GitHub
on every pull request.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys

ALL = "tests/research"
SHORT = ("tests/research/test_lab_registry.py", "tests/research/test_lab_rule_scan.py", "tests/research/test_lab_script_scan.py",
         "tests/research/test_lab_clock_check.py", "tests/research/test_the_words.py", "tests/research/test_evaluate_factor_skill.py")
RUN_FILE = re.compile(r"research/workstreams/ws_\d{2}/results/[^/]+\.(json|md)")
REGISTRY_FILE = re.compile(r"research/registry/ws_\d{2}\.yaml")
NOTE = re.compile(r"research/(workstreams/ws_\d{2}/(?!results/).+|literature/.+|requests/.+|findings/.+|LOG|CHANGELOG)\.md")
HAND_OVER = "HANDOFF.md"
RESULT_FIELDS = ("status", "result", "report_path")


def _without_results(text: str):
    """A registry file as read, with the fields a result is recorded in taken out of every entry."""
    import yaml

    data = yaml.safe_load(text)
    if not isinstance(data, dict):
        raise ValueError("not a registry file")
    return {block: [{key: value for key, value in entry.items() if key not in RESULT_FIELDS} if isinstance(entry, dict) else entry
                    for entry in found] if isinstance(found, list) else found for block, found in data.items()}


def only_results_differ(before: str | None, after: str | None) -> bool:
    """Whether two versions of a workstream's registry file differ in entries' results alone. False where either is not
    there or cannot be read."""
    if not before or not after:
        return False
    try:
        return repr(_without_results(before)) == repr(_without_results(after))       # repr: 1 is not True, and 1 is not 1.0
    except Exception:  # noqa: BLE001 - in any doubt, everything is run
        return False


def why_all(changes: list, before, after) -> str | None:
    """Why the commit runs every research test; None where the short set is enough.

    changes          [(git's letter for the change, the path)] of the commit's files
    before, after    path -> the file's text in the last commit, and in this one (None: not there)"""
    if not changes:
        return "nothing is staged to judge by"
    for letter, path in changes:
        if path.rsplit("/", 1)[-1] == HAND_OVER:
            return f"{path} is a hand-over: the last commit of a session"
        if RUN_FILE.fullmatch(path):
            if letter != "A":
                return f"{path} is a run's file, and it is changed or gone, not added"
        elif REGISTRY_FILE.fullmatch(path):
            if letter != "M" or not only_results_differ(before(path), after(path)):
                return f"{path} changes more than entries' results"
        elif not NOTE.fullmatch(path) or letter not in ("A", "M"):
            return f"{path} is not a run file, a registry result or a note"
    return None


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, check=True).stdout.decode("utf-8")


def _shown(where: str):
    def text(path: str) -> str | None:
        got = subprocess.run(["git", "show", f"{where}:{path}"], capture_output=True)
        return got.stdout.decode("utf-8") if got.returncode == 0 else None

    return text


def _asked_of_git() -> str | None:
    """`why_all` for the commit being made in the current folder's repository."""
    if os.environ.get("RESEARCH_HOOK", "").strip().lower() == "all":
        return "RESEARCH_HOOK=all"
    if subprocess.run(["git", "rev-parse", "-q", "--verify", "HEAD"], capture_output=True).returncode != 0:
        return "no commit yet to compare with"
    if subprocess.run(["git", "rev-parse", "-q", "--verify", "MERGE_HEAD"], capture_output=True).returncode == 0:
        return "a merge is being finished"
    parts = _git("diff", "--cached", "--name-status", "--no-renames", "-z", "HEAD").split("\0")[:-1]
    return why_all(list(zip(parts[::2], parts[1::2])), _shown("HEAD"), _shown(""))


def main() -> int:
    """Prints the paths for pytest, and on the error stream why."""
    try:
        why = _asked_of_git()
    except Exception as exc:  # noqa: BLE001 - in any doubt, everything is run
        why = f"the commit could not be judged ({type(exc).__name__})"
    print("the short set: only run files, registry results or notes" if why is None else f"every research test: {why}", file=sys.stderr)
    print(" ".join(SHORT) if why is None else ALL)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
