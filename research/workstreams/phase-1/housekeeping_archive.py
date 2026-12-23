"""Housekeeping, 11 Dec 2026 (the owner's word): the settled records move into
archive files so that the live files are short to read. NOTHING IS DELETED
AND NO WORD IS CHANGED. No price, no return, no score, no call.

WHAT MOVES.
  research/LOG.md        every entry headed with a date before 10 Dec 2026
                         -> research/archive/LOG-archive.md
  research/CHANGELOG.md  the same -> research/archive/CHANGELOG-archive.md
                         (The two archives were written beside the live files,
                         as research/LOG-archive.md and
                         research/CHANGELOG-archive.md, and moved into
                         research/archive/ with git mv later on 11 Dec 2026,
                         on the owner's word, with research/HANDOFF-archive.md.
                         The paths here are where they are now.)
  research/registry/ws-00.yaml
                         the settled blocks of the entry WS00-H2016 (every
                         block but its name, status, count, result and report
                         path) -> research/registry/ws-00-archive.yaml, under
                         the key `ws00_h2016_settled_blocks`, line for line.

WHAT IS PUT IN. A pointer under the header of each live .md file. In the
entry WS00-H2016: a pointer where its blocks were, and the corrections list
of its result file (results/ws00_h2016.json, `corrections`: 18 rows, each
naming the block it is recorded under), copied by this script and compared
with the file, value for value.

WHAT IS CHECKED, on a copy in a temporary folder first and then on the files
themselves. If any check fails, the script stops and (in the preview) nothing
in the working copy was touched.
  - each .md file: header + moved + kept is the file as it was, byte for
    byte; the archive ends with what was moved; the live file ends with what
    was kept;
  - ws-00.yaml: every line of the file as it was is in the live file or the
    archive, once; every block outside the entry reads as it did; the moved
    blocks and the entry's kept blocks together read as the entry did; the
    corrections list reads as the result file's;
  - the lock still reads WS00-H2016's result as recorded
    (research.lab.locks); the registry check finds no problem, and the same
    entries and the same test count as before (research.lab.registry).

An archive file that is already there is never written over.

    python research/workstreams/phase-1/housekeeping_archive.py            the preview: counts only, nothing changed
    python research/workstreams/phase-1/housekeeping_archive.py --apply    the move
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

import json  # noqa: E402
import shutil  # noqa: E402
import tempfile  # noqa: E402
from datetime import date  # noqa: E402

import yaml  # noqa: E402

from research.lab import archive, locks, paths, pull, registry  # noqa: E402
from research.lab0 import guard  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
KEEP_FROM = date(2026, 12, 10)
RECORDS = (("research/LOG.md", "research/archive/LOG-archive.md", "Research log"),
           ("research/CHANGELOG.md", "research/archive/CHANGELOG-archive.md", "Research changelog"))
REGISTRY, REGISTRY_ARCHIVE = "research/registry/ws-00.yaml", "research/registry/ws-00-archive.yaml"
OTHER_REGISTRY = "research/registry/phase-1.yaml"
ENTRY, ENTRY_BLOCK = "WS00-H2016", "pre_registered_for_phase_1"
KEEP = {"name", "status", "n_variants_tried", "result", "report_path"}
MOVED_KEY = "ws00_h2016_settled_blocks"
POINTER_KEY, CORRECTIONS_KEY = "settled_blocks_moved_11_dec_2026", "corrections_list_of_the_result_file"
RESULT_FILE = HERE / "results" / "ws00_h2016.json"


def read(path: Path) -> str:
    with open(path, encoding="utf-8", newline="") as handle:          # the line endings as they are
        return handle.read()


def ending_of(text: str) -> str:
    return "\r\n" if "\r\n" in text else "\n"


def record_pieces(live_name: str, archive_name: str, title: str, text: str) -> dict:
    nl = ending_of(text)
    header, moved, kept = archive.split_sections(text, KEEP_FROM)
    assert header + moved + kept == text
    short = archive_name.rsplit("/", 1)[1]
    pointer = (f"**Entries dated before 10 Dec 2026 are in `{archive_name}`** (moved on 11 Dec 2026 as{nl}"
               f"housekeeping, word for word; nothing was deleted). To read the latest entry, search for{nl}"
               f"the last `## ` heading: do not read this file whole.{nl}{nl}")
    archive_header = (f"# {title}: archive{nl}{nl}"
                      f"The entries of `{live_name}` dated before 10 Dec 2026, moved here on 11 Dec 2026 as{nl}"
                      f"housekeeping (the owner's word). Word for word and in their order: nothing was deleted and{nl}"
                      f"nothing reworded. The entries from 10 Dec 2026 on are in `{live_name}`. `{short}` is a{nl}"
                      f"record of what was written then: it is not added to.{nl}{nl}")
    return {"live": header + pointer + kept, "archive": archive_header + moved, "header": header, "moved": moved, "kept": kept,
            "sections_moved": moved.count(f"{nl}## ") + (1 if moved.startswith("## ") else 0),
            "sections_kept": kept.count(f"{nl}## ") + (1 if kept.startswith("## ") else 0)}


def corrections_text(corrections: list, nl: str) -> str:
    dumped = yaml.safe_dump(corrections, width=72, sort_keys=False, default_flow_style=False, allow_unicode=False)
    assert yaml.safe_load(dumped) == corrections
    return f"    {CORRECTIONS_KEY}:{nl}" + "".join(f"      {line}{nl}" for line in dumped.splitlines())


def registry_pieces(text: str, corrections: list) -> dict:
    nl = ending_of(text)
    left, taken = archive.take_blocks(text, ENTRY, KEEP)
    pointer = (f"    {POINTER_KEY}: >{nl}"
               f"      MOVED ON 11 DEC 2026 AS HOUSEKEEPING (the owner's word). NOTHING WAS DELETED AND{nl}"
               f"      NO WORD CHANGED. Every other block of this entry, from `registered_on`{nl}"
               f"      to `stage_2_run_10_dec_night` (the registration, the rulings and the{nl}"
               f"      records of both stages), is in research/registry/ws-00-archive.yaml{nl}"
               f"      under `{MOVED_KEY}`, line for line. A record that names a{nl}"
               f"      block \"under WS00-H2016\" names a block that is there now. What is{nl}"
               f"      left here: the name, the status, the count, the result, the report{nl}"
               f"      path, and `{CORRECTIONS_KEY}` (the 18 rows of{nl}"
               f"      results/ws00_h2016.json, `corrections`, copied as they are: each{nl}"
               f"      names the block its correction is recorded under).{nl}")
    live = archive.insert_before_block(left, ENTRY, "status", pointer)
    live = archive.insert_before_block(live, ENTRY, "report_path", corrections_text(corrections, nl))
    header = (f"# WS-00: the archive of research/registry/ws-00.yaml.{nl}"
              f"#{nl}"
              f"# Moved here on 11 Dec 2026 as housekeeping (the owner's word): the settled blocks{nl}"
              f"# of the entry WS00-H2016, the one-time 2016-2021 test of the existing score,{nl}"
              f"# which has its result. Line for line, in their order: nothing was deleted{nl}"
              f"# and no word changed. The entry itself (its name, status, count, result,{nl}"
              f"# corrections list and report path) is in ws-00.yaml, and the lock reads its{nl}"
              f"# result there. This file holds no entry of its own: the registry check counts{nl}"
              f"# nothing in it. It is a record of what was written then: it is not added to.{nl}"
              f"{nl}"
              f"workstream: ws-00{nl}"
              f"registered_on: 2026-12-02{nl}"
              f"archive_of: research/registry/ws-00.yaml{nl}"
              f"{nl}"
              f"{MOVED_KEY}:{nl}")
    return {"live": live, "archive": header + taken, "left": left, "taken": taken,
            "blocks_moved": sum(1 for line in taken.splitlines() if archive._BLOCK.match(line))}


def the_entry(data: dict) -> dict:
    found = [entry for entry in data[ENTRY_BLOCK] if entry.get("id") == ENTRY]
    assert len(found) == 1, f"{len(found)} entries {ENTRY}"
    return found[0]


def check(folder: Path, before: dict, pieces: dict, corrections: list, counts_before: dict) -> dict:
    """Every check of the docstring, on the files under `folder`. An AssertionError names what failed."""
    for live_name, archive_name, _ in RECORDS:
        was, got = before[live_name], pieces[live_name]
        live, kept_archive = read(folder / live_name), read(folder / archive_name)
        assert got["header"] + got["moved"] + got["kept"] == was, f"{live_name}: the pieces do not join back"
        assert live.startswith(got["header"]) and live.endswith(got["kept"]), f"{live_name}: the live file is not header, pointer, kept"
        assert kept_archive.endswith(got["moved"]) and got["moved"], f"{archive_name}: does not end with what was moved"
        assert len(live) - len(got["header"]) - len(got["kept"]) < 400, f"{live_name}: more than a pointer was put in"
    was, got = before[REGISTRY], pieces[REGISTRY]
    live, kept_archive = read(folder / REGISTRY), read(folder / REGISTRY_ARCHIVE)
    assert sorted(got["left"].splitlines(keepends=True) + got["taken"].splitlines(keepends=True)) == sorted(was.splitlines(keepends=True)), \
        "ws-00.yaml: a line is lost or doubled"
    assert kept_archive.endswith(got["taken"]), "ws-00-archive.yaml: does not end with the blocks taken"
    data_was, data_live, data_archive = yaml.safe_load(was), yaml.safe_load(live), yaml.safe_load(kept_archive)
    assert list(data_was) == list(data_live), "ws-00.yaml: the blocks of the file changed"
    for block in data_was:
        if block != ENTRY_BLOCK:
            assert data_live[block] == data_was[block], f"ws-00.yaml: {block} reads differently"
    assert [entry.get("id") for entry in data_live[ENTRY_BLOCK]] == [entry.get("id") for entry in data_was[ENTRY_BLOCK]]
    entry_was, entry_live, moved = the_entry(data_was), the_entry(data_live), data_archive[MOVED_KEY]
    assert set(entry_live) == {"id"} | KEEP | {POINTER_KEY, CORRECTIONS_KEY}, sorted(entry_live)
    assert not set(moved) & set(entry_live), "a block is in both files"
    together = {**moved, **{key: value for key, value in entry_live.items() if key not in (POINTER_KEY, CORRECTIONS_KEY)}}
    assert together == entry_was, "the moved blocks and the kept blocks do not read as the entry did"
    assert [key for key in entry_was if key in moved] == list(moved), "the moved blocks are not in their order"
    assert entry_live[CORRECTIONS_KEY] == corrections, "the corrections list does not read as the result file's"
    assert isinstance(data_archive, dict) and not registry.entries(data_archive), "the archive holds an entry of its own"
    assert locks._recorded_in(folder / REGISTRY) is True, "the lock does not read a recorded result"
    found = registry.check_all(folder / "research" / "registry")
    assert found["problems"] == [], found["problems"]
    assert found["entries"] == counts_before["entries"] and found["test_count"]["total"] == counts_before["test_count"]["total"], \
        (found["entries"], found["test_count"]["total"])
    assert found["files"] == counts_before["files"] + 1
    return {"registry_files": found["files"], "registry_entries": found["entries"], "test_count": found["test_count"]["total"],
            "blocks_in_the_archive": len(moved), "blocks_left_in_the_entry": len(entry_live)}


def write(folder: Path, pieces: dict, *, new_only: bool) -> None:
    for live_name, archive_name in [(live, kept) for live, kept, _ in RECORDS] + [(REGISTRY, REGISTRY_ARCHIVE)]:
        for name, text, mode in ((archive_name, pieces[live_name]["archive"], "x" if new_only else "w"), (live_name, pieces[live_name]["live"], "w")):
            path = folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, mode, encoding="utf-8", newline="") as handle:          # the line endings as they are in the text
                handle.write(text)


def lines(text: str) -> int:
    return len(text.splitlines())


def main() -> int:
    apply = "--apply" in sys.argv[1:]
    guard.use_scratch(paths.scratch_db())
    with pull.no_network():
        before = {name: read(ROOT / name) for name in [live for live, _, _ in RECORDS] + [REGISTRY]}
        for _, archive_name, _ in list(RECORDS) + [(None, REGISTRY_ARCHIVE, None)]:
            if (ROOT / archive_name).exists():
                print(f"STOPPED: {archive_name} is already there. An archive is never written over. Nothing was changed.")
                return 2
        corrections = json.loads(RESULT_FILE.read_text(encoding="utf-8"))["corrections"]
        counts_before = registry.check_all(ROOT / "research" / "registry")
        assert counts_before["problems"] == [], counts_before["problems"]
        pieces = {live: record_pieces(live, kept, title, before[live]) for live, kept, title in RECORDS}
        pieces[REGISTRY] = registry_pieces(before[REGISTRY], corrections)

        with tempfile.TemporaryDirectory() as temp:                   # the whole move on a copy first
            (Path(temp) / "research" / "registry").mkdir(parents=True)
            shutil.copy(ROOT / OTHER_REGISTRY, Path(temp) / OTHER_REGISTRY)
            write(Path(temp), pieces, new_only=True)
            checked = check(Path(temp), before, pieces, corrections, counts_before)
        print("ON A COPY: every check passes.")
        for live_name, archive_name, _ in RECORDS:
            got = pieces[live_name]
            print(f"  {live_name}: {lines(before[live_name]):,} lines -> {lines(got['live']):,} (sections kept {got['sections_kept']}); "
                  f"{archive_name}: {lines(got['archive']):,} lines (sections moved {got['sections_moved']})")
        got = pieces[REGISTRY]
        print(f"  {REGISTRY}: {lines(before[REGISTRY]):,} lines -> {lines(got['live']):,}; {REGISTRY_ARCHIVE}: {lines(got['archive']):,} lines "
              f"({checked['blocks_in_the_archive']} blocks of {ENTRY} moved, {checked['blocks_left_in_the_entry']} left; "
              f"{len(corrections)} corrections listed)")
        print(f"  the lock reads the result as recorded; the registry check: no problem, {checked['registry_entries']} entries, "
              f"test count {checked['test_count']} (as before), {checked['registry_files']} files")
        if not apply:
            print("PREVIEW ONLY: nothing in the working copy was changed. --apply makes the move.")
            return 0
        write(ROOT, pieces, new_only=True)
        check(ROOT, before, pieces, corrections, counts_before)
        print("APPLIED: the files are written and every check passes on them.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
