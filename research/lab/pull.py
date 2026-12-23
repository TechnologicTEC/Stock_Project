"""
The rules of a research data pull (the owner, 4 Dec 2026).

- START-UP. The scratch database first, then the two Alpaca market-data keys
  from the main folder's .env and nothing else from it (research.lab.env_keys).
- WINDOW. Calls are made only between noon and midnight New Zealand time,
  clear of the live jobs on the same key: the bots at 1:30am and 10:45am NZ,
  the cache warm-up at 10:30am, the weekend screen at 2:10am.
- PACE. No faster than 100 calls a minute, half of Alpaca's limit of 200.
- AS-OF DAYS. A past member is asked for only as of days when it still traded:
  15 and 45 days before the change log removes it, never the removal day
  itself (registry WS00-H2016: gate_0_result found that a day after the last
  trade can return another company's bars). Two answers must be one series
  (research.lab0.past_prices.same_series). Alpaca's first bar is 4 January
  2016, so no as-of day is earlier than that.

Nothing here makes a call. The functions are pure so the rules can be tested.
"""
from __future__ import annotations

import contextlib
import os
import time as _time
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

NZ = ZoneInfo("Pacific/Auckland")
WINDOW_OPENS_HOUR = 12                    # noon NZ; the window closes at midnight
MAX_CALLS_A_MINUTE = 100                  # half of Alpaca's 200 (research/data/LIMITS.md)
FIRST_BAR = date(2016, 1, 4)              # Alpaca's first daily bar (measured 3 Dec 2026)
ASOF_DAYS_BEFORE_REMOVAL = (15, 45)
SERIES = ("raw", "split", "all")


DRY_RUN_FLAGS = ("--dry-run", "--count-only")


class DryRunCallError(RuntimeError):
    """A dry run tried to reach the network. Nothing was sent."""


@contextlib.contextmanager
def no_network():
    """Inside this, every attempt to open a network connection fails with DryRunCallError, whatever
    library makes it: the three ways Python opens one (looking a name up, socket.create_connection,
    a socket's own connect) are replaced, and put back afterwards.

    Why (the owner, 5 Dec 2026): a dry run is there to count the calls a real run would make. One fetched
    six filing lists from SEC while it counted. A dry run that can reach the network is not one."""
    import socket

    def refuse(*args, **kwargs):
        raise DryRunCallError("this is a dry run and it tried to reach the network; a dry run counts the calls, "
                              "it does not make them. Nothing was sent.")

    saved = (socket.create_connection, socket.getaddrinfo, socket.socket.__dict__.get("connect"),
             socket.socket.__dict__.get("connect_ex"))
    socket.create_connection, socket.getaddrinfo = refuse, refuse
    socket.socket.connect = socket.socket.connect_ex = refuse
    try:
        yield
    finally:
        socket.create_connection, socket.getaddrinfo = saved[0], saved[1]
        for name, original in (("connect", saved[2]), ("connect_ex", saved[3])):
            if original is None:
                delattr(socket.socket, name)
            else:
                setattr(socket.socket, name, original)


def no_network_on_a_dry_run(argv: list[str]):
    """no_network() when the script was started as a dry run (--dry-run or --count-only among its
    arguments); nothing otherwise. Every script with a dry run wraps its whole run in this, so the
    rule does not rest on each branch of each script being written carefully
    (tests/research/test_lab_pull.py checks that every one does)."""
    return no_network() if any(flag in argv for flag in DRY_RUN_FLAGS) else contextlib.nullcontext()


def start_up() -> None:
    """What every pull script runs first, in this order."""
    from research.lab import env_keys, paths
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())          # sets DATABASE_URL to the scratch file, and proves it
    env_keys.load_alpaca_keys()                    # the two market-data keys, nothing else
    os.environ["PRICE_HISTORY_SOURCE"] = "alpaca"
    guard.assert_scratch(paths.scratch_db())


def start_up_sec() -> None:
    """What every SEC script runs first: the scratch database, then the one line
    that says who is asking (SEC requires it) and nothing else from the file.
    No Alpaca key is read."""
    from research.lab import env_keys, paths
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    env_keys.load_sec_identity()
    guard.assert_scratch(paths.scratch_db())


def in_window(now: datetime) -> bool:
    """True from noon up to, not including, midnight New Zealand time."""
    if now.tzinfo is None:
        raise ValueError("a time with no zone cannot be placed in New Zealand time")
    return now.astimezone(NZ).hour >= WINDOW_OPENS_HOUR


class Pacer:
    """Holds calls to `per_minute`. Call wait() before each one."""

    def __init__(self, per_minute: int = MAX_CALLS_A_MINUTE, *, clock=_time.monotonic, sleep=_time.sleep):
        if not 0 < per_minute <= MAX_CALLS_A_MINUTE:
            raise ValueError(f"the pace must be between 1 and {MAX_CALLS_A_MINUTE} calls a minute")
        self._gap, self._clock, self._sleep = 60.0 / per_minute, clock, sleep
        self._last: float | None = None
        self.calls = 0

    def wait(self) -> None:
        if self._last is not None:
            short = self._gap - (self._clock() - self._last)
            if short > 0:
                self._sleep(short)
        self._last = self._clock()
        self.calls += 1


def asof_days(removed: date) -> list[date]:
    """The days a past member is asked "as of": 15 and 45 days before the log
    removes it, none earlier than Alpaca's first bar, each once."""
    out = []
    for days in ASOF_DAYS_BEFORE_REMOVAL:
        day = max(removed - timedelta(days=days), FIRST_BAR)
        if day not in out:
            out.append(day)
    return out


def alpaca_symbol(ticker: str) -> str:
    """Alpaca writes a share class with a dot (BRK.B); the project's keys use a dash."""
    return ticker.replace("-", ".")


def build_jobs(known: list[dict], new: list[dict], *, leave_out: dict[str, str] | None = None) -> list[dict]:
    """One job per name: {"key", "symbol", "asofs", "kind"}.

    known      [{"key", "symbol", "asof"}] exactly as Phase 0 asked for the name
               (its saved request), so the two pulls are the same company.
    new        names Phase 0 never met, from membership_2016.json: asked by the
               ticker the log removed them under, on their as-of days.
    leave_out  {key: why} for names that are not asked for at all. The caller
               reports them by name.
    """
    leave_out = leave_out or {}
    jobs = []
    for row in known:
        if row["key"] in leave_out:
            continue
        asof = date.fromisoformat(row["asof"]) if row.get("asof") else None
        jobs.append({"key": row["key"], "symbol": row["symbol"], "asofs": [asof], "kind": "known"})
    for row in new:
        if row["key"] in leave_out:
            continue
        removal = row["last_removal"]
        ticker = removal.get("ticker") or (row["logged_tickers"][0] if len(row["logged_tickers"]) == 1 else None)
        if not ticker:
            raise ValueError(f"{row['key']}: the log gives no single ticker to ask for")
        jobs.append({"key": row["key"], "symbol": alpaca_symbol(ticker),
                     "asofs": asof_days(date.fromisoformat(removal["date"])), "kind": "new"})
    return jobs


def call_count(jobs: list[dict], *, already_saved: set[tuple[str, str]] = frozenset()) -> int:
    """Calls still to make. Per name: the raw series once for each as-of day
    (saved together), then the split-adjusted and fully adjusted series once
    each. A series already saved is never asked for again."""
    calls = 0
    for job in jobs:
        if (job["key"], "raw") not in already_saved:
            calls += len(job["asofs"])
        calls += sum((job["key"], series) not in already_saved for series in ("split", "all"))
    return calls
