"""Part B of the returns (rulings Q to BB, 26 Dec 2026): the calls, the tables and the checks."""
from __future__ import annotations

from pathlib import Path

import pytest

from research.workstreams.phase_2 import returns_b_filings as filings


def test_a_filing_saved_whole_is_not_asked_for_again_and_counts_as_a_call(tmp_path):
    every, used = filings.wanted("first", tmp_path)
    assert len(every) == len(filings.FILINGS["first"]) and used == 0
    every[0]["path"].write_bytes(b"saved")
    left, used = filings.wanted("first", tmp_path)
    assert len(left) == len(every) - 1 and used == 1 and every[0]["path"] not in {job["path"] for job in left}
    # a report saved without its exhibits is not the whole filing, and is no call of this part
    (tmp_path / "CIK0001466258_0001140361-20-003238_nc10008815x1_8k.htm").write_bytes(b"the report alone")
    assert filings.wanted("first", tmp_path)[1] == 1


def test_the_calls_named_are_within_ruling_z():
    names = [accession for rows in filings.FILINGS.values() for _, _, accession in rows]
    assert filings.MOST == 30 and len(names) <= 30 and len(set(names)) == len(names)
    assert all(len(accession) == 20 and accession[10] == accession[13] == "-" for accession in names)


def test_over_the_limit_nothing_is_asked(tmp_path, monkeypatch):
    from engine.data_sources import edgar_client
    from research.lab import paths, pull

    monkeypatch.setattr(pull, "start_up_sec", lambda: None)
    monkeypatch.setattr(paths, "raw", lambda *parts: tmp_path)
    monkeypatch.setattr(edgar_client, "_throttled_get", lambda url: pytest.fail("a call was made"))
    for at in range(filings.MOST - len(filings.FILINGS["first"]) + 1):
        (tmp_path / f"CIK0000000001_{at}_{filings.WHOLE}").write_bytes(b"used")
    with pytest.raises(SystemExit, match="more calls than were ruled"):
        filings.main(["first"])


def test_a_sentence_that_is_not_in_its_filing_is_named_and_so_is_an_event_with_no_day():
    from research.workstreams.phase_2 import returns_b_said as said

    rows = [{"key": "AA", "day": "2020-01-02", "fact": "terms", "accession": "1", "says": "one share for two"}]
    assert said.not_there(rows, lambda accession: "wegaveoneshareforthreeofthem") == ["AA 2020-01-02 terms 1"]
    assert said.not_there(rows, lambda accession: "wegaveoneshareforttwo,onesharefortwo") == []
    yes = {"key": "AA", "day": "2020-01-02", "goes_in": "yes", "day_from": "", "why": "x"}
    assert said.undecided(rows, [yes]) == ["AA 2020-01-02: goes in with no terms or no day"]
    assert said.undecided(rows + [{**rows[0], "fact": "day"}], [yes]) == [] and said.undecided(rows, [{**yes, "goes_in": "no"}]) == []
    assert said.undecided(rows, []) == ["AA 2020-01-02: sentences and no decision"] and "decided 2 times" in said.undecided(rows, [{**yes, "goes_in": "no"}] * 2)[0]


def test_every_event_that_goes_in_by_part_b_has_its_terms_and_its_day():
    from research.workstreams.phase_2 import returns_b_said as said

    rows, decided = said.rows_of(said.SAID), said.rows_of(said.DECIDED)
    assert said.undecided(rows, decided) == []
    assert {row["key"] for row in decided if row["goes_in"] == "no"} == {"HOT", "PFE", "GME", "PK", "OXY"}


def _terms(**more) -> dict:
    return {"key": "AA", "day": "2018-06-01", "symbol": "BB", "rate_after_the_day": "1/4", "kind": "new", "number": "", "on_disk": "", "goes_in": "yes", **more}


