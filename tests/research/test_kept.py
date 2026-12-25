"""
What the research tests keep for one another (tests/research/kept.py): a folder is written out as it was, for each test that
asks, and nothing done to one copy is in the next. The same of the repositories made from it, and of the made-up names WS-06's
tests are handed.
"""
from __future__ import annotations

import pytest

from research.lab import registry
from tests.research import test_lab_registered as registered, test_lab_registry as registry_check
from tests.research.kept import Folder
from tests.research.test_lab_registered import _git


def test_a_folder_is_written_out_as_it_was_its_empty_folders_too(tmp_path):
    was = tmp_path / "was"
    (was / "refs" / "tags").mkdir(parents=True)
    (was / "a.txt").write_bytes(b"one\r\ntwo\n\x00")
    kept = Folder.read(was)
    (was / "a.txt").write_bytes(b"changed since")

    for name in ("one", "two"):
        made = kept.write(tmp_path / name)
        assert (made / "refs" / "tags").is_dir() and (made / "a.txt").read_bytes() == b"one\r\ntwo\n\x00"
        (made / "a.txt").write_bytes(b"changed by a test")


def test_a_file_already_there_is_never_written_over(tmp_path):
    (tmp_path / "was").mkdir()
    (tmp_path / "was" / "a.txt").write_bytes(b"kept")
    kept = Folder.read(tmp_path / "was")

    with pytest.raises(FileExistsError):
        kept.write(tmp_path / "was")


@pytest.mark.parametrize("make", [lambda root: registered._repo(root, {"ws_06.yaml": registered.WS06}) / "ws_06.yaml",
                                  lambda root: registry_check._file(root, registry_check.GOOD)], ids=["_repo", "_file"])
def test_a_repository_written_out_is_one_git_reads_as_its_own_and_a_change_to_it_stays_there(tmp_path, make):
    first, second = make(tmp_path / "a"), make(tmp_path / "b")
    head = _git(first.parent, "rev-parse", "HEAD")
    assert _git(second.parent, "rev-parse", "HEAD") == head and _git(first.parent, "status", "--porcelain") == ""
    assert _git(first.parent, "fsck", "--strict") == ""

    first.write_text("changed\n", encoding="utf-8")
    _git(first.parent, "commit", "-q", "-a", "-m", "a change")
    third = make(tmp_path / "c")

    assert _git(first.parent, "rev-parse", "HEAD") != head
    assert _git(second.parent, "rev-parse", "HEAD") == _git(third.parent, "rev-parse", "HEAD") == head
    assert second.read_bytes() == third.read_bytes() != first.read_bytes()
    assert registry.not_committed(third) is None


def test_a_made_up_name_handed_to_one_test_is_not_the_one_handed_to_the_next(tmp_path):
    from tests.research.ws_06 import made_up

    closes = {"AAA": made_up.walk(1), "BBB": made_up.walk(2)}
    first = made_up.view(tmp_path / "a", closes).name("AAA")
    was = first.prices.copy()
    first.prices.iloc[:, :] = -1.0
    first.notes["put here"] = "by a test"
    again = made_up.view(tmp_path / "b", closes).name("AAA")

    assert again.prices.equals(was) and "put here" not in again.notes and max(again.prices.index) == made_up.AS_OF
    assert (tmp_path / "a" / "first").is_dir() and not list((tmp_path / "b" / "first").rglob("*AAA*"))        # read from files once
    other = made_up.view(tmp_path / "c", {"AAA": made_up.walk(3)}).name("AAA")
    assert not other.prices.equals(was)                                                                    # other closes: read again
