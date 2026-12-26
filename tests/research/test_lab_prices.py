"""
From a name's saved price files to the stretches the returns door takes (plan
task 2.13).

The files are as the pulls wrote them. In <pull>/raw/<name>.json: {"rows":
[[day, close, volume], ...]}, and for a name whose two as-of answers were not
one series, the second answer under "other_rows". In <pull>/all/<name>.json:
{"rows": [[day, fully adjusted close], ...]}. The two files of a name hold the
same days (measured on all 1,201 files, 4 Dec 2026).

A stretch carries the name's OWN traded days only, its fully adjusted closes on
those days, how it ends, and, where it joins the next stretch, the factor that
carries a return across the join.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest

from research.lab import prices

RULINGS_HEAD = "key,ruling,not_before,not_after,reason,evidence\n"
PIECES_HEAD = "key,piece,not_before,not_after,bars_are,meets_next,link,evidence\n"


def _save(folder: Path, kind: str, key: str, rows, other=None) -> None:
    path = folder / kind / f"{key}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"key": key, "rows": rows}
    if other is not None:
        payload["other_rows"] = other
    path.write_text(json.dumps(payload), encoding="utf-8")


def _name(folder: Path, key: str, bars, *, other=None) -> None:
    """bars: [(day, raw close, volume, adjusted close)]. Writes the raw and the adjusted file."""
    _save(folder, "raw", key, [[d, raw, volume] for d, raw, volume, _ in bars],
          other=[[d, raw, volume] for d, raw, volume, _ in other] if other else None)
    _save(folder, "all", key, [[d, adjusted] for d, _, _, adjusted in bars])


FIXES_HEAD = "key,day,list_factor,count_scaling,price_series,why\n"


def _files(tmp_path: Path, *, rulings: str = "", pieces: str = "", fixes: str = "", factors: list | None = None) -> prices.Files:
    """factors: [(key, day, the engine's spin-off factor or None)], written as the pull's result file is."""
    (tmp_path / "series_rulings.csv").write_text(RULINGS_HEAD + rulings, encoding="utf-8")
    (tmp_path / "price_pieces.csv").write_text(PIECES_HEAD + pieces, encoding="utf-8")
    (tmp_path / "split_list_fixes.csv").write_text(FIXES_HEAD + fixes, encoding="utf-8")
    (tmp_path / "spin_off_first_closes.json").write_text(json.dumps({"each": [
        {"key": key, "day": day, "the_engines_spin_off_factor": factor} for key, day, factor in factors or []]}), encoding="utf-8")
    return prices.Files(first=tmp_path / "first", earlier=tmp_path / "earlier",
                        rulings=tmp_path / "series_rulings.csv", pieces=tmp_path / "price_pieces.csv",
                        fixes=tmp_path / "split_list_fixes.csv", spin_off_factors=tmp_path / "spin_off_first_closes.json")


def _day(text: str) -> date:
    return date.fromisoformat(text)


def test_a_plain_name_is_one_stretch_of_its_traded_days_with_adjusted_closes(tmp_path):
    _name(tmp_path / "first", "AAPL", [("2023-01-03", 100.0, 5.0, 50.0), ("2023-01-04", 101.0, 0.0, 50.5),
                                       ("2023-01-05", 102.0, 7.0, 51.0)])

    got = prices.stretches_for("AAPL", _files(tmp_path))

    assert len(got) == 1
    assert list(got[0]["closes"].index) == [_day("2023-01-03"), _day("2023-01-05")]      # no volume: not a traded day
    assert list(got[0]["closes"]) == [50.0, 51.0]                                        # adjusted, not raw
    assert (got[0]["ends"], got[0]["link"]) == ("end of the bars", None)


def test_a_ruling_cuts_the_bars_that_are_another_companys(tmp_path):
    _name(tmp_path / "first", "PAY", [("2018-08-16", 20.0, 5.0, 20.0), ("2018-08-17", 21.0, 5.0, 21.0),
                                      ("2021-05-26", 30.0, 5.0, 30.0)])
    files = _files(tmp_path, rulings='PAY,end,,2018-08-17,"the ticker passed on","evidence"\n')

    got = prices.stretches_for("PAY", files)

    assert [list(s["closes"].index) for s in got] == [[_day("2018-08-16"), _day("2018-08-17")]]


def test_a_gap_of_more_than_30_days_makes_two_stretches_and_the_first_is_gone(tmp_path):
    _name(tmp_path / "first", "CHK", [("2020-06-25", 10.0, 5.0, 10.0), ("2020-06-26", 11.0, 5.0, 11.0),
                                      ("2021-02-10", 44.0, 5.0, 44.0)])

    got = prices.stretches_for("CHK", _files(tmp_path))

    assert [(s["closes"].index[-1], s["ends"]) for s in got] == [(_day("2020-06-26"), "gone"),
                                                                (_day("2021-02-10"), "end of the bars")]


def test_two_files_with_the_same_bars_are_joined_with_the_move_read_inside_the_earlier_file(tmp_path):
    # The earlier file runs on past its own last day (16 Nov) and holds 17 Nov too, as the later file does.
    _name(tmp_path / "earlier", "APTV", [("2017-11-15", 90.0, 5.0, 30.0), ("2017-11-16", 93.0, 5.0, 31.0),
                                         ("2017-11-17", 96.0, 5.0, 32.0), ("2017-12-05", 40.0, 5.0, 13.0)])
    _name(tmp_path / "first", "APTV", [("2017-11-17", 96.0, 5.0, 80.0), ("2017-11-20", 97.0, 5.0, 81.0)])
    files = _files(tmp_path, pieces='APTV,earlier,,2017-11-16,x,same bars on shared days,exact,"e"\n'
                                    'APTV,first,2017-11-17,,x,,,"e"\n')

    got = prices.stretches_for("APTV", files)

    assert [(list(s["closes"]), s["ends"]) for s in got] == [([30.0, 31.0], "joins the next"),
                                                            ([80.0, 81.0], "end of the bars")]
    assert got[0]["link"] == pytest.approx(32.0 / 31.0)          # 16 to 17 November, inside the earlier file
    assert got[1]["link"] is None


def test_a_join_checked_on_price_is_linked_by_the_raw_closes_and_finds_the_second_answer(tmp_path):
    # Bemis: the first pull's raw file holds the later answer as "rows" and the earlier one as "other_rows";
    # the earlier piece's adjusted closes are in the earlier pull's folder.
    later = [("2019-05-15", 57.89, 5.0, 57.0)]
    earlier = [("2019-05-13", 58.0, 5.0, 55.0), ("2019-05-14", 58.14, 5.0, 55.2)]
    _name(tmp_path / "first", "BMS", later, other=earlier)
    _save(tmp_path / "earlier", "all", "BMS", [[d, adjusted] for d, _, _, adjusted in earlier])
    files = _files(tmp_path, pieces='BMS,earlier,,2019-05-14,Bemis,two answers,checked on price,"e"\n'
                                    'BMS,first,2019-05-15,,Bemis,,,"e"\n')

    got = prices.stretches_for("BMS", files)

    assert [list(s["closes"]) for s in got] == [[55.0, 55.2], [57.0]]
    assert got[0]["link"] == pytest.approx(57.89 / 58.14)


def test_a_join_nobody_has_ruled_on_has_no_link(tmp_path):
    _name(tmp_path / "earlier", "LIN", [("2018-10-30", 160.0, 5.0, 150.0)])
    _name(tmp_path / "first", "LIN", [("2018-10-31", 165.0, 5.0, 140.0)])
    files = _files(tmp_path, pieces='LIN,earlier,,2018-10-30,Praxair,successor company,not ruled,"e"\n'
                                    'LIN,first,2018-10-31,,Linde,,,"e"\n')

    got = prices.stretches_for("LIN", files)

    assert [(s["ends"], s["link"]) for s in got] == [("not ruled", None), ("end of the bars", None)]


def test_a_name_with_no_price_file_has_no_stretch(tmp_path):
    assert prices.stretches_for("ACE", _files(tmp_path)) == []


def test_a_traded_day_missing_from_the_adjusted_file_is_an_error_not_a_shorter_series(tmp_path):
    _save(tmp_path / "first", "raw", "X", [["2023-01-03", 10.0, 5.0], ["2023-01-04", 11.0, 5.0]])
    _save(tmp_path / "first", "all", "X", [["2023-01-03", 10.0]])

    with pytest.raises(ValueError, match="2023-01-04"):
        prices.stretches_for("X", _files(tmp_path))


def test_a_name_with_a_raw_file_and_no_adjusted_file_is_an_error(tmp_path):
    _save(tmp_path / "first", "raw", "X", [["2023-01-03", 10.0, 5.0]])

    with pytest.raises(FileNotFoundError, match="X"):
        prices.stretches_for("X", _files(tmp_path))


def test_the_last_day_the_price_files_cover_is_the_latest_bar_in_any_of_them(tmp_path):
    _name(tmp_path / "first", "GONE", [("2019-06-10", 10.0, 5.0, 10.0)])
    _name(tmp_path / "first", "LIVE", [("2026-11-27", 10.0, 5.0, 10.0), ("2026-11-30", 10.0, 5.0, 10.0)])
    _name(tmp_path / "earlier", "OLD", [("2018-10-30", 10.0, 5.0, 10.0)])

    assert prices.last_price_day(_files(tmp_path)) == _day("2026-11-30")


def test_no_price_file_at_all_is_an_error_not_an_empty_calendar(tmp_path):
    (tmp_path / "first" / "raw").mkdir(parents=True)

    with pytest.raises(FileNotFoundError, match="no price file"):
        prices.last_price_day(_files(tmp_path))


def test_name_months_ruled_to_have_no_return_are_read_as_a_set(tmp_path):
    path = tmp_path / "no_return_months.csv"
    path.write_text('key,index,month,ruled_by,reason\nAA,sp500,2016-11,"the owner, 4 Dec 2026","the member traded as ARNC"\n',
                    encoding="utf-8")

    assert prices.no_return_months(path) == {("AA", "sp500", "2016-11")}


def test_the_labs_own_list_holds_the_two_months_the_owner_ruled():
    # Both are a member's month entered on the day its ticker passed to the company it handed out:
    # Alcoa Inc. in November 2016 (ruled 4 Dec 2026) and Arconic Inc. in April 2020 (ruled 7 Dec 2026).
    assert prices.default_no_return_months() == {("AA", "sp500", "2016-11"), ("ARNC", "sp500", "2020-04")}


# --- a name's own traded bars and splits, for the universe table (task 2.12) -------------------

def test_a_names_own_bars_are_its_traded_days_with_the_close_as_traded_and_the_volume(tmp_path):
    _name(tmp_path / "first", "AAPL", [("2023-01-03", 100.0, 5.0, 50.0), ("2023-01-04", 101.0, 0.0, 50.5),
                                      ("2023-01-05", 102.0, 7.0, 51.0)])

    got = prices.own_bars("AAPL", _files(tmp_path))

    assert got == [(_day("2023-01-03"), 100.0, 5.0), (_day("2023-01-05"), 102.0, 7.0)]      # the day with no trade is out


def test_own_bars_stop_where_a_ruling_says_the_ticker_passed_on(tmp_path):
    _name(tmp_path / "first", "PAY", [("2018-08-16", 20.0, 5.0, 20.0), ("2018-08-17", 21.0, 5.0, 21.0),
                                     ("2021-05-26", 30.0, 9.0, 30.0)])
    files = _files(tmp_path, rulings='PAY,end,,2018-08-17,"the ticker passed on","evidence"\n')

    assert [bar[0] for bar in prices.own_bars("PAY", files)] == [_day("2018-08-16"), _day("2018-08-17")]


def test_own_bars_join_an_earlier_tickers_piece_to_todays_each_inside_its_own_days(tmp_path):
    _name(tmp_path / "earlier", "VTRS", [("2020-11-13", 15.0, 5.0, 15.0), ("2020-11-16", 16.0, 5.0, 16.0),
                                        ("2020-11-17", 99.0, 5.0, 99.0)])
    _name(tmp_path / "first", "VTRS", [("2020-11-16", 77.0, 5.0, 77.0), ("2020-11-17", 17.0, 6.0, 17.0)])
    files = _files(tmp_path, pieces='VTRS,earlier,,2020-11-16,Mylan,successor company,shown by a filing,"e"\n'
                                    'VTRS,first,2020-11-17,,Viatris,,,"e"\n')

    got = prices.own_bars("VTRS", files)

    assert got == [(_day("2020-11-13"), 15.0, 5.0), (_day("2020-11-16"), 16.0, 5.0), (_day("2020-11-17"), 17.0, 6.0)]


def test_a_name_with_no_price_file_has_no_bars_and_no_splits(tmp_path):
    assert prices.own_bars("ZZZZ", _files(tmp_path)) == []
    assert prices.own_splits("ZZZZ", _files(tmp_path)) == []


def test_a_names_splits_are_read_from_its_closes_as_traded_against_its_split_adjusted_closes(tmp_path):
    days = [f"2024-02-{d:02d}" for d in range(12, 24)] + [f"2024-02-{d:02d}" for d in range(26, 30)] + [
        f"2024-03-{d:02d}" for d in range(1, 9)]
    # three for one on 26 February 2024: 180 as traded before, 60 after; 60 throughout once split-adjusted
    bars = [(d, 180.0 if d < "2024-02-26" else 60.0, 5.0, 60.0) for d in days]
    _name(tmp_path / "first", "WMT", bars)
    _save(tmp_path / "first", "split", "WMT", [[d, 60.0] for d in days])

    got = prices.own_splits("WMT", _files(tmp_path))

    assert got == [(_day("2024-02-26"), pytest.approx(3.0))]


def test_a_name_whose_split_adjusted_file_is_missing_is_an_error_not_no_splits(tmp_path):
    _name(tmp_path / "first", "AAPL", [("2023-01-03", 100.0, 5.0, 50.0)])

    with pytest.raises(FileNotFoundError, match="AAPL"):
        prices.own_splits("AAPL", _files(tmp_path))


# --- the price-series door: the rulings on the split lists applied to the adjusted closes ------
#
# A listed factor f on day E means the file holds every close before E divided by f (Community Health:
# 0.25, so four times the close as traded). The owner's ruling of 7 Dec 2026 says what is done about each.

def _three_files(folder: Path, key: str, bars) -> None:
    """bars: [(day, close as traded, split-adjusted close, fully adjusted close)], every day traded."""
    _name(folder, key, [(d, raw, 5.0, full) for d, raw, _, full in bars])
    _save(folder, "split", key, [[d, split] for d, _, split, _ in bars])


BEFORE_MAY = ["2016-04-25", "2016-04-26", "2016-04-27", "2016-04-28", "2016-04-29"]
FROM_MAY = ["2016-05-02", "2016-05-03", "2016-05-04", "2016-05-05", "2016-05-06"]


def test_the_engines_factors_are_read_by_key_and_day_and_an_event_with_none_is_left_out(tmp_path):
    files = _files(tmp_path, factors=[("CYH", "2016-05-02", 0.828), ("EBS", "2016-08-01", None)])

    assert prices.spin_off_factors(files.spin_off_factors) == {"CYH": {_day("2016-05-02"): 0.828}}


# The engine's factors come from more than one pull since 8 Dec 2026 (the owner: "wherever a first close is cited and
# pulled, the engine's factor is used"): the first closes of 7 Dec, those of the spin-offs left as is, and the
# closes his two rules of 8 Dec needed.

def _result(path: Path, events: list) -> Path:
    path.write_text(json.dumps({"each": [{"key": key, "day": day, "the_engines_spin_off_factor": factor} for key, day, factor in events]}),
                    encoding="utf-8")
    return path


def test_the_engines_factors_are_read_from_every_result_file_given(tmp_path):
    first = _result(tmp_path / "a.json", [("CYH", "2016-05-02", 0.828), ("EBS", "2016-08-01", None)])
    second = _result(tmp_path / "b.json", [("DHR", "2016-07-05", 0.7679)])
    third = _result(tmp_path / "c.json", [("EBS", "2016-08-01", 0.9554), ("CUZ", "2016-10-07", 0.7443)])

    got = prices.spin_off_factors((first, second, third))

    assert got == {"CYH": {_day("2016-05-02"): 0.828}, "DHR": {_day("2016-07-05"): 0.7679},
                   "EBS": {_day("2016-08-01"): 0.9554}, "CUZ": {_day("2016-10-07"): 0.7443}}       # none in one file, a factor in another


def test_one_event_with_two_different_factors_in_two_files_is_an_error_and_the_same_factor_twice_is_not(tmp_path):
    first = _result(tmp_path / "a.json", [("DHR", "2016-07-05", 0.7679)])
    same = _result(tmp_path / "b.json", [("DHR", "2016-07-05", 0.7679)])
    other = _result(tmp_path / "c.json", [("DHR", "2016-07-05", 0.7581)])

    assert prices.spin_off_factors((first, same)) == {"DHR": {_day("2016-07-05"): 0.7679}}
    with pytest.raises(ValueError, match="DHR 2016-07-05"):
        prices.spin_off_factors((first, other))


def test_the_labs_own_factors_are_the_three_pulls_results_and_the_answers_judged_again_by_the_changed_rule():
    names = [path.name for path in prices.default_spin_off_factors()]

    # the fifth, 10 Dec 2026: the first closes of Varex and DT Midstream, two spin-offs in no list
    # the sixth, 11 Dec 2026: the first closes of the 15 spin-offs of 2021-26 that no list holds
    # the seventh and eighth, 12 Dec 2026: the first closes of 3 more new listings, and the closes on the day of 5
    # companies that already traded (Wabtec on GE's day of 2019 among them)
    assert names == ["spin_off_first_closes.json", "spin_off_as_is_first_closes.json", "spin_off_closes_by_rule.json",
                     "spin_off_closes_by_changed_rule.json", "spin_off_no_list_first_closes.json", "big_steps_first_closes.json",
                     "seven_first_closes.json", "seven_closes_on_the_day.json", "returns_cc_first_closes.json", "returns_b_first_closes.json"]
    # the last, 26 Dec 2026: part B of the returns; the one before it, 27 Dec 2026: Pfizer's, Starwood's and any other that goes in by rulings CC and GG
    assert prices.default_files().spin_off_factors == prices.default_spin_off_factors()


def test_closes_before_a_day_are_multiplied_and_those_from_it_are_not():
    import pandas as pd

    closes = pd.Series([80.0, 80.0, 15.0, 16.0], index=[_day("2016-04-28"), _day("2016-04-29"), _day("2016-05-02"), _day("2016-05-03")])
    changes = [{"day": _day("2016-05-02"), "multiplier": 0.2}, {"day": _day("2016-05-03"), "multiplier": 0.5}]

    got = prices.fixed_closes(closes, changes)

    assert list(got) == pytest.approx([8.0, 8.0, 7.5, 16.0])     # two changes after a day both reach it
    assert list(closes) == [80.0, 80.0, 15.0, 16.0]              # what is handed in is not changed
    assert list(prices.fixed_closes(closes, [])) == [80.0, 80.0, 15.0, 16.0]


def test_a_spin_off_listed_as_a_split_is_put_right_in_the_adjusted_closes(tmp_path):
    # As traded 20 then 15. Listed 0.25: the split-adjusted file holds 80 before the day. The fully
    # adjusted file is 0.95 of that throughout (a later dividend). The engine's factor is 0.8.
    _three_files(tmp_path / "first", "CYH", [(d, 20.0, 80.0, 76.0) for d in BEFORE_MAY] + [(d, 15.0, 15.0, 14.25) for d in FROM_MAY])
    files = _files(tmp_path, fixes="CYH,2016-05-02,0.25,none,spin-off factor,spin-off\n", factors=[("CYH", "2016-05-02", 0.8)])

    got = prices.stretches_for("CYH", files)

    assert len(got) == 1 and got[0]["ends"] == "end of the bars"
    assert list(got[0]["closes"]) == pytest.approx([76.0 * 0.25 * 0.8] * 5 + [14.25] * 5)
    # and after the fix the adjusted close of the day before is the close as traded x the right factor x
    # every later event (0.95): the check the owner asked for, on made-up bars
    assert got[0]["closes"][_day("2016-04-29")] == pytest.approx(20.0 * 0.8 * 0.95)


def test_the_changes_of_a_key_are_given_for_the_loader_that_reads_split_adjusted_closes(tmp_path):
    _three_files(tmp_path / "first", "CYH", [(d, 20.0, 80.0, 76.0) for d in BEFORE_MAY] + [(d, 15.0, 15.0, 14.25) for d in FROM_MAY])
    files = _files(tmp_path, fixes="CYH,2016-05-02,0.25,none,spin-off factor,spin-off\n", factors=[("CYH", "2016-05-02", 0.8)])

    got = prices.price_changes("CYH", files)

    assert [(c["day"], c["no_return_across"]) for c in got] == [(_day("2016-05-02"), False)]
    assert got[0]["multiplier"] == pytest.approx(0.2)
    assert prices.price_changes("AAPL", files) == []             # a key with no ruling: nothing, and no file is read


def test_no_return_across_cuts_the_stretch_at_the_day_and_changes_no_close(tmp_path):
    _three_files(tmp_path / "first", "IR", [(d, 30.0, 34.0, 34.0) for d in BEFORE_MAY] + [(d, 31.0, 31.0, 31.0) for d in FROM_MAY])
    files = _files(tmp_path, fixes="IR,2016-05-02,0.8824,none,no return across,a merger's exchange ratio; not one for one\n")

    got = prices.stretches_for("IR", files)

    assert [(s["closes"].index[0], s["closes"].index[-1], s["ends"]) for s in got] == [
        (_day("2016-04-25"), _day("2016-04-29"), "no return across"), (_day("2016-05-02"), _day("2016-05-06"), "end of the bars")]
    assert "a merger's exchange ratio" in got[0]["why"] and "2016-05-02" in got[0]["why"]
    assert list(got[0]["closes"]) == [34.0] * 5 and list(got[1]["closes"]) == [31.0] * 5
    assert got[0]["link"] is None


def test_gone_cuts_the_stretch_at_the_day_and_ends_it_as_the_gap_rule_does(tmp_path):
    # The owner, 8 Dec 2026 (CIVI, a reorganisation in bankruptcy): "give it the gap rule's ending ("gone")".
    # No day is without a bar, so the gap rule cannot see it: the table says where the old shares end.
    _three_files(tmp_path / "first", "CIVI", [(d, 30.0, 34.0, 34.0) for d in BEFORE_MAY] + [(d, 31.0, 31.0, 31.0) for d in FROM_MAY])
    files = _files(tmp_path, fixes="CIVI,2016-05-02,0.8824,none,gone,a reorganisation in bankruptcy\n")

    got = prices.stretches_for("CIVI", files)

    assert [(s["closes"].index[0], s["closes"].index[-1], s["ends"]) for s in got] == [
        (_day("2016-04-25"), _day("2016-04-29"), "gone"), (_day("2016-05-02"), _day("2016-05-06"), "end of the bars")]
    assert "a reorganisation in bankruptcy" in got[0]["why"] and "2016-05-02" in got[0]["why"]
    assert list(got[0]["closes"]) == [34.0] * 5 and list(got[1]["closes"]) == [31.0] * 5          # no close changes
    assert got[0]["link"] is None
    assert [s["ends"] for s in prices.stretches_for("CIVI", files, adjusted="split")] == ["gone", "end of the bars"]


def test_a_ruling_on_a_day_that_is_not_one_of_the_names_own_bars_is_an_error(tmp_path):
    days = ["2017-05-24", "2017-05-25", "2017-05-26", "2017-05-31", "2017-06-01"]          # no bar on 30 May
    _three_files(tmp_path / "first", "SLGN", [(d, 60.0, 60.0, 60.0) for d in days])
    files = _files(tmp_path, fixes="SLGN,2017-05-30,,2,split 2,missing\n")

    with pytest.raises(ValueError, match="2017-05-30"):
        prices.stretches_for("SLGN", files)


# Smurfit Westrock (SW): its file holds WestRock's bars before 8 July 2024, and the table of fixes has a
# row for WestRock's spin-off of 16 May 2016 under the key. Once a ruling says the bars before July 2024
# are not SW's own (the owner, 7 Dec 2026: "CR and SW: cut, as the rule says"), that row is about bars that
# are not the key's. It is passed over; it is not an error and it changes nothing.

def _sw(folder: Path) -> None:
    _three_files(folder, "SW", [(d, 40.0, 240.0, 230.0) for d in BEFORE_MAY] + [(d, 39.0, 39.0, 37.0) for d in FROM_MAY]
                 + [(d, 46.0, 46.0, 46.0) for d in ("2024-07-08", "2024-07-09", "2024-07-10")])


SW_RULING = "SW,cut before,2024-07-08,,the bars before are WestRock's,a filing\n"
SW_FIX = "SW,2016-05-02,0.1666,none,no return across,not settled\n"


def test_a_fix_on_a_day_a_ruling_says_is_not_the_names_own_is_passed_over_in_the_price_series(tmp_path):
    _sw(tmp_path / "first")

    got = prices.stretches_for("SW", _files(tmp_path, rulings=SW_RULING, fixes=SW_FIX))

    assert [(s["closes"].index[0], s["closes"].index[-1], s["ends"]) for s in got] == [
        (_day("2024-07-08"), _day("2024-07-10"), "end of the bars")]
    assert list(got[0]["closes"]) == [46.0] * 3
    assert prices.price_changes("SW", _files(tmp_path, rulings=SW_RULING, fixes=SW_FIX)) == []


def test_a_fix_on_a_day_a_ruling_says_is_not_the_names_own_scales_no_share_count(tmp_path):
    _sw(tmp_path / "first")

    assert prices.share_splits("SW", _files(tmp_path, rulings=SW_RULING, fixes=SW_FIX)) == []


def test_without_the_ruling_the_same_fix_still_cuts_the_series_and_takes_the_factor_out(tmp_path):
    _sw(tmp_path / "first")
    files = _files(tmp_path, fixes=SW_FIX)

    assert [s["ends"] for s in prices.stretches_for("SW", files)] == ["no return across", "gone", "end of the bars"]
    assert prices.share_splits("SW", files) == []


def test_a_split_ruled_missing_before_the_first_bar_still_scales_a_count_under_a_ruling(tmp_path):
    # Ross Stores' kind: a split of 2015, before any bar. It is on no day of the file, so it is not passed over.
    _sw(tmp_path / "first")
    fixes = SW_FIX + "SW,2015-06-11,,2,as is,a two-for-one split before the first bar\n"

    assert prices.share_splits("SW", _files(tmp_path, rulings=SW_RULING, fixes=fixes)) == [(_day("2015-06-11"), 2.0)]


# Aspen Technology (AZPN): ONE price file, and in the middle of it the old shares became cash and 0.42 of a
# new share (17 May 2022). The owner, 7 Dec 2026: "a cut, by rule A". Both sides are the key's own bars, so the
# cut is two piece rows on the one file, met by a link that is not one share for one.

AZPN_PIECES = ('AZPN,first,,2022-05-16,the old shares,successor company,not one for one,"a filing"\n'
               'AZPN,first,2022-05-17,,the new shares,,,"the same file"\n')


def test_one_file_is_cut_in_two_where_its_shares_became_cash_and_part_of_a_new_share(tmp_path):
    days = ["2022-05-12", "2022-05-13", "2022-05-16", "2022-05-17", "2022-05-18"]
    _three_files(tmp_path / "first", "AZPN", [(d, 160.0 if d < "2022-05-17" else 190.0, 160.0 if d < "2022-05-17" else 190.0, 1.0)
                                              for d in days])
    files = _files(tmp_path, pieces=AZPN_PIECES)

    got = prices.stretches_for("AZPN", files)

    assert [(s["closes"].index[0], s["closes"].index[-1], s["ends"], s["link"]) for s in got] == [
        (_day("2022-05-12"), _day("2022-05-16"), "no return across", None),
        (_day("2022-05-17"), _day("2022-05-18"), "end of the bars", None)]
    assert [s["ends"] for s in prices.stretches_for("AZPN", files, adjusted="split")] == ["no return across", "end of the bars"]
    assert [bar[0] for bar in prices.own_bars("AZPN", files)] == [_day(d) for d in days]         # every bar is still the key's own
    assert prices.own_splits("AZPN", files) == []


def test_a_change_is_made_only_in_the_file_that_holds_the_day_and_a_join_before_it_is_untouched(tmp_path):
    # Aptiv: the earlier file (asked as DLPH) is the name's own to 16 November; today's file from 17
    # November holds the day of the spin-off, 5 December, listed as a third.
    _three_files(tmp_path / "earlier", "APTV", [("2017-11-15", 88.0, 88.0, 30.0), ("2017-11-16", 89.0, 89.0, 31.0),
                                                ("2017-11-17", 90.0, 90.0, 32.0)])
    before = ["2017-11-17", "2017-11-20", "2017-11-21", "2017-12-01", "2017-12-04"]
    after = ["2017-12-05", "2017-12-06", "2017-12-07", "2017-12-08", "2017-12-11"]
    _three_files(tmp_path / "first", "APTV", [(d, 90.0, 270.0, 270.0) for d in before] + [(d, 75.0, 75.0, 75.0) for d in after])
    files = _files(tmp_path, pieces='APTV,earlier,,2017-11-16,x,same bars on shared days,exact,"e"\nAPTV,first,2017-11-17,,x,,,"e"\n',
                   fixes="APTV,2017-12-05,0.3333,none,spin-off factor,spin-off\n", factors=[("APTV", "2017-12-05", 0.8)])

    got = prices.stretches_for("APTV", files)

    assert list(got[0]["closes"]) == [30.0, 31.0] and got[0]["link"] == pytest.approx(32.0 / 31.0)
    assert list(got[1]["closes"]) == pytest.approx([270.0 / 3 * 0.8] * 5 + [75.0] * 5)


# --- the same door on the SPLIT-ADJUSTED closes, which the engine reads for momentum (task 2.14) ---

def test_the_door_puts_a_spin_off_right_in_the_split_adjusted_closes_too(tmp_path):
    # The same bars as above. The split-adjusted file holds 80 before the day, four times the close as
    # traded. After the door: the close as traded x the engine's factor, and no dividend in it.
    _three_files(tmp_path / "first", "CYH", [(d, 20.0, 80.0, 76.0) for d in BEFORE_MAY] + [(d, 15.0, 15.0, 14.25) for d in FROM_MAY])
    files = _files(tmp_path, fixes="CYH,2016-05-02,0.25,none,spin-off factor,spin-off\n", factors=[("CYH", "2016-05-02", 0.8)])

    got = prices.stretches_for("CYH", files, adjusted="split")

    assert list(got[0]["closes"]) == pytest.approx([20.0 * 0.8] * 5 + [15.0] * 5)
    assert list(prices.stretches_for("CYH", files)[0]["closes"]) == pytest.approx([76.0 * 0.25 * 0.8] * 5 + [14.25] * 5)   # the default is unchanged


def test_a_cut_falls_on_the_same_day_whichever_closes_are_read(tmp_path):
    _three_files(tmp_path / "first", "IR", [(d, 30.0, 34.0, 33.0) for d in BEFORE_MAY] + [(d, 31.0, 31.0, 30.5) for d in FROM_MAY])
    files = _files(tmp_path, fixes="IR,2016-05-02,0.8824,none,no return across,a merger's exchange ratio; not one for one\n")

    got = prices.stretches_for("IR", files, adjusted="split")

    assert [(s["closes"].index[-1], s["ends"]) for s in got] == [(_day("2016-04-29"), "no return across"),
                                                                (_day("2016-05-06"), "end of the bars")]
    assert list(got[0]["closes"]) == [34.0] * 5 and list(got[1]["closes"]) == [31.0] * 5


def test_an_exact_join_is_linked_inside_the_earlier_split_adjusted_file(tmp_path):
    _three_files(tmp_path / "earlier", "APTV", [("2017-11-15", 88.0, 44.0, 30.0), ("2017-11-16", 89.0, 44.5, 31.0),
                                                ("2017-11-17", 90.0, 45.0, 32.0)])
    _three_files(tmp_path / "first", "APTV", [("2017-11-17", 90.0, 90.0, 80.0), ("2017-11-20", 91.0, 91.0, 81.0)])
    files = _files(tmp_path, pieces='APTV,earlier,,2017-11-16,x,same bars on shared days,exact,"e"\nAPTV,first,2017-11-17,,x,,,"e"\n')

    got = prices.stretches_for("APTV", files, adjusted="split")

    assert list(got[0]["closes"]) == [44.0, 44.5] and got[0]["link"] == pytest.approx(45.0 / 44.5)
    assert list(got[1]["closes"]) == [90.0, 91.0]


def test_a_missing_split_adjusted_file_is_an_error_and_so_is_a_kind_of_close_the_door_does_not_know(tmp_path):
    _name(tmp_path / "first", "AAPL", [("2023-01-03", 100.0, 5.0, 50.0)])

    with pytest.raises(FileNotFoundError, match="split-adjusted"):
        prices.stretches_for("AAPL", _files(tmp_path), adjusted="split")
    with pytest.raises(ValueError, match="raw"):
        prices.stretches_for("AAPL", _files(tmp_path), adjusted="raw")


def test_a_key_whose_rows_are_all_left_as_they_are_is_unchanged_and_needs_no_split_adjusted_file(tmp_path):
    _name(tmp_path / "first", "DHR", [("2016-07-01", 100.0, 5.0, 70.0), ("2016-07-05", 78.0, 5.0, 72.0)])
    files = _files(tmp_path, fixes="DHR,2016-07-05,1.3191,none,as is,spin-off (Fortive)\n")

    assert prices.price_changes("DHR", files) == []
    assert list(prices.stretches_for("DHR", files)[0]["closes"]) == [70.0, 72.0]


def test_what_scales_a_share_count_is_read_from_the_same_table_of_fixes(tmp_path):
    _three_files(tmp_path / "first", "CYH", [(d, 20.0, 80.0, 76.0) for d in BEFORE_MAY] + [(d, 15.0, 15.0, 14.25) for d in FROM_MAY])
    plain = _files(tmp_path)
    assert prices.share_splits("CYH", plain) == [(_day("2016-05-02"), pytest.approx(0.25))]

    import dataclasses

    table = tmp_path / "ruled.csv"                               # another file: a table is read once and kept
    table.write_text(FIXES_HEAD + "CYH,2016-05-02,0.25,none,spin-off factor,spin-off\n", encoding="utf-8")
    assert prices.share_splits("CYH", dataclasses.replace(plain, fixes=table)) == []


# --- a dividend Alpaca's list holds twice (the owner, 8 Dec 2026, that night) ---------------------------------------
#
# --- the step a file carries on a day (a level: two series on the same day, on two days) -------------------

def test_the_step_each_file_carries_on_a_day_is_measured_against_the_closes_as_traded(tmp_path):
    # Varian's kind (30 January 2017): as traded 100 then 88. The split-adjusted file carries no factor. The
    # fully adjusted file holds the closes before the day divided by 1.14, Alpaca's own adjustment, and 0.95 of
    # everything (a later dividend).
    _three_files(tmp_path / "first", "VAR", [(d, 100.0, 100.0, 100.0 / 1.14 * 0.95) for d in BEFORE_MAY]
                 + [(d, 88.0, 88.0, 88.0 * 0.95) for d in FROM_MAY])

    got = prices.series_step("VAR", _day("2016-05-02"), _files(tmp_path))

    assert got["piece"] == "first" and got["the_day_before"] == _day("2016-04-29")
    assert (got["close_as_traded_the_day_before"], got["close_as_traded_on_the_day"]) == (100.0, 88.0)
    assert got["fully_adjusted_step"] == pytest.approx(1.14) and got["split_adjusted_step"] == pytest.approx(1.0)


def test_a_day_that_is_not_the_names_own_or_has_no_own_bar_before_it_has_no_step(tmp_path):
    _three_files(tmp_path / "first", "VAR", [(d, 100.0, 100.0, 100.0) for d in BEFORE_MAY])
    files = _files(tmp_path)

    assert prices.series_step("VAR", _day("2016-04-26"), files)["fully_adjusted_step"] == pytest.approx(1.0)
    assert prices.series_step("VAR", _day("2016-05-02"), files) is None        # no bar that day
    assert prices.series_step("VAR", _day("2016-04-25"), files) is None        # its first bar: no day before
    assert prices.series_step("AAPL", _day("2016-04-26"), files) is None       # no price file


# --- a spin-off that is in NO list: the split-adjusted file carries no factor, the fully adjusted file Alpaca's own ---
#
# The owner, 10 Dec 2026, of Varex and DT Midstream: "the engine's factor goes into both series, and the step in
# Alpaca's own adjusted series is taken out."

NO_LIST_HEAD = "key,day,new_symbol,price_series,the_series_step,why\n"


def _no_list(tmp_path: Path, rows: str, **more) -> prices.Files:
    import dataclasses

    table = tmp_path / "spin_offs_in_no_list.csv"
    table.write_text(NO_LIST_HEAD + rows, encoding="utf-8")
    return dataclasses.replace(_files(tmp_path, **more), no_list=table)


def _varians_kind(folder: Path, key: str = "VAR") -> None:
    """As traded 100, then 88 on the day a company worth 12 a share is handed out. The split-adjusted file carries
    no factor. The fully adjusted file holds the closes before the day divided by 1.14 (Alpaca's own adjustment)
    and 0.95 of everything (a later dividend)."""
    _three_files(folder, key, [(d, 100.0, 100.0, 100.0 / 1.14 * 0.95) for d in BEFORE_MAY] + [(d, 88.0, 88.0, 88.0 * 0.95) for d in FROM_MAY])


def test_a_spin_off_in_no_list_takes_the_engines_factor_in_both_series(tmp_path):
    _varians_kind(tmp_path / "first")
    files = _no_list(tmp_path, "VAR,2016-05-02,VREX,spin-off factor,1.14,spin-off (Varex)\n", factors=[("VAR", "2016-05-02", 0.88)])

    split = prices.stretches_for("VAR", files, adjusted="split")
    full = prices.stretches_for("VAR", files)

    assert list(split[0]["closes"]) == pytest.approx([100.0 * 0.88] * 5 + [88.0] * 5)                 # the engine's factor in: no fall on the day
    assert list(full[0]["closes"]) == pytest.approx([100.0 * 0.88 * 0.95] * 5 + [88.0 * 0.95] * 5)    # Alpaca's own step out, the engine's in
    assert prices.no_list_changes("VAR", files, adjusted="split") == [
        {"day": _day("2016-05-02"), "multiplier": pytest.approx(0.88), "kind": "spin-off factor, in no list", "why": "spin-off (Varex)"}]
    assert prices.no_list_changes("VAR", files, adjusted="all")[0]["multiplier"] == pytest.approx(0.88 * 1.14)
    assert prices.no_list_changes("AAPL", files, adjusted="all") == []
    assert prices.share_splits("VAR", files) == [] and prices.own_splits("VAR", files) == []         # no share count is scaled by it


def test_a_no_list_row_left_as_is_changes_nothing_and_neither_does_having_no_table(tmp_path):
    _varians_kind(tmp_path / "first", "FTI")
    as_is = _no_list(tmp_path, "FTI,2016-05-02,,as is,1.14,a known limit\n")

    assert prices.no_list_changes("FTI", as_is, adjusted="split") == [] and prices.no_list_changes("FTI", as_is, adjusted="all") == []
    assert list(prices.stretches_for("FTI", as_is, adjusted="split")[0]["closes"]) == [100.0] * 5 + [88.0] * 5
    assert _files(tmp_path).no_list is None
    assert list(prices.stretches_for("FTI", _files(tmp_path), adjusted="split")[0]["closes"]) == [100.0] * 5 + [88.0] * 5


def test_a_no_list_ruling_made_on_another_step_than_the_fully_adjusted_file_holds_is_an_error(tmp_path):
    _varians_kind(tmp_path / "first")
    files = _no_list(tmp_path, "VAR,2016-05-02,VREX,spin-off factor,1.20,x\n", factors=[("VAR", "2016-05-02", 0.88)])

    with pytest.raises(ValueError, match="VAR 2016-05-02"):
        prices.stretches_for("VAR", files)
    with pytest.raises(ValueError, match="VAR 2016-05-02"):
        prices.stretches_for("VAR", files, adjusted="split")       # the same ruling, whichever closes are read


def test_a_no_list_ruling_on_a_day_the_split_adjusted_file_carries_a_factor_is_an_error(tmp_path):
    # Community Health's kind: the split-adjusted file DOES carry a factor on the day, so the day belongs in the
    # table of fixes, not here
    _three_files(tmp_path / "first", "CYH", [(d, 20.0, 80.0, 80.0) for d in BEFORE_MAY] + [(d, 15.0, 15.0, 15.0) for d in FROM_MAY])
    files = _no_list(tmp_path, "CYH,2016-05-02,QHC,spin-off factor,0.1875,x\n", factors=[("CYH", "2016-05-02", 0.8)])

    with pytest.raises(ValueError, match="split-adjusted"):
        prices.stretches_for("CYH", files)


def test_a_no_list_spin_off_with_no_engines_factor_is_an_error(tmp_path):
    _varians_kind(tmp_path / "first")
    files = _no_list(tmp_path, "VAR,2016-05-02,VREX,spin-off factor,1.14,x\n")

    with pytest.raises(ValueError, match="engine's spin-off factor"):
        prices.stretches_for("VAR", files)


def test_a_no_list_ruling_on_a_day_that_is_not_one_of_the_names_own_traded_days_is_an_error(tmp_path):
    _varians_kind(tmp_path / "first")
    files = _no_list(tmp_path, "VAR,2016-05-07,VREX,spin-off factor,1.14,x\n", factors=[("VAR", "2016-05-07", 0.88)])

    with pytest.raises(ValueError, match="VAR 2016-05-07"):
        prices.stretches_for("VAR", files)


def test_a_no_list_fix_the_reader_does_not_know_is_an_error(tmp_path):
    _varians_kind(tmp_path / "first")

    with pytest.raises(ValueError, match="remove"):
        prices.stretches_for("VAR", _no_list(tmp_path, "VAR,2016-05-02,VREX,remove,1.14,x\n"))


def test_a_day_that_the_table_of_fixes_also_rules_is_an_error(tmp_path):
    # (a test of its own: the door remembers a table by its path, so one test writes each table once)
    _varians_kind(tmp_path / "first")
    both = _no_list(tmp_path, "VAR,2016-05-02,VREX,spin-off factor,1.14,x\n", fixes="VAR,2016-05-02,,2,split 2,x\n", factors=[("VAR", "2016-05-02", 0.88)])

    with pytest.raises(ValueError, match="both"):
        prices.stretches_for("VAR", both)


def test_the_labs_own_files_name_the_table_of_spin_offs_in_no_list():
    """Switched on on 10 Dec 2026, after the fix was recorded under WS00-H2016 with what it touches (commit d51c921)."""
    files = prices.default_files()

    assert files.no_list.name == "spin_offs_in_no_list.csv"
    rows = {(key, row["day"].isoformat()): row for key, found in prices.read_no_list(files.no_list).items() for row in found}
    # The 15 spin-offs of 2021-26 whose terms and first close are cited and pulled were added on the night of 11 Dec 2026
    # (the owner: "(b): carry on as ordered"), after the fix was recorded with what it touches (commit b0e32be).
    the_15 = [("EHC", "2022-07-01"), ("XPO", "2022-11-01"), ("GE", "2023-01-04"), ("LH", "2023-07-03"), ("BWA", "2023-07-05"),
              ("ARMK", "2023-10-02"), ("WOR", "2023-12-01"), ("MMM", "2024-04-01"), ("GE", "2024-04-02"), ("J", "2024-09-30"),
              ("WDC", "2025-02-24"), ("FTV", "2025-06-30"), ("FDX", "2026-06-01"), ("MIDD", "2026-07-07"), ("CTVA", "2026-10-01")]
    # The eight days whose closes were pulled on 12 Dec 2026 (the owner: "The nine Alpaca calls: go"): GE's day of 2019 (Wabtec)
    # and the 7 of 2021-26 read further on 11 Dec, after the fix was recorded with what it touches (commit ab8eda8).
    the_8 = [("GE", "2019-02-25"), ("BFH", "2021-11-08"), ("EXC", "2022-02-02"), ("POST", "2022-03-11"), ("T", "2022-04-11"),
             ("DHR", "2023-10-02"), ("FLEX", "2024-01-03"), ("BDX", "2026-02-10")]
    # The hand-outs of report 02d that the files miss altogether, whose terms, day and close are cited and checked (rulings Q and R, 26 Dec 2026)
    the_24 = [("YUM", "2016-11-01"), ("CTXS", "2017-02-01"), ("ASH", "2017-05-15"), ("PNR", "2018-05-01"), ("WYN", "2018-06-01"), ("TNL", "2018-06-01"), ("KAR", "2019-06-28"),
              ("SNX", "2020-12-01"), ("XPO", "2021-08-02"), ("ZD", "2021-10-08"), ("VYX", "2023-10-17"), ("JCI", "2016-10-31"), ("BIIB", "2017-02-02"), ("KLXI", "2018-09-17"),
              ("SPWR", "2020-08-27"), ("MRK", "2021-06-03"), ("IP", "2021-10-01"), ("IBM", "2021-11-04"), ("ZBH", "2022-03-01"), ("BDX", "2022-04-01"), ("FNF", "2022-12-01"),
              ("FBIN", "2022-12-15"), ("JEF", "2023-01-17"), ("LEN", "2017-11-09")]
    by_cc_and_gg = [("PFE", "2020-11-17"), ("HOT", "2016-05-13"), ("O", "2021-11-15")]             # out of part B, two for their day and one for its close; in by rulings CC and GG, 27 Dec 2026
    assert {where: row["price_series"] for where, row in rows.items()} == {
        ("VAR", "2017-01-30"): "spin-off factor", ("DTE", "2021-07-01"): "spin-off factor", ("FTI", "2021-02-16"): "as is",
        **{where: "spin-off factor" for where in the_15}, **{where: "spin-off factor" for where in the_8}, **{where: "spin-off factor" for where in the_24},
        **{where: "spin-off factor" for where in by_cc_and_gg}}
    factors = prices.spin_off_factors(files.spin_off_factors)
    assert all(_day(day) in factors[key] for key, day in by_cc_and_gg)
    assert all(_day(day) in factors[key] for key, day in the_24)
    assert factors["YUM"][_day("2016-11-01")] == pytest.approx(60.69 / (60.69 + 26.19)) and factors["WYN"] == factors["TNL"]
    assert factors["O"][_day("2021-11-15")] == pytest.approx(71.14 / (71.14 + 0.1 * 21.3))          # out by ruling R for the pull's check; in by ruling CC
    assert all(_day(day) in factors[key] for key, day in the_8)
    assert factors["GE"][_day("2019-02-25")] == pytest.approx(0.9625, abs=5e-5)                 # Wabtec, a company that already traded
    assert factors["POST"][_day("2022-03-11")] == pytest.approx(0.6821, abs=5e-5)
    assert factors["BFH"][_day("2021-11-08")] == pytest.approx(0.7925, abs=5e-5)
    assert factors["VAR"][_day("2017-01-30")] == pytest.approx(0.8767, abs=5e-5)
    assert factors["DTE"][_day("2021-07-01")] == pytest.approx(0.8419, abs=5e-5)
    assert all(_day(day) in factors[key] for key, day in the_15)
    assert factors["GE"][_day("2023-01-04")] == pytest.approx(0.7769, abs=5e-5)
    assert factors["GE"][_day("2024-04-02")] == pytest.approx(0.7959, abs=5e-5)
    assert factors["CTVA"][_day("2026-10-01")] == pytest.approx(0.1555, abs=5e-5)


# "where Alpaca's list holds one dividend twice, take it out once." The fully adjusted file takes a dividend out
# once for every row the list holds for it. The door multiplies the closes BEFORE the ex-day by one dividend's
# figure for each repeat, so that one stays in. Only the fully adjusted closes: the split-adjusted carry none.

TWICE_HEAD = "key,symbol,ex_day,rate,rows,the_series_step,reads,fix,why\n"


def _twice(tmp_path: Path, rows: str) -> prices.Files:
    import dataclasses

    table = tmp_path / "dividends_listed_twice.csv"
    table.write_text(TWICE_HEAD + rows, encoding="utf-8")
    return dataclasses.replace(_files(tmp_path), dividends_twice=table)


def _carried_twice(folder: Path, key: str = "AIV") -> None:
    """100 as traded for two days; a dividend of 2 goes ex and it trades at 98, then 99. The fully adjusted file
    took the dividend out TWICE (100 x 0.98 x 0.98 = 96.04); the split-adjusted file carries no dividend."""
    _three_files(folder, key, [("2020-10-30", 100.0, 100.0, 96.04), ("2020-11-02", 100.0, 100.0, 96.04),
                               ("2020-11-03", 98.0, 98.0, 98.0), ("2020-11-04", 99.0, 99.0, 99.0)])


def test_a_dividend_listed_twice_is_taken_out_of_the_fully_adjusted_closes_once(tmp_path):
    _carried_twice(tmp_path / "first")
    files = _twice(tmp_path, "AIV,AIV,2020-11-03,2.0,2,1.041233,every row,take out once,one dividend by its filing\n")

    got = prices.stretches_for("AIV", files)

    assert list(got[0]["closes"]) == pytest.approx([98.0, 98.0, 98.0, 99.0])       # one dividend stays in; from the day nothing changes
    assert prices.dividend_changes("AIV", files) == [{"day": _day("2020-11-03"), "multiplier": pytest.approx(100.0 / 98.0), "rows": 2,
                                                      "rate": 2.0, "why": "one dividend by its filing"}]


def test_a_dividend_listed_once_and_carried_twice_is_taken_out_once(tmp_path):
    """The owner, 11 Dec 2026: "every real dividend is taken out exactly once, whatever doubled it." The list holds
    it once (rows 1); the series took it out twice (carried 2): one repeat comes out."""
    import dataclasses

    _carried_twice(tmp_path / "first")
    table = tmp_path / "dividends_listed_twice.csv"
    table.write_text(TWICE_HEAD.rstrip("\n") + ",carried\n"
                     "AIV,AIV,2020-11-03,2.0,1,1.041233,twice,take out once,listed once and carried twice,2\n", encoding="utf-8")
    files = dataclasses.replace(_files(tmp_path), dividends_twice=table)

    assert list(prices.stretches_for("AIV", files)[0]["closes"]) == pytest.approx([98.0, 98.0, 98.0, 99.0])
    assert prices.dividend_changes("AIV", files) == [{"day": _day("2020-11-03"), "multiplier": pytest.approx(100.0 / 98.0), "rows": 1,
                                                      "rate": 2.0, "why": "listed once and carried twice"}]
    assert list(prices.stretches_for("AIV", files, adjusted="split")[0]["closes"]) == [100.0, 100.0, 98.0, 99.0]


def test_the_split_adjusted_closes_carry_no_dividend_and_are_not_touched(tmp_path):
    _carried_twice(tmp_path / "first")
    files = _twice(tmp_path, "AIV,AIV,2020-11-03,2.0,2,1.041233,every row,take out once,x\n")

    assert list(prices.stretches_for("AIV", files, adjusted="split")[0]["closes"]) == [100.0, 100.0, 98.0, 99.0]


def test_a_row_not_ruled_fixed_changes_nothing_and_neither_does_having_no_table(tmp_path):
    _carried_twice(tmp_path / "first")
    not_fixed = _twice(tmp_path, "AIV,AIV,2020-11-03,2.0,2,1.041233,cannot be settled,none,x\n")

    assert prices.dividend_changes("AIV", not_fixed) == []
    assert list(prices.stretches_for("AIV", not_fixed)[0]["closes"]) == [96.04, 96.04, 98.0, 99.0]
    assert _files(tmp_path).dividends_twice is None
    assert list(prices.stretches_for("AIV", _files(tmp_path))[0]["closes"]) == [96.04, 96.04, 98.0, 99.0]


def test_a_ruling_made_on_another_step_than_the_series_holds_is_an_error_not_a_silence(tmp_path):
    _carried_twice(tmp_path / "first")
    files = _twice(tmp_path, "AIV,AIV,2020-11-03,2.0,2,1.020408,every row,take out once,x\n")     # one dividend's step, not what the file holds

    with pytest.raises(ValueError, match="AIV 2020-11-03"):
        prices.stretches_for("AIV", files)


def test_a_ruled_ex_day_that_is_not_one_of_the_names_own_traded_days_is_an_error(tmp_path):
    _carried_twice(tmp_path / "first")
    files = _twice(tmp_path, "AIV,AIV,2020-11-06,2.0,2,1.041233,every row,take out once,x\n")

    with pytest.raises(ValueError, match="AIV 2020-11-06"):
        prices.stretches_for("AIV", files)


def test_the_labs_own_files_name_the_table_of_dividends_listed_twice():
    """Switched on at 9:10pm on 8 Dec 2026, after the fix was recorded under WS00-H2016 with what it touches
    (commit 4f06a00). The owner: "Record the fix under WS00-H2016 with what it touches before any series changes"."""
    from research.lab import double_dividends

    table = prices.default_files().dividends_twice

    assert table.name == "dividends_listed_twice.csv"
    rows = [row for found in double_dividends.read_table(table).values() for row in found]
    # 45 rows and 43 fixes on 8 Dec 2026. 47 and 45 from 11 Dec 2026: DHC's two dividends of 2019, each in the list once
    # and in the series twice (the owner: "every real dividend is taken out exactly once, whatever doubled it").
    # 48 and 46 from the night of 11 Dec 2026: SVC's dividend of 26 July 2019, fixed BY THE OWNER'S RULING and not by the rule
    # of 11 Dec, which reads it "not settled" ("If once fits clearly worse, fix it by my ruling (not by the rule)").
    assert len(rows) == 48 and sum(row["fix"] for row in rows) == 46
    assert sorted((row["symbol"], row["day"].isoformat()) for row in rows if not row["fix"]) == [("AAN", "2020-09-16"), ("GE", "2021-06-25")]
    assert sorted((row["symbol"], row["day"].isoformat(), row["rows"], row["carried"]) for row in rows if row["carried"] != row["rows"]) == [
        ("DHC", "2019-07-26", 1, 2), ("DHC", "2019-10-25", 1, 2), ("SVC", "2019-07-26", 1, 2)]
    svc = next(row for row in rows if row["symbol"] == "SVC")
    assert svc["reads"] == "not settled" and svc["fix"] and "the owner's ruling" in svc["why"]


# "take the other company's dividends out of the adjusted series as the doubled dividends were" (the owner, 11 Dec 2026).
# The fully adjusted file Alpaca gives for a symbol takes out the dividends recorded under that symbol, whoever paid
# them. On such a day the company whose series this is paid nothing. The door multiplies the closes BEFORE the day by
# the step the file carries on it, which puts back what was taken out. Only the fully adjusted closes.

OTHERS_HEAD = "key,symbol,ex_day,rate,the_series_step,why\n"


def _others(tmp_path: Path, rows: str) -> prices.Files:
    import dataclasses

    table = tmp_path / "dividends_of_another_company.csv"
    table.write_text(OTHERS_HEAD + rows, encoding="utf-8")
    return dataclasses.replace(_files(tmp_path), dividends_of_others=table)


def _anothers_dividends(folder: Path, key: str = "BNY") -> None:
    """The company trades at 100, 100, 101, 102, 103 and pays nothing. The fully adjusted file took out another
    company's dividend on 3 November by a step of 1.005 and another on 5 November by 1.004: the closes before the
    3rd are 100 / 1.005 / 1.004, the close of the 3rd and 4th 101 / 1.004 and 102 / 1.004."""
    _three_files(folder, key, [("2020-10-30", 100.0, 100.0, 100.0 / 1.005 / 1.004), ("2020-11-02", 100.0, 100.0, 100.0 / 1.005 / 1.004),
                               ("2020-11-03", 101.0, 101.0, 101.0 / 1.004), ("2020-11-04", 102.0, 102.0, 102.0 / 1.004),
                               ("2020-11-05", 103.0, 103.0, 103.0)])


def test_another_companys_dividend_is_put_back_into_the_fully_adjusted_closes(tmp_path):
    _anothers_dividends(tmp_path / "first")
    files = _others(tmp_path, "BNY,BNY,2020-11-03,0.069,1.005,a trust's dividend\nBNY,BNY,2020-11-05,0.069,1.004,a trust's dividend\n")

    got = prices.stretches_for("BNY", files)

    assert list(got[0]["closes"]) == pytest.approx([100.0, 100.0, 101.0, 102.0, 103.0])     # the series the company's own closes say
    assert prices.others_dividend_changes("BNY", files) == [
        {"day": _day("2020-11-03"), "multiplier": pytest.approx(1.005), "rate": 0.069, "why": "a trust's dividend"},
        {"day": _day("2020-11-05"), "multiplier": pytest.approx(1.004), "rate": 0.069, "why": "a trust's dividend"}]


def test_another_companys_dividend_leaves_the_split_adjusted_closes_alone(tmp_path):
    _anothers_dividends(tmp_path / "first")
    files = _others(tmp_path, "BNY,BNY,2020-11-03,0.069,1.005,x\n")

    assert list(prices.stretches_for("BNY", files, adjusted="split")[0]["closes"]) == [100.0, 100.0, 101.0, 102.0, 103.0]


def test_a_name_with_no_row_and_a_run_with_no_table_change_nothing(tmp_path):
    _anothers_dividends(tmp_path / "first")
    as_filed = pytest.approx([100.0 / 1.005 / 1.004, 100.0 / 1.005 / 1.004, 101.0 / 1.004, 102.0 / 1.004, 103.0])

    assert prices.others_dividend_changes("BNY", _others(tmp_path, "COR,COR,2020-11-03,0.5,1.005,x\n")) == []
    assert list(prices.stretches_for("BNY", _others(tmp_path, "COR,COR,2020-11-03,0.5,1.005,x\n"))[0]["closes"]) == as_filed
    assert _files(tmp_path).dividends_of_others is None
    assert list(prices.stretches_for("BNY", _files(tmp_path))[0]["closes"]) == as_filed


def test_a_table_row_made_on_another_step_than_the_file_holds_is_an_error_not_a_silence(tmp_path):
    _anothers_dividends(tmp_path / "first")
    files = _others(tmp_path, "BNY,BNY,2020-11-03,0.069,1.009,x\n")

    with pytest.raises(ValueError, match="BNY 2020-11-03"):
        prices.stretches_for("BNY", files)


def test_a_table_day_that_is_not_one_of_the_names_own_traded_days_is_an_error(tmp_path):
    _anothers_dividends(tmp_path / "first")
    files = _others(tmp_path, "BNY,BNY,2020-11-07,0.069,1.005,x\n")

    with pytest.raises(ValueError, match="BNY 2020-11-07"):
        prices.stretches_for("BNY", files)


def test_the_labs_own_files_name_the_table_of_another_companys_dividends():
    """Switched on 11 Dec 2026, after the fix of BNY's 122 days was recorded with what it touches (commit d3ce1c4).
    COR was stopped by the order rule then, and DOC and CADE read "between".

    12 Dec 2026, on the owner's rulings ("COR: yes, hold the step to CoreSite's own close"; "DOC: confirmed; fix it"),
    after the fix was recorded with what it touches (commit 223639a): COR's 24 days and DOC's 33. CADE was stopped
    by the order rule that morning.

    Later on 12 Dec, on his ruling ("CADE: rule all 17 days the other company's, by SEC's dated lists"), after the
    fix was recorded with what it touches (commit 29d9be6): CADE's 17 days."""
    from research.lab import whose_dividends

    table = prices.default_files().dividends_of_others

    assert table.name == "dividends_of_another_company.csv"
    rows = whose_dividends.read_table(table)
    assert {key: len(found) for key, found in rows.items()} == {"BNY": 122, "COR": 24, "DOC": 33, "CADE": 17}
    assert rows["CADE"][0]["day"].isoformat() == "2018-02-28" and rows["CADE"][-1]["day"].isoformat() == "2021-10-22"
    assert rows["BNY"][0]["day"].isoformat() == "2016-01-13" and rows["BNY"][-1]["day"].isoformat() == "2026-02-06"
    assert rows["COR"][0]["day"].isoformat() == "2016-03-29" and rows["COR"][-1]["day"].isoformat() == "2021-12-01"
    assert rows["DOC"][0]["day"].isoformat() == "2016-01-13" and rows["DOC"][-1]["day"].isoformat() == "2024-01-02"


# --- a dividend listed at an amount different from the filing (the owner, 12 Dec 2026) -----------------------------
# "where Alpaca lists a dividend at an amount different from the filing, and the filing is cited, the filed amount
# is used." The door multiplies the fully adjusted closes BEFORE the ex-day by the step the file carries on the day
# over ONE dividend of the filed amount at the name's own close the day before: what Alpaca took out is put back and
# one dividend of the filed amount is taken out. Only the fully adjusted closes.

FILED_HEAD = "key,symbol,ex_day,listed_rate,filed_rate,the_series_step,accession,says,why\n"
FILED_ROW = "MAC,MAC,2020-11-03,5.0,2.0,1.052632,0000912242-20-000007,a dividend of $ 2.00 per share,the filed amount\n"


def _filed(tmp_path: Path, rows: str, **more) -> prices.Files:
    import dataclasses

    table = tmp_path / "dividends_at_the_filed_amount.csv"
    table.write_text(FILED_HEAD + rows, encoding="utf-8")
    return dataclasses.replace(_files(tmp_path), dividends_filed=table, **more)


def _listed_too_high(folder: Path, key: str = "MAC") -> None:
    """100 as traded for two days; a dividend goes ex and it trades at 98, then 99. The filing says 2 a share. The
    list held 5, and the fully adjusted file took 5 out: the closes before the day are 95."""
    _three_files(folder, key, [("2020-10-30", 100.0, 100.0, 95.0), ("2020-11-02", 100.0, 100.0, 95.0),
                               ("2020-11-03", 98.0, 98.0, 98.0), ("2020-11-04", 99.0, 99.0, 99.0)])


def test_a_dividend_listed_at_another_amount_takes_the_filed_amount_in_the_fully_adjusted_closes(tmp_path):
    _listed_too_high(tmp_path / "first")
    files = _filed(tmp_path, FILED_ROW)

    got = prices.stretches_for("MAC", files)

    assert list(got[0]["closes"]) == pytest.approx([98.0, 98.0, 98.0, 99.0])       # one dividend of 2 is out; from the day nothing changes
    assert prices.filed_amount_changes("MAC", files) == [
        {"day": _day("2020-11-03"), "multiplier": pytest.approx(98.0 / 95.0), "listed_rate": 5.0, "filed_rate": 2.0, "why": "the filed amount"}]


def test_the_filed_amount_leaves_the_split_adjusted_closes_alone(tmp_path):
    _listed_too_high(tmp_path / "first")

    assert list(prices.stretches_for("MAC", _filed(tmp_path, FILED_ROW), adjusted="split")[0]["closes"]) == [100.0, 100.0, 98.0, 99.0]


def test_a_name_with_no_filed_row_and_a_run_with_no_such_table_change_nothing(tmp_path):
    _listed_too_high(tmp_path / "first")
    other = FILED_ROW.replace("MAC,MAC", "F,F")

    assert prices.filed_amount_changes("MAC", _filed(tmp_path, other)) == []
    assert list(prices.stretches_for("MAC", _filed(tmp_path, other))[0]["closes"]) == [95.0, 95.0, 98.0, 99.0]
    assert _files(tmp_path).dividends_filed is None
    assert prices.filed_amount_changes("MAC", _files(tmp_path)) == []
    assert list(prices.stretches_for("MAC", _files(tmp_path))[0]["closes"]) == [95.0, 95.0, 98.0, 99.0]


def test_a_filed_row_made_on_another_step_than_the_file_holds_is_an_error_not_a_silence(tmp_path):
    _listed_too_high(tmp_path / "first")
    files = _filed(tmp_path, FILED_ROW.replace("1.052632", "1.09"))

    with pytest.raises(ValueError, match="MAC 2020-11-03"):
        prices.stretches_for("MAC", files)


def test_a_filed_row_on_a_day_that_is_not_one_of_the_names_own_traded_days_is_an_error(tmp_path):
    _listed_too_high(tmp_path / "first")
    files = _filed(tmp_path, FILED_ROW.replace("2020-11-03", "2020-11-07"))

    with pytest.raises(ValueError, match="MAC 2020-11-07"):
        prices.stretches_for("MAC", files)


def test_a_day_in_the_filed_table_and_in_another_dividend_table_is_an_error(tmp_path):
    """One day, one ruling: a day cannot be both a dividend listed twice (or another company's) and a dividend that
    takes its filed amount."""
    _listed_too_high(tmp_path / "first")
    twice = tmp_path / "dividends_listed_twice.csv"
    twice.write_text(TWICE_HEAD + "MAC,MAC,2020-11-03,2.5,2,1.052632,every row,take out once,x\n", encoding="utf-8")
    others = tmp_path / "dividends_of_another_company.csv"
    others.write_text(OTHERS_HEAD + "MAC,MAC,2020-11-03,5.0,1.052632,x\n", encoding="utf-8")

    with pytest.raises(ValueError, match="MAC 2020-11-03"):
        prices.stretches_for("MAC", _filed(tmp_path, FILED_ROW, dividends_twice=twice))
    with pytest.raises(ValueError, match="MAC 2020-11-03"):
        prices.stretches_for("MAC", _filed(tmp_path, FILED_ROW, dividends_of_others=others))


def test_the_labs_own_files_name_the_table_of_dividends_at_the_filed_amount():
    """Switched on 12 Dec 2026, after the fix of MAC's day was recorded with what it touches (commit 3670ae2)."""
    from research.lab import filed_dividends

    table = prices.default_files().dividends_filed

    assert table.name == "dividends_at_the_filed_amount.csv"
    rows = filed_dividends.read_table(table)
    assert sorted(rows) == ["MAC"] and len(rows["MAC"]) == 1
    assert (rows["MAC"][0]["day"].isoformat(), rows["MAC"][0]["listed_rate"], rows["MAC"][0]["filed_rate"]) == ("2020-04-21", 1.9, 0.5)
    assert rows["MAC"][0]["accession"] == "0000912242-20-000007"
