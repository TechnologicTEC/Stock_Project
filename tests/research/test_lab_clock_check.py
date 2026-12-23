"""
No time is written ahead of the clock (the owner, 8 Dec 2026: "Add a test that
fails if any time written today in LOG.md, CHANGELOG.md, HANDOFF.md or the
registry is later than the clock. Run it before each commit.").

Why. Times were written ahead of the clock on 4, 5, 7 and 8 Dec 2026: a
session's end rounded up, a hand-over stamped with the minute it was expected
to be committed. A record that says 10:40am when it is 10:31am is wrong, and
nobody can tell afterwards by how much.

The last test here reads the program's own files against the real clock. It
is part of the research tests, which run before each commit.
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from research.lab import clock_check

REPO = Path(__file__).resolve().parents[2]
NZ = ZoneInfo("Pacific/Auckland")


def _at(hour: int, minute: int, day: int = 8) -> datetime:
    return datetime(2026, 12, day, hour, minute, tzinfo=NZ)


def _late(text: str, now: datetime, **how) -> list[str]:
    return [found["time"] for found in clock_check.ahead_of_the_clock(text, now, **how)]


# --- a time beside today's date ------------------------------------------------------------------

def test_a_time_beside_todays_date_that_is_later_than_the_clock_is_found():
    text = "Written 8 Dec 2026, 10:40am NZ (from the clock), by the lead session."

    assert _late(text, _at(10, 31)) == ["10:40am"]
    assert _late(text, _at(10, 40)) == [] and _late(text, _at(10, 41)) == []      # the minute itself is not ahead


def test_what_is_found_says_where_and_by_how_much():
    text = "one line\nsuperseded on 8 Dec 2026 at 10:40am; kept by reference\n"

    (found,) = clock_check.ahead_of_the_clock(text, _at(10, 31))

    assert found["line"] == 2 and found["minutes_ahead"] == 9 and found["time"] == "10:40am"
    assert "superseded on 8 Dec 2026 at 10:40am" in found["text"]


def test_every_way_the_records_write_a_date_and_a_time_is_read():
    now = _at(9, 0)
    for text in ("2026-12-08, 9:05am", "8 December 2026 at 9:05 am", "ADDED ON 8 DEC 2026, ABOUT 10AM NZ", "8 Dec, about 9:05am",
                 "On 8 Dec 2026 (10:14am to 12:35pm NZ, from the clock)", "8 Dec 2026, 12:05pm", "8 Dec 2026, 11pm"):
        assert _late(text, now), text
    assert _late("On 8 Dec 2026 (8:14am to 9:35am NZ)", now) == ["9:35am"]        # each end of a span is its own time
    assert _late("8 Dec 2026, 12:05am", now) == []                                 # five past midnight is early, not noon


def test_a_time_beside_another_days_date_is_not_todays():
    now = _at(10, 0)

    assert _late("the owner's answers of 7 Dec 2026, about 11:20pm NZ, were carried out.", now) == []
    assert _late('the entries dated 2026-12-07 from "11pm" to the end', now) == []
    assert _late("superseded on 9 Dec 2026 at 11:00am", now) == []                 # not today: not this test's to judge


def test_a_stamp_of_a_row_in_utc_is_data_and_is_not_read():
    text = "8 Dec 2026: the four rows are stamped 21:17:03 to 21:17:10 UTC, at 23:59."

    assert _late(text, _at(10, 0)) == []


def test_a_date_in_the_data_is_passed_over_when_looking_for_a_times_day():
    # "22 September 2025" is a day in the data, far older than any day a time could have been written
    # on. The time still belongs to the day the paragraph opens with.
    text = "8 Dec 2026. Production holds 304 bars from 22 September 2025. Committed at 11:15am."

    assert _late(text, _at(10, 0)) == ["11:15am"]


# --- a time with no date near it -----------------------------------------------------------------------

CHANGELOG = """# Changelog

## 2026-12-07 (a fresh session, 9:45pm: his answers)

9:50pm NZ, from the clock. Committed at 11:58pm.

## 2026-12-08 (a fresh session, 10am: his answers)

