"""
From a name's saved price files to the stretches the returns door takes (plan
task 2.13).

The files are as the pulls wrote them. In <pull>/raw/<name>.json: {"rows":
[[day, close, volume], ...]}, and for a name whose two as-of answers were not
one series, the second answer under "other_rows". In <pull>/all/<name>.json:
{"rows": [[day, fully adjusted close], ...]}. There are two pulls: the first
(by the ticker a name has today, or had when it left) and the earlier-ticker
pull.

Which bars are a name's own is not decided here. It is read from two lists,
each row with its evidence: series_rulings.csv and price_pieces.csv
(research/workstreams/phase-1/). The rules that turn them into stretches are
research.lab.series (pieces_for, own_stretches) and the link across a join is
research.lab.returns.link_across.

A third list changes the adjusted closes themselves: split_list_fixes.csv, the
rulings on the split lists (the owner, 7 Dec 2026). A price file carries a factor
on the day of some spin-offs and mergers as if the shares had been split, and
lacks a real split now and then. `price_changes` is the one door for what is
done about each; `stretches_for` applies it.

A stretch here is what research.lab.returns.forward_return takes:
{"closes": the fully adjusted closes of the name's own traded days, "ends",
"link", "piece", "why"}.

Nothing here computes a return. A missing file or a missing day is an error,
never a shorter series: a shorter series would look like a company that
stopped trading.
"""
from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from datetime import date
from functools import lru_cache
from pathlib import Path

import pandas as pd

from research.lab import paths, returns, series
from research.lab0 import past_prices

GAP_DAYS = 30                    # the bankruptcy-gap rule (registry phase_1_decisions, bankruptcy_gaps)
ADJUSTED = {"all": "fully adjusted", "split": "split-adjusted"}       # the folder of a pull, and what its closes are
_LISTS = Path(__file__).resolve().parents[1] / "workstreams" / "phase-1"


@dataclass(frozen=True)
class Files:
    """Where the price files and the two lists of rulings are."""
    first: Path                  # the first pull's folder (holds raw/ and all/)
    earlier: Path                # the earlier-ticker pull's folder
    rulings: Path                # series_rulings.csv
    pieces: Path                 # price_pieces.csv
    fixes: Path                  # split_list_fixes.csv: the rulings on the split lists
    spin_off_factors: object     # the result file, or files, of the closes pulls: the engine's factor for each spin-off ruled to get one
    dividends_twice: Path | None = None     # dividends_listed_twice.csv: the dividends Alpaca's list holds twice (None: no such fix)
    no_list: Path | None = None             # spin_offs_in_no_list.csv: spin-offs the price files' lists do not hold (None: no such fix)
    dividends_of_others: Path | None = None  # dividends_of_another_company.csv: days the series takes out another company's dividend
    dividends_filed: Path | None = None      # dividends_at_the_filed_amount.csv: dividends listed at another amount than the filing's
    days_ruled: Path | None = None           # days_as_ruled.csv: single days put right as ruled on 26 Dec 2026 (None: no such fix)


def default_files() -> Files:
    """The lab's own: the two Phase 1 pulls and the lists kept with the workstream."""
    return Files(first=paths.raw("alpaca", "phase1_2016"), earlier=paths.raw("alpaca", "phase1_2016_earlier"),
                 rulings=_LISTS / "series_rulings.csv", pieces=_LISTS / "price_pieces.csv",
                 fixes=default_fixes(), spin_off_factors=default_spin_off_factors(), dividends_twice=default_dividends_twice(),
                 no_list=default_no_list(), dividends_of_others=default_dividends_of_others(), dividends_filed=default_dividends_filed(), days_ruled=default_days_ruled())


def default_days_ruled() -> Path:
    """The table of single days put right as ruled on report 02d (the owner, 26 Dec 2026: rulings Q, S, U, AA and BB)."""
    return _LISTS.parent / "phase_2" / "days_as_ruled.csv"


def default_dividends_filed() -> Path:
    """The table of dividends Alpaca lists at an amount different from the filing (the owner, 12 Dec 2026: "the filed
    amount is used"). The door was given it only after the fix of MAC's day was recorded with what it touches
    (commit 3670ae2)."""
    return _LISTS / "dividends_at_the_filed_amount.csv"


def default_dividends_of_others() -> Path:
    """The table of the days on which a fully adjusted series takes out another company's dividend (the owner, 11 Dec
    2026). The door was given it only after the fix of BNY's days was recorded with what it touches (commit
    d3ce1c4)."""
    return _LISTS / "dividends_of_another_company.csv"


def default_no_list() -> Path:
    """The table of spin-offs that no list of the price files holds (the owner, 10 Dec 2026). The door was given it
    only after the fix was recorded under WS00-H2016 with what it touches (commit d51c921)."""
    return _LISTS / "spin_offs_in_no_list.csv"


def default_dividends_twice() -> Path:
    """The table of dividends Alpaca's list holds more than once (the owner, 8 Dec 2026, that night). The door was
    given it only after the fix was recorded under WS00-H2016 with what it touches (commit 4f06a00)."""
    return _LISTS / "dividends_listed_twice.csv"


def default_fixes() -> Path:
    """The table of rulings on the split lists (the owner, 7 Dec 2026)."""
    return _LISTS / "split_list_fixes.csv"


