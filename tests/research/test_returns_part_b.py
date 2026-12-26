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
    assert len({row["symbol"] for row in rows if row["on_disk"]} - {"IR"}) == 14                    # the 14 closes on disk of report 02d, and Trane's
    assert {row["key"] for row in rows if row["goes_in"] == "no"} == {"PFE"}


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


def test_only_a_filing_as_sent_is_saved():
    assert filings.is_whole(b"<SEC-DOCUMENT>0001-18-1.txt : 20180604\n<DOCUMENT>\n<TYPE>8-K")
    assert not filings.is_whole(b"<!DOCTYPE html><title>Your request</title>")
    assert not filings.is_whole(b"<SEC-DOCUMENT>0001-18-1.txt")
