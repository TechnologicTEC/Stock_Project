"""
The two locks. Checked where returns are handed out, so nothing gets round them
by skipping the harness.

1. THE LOCKBOX (PROGRAM.md Section 6.3). A new feature gets no return entered
   in a lockbox month (June 2024 on, until the Phase 3 freeze). There is no
   lockbox run for a new feature yet: the harness refuses one, and Phase 3's
   needs a code change first (the owner, 14 Dec 2026, 6.10; registry ws-00.yaml,
   phase_3_list). The existing score is not restricted: the monthly
   validation has always measured it on those dates.
   For a new feature the freeze is read from the one place Phase 3 records it
   (FREEZE_RECORD); one passed by hand is refused (the owner, 14 Dec 2026).

2. THE PRE-SEPTEMBER-2021 LOCK (the owner, 4 Dec 2026). Discovery (2016-2021) is
   also the period of the one-time test of the existing score, WS00-H2016. So
   nothing gets a return whose holding period starts before 1 September 2021
   until that test has a recorded result. IT HAS ONE SINCE 10 DEC 2026, SO THIS
   LOCK IS LIFTED. The test's own run was the only thing let through, and only
   while no result was recorded: it runs once.
   One exception, in the registry since Phase 0: reproducing the stored S&P 400
   result uses its own window, which starts 28 July 2021.

"Recorded" is read from the registry, research/registry/ws-00.yaml: the `result`
field of WS00-H2016. "not run" means locked. A registry that is missing,
unreadable or has no such entry also means locked. The registry is the record
the owner already uses, so there is no second switch that can disagree with it.

The locks stop accidents. They cannot stop someone who names a false purpose;
the red team checks for that (PROGRAM.md Section 7).
"""
from __future__ import annotations

import re
from datetime import date
from pathlib import Path

import yaml

from research.lab import calendar
from research.lab import registry as lab_registry            # `registry` is an argument's name in this module

LOCK_DATE = date(2021, 9, 1)
SP400_STORED_WINDOW_START = date(2021, 7, 28)
TEST_ID = "WS00-H2016"
REGISTRY = Path(__file__).resolve().parents[1] / "registry" / "ws-00.yaml"
# THE FREEZE IN ONE PLACE (the owner, 14 Dec 2026, his ruling 4.1 and 6.7 on report 01a): "Under "new_feature" any freeze is
# refused, at the returns door and in the harness, until Phase 3 records one in one place, read as the 2016-2021 lock
# reads its result." The one place: the entry P3-FREEZE of the lead's Phase 3 file, its field `freeze`, a month such as
# "2027-03" (registry ws-00.yaml, phase_3_list, the_freeze_in_one_place). Nothing is written there today: the file does
# not exist, so no freeze is recorded and the lockbox runs on. A file that is missing or unreadable, or an entry that
# is missing, doubled or holds no month, records no freeze.
#
# ONLY FROM A COMMITTED FILE (the owner, 20 Dec 2026, his ruling 2f on report 01c): "the freeze is read only from a file git
# shows committed and unchanged." Until then a file written and never committed opened the lockbox at the returns door
# (probe F03). A file git does not show so records no freeze, and the lockbox stays shut.
FREEZE_RECORD = REGISTRY.parent / "phase-3.yaml"
FREEZE_ID = "P3-FREEZE"
_MONTH = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")

UNIVERSES = ("sp500", "sp400")
PURPOSES = (
    "new_feature",        # any feature a workstream is testing
    "existing_score",     # the four existing factors and their composite
    "reproduce_stored",   # reproducing a stored validation result on its own window
    "h2016",              # the one run of WS00-H2016, by the lead, after the owner's go
    "lockbox",            # the Phase 3 lockbox run, by the lead, with the owner's approval
)


class Locked(RuntimeError):
    """The lab will not hand out this return."""


_READ: dict[str, tuple] = {}     # {registry path: ((its modified time, its size), what it said)}


def h2016_recorded(registry: Path | None = None) -> bool:
    """True only if the registry holds a result for WS00-H2016 that is not
    "not run". Anything that cannot be read is False.

    The lock is checked for every return, and the registry takes about 0.06 s
    to parse (measured 10 Dec 2026). So a registry whose modified time and
    size have not changed since it was last read is not parsed again; one that
    has changed, or is gone, is read at once. What the lock says is still what
    the registry says."""
    path = Path(registry) if registry is not None else REGISTRY
    try:
        stat = path.stat()
    except OSError:
        return False
    stamp = (stat.st_mtime_ns, stat.st_size)
    kept = _READ.get(str(path))
    if kept is None or kept[0] != stamp:
        kept = _READ[str(path)] = (stamp, _recorded_in(path))
    return kept[1]