def default_spin_off_factors() -> tuple[Path, ...]:
    """The results of the three pulls of the closes a spin-off's factor is worked out from: the new
    companies' first closes (7 Dec 2026), those of the spin-offs left "as is" (8 Dec), and the closes
    the owner's two rules of 8 Dec needed (a new company with bars before its listed day; a company that
    already traded). "Wherever a first close is cited and pulled, the engine's factor is used." A factor
    is APPLIED only where a row of the table of fixes asks for it: the files also hold the factors of rows
    left "as is" (an expected rate).

    The fourth file (that night): the saved answers for Brighthouse and Dow judged again, with no call, by
    the rule for bars before the listed day as the owner changed it (no volume never counts; 20 trading days).

    The fifth (10 Dec 2026): the first closes of Varex and DT Midstream, two spin-offs that no list holds.
    Their factors are applied by no_list_changes, where a row of the table of such days asks for one.

    The sixth (11 Dec 2026, night): the first closes of the companies handed out in 15 spin-offs of 2021-26
    that no list holds (the owner: "(b): carry on as ordered"). Applied by no_list_changes, as the fifth's.

    The seventh and eighth (12 Dec 2026; the owner: "The nine Alpaca calls: go"): the first closes of 3 more new listings
    (Loyalty Ventures, Constellation Energy, Veralto), and the closes on the day of 5 companies that already traded
    and were handed out (Wabtec on GE's day of 25 February 2019; BellRing, Warner Bros. Discovery, Nextracker and
    Waters). Applied by no_list_changes.

    The ninth (26 Dec 2026, rulings Q, R and T on report 02d): the closes on the day of the hand-outs the files miss altogether, and Trane's. Applied by
    no_list_changes, and by the table of fixes where a reverse split came the same day (DWDP, ENOV) or the day is listed (TT).

    The tenth (27 Dec 2026, rulings CC and GG), named before the ninth here, whose place at the end the review's scripts rely on: the
    hand-outs that stayed out of part B and went in after the last six calls. Applied by no_list_changes."""
    return (_LISTS / "results" / "spin_off_first_closes.json", _LISTS / "results" / "spin_off_as_is_first_closes.json",
            _LISTS / "results" / "spin_off_closes_by_rule.json", _LISTS / "results" / "spin_off_closes_by_changed_rule.json",
            _LISTS / "results" / "spin_off_no_list_first_closes.json", _LISTS / "results" / "big_steps_first_closes.json",
            _LISTS / "results" / "seven_first_closes.json", _LISTS / "results" / "seven_closes_on_the_day.json",
            _LISTS.parent / "phase_2" / "results" / "returns_cc_first_closes.json",
            _LISTS.parent / "phase_2" / "results" / "returns_b_first_closes.json")


@lru_cache(maxsize=4)
def spin_off_factors(path) -> dict[str, dict[date, float]]:
    """{key: {day: the engine's spin-off factor}} from the result files of the closes pulls: one path, or
    several. An event with no factor in a file (its close did not pass its check there) is left out of
    that file's part; it may have one in another. The same event with two DIFFERENT factors in two files
    is an error, not a choice."""
    out: dict[str, dict[date, float]] = {}
    for one in ((path,) if isinstance(path, (str, Path)) else tuple(path)):
        for event in json.loads(Path(one).read_text(encoding="utf-8"))["each"]:
            factor = event.get("the_engines_spin_off_factor")
            if factor is None:
                continue
            day, mine = date.fromisoformat(event["day"]), out.setdefault(event["key"], {})
            if day in mine and abs(mine[day] - float(factor)) > 1e-12:
                raise ValueError(f"{event['key']} {event['day']}: two result files give two engine's factors, {mine[day]} and {float(factor)}")
            mine[day] = float(factor)
    return out


def price_changes(key: str, files: Files) -> list[dict]:
    """THE PRICE-SERIES DOOR (the owner's ruling of 7 Dec 2026). What the rulings on the split lists do to one
    name's ADJUSTED closes: [{"day", "multiplier", "no_return_across", "kind", "why"}], oldest first, as
    research.lab.split_lists.for_price_series gives it. [] for a name with no ruling that changes its
    series. `multiplier` is for the closes BEFORE the day (fixed_closes); `no_return_across` means the
    name's stretch before the day ends there and no return crosses it; the kind "gone" means it ends
    there as at a bankruptcy gap (CUTS).

    stretches_for applies it to the fully adjusted closes, for returns. ANYTHING ELSE THAT READS A NAME'S
    ADJUSTED CLOSES (the split-adjusted closes the engine reads for momentum) MUST APPLY THE SAME, from
    here: a spin-off that the price file lists as a one-for-four split shows a fall of three quarters
    that never happened. The one kind that is for the split-adjusted closes and not for the fully adjusted
    ones is "remove for momentum alone" (ruling FF, 27 Dec 2026): stretches_for sees to it."""
    from research.lab import split_lists

    rows = [row for row in _fixes_for(key, files) if row["price_series"] != "as is"]
    if not rows:
        return []
    return split_lists.for_price_series(rows, own_splits(key, files), spin_off_factors(files.spin_off_factors).get(key, {}))


