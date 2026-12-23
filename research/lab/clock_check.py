"""
No time is written ahead of the clock (the owner, 8 Dec 2026: "Add a test that
fails if any time written today in LOG.md, CHANGELOG.md, HANDOFF.md or the
registry is later than the clock. Run it before each commit.").

WHAT IS READ. The four records (FILES; the hand-over archive is read too,
because one of the slips of 8 Dec was written there; it is in
research/archive/ since 11 Dec 2026 and is no longer added to) and every
research/registry/*.yaml.

WHAT COUNTS AS A TIME. A time of day written the New Zealand way, with am or
pm: "10:42am", "9:45 pm", "8pm". Times in 24 hours with no am or pm (the UTC
stamps of rows, "09:17:03") are data and are not read.

WHICH DAY A TIME BELONGS TO, in this order:
  1. THE DATE WRITTEN NEAREST BEFORE IT, within NEAR characters ("8 Dec
     2026, 10:22am"; "2026-12-08 ... 10:18am"). A date more than DATA_DAYS
     old is a date in the data ("304 bars from 22 September 2025"), not a day
     a time was written on, and is passed over.
  2. With no such date: the date its section is headed with ("## 2026-12-08
     ...", in the log and the changelog), or today for a hand-over whose
     first date is today's.
  3. Otherwise no day: the time is not read (a registry line with a time and
     no date beside it).

A time that belongs to TODAY and is later than the clock, to the minute, is
ahead of the clock. A time of another day is not this check's to judge.

A LIMIT, said plainly: a time of today that sits within NEAR characters after
another day's date is taken for that day's and is not read. Write the day a
time belongs to beside it.
"""
from __future__ import annotations

import re
from datetime import date, datetime, timedelta
from pathlib import Path

FILES = ("research/LOG.md", "research/CHANGELOG.md", "research/HANDOFF.md", "research/archive/HANDOFF-archive.md")
REGISTRY = "research/registry"
SECTIONED = ("research/LOG.md", "research/CHANGELOG.md")        # their sections are headed "## <date> ..."
HAND_OVER = "research/HANDOFF.md"                                # one note, written on one day
NEAR = 200
DATA_DAYS = 60

_MONTHS = {name: n for n, name in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), start=1)}
_TIME = re.compile(r"(?<![\d:.])(\d{1,2})(?::(\d{2}))?\s?(am|pm)\b", re.IGNORECASE)
_ISO = re.compile(r"(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)")
_WORDS = re.compile(r"(?<!\d)(\d{1,2})\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?(?:\s+(\d{4}))?", re.IGNORECASE)
_HEADING = re.compile(r"^## .*$", re.MULTILINE)


def _dates(text: str, today: date) -> list[tuple[int, int, date]]:
    """[(where it starts, where it ends, the date)] for every date written in the text, in order. A date
    with no year is this year's."""
    found = []
    for match in _ISO.finditer(text):
        try:
            found.append((match.start(), match.end(), date(int(match.group(1)), int(match.group(2)), int(match.group(3)))))
        except ValueError:
            pass
    for match in _WORDS.finditer(text):
        try:
            found.append((match.start(), match.end(), date(int(match.group(3) or today.year), _MONTHS[match.group(2).lower()], int(match.group(1)))))
        except ValueError:
            pass
    return sorted(found)


def _section_dates(text: str, today: date) -> list[tuple[int, date | None]]:
    """[(where a "## " heading starts, the date it opens with or None)], in order."""
    out = []
    for match in _HEADING.finditer(text):
        opens = _ISO.match(match.group(0)[3:].lstrip())
        try:
            out.append((match.start(), date(int(opens.group(1)), int(opens.group(2)), int(opens.group(3))) if opens else None))
        except ValueError:
            out.append((match.start(), None))
    return out


def ahead_of_the_clock(text: str, now: datetime, *, sections: bool = False, written_today: bool = False) -> list[dict]:
    """Every time of TODAY in `text` that is later than `now`, in the order written:
    [{"line", "time", "minutes_ahead", "text"}].

    now             the clock, with its zone; a time in the text is read as that zone's
    sections        the text's "## <date> ..." headings date the times under them (the log, the changelog)
    written_today   a time with no date near it is today's (a hand-over written today)"""
    today = now.date()
    clock = now.replace(second=0, microsecond=0)
    dates = [item for item in _dates(text, today) if item[2] >= today - timedelta(days=DATA_DAYS)]
    headings = _section_dates(text, today) if sections else []
    out = []
    for match in _TIME.finditer(text):
        hour, minute = int(match.group(1)), int(match.group(2) or 0)
        if not 1 <= hour <= 12 or minute > 59:
            continue
        near = [day for start, end, day in dates if match.start() - NEAR <= start and end <= match.start()]
        if near:
            day = near[-1]
        elif sections:
            over = [day for start, day in headings if start <= match.start()]
            day = over[-1] if over else None
        else:
            day = today if written_today else None
        if day != today:
            continue
        hour = hour % 12 + (12 if match.group(3).lower() == "pm" else 0)
        written = clock.replace(hour=hour, minute=minute)
        if written > clock:
            line_start = text.rfind("\n", 0, match.start()) + 1
            line_end = text.find("\n", match.start())
            out.append({"line": text.count("\n", 0, match.start()) + 1, "time": match.group(0),
                        "minutes_ahead": int((written - clock).total_seconds() // 60),
                        "text": text[line_start:line_end if line_end != -1 else len(text)].strip()[:160]})
    return out


def _written_today(text: str, today: date) -> bool:
    """A hand-over is today's when the first date written in it is today's."""
    dates = _dates(text, today)
    return bool(dates) and dates[0][2] == today


def check_records(root, now: datetime) -> list[dict]:
    """Every time written today, in the program's records under `root`, that is later than `now`:
    ahead_of_the_clock's rows, each with its "file". [] where there is none."""
    root = Path(root)
    paths = [root / name for name in FILES] + sorted((root / REGISTRY).glob("*.yaml"))
    out = []
    for path in paths:
        if not path.is_file():
            continue
        name = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
        found = ahead_of_the_clock(text, now, sections=name in SECTIONED,
                                   written_today=name == HAND_OVER and _written_today(text, now.date()))
        out.extend({"file": name, **item} for item in found)
    return out
