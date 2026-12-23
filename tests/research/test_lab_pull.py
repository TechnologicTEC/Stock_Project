"""
The rules of a research data pull (plan tasks 2.7 and 2.8; the owner, 4 Dec 2026).

- It runs only between noon and midnight New Zealand time, clear of the live
  jobs (the bots at 1:30am and 10:45am NZ, the cache warm-up at 10:30am, the
  weekend screen at 2:10am).
- It asks no faster than 100 calls a minute, half of Alpaca's limit.
- A past member is asked for only as of days when it still traded: 15 and 45
  days before the change log removes it (registry WS00-H2016, gate_0_result and
  identity_rule). Two answers must be one series.
"""
from __future__ import annotations

from datetime import date, datetime, timezone

import pytest

from research.lab import pull


# --- the window ------------------------------------------------------------------------

@pytest.mark.parametrize("utc, inside", [
    (datetime(2026, 12, 3, 23, 0, tzinfo=timezone.utc), True),      # noon NZ (UTC+13 in December)
    (datetime(2026, 12, 3, 22, 59, tzinfo=timezone.utc), False),    # 11:59am NZ
    (datetime(2026, 12, 4, 10, 59, tzinfo=timezone.utc), True),     # 11:59pm NZ
    (datetime(2026, 12, 4, 11, 0, tzinfo=timezone.utc), False),     # midnight NZ
    (datetime(2026, 12, 4, 12, 30, tzinfo=timezone.utc), False),    # 1:30am NZ: the bots' pre-market run
    (datetime(2026, 12, 4, 21, 45, tzinfo=timezone.utc), False),    # 10:45am NZ: the bots' evening run
    (datetime(2026, 7, 1, 0, 0, tzinfo=timezone.utc), True),        # noon NZ in winter (UTC+12)
    (datetime(2026, 6, 30, 23, 59, tzinfo=timezone.utc), False),    # 11:59am NZ in winter
])
def test_the_window_is_noon_to_midnight_new_zealand_time(utc, inside):
    assert pull.in_window(utc) is inside


def test_a_time_with_no_zone_is_refused():
    with pytest.raises(ValueError):
        pull.in_window(datetime(2026, 12, 4, 3, 0))


# --- the pace ---------------------------------------------------------------------------

class FakeClock:
    def __init__(self):
        self.now, self.slept = 100.0, []

    def time(self):
        return self.now

    def sleep(self, seconds):
        self.slept.append(seconds)
        self.now += seconds


def test_calls_are_held_to_the_pace():
    clock = FakeClock()
    pacer = pull.Pacer(per_minute=100, clock=clock.time, sleep=clock.sleep)

    for _ in range(5):
        pacer.wait()                       # the calls themselves take no time here

    assert clock.slept == pytest.approx([0.6, 0.6, 0.6, 0.6])      # none before the first call
    assert pacer.calls == 5


def test_a_slow_call_is_not_made_to_wait_again():
    clock = FakeClock()
    pacer = pull.Pacer(per_minute=100, clock=clock.time, sleep=clock.sleep)

    pacer.wait()
    clock.now += 2.0                       # the call took two seconds
    pacer.wait()

    assert clock.slept == []


def test_a_pace_above_half_the_limit_is_refused():
    with pytest.raises(ValueError, match="100"):
        pull.Pacer(per_minute=101)


# --- as-of days for a past member -------------------------------------------------------

def test_a_past_member_is_asked_as_of_15_and_45_days_before_it_left():
    assert pull.asof_days(date(2018, 6, 4)) == [date(2018, 5, 20), date(2018, 4, 20)]


def test_as_of_days_never_go_before_the_first_bar_alpaca_holds():
    # Removed 19 Jan 2016: 15 days before is 4 Jan 2016; 45 days before is in 2015.
    assert pull.asof_days(date(2016, 1, 19)) == [date(2016, 1, 4)]
    # Removed 5 Jan 2016: both fall before the first bar. One day is left.
    assert pull.asof_days(date(2016, 1, 5)) == [date(2016, 1, 4)]


def test_alpaca_writes_a_share_class_with_a_dot():
    assert pull.alpaca_symbol("BRK-B") == "BRK.B"
    assert pull.alpaca_symbol("AAPL") == "AAPL"


# --- jobs and the call count ------------------------------------------------------------

