"""Made-up closes for WS-06's feature tests, written as price files and read through the lab's own loader and price door, with
the lab's two ready-made tables as it shapes them. No price of the lab's and no return is read."""
from __future__ import annotations

import copy
from datetime import date

import numpy as np
import pandas as pd

from research.lab import calendar, loader
from research.lab.features import interface
from tests.research.test_lab_prices import _files, _three_files

MONTH = calendar.Month("2019-06", date(2019, 5, 31), date(2019, 6, 3))         # the hold is entered in June 2019: May is read
AS_OF = MONTH.as_of
DAYS = [day.date() for day in pd.bdate_range("2016-01-04", "2019-06-28")]
KNOWN = [day for day in DAYS if day <= AS_OF]
LATER = [day for day in DAYS if day > AS_OF]


def series(level, days=DAYS) -> pd.Series:
    """Closes by day; `level` is a number, a list as long as `days`, or level(day)."""
    values = [level(day) for day in days] if callable(level) else level if isinstance(level, (list, np.ndarray)) else [level] * len(days)
    return pd.Series([float(value) for value in values], index=list(days))


def last(count: int, level=None) -> pd.Series:
    """The last `count` closes known on the scoring day, and the later ones too. With no level: a wobble round 100."""
    days = KNOWN[-count:] + LATER
    return series(level if level is not None else [100 + 3 * np.sin(place) for place in range(len(days))], days)


def walk(seed: int, days=DAYS, size: float = 0.02) -> pd.Series:
    return series(50 * np.cumprod(1 + np.random.default_rng(seed).normal(0, size, len(days))), days)


def table_of_codes(codes: dict, on: date = AS_OF) -> pd.DataFrame:
    return pd.DataFrame({"date": pd.Series([on] * len(codes), dtype="object"), "key": pd.Series(list(codes), dtype="object"),
                         "sic": pd.Series(list(codes.values()), dtype="object")})


def table_of_spy(closes: pd.Series) -> pd.DataFrame:
    return pd.DataFrame({"date": pd.Series(list(closes.index), dtype="object"), "close": closes.to_numpy(dtype="float64")})


class _FromFiles:
    """The lab's own loader (loader.Lab) on these closes, each name's written as its price files. A name with the same closes is
    written, read and handed over by the loader ONCE IN A PROCESS, and what it handed over is kept: the twelve features are
    each tested on the same few made-up markets (25 Dec 2026, the faster hook). Each caller gets a copy of its own, so nothing
    one test does to a name can be seen by another."""
    _kept: dict[tuple, loader.Handed] = {}       # {(the name, its closes, the day it is scored on): what the loader handed over}

    def __init__(self, tmp_path, closes: dict):
        self.closes, self.first = closes, tmp_path / "first"
        self.first.mkdir(parents=True, exist_ok=True)
        self.lab = loader.Lab(_files(tmp_path), today={}, earlier={}, carried=set(), facts_of=lambda cik: None, profile_of=lambda key, cik: None)

    def name(self, key, as_of, entry):
        held = self.closes.get(key)
        if held is None:                         # a name with no price file: the loader is asked each time
            return self.lab.name(key, as_of, entry)
        of = (key, tuple(held.items()), as_of, entry)
        if of not in self._kept:
            _three_files(self.first, key, [(day.isoformat(), value, value, value) for day, value in held.items()])
            self._kept[of] = self.lab.name(key, as_of, entry)
        return copy.deepcopy(self._kept[of])


def view(tmp_path, closes: dict, *, spy: pd.Series | None = None, codes=None, members: list | None = None) -> interface.View:
    """The view of the scoring day over these closes. `codes`: {key: four-digit code}, or a frame as the lab shapes it."""
    source = _FromFiles(tmp_path, closes)
    tables = {}
    if spy is not None:
        tables["spy_closes"] = table_of_spy(spy)
    if codes is not None:
        tables["sic_codes"] = codes if isinstance(codes, pd.DataFrame) else table_of_codes(codes)
    return interface.Panel(source, [MONTH], {MONTH.label: members or sorted(closes)}, universe="sp500", tables=tables).at(AS_OF)