10:18am NZ, from the clock.
""" + "A long paragraph with no date in it. " * 8 + """
- `c65eccd` 10:21am his answers; then, at 10:55am, the row check.
"""


def test_in_a_section_headed_today_a_time_with_no_date_near_it_is_todays():
    assert _late(CHANGELOG, _at(10, 30), sections=True) == ["10:55am"]


def test_a_section_headed_another_day_is_not_read_whatever_its_times():
    assert _late(CHANGELOG, _at(0, 30), sections=True) == ["10am", "10:18am", "10:21am", "10:55am"]     # none of 7 December's


def test_without_sections_a_time_with_no_date_near_it_is_nobodys():
    # the registry: only a time beside today's date is read
    assert _late("status: run at 11:58pm NZ, as registered\n", _at(10, 0)) == []
    assert _late("status: run on 8 Dec 2026, 11:58pm NZ, as registered\n", _at(10, 0)) == ["11:58pm"]


def test_in_a_hand_over_written_today_every_undated_time_is_todays():
    text = "# Hand-over\n\nWritten 8 Dec 2026, 10:32am NZ.\n\n" + "Filler with no date. " * 15 + "\nThe whole suite passed (10:54am NZ).\n"

    assert _late(text, _at(10, 40), written_today=True) == ["10:54am"]
    assert _late(text, _at(10, 40)) == []


# --- the program's own files ------------------------------------------------------------------------------

def test_the_files_read_are_the_log_the_changelog_the_hand_overs_and_the_registry():
    assert set(clock_check.FILES) == {"research/LOG.md", "research/CHANGELOG.md", "research/HANDOFF.md",
                                      "research/archive/HANDOFF-archive.md"}
    assert clock_check.REGISTRY == "research/registry"


def test_a_time_ahead_of_the_clock_in_the_programs_own_files_is_found(tmp_path):
    (tmp_path / "research" / "registry").mkdir(parents=True)
    (tmp_path / "research" / "LOG.md").write_text("## 2026-12-08 · Lead · a step (10:14am to 10:35am NZ, from the clock)\n", encoding="utf-8")
    (tmp_path / "research" / "CHANGELOG.md").write_text("## 2026-12-08 (10am)\n\n10:18am NZ, from the clock.\n", encoding="utf-8")
    (tmp_path / "research" / "HANDOFF.md").write_text("Written 8 Dec 2026, 10:32am NZ.\n\nThe suite passed (10:34am NZ).\n", encoding="utf-8")
    (tmp_path / "research" / "archive").mkdir()
    (tmp_path / "research" / "archive" / "HANDOFF-archive.md").write_text("# Of 7 Dec 2026, 11:20pm NZ (superseded on 8 Dec 2026 at 10:40am)\n",
                                                                          encoding="utf-8")
    (tmp_path / "research" / "registry" / "ws-00.yaml").write_text("# Added 8 Dec 2026, 10:50am NZ (from the clock).\nworkstream: ws-00\n", encoding="utf-8")

    found = clock_check.check_records(tmp_path, _at(10, 31))

    assert [(item["file"], item["time"]) for item in found] == [
        ("research/LOG.md", "10:35am"), ("research/HANDOFF.md", "10:32am"), ("research/HANDOFF.md", "10:34am"),
        ("research/archive/HANDOFF-archive.md", "10:40am"), ("research/registry/ws-00.yaml", "10:50am")]
    assert clock_check.check_records(tmp_path, _at(10, 50)) == []


def test_a_hand_over_written_another_day_is_not_todays(tmp_path):
    (tmp_path / "research" / "registry").mkdir(parents=True)
    (tmp_path / "research" / "HANDOFF.md").write_text("Written 7 Dec 2026, 11:20pm NZ.\n\n" + "Filler. " * 40 + "\nThe suite passed (11:18pm NZ).\n",
                                                      encoding="utf-8")

    assert clock_check.check_records(tmp_path, _at(10, 31)) == []


def test_no_time_written_today_is_later_than_the_clock():
    now = datetime.now(NZ)

    found = clock_check.check_records(REPO, now)

    assert not found, (f"written ahead of the clock (it is {now:%H:%M} NZ on {now:%d %b %Y}): "
                       + "; ".join(f"{item['file']} line {item['line']}: {item['time']} ({item['minutes_ahead']} min ahead)" for item in found)
                       + ". Read the clock, then write the time.")
