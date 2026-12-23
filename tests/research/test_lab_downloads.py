"""
A file downloaded once and never again silently (the owner, 7 Dec 2026, on the
Kenneth French factor files: "Keep the file with its download date and hash in
a manifest; never download it again silently", and: "both, one manifest, each
file with its own date and hash").
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone

import pytest

from research.lab import downloads

FIVE = {"name": "five.zip", "url": "https://example.test/ftp/five.zip", "what": "five factors, daily"}
MOM = {"name": "mom.zip", "url": "https://example.test/ftp/mom.zip", "what": "momentum, daily"}
AT = datetime(2026, 12, 8, 22, 30, 5, tzinfo=timezone.utc)


def _getter(body: bytes, asked: list):
    def get(url: str) -> bytes:
        asked.append(url)
        return body
    return get


def test_a_file_is_saved_with_its_own_address_time_size_and_hash(tmp_path):
    asked = []
    manifest = tmp_path / "MANIFEST.json"

    entry = downloads.fetch_once(FIVE, tmp_path, manifest, get=_getter(b"five-bytes", asked), now=lambda: AT)

    assert asked == ["https://example.test/ftp/five.zip"]
    assert (tmp_path / "five.zip").read_bytes() == b"five-bytes"
    assert entry == {"file": "five.zip", "url": "https://example.test/ftp/five.zip", "what": "five factors, daily",
                     "downloaded_at_utc": "2026-12-08T22:30:05+00:00", "bytes": 10,
                     "sha256": hashlib.sha256(b"five-bytes").hexdigest()}
    assert json.loads(manifest.read_text(encoding="utf-8"))["files"] == [entry]
    assert downloads.held(manifest) == {"five.zip": entry}


def test_two_files_share_one_manifest_and_each_keeps_its_own_time(tmp_path):
    manifest = tmp_path / "MANIFEST.json"
    later = datetime(2026, 12, 8, 22, 31, 0, tzinfo=timezone.utc)

    downloads.fetch_once(FIVE, tmp_path, manifest, get=_getter(b"five-bytes", []), now=lambda: AT)
    downloads.fetch_once(MOM, tmp_path, manifest, get=_getter(b"mom", []), now=lambda: later)

    got = downloads.held(manifest)
    assert list(got) == ["five.zip", "mom.zip"]
    assert (got["five.zip"]["downloaded_at_utc"], got["mom.zip"]["downloaded_at_utc"]) == ("2026-12-08T22:30:05+00:00", "2026-12-08T22:31:00+00:00")
    assert got["mom.zip"]["bytes"] == 3 and got["mom.zip"]["sha256"] == hashlib.sha256(b"mom").hexdigest()


def test_a_file_the_manifest_holds_is_refused_and_nothing_is_asked_for(tmp_path):
    manifest, asked = tmp_path / "MANIFEST.json", []
    downloads.fetch_once(FIVE, tmp_path, manifest, get=_getter(b"five-bytes", asked), now=lambda: AT)

    with pytest.raises(downloads.AlreadyHeld, match="five.zip"):
        downloads.fetch_once(FIVE, tmp_path, manifest, get=_getter(b"a newer copy", asked), now=lambda: AT)

    assert asked == ["https://example.test/ftp/five.zip"]                       # asked once, the first time
    assert (tmp_path / "five.zip").read_bytes() == b"five-bytes"                # and the first copy is still the copy


def test_a_file_on_disk_that_no_manifest_records_is_not_written_over(tmp_path):
    (tmp_path / "five.zip").write_bytes(b"something nobody recorded")
    asked = []

    with pytest.raises(FileExistsError):
        downloads.fetch_once(FIVE, tmp_path, tmp_path / "MANIFEST.json", get=_getter(b"five-bytes", asked), now=lambda: AT)

    assert asked == []                                                           # found before any call
    assert (tmp_path / "five.zip").read_bytes() == b"something nobody recorded"
    assert downloads.held(tmp_path / "MANIFEST.json") == {}


def test_the_dry_runs_count_is_the_files_the_manifest_does_not_hold(tmp_path):
    manifest = tmp_path / "MANIFEST.json"

    assert downloads.to_fetch([FIVE, MOM], manifest) == [FIVE, MOM]              # no manifest yet: both
    downloads.fetch_once(FIVE, tmp_path, manifest, get=_getter(b"five-bytes", []), now=lambda: AT)
    assert downloads.to_fetch([FIVE, MOM], manifest) == [MOM]


def test_an_empty_answer_is_an_error_and_is_not_recorded(tmp_path):
    manifest = tmp_path / "MANIFEST.json"

    with pytest.raises(ValueError, match="empty"):
        downloads.fetch_once(FIVE, tmp_path, manifest, get=_getter(b"", []), now=lambda: AT)

    assert not (tmp_path / "five.zip").exists() and downloads.held(manifest) == {}