STEP_WITHIN = 5e-5               # a ruling's step and the step the file holds must agree to this share of the step


@lru_cache(maxsize=4)
def _twice(path: Path) -> dict:
    from research.lab import double_dividends

    return double_dividends.read_table(path)


def dividend_changes(key: str, files: Files) -> list[dict]:
    """A DIVIDEND ALPACA'S LIST HOLDS TWICE IS TAKEN OUT ONCE (the owner, 8 Dec 2026, that night;
    research.lab.double_dividends). What the table of such dividends does to one name's FULLY ADJUSTED
    closes: [{"day", "multiplier", "rows", "rate", "why"}], oldest first, for the rows ruled "take out once".
    `multiplier` is for the closes BEFORE the ex-day (fixed_closes): one dividend's figure for each repeat,
    worked out from the name's own close as traded the day before. [] with no table or no such row.

    ONLY THE FULLY ADJUSTED CLOSES (returns): the split-adjusted closes carry no dividend, so stretches_for
    applies this for adjusted="all" and never for "split".

    A ruling must find the series as it was ruled on: the step the fully adjusted file holds on the ex-day
    must be the table's. If it is not, or the day is not one of the name's own traded days, that is an
    error, not a silence."""
    if files.dividends_twice is None:
        return []
    later = {row["day"] for row in _ruled_days(files.days_ruled).get(key, [])} if files.days_ruled is not None else set()
    # a day ruled again on 26 Dec 2026 takes that ruling in the place of this one (Aimco, 3 November 2020): ruled_day_changes puts back all the file carries
    rows = [row for row in _twice(files.dividends_twice).get(key, []) if row["fix"] and row["day"] not in later]
    if not rows:
        return []
    from research.lab import double_dividends

    folder = {"first": files.first, "earlier": files.earlier}
    pieces = _own_pieces(key, files)
    out = []
    for row in sorted(rows, key=lambda row: row["day"]):
        day = row["day"]
        holder = next(((piece, raw_rows, own) for piece, raw_rows, own in pieces if day in own), None)
        before = max((d for d in holder[2] if d < day), default=None) if holder else None
        if holder is None or before is None:
            raise ValueError(f"{key} {day}: a dividend ruled listed twice goes ex on a day that is not one of the name's own traded days, "
                             "or has no own bar before it")
        piece, raw_rows, _ = holder
        raw = {date.fromisoformat(r[0]): float(r[1]) for r in raw_rows}
        got = _load(folder[piece], "all", key)
        if got is None:
            raise FileNotFoundError(f"{key}: no fully adjusted file for its {piece} piece in {folder[piece]}")
        adjusted = {date.fromisoformat(r[0]): float(r[1]) for r in got["rows"] if r[1]}
        held = double_dividends.step(raw[before], adjusted[before], raw[day], adjusted[day])
        if row["the_series_step"] is None or abs(held / row["the_series_step"] - 1.0) > STEP_WITHIN:
            raise ValueError(f"{key} {day}: the ruling was made on a step of {row['the_series_step']}; the fully adjusted file holds {held:.6f}")
        # `carried`: how often the SERIES carries the dividend. The rows the list holds, but for a dividend listed once and
        # carried twice (the owner, 11 Dec 2026: "every real dividend is taken out exactly once, whatever doubled it").
        out.append({"day": day, "multiplier": double_dividends.multiplier(raw[before], row["rate"], rows=row["carried"]), "rows": row["rows"],
                    "rate": row["rate"], "why": row["why"]})
    return out


@lru_cache(maxsize=4)
def _others(path: Path) -> dict:
    from research.lab import whose_dividends

    return whose_dividends.read_table(path)


def others_dividend_changes(key: str, files: Files) -> list[dict]:
    """ANOTHER COMPANY'S DIVIDEND IS PUT BACK (the owner, 11 Dec 2026: "take the other company's dividends out of the
    adjusted series as the doubled dividends were"; research.lab.whose_dividends). The fully adjusted file
    Alpaca gives for a symbol takes out the dividends recorded under that symbol, whoever paid them; on a day of
    the table the company whose series this is paid nothing. What the table does to one name's FULLY ADJUSTED
    closes: [{"day", "multiplier", "rate", "why"}], oldest first. `multiplier` is for the closes BEFORE the day
    (fixed_closes): THE STEP THE FILE CARRIES ON THE DAY, measured in the files (series_step), which puts back
    exactly what was taken out. [] with no table or no row for the name.

    ONLY THE FULLY ADJUSTED CLOSES (returns): the split-adjusted closes carry no dividend, so stretches_for
    applies this for adjusted="all" and never for "split".

    A row must find the series as it was made on: the step the fully adjusted file holds on the day must be
    the table's. If it is not, or the day is not one of the name's own traded days, that is an error, not a
    silence."""
    if files.dividends_of_others is None:
        return []
    rows = _others(files.dividends_of_others).get(key, [])
    out = []
    for row in rows:
        day = row["day"]
        step = series_step(key, day, files)
        if step is None:
            raise ValueError(f"{key} {day}: another company's dividend is dated on a day that is not one of the name's own traded days, "
                             "or has no own bar before it")
        held = step["fully_adjusted_step"]
        if abs(held / row["the_series_step"] - 1.0) > STEP_WITHIN:
            raise ValueError(f"{key} {day}: the table's row was made on a step of {row['the_series_step']}; the fully adjusted file holds "
                             f"{held:.6f}")
        out.append({"day": day, "multiplier": held, "rate": row["rate"], "why": row["why"]})
    return out


