"""
A feature, its label, and the panel it is handed (plan task 2.14; PROGRAM.md
Section 5: "each feature is a pure function compute(panel, as_of) ->
Series[cik -> value] with metadata").

THE GUARD AGAINST LOOKING AHEAD IS STRUCTURAL (registry phase-1.yaml, P1-G4).
A feature is never handed the panel itself. It is handed a VIEW: a copy, cut
off at the day the month is scored on, that holds nothing of the panel.
Everything a view hands over is dated on or before that day, and asking it for
anything later raises `Lookahead`: an error, not a value. The 0.10 alarm of the harness catches a large leak; this
is what stops a small one.

A feature's values are keyed by the lab's KEY for a name (a ticker for a
current name, "<TICKER>@<...>" for a past one), the key of the membership
tables. The company number a key meant that month is on what the view hands
over (`Handed.cik`), and the universe table carries both.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Callable

import pandas as pd


class Lookahead(LookupError):
    """A feature asked for something dated after its as-of day."""


@dataclass(frozen=True)
class Label:
    """What a feature is, said before it is measured (PROGRAM.md Section 5)."""
    id: str
    workstream: str
    inputs: tuple
    lag_rule: str
    expected_sign: int | None       # +1: a higher value should mean a higher return; -1; None where no sign is predicted
    literature_ref: str

    def __post_init__(self):
        for part in ("id", "workstream", "lag_rule"):
            if not str(getattr(self, part) or "").strip():
                raise ValueError(f"a feature's label needs its {part}")
        if not tuple(self.inputs):
            raise ValueError("a feature's label needs its inputs: what it reads")
        if self.expected_sign not in (1, -1, None):
            raise ValueError("a feature's expected_sign is +1, -1 or None")


@dataclass(frozen=True)
class Feature:
    label: Label
    compute: Callable        # compute(view, as_of) -> pd.Series, key -> value

    def values(self, view: "View") -> pd.Series:
        """The feature's values for the view's month, checked: a Series, and no key that is not one of
        the month's names. An error raised inside the feature (Lookahead among them) is not caught."""
        got = self.compute(view, view.as_of)
        if not isinstance(got, pd.Series):
            raise TypeError(f"{self.label.id}: compute must give a pandas Series keyed by name, not {type(got).__name__}")
        strangers = sorted(set(got.index) - set(view.keys()))
        if strangers:
            raise ValueError(f"{self.label.id}: values for names that are not in the month: {', '.join(map(str, strangers[:10]))}")
        return got


_TABLE_RULE = ('"New data comes in as a panel table with a "date" column, the day it became public" (the owner, 14 Dec 2026, 6.1); '
               "each date a plain day (datetime.date)")


def _dated(name: str, frame) -> pd.DataFrame:
    """The table, if it is one a view can cut at its day; refused otherwise, naming the table and the first row
    that is wrong. Measured on 14 Dec 2026: a date of any other kind raised a TypeError only when a feature first
    read the table."""
    if not isinstance(frame, pd.DataFrame):
        raise TypeError(f"the table {name!r} is a {type(frame).__name__}, not a pandas DataFrame: {_TABLE_RULE}")
    if "date" not in frame.columns:
        raise ValueError(f'the table {name!r} has no "date" column (its columns: {", ".join(map(str, frame.columns))}): {_TABLE_RULE}')
    wrong = [i for i, when in enumerate(frame["date"]) if type(when) is not date]
    if wrong:
        first = frame["date"].iloc[wrong[0]]
        raise ValueError(f"the table {name!r} has {len(wrong)} row(s) whose date is not a plain day, the first (row {wrong[0]}) a "
                         f"{type(first).__name__}: {first!r}. {_TABLE_RULE[:1].upper()}{_TABLE_RULE[1:]}. Nothing is made.")
    return frame


