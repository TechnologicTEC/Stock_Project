"""SPY's total-return closes (research.lab.spy; PROGRAM.md Section 6.2, item 4: the long-only top quintile "over
SPY"; the owner, 12 Dec 2026, session 3: "Total return, as for members").

Members' total returns are made from Alpaca's fully adjusted closes, checked so that every real dividend is taken
out of the series exactly once. SPY's are the same series, held to the same check before a run is handed them.
Made-up closes; nothing here reads a real price or makes a call."""
from __future__ import annotations

import hashlib
import json
from datetime import date

import pandas as pd
import pytest

from research.lab import paths, pull, spy

DAYS = list(pd.bdate_range("2016-01-04", "2016-03-31").date)
EX = DAYS[30]                                                 # one dividend of 1.00 goes ex here
RATE = 1.00


def _series(*, carried: int = 1, rate: float = RATE) -> tuple[dict, dict, dict]:
    """Three series of one made-up fund: as traded it closes at 200.00 and rises a cent a day; it has never split; its
    fully adjusted closes before the ex-day are scaled down by the dividend, `carried` times."""
    raw = {day: round(200.0 + 0.01 * i, 2) for i, day in enumerate(DAYS)}
    before = raw[DAYS[DAYS.index(EX) - 1]]
    factor = ((before - rate) / before) ** carried
    adjusted = {day: round(close * factor, 2) if day < EX else close for day, close in raw.items()}
    return raw, dict(raw), adjusted


def _listed(ex=EX, rate: float = RATE) -> list[dict]:
    return [{"symbol": "SPY", "ex_date": ex.isoformat(), "rate": rate, "process_date": "2016-04-29", "special": False}]


def _check(raw=None, split=None, adjusted=None, dividends=None, days=DAYS) -> dict:
    made = _series()
    return spy.check(raw or made[0], split or made[1], adjusted or made[2], _listed() if dividends is None else dividends, days)


# --- the check: what must hold before a run is handed SPY's closes ---------------------------------------------------

def test_a_series_with_every_day_no_split_and_its_one_dividend_taken_out_once_passes():
    got = _check()

    assert got["passes"] is True
    assert got["a_every_trading_day_has_a_bar"] == {"passes": True, "trading_days": len(DAYS), "bars": len(DAYS), "days_with_no_bar": [],
                                                    "bars_on_no_trading_day": [], "first": "2016-01-04", "last": "2016-03-31"}
    assert got["b_never_split"]["passes"] is True and got["b_never_split"]["days_that_differ"] == 0
    once = got["c_every_listed_dividend_is_taken_out_once"]
    assert once["passes"] is True and once["listed_in_the_span"] == 1 and once["read_once"] == 1 and once["not_once"] == []
    assert got["d_no_step_without_a_listed_dividend"] == {"passes": True, "steps_the_series_implies": 1, "steps_with_no_listed_dividend": []}


def test_a_trading_day_with_no_bar_fails_and_is_named():
    raw, split, adjusted = _series()
    for series in (raw, split, adjusted):
        del series[DAYS[10]]

    got = _check(raw, split, adjusted)

    assert got["passes"] is False and got["a_every_trading_day_has_a_bar"]["days_with_no_bar"] == [DAYS[10].isoformat()]


def test_a_bar_on_a_day_the_market_did_not_trade_fails():
    got = _check(days=[day for day in DAYS if day != DAYS[5]])

    assert got["passes"] is False and got["a_every_trading_day_has_a_bar"]["bars_on_no_trading_day"] == [DAYS[5].isoformat()]


def test_three_series_that_do_not_hold_the_same_days_are_an_error():
    raw, split, adjusted = _series()
    del split[DAYS[3]]

    with pytest.raises(ValueError, match="same days"):
        spy.check(raw, split, adjusted, _listed(), DAYS)


def test_a_split_adjusted_close_that_is_not_the_close_as_traded_fails():
    raw, split, adjusted = _series()
    split[DAYS[2]] = raw[DAYS[2]] / 2

    got = _check(raw, split, adjusted)

    assert got["passes"] is False and got["b_never_split"] == {"passes": False, "days_that_differ": 1, "first_day_that_differs": DAYS[2].isoformat()}


def test_a_dividend_the_series_takes_out_twice_fails_and_is_named():
    raw, split, adjusted = _series(carried=2)

    got = _check(raw, split, adjusted)

    found = got["c_every_listed_dividend_is_taken_out_once"]
    assert got["passes"] is False and found["read_once"] == 0
    assert [(row["ex_date"], row["rate"], row["reads"]) for row in found["not_once"]] == [(EX.isoformat(), RATE, "not once")]
    assert found["not_once"][0]["the_step"] == pytest.approx(found["not_once"][0]["once"] ** 2, rel=1e-3)


def test_a_listed_dividend_the_series_does_not_carry_fails():
    raw, split, _ = _series()

    got = _check(raw, split, dict(raw))

    assert got["passes"] is False and got["c_every_listed_dividend_is_taken_out_once"]["not_once"][0]["reads"] == "not once"


def test_a_step_in_the_series_with_no_listed_dividend_fails_and_is_named():
    got = _check(dividends=[])

    assert got["passes"] is False
    assert got["c_every_listed_dividend_is_taken_out_once"]["listed_in_the_span"] == 0
    assert got["d_no_step_without_a_listed_dividend"]["steps_with_no_listed_dividend"] == [EX.isoformat()]