KNOWN = [{"key": "AAPL", "symbol": "AAPL", "asof": None},
         {"key": "AAP", "symbol": "AAP", "asof": "2023-08-22"}]
NEW = [{"key": "GAS", "logged_tickers": ["GAS"], "last_removal": {"date": "2016-07-01", "ticker": "GAS"}},
       {"key": "TW", "logged_tickers": ["TW"], "last_removal": {"date": "2016-01-05", "ticker": "TW"}}]


def test_a_known_name_is_asked_exactly_as_phase_0_asked_it():
    jobs = pull.build_jobs(KNOWN, [])

    assert jobs == [
        {"key": "AAPL", "symbol": "AAPL", "asofs": [None], "kind": "known"},
        {"key": "AAP", "symbol": "AAP", "asofs": [date(2023, 8, 22)], "kind": "known"},
    ]


def test_a_new_name_is_asked_by_the_ticker_it_left_under_on_its_as_of_days():
    jobs = pull.build_jobs([], NEW)

    assert jobs == [
        {"key": "GAS", "symbol": "GAS", "asofs": [date(2016, 6, 16), date(2016, 5, 17)], "kind": "new"},
        {"key": "TW", "symbol": "TW", "asofs": [date(2016, 1, 4)], "kind": "new"},
    ]


def test_a_name_left_out_on_purpose_is_named_not_dropped_silently():
    jobs = pull.build_jobs(KNOWN, NEW, leave_out={"TW": "a ruling"})

    assert [job["key"] for job in jobs] == ["AAPL", "AAP", "GAS"]


def test_the_call_count_is_three_series_plus_one_more_raw_ask_per_extra_as_of_day():
    jobs = pull.build_jobs(KNOWN, NEW)

    # AAPL 3, AAP 3, GAS 3 + 1 (raw asked on its second as-of day too), TW 3
    assert pull.call_count(jobs) == 13
    assert pull.call_count(jobs, already_saved={("AAPL", "raw"), ("AAPL", "split"), ("AAPL", "all")}) == 10
    assert pull.call_count(jobs, already_saved={("GAS", "raw")}) == 11       # both raw asks are saved together


# --- a dry run makes no network call (the owner, 5 Dec 2026) ---------------------------------------
#
# On 5 Dec 2026 a dry run fetched six filing lists from SEC while it counted the calls a real run
# would make. A dry run that can reach the network is not a dry run.

def test_inside_no_network_any_connection_fails_and_names_the_dry_run():
    import socket
    import urllib.request

    with pull.no_network():
        with pytest.raises(pull.DryRunCallError, match="dry run"):
            socket.create_connection(("127.0.0.1", 9), timeout=1)
        with pytest.raises(pull.DryRunCallError):
            urllib.request.urlopen("http://127.0.0.1:9/", timeout=1)
        with pytest.raises(pull.DryRunCallError):
            socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect(("127.0.0.1", 9))


def test_the_network_is_given_back_afterwards_even_after_an_error():
    import socket

    before = (socket.create_connection, socket.socket.connect)
    with pytest.raises(ValueError):
        with pull.no_network():
            raise ValueError("the script failed")

    assert (socket.create_connection, socket.socket.connect) == before


@pytest.mark.parametrize("argv, blocked", [(["script.py", "--dry-run"], True), (["script.py", "--count-only"], True),
                                           (["script.py"], False), (["script.py", "--later"], False)])
def test_a_script_started_as_a_dry_run_has_no_network_and_a_real_run_has(argv, blocked):
    import socket

    real = socket.create_connection
    with pull.no_network_on_a_dry_run(argv):
        assert (socket.create_connection is not real) == blocked
    assert socket.create_connection is real


def _scripts_with_a_dry_run():
    from pathlib import Path

    folder = Path(__file__).resolve().parents[2] / "research" / "workstreams" / "phase-1"
    found = [path for path in sorted(folder.glob("*.py"))
             if any(flag in path.read_text(encoding="utf-8") for flag in ('"--dry-run"', '"--count-only"'))]
    assert len(found) >= 8, "the scripts with a dry run were not found"
    return found


@pytest.mark.parametrize("script", _scripts_with_a_dry_run(), ids=lambda path: path.name)
def test_every_script_with_a_dry_run_starts_it_with_no_network(script):
    text = script.read_text(encoding="utf-8")

    assert "no_network_on_a_dry_run(sys.argv)" in text, "its dry run can reach the network"
