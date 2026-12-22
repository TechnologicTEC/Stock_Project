"""
Where the lab's data is.

Research code lives in a git working copy. The research data (raw downloads,
panels, the scratch database) is git-ignored and exists in one folder on one
PC. One setting says where that folder is:

    RESEARCH_DATA_ROOT=<the folder that holds raw/, panels/ and scratch/>

With no setting, it is this repo's own research/data/.

A folder that is not there is an error, never an empty answer. An empty answer
would look like "no data" and be reported as low coverage.
"""
from __future__ import annotations

import os
from pathlib import Path

ENV = "RESEARCH_DATA_ROOT"
_OWN = Path(__file__).resolve().parents[1] / "data"


class DataMissingError(FileNotFoundError):
    """A data folder or file the lab was told to read is not there."""


def data_root() -> Path:
    """The folder that holds raw/, panels/ and scratch/. It must exist."""
    setting = os.environ.get(ENV, "").strip()
    root = Path(setting) if setting else _OWN
    if not root.is_dir():
        raise DataMissingError(
            f"The research data folder {root} is not there. "
            f"Set {ENV} to the folder that holds raw/, panels/ and scratch/.")
    return root


def raw(*parts: str) -> Path:
    """A path under raw/ (downloads, saved once with a manifest)."""
    return data_root().joinpath("raw", *parts)


def panels(*parts: str) -> Path:
    """A path under panels/ (tables the lab builds)."""
    return data_root().joinpath("panels", *parts)


def scratch_db() -> Path:
    """The scratch SQLite file. Pass it to research.lab0.guard.use_scratch()."""
    return data_root() / "scratch" / "lab.db"


def must_exist(path: Path) -> Path:
    """`path`, or DataMissingError if it is not there. Use it on anything read."""
    if not Path(path).exists():
        raise DataMissingError(f"{path} is not there. Nothing was read; this is not an empty result.")
    return Path(path)