def test_an_answer_is_asked_for_once_and_only_where_it_is_needed(tmp_path):
    from research.workstreams.phase_2 import returns_b_first_closes as closes

    def of(*rows):
        return sorted((ask["symbol"], ask["which"]) for ask in closes.asks(list(rows), tmp_path))

    assert of(_terms(), _terms(key="A2")) == [("BB", "first"), ("BB", "second")]                  # two keys of one company ask once
    assert of(_terms(on_disk="one answer")) == [("BB", "second")] and of(_terms(on_disk="two answers")) == []
    assert of(_terms(day="2021-06-03")) == [("BB", "first")] and of(_terms(day="2021-06-03", on_disk="one answer")) == []
    with pytest.raises(ValueError):
        closes.asks([_terms(on_disk="somewhere")], tmp_path)


def test_the_closes_asked_for_are_within_ruling_r(tmp_path):
    from research.workstreams.phase_2 import returns_b_first_closes as closes
    from research.workstreams.phase_2.returns_events import rows_of

    rows = rows_of(closes.TERMS)
    assert closes.MOST == 30 and len(closes.asks(rows, tmp_path)) == 26
    assert len({row["symbol"] for row in rows if row["on_disk"]} - {"IR", "ILG"}) == 14             # the 14 closes on disk of report 02d, Trane's, and Starwood's (ruling CC)
    assert {row["key"] for row in rows if row["goes_in"] == "no"} == set()                          # Pfizer's stayed out until rulings CC and GG, 27 Dec 2026


def test_the_closes_of_the_company_handed_out_are_read_from_both_pulls_and_one_without_a_factor_is_no_close(tmp_path):
    import json
    from datetime import date

    from research.workstreams.phase_2 import returns_b_every_key as every

    def one(key, close, factor):
        return {"key": key, "day": "2020-01-02", "the_check": {"close_on_the_day": close}, "the_engines_spin_off_factor": factor}

    def write(name, *rows):
        (tmp_path / name).write_text(json.dumps({"each": list(rows)}), encoding="utf-8")

    write(every.CLOSES[0], one("AA", 10.0, 0.9), one("BB", 20.0, None))
    assert every.handed_closes(tmp_path) == {("AA", date(2020, 1, 2)): 10.0}
    write(every.CLOSES[1], one("BB", 21.0, 0.8))
    assert every.handed_closes(tmp_path) == {("AA", date(2020, 1, 2)): 10.0, ("BB", date(2020, 1, 2)): 21.0}
    write(every.CLOSES[1], one("AA", 11.0, 0.8))
    with pytest.raises(ValueError, match="AA 2020-01-02"):
        every.handed_closes(tmp_path)


def test_an_event_that_goes_in_by_ruling_cc_needs_terms_that_say_so():
    from research.workstreams.phase_2 import returns_cc_first_closes as cc

    decided = [{"key": "AA", "day": "2020-01-02", "goes_in": "yes"}, {"key": "BB", "day": "2020-01-02", "goes_in": "no"}]
    terms = {"key": "AA", "day": "2020-01-02", "goes_in": "yes"}
    assert cc.going_in(decided, [terms]) == [terms]
    for wrong in ([], [{**terms, "goes_in": "no"}]):
        with pytest.raises(ValueError):
            cc.going_in(decided, wrong)


def test_a_hold_a_day_did_not_change_is_not_counted_and_momentum_alone_is():
    from research.workstreams.phase_2 import returns_b_holds as holds

    one = {"key": "AA", "day": 1, "returns_before": 1.02, "returns_after": 1.02, "momentum_before": 0.97, "momentum_after": 1.0}
    assert holds.moved(one, "returns") is None and holds.moved(one, "momentum") == pytest.approx(1 / 0.97)


def test_a_close_that_fails_the_pulls_check_gives_no_factor_and_neither_does_an_event_that_stays_out():
    from datetime import date

    from research.workstreams.phase_2 import returns_b_first_closes as closes

    market = [date(2018, 5, 30), date(2018, 5, 31), date(2018, 6, 1)]
    bars = [["2018-06-01", 20.0, 1000.0, 19.0]]
    good = closes.judged(_terms(), bars, bars, market, None)
    assert good["passes"] and closes.factor_of(_terms(), 95.0, good) == pytest.approx(95 / (95 + 0.25 * 20))
    assert closes.factor_of(_terms(goes_in="no"), 95.0, good) is None
    other = closes.judged(_terms(), bars, [["2018-06-01", 21.0, 1000.0, 19.0]], market, None)
    assert not other["passes"] and closes.factor_of(_terms(), 95.0, other) is None
    assert not closes.judged(_terms(), bars, None, market, None)["passes"]                         # one answer alone never passes before 2021


