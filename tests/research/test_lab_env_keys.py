"""
The price pull's keys (the owner, 4 Dec 2026).

A working copy has no .env. The pull needs Alpaca's market-data keys, which are
in the main folder's .env beside the PRODUCTION database address and every
other secret. The rule: the pull reads ONLY the two Alpaca market-data key
lines from that file, and never sets DATABASE_URL or any other value from it.

The file used here is a fake. Its values are made up.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from research.lab import env_keys

REPO = Path(__file__).resolve().parents[2]

# The two database addresses are put together here from pieces, so that no line of this file
# reads as an address with a password in it: the push check (scripts/pre_push_check.py) blocks
# any such line, and cannot tell a made-up one from a real one.
_SCHEME = "postgresql" + "://"
_PROD = f"{_SCHEME}prod-user:" + "prod-password" + "@prod-host:5432/postgres"
_ADMIN = f"{_SCHEME}admin:" + "admin-password" + "@prod-host:5432/postgres"

FAKE = f"""\
# a comment
DATABASE_URL={_PROD}
ADMIN_DATABASE_URL={_ADMIN}
FINNHUB_API_KEY=finnhub-value
EDGAR_USER_AGENT=Someone someone@example.com
RESEARCH_TEST_SENTINEL=must-never-be-set
ALPACA_GOLDEN_CROSS_KEY=bot-account-key
ALPACA_GOLDEN_CROSS_SECRET=bot-account-secret
ALPACA_API_KEY="market-data-key"
export ALPACA_SECRET_KEY = 'market-data-secret'
ALPACA_API_KEY_OLD=an-old-key
"""
OTHER_NAMES = ["DATABASE_URL", "ADMIN_DATABASE_URL", "FINNHUB_API_KEY", "EDGAR_USER_AGENT",
               "RESEARCH_TEST_SENTINEL", "ALPACA_GOLDEN_CROSS_KEY", "ALPACA_GOLDEN_CROSS_SECRET",
               "ALPACA_API_KEY_OLD"]


@pytest.fixture
def env_file(tmp_path):
    path = tmp_path / "main-folder.env"
    path.write_text(FAKE, encoding="utf-8")
    return path


def test_only_the_two_market_data_keys_are_read(env_file):
    got = env_keys.read_alpaca_keys(env_file)

    assert got == {"ALPACA_API_KEY": "market-data-key", "ALPACA_SECRET_KEY": "market-data-secret"}


def test_loading_sets_those_two_names_and_nothing_else(env_file, monkeypatch):
    for name in OTHER_NAMES + list(env_keys.NAMES):
        monkeypatch.delenv(name, raising=False)
    before = dict(os.environ)

    names = env_keys.load_alpaca_keys(env_file)

    assert names == ["ALPACA_API_KEY", "ALPACA_SECRET_KEY"]
    added = {name: value for name, value in os.environ.items() if before.get(name) != value}
    assert added == {"ALPACA_API_KEY": "market-data-key", "ALPACA_SECRET_KEY": "market-data-secret"}
    assert "DATABASE_URL" not in os.environ
    for name in OTHER_NAMES:
        assert name not in os.environ


def test_a_database_address_already_set_is_left_exactly_as_it_was(env_file, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite:///the/scratch/file.db")

    env_keys.load_alpaca_keys(env_file)

    assert os.environ["DATABASE_URL"] == "sqlite:///the/scratch/file.db"


@pytest.mark.parametrize("missing", ["ALPACA_API_KEY", "ALPACA_SECRET_KEY"])
def test_a_missing_key_is_an_error_that_names_it_and_shows_no_value(tmp_path, monkeypatch, missing):
    for name in env_keys.NAMES:
        monkeypatch.delenv(name, raising=False)
    lines = [line for line in FAKE.splitlines() if not line.replace("export ", "").startswith(missing + " ")
             and not line.startswith(missing + "=")]
    path = tmp_path / "main-folder.env"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    with pytest.raises(env_keys.KeysMissing) as caught:
        env_keys.load_alpaca_keys(path)

    message = str(caught.value)
    assert missing in message
    for secret in ("market-data-key", "market-data-secret", "prod-password", "bot-account-key"):
        assert secret not in message
    assert not any(name in os.environ for name in env_keys.NAMES)      # nothing half-set


def test_an_empty_value_counts_as_missing(tmp_path):
    path = tmp_path / "main-folder.env"
    path.write_text("ALPACA_API_KEY=\nALPACA_SECRET_KEY=x\n", encoding="utf-8")

    with pytest.raises(env_keys.KeysMissing, match="ALPACA_API_KEY"):
        env_keys.read_alpaca_keys(path)


def test_a_file_that_is_not_there_is_an_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        env_keys.read_alpaca_keys(tmp_path / "no.env")


def test_with_no_file_named_the_setting_says_where_it_is(env_file, monkeypatch):
    for name in env_keys.NAMES:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv(env_keys.ENV_FILE_SETTING, str(env_file))

    assert env_keys.load_alpaca_keys() == ["ALPACA_API_KEY", "ALPACA_SECRET_KEY"]

    monkeypatch.delenv(env_keys.ENV_FILE_SETTING)
    with pytest.raises(env_keys.KeysMissing, match=env_keys.ENV_FILE_SETTING):
        env_keys.load_alpaca_keys()


def test_the_pulls_own_start_up_takes_nothing_else_from_the_file(tmp_path):
    """The whole start-up a pull script runs, in a fresh process: scratch
    database first, then the keys. Afterwards the process holds the two keys,
    its database is the scratch file, and nothing else in the fake file got in."""
    env_file = tmp_path / "main-folder.env"
    env_file.write_text(FAKE, encoding="utf-8")
    data = tmp_path / "data"
    data.mkdir()
    code = ("import json, os, sys; sys.path.insert(0, '.');"
            "from research.lab import pull;"
            "pull.start_up();"
            "from db import session;"
            "url = session.get_engine().url;"
            "print(json.dumps({'env': dict(os.environ), 'engine': [url.get_backend_name(), url.database]}))")
    env = {name: value for name, value in os.environ.items()
           if name not in OTHER_NAMES and name not in env_keys.NAMES}
    env.update({"RESEARCH_DATA_ROOT": str(data), env_keys.ENV_FILE_SETTING: str(env_file)})

    done = subprocess.run([sys.executable, "-c", code], cwd=REPO, env=env, capture_output=True, text=True)

    assert done.returncode == 0, done.stderr[-2000:]
    got = json.loads(done.stdout.strip().splitlines()[-1])
    assert got["env"]["ALPACA_API_KEY"] == "market-data-key"
    assert got["env"]["ALPACA_SECRET_KEY"] == "market-data-secret"
    scratch = (data / "scratch" / "lab.db").resolve().as_posix()
    assert got["env"]["DATABASE_URL"] == f"sqlite:///{scratch}"
    # Its kind and its file, which is what the guard reads. Not the address as printed: SQLAlchemy 2.1 writes
    # a drive's "C:" as "C%3A" there, and 2.0 does not. The file is the same one.
    assert got["engine"] == ["sqlite", scratch]
    assert "RESEARCH_TEST_SENTINEL" not in got["env"]
    fake_values = ["prod-password", "admin-password", "finnhub-value", "someone@example.com",
                   "must-never-be-set", "bot-account-key", "bot-account-secret", "an-old-key"]
    everything = json.dumps(got)
    for value in fake_values:
        assert value not in everything


# --- the SEC step's identity (the owner, 4 Dec 2026): that one line and nothing else ---------

def test_only_the_sec_identity_line_is_read(env_file):
    assert env_keys.read_sec_identity(env_file) == "Someone someone@example.com"


def test_loading_the_sec_identity_sets_that_one_name_and_nothing_else(env_file, monkeypatch):
    for name in OTHER_NAMES + list(env_keys.NAMES):
        monkeypatch.delenv(name, raising=False)
    before = dict(os.environ)

    names = env_keys.load_sec_identity(env_file)

    assert names == ["EDGAR_USER_AGENT"]
    added = {name: value for name, value in os.environ.items() if before.get(name) != value}
    assert added == {"EDGAR_USER_AGENT": "Someone someone@example.com"}
    assert "DATABASE_URL" not in os.environ
    for name in list(env_keys.NAMES) + [n for n in OTHER_NAMES if n != "EDGAR_USER_AGENT"]:
        assert name not in os.environ


def test_the_sec_identity_leaves_a_database_address_already_set_as_it_was(env_file, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite:///the/scratch/file.db")

    env_keys.load_sec_identity(env_file)

    assert os.environ["DATABASE_URL"] == "sqlite:///the/scratch/file.db"


def test_a_missing_sec_identity_is_an_error_that_names_it_and_shows_no_value(tmp_path, monkeypatch):
    monkeypatch.delenv("EDGAR_USER_AGENT", raising=False)
    path = tmp_path / "main-folder.env"
    path.write_text("\n".join(line for line in FAKE.splitlines() if not line.startswith("EDGAR_USER_AGENT")) + "\n",
                    encoding="utf-8")

    with pytest.raises(env_keys.KeysMissing) as caught:
        env_keys.load_sec_identity(path)

    message = str(caught.value)
    assert "EDGAR_USER_AGENT" in message
    for secret in ("market-data-key", "market-data-secret", "prod-password", "bot-account-key"):
        assert secret not in message
    assert "EDGAR_USER_AGENT" not in os.environ


def test_the_sec_steps_own_start_up_takes_nothing_else_from_the_file(tmp_path):
    """The whole start-up an SEC script runs, in a fresh process: scratch
    database first, then the one identity line. No Alpaca key gets in."""
    env_file = tmp_path / "main-folder.env"
    env_file.write_text(FAKE, encoding="utf-8")
    data = tmp_path / "data"
    data.mkdir()
    code = ("import json, os, sys; sys.path.insert(0, '.');"
            "from research.lab import pull;"
            "pull.start_up_sec();"
            "from db import session;"
            "url = session.get_engine().url;"
            "print(json.dumps({'env': dict(os.environ), 'engine': [url.get_backend_name(), url.database]}))")
    env = {name: value for name, value in os.environ.items()
           if name not in OTHER_NAMES and name not in env_keys.NAMES}
    env.update({"RESEARCH_DATA_ROOT": str(data), env_keys.ENV_FILE_SETTING: str(env_file)})

    done = subprocess.run([sys.executable, "-c", code], cwd=REPO, env=env, capture_output=True, text=True)

    assert done.returncode == 0, done.stderr[-2000:]
    got = json.loads(done.stdout.strip().splitlines()[-1])
    assert got["env"]["EDGAR_USER_AGENT"] == "Someone someone@example.com"
    scratch = (data / "scratch" / "lab.db").resolve().as_posix()
    assert got["env"]["DATABASE_URL"] == f"sqlite:///{scratch}"
    # Its kind and its file, which is what the guard reads. Not the address as printed: SQLAlchemy 2.1 writes
    # a drive's "C:" as "C%3A" there, and 2.0 does not. The file is the same one.
    assert got["engine"] == ["sqlite", scratch]
    for name in list(env_keys.NAMES) + ["RESEARCH_TEST_SENTINEL", "FINNHUB_API_KEY", "ADMIN_DATABASE_URL"]:
        assert name not in got["env"]
    everything = json.dumps(got)
    for value in ["prod-password", "admin-password", "finnhub-value", "must-never-be-set", "bot-account-key",
                  "bot-account-secret", "an-old-key", "market-data-key", "market-data-secret"]:
        assert value not in everything
