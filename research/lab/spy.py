"""
SPY's total-return closes, for the long-only figure "over SPY" (PROGRAM.md
Section 6.2, item 4). The owner, 12 Dec 2026, session 3: "Total return, as for
members."

WHERE THEY COME FROM. Members' total returns are made from Alpaca's fully
adjusted daily closes. SPY's are the same: three series pulled as a name of
today's list is pulled (as traded with volume; split-adjusted; fully
adjusted), with Alpaca's own list of SPY's cash dividends beside them. They
are saved under raw/alpaca/spy/ by research/workstreams/phase-1/pull_spy.py.
Yahoo is never a price source: the Yahoo file of SPY the lab holds is read
for the market's trading DAYS only.

THE CHECK (`check`), on price LEVELS only, before a run is handed a close.
Every real dividend is taken out of a member's series exactly once (the owner,
11 Dec 2026); SPY's series is held to the same.
  a. every one of the market's trading days in the span has a bar, and no
     bar falls on another day;
  b. the split-adjusted close is the close as traded on every day (SPY has
     not split), to half a cent;
  c. every dividend Alpaca's list holds with an ex-date inside the bars is
     taken out of the fully adjusted series ONCE: the step the series makes
     that day is what one dividend takes out, within what cent rounding
     allows (research.lab.double_dividends). A day the list holds twice
     fails;
  d. the series makes no step that is not a listed dividend
     (research.lab.dividends.implied).

WHAT THE PULL FOUND (results/pull_spy.json, 12 Dec 2026): (a), (b) and (d)
pass; (c) does not, for one day (20 March 2026: the list holds 1.796999 a
share and the series takes out 1.8226). And, by reading and not by the check:
Alpaca's list and its series hold no dividend of SPY in March 2016 or in
June 2018. THE CHECK'S FAULT: (c) and (d) hold the series to the vendor's own
list, so a dividend neither holds passes both.

THE OWNER'S RULINGS, 12 Dec 2026, session 4.
  March 2016 and June 2018: "(ii), cite and fix. Read the fund's own record
  of its distributions ... Hold ALL of Alpaca's 41 listed dividends against
  that record ... Then take the two out by a ruled table that cites the
  record, as members' days are. This is an exception to my ruling of 4 Dec
  that no series is patched from filings. It is for SPY alone, because SPY
  is the one benchmark in every report and the bar for the bots in Phase 5,
  and the fix errs against every feature. Members stay as ruled."
  20 March 2026: "a known limit, named in the result. Its size (0.004%) is
  far below the line, including for the lockbox in Phase 3."
  The check: "add that every full calendar year from 2016 to 2025 has four
  ex-dates, one in each of March, June, September and December. Any new
  result goes in a new file: pull_spy.json is not written over."

THE TABLE OF RULINGS (research/workstreams/phase-1/spy_series_rulings.csv;
`read_rulings`): one row a day, with the amount a unit, the ruling and what
it cites. A row that cites nothing is an error.
  take out once   a distribution the fund's own record states and neither
                  Alpaca's list nor its series holds. The pulled file is not
                  changed. When the series is read (`taken_out`), every fully
                  adjusted close BEFORE the ex-date is divided by ONCE
                  (research.lab.double_dividends.once: the close as traded
                  the day before over that close less the amount): what one
                  dividend takes out, as a member's fix uses it. A day the
                  series already steps on is refused: never a second time.
  known limit     a listed dividend the series takes out at another amount,
                  ruled by the owner to stand. Nothing is changed. The row holds
                  the step that was measured; the day is named in the result
                  with its figures, and only that step is the ruled one.

THE CHECK ON THE SERIES AS IT IS HANDED OVER (`check_handed`): (a) to (d) as
above, on the series with the ruled dividends taken out and on Alpaca's list
with those dividends added; in (c) a day ruled a known limit is named and
does not fail, if its step is the one measured; and
  e. every calendar year from 2016 to 2025 has exactly four ex-dates among
     the dividends the series takes out, one in each of March, June,
     September and December (`four_a_year`). 2026 is not a full year of the
     bars. A count the vendor's list cannot fake.
Its result is a new file, results/spy_series.json, written by
research/workstreams/phase-1/spy_series_check.py.

WHAT A RUN IS HANDED (`from_result`): from that new result, only if it says
the check passed: the fully adjusted closes by day with the ruled dividends
taken out, made from the two pulled files and the table of rulings, each
held to the hash the result names. The pull's own result did not pass and
hands nothing.

Nothing here makes a call, and nothing computes a return.
"""
from __future__ import annotations

