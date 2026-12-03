"""
The scratch-database guard: research code runs the engine's own reconstruction
functions, and those write caches to whatever database the app is pointed at.
The guard is what keeps that pointed at a throwaway file under research/data/
and nowhere else: not production, not db/investment.db.
"""
from __future__ import annotations

import sqlite3
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pytest

from db import session as db_session
from db.models import ApiCache
from research.lab0 import guard

REPO = Path(__file__).resolve().parents[2]


@pytest.fixture(autouse=True)
def restore_database_url(monkeypatch):
    """use_scratch sets DATABASE_URL in os.environ on purpose (a spawned child
    must inherit it). Registering the key with monkeypatch puts back whatever
    was there before, after each test."""
    monkeypatch.delenv("DATABASE_URL", raising=False)


def test_the_test_suites_in_memory_database_is_not_the_scratch_file(tmp_path):
    # conftest has already pointed the app at sqlite:///:memory:
    with pytest.raises(guard.NotScratchError):
        guard.assert_scratch(tmp_path / "lab.db")


def test_another_sqlite_file_is_not_the_scratch_file(tmp_path):
    """The case describe_connection() cannot see: it reports every SQLite file
    the same way, so db/investment.db would look exactly like the scratch file."""
    other = tmp_path / "investment.db"
    db_session.configure(f"sqlite:///{other.as_posix()}")

    with pytest.raises(guard.NotScratchError):
        guard.assert_scratch(tmp_path / "lab.db")


def test_a_postgres_url_is_not_the_scratch_file(tmp_path):
    # Never connects: the engine is lazy and the guard only reads its URL.
    db_session.configure("postgresql://someone:secret@127.0.0.1:1/postgres")

    with pytest.raises(guard.NotScratchError) as refused:
        guard.assert_scratch(tmp_path / "lab.db")

    assert "secret" not in str(refused.value)


def test_use_scratch_points_the_app_at_the_scratch_file_and_creates_its_folder(tmp_path):
    scratch = tmp_path / "not" / "there" / "yet" / "lab.db"

    guard.use_scratch(scratch)

    assert Path(db_session.get_engine().url.database).resolve() == scratch.resolve()
    assert scratch.parent.is_dir()
    guard.assert_scratch(scratch)  # does not raise


def test_a_cache_write_after_use_scratch_lands_in_the_scratch_file(tmp_path):
    scratch = tmp_path / "lab.db"
    guard.use_scratch(scratch)

    with db_session.get_session() as session:
        session.add(ApiCache(cache_key="guard:probe", value_json='{"ok": true}',
                             fetched_at=datetime(2026, 12, 2, 1, 2, 3)))
    db_session.get_engine().dispose()

    with sqlite3.connect(scratch) as raw:
        rows = raw.execute("select cache_key, value_json from api_cache").fetchall()
    assert rows == [("guard:probe", '{"ok": true}')]


def test_a_relative_scratch_path_is_pinned_to_an_absolute_file(tmp_path, monkeypatch):
    """A relative SQLite URL means a different file from every working
    directory, which is how a run from scripts/ would quietly use another
    database than a run from the repo root."""
    monkeypatch.chdir(tmp_path)
    guard.use_scratch(Path("lab.db"))
    monkeypatch.chdir(tmp_path.parent)

    assert Path(db_session.get_engine().url.database) == (tmp_path / "lab.db").resolve()
    guard.assert_scratch(tmp_path / "lab.db")


def test_in_a_fresh_process_the_scratch_file_wins_over_dot_env(tmp_path):
    """engine/config.py loads .env at import, and .env carries its own
    DATABASE_URL. Importing the guard must not import the engine (or .env is
    read first), and once use_scratch has run, importing the engine must not
    move the app off the scratch file. The environment variable is what a
    spawned child process inherits, so it has to say scratch too."""
    scratch = tmp_path / "lab.db"
    program = "\n".join([
        "import os, sys",
        "from pathlib import Path",
        "from research.lab0 import guard",
        "early = [m for m in ('db.session', 'engine.config') if m in sys.modules]",
        f"guard.use_scratch(Path(r'{scratch}'))",
        "from engine import config",
        "from engine import cache",
        "from db import session",
        "print('EARLY', early)",
        "print('ENGINE', Path(session.get_engine().url.database).resolve())",
        "print('ENV', os.environ['DATABASE_URL'])",
    ])

    done = subprocess.run([sys.executable, "-c", program], cwd=REPO,
                          capture_output=True, text=True, timeout=120)

    assert done.returncode == 0, done.stderr
    lines = dict(line.split(" ", 1) for line in done.stdout.strip().splitlines())
    assert lines["EARLY"] == "[]"
    assert Path(lines["ENGINE"]) == scratch.resolve()
    assert lines["ENV"] == f"sqlite:///{scratch.resolve().as_posix()}"