@lru_cache(maxsize=4)
def _filed(path: Path) -> dict:
    from research.lab import filed_dividends

    return filed_dividends.read_table(path)


def filed_amount_changes(key: str, files: Files) -> list[dict]:
    """A DIVIDEND LISTED AT AN AMOUNT DIFFERENT FROM THE FILING TAKES THE FILED AMOUNT (the owner, 12 Dec 2026: "where
    Alpaca lists a dividend at an amount different from the filing, and the filing is cited, the filed amount is
    used"; research.lab.filed_dividends). What the table of such dividends does to one name's FULLY ADJUSTED closes:
    [{"day", "multiplier", "listed_rate", "filed_rate", "why"}], oldest first. `multiplier` is for the closes
    BEFORE the ex-day (fixed_closes): the step the file carries on the day, measured in the files (series_step),
    over ONE dividend of the filed amount at the name's own close as traded the day before. What Alpaca took out
    is put back and one dividend of the filed amount is taken out. [] with no table or no row for the name.

    ONLY THE FULLY ADJUSTED CLOSES (returns): the split-adjusted closes carry no dividend, so stretches_for
    applies this for adjusted="all" and never for "split".

    A row must find the series as it was made on: the step the fully adjusted file holds on the day must be the
    table's, and the day one of the name's own traded days with an own bar before it. ONE DAY, ONE RULING: a day
    that is also in the table of dividends listed twice (ruled "take out once") or in the table of another
    company's dividends is an error. Anything else is an error too, not a silence."""
    if files.dividends_filed is None:
        return []
    rows = _filed(files.dividends_filed).get(key, [])
    if not rows:
        return []
    from research.lab import filed_dividends

    ruled_too = {row["day"] for row in (_twice(files.dividends_twice).get(key, []) if files.dividends_twice is not None else []) if row["fix"]}
    ruled_too |= {row["day"] for row in (_others(files.dividends_of_others).get(key, []) if files.dividends_of_others is not None else [])}
    out = []
    for row in rows:
        day = row["day"]
        if day in ruled_too:
            raise ValueError(f"{key} {day}: the day is in the table of dividends at the filed amount and in another table of dividends")
        step = series_step(key, day, files)
        if step is None:
            raise ValueError(f"{key} {day}: a dividend ruled to take its filed amount goes ex on a day that is not one of the name's own "
                             "traded days, or has no own bar before it")
        held = step["fully_adjusted_step"]
        if abs(held / row["the_series_step"] - 1.0) > STEP_WITHIN:
            raise ValueError(f"{key} {day}: the table's row was made on a step of {row['the_series_step']}; the fully adjusted file holds "
                             f"{held:.6f}")
        out.append({"day": day, "multiplier": filed_dividends.multiplier(step["close_as_traded_the_day_before"], row["filed_rate"], the_step=held),
                    "listed_rate": row["listed_rate"], "filed_rate": row["filed_rate"], "why": row["why"]})
    return out


@lru_cache(maxsize=4)
def _ruled_days(path: Path) -> dict:
    from research.lab import days_as_ruled

    return days_as_ruled.read_table(path)


def ruled_day_changes(key: str, files: Files) -> list[dict]:
    """A SINGLE DAY PUT RIGHT AS RULED (the owner, 26 Dec 2026; research.lab.days_as_ruled): a dividend the series carries at another amount is taken out once, and a
    day whose holder got new shares or a large dividend gets the holder's return. What the table does to one name's FULLY ADJUSTED closes: [{"day", "multiplier",
    "kind", "ruling", "why"}], oldest first. `multiplier` is for the closes BEFORE the day (fixed_closes): it puts back all the file takes out that day and takes out
    what is ruled. [] with no table or no row for the name.

    ONLY THE FULLY ADJUSTED CLOSES (returns), as the other dividend doors. A split ruled for the same day (a stock dividend) comes on top, through price_changes.

    A row must find the series as it was made on: the step the table's, and the day one of the name's own traded days with an own bar before it. ONE DAY, ONE RULING: a
    day that is also in the table of another company's dividends, of the filed amounts or of the spin-offs in no list is an error. A row of the table of dividends listed
    twice is older, and gives way (dividend_changes)."""
    if files.days_ruled is None:
        return []
    rows = _ruled_days(files.days_ruled).get(key, [])
    if not rows:
        return []
    from research.lab import days_as_ruled

    ruled_too = {row["day"] for path, read in ((files.dividends_of_others, _others), (files.dividends_filed, _filed), (files.no_list, _no_list)) if path is not None for row in read(path).get(key, [])}
    out = []
    for row in rows:
        day = row["day"]
        if day in ruled_too:
            raise ValueError(f"{key} {day}: the day is in the table of days as ruled and in another table that changes the same closes")
        step = series_step(key, day, files)
        if step is None:
            raise ValueError(f"{key} {day}: a day as ruled is not one of the name's own traded days, or has no own bar before it")
        held = step["fully_adjusted_step"]
        if abs(held / row["the_series_step"] - 1.0) > STEP_WITHIN:
            raise ValueError(f"{key} {day}: the table's row was made on a step of {row['the_series_step']}; the fully adjusted file holds {held:.6f}")
        multiplier = days_as_ruled.multiplier(row, close_before=step["close_as_traded_the_day_before"], close=step["close_as_traded_on_the_day"], the_step=held)
        out.append({"day": day, "multiplier": multiplier, "kind": row["kind"], "ruling": row["ruling"], "why": row["why"]})
    return out


