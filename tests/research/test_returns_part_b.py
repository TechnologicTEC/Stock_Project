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


def test_only_a_filing_as_sent_is_saved():
    assert filings.is_whole(b"<SEC-DOCUMENT>0001-18-1.txt : 20180604\n<DOCUMENT>\n<TYPE>8-K")
    assert not filings.is_whole(b"<!DOCTYPE html><title>Your request</title>")
    assert not filings.is_whole(b"<SEC-DOCUMENT>0001-18-1.txt")
