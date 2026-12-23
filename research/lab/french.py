"""
The known factors, read from the Kenneth French Data Library's files
(PROGRAM.md Section 6.2, item 10: "Exposure to standard factors (market,
size, value, profitability, investment, momentum from the Kenneth French
Data Library), so we know whether the 'alpha' is just a known factor").

The owner, 12 Dec 2026, session 3: "A loader, tests first. Every report states
the download date, since the library revises past values: a known limit."

THE FILES. Two, downloaded once on 7 December 2026 (UTC) by
research/workstreams/phase-1/french_factors_fetch.py into raw/french/ of the
data folder, with a manifest that gives each its time of download and its
hash:
  F-F_Research_Data_5_Factors_2x3_daily_CSV.zip   Mkt-RF, SMB, HML, RMW, CMA
                                                  (and RF, the risk-free
                                                  rate, which is not a
                                                  factor and is left out)
  F-F_Momentum_Factor_daily_CSV.zip               Mom
Daily returns in percent.

WHAT IS HANDED OVER (`read` -> Table):
  days       {day: {"Mkt-RF", "SMB", "HML", "RMW", "CMA", "Mom"}}: only a day
             that has all six. This is what research.lab.harness.Config
             takes as factor_days.
  left_out   {day: why} for a day in one file and not the other, or with the
             library's mark for a missing value (-99.99 or -999)
  source     what a report says of them: the library, each file with its
             time of download and hash, the earliest of those times in UTC
             and in NZ time, the CRSP vintage the files name, and the known
             limit

WHAT IS REFUSED: a file whose hash is not the one the manifest names; a file
the manifest does not hold; a file that is not there; a file whose columns
are not the ones above. The manifest the lab's own files are held to is the
working copy's copy of it, which is in git (MANIFEST).

THE KNOWN LIMIT. The library rebuilds its files from a newer CRSP database
each month and past values change. An exposure computed from these files is
the exposure to the factors as they stood on the day of download.

Nothing here makes a call.
"""
from __future__ import annotations

import hashlib
import io
import json
import re
import zipfile
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from research.lab import paths

FILES = ("F-F_Research_Data_5_Factors_2x3_daily_CSV.zip", "F-F_Momentum_Factor_daily_CSV.zip")
_COLUMNS = {FILES[0]: ("Mkt-RF", "SMB", "HML", "RMW", "CMA", "RF"), FILES[1]: ("Mom",)}
FACTORS = ("Mkt-RF", "SMB", "HML", "RMW", "CMA", "Mom")
NAMES = {"Mkt-RF": "market", "SMB": "size", "HML": "value", "RMW": "profitability", "CMA": "investment", "Mom": "momentum"}
NOT_A_FACTOR = "RF"                              # the risk-free rate
MISSING_AT_OR_BELOW = -99.0                      # the library marks a missing value -99.99 or -999
KNOWN_LIMIT = ("the Kenneth French Data Library revises past values when it rebuilds its files: these are the factors as they stood on "
               "the day of download, and a later download can give other figures")
MANIFEST = Path(__file__).resolve().parents[1] / "data" / "raw" / "french" / "MANIFEST.json"     # the working copy's copy, in git
_ROW = re.compile(r"^\s*(\d{8})\s*,(.*)$")
_VINTAGE = re.compile(r"created by using the (\d{6}) CRSP database")
_NZ = ZoneInfo("Pacific/Auckland")


class NotTheDownloadedFile(RuntimeError):
    """The file is not the one the manifest names. Nothing was read from it."""


@dataclass(frozen=True)
class Table:
    days: dict                                   # {day: {factor: that day's return in percent}}, a day with all six
    left_out: dict                               # {day as text: why it is not in `days`}
    rows_read: dict                              # {file: its daily rows}
    vintage: dict                                # {file: the CRSP database the file says it was made from}
    source: dict                                 # what a report says of the files


def folder() -> Path:
    """Where the lab's own two files are: raw/french/ of the data folder."""
    return paths.raw("french")


