"""The delta check, part 2 (the code changed since the audit, read for
regressions), item 6: the five ruling tables that changed between the audit's
last commit and the delta check's first. Written before it is run. It reads
git's own copies of the files and compares them. No return, no score, no
price is read. No call.

THE QUESTION. The records say only citations and notes changed in the five
tables, not a value the price door reads. Is that so?

THE TWO COMMITS. BEFORE is the audit's last commit; AFTER is the delta
check's first. Both copies of each file are read from git (git show), never
from the working copy, so a later change to the working copy changes nothing
here.

WHAT IS COMPARED, for each of the five tables:
  1. the header, and the number of rows;
  2. column by column, row by row in the file's order: how many rows differ,
     and which keys; a row with more fields than the header, or fewer, is
     counted (csv.DictReader keeps the extra ones apart and leaves the
     missing ones empty);
  3. WHAT THE LAB'S OWN READER MAKES OF EACH COPY, where the lab has one
     (research.lab.double_dividends.read_table, whose_dividends.read_table,
     filed_dividends.read_table, share_classes.read_rulings): the two answers
     are compared field by field. The fields that are words for a person
     (`why`, `says`) are counted apart from the fields the door computes
     with. The readers are today's; none of the four modules changed between
     the two commits (checked here: git diff --stat on them is empty).
  price_requests_earlier.csv has no reader in research/lab: a pull's list,
  read by two Phase 1 scripts. Its columns are compared as in 2.

BESIDE IT: the level check's fifteenth and sixteenth results (the run before
the tables were repaired and the run after), leaf by leaf, as git holds them
at AFTER: every path whose value differs.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/audit2/part2_tables_compare.py
"""
from __future__ import annotations

import csv
import io
import json
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, ".")

from research.lab import double_dividends, filed_dividends, paths, pull, results, share_classes, whose_dividends  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "part2_tables_compare.json"
BEFORE, AFTER = "d4178e3", "fd650ce"
FOLDER = "research/workstreams/phase-1/"
WORDS = ("why", "says")                         # words for a person: the door carries them, it does not compute with them
READERS = {
    "dividends_listed_twice.csv": double_dividends.read_table,
    "dividends_of_another_company.csv": whose_dividends.read_table,
    "dividends_at_the_filed_amount.csv": filed_dividends.read_table,
    "share_class_rulings.csv": share_classes.read_rulings,
    "price_requests_earlier.csv": None,
}
READER_MODULES = ["research/lab/double_dividends.py", "research/lab/whose_dividends.py", "research/lab/filed_dividends.py",
                  "research/lab/share_classes.py", "research/lab/prices.py"]
LEVEL_15 = FOLDER + "results/price_door_level_check_run15.json"
LEVEL_16 = FOLDER + "results/price_door_level_check.json"


def git(*args: str) -> str:
    done = subprocess.run(["git", *args], capture_output=True)
    if done.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {done.stderr.decode('utf-8', errors='replace').strip()}")
    return done.stdout.decode("utf-8")


def rows_of(text: str) -> tuple[list, list]:
    reader = csv.DictReader(io.StringIO(text, newline=""))
    return list(reader.fieldnames or []), list(reader)


def by_column(before: list, after: list, header_before: list, header_after: list) -> dict:
    """Column by column, row by row in the file's order: how many rows differ and the keys of the first ten."""
    out = {}
    for column in list(dict.fromkeys(header_before + header_after)):
        differing = [row_after.get("key") or row_before.get("key") for row_before, row_after in zip(before, after)
                     if (row_before.get(column) or "") != (row_after.get(column) or "")]
        out[column] = {"in_before": column in header_before, "in_after": column in header_after, "rows_that_differ": len(differing),
                       "keys": sorted(set(differing))[:10]}
    return out


def shape(rows: list, header: list) -> dict:
    """Rows whose number of fields is not the header's: extra fields are kept under no name, missing ones are None."""
    return {"rows": len(rows), "rows_with_extra_fields": sum(1 for row in rows if row.get(None)),
            "rows_with_a_missing_field": sum(1 for row in rows if any(row.get(column) is None for column in header))}


def as_read(reader, text: str, folder: Path, name: str):
    path = folder / name
    path.write_text(text, encoding="utf-8", newline="")
    return reader(path)


