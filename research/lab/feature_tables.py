"""
The tables the lab gives a feature, ready made. The first two (the owner, 23 Dec 2026, his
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

And three more (research/plans/filed-figures-design.md, approved 23 Dec 2026).
A feature reads them through research.lab.features.filed and asks for all
three together:

  filed_figures  date, filings, item, tag, period_end, kind, value. One figure
               a row, dated the day it became public (research.lab
               .filed_figures says how each is made). Held to FILED_RESULT.
  filed_for    date, key, filings. Whose filings stand for a name in each
               member month, dated the day the month is scored on: a ticker
               can change company. A name the lab has no company number for
               has no row. Held to FILED_RESULT.
  market_caps  date, key, market_cap, share_count_source,
               share_count_age_days (the last two since 25 Dec 2026). The
               lab's own, a row a member month, from the universe table, held
               to the hash that holds the SIC codes. A name without one has no
               row, and nor has a month ruled blank in FILED_FOR_RULINGS or in
               MARKET_CAP_BLANK (JCI, to October 2016): the file is not
               changed, and the row is not handed over.

WHAT IS NOT PLAIN ABOUT EACH, and is printed in the report of a run that was
handed it (SIC_LIMIT, SPY_LIMIT):
  - the SIC code is today's, applied to the past;
  - SPY's closes have the dividends in them, and a feature's own closes have
    none. An adjusted close is moved by every dividend paid AFTER its day, so
    the level of an old close knows of later dividends. A change between two
    closes does not: that factor is in both.

THE HARNESS (research.lab.harness) refuses a new feature's run that is handed
a table under one of these names that is not the lab's own, value for
value, as made again from the files at the run. Nothing here makes a call, and
nothing computes a return.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import pandas as pd

from research.lab import company_numbers, paths

SIC_CODES, SPY_CLOSES = "sic_codes", "spy_closes"
FILED_FIGURES, FILED_FOR, MARKET_CAPS = "filed_figures", "filed_for", "market_caps"
NAMES = (SIC_CODES, SPY_CLOSES, FILED_FIGURES, FILED_FOR, MARKET_CAPS)
RESULT = Path(__file__).resolve().parents[1] / "workstreams" / "phase_2" / "results" / "feature_tables.json"
FILED_RESULT = RESULT.with_name("filed_figures.json")
FILED_FOR_RULINGS = RESULT.parents[1] / "filed_for_rulings.csv"          # the owner, 24 Dec 2026: filed_for is made by it, and market_caps read by it
MARKET_CAP_BLANK = FILED_FOR_RULINGS.with_name("market_cap_blank.csv")    # months ruled to have no market cap though their filings stand
COUNT_COLUMNS = ("share_count_source", "share_count_age_days")
FILED_LIMIT = ("the score's four controls still skip the fourth quarter on about 84% of name-dates, and these figures do not. So a value or "
               "quality entry can look new only because it repairs that flaw, and its findings report says so beside the incremental row")
FILED_FOR_LIMIT = ("a name with no company number that month has no row, and nor has one ruled blank there because the lab's lists gave it another "
                   "company (JCI, CB, KNX and AVGO: filed_for_rulings.csv)")
MARKET_CAP_LIMIT = ("it needs a close on the day, so January 2016, scored before the first bar, has none. Its share count is the newer of two "
                    "filed ones, at most 200 days old; for names with more than one class of share it is a quarter's average, at most 280 days old. It is "
                    "blank while a new count waits for a second filing, and on a count from before a deal completed within 24 months of an S-4. JCI's is "
                    "blank through 31 Oct 2016. In 81 member months it goes by a ruling (market_cap_count_rulings.csv): the balance sheet's count for CPAY, GXO, JBHT, PCG, GNW and DLTR, "
                    "and none for RGA, PR and AA. Known and left: GRMN's count is 4% to 10% too large to January 2020, CZR's is older than a sale of shares on 30 Oct 2020, and GME's and RGEN's of "
                    "autumn 2026 are not settled")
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


def _held(path: Path, result, name: str, index: str, called: str | None = None) -> tuple[bytes, str]:
    """(the file's bytes, its hash), only if it is the file the record `result` names under `name` for the index."""
    named = json.loads(paths.must_exist(Path(result)).read_text(encoding="utf-8")).get(name, {}).get(index)
    if not named:
        raise NotTheLabsTable(f"{Path(result).name} names no table of {called or name} for the {index}. Nothing was handed over.")
    body = paths.must_exist(path).read_bytes()   # read once: the hash is of the bytes the table comes from
    found = hashlib.sha256(body).hexdigest()
    if found != named["sha256"]:
        raise NotTheLabsTable(f"{path.name} is not the file its record names (its hash is {found[:12]}..., the record's "
                              f"{str(named['sha256'])[:12]}...). Nothing was handed over.")
    return body, found


def _member_months(path: Path, body: bytes, columns: tuple, index: str, as_of_days: dict) -> pd.DataFrame:
    """Columns of the universe table, a row a member month, only if its months are the index's."""
    facts = pd.read_parquet(io.BytesIO(body), columns=["month", "ticker", *columns])
    strangers = sorted(set(facts["month"]) - set(as_of_days))
    if strangers:
        raise NotTheLabsTable(f"{path.name} holds months the {index} does not have: {', '.join(map(str, strangers[:5]))}. Nothing was handed over.")
    return facts


def filed_figures(path, result, index: str) -> LabTable:
    """The filed figures of one index's names, only if the file is the one the record names."""
    body, found = _held(Path(path), result, FILED_FIGURES, index)
    frame = pd.read_parquet(io.BytesIO(body))
    return LabTable(frame, {"name": FILED_FIGURES, "file": Path(path).name, "sha256": found, "rows": len(frame), "limit": FILED_LIMIT})


def filed_for(path, result, index: str, as_of_days: dict) -> LabTable:
    """Whose filings stand for each name in each member month, only if the file is the one the record names."""
    body, found = _held(Path(path), result, FILED_FOR, index)
    frame = pd.read_parquet(io.BytesIO(body))
    strangers = sorted(set(frame["date"]) - set(as_of_days.values()))
    if strangers:
        raise NotTheLabsTable(f"{Path(path).name} holds days the {index} is not scored on: {', '.join(map(str, strangers[:5]))}. Nothing was handed over.")
    return LabTable(frame, {"name": FILED_FOR, "file": Path(path).name, "sha256": found, "rows": len(frame), "limit": FILED_FOR_LIMIT})


def market_caps(universe, result, index: str, as_of_days: dict) -> LabTable:
    """The lab's market caps of one index's members, from the universe table, held to the record that holds the SIC codes, each with where its share count
    came from and how old it is (the owner, 25 Dec 2026)."""
    path = Path(universe)
    body, found = _held(path, result, SIC_CODES, index, "SIC codes")
    facts = _member_months(path, body, ("market_cap", *COUNT_COLUMNS), index, as_of_days)
    rulings = company_numbers.read_filed_for_rulings(paths.must_exist(FILED_FOR_RULINGS))
    with open(paths.must_exist(MARKET_CAP_BLANK), encoding="utf-8", newline="") as handle:
        blank = list(csv.DictReader(handle))

    def is_ruled(key: str, day: date) -> bool:
        return ((company_numbers.ruling_on(key, day, rulings) or {}).get("market_cap") == "blank"
                or any(row["key"] == key and row["first_as_of"] <= day.isoformat() <= row["last_as_of"] for row in blank))

    ruled = [is_ruled(str(key), as_of_days[month]) for month, key in zip(facts["month"], facts["ticker"])]
    there = facts["market_cap"].notna()
    has = facts[there & ~pd.Series(ruled, index=facts.index, dtype=bool)].sort_values(["month", "ticker"], kind="mergesort")
    frame = pd.DataFrame({"date": pd.Series([as_of_days[month] for month in has["month"]], dtype="object"),
                          "key": pd.Series([str(key) for key in has["ticker"]], dtype="object"),
                          "market_cap": has["market_cap"].to_numpy(dtype="float64"),
                          "share_count_source": pd.Series([str(source) for source in has["share_count_source"]], dtype="object"),
                          "share_count_age_days": has["share_count_age_days"].to_numpy(dtype="float64")})
    return LabTable(frame, {"name": MARKET_CAPS, "file": path.name, "sha256": found, "rows": len(frame),
                            "member_months_with_no_market_cap": len(facts) - len(frame), "member_months_blank_by_a_ruling": int(there.sum()) - len(frame),
                            "limit": MARKET_CAP_LIMIT})


def sic_codes(universe, result, index: str, as_of_days: dict) -> LabTable:
    """The SIC codes of one index's members, from the universe table at `universe`, only if it is the file the record
    `result` names for the index by its hash.

    as_of_days   {month label: the day the month is scored on}: the date each row carries"""
    path = Path(universe)
    body, found = _held(path, result, SIC_CODES, index, "SIC codes")
    facts = _member_months(path, body, ("sic",), index, as_of_days)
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
