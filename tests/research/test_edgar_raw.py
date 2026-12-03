"""
The raw SEC cache. Each company's XBRL facts are downloaded once, frozen on disk,
and every later run reads the file: "never re-download what's cached"
(PROGRAM.md Section 9), and a multi-day run does not see filings appear half
way through.
"""
from __future__ import annotations

import gzip
import json

import pytest

from research.lab0 import edgar_raw

# The shape of data.sec.gov/api/xbrl/companyfacts/CIK##########.json, cut down to
# two concepts. Revenue: one 91-day quarter, filed twice (the first filing wins),
# plus a 182-day year-to-date row that must not be mistaken for a quarter.
FACTS = {
    "cik": 1234, "entityName": "Example Co",
    "facts": {"us-gaap": {
        "Revenues": {"units": {"USD": [
            {"start": "2024-01-01", "end": "2024-03-31", "val": 100.0, "form": "10-Q", "filed": "2024-05-02"},
            {"start": "2024-01-01", "end": "2024-03-31", "val": 101.0, "form": "10-Q/A", "filed": "2024-08-01"},
            {"start": "2024-01-01", "end": "2024-06-30", "val": 215.0, "form": "10-Q", "filed": "2024-08-01"},
        ]}},
        "CommonStockSharesOutstanding": {"units": {"shares": [
            {"end": "2024-03-31", "val": 5000.0, "form": "10-Q", "filed": "2024-05-02"},
        ]}},
    }},
}


class Sec:
    """Stands in for engine.data_sources.edgar_client.get_company_facts: takes
    the 10-digit CIK string, returns the parsed JSON, raises on an HTTP error."""

    def __init__(self, fail=False):
        self.calls, self.fail = [], fail

    def __call__(self, cik: str) -> dict:
        self.calls.append(cik)
        if self.fail:
            raise RuntimeError("503 Server Error")
        return FACTS


def test_ticker_map_pads_the_cik_and_keeps_every_share_class():
    listing = {"0": {"cik_str": 320193, "ticker": "AAPL", "title": "Apple Inc."},
               "1": {"cik_str": 1652044, "ticker": "GOOGL", "title": "Alphabet Inc."},
               "2": {"cik_str": 1652044, "ticker": "GOOG", "title": "Alphabet Inc."}}

    assert edgar_raw.ticker_map(listing) == {
        "AAPL": "0000320193", "GOOGL": "0001652044", "GOOG": "0001652044"}


def test_facts_are_downloaded_once_and_then_read_from_disk(tmp_path):
    sec = Sec()

    first = edgar_raw.companyfacts_path("0000001234", tmp_path, fetch=sec)
    second = edgar_raw.companyfacts_path("0000001234", tmp_path, fetch=sec)

    assert sec.calls == ["0000001234"]                       # one request, not two
    assert first == second == tmp_path / "CIK0000001234.json.gz"
    with gzip.open(first, "rt", encoding="utf-8") as handle:
        assert json.load(handle) == FACTS


def test_a_failed_download_raises_and_leaves_no_file_behind(tmp_path):
    with pytest.raises(RuntimeError):
        edgar_raw.companyfacts_path("0000001234", tmp_path, fetch=Sec(fail=True))

    assert list(tmp_path.iterdir()) == []


def test_the_series_read_from_disk_is_first_filed_and_quarterly(tmp_path):
    path = edgar_raw.companyfacts_path("0000001234", tmp_path, fetch=Sec())

    series = edgar_raw.pit_from_file(path)

    assert series["revenue"] == [
        {"end": "2024-03-31", "filed": "2024-05-02", "value": 100.0, "currency": "USD"}]
    assert series["shares"] == [
        {"end": "2024-03-31", "filed": "2024-05-02", "value": 5000.0, "currency": None}]
    assert series["net_income"] == []


def test_a_companys_filing_index_is_cached_the_same_way_under_its_own_name(tmp_path):
    """data.sec.gov/submissions/CIK##########.json: former names, SIC code and
    each filing's acceptance time. Same rule: one download, then the file."""
    calls = []

    def sec(cik):
        calls.append(cik)
        return {"cik": "1234", "sicDescription": "Electric Services", "formerNames": [{"name": "OLD NAME INC"}]}

    first = edgar_raw.submissions_path("0000001234", tmp_path, fetch=sec)
    second = edgar_raw.submissions_path("0000001234", tmp_path, fetch=sec)

    assert calls == ["0000001234"]
    assert first == second == tmp_path / "CIK0000001234.submissions.json.gz"
    assert edgar_raw.read_json(first)["formerNames"] == [{"name": "OLD NAME INC"}]
