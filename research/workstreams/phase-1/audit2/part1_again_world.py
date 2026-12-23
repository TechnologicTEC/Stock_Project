"""The delta check's part 1, run again before the merge (22 Dec 2026): the
made-up world of 18 Dec brought up to date. A helper of part1_again.py; it is
not run on its own. part1_world.py, a record, is not changed.

WHY. Since the owner's ruling 2c the harness asks run_settings.for_index for the
lab's settings itself, at the run, and refuses settings that differ. The world
of 18 Dec did not answer it, so every run of a new feature in it was refused
for its settings, whatever the probe was about.

WHAT IS DIFFERENT, and nothing else is:
  - settings_for also says what the made-up world's FILES hold from then on;
    run_settings.for_index gives that, a new object each time, as the tests do
    it (THE_FILES and the fixture `folder` in
    tests/research/test_lab_harness_registry.py);
  - the settings are marked as for_index marks its own, and name a made-up
    membership table;
  - put_back also asks that run_settings.for_index was put back.
The names, the closes, the months, the controls and the registry are those of
18 Dec.

THE REAL SETTINGS ARE NEVER READ. The real for_index is called only where a
probe has pointed RESEARCH_DATA_ROOT at a made-up data folder inside its own
throwaway folder (S50, S51); asked for anything else, it is an error.

`install` puts these in part1_world for the length of the process, so that the
probes of 18 Dec run on them word for word.
"""
from __future__ import annotations

import contextlib
import os
import tempfile
from pathlib import Path
from unittest import mock

import part1_world as world
from research.lab import calendar, run_settings

THE_FILES: dict = {}                             # {index: makes the settings the made-up world's files give, a new object each time}
MEMBERSHIP_TABLE = {"file": "membership_monthly_made_up.parquet", "sha256": "ab" * 32}
_REAL_FOR_INDEX = run_settings.for_index
_LAB_AT_18_DEC = world.lab_at
_PUT_BACK_18_DEC = world.put_back


def _new_settings(index: str, months: list, made, named, labs_own: bool, left_to_the_door) -> run_settings.Settings:
    """One new Settings object, every table of it made anew: a probe that changes one in place changes no other."""
    settings = run_settings.Settings(
        index=index, days=world.DAYS, months=list(months), members={month.label: list(world.NAMES) for month in months},
        sectors={(month.label, key): world.SECTORS[key] for month in months for key in world.NAMES},
        market_caps={(month.label, key): float(i + 1) * 1e9 for month in months for i, key in enumerate(world.NAMES)},
        no_return=frozenset(), control_table=None if made is None else "the made-up control table", control_result=named,
        spy_file="the made-up SPY file", labs_own=labs_own)
    settings.membership_table = dict(MEMBERSHIP_TABLE)
    settings._made_as = id(settings) if labs_own else None               # as run_settings.for_index marks the ones it makes
    settings._stretches = {key: [world.stretch(key)] for key in world.NAMES if key not in left_to_the_door}
    settings._price_only = {key: [world.stretch(key)] for key in world.NAMES if key not in left_to_the_door}
    settings._controls, settings._spy = made, world.CLOSES["N00"]
    return settings


def settings_for(repo, index: str = "sp500", *, labs_own: bool = True, months: list | None = None, with_controls: bool = True,
                 left_to_the_door=()) -> run_settings.Settings:
    """part1_world.settings_for, with the made-up world's files saying the same (see the docstring)."""
    months = list(world.MONTHS if months is None else months)
    made, named = (None, None)
    if with_controls:
        searched = [month for month in months if calendar.split_of_month(month.label) in run_settings.SEARCHED]
        made, named = world.control_table(searched, index, Path(tempfile.mkdtemp(prefix="controls-", dir=repo.top)))

    def files():
        return _new_settings(index, months, made, named, labs_own, tuple(left_to_the_door))

    if labs_own:
        THE_FILES[index] = files
    return files()


def _for_index(index: str) -> run_settings.Settings:
    """What run_settings.for_index gives in the made-up world."""
    if index in THE_FILES:
        return THE_FILES[index]()
    root = os.environ.get("RESEARCH_DATA_ROOT", "").strip()
    if root and any(Path(top) in Path(root).resolve().parents for top in world._SEEN_FOLDERS):
        return _REAL_FOR_INDEX(index)
    raise RuntimeError("a probe asked for the lab's real settings; the made-up world never reads them")


@contextlib.contextmanager
def lab_at(repo, *, small_noise: bool = True):
    """part1_world.lab_at, with run_settings.for_index answered by the made-up world and no files said yet."""
    with mock.patch.object(run_settings, "for_index", _for_index), mock.patch.dict(THE_FILES, {}, clear=True), \
            _LAB_AT_18_DEC(repo, small_noise=small_noise):
        yield repo


def put_back() -> list:
    return _PUT_BACK_18_DEC() + ([] if run_settings.for_index is _REAL_FOR_INDEX else ["run_settings.for_index"])


def install() -> None:
    world.settings_for, world.lab_at, world.put_back = settings_for, lab_at, put_back
