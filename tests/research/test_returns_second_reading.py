"""THE STANDING SECOND READING (the owner, 27 Dec 2026, ruling EE): every ruled term, day and close is held to a reading made apart from the lab's own, and momentum's day
and the share count on each ruled day to what its kind of event should do. Read from the committed tables, so it runs in the hook and on GitHub."""
from __future__ import annotations

import csv
import dataclasses
import json
from datetime import date
from pathlib import Path

import pytest

from research.workstreams.phase_2 import returns_second_reading as reading

WHERE = Path(reading.__file__).resolve().parent


def _one(**more) -> dict:
    return {"form": "holder", "new_shares": 1.0, "handed": "", "rate": 0.0, "cash": 0.0, "count": 1.0, "close_before": 100.0, "close": 80.0, "handed_close": None, **more}


# --- what each kind of event should do ------------------------------------------------------------

def test_a_company_handed_out_shows_in_returns_and_momentum_and_scales_no_count():
    got = reading.by_its_kind(_one(handed="BB", rate=0.5, handed_close=30.0))
    assert got == {"returns": pytest.approx(0.95), "momentum": pytest.approx(0.95), "count": 1.0}


def test_a_reverse_split_with_a_hand_out_scales_the_count_and_the_closes():
    got = reading.by_its_kind(_one(new_shares=1 / 3, count=1 / 3, close=210.0, handed="BB", rate=1 / 3, handed_close=60.0))
    assert got == {"returns": pytest.approx(0.9), "momentum": pytest.approx(0.9), "count": pytest.approx(1 / 3)}


def test_a_stock_dividend_scales_all_three_and_its_cash_stays_out_of_momentum():
    got = reading.by_its_kind(_one(form="once", new_shares=1.05, count=1.05, cash=0.5))
    assert got == {"returns": pytest.approx(1.05 * 80 / 99.5), "momentum": pytest.approx(0.84), "count": 1.05}


def test_a_cash_dividend_is_in_the_returns_alone():
    assert reading.by_its_kind(_one(cash=20.0)) == {"returns": pytest.approx(1.0), "momentum": pytest.approx(0.8), "count": 1.0}
    assert reading.by_its_kind(_one(form="once", cash=20.0))["returns"] == pytest.approx(1.0)


# --- the lab's own tables, held to the second reading ----------------------------------------------

def test_every_ruled_term_day_and_close_and_what_each_does_is_the_second_readings():
    where, other = reading.places(), reading.second()
    with open(where.ruled, encoding="utf-8", newline="") as handle:
        ruled = {(row["key"], date.fromisoformat(row["day"])) for row in csv.DictReader(handle)}
    assert ruled == set(other) and len(ruled) >= 54
    assert reading.differences(where, other) == []


def test_the_run_on_the_price_files_holds_and_was_made_on_the_tables_as_they_stand():
    """The lab's three figures on each ruled day need the price files, which are not in git. The script reads them; this holds its result, and the tables it was made on."""
    body = json.loads((WHERE / "results" / "returns_second_reading.json").read_text(encoding="utf-8"))
    other = reading.second()
    lab = {(one["key"], date.fromisoformat(one["day"])): one["the_lab"] for one in body["each"]}
    assert body["tables"] == reading.hashes(reading.places()), "a table changed after the run: run returns_second_reading again (its earlier result renamed first)"
    assert set(lab) == set(other) and reading.wrong_days(lab, other) == [] and body["differences"] == [] and body["wrong_days"] == []


def test_the_six_faults_were_seen_by_both_layers_on_the_price_files_beside_a_control_that_passes():
    plants = json.loads((WHERE / "results" / "returns_second_reading_plants.json").read_text(encoding="utf-8"))["plants"]
    assert sorted(one["plant"] for one in plants) == sorted(what for what, _ in SIX)
    for one in plants:
        assert one["the_control_passes"] and one["control"] == {"the_tables": [], "the_labs_days": [], "lines_of_other_keys": []} and one["seen_in"] == ["the_tables", "the_labs_days"], one["plant"]


def test_aimco_in_february_2019_shows_in_no_momentum_and_no_count_by_ruling_ff_and_no_other_day_is_excepted():
    aimco = "AIV", date(2019, 2, 21)
    one = _one(new_shares=1 / 1.03119, count=1 / 1.03119, cash=2.02 / 1.03119)
    assert reading.by_its_kind(one, aimco) == {"returns": pytest.approx((80 + 2.02) / 1.03119 / 100), "momentum": pytest.approx(0.8), "count": 1.0}
    assert reading.by_its_kind(one, ("AIV", date(2020, 11, 3)))["count"] == pytest.approx(1 / 1.03119)
    assert set(reading.CANCELLED) == {aimco}