def _rows(name: str, text: str) -> tuple[dict, str | None]:
    """({day: {column: value}}, the CRSP vintage) of one file's text. The words before the rows and the copyright
    line after them are not rows. The line of column names is the last line that starts with a comma before the
    first row; it must name exactly the file's columns."""
    lines = text.splitlines()
    first = next((i for i, line in enumerate(lines) if _ROW.match(line)), None)
    header = next((lines[i] for i in range((first or 0) - 1, -1, -1) if lines[i].strip().startswith(",")), None) if first is not None else None
    columns = tuple(part.strip() for part in header.strip().split(",")[1:]) if header else ()
    if columns != _COLUMNS[name]:
        raise ValueError(f"{name}: its columns are {columns or 'not named'}, not {_COLUMNS[name]}. The file is not read.")
    found = {}
    for line in lines:
        match = _ROW.match(line)
        if match:
            text_day = match.group(1)
            values = [float(part) for part in match.group(2).split(",")]
            if len(values) != len(columns):
                raise ValueError(f"{name}: the row of {text_day} has {len(values)} values for {len(columns)} columns")
            found[date(int(text_day[:4]), int(text_day[4:6]), int(text_day[6:]))] = dict(zip(columns, values))
    vintage = _VINTAGE.search(text)
    return found, vintage.group(1) if vintage else None


def read(folder, manifest) -> Table:
    """The two files of `folder`, each held to the hash `manifest` names for it."""
    folder = Path(folder)
    held = {entry["file"]: entry for entry in json.loads(paths.must_exist(Path(manifest)).read_text(encoding="utf-8"))["files"]}
    by_file, vintage, files = {}, {}, []
    for name in FILES:
        if name not in held:
            raise NotTheDownloadedFile(f"the manifest does not hold {name}: it was not downloaded by the lab's fetch. Nothing is read.")
        path = paths.must_exist(folder / name)
        body = path.read_bytes()
        found = hashlib.sha256(body).hexdigest()
        if found != held[name]["sha256"]:
            raise NotTheDownloadedFile(f"{name} is not the file the manifest names (its hash is {found[:12]}..., the manifest's "
                                       f"{held[name]['sha256'][:12]}...). Nothing was read from it.")
        with zipfile.ZipFile(io.BytesIO(body)) as archive:
            text = archive.read(archive.namelist()[0]).decode("latin-1")
        by_file[name], vintage[name] = _rows(name, text)
        files.append({"file": name, "downloaded_at_utc": held[name]["downloaded_at_utc"], "sha256": held[name]["sha256"], "url": held[name].get("url")})

    five, momentum = by_file[FILES[0]], by_file[FILES[1]]
    days, left_out = {}, {}
    for day in sorted(set(five) | set(momentum)):
        if day not in five or day not in momentum:
            left_out[day.isoformat()] = "not in both files"
            continue
        values = {**{name: value for name, value in five[day].items() if name != NOT_A_FACTOR}, **momentum[day]}
        missing = [name for name in FACTORS if values[name] <= MISSING_AT_OR_BELOW]
        if missing:
            left_out[day.isoformat()] = f"a missing value: {', '.join(missing)}"
            continue
        days[day] = {name: values[name] for name in FACTORS}

    first_download = min(datetime.fromisoformat(one["downloaded_at_utc"]) for one in files)
    in_nz = first_download.astimezone(_NZ)
    vintages = sorted({found for found in vintage.values() if found})
    source = {"library": "the Kenneth French Data Library", "files": files, "downloaded_utc": first_download.isoformat(),
              "downloaded_nz": f"{in_nz.day} {in_nz:%B %Y}, {in_nz.hour % 12 or 12}:{in_nz:%M}{'am' if in_nz.hour < 12 else 'pm'} NZ",
              "crsp_vintage": vintages[0] if len(vintages) == 1 else vintages, "factors": dict(NAMES), "known_limit": KNOWN_LIMIT,
              "first_day": min(days).isoformat() if days else None, "last_day": max(days).isoformat() if days else None}
    return Table(days=days, left_out=left_out, rows_read={name: len(found) for name, found in by_file.items()}, vintage=vintage, source=source)
