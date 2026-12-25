"""
What the research tests make once in a process and hand out again: a folder of files, a small git repository above all.

THE RULE (25 Dec 2026, the faster hook): nothing one test does to what it was handed can be seen by another. So a folder is
kept as the BYTES of its files, which nothing can change, and each test gets files of its own written from them. No test is
handed a path into anything kept. What is kept is made by the same code a test would run for itself, with real git.

A kept repository has one commit for every test it is written out for: tests that made their own had one each. Its empty
folders are kept too: git does not take a folder without refs/ for a repository.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Folder:
    """A folder as it was when it was read: its folders' names, and its files with their bytes."""
    folders: tuple[str, ...]
    files: tuple[tuple[str, bytes], ...]

    @classmethod
    def read(cls, root) -> "Folder":
        root, folders, files = Path(root), [], []
        for path in sorted(root.rglob("*")):
            name = path.relative_to(root).as_posix()
            if path.is_dir():
                folders.append(name)
            else:
                files.append((name, path.read_bytes()))
        return cls(tuple(folders), tuple(files))

    def write(self, root) -> Path:
        """The folder's files as new files under `root`. A file already there is an error, never written over."""
        root = Path(root)
        root.mkdir(parents=True, exist_ok=True)
        for name in self.folders:
            (root / name).mkdir(parents=True, exist_ok=True)
        for name, held in self.files:
            with open(root / name, "xb") as handle:
                handle.write(held)
        return root
