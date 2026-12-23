"""
The two tables the lab gives a feature, ready made (the owner, 23 Dec 2026, his
ruling 7 on WS-06's places): "The lab gives features two ready-made tables,
each held to its hash: SIC codes, and SPY's closes. They need no request. The
SIC table carries limit WS00-L1 into the report. For SPY use the series that
WS-06's candidate_shapes.py used".

HOW A FEATURE GETS ONE. By the one way new data comes in (PROGRAM.md Section
6.5): a panel table with a "date" column, read through view.table, which hands
over the rows dated on or before the view's day. The run script asks for it by
name:

    settings.config(settings.months_in(), purpose="new_feature", source=...,
                    tables=settings.lab_tables("sic_codes", "spy_closes"))

  sic_codes    date, key, sic. One row a member month, dated the day the month
               is scored on; `sic` is SEC's four-digit code as text. A name
               with no code that month has no row: nothing is guessed. A
               feature reads the rows dated its own as-of day. From the lab's
               universe table, held to the hash the committed record names
               (RESULT; made by research/workstreams/phase_2/
               feature_tables_record.py).
  spy_closes   date, close. SPY's TOTAL-RETURN closes, a row a trading day:
               Settings.spy_closes(), the series behind every report's figure
               over SPY and the one candidate_shapes.py used. It is held to
               the hashes of results/spy_series.json (research.lab.spy
               .from_result) before it comes here. Its first day is 4 January
               2016, so the first month, scored on 31 December 2015, is handed
               no row.

WHAT IS NOT PLAIN ABOUT EACH, and is printed in the report of a run that was
handed it (SIC_LIMIT, SPY_LIMIT):
  - the SIC code is today's, applied to the past;
  - SPY's closes have the dividends in them, and a feature's own closes have
    none. An adjusted close is moved by every dividend paid AFTER its day, so
    the level of an old close knows of later dividends. A change between two
    closes does not: that factor is in both.

THE HARNESS (research.lab.harness) refuses a new feature's run that is handed
a table under one of these two names that is not the lab's own, value for
value, as made again from the files at the run. Nothing here makes a call, and
nothing computes a return.
"""
from __future__ import annotations

import hashlib
import io
import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import pandas as pd

from research.lab import paths

SIC_CODES, SPY_CLOSES = "sic_codes", "spy_closes"
NAMES = (SIC_CODES, SPY_CLOSES)
RESULT = Path(__file__).resolve().parents[1] / "workstreams" / "phase_2" / "results" / "feature_tables.json"
SIC_LIMIT = ("the SIC code is today's, applied to the past (registry WS00-L1): no free dated source of codes was found, so how many names "
             "changed industry in the window is not known")
SPY_LIMIT = ("SPY's closes are total-return closes: its dividends are in it, and a feature's own closes (split-adjusted) have none in them. An "
             "adjusted close is moved by every later dividend, so a feature reads the changes of this series and never its level")


class NotTheLabsTable(RuntimeError):
    """The file is not the one the committed record names, or does not fit the index's months. Nothing was handed over."""


@dataclass(frozen=True)
class LabTable:
    """A ready-made table and what a report says of it."""
    frame: pd.DataFrame
    about: dict                      # {"name", "file", "sha256", "rows", ..., "limit"}


def sic_codes(universe, result, index: str, as_of_days: dict) -> LabTable:
    """The SIC codes of one index's members, from the universe table at `universe`, only if it is the file the record
    `result` names for the index by its hash.

    as_of_days   {month label: the day the month is scored on}: the date each row carries"""
    path = paths.must_exist(Path(universe))
    named = json.loads(paths.must_exist(Path(result)).read_text(encoding="utf-8")).get(SIC_CODES, {}).get(index)
    if not named:
        raise NotTheLabsTable(f"{Path(result).name} names no table of SIC codes for the {index}. Nothing was handed over.")
    body = path.read_bytes()                     # read once: the hash is of the bytes the codes come from
    found = hashlib.sha256(body).hexdigest()
    if found != named["sha256"]:
        raise NotTheLabsTable(f"{path.name} is not the file its record names (its hash is {found[:12]}..., the record's "
                              f"{str(named['sha256'])[:12]}...). Nothing was handed over.")
    facts = pd.read_parquet(io.BytesIO(body), columns=["month", "ticker", "sic"])
    strangers = sorted(set(facts["month"]) - set(as_of_days))
    if strangers:
        raise NotTheLabsTable(f"{path.name} holds months the {index} does not have: {', '.join(map(str, strangers[:5]))}. Nothing was handed over.")
    has = facts[[isinstance(code, str) and bool(code.strip()) for code in facts["sic"]]].sort_values(["month", "ticker"], kind="mergesort")
    frame = pd.DataFrame({"date": pd.Series([as_of_days[month] for month in has["month"]], dtype="object"),
                          "key": pd.Series([str(key) for key in has["ticker"]], dtype="object"),
                          "sic": pd.Series([code.strip().zfill(4) for code in has["sic"]], dtype="object")})
    return LabTable(frame, {"name": SIC_CODES, "file": path.name, "sha256": found, "rows": len(frame),
                            "member_months_with_no_code": len(facts) - len(frame), "limit": SIC_LIMIT})


def spy_closes(closes: pd.Series, result) -> LabTable:
    """SPY's total-return closes as a table. `closes` is the settings' own series, already held to its hashes
    (research.lab.spy.from_result); `result` is the result that names its file, for the report."""
    named = json.loads(paths.must_exist(Path(result)).read_text(encoding="utf-8"))["files"]["all"]
    days: list[date] = list(closes.index)
    frame = pd.DataFrame({"date": pd.Series(days, dtype="object"), "close": closes.to_numpy(dtype="float64")})
    return LabTable(frame, {"name": SPY_CLOSES, "file": named["file"], "sha256": named["sha256"], "rows": len(frame), "limit": SPY_LIMIT})