def _frame(*rows):
    import pandas as pd

    return pd.DataFrame(rows, columns=["key", "day", "returns", "momentum", "count"])


def test_a_change_no_ruling_names_is_seen_over_every_key_and_so_is_a_ruled_one_left_out():
    from research.workstreams.phase_2 import returns_b_every_key as every

    before = _frame(("AA", 1, 0.9, 0.9, 1.0), ("AA", 2, 1.0, 1.0, 1.0), ("BB", 1, 1.0, 1.0, 1.0), ("CC", 1, 1.0, 1.0, 1.0))
    after = _frame(("AA", 1, 1.0, 1.0, 1.0), ("AA", 2, 1.0, 1.0, 1.0), ("BB", 1, 1.0, 1.0, 1.05), ("CC", 1, 1.0 + 1e-13, 1.0, 1.0), ("DD", 1, 1.0, 1.0, 1.0))
    changes = every.changed(before, after)
    assert {(one["key"], one["day"]) for one in changes} == {("AA", 1), ("BB", 1), ("DD", 1)}       # a share count alone, and a day that is new, are changes too
    days = {("AA", 1): 1.0, ("BB", 1): 1.0, ("EE", 1): 1.2}
    wrong = every.held(changes, {("AA", 1): 1.02, ("EE", 1): 1.2, ("FF", 1): 1.0}, days)
    assert wrong["changed_and_no_ruling_names_it"] == [("BB", 1), ("DD", 1)] and wrong["ruled_and_not_changed"] == [("EE", 1), ("FF", 1)]
    assert wrong["changed_and_not_as_ruled"] == [("AA", 1)] and wrong["ruled_on_a_day_the_lab_does_not_have"] == [("FF", 1)]


def test_a_holders_day_from_the_terms_and_the_closes_as_traded():
    from research.workstreams.phase_2 import returns_b_every_key as every

    row = {"how": "", "new_shares": "1", "cash": "", "rate_after_the_day": ""}
    assert every.holders_day({**row, "rate_after_the_day": "1/4"}, 100.0, 95.0, 20.0) == pytest.approx(1.0)
    assert every.holders_day({**row, "new_shares": "1/3", "rate_after_the_day": "1"}, 40.0, 70.0, 50.0) == pytest.approx(1.0)      # one for three, on the shares after a reverse split
    assert every.holders_day({**row, "new_shares": "1.05"}, 105.0, 100.0, None) == pytest.approx(1.0)
    assert every.holders_day({**row, "cash": "2.97"}, 27.34, 24.52, None) == pytest.approx((24.52 + 2.97) / 27.34)
    assert every.expected({**row, "how": "once", "cash": "5"}, 100.0, 96.0, None) == pytest.approx(96 / 95)


def test_the_opposite_reads_a_ruled_day_as_once_or_as_twice():
    from research.workstreams.phase_2 import returns_opposite as opposite

    row = {"raw_before": 100.0, "raw": 70.0, "carried": 1.0}
    handed = {"price_series": "spin-off factor"}
    assert opposite.what_of({**row, "left": 1 / 0.7}, handed, 0.7, None, None)[0] == "ruled, once"
    assert opposite.what_of({**row, "left": 1 / 0.49}, handed, 0.7, None, None)[0] == "TWICE OR ANOTHER AMOUNT"
    holder = {"price_series": "holder", "new_shares": 1.0, "cash": 20.0}                             # a holder's day is 0.90; the vendor's way gives 0.875
    assert opposite.what_of({**row, "left": 1.03, "carried": 0.9 / 0.7}, holder, None, None, None)[0] == "ruled, once"
    assert opposite.what_of({**row, "left": 1.03, "carried": 1.25}, holder, None, None, None)[0] == "TWICE OR ANOTHER AMOUNT"
    assert opposite.what_of({**row, "left": 1.03}, None, None, None, None)[0] == "NOTHING EXPLAINS IT"


