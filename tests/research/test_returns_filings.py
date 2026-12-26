"""The SEC calls of the returns session (research/workstreams/phase_2/returns_filings.py): what is asked for, and no more than was approved."""
from __future__ import annotations

import gzip

import pytest

from research.workstreams.phase_2 import returns_filings as calls


def test_each_set_asks_for_no_more_than_the_owner_approved():
    """The owner, 26 Dec 2026: the 10 8-Ks, the 3 Permian reports, up to 2 for PG&E, up to 60 for the form indexes."""
    assert calls.MOST == {"events": 10, "permian": 3, "pge": 2, "indexes": 60}
    assert len(calls.FILINGS["events"]) == 10 and len(calls.FILINGS["permian"]) == 3 and len(calls.FILINGS["pge"]) == 2
    assert len(calls.quarters()) <= 60


def test_the_indexes_run_from_two_years_before_the_first_bar_to_this_quarter():
    found = calls.quarters()

    assert found[0] == (2014, 1) and found[-1] == (2026, 4) and len(found) == len(set(found)) == 52


def test_an_index_is_asked_for_compressed_and_a_filing_by_its_own_document(tmp_path):
    index = calls.index_jobs(tmp_path)[0]
    filing = calls.filing_jobs("permian", tmp_path)[0]

    assert index["url"] == "https://www.sec.gov/Archives/edgar/full-index/2014/QTR1/form.gz" and index["path"].name == "form_2014Q1.gz"
    assert filing["url"] == "https://www.sec.gov/Archives/edgar/data/1658566/000165856623000079/cdev-20230630.htm"
    assert filing["path"].name == "CIK0001658566_0001658566-23-000079_cdev-20230630.htm"


def test_an_index_that_is_not_one_is_refused_whether_or_not_the_server_unpacked_it():
    text = b"Description: Master Index of EDGAR Dissemination Feed by Form Type\nForm Type   Company Name\n"

    assert calls.packed(text) and gzip.decompress(calls.packed(text)) == text
    assert calls.packed(gzip.compress(text)) == gzip.compress(text) or gzip.decompress(calls.packed(gzip.compress(text))) == text
    with pytest.raises(ValueError):
        calls.packed(b"<html>not found</html>")