def test_a_listed_dividend_outside_the_bars_is_counted_and_not_judged():
    """An ex-date on or before the first bar, or after the last, moves no close in the span."""
    early, late = _listed(date(2015, 12, 18))[0], _listed(date(2016, 6, 17))[0]

    got = _check(dividends=[early, *_listed(), late])

    found = got["c_every_listed_dividend_is_taken_out_once"]
    assert got["passes"] is True and found["listed"] == 3 and found["listed_in_the_span"] == 1 and found["outside_the_bars"] == 2


def test_a_dividend_listed_twice_for_one_day_fails():
    """The list holding one day twice is what doubled members' dividends: it is not passed over for SPY."""
    got = _check(dividends=[*_listed(), *_listed()])

    assert got["passes"] is False and got["c_every_listed_dividend_is_taken_out_once"]["days_listed_more_than_once"] == [EX.isoformat()]


def test_an_ex_date_that_is_not_a_trading_day_of_the_series_fails():
    got = _check(dividends=_listed(date(2016, 2, 13)))                # a Saturday

    found = got["c_every_listed_dividend_is_taken_out_once"]
    assert got["passes"] is False and found["not_once"][0]["reads"] == "no bar on its ex-date"


# --- the files, and what a run is handed ------------------------------------------------------------------------------

def _save(folder, series: str, closes: dict, volume: bool = False) -> None:
    path = folder / series / "SPY.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [[day.isoformat(), close, 1000.0] if volume else [day.isoformat(), close] for day, close in closes.items()]
    path.write_text(json.dumps({"key": "SPY", "symbol": "SPY", "columns": ["date", "close", "volume"] if volume else ["date", "close"], "rows": rows}),
                    encoding="utf-8")


def test_the_files_are_where_the_pull_saves_them(tmp_path, monkeypatch):
    monkeypatch.setenv("RESEARCH_DATA_ROOT", str(tmp_path))

    assert spy.file("all") == tmp_path / "raw" / "alpaca" / "spy" / "all" / "SPY.json"
    assert spy.dividends_file() == tmp_path / "raw" / "alpaca" / "spy" / "cash_dividends.json"
    with pytest.raises(ValueError, match="raw, split, all"):
        spy.file("adjusted")


def test_a_saved_series_is_read_as_closes_by_day(tmp_path):
    raw, _, adjusted = _series()
    _save(tmp_path, "raw", raw, volume=True)
    _save(tmp_path, "all", adjusted)

    assert spy.read(tmp_path / "raw" / "SPY.json") == raw and spy.read(tmp_path / "all" / "SPY.json") == adjusted


def test_the_closes_a_run_is_handed_are_the_fully_adjusted_series_held_to_its_hash(tmp_path):
    _, _, adjusted = _series()
    _save(tmp_path, "all", adjusted)
    path = tmp_path / "all" / "SPY.json"
    sha = hashlib.sha256(path.read_bytes()).hexdigest()

    got = spy.closes(path, sha256=sha)

    assert isinstance(got, pd.Series) and list(got.index) == DAYS and got[EX] == adjusted[EX]
    assert EX in got.index and float(got[DAYS[-1]]) / float(got[DAYS[0]]) > 1.0          # what the harness asks of it: a close on a day
    with pytest.raises(spy.NotTheSavedSeries, match="is not the file its result names"):
        spy.closes(path, sha256="0" * 64)
    with pytest.raises(paths.DataMissingError):
        spy.closes(tmp_path / "all" / "QQQ.json", sha256=sha)


def test_the_closes_are_read_from_the_file_the_pulls_result_names(tmp_path):
    _, _, adjusted = _series()
    _save(tmp_path, "all", adjusted)
    path = tmp_path / "all" / "SPY.json"
    result = tmp_path / "pull_spy.json"
    result.write_text(json.dumps({"passes": True, "files": {"all": {"file": "SPY.json", "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}}}),
                      encoding="utf-8")

    assert list(spy.from_result(path, result).index) == DAYS

    result.write_text(json.dumps({"passes": False, "files": {"all": {"file": "SPY.json", "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}}}),
                      encoding="utf-8")
    with pytest.raises(spy.NotTheSavedSeries, match="did not pass"):
        spy.from_result(path, result)


# --- the pull's count: the same function says what a dry run counts and what a run fetches ----------------------------

def test_spy_is_asked_for_as_a_name_of_todays_list_is_three_series_and_its_dividend_list():
    assert spy.JOB == {"key": "SPY", "symbol": "SPY", "asofs": [None], "kind": "known"}
    assert spy.SERIES == pull.SERIES == ("raw", "split", "all")
    assert spy.calls_to_make(saved=set()) == {"bars": 3, "dividend_list": 1, "calls": 4}
    assert spy.calls_to_make(saved={"raw", "split", "all"}) == {"bars": 0, "dividend_list": 1, "calls": 1}
    assert spy.calls_to_make(saved={"raw", "split", "all", "dividends"}) == {"bars": 0, "dividend_list": 0, "calls": 0}
    assert spy.calls_to_make(saved={"all"})["bars"] == pull.call_count([spy.JOB], already_saved={("SPY", "all")}) == 2


def test_what_is_saved_is_read_from_the_folder(tmp_path, monkeypatch):
    monkeypatch.setenv("RESEARCH_DATA_ROOT", str(tmp_path))
    assert spy.saved() == set()

    _save(tmp_path / "raw" / "alpaca" / "spy", "all", _series()[2])
    spy.dividends_file().write_text(json.dumps({"rows": []}), encoding="utf-8")

    assert spy.saved() == {"all", "dividends"}
