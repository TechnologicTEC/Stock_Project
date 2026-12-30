"""
Which research tests the pre-commit hook runs for the commit being made
(the owner, 23 Dec 2026, his ruling 16b on WS-06's places): "A commit that changes
only run files, registry results or notes runs a short set in the hook: the
registry check, the scans, the clock and the words. Any code change, and the
last commit of a session, runs all of it."

THE SHORT SET (`SHORT`) runs only where every file of the commit is one of:
  a run file       a .json or .md ADDED to research/workstreams/ws_XX/results/,
                   or to a red team's research/reviews/ws_XX/results/ (the
                   owner, 25 Dec 2026). One that is changed, renamed or
                   deleted runs everything, and so does any code there
  a registry       research/registry/ws_XX.yaml, changed, where only entries'
  result           status, result and report_path differ. A new entry, or any
                   other field, runs everything
  a note           a .md of a workstream's own folder (its LOG.md, its notes on
                   papers), of research/literature/, research/requests/ or
                   research/findings/, and the lead's LOG.md and CHANGELOG.md
Everything else is "any code change": the lab, the features, the tests, every
script and table, the lead's registry files, and the documents a session works
by (RULES.md, PROGRAM.md, the skill).

A FINDINGS REPORT'S OWN TESTS, tests/research/ws_XX/test_findings.py, run with
the short set where the commit touches a file of that workstream (the owner, 24
Dec 2026: "The short set runs a findings report's own tests when the report or
its words change"). Any file of it, and not the report and findings_words.md
alone: the report copies its words from the workstream's notes on papers and its
figures from its results and its registry entries, so any of them can break it.

THE LAST COMMIT OF A SESSION is the one that holds a hand-over (any
HANDOFF.md): a session writes it once, at its end. It runs everything.

A CLOSED WORKSTREAM'S TESTS (`CLOSED`: its tests/research/ws_XX/) are left out of
"everything" unless the commit touches what they can read (the owner, 24 Dec 2026:
they "run only when its own files, the lab, the engine, the shared test files or
the requirements change"):
  its own files    any path that names the workstream (`workstream_of`)
  the lab          research/lab/ and research/lab0/, less another workstream's
                   features
  the engine       engine/, and db/, which the engine stands on
  shared tests     tests/conftest.py and tests/research/, less another
                   workstream's folder; pytest.ini
  requirements     the three files
  the protocol     research/PROGRAM.md, which a findings report quotes
GitHub runs them all on every pull request. A workstream joins CLOSED when its
findings report is on `main` and every entry has its result; a test holds it to
that.

IN ANY DOUBT, EVERYTHING, a closed workstream's tests too: RESEARCH_HOOK=all,
nothing staged, a first commit, a merge being finished, a file git cannot show,
an error of any kind.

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
RUN_FILE = re.compile(r"research/(workstreams|reviews)/ws_\d{2}/results/[^/]+\.(json|md)")
REGISTRY_FILE = re.compile(r"research/registry/ws_\d{2}\.yaml")
NOTE = re.compile(r"research/(workstreams/ws_\d{2}/(?!results/).+|literature/.+|requests/.+|findings/.+|LOG|CHANGELOG)\.md")
HAND_OVER = "HANDOFF.md"
RESULT_FIELDS = ("status", "result", "report_path")
# The workstreams that are closed: their tests are left out where a commit touches nothing they can read.
CLOSED = ("ws_06", "ws_02", "ws_18")
# What else a closed workstream's tests import or open: another workstream (any file of it), or a file. A change there runs its tests as well. A test follows the
# imports and says what is missing here. The files WS-18's tests open and do not import were measured on 30 Dec 2026, with Python's own audit hook.
READS_TOO = {"ws_02": ("ws_06", "research/reviews/__init__.py", "research/workstreams/phase_2/filed_figures_make.py", "research/workstreams/phase_2/filings_coverage.py"),
             "ws_18": ("ws_06", "ws_02", "research/reviews/__init__.py", "research/workstreams/phase_2/filed_figures_make.py", "research/workstreams/phase_2/filings_coverage.py",
                       "research/workstreams/phase_2/market_caps_filings.py", "research/workstreams/phase_2/returns_filings.py", "research/workstreams/phase_2/returns_b_filings.py",
                       "research/workstreams/phase_2/returns_cc_calls.py", "research/LOG.md", "research/literature/ws-01-valuation.md", "research/literature/ws-07-capital.md", "research/plans/next-workstream.md",
                       "research/reports/02b-filed-figures.md", "research/reports/02c-market-caps.md", "research/reports/02d-returns.md",
                       "research/workstreams/phase_2/next_workstream_ideas.csv", "research/workstreams/phase_2/results/returns_baseline_compare.json",
                       "research/workstreams/ws-00/results/factor_tables.json")}
# A path of one workstream's own, wherever PROGRAM.md Section 9 lets it, its red team or the lead write for it.
OF_A_WORKSTREAM = re.compile(r"(?:research/(?:lab/features|workstreams|registry|findings|reviews|requests|literature)|tests/research)/ws[_-](\d{2})(?!\d)")
READ_BY_ALL = ("research/lab/", "research/lab0/", "engine/", "db/", "tests/research/", "research/__init__.py", "tests/__init__.py", "tests/conftest.py",
               "pytest.ini", "requirements.txt", "requirements-dev.txt", "research/requirements.txt", "research/PROGRAM.md")


def workstream_of(path: str) -> str | None:
    """The workstream whose own file this is ("ws_06"); None for any other file."""
    found = OF_A_WORKSTREAM.match(path)
    return f"ws_{found.group(1)}" if found else None


def can_be_read_by(folder: str, path: str) -> bool:
    """Whether a workstream's tests can read this file: its own, or one that every workstream's tests stand on."""
    whose, too = workstream_of(path), READS_TOO.get(folder, ())
    return path in too or (whose in (folder, *too) if whose else path.startswith(READ_BY_ALL))


def findings_tests(changes: list, there) -> list[str]:
    """The findings report's own tests of every workstream a commit touches a file of, where it has them."""
    touched = sorted({whose for _, path in changes if (whose := workstream_of(path))})
    return [path for path in (f"{ALL}/{whose}/test_findings.py" for whose in touched) if there(path)]