class Panel:
    """Everything features may read, for one universe.

    source    hands over one name in one month: source.name(key, as_of, entry) (research.lab.loader)
    months    the months to score (research.lab.calendar.Month: label, as_of, entry)
    members   {month label: the keys to score that month}
    universe  "sp500" or "sp400"
    tables    {name: a frame with a "date" column}: anything else a feature reads, each row dated by
              the day it became public. A view hands over only the rows dated on or before its day.

    NEW DATA COMES IN THIS WAY ONLY (the owner, 14 Dec 2026, his ruling 6.1 on report 01a): "New data comes in
    as a panel table with a "date" column, the day it became public, and a feature reads it only through
    view.table. A feature module never opens a file; a scan test fails one that does"
    (research.lab.rule_scan.features_that_open). A table that is not a frame, has no "date" column, or
    has a row whose date is not a plain day (a datetime.date: not a Timestamp, a datetime, a blank or
    text) is refused when the panel is made, before any feature runs."""

    def __init__(self, source, months, members: dict, *, universe: str, tables: dict | None = None):
        self.source, self.universe = source, universe
        self.months = {month.as_of: month for month in months}
        self.members = {label: list(keys) for label, keys in members.items()}
        self.tables = {name: _dated(name, frame) for name, frame in dict(tables or {}).items()}
        self._names: dict[date, dict] = {day: {} for day in self.months}             # {day: {key: what was loaded}}
        self._remembered: dict[date, dict] = {day: {} for day in self.months}        # {day: {tag: what was worked out}}

    def at(self, as_of: date) -> "View":
        """The view of one scoring day: a copy of what the panel holds up to that day, and nothing of the panel itself."""
        if as_of not in self.months:
            raise KeyError(f"{as_of} is not a day a month of this panel is scored on")
        months = {day: month for day, month in self.months.items() if day <= as_of}
        return View(as_of, universe=self.universe, months=months, members=_members_of(months, self.members),
                    tables={name: _cut(frame, as_of) for name, frame in self.tables.items()},
                    hand=_names_door(self.source, months, {day: self._names[day] for day in months}),
                    kept={day: self._remembered[day] for day in months})

    def forget(self, as_of: date) -> None:
        """Let go of what was loaded and worked out for one day, once every feature has been through it."""
        self._names[as_of].clear()
        self._remembered[as_of].clear()


def _cut(frame: pd.DataFrame, day: date) -> pd.DataFrame:
    """A copy of the rows dated on or before the day. (An empty list would be read as a choice of no columns.)"""
    return frame[pd.Series([when <= day for when in frame["date"]], dtype=bool).to_numpy()].copy()


def _members_of(months: dict, members: dict) -> dict:
    return {month.label: list(members.get(month.label, [])) for month in months.values()}


def _names_door(source, months: dict, loaded: dict):
    """hand(key, day) -> one name as the source gives it on one of `months`' days, loaded once. It holds those months and
    no later one."""
    def hand(key: str, day: date):
        if key not in loaded[day]:
            loaded[day][key] = source.name(key, day, months[day].entry)
        return loaded[day][key]

    return hand


class View:
    """A panel as of one scoring day. Nothing later comes out of it, and NOTHING LATER IS IN IT (the owner, 20 Dec 2026, his
    ruling 2d on report 01c: "the view holds a copy cut at its day, with no way back to the panel"): the months up to its
    day with their members, a copy of each table's rows dated up to its day, and a door that hands over a name on one of
    those months' days. Until that day it held the panel, and a feature could read past its day through it. A feature
    asks by the public names; a scan names any other (research.lab.rule_scan.reaches_behind_the_view)."""

    def __init__(self, as_of: date, *, universe: str, months: dict, members: dict, tables: dict, hand: Callable, kept: dict):
        self.as_of, self.universe, self.month = as_of, universe, months[as_of]
        self._months, self._members, self._tables, self._hand, self._kept = months, members, tables, hand, kept

    def _not_later(self, day: date, what: str) -> None:
        if day > self.as_of:
            raise Lookahead(f"{what} was asked for as of {day}, which is after {self.as_of}, the day this month is scored on")

    def keys(self) -> list[str]:
        """The names to score this month."""
        return list(self._members[self.month.label])

    def name(self, key: str, on: date | None = None):
        """One name as the loader hands it over (research.lab.loader.Handed), on this view's day or on an
        earlier scoring day `on`."""
        day = on or self.as_of
        self._not_later(day, f"the name {key}")
        if day not in self._months:
            raise KeyError(f"{day} is not a day a month of this panel is scored on")
        return self._hand(key, day)

    def at(self, as_of: date) -> "View":
        """The view of an earlier scoring day, cut from this one."""
        self._not_later(as_of, "a view")
        if as_of not in self._months:
            raise KeyError(f"{as_of} is not a day a month of this panel is scored on")
        months = {day: month for day, month in self._months.items() if day <= as_of}
        return View(as_of, universe=self.universe, months=months, members=_members_of(months, self._members),
                    tables={name: _cut(frame, as_of) for name, frame in self._tables.items()}, hand=self._hand,
                    kept={day: self._kept[day] for day in months})

    def table(self, name: str, upto: date | None = None) -> pd.DataFrame:
        """The rows of one of the panel's tables dated on or before this view's day (or `upto`, if earlier)."""
        if name not in self._tables:
            raise KeyError(f"the panel has no table {name!r}; it has {sorted(self._tables) or 'none'}")
        day = upto or self.as_of
        self._not_later(day, f"the table {name}")
        return _cut(self._tables[name], day)

    def remember(self, tag, build):
        """`build()`, worked out once for this day and kept: several features of one month share a costly
        step (the four factors and their composite are one scoring run)."""
        kept = self._kept[self.as_of]
        if tag not in kept:
            kept[tag] = build()
        return kept[tag]
