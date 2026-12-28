"""WS-18, the pull of the share counts' reports (rulings F12 to F14): what is asked for, that each is asked once and no more, and what is kept. No call is made here."""
from __future__ import annotations

import json
import re

import pytest

from research.workstreams.ws_18 import share_counts as sc
from research.workstreams.ws_18 import share_counts_pull as pulled

REQUEST = sc.HERE.parents[1] / "requests" / "ws_18_share_count_reports.md"
WHOLE = b"<html><body>" + b"x" * 60_000 + b"</body></html>\n"


def test_the_list_is_the_69_of_the_request_and_the_40_of_the_second_check():
    got = pulled.asked()
    named = re.findall(r"^\| \w+ \| (\d{10}) \| \S+ \| \S+ \| (\S+) \| (\S+) \|", REQUEST.read_text(encoding="utf-8"), re.M)
    assert len(named) == 69 and [(one["cik"], one["accession"], one["main_document"]) for one in got[:69]] == named
    lacks = json.loads((sc.RESULTS / "share_counts_second_lacks.json").read_text(encoding="utf-8"))["missing"]
    assert [one["accession"] for one in got[69:]] == [one["accession"] for one in lacks] and len(lacks) == 40
    assert len({one["accession"] for one in got}) == 109 == pulled.MOST and all(re.fullmatch(r"\d{10}", one["cik"]) for one in got)


def test_the_address_is_the_requests_own_and_the_file_is_named_so_that_the_check_finds_it(tmp_path, monkeypatch):
    one = {"cik": "0000858470", "accession": "0000858470-21-000049", "main_document": "cog-20210630.htm"}
    assert pulled.address(one) == "https://www.sec.gov/Archives/edgar/data/858470/000085847021000049/cog-20210630.htm"
    monkeypatch.setenv("RESEARCH_DATA_ROOT", str(tmp_path))
    folder = tmp_path / "raw" / "edgar_phase1" / "filings_read" / pulled.FOLDER
    folder.mkdir(parents=True), (tmp_path / "raw" / "edgar_phase1" / "annual_reports").mkdir()
    (folder / pulled.file_name(one)).write_bytes(WHOLE)
    assert list(sc.documents()) == ["0000858470"] and list(sc.documents()["0000858470"]) == ["0000858470-21-000049"]


def reports(*numbers: str) -> list[dict]:
    return [{"cik": "0000000001", "accession": number, "main_document": f"{number}.htm"} for number in numbers]


def test_each_is_asked_once_and_one_that_fails_is_spent_and_named(tmp_path):
    asked = []

    def get(url):
        asked.append(url)
        if "/b/" in url:
            raise RuntimeError("404")
        return WHOLE

    assert [one["accession"] for one in pulled.fetch(reports("a", "b", "c"), tmp_path, get)] == ["b"] and len(asked) == 3
    assert pulled.fetch(reports("a", "b", "c"), tmp_path, get) == [] and len(asked) == 3                       # nothing is asked again, the failed one neither
    assert sorted(path.name for path in tmp_path.glob("CIK*")) == ["CIK0000000001_a_a.htm", "CIK0000000001_c_c.htm"]


def test_a_try_is_written_down_before_the_call(tmp_path):
    seen = []

    def get(url):
        seen.append([one["accession"] for one in pulled.tried(tmp_path)])
        return WHOLE

    pulled.fetch(reports("a", "b"), tmp_path, get)
    assert seen == [["a"], ["a", "b"]]


def test_no_more_than_the_ruled_number_is_ever_asked(tmp_path, monkeypatch):
    monkeypatch.setattr(pulled, "MOST", 2)
    with pytest.raises(SystemExit, match="None was made"):
        pulled.fetch(reports("a", "b", "c"), tmp_path, lambda url: pytest.fail("a call was made"))


@pytest.mark.parametrize("body", [b"<html>Request Rate Threshold Exceeded</html>", WHOLE[:-20], b""], ids=["a refusal", "cut short", "nothing"])
def test_an_answer_that_is_not_a_whole_report_is_kept_apart_and_named(tmp_path, body):
    assert [one["accession"] for one in pulled.fetch(reports("a"), tmp_path, lambda url: body)] == ["a"]
    assert not list(tmp_path.glob("CIK*")) and [path.read_bytes() for path in tmp_path.glob("not_whole_*")] == [body]
