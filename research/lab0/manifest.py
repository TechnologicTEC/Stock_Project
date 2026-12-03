"""
Raw-data manifests.

PROGRAM.md Section 9: raw downloads are cached once under
research/data/raw/<source>/ with a manifest (source, date pulled, query, row
count). The data itself is git-ignored; the MANIFEST.json is tracked, so a number
in a report can be traced to a file that provably has not changed since it was
pulled.

One folder = one pull = one MANIFEST.json. `record` refuses to write a manifest
that does not describe the folder exactly, and `verify` says what has changed
since.
"""
from __future__ import annotations

import hashlib
import json
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

MANIFEST = "MANIFEST.json"


class ManifestError(RuntimeError):
    """The folder and its manifest do not agree."""


def _plain(value):
    """Database types that JSON has no word for, as text."""
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    raise TypeError(f"cannot store a {type(value).__name__} in a raw-data file")


def write_rows(folder: Path, name: str, rows: list[dict], *, query: str) -> dict:
    """Write `rows` to <folder>/<name>.jsonl, one JSON object per line, and return
    the manifest entry for it."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    body = "".join(json.dumps(row, default=_plain, ensure_ascii=False) + "\n" for row in rows)
    (folder / f"{name}.jsonl").write_bytes(body.encode("utf-8"))  # bytes: no \r\n on Windows
    return {"file": f"{name}.jsonl", "rows": len(rows), "query": query}


def read_rows(folder: Path, name: str) -> list[dict]:
    text = (Path(folder) / f"{name}.jsonl").read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines() if line.strip()]


def _data_files(folder: Path) -> set[str]:
    return {p.name for p in Path(folder).iterdir() if p.is_file() and p.name != MANIFEST}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def record(folder: Path, *, source: str, entries: list[dict], pulled_at: datetime) -> Path:
    """Write <folder>/MANIFEST.json for exactly the files in `entries`."""
    folder = Path(folder)
    listed = {entry["file"] for entry in entries}
    present = _data_files(folder) if folder.is_dir() else set()
    if missing := sorted(listed - present):
        raise ManifestError(f"listed in the manifest but not in {folder}: {', '.join(missing)}")
    if stray := sorted(present - listed):
        raise ManifestError(f"in {folder} but not listed in the manifest: {', '.join(stray)}")

    files = [{**entry,
              "bytes": (folder / entry["file"]).stat().st_size,
              "sha256": _sha256(folder / entry["file"])}
             for entry in entries]
    path = folder / MANIFEST
    path.write_bytes(json.dumps(
        {"source": source, "pulled_at": pulled_at.isoformat(), "files": files},
        indent=2, ensure_ascii=False).encode("utf-8"))
    return path


def verify(folder: Path) -> list[str]:
    """What has changed in `folder` since its manifest was written. Empty = nothing."""
    folder = Path(folder)
    path = folder / MANIFEST
    if not path.is_file():
        return [f"{folder} has no {MANIFEST}"]
    recorded = {f["file"]: f for f in json.loads(path.read_text(encoding="utf-8"))["files"]}
    present = _data_files(folder)

    problems = [f"{name}: recorded in the manifest but gone" for name in sorted(set(recorded) - present)]
    problems += [f"{name}: present but not in the manifest" for name in sorted(present - set(recorded))]
    for name in sorted(present & set(recorded)):
        if _sha256(folder / name) != recorded[name]["sha256"]:
            problems.append(f"{name}: contents changed since the manifest was written")
    return problems
