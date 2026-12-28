"""One day of a name's fully adjusted closes as ruled on 26 Dec 2026 (rulings Q, S, U, AA and BB): research.lab.days_as_ruled and the price door that applies it."""
from __future__ import annotations

import dataclasses
import json
from datetime import date
from pathlib import Path

import pytest

from research.lab import days_as_ruled, prices

HEAD = "key,day,kind,new_shares,cash,the_series_step,ruling,rests_on,why\n"
ROW = "AA,2020-11-03,{kind},{shares},{cash},{step},U,a filing,x\n"


def _table(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "days_as_ruled.csv"
    path.write_text(HEAD + text, encoding="utf-8")
    return path


def _files(tmp_path: Path, rows: str, *, out: float, split: float = 1.0, twice: str = "", filed: str = "") -> prices.Files:
    """100 as traded for two days, then 70 and 77. The fully adjusted file divides the closes before the day by `out`, the split-adjusted file by `split`."""
    bars = [("2020-10-30", 100.0), ("2020-11-02", 100.0), ("2020-11-03", 70.0), ("2020-11-04", 77.0)]
    for kind, by in (("raw", 1.0), ("all", out), ("split", split)):
        path = tmp_path / "first" / kind / "AA.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"key": "AA", "rows": [[day, close / by if day < "2020-11-03" else close] + ([5.0] if kind == "raw" else []) for day, close in bars]}), encoding="utf-8")
    heads = {"series_rulings.csv": "key,ruling,not_before,not_after,reason,evidence\n", "price_pieces.csv": "key,piece,not_before,not_after,bars_are,meets_next,link,evidence\n",
             "split_list_fixes.csv": "key,day,list_factor,count_scaling,price_series,why\n",
             "twice.csv": "key,symbol,ex_day,rate,rows,the_series_step,reads,fix,why,carried,result_file\n" + twice,
             "filed.csv": "key,symbol,ex_day,listed_rate,filed_rate,the_series_step,accession,says,why\n" + filed}
    for name, text in heads.items():
        (tmp_path / name).write_text(text, encoding="utf-8")
    (tmp_path / "factors.json").write_text('{"each": []}', encoding="utf-8")
    return prices.Files(first=tmp_path / "first", earlier=tmp_path / "earlier", rulings=tmp_path / "series_rulings.csv", pieces=tmp_path / "price_pieces.csv", fixes=tmp_path / "split_list_fixes.csv",
                        spin_off_factors=tmp_path / "factors.json", dividends_twice=tmp_path / "twice.csv", dividends_filed=tmp_path / "filed.csv", days_ruled=_table(tmp_path, rows))


def _day(files: prices.Files, adjusted: str = "all") -> float:
    closes = prices.stretches_for("AA", files, adjusted=adjusted)[0]["closes"]
    return closes[date(2020, 11, 3)] / closes[date(2020, 11, 2)]


def test_a_large_dividend_gives_a_holders_day_and_not_the_vendors(tmp_path):
    files = _files(tmp_path, ROW.format(kind="holder", shares=1, cash=20, step=1.25), out=1.25)
    assert _day(dataclasses.replace(files, days_ruled=None)) == pytest.approx(70 / 80)           # the vendor's way: over the close less the dividend
    assert _day(files) == pytest.approx((70 + 20) / 100)
    whole = prices.stretches_for("AA", files)[0]["closes"]
    assert whole[date(2020, 11, 4)] == 77.0 and whole[date(2020, 10, 30)] == whole[date(2020, 11, 2)]
    assert _day(files, "split") == pytest.approx(0.7)                                             # a dividend is never in the split-adjusted closes


def test_new_shares_and_cash_together_whatever_the_file_carried(tmp_path):
    files = _files(tmp_path, ROW.format(kind="holder", shares="1/1.03119", cash="2.02/1.03119", step=0.969754), out=1 / 1.03119, split=1 / 1.03119)
    assert _day(files) == pytest.approx((70 + 2.02) / 1.03119 / 100, rel=1e-5)


FF = "AA,2020-11-03,0.9697,none,remove for momentum alone,x\n"


def test_shares_paid_that_a_reverse_split_cancels_show_in_no_momentum_and_no_count_and_the_returns_stay(tmp_path):
    """Ruling FF (27 Dec 2026), Aimco in February 2019: the files carry the reverse split and not the shares paid. It comes out of the split-adjusted closes and of a share count;
    the holder's day in the returns is not touched."""
    files = _files(tmp_path, ROW.format(kind="holder", shares="1/1.03119", cash="2.02/1.03119", step=0.969754), out=1 / 1.03119, split=1 / 1.03119)
    returns = _day(files)
    assert _day(files, "split") == pytest.approx(0.7 / 1.03119) and prices.share_splits("AA", files) == [(date(2020, 11, 3), pytest.approx(1 / 1.03119))]
    files.fixes.write_text(files.fixes.read_text(encoding="utf-8") + FF, encoding="utf-8")
    prices._fixes.cache_clear()
    assert _day(files, "split") == pytest.approx(0.7) and prices.share_splits("AA", files) == []
    assert _day(files) == returns
    with pytest.raises(ValueError, match="AA 2020-11-03.*days_as_ruled"):                        # with no holder's day beside it the fully adjusted closes would keep the factor in silence
        prices.stretches_for("AA", dataclasses.replace(files, days_ruled=None))


def test_a_dividend_carried_at_another_amount_is_taken_out_once_and_nothing_else(tmp_path):
    files = _files(tmp_path, ROW.format(kind="once", shares=1, cash=10, step=1.25), out=1.25)
    assert _day(files) == pytest.approx(70 / 90)


def test_the_new_ruling_takes_the_place_of_the_older_one_on_a_dividend_listed_twice(tmp_path):
    old = "AA,AA,2020-11-03,20,2,1.5625,every row,take out once,x,,\n"
    files = _files(tmp_path, ROW.format(kind="holder", shares=1, cash=20, step=1.5625), out=1.5625, twice=old)
    assert _day(dataclasses.replace(files, days_ruled=None)) == pytest.approx(70 / 80)
    assert _day(files) == pytest.approx(0.9)
    assert prices.dividend_changes("AA", files) == []


def test_a_row_must_find_the_step_it_was_made_on_and_its_day_and_no_other_dividend_ruling(tmp_path):
    files = _files(tmp_path / "1", ROW.format(kind="holder", shares=1, cash=20, step=1.30), out=1.25)
    with pytest.raises(ValueError, match="AA 2020-11-03.*step of 1.3"):
        prices.stretches_for("AA", files)
    files = _files(tmp_path / "2", ROW.format(kind="holder", shares=1, cash=20, step=1.25).replace("2020-11-03", "2020-11-07"), out=1.25)
    with pytest.raises(ValueError, match="AA 2020-11-07.*own traded days"):
        prices.stretches_for("AA", files)
    filed = "AA,AA,2020-11-03,20,10,1.25,1-1,ten,x\n"
    files = _files(tmp_path / "3", ROW.format(kind="holder", shares=1, cash=20, step=1.25), out=1.25, filed=filed)
    with pytest.raises(ValueError, match="AA 2020-11-03.*another table"):
        prices.stretches_for("AA", files)


@pytest.mark.parametrize("row, said", [(ROW.format(kind="twice", shares=1, cash=2, step=1.1), "not one this reader knows"), (ROW.format(kind="once", shares=2, cash=2, step=1.1), "cannot be right"),
                                       (ROW.format(kind="holder", shares=1, cash=-2, step=1.1), "cannot be right"), (ROW.format(kind="holder", shares=1, cash=2, step=1.1) * 2, "in the table twice"),
                                       (ROW.format(kind="holder", shares=1, cash=2, step=1.1).replace("a filing", ""), "rests on")])
def test_a_row_the_reader_cannot_take_is_an_error(tmp_path, row, said):
    with pytest.raises(ValueError, match=said):
        days_as_ruled.read_table(_table(tmp_path, row))


def test_a_name_with_no_row_and_a_run_with_no_such_table_change_nothing(tmp_path):
    files = _files(tmp_path, ROW.format(kind="holder", shares=1, cash=20, step=1.25).replace("AA,", "BB,"), out=1.25)
    assert prices.ruled_day_changes("AA", files) == [] and prices.ruled_day_changes("AA", dataclasses.replace(files, days_ruled=None)) == []


def test_the_labs_own_files_name_the_table_and_it_holds_the_seventeen_days():
    rows = days_as_ruled.read_table(prices.default_files().days_ruled)
    assert {key: [one["day"].isoformat() for one in found] for key, found in rows.items()} == {
        "CBSH": ["2020-12-01", "2021-12-01", "2022-12-01", "2023-12-01", "2024-12-03", "2025-12-02"], "WTW": ["2021-12-30"], "CHRD": ["2022-07-01"], "HR": ["2022-07-21"], "VC": ["2016-01-25"],
        "MLI": ["2017-03-10"], "DPS": ["2018-07-10"], "KDP": ["2018-07-10"], "GEN": ["2020-02-03"], "AIV": ["2019-02-21", "2020-11-03"], "BRBR": ["2022-03-11"]}
