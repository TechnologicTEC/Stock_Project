"""
The engine version the lab is built on (the owner, 4 Dec 2026).

The lab scores names with the engine's own functions, so a result means
nothing without knowing which engine produced it.

- `stamp()` goes into every lab run's result file: the repo commit, the engine
  folder's git tree, the last commit that touched it, and whether the engine
  or the lab's own code has uncommitted changes.
- `PINNED_ENGINE_TREE` is the engine the lab is built against. A run that must
  be on it (the gate checks, the one-time 2016-2021 test) calls `require_pin`.
  Moving the pin is a deliberate edit here, with a line in
  research/CHANGELOG.md.
- The engine's SECTOR CLASSIFICATION must not change while the lab depends on
  it. `engine_sector_snapshot.json` holds it as it was on the pin: the keyword
  lists in their order, the default bucket, and the bucket of every Finnhub
  industry word in the saved profiles. `stamp()` refuses to run if it has
  changed, and a test in tests/research fails.

Why the classification is frozen: it has a known quirk. Every Finnhub
"Biotechnology" company is filed under "Technology / Software", because
"technology" sits inside "biotechnology" and that bucket is checked first (20
of 1,154 names on 4 Dec 2026). WS00-H2016 is registered on the score WITH the
quirk, so the two periods can be read side by side. The fix is on the
production list and is made only after that test's result is recorded.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SNAPSHOT = Path(__file__).resolve().parent / "engine_sector_snapshot.json"

# `git rev-parse HEAD:engine` on 23 Dec 2026. Last commit touching engine/: 953466b.
# MOVED ON 23 DEC 2026 ON THE OWNER'S WORD, from a438fc0a (22 Dec 2026). Only comments
# changed. Its evidence: the 2021-26 baseline run at 953466b, every figure as on the old
# one (phase_2/results/engine_words_23_dec_compare.json), and the engine's files parsed
# before and after, no code moved (phase_2/results/names_23_dec_results_compare.json).
# MOVED ON 22 DEC 2026 ON THE OWNER'S WORD, from 0a0be478 (4 Dec 2026, last commit
# ebebe0e). Its evidence: the 2021-26 baseline run at 21aac71 on this engine, every
# figure as on the old one (audit2/results/gate1_compare.json), and a search that the
# lab reaches none of the code that changed (audit2/results/engine_change_reach_links.json).
# IT MOVES ONLY ON HIS WORD. When a change to engine/ reaches `main`, the lead runs
# the baseline and compares it first. No workstream moves it.
PINNED_ENGINE_TREE = "975364f597707249bfc24e90b3e765cb16a8a561"


class EngineChanged(RuntimeError):
    """The engine is not the one the lab is pinned to or was built on."""


def _git(*args: str) -> str:
    try:
        done = subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise RuntimeError(f"cannot read the engine's version from git ({' '.join(args)}): {exc}. "
                           "A lab run that cannot name its engine does not run.") from exc
    return done.stdout.strip()


# --- the sector classification --------------------------------------------------------

def live_classification(industries) -> dict:
    """The engine's sector classification as it is now, for `industries`."""
    from engine import screener

    return {
        "default": screener.DEFAULT_SECTOR_BUCKET,
        "keywords": [[bucket, list(words)] for bucket, words in screener.SECTOR_KEYWORDS.items()],
        "industries": {name: screener.classify_sector_bucket(name) for name in sorted(industries)},
    }


def load_snapshot() -> dict:
    return json.loads(SNAPSHOT.read_text(encoding="utf-8"))


def sector_classification_changes() -> list[str]:
    """One line per difference between the engine now and the snapshot. Empty
    when nothing has changed."""
    was = load_snapshot()
    now = live_classification(was["industries"])
    changes = []
    if now["default"] != was["default"]:
        changes.append(f"the default bucket was {was['default']!r} and is now {now['default']!r}")
    if now["keywords"] != was["keywords"]:
        changes.append("the keyword lists, or the order the buckets are checked in, have changed")
    for name, bucket in was["industries"].items():
        if now["industries"][name] != bucket:
            changes.append(f"{name!r} was filed under {bucket!r} and is now under {now['industries'][name]!r}")
    return changes


def check_sector_classification() -> None:
    changes = sector_classification_changes()
    if changes:
        raise EngineChanged(
            "The engine's sector classification has changed while the lab depends on it: "
            + "; ".join(changes[:8]) + (f"; and {len(changes) - 8} more" if len(changes) > 8 else "")
            + ". It must not change until WS00-H2016's result is recorded.")


# --- the stamp every run carries ------------------------------------------------------

def stamp() -> dict:
    """What a lab run records about the engine it ran on. Raises EngineChanged
    if the sector classification has changed."""
    check_sector_classification()
    tree = _git("rev-parse", "HEAD:engine")
    dirty = bool(_git("status", "--porcelain", "--", "engine"))
    return {
        "repo_commit": _git("rev-parse", "HEAD"),
        "engine_tree": tree,
        "engine_last_commit": _git("log", "-1", "--format=%H", "--", "engine"),
        "engine_uncommitted_changes": dirty,
        # The lab's own code: a result made from uncommitted lab code says so.
        "lab_uncommitted_changes": bool(_git("status", "--porcelain", "--", "research/lab", "research/lab0")),
        "pinned_engine_tree": PINNED_ENGINE_TREE,
        "on_pinned_engine": tree == PINNED_ENGINE_TREE and not dirty,
        "sector_classification": "unchanged",
    }


def pin_problems(run_stamp: dict) -> list[str]:
    problems = []
    if run_stamp["engine_tree"] != run_stamp["pinned_engine_tree"]:
        problems.append(f"the engine folder is {run_stamp['engine_tree'][:12]}, not the pinned "
                        f"{run_stamp['pinned_engine_tree'][:12]}")
    if run_stamp["engine_uncommitted_changes"]:
        problems.append("the engine folder has uncommitted changes")
    return problems


def require_pin(run_stamp: dict | None = None) -> dict:
    """The stamp, or EngineChanged if the run is not on the pinned engine."""
    run_stamp = run_stamp if run_stamp is not None else stamp()
    problems = pin_problems(run_stamp)
    if problems:
        raise EngineChanged("This run must be on the pinned engine: " + "; ".join(problems) + ".")
    return run_stamp
