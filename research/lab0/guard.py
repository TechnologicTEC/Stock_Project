"""
The scratch-database guard.

Research code runs the engine's own reconstruction functions unmodified, and
those write caches (`api_cache`, `price_cache`) to whatever database the app is
pointed at. This module points the app at a throwaway SQLite file under
research/data/scratch/ and refuses to carry on if it is pointed anywhere else.

Use, as the FIRST lines of every research script, before any `engine` or `db`
import:

    from research.lab0 import guard
    guard.use_scratch()

and again before a run reports anything:

    guard.assert_scratch()

Why the order matters: `engine/config.py` loads `.env` into os.environ at
import, and `.env` carries its own DATABASE_URL (a Postgres URL on this machine,
measured 2 Dec 2026). python-dotenv does not override a variable that is already
set, so setting ours first is what makes it win, here and in any child process
that inherits the environment. That is why this module imports nothing from
`engine` or `db` at the top.

`db.session.describe_connection()` cannot be the check: it reports every SQLite
file the same way, so db/investment.db would look exactly like the scratch file.
The check here compares the engine's actual file path.
"""
from __future__ import annotations

import os
from pathlib import Path

SCRATCH_DB = Path(__file__).resolve().parents[1] / "data" / "scratch" / "lab.db"


class NotScratchError(RuntimeError):
    """The app is pointed at something other than the scratch file."""


def scratch_url(path: Path = SCRATCH_DB) -> str:
    """The absolute SQLite URL for `path`. Absolute, because a relative SQLite
    URL names a different file from every working directory."""
    return f"sqlite:///{Path(path).resolve().as_posix()}"


def use_scratch(path: Path = SCRATCH_DB):
    """Point the app at the scratch file, create its tables, and return the
    engine. Raises NotScratchError if the app ends up anywhere else."""
    path = Path(path).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    url = scratch_url(path)
    os.environ["DATABASE_URL"] = url  # before the engine imports: see the module docstring

    from db import session as db_session

    db_session.configure(url)
    assert_scratch(path)
    db_session.init_db()
    assert_scratch(path)
    return db_session.get_engine()


def assert_scratch(path: Path = SCRATCH_DB) -> None:
    """Raise NotScratchError unless the app's live engine is the scratch file."""
    from db import session as db_session

    path = Path(path).resolve()
    url = db_session.get_engine().url
    backend = url.get_backend_name()
    if backend != "sqlite":
        raise NotScratchError(
            f"The app is connected to a {backend} database, not the scratch file {path}. "
            "Refusing to run research code against it.")
    database = url.database
    if not database or database == ":memory:" or Path(database).resolve() != path:
        raise NotScratchError(
            f"The app is connected to SQLite at {database or 'an in-memory database'}, "
            f"not the scratch file {path}. Refusing to run research code against it.")
