"""SPY's series as a run is handed it, after the owner's rulings of 12 Dec 2026, session 4 (research.lab.spy):
"take the two out by a ruled table that cites the record, as members' days are"; "20 March 2026: a known limit, named
in the result"; "The check: add that every full calendar year from 2016 to 2025 has four ex-dates, one in each of
March, June, September and December. Any new result goes in a new file: pull_spy.json is not written over."
Made-up closes and made-up amounts; nothing here reads a real price or makes a call."""
from __future__ import annotations

import hashlib
import json
from datetime import date

import pandas as pd
import pytest

from research.lab import double_dividends, spy

DAYS = list(pd.bdate_range("2016-01-04", "2016-12-30").date)
MARCH, JUNE, SEPTEMBER, DECEMBER = date(2016, 3, 18), date(2016, 6, 17), date(2016, 9, 16), date(2016, 12, 16)
RATE = 1.00
HEAD = "ex_date,amount,ruling,the_series_step,cites\n"


def _raw() -> dict:
    return {day: round(200.0 + 0.01 * i, 2) for i, day in enumerate(DAYS)}


def _adjusted(raw: dict, taken: dict) -> dict:
    """The fully adjusted closes of a series that takes these dividends out: {ex-day: the rate it takes out}."""
    out = {}
    for day, close in raw.items():
        factor = 1.0
        for ex, rate in taken.items():
            if day < ex:
                before = raw[DAYS[DAYS.index(ex) - 1]]
                factor *= (before - rate) / before
        out[day] = round(close * factor, 2)
    return out


def _listed(*exes, rate: float = RATE) -> list[dict]:
    return [{"symbol": "SPY", "ex_date": ex.isoformat(), "rate": rate} for ex in exes]


def _ruling(ex, ruling=None, *, amount: float = RATE, step=None, cites: str = "the record's row for the day") -> dict:
    return {"ex_date": ex, "amount": amount, "ruling": ruling or spy.TAKE_OUT, "the_series_step": step, "cites": cites}


def _step(raw: dict, adjusted: dict, ex) -> float:
    before = DAYS[DAYS.index(ex) - 1]
    return double_dividends.step(raw[before], adjusted[before], raw[ex], adjusted[ex])


# --- the table of rulings ---------------------------------------------------------------------------------------------

def test_the_table_of_rulings_is_read_with_the_record_each_row_cites(tmp_path):
    path = tmp_path / "rulings.csv"
    path.write_text(HEAD + '2016-03-18,1.049604,take out once,,"State Street\'s file, row for 03/18/2016"\n'
                           '2026-03-20,1.796999,known limit,1.0027699567673485,"the owner, 12 Dec 2026"\n', encoding="utf-8")

    assert spy.read_rulings(path) == [
        {"ex_date": date(2016, 3, 18), "amount": 1.049604, "ruling": spy.TAKE_OUT, "the_series_step": None,
         "cites": "State Street's file, row for 03/18/2016"},
        {"ex_date": date(2026, 3, 20), "amount": 1.796999, "ruling": spy.KNOWN_LIMIT, "the_series_step": 1.0027699567673485,
         "cites": "the owner, 12 Dec 2026"}]


@pytest.mark.parametrize("row, says", [
    ("2016-03-18,1.0,patch it,,the record\n", "not one this reader knows"),
    ("2016-03-18,1.0,take out once,,\n", "cites nothing"),
    ("2016-03-18,1.0,take out once,,the record\n2016-03-18,1.0,take out once,,the record\n", "twice"),
    ("2026-03-20,1.0,known limit,,the owner\n", "the step that was measured"),
    ("2016-03-18,1.0,take out once,1.005,the record\n", "has no step"),
    ("2016-03-18,0,take out once,,the record\n", "above zero"),
])
def test_a_ruling_the_reader_does_not_know_or_that_cites_nothing_is_an_error(tmp_path, row, says):
    path = tmp_path / "rulings.csv"
    path.write_text(HEAD + row, encoding="utf-8")

    with pytest.raises(ValueError, match=says):
        spy.read_rulings(path)


# --- taking a ruled dividend out ---------------------------------------------------------------------------------------

def test_a_ruled_dividend_is_taken_out_once_of_every_close_before_its_ex_date_and_of_no_other():
    raw = _raw()
    came = _adjusted(raw, {JUNE: RATE, SEPTEMBER: RATE, DECEMBER: RATE})          # the vendor's series: no dividend in March

    handed = spy.taken_out(raw, came, [_ruling(MARCH)])

    once = double_dividends.once(raw[DAYS[DAYS.index(MARCH) - 1]], RATE)
    assert all(handed[day] == pytest.approx(came[day] / once, rel=1e-12) for day in DAYS if day < MARCH)
    assert all(handed[day] == came[day] for day in DAYS if day >= MARCH)
    assert _step(raw, came, MARCH) == pytest.approx(1.0, abs=1e-4)                # nothing came out that day as it came
    assert _step(raw, handed, MARCH) == pytest.approx(once, rel=1e-4)             # one dividend comes out of what is handed
    assert came == _adjusted(raw, {JUNE: RATE, SEPTEMBER: RATE, DECEMBER: RATE})  # the series as it came is not changed