def test_the_reviews_own_files_are_read_and_an_event_read_twice_is_an_error(tmp_path):
    from research.reviews.returns import own_days

    terms, closes = reading.READINGS[0]
    assert terms == own_days.TERMS and all(path.parent == own_days.HERE / "results" for path in closes)
    with pytest.raises(ValueError, match="read twice"):
        reading.second((reading.READINGS[0], reading.READINGS[0]))


# --- faults: the six the review planted and no check saw, in copies of the tables ------------------

@pytest.fixture
def planted(tmp_path, monkeypatch):
    """The review's own planting (research.reviews.returns.plants.copies), with what it reads from the price files given by hand."""
    from research.lab import prices
    from research.reviews.returns import own_days, plants

    monkeypatch.setattr(plants, "step_on", lambda key, day, files: 1.0)
    monkeypatch.setattr(own_days, "handed_close", lambda symbol, day: 22.13)
    monkeypatch.setattr(prices, "series_step", lambda key, day, files: {"close_as_traded_on_the_day": 45.4})

    def make(what: str):
        made = plants.copies(what, prices.default_files(), tmp_path)
        return reading.places(made["files"], ruled=made["ruled"], terms=made["terms"])

    return make


SIX = [("a wrong ratio, far off (ZD, one for one): in the terms and the factor", "ZD"), ("a wrong ratio, near (JCI, one for eleven): in the terms and the factor", "JCI"),
       ("a wrong company's close, far off (KAR's own for IAA's)", "KAR"), ("a wrong company's close, near (4 dollars under Embecta's)", "BDX"),
       ("a stock dividend in the returns alone: new shares in the table of days as ruled and no split row", "CBSH"),
       ("the wrong day: a row made on the wrong day, with that day's step and both closes of that day, in every table", "PNR")]


@pytest.mark.parametrize("what, key", SIX)
def test_each_of_the_six_faults_the_review_planted_unseen_is_seen_and_nothing_else_is(planted, what, key):
    from research.reviews.returns import plants

    missed = json.loads((Path(plants.__file__).parent / "results" / "plants.json").read_text(encoding="utf-8"))["missed"]
    assert sorted(missed) == sorted(name for name, _ in SIX)
    found = reading.differences(planted(what), reading.second())
    assert found and all(line.startswith(f"{key} ") for line in found), found


def test_a_member_month_changes_where_a_figure_differs_or_only_one_side_has_one():
    from research.workstreams.phase_2 import returns_aimco

    before, after = {"a": 1.0, "b": None, "c": 2.0, "d": None}, {"a": 1.0, "b": 3.0, "c": 2.1, "d": None}
    assert returns_aimco.changed_months(before, after) == {"b": (None, 3.0), "c": (2.0, 2.1)}
    with pytest.raises(ValueError):
        returns_aimco.changed_months(before, {"a": 1.0})


# --- the check itself, on tables of its own ---------------------------------------------------------

def _tables(tmp_path: Path, *, fixes: str = "", no_list: str = "", days: str = "", ruled: str, terms: str = "", closes: list | None = None):
    from research.lab import prices

    text = {"fixes.csv": "key,day,list_factor,count_scaling,price_series,why\n" + fixes, "no_list.csv": "key,day,new_symbol,price_series,the_series_step,why\n" + no_list,
            "days.csv": "key,day,kind,new_shares,cash,the_series_step,ruling,rests_on,why\n" + days, "ruled.csv": "key,day,ruling,how,new_shares,cash,in_table\n" + ruled,
            "terms.csv": "key,day,new_company,symbol,rate_after_the_day,kind,number,on_disk,goes_in,terms_in,note\n" + terms}
    for name, body in text.items():
        (tmp_path / name).write_text(body, encoding="utf-8")
    (tmp_path / "closes.json").write_text(json.dumps({"each": closes or []}), encoding="utf-8")
    files = dataclasses.replace(prices.default_files(), fixes=tmp_path / "fixes.csv", no_list=tmp_path / "no_list.csv", days_ruled=tmp_path / "days.csv", spin_off_factors=(tmp_path / "closes.json",))
    return reading.places(files, ruled=tmp_path / "ruled.csv", terms=tmp_path / "terms.csv", closes=(tmp_path / "closes.json",))


DAY = date(2020, 6, 1)
RULED = "AA,2020-06-01,Q,{how},{shares},{cash},x\n"
HANDED = {"key": "AA", "day": "2020-06-01", "symbol": "BB", "rate_after_the_day": "1/2", "the_check": {"close_on_the_day": 30.0},
          "the_series": {"close_as_traded_the_day_before": 100.0, "close_as_traded_on_the_day": 80.0}, "the_engines_spin_off_factor": 80 / 95}
TERMS = "AA,2020-06-01,B,BB,1/2,new,,,yes,x,\n"


