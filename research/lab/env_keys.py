"""
The few settings a research pull needs, and nothing else (the owner, 4 Dec 2026).

A working copy has no .env. The settings a pull needs are in the main folder's
.env, beside the PRODUCTION database address and every other secret. So this
module reads that file line by line and takes ONLY the lines named below. No
other line is parsed, kept or put into the environment. In particular
DATABASE_URL is never read from it: the scratch database is set first, by
research.lab0.guard.

Two readers, each for one kind of pull, each allowed by the owner by name:

- the price pull: the two Alpaca market-data keys (never a bot account's);
- the SEC step: the one line that says who is asking, which SEC requires.

Where the file is comes from one setting, so no path to a user's folder is
written in the repo:

    RESEARCH_ENV_FILE=<the main folder's .env>

Nothing here prints a value or puts one in an error message.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

NAMES = ("ALPACA_API_KEY", "ALPACA_SECRET_KEY")       # the market-data pair; never a bot account's
SEC_NAME = "EDGAR_USER_AGENT"                         # who is asking; SEC refuses requests without it
ENV_FILE_SETTING = "RESEARCH_ENV_FILE"


class KeysMissing(RuntimeError):
    """A setting the pull needs is not there. The message names it and shows no value."""


def _read(env_file: Path, names: tuple[str, ...]) -> dict[str, str]:
    """{name: value} for exactly `names`. Every other line is skipped unread."""
    wanted = re.compile(r"^\s*(?:export\s+)?(" + "|".join(re.escape(n) for n in names) + r")\s*=\s*(.*?)\s*$")
    found: dict[str, str] = {}
    with open(env_file, encoding="utf-8") as handle:          # FileNotFoundError if it is not there
        for line in handle:
            match = wanted.match(line)
            if not match:
                continue                                       # not one of the names: not looked at
            value = match.group(2)
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            found[match.group(1)] = value
    missing = [name for name in names if not found.get(name)]
    if missing:
        raise KeysMissing(f"{', '.join(missing)} not found, or empty, in the file named by {ENV_FILE_SETTING}.")
    return {name: found[name] for name in names}


def _file(env_file: Path | None, names: tuple[str, ...]) -> Path:
    if env_file is not None:
        return Path(env_file)
    setting = os.environ.get(ENV_FILE_SETTING, "").strip()
    if not setting:
        raise KeysMissing(f"Set {ENV_FILE_SETTING} to the .env file that holds {' and '.join(names)}.")
    return Path(setting)


def _load(env_file: Path | None, names: tuple[str, ...]) -> list[str]:
    """Read all of `names` first, then set them, so a missing one leaves the
    environment as it was. Returns the NAMES set, never a value."""
    values = _read(_file(env_file, names), names)
    for name, value in values.items():
        os.environ[name] = value
    return list(values)


def read_alpaca_keys(env_file: Path) -> dict[str, str]:
    """{name: value} for exactly the two market-data keys in `env_file`."""
    return _read(Path(env_file), NAMES)


def load_alpaca_keys(env_file: Path | None = None) -> list[str]:
    """Put the two market-data keys into this process's environment. Nothing else is set."""
    return _load(env_file, NAMES)


def read_sec_identity(env_file: Path) -> str:
    """The one line that says who is asking SEC."""
    return _read(Path(env_file), (SEC_NAME,))[SEC_NAME]


def load_sec_identity(env_file: Path | None = None) -> list[str]:
    """Put that one line into this process's environment. Nothing else is set."""
    return _load(env_file, (SEC_NAME,))