def test_with_nothing_to_take_out_the_series_is_handed_as_it_came():
    raw = _raw()
    came = _adjusted(raw, {MARCH: RATE, JUNE: RATE})

    assert spy.taken_out(raw, came, []) == came
    assert spy.taken_out(raw, came, [_ruling(JUNE, spy.KNOWN_LIMIT, step=1.0051)]) == came      # a known limit changes nothing


def test_taking_out_refuses_a_day_with_no_bar_the_first_bar_and_a_day_the_series_already_steps_on():
    raw = _raw()
    came = _adjusted(raw, {JUNE: RATE})

    with pytest.raises(ValueError, match="no bar"):
        spy.taken_out(raw, came, [_ruling(date(2016, 3, 19))])                    # a Saturday
    with pytest.raises(ValueError, match="no bar before"):
        spy.taken_out(raw, came, [_ruling(DAYS[0])])
    with pytest.raises(ValueError, match="already takes"):
        spy.taken_out(raw, came, [_ruling(JUNE)])                                 # never a second time


# --- four ex-dates a year ----------------------------------------------------------------------------------------------

def test_a_year_with_one_ex_date_in_each_of_march_june_september_and_december_passes():
    got = spy.four_a_year([MARCH, JUNE, SEPTEMBER, DECEMBER, date(2017, 3, 17)], years=(2016,))

    assert got == {"passes": True, "years": {"2016": {"ex_dates": ["2016-03-18", "2016-06-17", "2016-09-16", "2016-12-16"], "passes": True}},
                   "years_that_fail": []}


@pytest.mark.parametrize("days", [
    [JUNE, SEPTEMBER, DECEMBER],                                    # no dividend in March
    [MARCH, date(2016, 3, 24), SEPTEMBER, DECEMBER],                # four, two of them in March
    [MARCH, JUNE, SEPTEMBER, DECEMBER, date(2016, 12, 23)],         # five
])
def test_a_year_with_a_quarter_missing_or_doubled_fails_and_is_named(days):
    got = spy.four_a_year(days, years=(2016,))

    assert got["passes"] is False and got["years_that_fail"] == ["2016"] and got["years"]["2016"]["passes"] is False


def test_the_years_held_are_2016_to_2025_as_he_ruled():
    assert list(spy.FULL_YEARS) == list(range(2016, 2026))


# --- the check on the series as it is handed over ----------------------------------------------------------------------

def _handed(raw, came, listed, rulings):
    return spy.check_handed(raw, dict(raw), came, listed, rulings, DAYS, years=(2016,))


def test_a_dividend_neither_the_list_nor_the_series_holds_is_now_seen_and_passes_once_it_is_ruled():
    """The fault of 12 Dec 2026: the check held the series to the vendor's own list, so a dividend neither held passed it."""
    raw = _raw()
    came = _adjusted(raw, {JUNE: RATE, SEPTEMBER: RATE, DECEMBER: RATE})
    listed = _listed(JUNE, SEPTEMBER, DECEMBER)

    as_it_came = _handed(raw, came, listed, [])
    ruled = _handed(raw, came, listed, [_ruling(MARCH)])

    assert as_it_came["passes"] is False
    assert [as_it_came[part]["passes"] for part in spy.PARTS] == [True, True, True, True, False]      # only the new part sees it
    assert ruled["passes"] is True and all(ruled[part]["passes"] for part in spy.PARTS)
    assert ruled["c_every_listed_dividend_is_taken_out_once"]["listed_in_the_span"] == 4
    assert ruled["d_no_step_without_a_listed_dividend"]["steps_the_series_implies"] == 4
    assert [(row["ex_date"], row["amount"]) for row in ruled["taken_out_by_ruling"]] == [("2016-03-18", RATE)]
    assert ruled["taken_out_by_ruling"][0]["closes_before_divided_by"] == pytest.approx(double_dividends.once(raw[DAYS[DAYS.index(MARCH) - 1]], RATE))


def test_a_day_ruled_a_known_limit_is_named_in_the_result_and_held_to_what_was_measured_on_it():
    raw = _raw()
    came = _adjusted(raw, {MARCH: RATE, JUNE: 1.05, SEPTEMBER: RATE, DECEMBER: RATE})        # June: listed 1.00, the series takes out 1.05
    listed = _listed(MARCH, JUNE, SEPTEMBER, DECEMBER)
    measured = _step(raw, came, JUNE)

    not_ruled = _handed(raw, came, listed, [])
    ruled = _handed(raw, came, listed, [_ruling(JUNE, spy.KNOWN_LIMIT, step=measured, cites="the owner: a known limit")])
    another_gap = _handed(raw, came, listed, [_ruling(JUNE, spy.KNOWN_LIMIT, step=measured * 1.0002)])

    assert not_ruled["passes"] is False and [row["ex_date"] for row in not_ruled["c_every_listed_dividend_is_taken_out_once"]["not_once"]] == ["2016-06-17"]
    part = ruled["c_every_listed_dividend_is_taken_out_once"]
    assert ruled["passes"] is True and part["passes"] is True and part["not_once"] == []
    assert len(part["known_limits"]) == 1
    named = part["known_limits"][0]
    assert (named["ex_date"], named["listed"], named["ruling"]) == ("2016-06-17", RATE, "the owner: a known limit")
    assert named["the_series_takes_out"] == pytest.approx(1.05, abs=0.02) and named["gap_in_dollars"] == pytest.approx(0.05, abs=0.02)
    assert named["gap_as_a_share_of_the_price"] == pytest.approx(0.05 / 200, rel=0.5) and named["the_step"] == measured
    assert another_gap["passes"] is False                                         # the same day with another gap is not the ruled one


