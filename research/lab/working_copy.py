"""
A run that must be traceable to one commit refuses an unclean working copy
(the owner, 10 Dec 2026, of the WS00-H2016 run: "The script refuses to run with an
unclean working copy, and writes the commit hash into its result. Tag that
commit locally (research/ws00-h2016-run); the tag is never pushed.").

  changes        what git shows as changed, staged or untracked. Ignored files
                 (the scratch database, caches) are not in it.
  require_clean  the commit the working copy stands on, or an error that names
                 what is changed, and says to commit a run's own files and never
                 to delete them. A run writes that commit into its result.
  changed_since  the files that differ between an earlier commit and this
                 one. With records=False, only those that are NOT a record or
                 a result: the second stage of a run in two stages uses it to
                 refuse if any code or table moved after the first.
  is_a_record    a record (a .md file under research/, the registry) or a
                 result file (a .json under a results/ folder of
                 research/workstreams).
  tag_commit     the commit a local tag points at, or None: a run checks that
                 its tag is on the commit it ran from.

git is asked; nothing is changed, staged or committed here.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from research.lab import registry

REPO = Path(__file__).resolve().parents[2]


class UncleanWorkingCopy(RuntimeError):
    """The working copy holds a change or an untracked file. Nothing was run."""


def _git(repo, *args: str) -> str:
    """What git prints, asked about `repo` in the registry's git environment: without git's own variables that name
    another repository (the owner, 20 Dec 2026, his ruling 2j on report 01c: "the clean check uses the registry's git
    environment"). Until then GIT_DIR pointed at a clean repository made an unclean working copy read as clean."""
    try:
        done = subprocess.run(["git", *args], cwd=repo or REPO, capture_output=True, text=True, check=True, env=registry.git_env())
    except (OSError, subprocess.CalledProcessError) as exc:
        detail = getattr(exc, "stderr", "") or ""
        raise RuntimeError(f"cannot ask git ({' '.join(args)}): {exc}. {detail.strip()}") from None
    return done.stdout


def changes(repo=None) -> list[str]:
    """Every line of `git status --porcelain`: changed, staged and untracked files. [] for a clean working copy."""
    return [line for line in _git(repo, "status", "--porcelain").splitlines() if line.strip()]


# A RUN'S OWN FILES (the owner, 22 Dec 2026, finishing his ruling 2a on report 01c): "When a run's own files are what make the
# working copy unclean, the refusal says so, and says to commit them and never to delete, clean, stash or check them out."
# They are what research.lab.harness writes for a new feature's run: its record, its report as .json and .md, and since 24 Dec
# 2026 its noise features' t values (research.lab.noise_file). A record
# counts as a run whether or not it is kept, so taking it away gains nothing and loses the run's only trace.
_A_RUNS_FILE = re.compile(r"research/workstreams/[^/]+/results/(?:WS|P)\d+-[^/]+_(?:sp500|sp400)(?:_record\d+|_noise\d+|_run\d+)?\.(?:json|md)")


def a_runs_new_files(repo=None) -> list[str]:
    """The files a run of the harness wrote that git does not hold yet, untracked or staged, each by its own path (git
    names a folder it holds nothing of by the folder alone unless asked). One that git holds and that was changed or
    deleted since is not here: committing that would keep the change, not the run's file."""
    found = []
    for line in _git(repo, "status", "--porcelain", "--untracked-files=all").splitlines():
        path = line[3:].split(" -> ")[-1].strip().strip('"')
        if line[:1] in ("?", "A", "R") and "D" not in line[:2] and _A_RUNS_FILE.fullmatch(path):
            found.append(path)
    return found


def require_clean(repo=None) -> str:
    """The full hash of the commit the working copy stands on. An UncleanWorkingCopy error, naming what git
    shows, if anything is changed, staged or untracked; with the files of a run among it, what to do with them."""
    found = changes(repo)
    if found:
        shown = "; ".join(found[:10]) + (f"; and {len(found) - 10} more" if len(found) > 10 else "")
        runs = a_runs_new_files(repo)
        what_to_do = "" if not runs else (
            f" {len(runs)} file(s) here were written by a run of the harness: {', '.join(runs)}. They are that run's record and report: commit "
            "them; never delete, clean, stash or check them out (the owner, 22 Dec 2026). The run counts whether or not they are kept.")
        raise UncleanWorkingCopy(f"the working copy is not clean ({len(found)} line(s) of git status): {shown}. Commit first; nothing is run."
                                 + what_to_do)
    return _git(repo, "rev-parse", "HEAD").strip()


def tag_commit(tag: str, repo=None) -> str | None:
    """The full hash of the commit a local tag points at, or None where there is no such tag."""
    try:
        done = subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}^{{commit}}"], cwd=repo or REPO,
                              capture_output=True, text=True)
    except OSError as exc:
        raise RuntimeError(f"cannot ask git for the tag {tag}: {exc}") from None
    found = done.stdout.strip()
    return found if done.returncode == 0 and found else None


def is_a_record(path: str) -> bool:
    """Whether a file of the repository is a record or a result, not code and not a table: a .md file under
    research/, a file of research/registry/, or a .json in a results/ folder under research/workstreams/."""
    path = path.replace("\\", "/")
    if path.startswith("research/registry/"):
        return True
    if path.startswith("research/") and path.endswith(".md"):
        return True
    return path.startswith("research/workstreams/") and "/results/" in path and path.endswith(".json")


def changed_since(commit: str, repo=None, *, records: bool = True) -> list[str]:
    """The files that differ between `commit` and the commit the working copy stands on, sorted.

    records   False: leave out the records and the results (is_a_record), so that what is left is code and
              tables. A commit git does not know is an error, never "nothing changed"."""
    found = sorted(line.strip().replace("\\", "/") for line in _git(repo, "diff", "--name-only", commit, "HEAD").splitlines() if line.strip())
    return found if records else [path for path in found if not is_a_record(path)]