def _said(where, **more) -> str:
    return " | ".join(reading.differences(where, {("AA", DAY): _one(**more)}))


def test_a_right_hand_out_passes_and_a_parents_close_or_a_symbol_that_differs_is_named(tmp_path):
    where = _tables(tmp_path, no_list="AA,2020-06-01,BB,spin-off factor,1.0,x\n", ruled=RULED.format(how="handed out", shares="1", cash=""), terms=TERMS, closes=[HANDED])
    right = {"handed": "BB", "rate": 0.5, "handed_close": 30.0}
    assert _said(where, **right) == ""
    assert "the close on the day" in _said(where, **right, close=81.0) and "the company handed out" in _said(where, **{**right, "handed": "CC"})
    assert "for one old share" in _said(where, **{**right, "rate": 0.4})


def test_a_factor_that_is_not_what_the_terms_and_closes_give_shows_in_momentum(tmp_path):
    where = _tables(tmp_path, no_list="AA,2020-06-01,BB,spin-off factor,1.0,x\n", ruled=RULED.format(how="handed out", shares="1", cash=""), terms=TERMS, closes=[{**HANDED, "the_engines_spin_off_factor": 0.7}])
    assert "momentum" in _said(where, handed="BB", rate=0.5, handed_close=30.0)


def test_an_event_that_once_stayed_out_and_now_goes_in_is_read_from_the_entry_with_a_factor(tmp_path):
    out = {**HANDED, "the_engines_spin_off_factor": None, "the_check": {"close_on_the_day": 99.0}}
    for rows in ([out, HANDED], [HANDED, out]):
        where = _tables(tmp_path, no_list="AA,2020-06-01,BB,spin-off factor,1.0,x\n", ruled=RULED.format(how="handed out", shares="1", cash=""), terms=TERMS, closes=rows)
        assert _said(where, handed="BB", rate=0.5, handed_close=30.0) == ""


def test_a_stock_dividend_missing_from_the_count_or_from_momentum_is_named(tmp_path):
    ruled = RULED.format(how="once", shares="1.05", cash="")
    right = {"form": "once", "new_shares": 1.05, "count": 1.05}
    assert _said(_tables(tmp_path, fixes="AA,2020-06-01,,1.05,split 1.05,x\n", ruled=ruled), **right) == ""
    no_count = _said(_tables(tmp_path, fixes="AA,2020-06-01,,none,split 1.05,x\n", ruled=ruled), **right)
    assert "share count" in no_count and "momentum" not in no_count
    no_price = _said(_tables(tmp_path, fixes="AA,2020-06-01,,1.05,as is,x\n", ruled=ruled), **right)
    assert "momentum" in no_price and "share count" not in no_price


def test_a_dividend_at_another_amount_in_the_table_the_door_reads_is_named(tmp_path):
    ruled = RULED.format(how="holder", shares="1", cash="8")
    assert _said(_tables(tmp_path, days="AA,2020-06-01,holder,1,8,1.0,U,x,x\n", ruled=ruled), cash=8.0) == ""
    assert "the returns" in _said(_tables(tmp_path, days="AA,2020-06-01,holder,1,9,1.0,U,x,x\n", ruled=ruled), cash=8.0)
    assert "the cash" in _said(_tables(tmp_path, days="AA,2020-06-01,holder,1,8,1.0,U,x,x\n", ruled=RULED.format(how="holder", shares="1", cash="9")), cash=8.0)


def test_an_event_with_no_second_reading_is_named_and_so_is_one_the_lab_does_not_rule(tmp_path):
    where = _tables(tmp_path, days="AA,2020-06-01,holder,1,8,1.0,U,x,x\n", ruled=RULED.format(how="holder", shares="1", cash="8"))
    assert reading.differences(where, {("AA", date(2020, 6, 2)): _one(cash=8.0)}) == ["AA 2020-06-01: ruled, and nobody read it a second time", "AA 2020-06-02: read a second time, and not ruled on that day"]


def test_a_day_of_the_labs_that_is_not_its_kinds_is_named_by_what_is_wrong():
    other = {("AA", DAY): _one(form="once", new_shares=1.05, count=1.05)}
    right = {"returns": 0.84, "momentum": 0.84, "count": 1.05}
    assert reading.wrong_days({("AA", DAY): right}, other) == []
    assert reading.wrong_days({("AA", DAY): {**right, "momentum": 0.80}}, other) == ["AA 2020-06-01: momentum 0.80000 where its kind gives 0.84000"]
    assert reading.wrong_days({("AA", DAY): {**right, "count": 1.0}}, other) == ["AA 2020-06-01: count 1.00000 where its kind gives 1.05000"]
    assert reading.wrong_days({}, other) == ["AA 2020-06-01: the lab has no such day"]