def test_a_day_ruled_a_known_limit_that_reads_as_once_fails_the_table_is_out_of_date():
    raw = _raw()
    came = _adjusted(raw, {MARCH: RATE, JUNE: RATE, SEPTEMBER: RATE, DECEMBER: RATE})
    got = _handed(raw, came, _listed(MARCH, JUNE, SEPTEMBER, DECEMBER), [_ruling(JUNE, spy.KNOWN_LIMIT, step=1.0052)])

    part = got["c_every_listed_dividend_is_taken_out_once"]
    assert got["passes"] is False and part["passes"] is False and part["ruled_a_known_limit_and_not_found"] == ["2016-06-17"]


# --- what a run is handed: from the new result, never from the pull's ---------------------------------------------------

def _saved(tmp_path, *, passes: bool = True):
    raw = _raw()
    came = _adjusted(raw, {JUNE: RATE, SEPTEMBER: RATE, DECEMBER: RATE})
    files = {}
    for name, closes in (("raw", raw), ("all", came)):
        path = tmp_path / "data" / name / "SPY.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"rows": [[day.isoformat(), close] for day, close in closes.items()]}), encoding="utf-8")
        files[name] = {"file": "SPY.json", "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    table = tmp_path / "phase-1" / "spy_series_rulings.csv"
    table.parent.mkdir(parents=True, exist_ok=True)
    table.write_bytes((HEAD + "2016-03-18,1.0,take out once,,the record's row\n").encode("utf-8"))      # as git holds it: plain line ends
    result = tmp_path / "phase-1" / "results" / "spy_series.json"
    result.parent.mkdir(parents=True, exist_ok=True)
    result.write_text(json.dumps({"passes": passes, "files": files, "rulings": {"table": table.name, "sha256": spy.table_hash(table)}}),
                      encoding="utf-8")
    return raw, came, tmp_path / "data" / "all" / "SPY.json", table, result


def test_a_run_is_handed_the_series_with_the_ruled_dividends_taken_out_from_the_new_result(tmp_path):
    raw, came, path, _, result = _saved(tmp_path)

    got = spy.from_result(path, result)

    assert isinstance(got, pd.Series) and list(got.index) == DAYS
    assert got.to_dict() == spy.taken_out(raw, came, [_ruling(MARCH, cites="the record's row")])
    assert got[DAYS[0]] < came[DAYS[0]] and got[DAYS[-1]] == came[DAYS[-1]]


def test_a_table_or_a_file_that_is_not_the_one_the_result_names_is_refused(tmp_path):
    _, _, path, table, result = _saved(tmp_path)
    table.write_text(HEAD + "2016-03-18,1.5,take out once,,another amount\n", encoding="utf-8")

    with pytest.raises(spy.NotTheSavedSeries, match="rulings"):
        spy.from_result(path, result)


def test_the_table_is_held_to_its_words_not_to_its_line_endings(tmp_path):
    """git on Windows checks a text file out with other line endings than it was written with. A fresh worktree's copy
    of the table is the same table: its hash is made of its lines, whatever ends them."""
    raw, came, path, table, result = _saved(tmp_path)
    as_written = table.read_bytes()
    assert b"\r\n" not in as_written
    before = spy.table_hash(table)

    table.write_bytes(as_written.replace(b"\n", b"\r\n"))                         # as a fresh checkout would hold it

    assert spy.table_hash(table) == before == hashlib.sha256(as_written).hexdigest()
    assert spy.from_result(path, result).to_dict() == spy.taken_out(raw, came, [_ruling(MARCH, cites="the record's row")])


def test_a_new_result_that_did_not_pass_hands_nothing(tmp_path):
    _, _, path, _, result = _saved(tmp_path, passes=False)

    with pytest.raises(spy.NotTheSavedSeries, match="did not pass"):
        spy.from_result(path, result)


def test_the_new_result_is_a_new_file_and_the_pulls_is_left_as_it_came():
    assert spy.RESULT.name == "pull_spy.json" and spy.SERIES_RESULT.name == "spy_series.json"
    assert spy.SERIES_RESULT.parent == spy.RESULT.parent and spy.RULINGS.name == "spy_series_rulings.csv"
    assert spy.RULINGS.parent == spy.RESULT.parent.parent