def test_a_ruled_days_cash_takes_the_place_of_what_the_vendor_lists():
    from datetime import date

    from research.workstreams.phase_2 import returns_carried as carried

    day = date(2020, 12, 1)
    assert carried.with_the_rulings({day: [0.27, 1.05], date(2020, 9, 1): [0.27]}, [{"day": day, "cash": 0.27}]) == {day: [0.27], date(2020, 9, 1): [0.27]}
    assert carried.with_the_rulings({}, [{"day": day, "cash": 9.0}]) == {day: [9.0]}


def test_an_event_that_goes_in_and_still_shows_a_gap_is_named():
    from research.workstreams.phase_2 import returns_events as events

    rows = [{"key": "AA", "day": "2020-01-02", "gap": 0.0003}, {"key": "BB", "day": "2020-01-02", "gap": -0.05}, {"key": "CC", "day": "2020-01-02", "gap": None}, {"key": "DD", "day": "2020-01-02", "gap": -0.3}]
    ruled = {("AA", "2020-01-02"), ("BB", "2020-01-02"), ("CC", "2020-01-02"), ("EE", "2020-01-02")}
    assert events.still_wrong(rows, ruled) == ["BB 2020-01-02", "CC 2020-01-02", "EE 2020-01-02"]


def test_a_hold_changes_only_by_the_days_it_crosses():
    from research.workstreams.phase_2 import returns_b_holds as holds

    days = [(10, 1.5), (20, 0.5)]
    assert holds.worth(days, 9, 10) == 1.5 and holds.worth(days, 10, 20) == 0.5 and holds.worth(days, 9, 20) == 0.75
    assert holds.worth(days, 10, 19) is None and holds.worth([], 0, 99) is None                     # bought at the close of the day: it does not cross it
    got = holds.sizes([1.5, 0.98, 1.001])
    assert (got["holds"], got["worth_more"], got["worth_less"], got["median"], got["largest"]) == (3, 2, 1, 0.02, 0.5) and got["by_size"] == {"over 1%": 2, "over 5%": 1, "over 10%": 1, "over 25%": 1}


def test_a_plant_takes_out_the_one_row_it_names(tmp_path):
    from research.workstreams.phase_2 import returns_b_plants as plants

    table = tmp_path / "in.csv"
    table.write_text("key,day\nAA,1\nAA,2\n", encoding="utf-8")
    (tmp_path / "out").mkdir()
    assert plants.without(table, "AA,1", tmp_path / "out").read_text(encoding="utf-8") == "key,day\nAA,2\n"
    with pytest.raises(ValueError):
        plants.without(table, "AA", tmp_path / "out")


def test_a_spin_off_at_the_vendors_own_amount_is_held_to_a_holder_only_where_a_close_is_on_disk():
    from research.workstreams.phase_2 import returns_b_own_amount as own

    # 100 before, 80 after, 20 taken out: a quarter of a new share the vendor puts at 80, and which closed at 88
    got = own.measured(100.0, 80.0, 1.25, 0.25, 88.0)
    assert got["the_vendors_price_of_one_new_share"] == 80.0 and got["a_holders_day"] == 0.02 and got["gap"] == -0.02 and got["over_one_point"] is True
    without = own.measured(100.0, 80.0, 1.25, 0.25, None)
    assert "gap" not in without and without["one_point_is_this_much_of_a_new_share"] == 4.0


def test_only_a_filing_as_sent_is_saved():
    assert filings.is_whole(b"<SEC-DOCUMENT>0001-18-1.txt : 20180604\n<DOCUMENT>\n<TYPE>8-K")
    assert not filings.is_whole(b"<!DOCTYPE html><title>Your request</title>")
    assert not filings.is_whole(b"<SEC-DOCUMENT>0001-18-1.txt")