import csv
import hashlib
import json
from datetime import date
from pathlib import Path

import pandas as pd

from research.lab import dividends, double_dividends, paths, pull

SYMBOL = "SPY"
SERIES = pull.SERIES                             # raw, split, all: what a member's pull saves
JOB = {"key": SYMBOL, "symbol": SYMBOL, "asofs": [None], "kind": "known"}      # asked as a name of today's list is asked
_PHASE_1 = Path(__file__).resolve().parents[1] / "workstreams" / "phase-1"
RESULT = _PHASE_1 / "results" / "pull_spy.json"                # the pull's result, in git; it did not pass and is not written over
SERIES_RESULT = _PHASE_1 / "results" / "spy_series.json"       # the check on the series as it is handed over: a new file
RULINGS = _PHASE_1 / "spy_series_rulings.csv"                  # the table of rulings, in git
HALF_A_CENT = double_dividends.HALF_A_CENT
NOT_ONCE, NO_BAR = "not once", "no bar on its ex-date"
TAKE_OUT, KNOWN_LIMIT = "take out once", "known limit"
FULL_YEARS = range(2016, 2026)                                 # the owner: "every full calendar year from 2016 to 2025"
QUARTER_MONTHS = [3, 6, 9, 12]
PARTS = ("a_every_trading_day_has_a_bar", "b_never_split", "c_every_listed_dividend_is_taken_out_once",
         "d_no_step_without_a_listed_dividend", "e_four_ex_dates_in_every_full_year")
_SAME_STEP = 1e-9                                              # a ruled known limit is held to the step that was measured


class NotTheSavedSeries(RuntimeError):
    """The file is not the series the pull's committed result names, or that result did not pass its check."""


def file(series: str) -> Path:
    """Where one of SPY's three series is saved."""
    if series not in SERIES:
        raise ValueError(f"a series is one of {', '.join(SERIES)}, not {series!r}")
    return paths.raw("alpaca", "spy", series, f"{SYMBOL}.json")


def dividends_file() -> Path:
    """Where Alpaca's list of SPY's cash dividends is saved."""
    return paths.raw("alpaca", "spy", "cash_dividends.json")


def saved() -> set[str]:
    """Which of the four files are saved: "raw", "split", "all", "dividends"."""
    return {series for series in SERIES if file(series).is_file()} | ({"dividends"} if dividends_file().is_file() else set())


def calls_to_make(*, saved: set) -> dict:
    """The calls a pull still has to make: one for each series not saved (research.lab.pull.call_count, as for a
    member), and one for the dividend list if it is not saved (more only if the answer ran past 1,000 rows; SPY pays
    four dividends a year). The dry run prints this and the pull makes what this counts."""
    bars = pull.call_count([JOB], already_saved={(SYMBOL, series) for series in SERIES if series in saved})
    listed = 0 if "dividends" in saved else 1
    return {"bars": bars, "dividend_list": listed, "calls": bars + listed}


def read(path) -> dict:
    """{day: close} of one saved series (the pull's payload: "rows" of [day, close] or [day, close, volume])."""
    payload = json.loads(paths.must_exist(Path(path)).read_text(encoding="utf-8"))
    return {date.fromisoformat(row[0]): float(row[1]) for row in payload["rows"]}


