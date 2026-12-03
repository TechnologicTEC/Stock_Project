"""
The monthly second copy of the snapshot dataset.

The snapshots live in a private Hugging Face dataset, and the same Hugging Face
account hosts the site. So once a month everything is copied to a second place:
a folder on a PC, or a checkout of a private GitHub repository.

It adds what the copy does not have yet and never overwrites. Every file is
checked against the hash in its run's manifest, in the dataset and in the copy.
It fails, loudly, if the dataset has lost a file a manifest lists, or if a file
in either place does not match its manifest.

    SNAPSHOT_DATASET=<owner/name> HF_SNAPSHOT_TOKEN=<token that can read it> \
    python scripts/mirror_snapshots.py --to D:\\snapshot-copy

    python scripts/mirror_snapshots.py --from-folder ./snapshots --to D:\\snapshot-copy

Exit code: 0 when the copy is complete and checked, 1 when it is not, 2 when it
was not told where to read from.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Copy the snapshot dataset to a second place and check it.")
    parser.add_argument("--to", required=True, help="the folder that holds the second copy")
    parser.add_argument("--from-folder", help="read from a folder instead of the Hugging Face dataset")
    args = parser.parse_args(argv)

    if args.from_folder:
        source = snapshot.FolderStore(args.from_folder)
    else:
        dataset = (os.environ.get("SNAPSHOT_DATASET") or "").strip()
        token = (os.environ.get("HF_SNAPSHOT_TOKEN") or "").strip()
        if not (dataset and token):
            print("Nowhere to read from. Set SNAPSHOT_DATASET and HF_SNAPSHOT_TOKEN, or pass --from-folder.", flush=True)
            return 2
        source = snapshot.HubStore(dataset, token=token)
    try:
        report = mirror(source, snapshot.FolderStore(args.to))
    except snapshot.SnapshotError as exc:
        print(f"SECOND COPY FAILED: {exc}", flush=True)
        return 1
    if not report["runs"]:
        print("SECOND COPY FAILED: the dataset holds no finished run.", flush=True)
        return 1
    print(f"{report['runs']} runs, {report['files_in_the_manifests']} data files. Copied {report['copied']}, "
          f"already there and checked {report['already_there']}. Copy: {args.to}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