def _recorded_in(path: Path) -> bool:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return False
    if not isinstance(data, dict):
        return False
    found = [entry for block in data.values() if isinstance(block, list)
             for entry in block if isinstance(entry, dict) and entry.get("id") == TEST_ID]
    if len(found) != 1:
        return False
    result = found[0].get("result")
    if not isinstance(result, str):
        return False
    text = result.strip().lower()
    return bool(text) and not text.startswith("not run")


_FREEZE_READ: dict[str, tuple] = {}     # {record path: ((its modified time, its size), the freeze it records)}


def recorded_freeze() -> str | None:
    """The freeze Phase 3 has recorded in FREEZE_RECORD, a month such as "2027-03", or None where none is recorded.
    Read only from a file git shows committed and unchanged (the owner, 20 Dec 2026, 2f): any other records none.

    A file whose modified time and size have not changed since git showed it committed is not asked about or parsed again,
    as h2016_recorded does with WS00-H2016's result. One git does not show committed is asked about every time, so that a
    freeze is read from the moment it is committed."""
    path = Path(FREEZE_RECORD)
    try:
        stat = path.stat()
    except OSError:
        return None
    stamp = (stat.st_mtime_ns, stat.st_size)
    kept = _FREEZE_READ.get(str(path))
    if kept is None or kept[0] != stamp:
        if lab_registry.not_committed(path) is not None:
            return None
        kept = _FREEZE_READ[str(path)] = (stamp, _freeze_in(path))
    return kept[1]


def _freeze_in(path: Path) -> str | None:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return None
    if not isinstance(data, dict):
        return None
    found = [entry for block in data.values() if isinstance(block, list)
             for entry in block if isinstance(entry, dict) and entry.get("id") == FREEZE_ID]
    if len(found) != 1:
        return None
    value = found[0].get("freeze")
    return value.strip() if isinstance(value, str) and _MONTH.match(value.strip()) else None


def freeze_for(purpose: str, freeze: str | None) -> str | None:
    """The freeze a return or a run is made with. Under "new_feature" it is the recorded one (None today), never the
    caller's: a freeze passed that is not the recorded one raises Locked. Any other purpose keeps the freeze it gives."""
    if purpose != "new_feature":
        return freeze
    recorded = recorded_freeze()
    if freeze is not None and freeze != recorded:
        # The message names neither the file nor the entry, so that it can be pasted into a workstream's log: the scan that
        # holds the freeze's names out of research/workstreams/ would fail there (the owner, 20 Dec 2026, his ruling 2j).
        raise Locked(f"a freeze of {freeze!r} was passed for a new feature. Under \"new_feature\" the freeze is read from "
                     "the freeze's recorded place, which "
                     + ("records none: no freeze is accepted until Phase 3 records one (the owner, 14 Dec 2026). Nothing is handed out."
                        if recorded is None else f"records {recorded!r}. Nothing is handed out."))
    return recorded


def check_entry(entry: date, *, universe: str, purpose: str, registry: Path | None = None,
                freeze: str | None = None) -> None:
    """Raise Locked unless a return entered at the close of `entry` may be
    handed out for `purpose`. Returns None when it may. Under "new_feature"
    the freeze is the recorded one (freeze_for)."""
    if purpose not in PURPOSES:
        raise ValueError(f"unknown purpose {purpose!r}; the lab knows {', '.join(PURPOSES)}")
    if universe not in UNIVERSES:
        raise ValueError(f"unknown universe {universe!r}; the lab knows {', '.join(UNIVERSES)}")
    freeze = freeze_for(purpose, freeze)

    if entry < LOCK_DATE:
        if purpose == "h2016":
            if h2016_recorded(registry):
                raise Locked(f"{TEST_ID} already has a recorded result. It runs once: no re-run and no "
                             "variation of any kind (the owner, 10 Dec 2026; research/RULES.md).")
            return
        if purpose == "reproduce_stored" and universe == "sp400" and entry >= SP400_STORED_WINDOW_START:
            return
        if not h2016_recorded(registry):
            raise Locked(
                f"No return whose holding period starts before 1 September 2021 until {TEST_ID} has a "
                f"recorded result (asked for {entry}, purpose {purpose}). "
                "See research/PROGRAM.md Section 6.3.")
        return

    if purpose == "h2016":
        raise Locked(f"{TEST_ID} covers only holding periods that start before 1 September 2021 "
                     f"(asked for {entry}).")
    split = calendar.split_of_month(calendar.label_of(entry), freeze=freeze)
    if split == "lockbox" and purpose == "new_feature":
        raise Locked(f"{entry} is in the lockbox. No new feature's result is computed on lockbox dates "
                     "until Phase 3, and then only in its one run, with the owner's approval.")