def compare_read(before, after) -> dict:
    """The two answers of one reader, field by field. A reader gives {key: [rows]} or {key: a value}."""
    out = {"keys_before": len(before), "keys_after": len(after), "keys_only_before": sorted(set(before) - set(after)),
           "keys_only_after": sorted(set(after) - set(before)), "identical": before == after, "fields_that_differ": {}}
    for key in sorted(set(before) & set(after)):
        one, other = before[key], after[key]
        if not isinstance(one, list):
            if one != other:
                out["fields_that_differ"].setdefault("(the value)", []).append(key)
            continue
        if len(one) != len(other):
            out["fields_that_differ"].setdefault("(the number of rows)", []).append(key)
            continue
        for row_before, row_after in zip(one, other):
            for field in sorted(set(row_before) | set(row_after)):
                if row_before.get(field) != row_after.get(field):
                    out["fields_that_differ"].setdefault(field, []).append(f"{key} {row_after.get('day')}")
    computed_with = {field: found for field, found in out["fields_that_differ"].items() if field not in WORDS}
    out["rows_that_differ_by_field"] = {field: len(found) for field, found in out["fields_that_differ"].items()}
    out["fields_that_differ"] = {field: found[:10] for field, found in out["fields_that_differ"].items()}
    out["a_field_the_door_computes_with_differs"] = bool(computed_with) or bool(out["keys_only_before"]) or bool(out["keys_only_after"])
    return out


def leaves(value, path: str = ""):
    if isinstance(value, dict):
        for key, inner in value.items():
            yield from leaves(inner, f"{path}/{key}")
    elif isinstance(value, list):
        for n, inner in enumerate(value):
            yield from leaves(inner, f"{path}/{n}")
    else:
        yield path, value


def main() -> int:
    out = {"what_this_is": "the five ruling tables as git holds them at the two commits, compared column by column and as the lab's own "
                           "readers read them; the level check's fifteenth and sixteenth results beside it. No return is read",
           "rule": "this script's docstring, written before the run", "before": BEFORE, "after": AFTER,
           "before_commit": git("rev-parse", BEFORE).strip(), "after_commit": git("rev-parse", AFTER).strip(),
           "working_copy_commit": git("rev-parse", "HEAD").strip(),
           "run_at_nz": datetime.now(ZoneInfo("Pacific/Auckland")).strftime("%Y-%m-%d %H:%M:%S"),
           "the_readers_modules_changed_between_the_commits": git("diff", "--stat", BEFORE, AFTER, "--", *READER_MODULES).strip() or "none",
           "tables": {}}
    with tempfile.TemporaryDirectory() as scratch:
        scratch = Path(scratch)
        for name, reader in READERS.items():
            text_before, text_after = git("show", f"{BEFORE}:{FOLDER}{name}"), git("show", f"{AFTER}:{FOLDER}{name}")
            header_before, before = rows_of(text_before)
            header_after, after = rows_of(text_after)
            columns = by_column(before, after, header_before, header_after)
            found = {"header_before": header_before, "header_after": header_after, "before": shape(before, header_before),
                     "after": shape(after, header_after), "the_same_text": text_before == text_after,
                     "columns_that_differ": {column: one for column, one in columns.items()
                                             if one["rows_that_differ"] or one["in_before"] != one["in_after"]},
                     "columns_the_same_in_every_row": [column for column, one in columns.items()
                                                       if not one["rows_that_differ"] and one["in_before"] and one["in_after"]]}
            if reader is not None:
                (scratch / "before").mkdir(exist_ok=True)
                (scratch / "after").mkdir(exist_ok=True)
                found["as_the_labs_reader_reads_it"] = compare_read(as_read(reader, text_before, scratch / "before", name),
                                                                    as_read(reader, text_after, scratch / "after", name))
                found["reader"] = f"{reader.__module__}.{reader.__name__}"
            else:
                found["reader"] = "none in research/lab: a pull's list"
            out["tables"][name] = found
            read = found.get("as_the_labs_reader_reads_it")
            print(f"   {name}: rows {found['before']['rows']} -> {found['after']['rows']}; columns that differ: "
                  f"{sorted(found['columns_that_differ'])}; as read: "
                  + ("no reader" if read is None else f"identical {read['identical']}, a field the door computes with differs "
                                                      f"{read['a_field_the_door_computes_with_differs']}, by field {read['rows_that_differ_by_field']}"),
                  flush=True)
    fifteenth = dict(leaves(json.loads(git("show", f"{AFTER}:{LEVEL_15}"))))
    sixteenth = dict(leaves(json.loads(git("show", f"{AFTER}:{LEVEL_16}"))))
    differing = sorted(path for path in set(fifteenth) | set(sixteenth) if fifteenth.get(path, "(not there)") != sixteenth.get(path, "(not there)"))
    out["the_level_check_fifteenth_and_sixteenth"] = {
        "leaves_in_the_fifteenth": len(fifteenth), "leaves_in_the_sixteenth": len(sixteenth), "paths_that_differ": len(differing),
        "the_paths": differing[:40],
        "each": {path: {"fifteenth": fifteenth.get(path, "(not there)"), "sixteenth": sixteenth.get(path, "(not there)")} for path in differing[:40]}}
    print(f"   the level check, fifteenth against sixteenth: {len(fifteenth)} and {len(sixteenth)} leaves, {len(differing)} paths differ: "
          f"{differing[:12]}", flush=True)
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"   wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
