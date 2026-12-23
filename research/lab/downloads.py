"""
A file downloaded once and never again silently (the owner, 7 Dec 2026, on the
Kenneth French factor files: "Keep the file with its download date and hash in
a manifest; never download it again silently", and: "both, one manifest, each
file with its own date and hash").

One manifest a folder (MANIFEST.json), one entry a file: its name, the address
it came from, what it is, the day and time of the download (UTC), its size
and its SHA-256. `fetch_once` asks for a file only if the manifest does not
hold it; a file it holds is refused with AlreadyHeld and no call is made. To
take a newer copy is a new, named pull that keeps the earlier one: a new
name, not a second fetch of the old one.

Nothing here opens a connection: `get(url) -> bytes` is handed in, so the
rule can be tested and a dry run cannot reach the network by this module.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

MANIFEST = "MANIFEST.json"


class AlreadyHeld(RuntimeError):
    """The manifest already holds this file. Nothing was fetched."""


def held(manifest_path) -> dict[str, dict]:
    """{file name: its entry} from the manifest, in the order downloaded. {} where there is no manifest."""
    path = Path(manifest_path)
    if not path.is_file():
        return {}
    return {entry["file"]: entry for entry in json.loads(path.read_text(encoding="utf-8"))["files"]}


def to_fetch(files: list[dict], manifest_path) -> list[dict]:
    """The files of `files` the manifest does not hold: what a run would fetch. A dry run counts these."""
    have = held(manifest_path)
    return [file for file in files if file["name"] not in have]


def fetch_once(file: dict, folder, manifest_path, *, get, now) -> dict:
    """Fetch one file ({"name", "url", "what"}) into `folder` and record it. Gives back its entry.

    get(url) -> bytes    the one call
    now() -> datetime    the clock, with its zone (the time is written in UTC)

    AlreadyHeld, with no call made, if the manifest holds the file. FileExistsError, with no call made,
    if a file of that name is on disk and no manifest records it. ValueError if the answer is empty.
    The file is opened for creation only, and the manifest is written after the file."""
    folder, manifest_path = Path(folder), Path(manifest_path)
    have = held(manifest_path)
    if file["name"] in have:
        raise AlreadyHeld(f"{file['name']} is in the manifest already (downloaded {have[file['name']]['downloaded_at_utc']}). It is not "
                          "downloaded again. A newer copy is a new, named pull that keeps this one.")
    target = folder / file["name"]
    if target.exists():
        raise FileExistsError(f"{target} is on disk and no manifest records it. Nothing was fetched and nothing was written over.")
    body = get(file["url"])
    if not body:
        raise ValueError(f"{file['url']} gave an empty answer. Nothing was saved or recorded.")
    folder.mkdir(parents=True, exist_ok=True)
    with open(target, "xb") as handle:
        handle.write(body)
    from datetime import timezone

    entry = {"file": file["name"], "url": file["url"], "what": file.get("what", ""),
             "downloaded_at_utc": now().astimezone(timezone.utc).isoformat(timespec="seconds"),
             "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}
    text = json.dumps({"files": list(have.values()) + [entry]}, indent=2) + "\n"
    made = manifest_path.with_suffix(".json.new")
    with open(made, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    made.replace(manifest_path)
    return entry
