"""
The monthly second copy of the snapshot dataset.

The snapshots live in a private Hugging Face dataset, and the same Hugging Face
account hosts the site. So once a month everything is copied to a second place:
a folder on a PC, or a checkout of a private GitHub repository.

It adds what the copy does not have yet and never overwrites. Every file is
checked against the hash in its run's manifest, in the dataset and in the copy.
It fails, loudly, if the dataset has lost a file a manifest lists, or if a file
in either place does not match its manifest.

    SNAPSHOT_DATASET=<owner/name> HF_SNAPSHOT_READ_TOKEN=<a token that can only read it> \
    python scripts/mirror_snapshots.py --to D:\\snapshot-copy

    python scripts/mirror_snapshots.py --from-folder ./snapshots --to D:\\snapshot-copy

Exit code: 0 when the copy is complete and checked, 1 when it is not, 2 when it
was not told where to read from.

The dataset is read with HF_SNAPSHOT_READ_TOKEN, never with the job's write
token. With --log <file>, each run adds one dated line to that file: the
scheduled task on the PC uses it (scripts/setup_snapshot_copy_task.py).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, ".")  # runnable from repo root

from engine import config  # noqa: F401,E402  (loads .env if present)
from engine import snapshot  # noqa: E402


def _matches(data: bytes, entry: dict) -> bool:
    return hashlib.sha256(data).hexdigest() == entry["sha256"]


def mirror(source, copy) -> dict:
    """Bring `copy` up to date with `source` and check both against the manifests.
    Returns counts; raises snapshot.SnapshotError if anything does not match."""
    there, have = set(source.list_files()), set(copy.list_files())
    manifests = sorted(p for p in there if p.startswith("runs/") and p.endswith(".json"))
    # The copy exists to notice when the dataset loses something. A run the copy
    # has and the dataset no longer has is exactly that.
    gone = sorted(p for p in have if p.startswith("runs/") and p.endswith(".json") and p not in there)
    if gone:
        raise snapshot.SnapshotError(f"{gone[0]}: in the copy but no longer in the dataset"
                                     + (f" (and {len(gone) - 1} more runs)" if len(gone) > 1 else ""))
    report = {"runs": len(manifests), "files_in_the_manifests": 0, "copied": 0, "already_there": 0}

    def bring(path: str, data: bytes) -> None:
        copy.write_new({path: data}, f"copy of {path}")
        if copy.read(path) != data:
            raise snapshot.SnapshotError(f"{path}: the copy read back differs from the dataset's file")
        report["copied"] += 1

    for manifest_path in manifests:
        encoded = source.read(manifest_path)
        for path, entry in json.loads(encoded)["files"].items():
            report["files_in_the_manifests"] += 1
            if path not in there:
                raise snapshot.SnapshotError(f"{path}: in a manifest but not in the dataset")
            if path in have:
                if not _matches(copy.read(path), entry):
                    raise snapshot.SnapshotError(f"{path}: the copy does not match its manifest")
                report["already_there"] += 1
                continue
            data = source.read(path)
            if not _matches(data, entry):
                raise snapshot.SnapshotError(f"{path}: the dataset's file does not match its manifest")
            bring(path, data)
        if manifest_path in have:
            if copy.read(manifest_path) != encoded:
                raise snapshot.SnapshotError(f"{manifest_path}: the copy's manifest differs from the dataset's")
            report["already_there"] += 1
        else:
            bring(manifest_path, encoded)
    return report


def source_from_environment(from_folder: str | None):
    """Where the copy reads from, or None when it was not told. The dataset is
    read with HF_SNAPSHOT_READ_TOKEN, a token that can only read it. The job's
    write token (HF_SNAPSHOT_TOKEN) is never used here, so a PC that runs the
    copy never needs to hold it."""
    if from_folder:
        return snapshot.FolderStore(from_folder)
    dataset = (os.environ.get("SNAPSHOT_DATASET") or "").strip()
    token = (os.environ.get("HF_SNAPSHOT_READ_TOKEN") or "").strip()
    if not (dataset and token):
        return None
    return snapshot.HubStore(dataset, token=token)


def now_text() -> str:
    """This machine's local time with its UTC offset, for the log."""
    return datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")


def _log(path: str | None, outcome: str, line: str) -> None:
    """Add one dated line to the log file. Never replaces what is there."""
    if not path:
        return
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as handle:
        handle.write(f"{now_text()}  {outcome}  {line}" + chr(10))   # text mode turns it into this system's line ending


def _copy(args) -> tuple[int, str]:
    """(exit code, the one line that says what happened)."""
    source = source_from_environment(args.from_folder)
    if source is None:
        return 2, ("Nowhere to read from. Set SNAPSHOT_DATASET and HF_SNAPSHOT_READ_TOKEN (a token that can only "
                   "read the dataset), or pass --from-folder.")
    try:
        report = mirror(source, snapshot.FolderStore(args.to))
    except snapshot.SnapshotError as exc:
        return 1, f"SECOND COPY FAILED: {exc}"
    if not report["runs"]:
        return 1, "SECOND COPY FAILED: the dataset holds no finished run."
    return 0, (f"{report['runs']} runs, {report['files_in_the_manifests']} data files. Copied {report['copied']}, "
               f"already there and checked {report['already_there']}. Copy: {args.to}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Copy the snapshot dataset to a second place and check it.")
    parser.add_argument("--to", required=True, help="the folder that holds the second copy")
    parser.add_argument("--from-folder", help="read from a folder instead of the Hugging Face dataset")
    parser.add_argument("--log", help="a file that gets one dated line per run (for the scheduled task)")
    args = parser.parse_args(argv)

    try:
        code, line = _copy(args)
    except Exception as exc:
        # A dropped connection or a full disk. A scheduled run has no window to
        # print to, so the log must say it before the run stops.
        _log(args.log, "FAILED", f"{type(exc).__name__}: {exc}")
        raise
    print(line, flush=True)
    _log(args.log, "OK" if code == 0 else "FAILED", line)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