NO_LIST_KINDS = ("spin-off factor", "as is")


def read_no_list(path) -> dict[str, list[dict]]:
    """{key: [{"day", "new_symbol", "price_series", "the_series_step", "why"}]} from the table of spin-offs that
    no list of the price files holds (research/workstreams/phase-1/spin_offs_in_no_list.csv; the owner, 10 Dec 2026).

    price_series      "spin-off factor": the engine's factor goes in (no_list_changes). "as is": nothing is
                      changed; the row is there so that the day is known as a spin-off's (a known limit).
    the_series_step   the step the FULLY ADJUSTED file carries on the day, Alpaca's own adjustment, as measured
                      when the row was ruled (series_step). The door holds the file to it.
    Anything this reader does not know is an error."""
    out: dict[str, list[dict]] = {}
    with open(path, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            kind = row["price_series"].strip()
            if kind not in NO_LIST_KINDS:
                raise ValueError(f"{row['key']} {row['day']}: the price-series fix {kind!r} is not one this reader knows ({', '.join(NO_LIST_KINDS)})")
            out.setdefault(row["key"], []).append({"day": date.fromisoformat(row["day"]), "new_symbol": row["new_symbol"].strip(),
                                                   "price_series": kind, "the_series_step": float(row["the_series_step"]), "why": row["why"]})
    return out


@lru_cache(maxsize=4)
def _no_list(path: Path) -> dict:
    return read_no_list(path)


def no_list_changes(key: str, files: Files, *, adjusted: str) -> list[dict]:
    """A SPIN-OFF THAT NO LIST HOLDS TAKES THE ENGINE'S FACTOR IN BOTH SERIES (the owner, 10 Dec 2026, of Varex and
    DT Midstream: "the engine's factor goes into both series, and the step in Alpaca's own adjusted series is
    taken out"). On such a day the split-adjusted file carries NO factor and the fully adjusted file carries a
    step, Alpaca's own adjustment. What the table of such days does to one name's closes:
    [{"day", "multiplier", "kind", "why"}], oldest first, for the rows ruled "spin-off factor". `multiplier`
    is for the closes BEFORE the day (fixed_closes):

      adjusted="split"   the engine's spin-off factor (momentum, the price in the market cap)
      adjusted="all"     the engine's factor x the step the fully adjusted file carries on the day: Alpaca's
                         own adjustment out, the engine's in (returns)

    [] with no table or no such row. No share count is scaled: nothing is listed, so nothing scaled one.

    A ruling must find the series as it was ruled on, whichever closes are asked for: the day one of the
    name's own traded days with an own bar before it; NO step in the split-adjusted file (with one, the day
    belongs in the table of fixes); the fully adjusted file's step the table's; an engine's factor for the
    day; and no row of the table of fixes on the same day. Anything else is an error, not a silence."""
    if adjusted not in ADJUSTED:
        raise ValueError(f"the door hands out {' or '.join(ADJUSTED)} closes, not {adjusted!r}")
    if files.no_list is None:
        return []
    rows = [row for row in _no_list(files.no_list).get(key, []) if row["price_series"] == "spin-off factor"]
    if not rows:
        return []
    ruled_too = {fix["day"] for fix in _fixes(files.fixes).get(key, [])}
    factors = spin_off_factors(files.spin_off_factors).get(key, {})
    out = []
    for row in sorted(rows, key=lambda row: row["day"]):
        day = row["day"]
        if day in ruled_too:
            raise ValueError(f"{key} {day}: the day is in both the table of fixes and the table of spin-offs in no list")
        step = series_step(key, day, files)
        if step is None:
            raise ValueError(f"{key} {day}: a spin-off ruled in no list is dated on a day that is not one of the name's own traded days, "
                             "or has no own bar before it")
        if abs(step["split_adjusted_step"] - 1.0) > STEP_WITHIN:
            raise ValueError(f"{key} {day}: the split-adjusted file carries a step of {step['split_adjusted_step']:.6f} on the day, so the day "
                             "is in a list after all and belongs in the table of fixes")
        if abs(step["fully_adjusted_step"] / row["the_series_step"] - 1.0) > STEP_WITHIN:
            raise ValueError(f"{key} {day}: the ruling was made on a step of {row['the_series_step']}; the fully adjusted file holds "
                             f"{step['fully_adjusted_step']:.6f}")
        if day not in factors:
            raise ValueError(f"{key} {day}: the ruling asks for the engine's spin-off factor, and there is none for that day")
        multiplier = factors[day] * (step["fully_adjusted_step"] if adjusted == "all" else 1.0)
        out.append({"day": day, "multiplier": multiplier, "kind": "spin-off factor, in no list", "why": row["why"]})
    return out


def fixed_closes(closes: pd.Series, changes: list[dict]) -> pd.Series:
    """`closes` (indexed by day) with every close BEFORE a change's day multiplied by its multiplier. A
    close before two changes takes both. What is handed in is not changed."""
    out = closes.astype(float).copy()
    for change in changes:
        if change["multiplier"] != 1.0:
            before = [day < change["day"] for day in out.index]
            out[before] = out[before] * change["multiplier"]
    return out


CUTS = ("no return across", "gone")          # the rulings of the table of fixes that end a stretch at their day


def _cut(stretch: dict, change: dict) -> list[dict]:
    """One stretch cut at the day of a ruling that ends it there: the bars before the day end as the ruling
    says, with its reason, and the bars from it are a stretch of their own that ends as the whole did.
    "no return across": no return may cross the day. "gone": the name is gone at its last bar before the
    day, as at a bankruptcy gap (the owner, 8 Dec 2026)."""
    day = change["day"]
    earlier = [d for d in stretch["days"] if d < day]
    if not earlier:
        return [stretch]
    return [{**stretch, "last": earlier[-1], "days": earlier, "ends": change["kind"], "link": "",
             "why": f"ruled on the split lists, {day.isoformat()}: {change['why']}"},
            {**stretch, "first": day, "days": [d for d in stretch["days"] if d >= day]}]


@lru_cache(maxsize=4)
def _fixes(path: Path) -> dict:
    from research.lab import split_lists

    return split_lists.read_fixes(path)


def _fixes_for(key: str, files: Files, *, table: Path | None = None) -> list[dict]:
    """The key's rows of the table of fixes that act on its OWN bars.

    A row dated on a traded day of one of the key's price files that the rulings say is NOT the key's own
    is about another company's bars under the ticker (Smurfit Westrock's file holds WestRock's before 8
    July 2024, and the table has WestRock's spin-off of May 2016 under SW). It is passed over: it is not
    an error, and it changes nothing of the key's. A row on a day NO file holds (a split from before the
    first bar) is kept, and so is every row on one of the key's own days."""
    rows = _fixes(table or files.fixes).get(key, [])
    if not rows:
        return []
    in_a_file, own = set(), set()
    for _, raw_rows, own_days in _own_pieces(key, files):
        in_a_file |= {date.fromisoformat(row[0]) for row in raw_rows if row[2] and row[2] > 0}
        own |= own_days
    return [row for row in rows if row["day"] in own or row["day"] not in in_a_file]


def share_splits(key: str, files: Files, *, fixes: Path | None = None) -> list[tuple[date, float]]:
    """One name's splits AS THEY SCALE A SHARE COUNT: own_splits by the rulings on the split lists
    (research.lab.split_lists.for_share_counts). own_splits is what the price files say; a price file
    also carries a factor for a spin-off, which is not a split of the company's shares (registry
    phase-1.yaml, P1-C2: 35 of the 197 listed events), and lacks a split now and then (Silgan, 2017).
    THE LAB'S MARKET CAP AND PHASE 0'S FIXED CORRECTION TAKE THEIR SPLITS FROM HERE."""
    from research.lab import split_lists

    return split_lists.for_share_counts(own_splits(key, files), _fixes_for(key, files, table=fixes))


def default_no_return_months() -> set[tuple[str, str, str]]:
    return no_return_months(_LISTS / "no_return_months.csv")


@lru_cache(maxsize=8)
def _rows(path: Path) -> tuple[dict, ...]:
    with open(path, encoding="utf-8", newline="") as handle:
        return tuple(csv.DictReader(handle))


def no_return_months(path: Path) -> set[tuple[str, str, str]]:
    """{(key, index, month)} ruled to have no return (no_return_months.csv)."""
    return {(row["key"], row["index"], row["month"]) for row in _rows(Path(path))}


@lru_cache(maxsize=4)
def last_price_day(files: Files) -> date:
    """The latest day any price file has a bar for, read from the raw files of
    both pulls. It is what research.lab.calendar.covered ends the calendar by.
    No price file at all is an error, not an empty calendar."""
    latest = ""
    for folder in (files.first, files.earlier):
        for path in (folder / "raw").glob("*.json") if (folder / "raw").is_dir() else ():
            if path.name == "MANIFEST.json":
                continue
            payload = json.loads(path.read_text(encoding="utf-8"))
            for rows in (payload.get("rows"), payload.get("other_rows")):
                if rows:
                    latest = max(latest, rows[-1][0])
    if not latest:
        raise FileNotFoundError(f"no price file with a bar in {files.first} or {files.earlier}")
    return date.fromisoformat(latest)


def _load(folder: Path, kind: str, key: str) -> dict | None:
    path = folder / kind / f"{past_prices.file_stem(key)}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def _closes(rows: list[list]) -> pd.Series:
    return pd.Series([float(row[1]) for row in rows], index=[date.fromisoformat(row[0]) for row in rows])


def stretches_for(key: str, files: Files, *, adjusted: str = "all") -> list[dict]:
    """One name's stretches, in date order, ready for
    research.lab.returns.forward_return. [] when the name has no price file.

    adjusted   which closes a stretch carries: "all", the fully adjusted closes that total returns are
               read from (the default), or "split", the split-adjusted closes the engine reads for
               momentum and for the price in its market cap (research.lab.loader). The rulings, the
               pieces, the gap rule and the price-series door are the same for both: a listed factor
               sits in both files."""
    from research.lab import split_lists

    if adjusted not in ADJUSTED:
        raise ValueError(f"the door hands out {' or '.join(ADJUSTED)} closes, not {adjusted!r}")
    folder = {"first": files.first, "earlier": files.earlier}
    piece_rows = [row for row in _rows(files.pieces) if row["key"] == key]
    ruling = next((row for row in _rows(files.rulings) if row["key"] == key), None)
    raw_files = {piece: _load(folder[piece], "raw", key) for piece in folder}
    pieces = series.pieces_for(key, piece_rows=piece_rows, ruling=ruling, load=lambda piece, _: raw_files[piece])
    if not pieces:
        return []

    def raw_closes(piece: str) -> pd.Series:
        if piece == "first":
            return _closes(raw_files["first"]["rows"])
        earlier = raw_files["earlier"]
        return _closes(earlier["rows"] if earlier else raw_files["first"]["other_rows"])

    kind = adjusted
    adjusted: dict[str, pd.Series] = {}
    for piece in {p["piece"] for p in pieces}:
        got = _load(folder[piece], kind, key)
        if got is None:
            raise FileNotFoundError(f"{key}: no {ADJUSTED[kind]} file for its {piece} piece in {folder[piece]}")
        adjusted[piece] = _closes([row for row in got["rows"] if row[1]])

    own = series.own_stretches(pieces, gap_days=GAP_DAYS)
    # The rulings on the split lists (price_changes): each acts in the file that holds its day. A file's
    # closes sit on their own base, so a multiplier is never carried into another piece's file.
    for change in price_changes(key, files):
        holder = next((i for i, stretch in enumerate(own) if change["day"] in stretch["days"]), None)
        if holder is None:
            raise ValueError(f"{key}: a ruling on the split lists is dated {change['day']}, which is not one of the name's own traded days")
        piece = own[holder]["piece"]
        if kind == "all" and change["kind"] == split_lists.MOMENTUM_ALONE:       # the holder's day in these closes is days_as_ruled.csv's (ruled_day_changes, below)
            if change["day"] not in {row["day"] for row in ruled_day_changes(key, files)}:
                raise ValueError(f"{key} {change['day']}: a factor taken out for momentum alone, and days_as_ruled.csv has no row for the day: the fully adjusted closes would keep it")
            continue
        adjusted[piece] = fixed_closes(adjusted[piece], [change])
        if change["kind"] in CUTS:
            own[holder:holder + 1] = _cut(own[holder], change)
    # A spin-off that no list holds (no_list_changes): the engine's factor in, in both kinds of closes, and
    # Alpaca's own step out of the fully adjusted ones; in the file that holds the day.
    for change in no_list_changes(key, files, adjusted=kind):
        piece = next((stretch["piece"] for stretch in own if change["day"] in stretch["days"]), None)
        if piece is None:
            raise ValueError(f"{key}: a spin-off ruled in no list is dated {change['day']}, which is not in one of the name's stretches")
        adjusted[piece] = fixed_closes(adjusted[piece], [change])
    # A dividend Alpaca's list holds twice (dividend_changes): taken out once, in the fully adjusted closes
    # only, and in the file that holds its ex-day. The split-adjusted closes carry no dividend.
    if kind == "all":
        for change in dividend_changes(key, files):
            piece = next(stretch["piece"] for stretch in own if change["day"] in stretch["days"])
            adjusted[piece] = fixed_closes(adjusted[piece], [change])
        # Another company's dividend (others_dividend_changes): put back, in the fully adjusted closes only, and
        # in the file that holds its day.
        for change in others_dividend_changes(key, files):
            piece = next((stretch["piece"] for stretch in own if change["day"] in stretch["days"]), None)
            if piece is None:
                raise ValueError(f"{key}: another company's dividend is dated {change['day']}, which is not in one of the name's stretches")
            adjusted[piece] = fixed_closes(adjusted[piece], [change])
        # A dividend listed at an amount different from the filing (filed_amount_changes): the filed amount in, in the
        # fully adjusted closes only, and in the file that holds its ex-day.
        for change in filed_amount_changes(key, files):
            piece = next((stretch["piece"] for stretch in own if change["day"] in stretch["days"]), None)
            if piece is None:
                raise ValueError(f"{key}: a dividend ruled to take its filed amount is dated {change['day']}, which is not in one of the "
                                 "name's stretches")
            adjusted[piece] = fixed_closes(adjusted[piece], [change])
        # A single day put right as ruled on 26 Dec 2026 (ruled_day_changes), in the fully adjusted closes only, and in the file that holds the day.
        for change in ruled_day_changes(key, files):
            piece = next((stretch["piece"] for stretch in own if change["day"] in stretch["days"]), None)
            if piece is None:
                raise ValueError(f"{key}: a day as ruled is dated {change['day']}, which is not in one of the name's stretches")
            adjusted[piece] = fixed_closes(adjusted[piece], [change])
    out = []
    for i, stretch in enumerate(own):
        whole = adjusted[stretch["piece"]]
        missing = [day for day in stretch["days"] if day not in whole.index]
        if missing:
            raise ValueError(f"{key}: {len(missing)} traded day(s) are not in the {ADJUSTED[kind]} file, first {missing[0]}")
        link = None
        if stretch["ends"] == "joins the next":
            following = own[i + 1]
            link = returns.link_across(
                stretch["link"], last_day=stretch["last"], first_day=following["first"], earlier_file_adjusted=whole,
                earlier_raw=raw_closes(stretch["piece"]), later_raw=raw_closes(following["piece"]))
        out.append({"closes": whole[stretch["days"]], "ends": stretch["ends"], "link": link,
                    "piece": stretch["piece"], "why": stretch["why"]})
    return out


def _own_pieces(key: str, files: Files) -> list[tuple[str, list[list], set[date]]]:
    """[(piece, the raw rows of its file, the days of it that are the name's own)], by the same rulings
    and pieces as stretches_for. [] when the name has no price file."""
    folder = {"first": files.first, "earlier": files.earlier}
    piece_rows = [row for row in _rows(files.pieces) if row["key"] == key]
    ruling = next((row for row in _rows(files.rulings) if row["key"] == key), None)
    raw_files = {piece: _load(folder[piece], "raw", key) for piece in folder}
    out = []
    for piece in series.pieces_for(key, piece_rows=piece_rows, ruling=ruling, load=lambda piece, _: raw_files[piece]):
        if piece["piece"] == "first":
            rows = raw_files["first"]["rows"]
        else:
            earlier = raw_files["earlier"]
            rows = earlier["rows"] if earlier else raw_files["first"]["other_rows"]
        own = set(series.own_days(sorted(piece["days"]), not_before=piece.get("not_before"), not_after=piece.get("not_after")))
        out.append((piece["piece"], rows, own))
    return out


def series_step(key: str, day: date, files: Files) -> dict | None:
    """THE STEP EACH ADJUSTED FILE CARRIES ON A DAY, measured against the closes as traded: (close as traded /
    adjusted close) on the name's last own traded day before `day`, over the same on `day`. 1 where the file
    adjusts nothing that day; above 1 where the closes before the day were scaled down (a dividend, a
    spin-off, a forward split). A LEVEL: two series on the same day, on two days. No return.

    {"piece", "the_day_before", "close_as_traded_the_day_before", "close_as_traded_on_the_day",
     "fully_adjusted_step", "split_adjusted_step"}, or None where `day` is not one of the name's own traded
    days or has no own bar before it. A missing adjusted file is an error."""
    holder = next(((piece, raw_rows, own) for piece, raw_rows, own in _own_pieces(key, files) if day in own), None)
    if holder is None:
        return None
    piece, raw_rows, own = holder
    earlier = [d for d in own if d < day]
    if not earlier:
        return None
    before = max(earlier)
    raw = {date.fromisoformat(row[0]): float(row[1]) for row in raw_rows}
    out = {"piece": piece, "the_day_before": before, "close_as_traded_the_day_before": raw[before], "close_as_traded_on_the_day": raw[day]}
    folder = {"first": files.first, "earlier": files.earlier}
    for kind, name in (("all", "fully_adjusted_step"), ("split", "split_adjusted_step")):
        got = _load(folder[piece], kind, key)
        if got is None:
            raise FileNotFoundError(f"{key}: no {ADJUSTED[kind]} file for its {piece} piece in {folder[piece]}")
        closes = {date.fromisoformat(row[0]): float(row[1]) for row in got["rows"] if row[1]}
        out[name] = (raw[before] / closes[before]) / (raw[day] / closes[day])
    return out


def own_bars(key: str, files: Files) -> list[tuple[date, float, float]]:
    """One name's OWN traded bars, [(day, close as traded, volume)] in date order: the days with a trade
    that the rulings and pieces say are this company's. For the universe table (a price level and a
    dollar volume on a day). The 30-day gap rule is about returns and is not applied: a name whose
    newest own bar is old is simply stale on the day."""
    bars = [(date.fromisoformat(row[0]), float(row[1]), float(row[2]))
            for _, rows, own in _own_pieces(key, files) for row in rows if date.fromisoformat(row[0]) in own]
    return sorted(bars)


def own_splits(key: str, files: Files) -> list[tuple[date, float]]:
    """One name's splits on its own days, [(first day on the new share basis, factor)], oldest first,
    read as Phase 0 read them (research.lab0.splits): the close as traded against the split-adjusted
    close. A piece whose split-adjusted file is missing is an error, not "no splits": a count from
    before a split would then go unscaled without anyone knowing."""
    from research.lab0 import splits

    folder = {"first": files.first, "earlier": files.earlier}
    events: list[tuple[date, float]] = []
    for piece, rows, own in _own_pieces(key, files):
        adjusted = _load(folder[piece], "split", key)
        if adjusted is None:
            raise FileNotFoundError(f"{key}: no split-adjusted file for its {piece} piece in {folder[piece]}")
        raw = pd.Series({date.fromisoformat(row[0]): float(row[1]) for row in rows if date.fromisoformat(row[0]) in own})
        split = pd.Series({date.fromisoformat(row[0]): float(row[1]) for row in adjusted["rows"]
                           if date.fromisoformat(row[0]) in own and row[1]})
        events += splits.split_events(raw, split)
    return sorted(events)