def check(raw: dict, split: dict, adjusted: dict, listed: list[dict], trading_days: list) -> dict:
    """The four things that must hold (the module's docstring), each with what it found, and "passes".

    raw, split, adjusted   {day: close}: as traded, split-adjusted, fully adjusted
    listed                 Alpaca's rows of SPY's cash dividends: ex_date, rate
    trading_days           the market's own trading days"""
    if not (set(raw) == set(split) == set(adjusted)):
        raise ValueError("the three series do not hold the same days: they are not one pull of one fund")
    days = sorted(raw)
    first, last = days[0], days[-1]
    market = [day for day in trading_days if first <= day <= last]
    no_bar = sorted(set(market) - set(days))
    no_day = sorted(set(days) - set(market))
    a = {"passes": not no_bar and not no_day, "trading_days": len(market), "bars": len(days),
         "days_with_no_bar": [day.isoformat() for day in no_bar], "bars_on_no_trading_day": [day.isoformat() for day in no_day],
         "first": first.isoformat(), "last": last.isoformat()}

    differ = [day for day in days if abs(raw[day] - split[day]) > HALF_A_CENT]
    b = {"passes": not differ, "days_that_differ": len(differ), "first_day_that_differs": differ[0].isoformat() if differ else None}

    place = {day: i for i, day in enumerate(days)}
    inside = [row for row in listed if first < date.fromisoformat(row["ex_date"]) <= last]
    ex_days = [date.fromisoformat(row["ex_date"]) for row in inside]
    twice = sorted({day.isoformat() for day in ex_days if ex_days.count(day) > 1})
    read_once, not_once = 0, []
    for row in inside:
        ex, rate = date.fromisoformat(row["ex_date"]), float(row["rate"])
        if ex not in place:
            not_once.append({"ex_date": row["ex_date"], "rate": rate, "reads": NO_BAR})
            continue
        before = days[place[ex] - 1]
        the_step = double_dividends.step(raw[before], adjusted[before], raw[ex], adjusted[ex])
        the_once = double_dividends.once(raw[before], rate)
        allowed = double_dividends.allowed(raw[before], adjusted[before], raw[ex], adjusted[ex])
        if abs(the_step / the_once - 1.0) <= allowed:
            read_once += 1
        else:
            not_once.append({"ex_date": row["ex_date"], "rate": rate, "reads": NOT_ONCE, "the_step": the_step, "once": the_once,
                             "allowed": allowed, "close_before": raw[before]})
    c = {"passes": not not_once and not twice, "listed": len(listed), "listed_in_the_span": len(inside),
         "outside_the_bars": len(listed) - len(inside), "read_once": read_once, "not_once": not_once, "days_listed_more_than_once": twice}

    implied = dividends.implied(days, [raw[day] for day in days], [split[day] for day in days], [adjusted[day] for day in days])
    strangers = sorted(step["ex_date"].isoformat() for step in implied if step["ex_date"] not in set(ex_days))
    d = {"passes": not strangers, "steps_the_series_implies": len(implied), "steps_with_no_listed_dividend": strangers}

    return {"passes": a["passes"] and b["passes"] and c["passes"] and d["passes"], "a_every_trading_day_has_a_bar": a, "b_never_split": b,
            "c_every_listed_dividend_is_taken_out_once": c, "d_no_step_without_a_listed_dividend": d}