def picked(changes: list, before, after, there) -> tuple[str | None, list[str]]:
    """(why every research test is run, or None for the short set; what pytest is handed). `changes`, `before` and `after` are
    `why_all`'s; there: path -> whether the working copy has the file."""
    why = why_all(changes, before, after)
    if why is None:
        return None, [*SHORT, *findings_tests(changes, there)]
    left_out = [folder for folder in CLOSED if changes and not any(can_be_read_by(folder, path) for _, path in changes)]
    return why, [ALL, *(f"--ignore={ALL}/{folder}" for folder in left_out)]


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


def _asked_of_git() -> tuple[str | None, list[str]]:
    """`picked` for the commit being made in the current folder's repository."""
    if os.environ.get("RESEARCH_HOOK", "").strip().lower() == "all":
        return "RESEARCH_HOOK=all", [ALL]
    if subprocess.run(["git", "rev-parse", "-q", "--verify", "HEAD"], capture_output=True).returncode != 0:
        return "no commit yet to compare with", [ALL]
    if subprocess.run(["git", "rev-parse", "-q", "--verify", "MERGE_HEAD"], capture_output=True).returncode == 0:
        return "a merge is being finished", [ALL]
    parts = _git("diff", "--cached", "--name-status", "--no-renames", "-z", "HEAD").split("\0")[:-1]
    top = _git("rev-parse", "--show-toplevel").strip()
    return picked(list(zip(parts[::2], parts[1::2])), _shown("HEAD"), _shown(""), lambda path: os.path.isfile(os.path.join(top, path)))


def main() -> int:
    """Prints what pytest is handed, and on the error stream why."""
    try:
        why, handed = _asked_of_git()
    except Exception as exc:  # noqa: BLE001 - in any doubt, everything is run
        why, handed = f"the commit could not be judged ({type(exc).__name__})", [ALL]
    if why is None:
        said = "the short set: only run files, registry results or notes" + "".join(f"; with {one}" for one in handed if one not in SHORT)
    else:
        left_out = [one.rsplit("/", 1)[-1] for one in handed if one != ALL]
        said = f"every research test{', less the closed ' + ' and '.join(left_out) if left_out else ''}: {why}"
    print(said, file=sys.stderr)
    print(" ".join(handed))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
