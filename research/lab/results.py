"""
The one door a script's result file is written through. It never writes over
a file that is already there: it fails instead (the owner, 5 Dec 2026, "like the
snapshot job").

Why. The program's rule is "keep every run's result file". On 5 Dec 2026 a
result was lost anyway: the earlier file was to be renamed before a second
run, the rename did nothing, nobody checked, and the second run wrote over it.
A rule that rests on remembering fails. Now the second run fails until the
earlier result has been moved aside by hand.

To run a script again: rename its earlier result (results/<name>_run1.json,
_run2, ...), commit it, then run. tests/research/test_lab_results.py checks
that every script under research/workstreams/phase-1 writes its result here.
"""
from __future__ import annotations

import json
from pathlib import Path


class ResultExistsError(FileExistsError):
    """The result file is already there. Nothing was written."""


def write_new(path, data, *, default=None) -> Path:
    """Write `data` as JSON (indented, a last newline) to a NEW file and give its path back.

    default   what json.dumps is given for values it cannot write (a script passes `str` for dates)

    Raises ResultExistsError, writing nothing, if any file is at `path` already. The file is opened
    for creation only, so there is no moment between looking and writing."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, indent=2, default=default) + "\n"
    try:
        handle = open(path, "x", encoding="utf-8", newline="\n")
    except FileExistsError:
        raise ResultExistsError(
            f"{path} is already there. A result file is never written over. Keep the earlier run: rename it "
            f"({path.stem}_run1{path.suffix}, _run2, ...), commit it, then run again.") from None
    with handle:
        handle.write(text)
    return path


def write_new_table(path, frame) -> Path:
    """Write a table (a pandas frame, without its index) as Parquet to a NEW file and give its path back: the same
    door for a table the lab builds once and every later run reads (the owner, 12 Dec 2026, session 3: the control table
    is "written once through the results door").

    Raises ResultExistsError, writing nothing, if any file is at `path` already. The file is opened for creation
    only, so there is no moment between looking and writing."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        handle = open(path, "xb")
    except FileExistsError:
        raise ResultExistsError(
            f"{path} is already there. A table written through this door is never written over. Keep the earlier one: rename it "
            f"({path.stem}_run1{path.suffix}, _run2, ...), record why, then run again.") from None
    with handle:
        frame.to_parquet(handle, index=False)
    return path