def file_hash(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def closes(path, *, sha256: str) -> pd.Series:
    """SPY's fully adjusted closes by day (what research.lab.harness.Config.spy_closes takes), only from the file with
    this hash. A file that is not there is an error (paths.DataMissingError), and so is any other file."""
    path = paths.must_exist(Path(path))
    found = file_hash(path)
    if found != sha256:
        raise NotTheSavedSeries(f"{path} is not the file its result names (its hash is {found[:12]}..., the result's {str(sha256)[:12]}...). "
                                "Nothing was read from it.")
    series = read(path)
    return pd.Series([series[day] for day in sorted(series)], index=sorted(series), dtype="float64")


def table_hash(path) -> str:
    """The hash a table in git is held to: of its lines, whatever ends them. git on Windows may check a text file out
    with other line endings than it was committed with, so a fresh worktree's copy of the same table has other
    bytes; its lines are the same."""
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def read_rulings(path) -> list[dict]:
    """The table of rulings, in the order written: {"ex_date", "amount", "ruling", "the_series_step", "cites"}. A
    ruling this reader does not know, a row that cites nothing, a day held twice, a known limit with no measured
    step, or a dividend to take out with one, is an error."""
    out, seen = [], set()
    with open(paths.must_exist(Path(path)), encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            ex, ruling, cites = date.fromisoformat(row["ex_date"].strip()), row["ruling"].strip(), (row.get("cites") or "").strip()
            amount, step_text = float(row["amount"]), (row.get("the_series_step") or "").strip()
            if ruling not in (TAKE_OUT, KNOWN_LIMIT):
                raise ValueError(f"{ex}: the ruling {ruling!r} is not one this reader knows ({TAKE_OUT}, {KNOWN_LIMIT})")
            if not cites:
                raise ValueError(f"{ex}: the row cites nothing; every ruling cites the record it rests on")
            if ex in seen:
                raise ValueError(f"the table holds {ex} twice")
            if amount <= 0:
                raise ValueError(f"{ex}: an amount a unit is above zero, not {amount}")
            if ruling == KNOWN_LIMIT and not step_text:
                raise ValueError(f"{ex}: a known limit holds the step that was measured on its day, and the row has none")
            if ruling == TAKE_OUT and step_text:
                raise ValueError(f"{ex}: a dividend to take out has no step in the series, and the row holds one")
            seen.add(ex)
            out.append({"ex_date": ex, "amount": amount, "ruling": ruling, "the_series_step": float(step_text) if step_text else None,
                        "cites": cites})
    return out


def taken_out(raw: dict, adjusted: dict, rulings: list[dict]) -> dict:
    """The fully adjusted closes with every dividend ruled "take out once" taken out: {day: close}. Every close before
    a ruled ex-date is divided by ONCE; closes on and after it are as they came. `adjusted` is not changed. A ruled
    day with no bar, or with no bar before it, or that the series already steps on, is an error."""
    days = sorted(raw)
    place = {day: i for i, day in enumerate(days)}
    out = dict(adjusted)
    for row in rulings:
        if row["ruling"] != TAKE_OUT:
            continue
        ex = row["ex_date"]
        if ex not in place:
            raise ValueError(f"{ex}: the series has no bar on the ruled ex-date. Nothing is taken out.")
        if place[ex] == 0:
            raise ValueError(f"{ex}: the series has no bar before the ruled ex-date. Nothing is taken out.")
        before = days[place[ex] - 1]
        the_step = double_dividends.step(raw[before], adjusted[before], raw[ex], adjusted[ex])
        if abs(the_step - 1.0) > double_dividends.allowed(raw[before], adjusted[before], raw[ex], adjusted[ex]):
            raise ValueError(f"{ex}: the series already takes something out on that day (its step is {the_step:.6f}). "
                             "A dividend is never taken out a second time.")
        once = double_dividends.once(raw[before], row["amount"])
        for day in days[:place[ex]]:
            out[day] = out[day] / once
    return out


def four_a_year(ex_days: list, *, years=FULL_YEARS) -> dict:
    """Part (e): every year of `years` has exactly four ex-dates, one in each of March, June, September and
    December."""
    found = {}
    for year in years:
        inside = sorted(day for day in ex_days if day.year == year)
        found[str(year)] = {"ex_dates": [day.isoformat() for day in inside], "passes": [day.month for day in inside] == QUARTER_MONTHS}
    fail = [year for year, entry in found.items() if not entry["passes"]]
    return {"passes": not fail, "years": found, "years_that_fail": fail}


def check_handed(raw: dict, split: dict, adjusted: dict, listed: list[dict], rulings: list[dict], trading_days: list, *,
                 years=FULL_YEARS) -> dict:
    """The check on the series as a run is handed it (the module's docstring): parts (a) to (d) on the series with the
    ruled dividends taken out and the list with them added; a day ruled a known limit named, not failed, if its step
    is the one that was measured; and part (e), four ex-dates in every full year.

    adjusted   the fully adjusted closes AS THE PULL SAVED THEM
    rulings    the table's rows (`read_rulings`)"""
    handed = taken_out(raw, adjusted, rulings)
    days = sorted(raw)
    place = {day: i for i, day in enumerate(days)}
    added = [{"ex_date": row["ex_date"].isoformat(), "rate": row["amount"]} for row in rulings if row["ruling"] == TAKE_OUT]
    out = check(raw, split, handed, list(listed) + added, trading_days)

    limits = {row["ex_date"].isoformat(): row for row in rulings if row["ruling"] == KNOWN_LIMIT}
    part = out["c_every_listed_dividend_is_taken_out_once"]
    named, left = [], []
    for row in part["not_once"]:
        ruled = limits.get(row["ex_date"])
        if (ruled and row["reads"] == NOT_ONCE and abs(row["the_step"] / ruled["the_series_step"] - 1.0) <= _SAME_STEP
                and abs(row["rate"] - ruled["amount"]) <= _SAME_STEP):
            takes_out = row["close_before"] * (1.0 - 1.0 / row["the_step"])
            named.append({"ex_date": row["ex_date"], "listed": row["rate"], "the_series_takes_out": takes_out,
                          "gap_in_dollars": takes_out - row["rate"], "gap_as_a_share_of_the_price": (takes_out - row["rate"]) / row["close_before"],
                          "the_step": row["the_step"], "once": row["once"], "allowed": row["allowed"], "close_before": row["close_before"],
                          "ruling": ruled["cites"]})
        else:
            left.append(row)
    not_found = sorted(set(limits) - {row["ex_date"] for row in named})
    part = {**part, "passes": not left and not part["days_listed_more_than_once"] and not not_found, "not_once": left,
            "known_limits": named, "ruled_a_known_limit_and_not_found": not_found, "added_by_ruling": len(added)}
    out["c_every_listed_dividend_is_taken_out_once"] = part

    first, last = days[0], days[-1]
    ex_days = sorted(date.fromisoformat(row["ex_date"]) for row in list(listed) + added if first < date.fromisoformat(row["ex_date"]) <= last)
    out["e_four_ex_dates_in_every_full_year"] = four_a_year(ex_days, years=years)
    out["taken_out_by_ruling"] = [{"ex_date": row["ex_date"].isoformat(), "amount": row["amount"],
                                   "close_before": raw[days[place[row["ex_date"]] - 1]],
                                   "closes_before_divided_by": double_dividends.once(raw[days[place[row["ex_date"]] - 1]], row["amount"]),
                                   "closes_changed": place[row["ex_date"]], "cites": row["cites"]}
                                  for row in rulings if row["ruling"] == TAKE_OUT]
    out["passes"] = all(out[name]["passes"] for name in PARTS)
    return out


def from_result(path, result, *, raw=None, rulings=None) -> pd.Series:
    """SPY's closes for a run, only if the result says the check passed.

    result   results/spy_series.json (the check on the series as it is handed over): the fully adjusted closes at
             `path` with the ruled dividends taken out. The fully adjusted file, the file as traded and the table
             of rulings are each held to the hash the result names.
             A result with no table of rulings is the pull's own shape: the closes as they came, held to its hash.
    raw      the file as traded; None: beside `path`, as the pull saves it (../raw/<the same name>)
    rulings  the table of rulings; None: the table the result names, beside the result's folder"""
    told = json.loads(paths.must_exist(Path(result)).read_text(encoding="utf-8"))
    if told.get("passes") is not True:
        raise NotTheSavedSeries(f"{Path(result).name} says SPY's series did not pass its check. No run is handed its closes.")
    came = closes(path, sha256=told["files"]["all"]["sha256"])
    if "rulings" not in told:
        return came
    raw = paths.must_exist(Path(raw) if raw is not None else Path(path).parent.parent / "raw" / Path(path).name)
    rulings = paths.must_exist(Path(rulings) if rulings is not None else Path(result).parent.parent / told["rulings"]["table"])
    for name, file, wanted, hashed in (("the file as traded", raw, told["files"]["raw"]["sha256"], file_hash),
                                       ("the table of rulings", rulings, told["rulings"]["sha256"], table_hash)):
        found = hashed(file)
        if found != wanted:
            raise NotTheSavedSeries(f"{file} is not {name} its result names (its hash is {found[:12]}..., the result's "
                                    f"{str(wanted)[:12]}...). Nothing was handed over.")
    handed = taken_out(read(raw), {day: float(close) for day, close in came.items()}, read_rulings(rulings))
    return pd.Series([handed[day] for day in sorted(handed)], index=sorted(handed), dtype="float64")
