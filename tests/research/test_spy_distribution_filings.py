"""The script that reads the fund's own record of SPY's distributions in its SEC filings
(research/workstreams/phase-1/spy_distribution_filings.py; the owner, 12 Dec 2026, session 4: "Read the fund's own record
of its distributions: its SEC filings first (a dry run with the count, then my go)"). The script is loaded without
being run: no identity line is read and no call is made here. A call is made only on his go."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "research" / "workstreams" / "phase-1" / "spy_distribution_filings.py"


@pytest.fixture(scope="module")
def script():
    spec = importlib.util.spec_from_file_location("spy_distribution_filings", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _index(older: list[str]) -> dict:
    return {"name": "SPDR S&P 500 ETF TRUST",
            "filings": {"recent": {"form": ["485BPOS"], "filingDate": ["2026-01-20"], "accessionNumber": ["0001-26-000001"],
                                   "primaryDocument": ["a.htm"]},
                        "files": [{"name": name} for name in older]}}


def test_loading_the_script_reads_no_identity_line_and_starts_nothing(script):
    """The SEC scripts it borrows from start up when they are imported (the scratch database, then the one line that
    says who is asking). They are imported inside main, so that the script can be loaded here."""
    text = SCRIPT.read_text(encoding="utf-8")
    top, body = text.split("def main(")

    assert "start_up_sec(" not in top and "import successor_filings" not in top and "import joins_filings" not in top
    assert "import successor_filings" in body


def test_the_script_keeps_the_rules_of_a_dry_run_and_of_a_result(script):
    code = " ".join(SCRIPT.read_text(encoding="utf-8").split()).split('"""', 2)[2]

    assert "no_network_on_a_dry_run(sys.argv)" in code            # a dry run cannot reach the network
    assert "results.write_new(" in code                           # a result is never written over
    assert "succession.on_disk(" in code                          # the dry run and the fetch count with one function
    assert "yfinance" not in code and "alpaca" not in code.lower()  # filings only: no price source is touched


def test_the_fund_is_the_company_secs_own_ticker_file_gives_spy(script, tmp_path):
    """A company is never guessed: the number is read from SEC's own file of tickers."""
    file = tmp_path / "company_tickers.json"
    file.write_text(json.dumps({"0": {"cik_str": 320193, "ticker": "AAPL", "title": "Apple Inc."},
                                "1": {"cik_str": 884394, "ticker": "SPY", "title": "SPDR S&P 500 ETF TRUST"}}), encoding="utf-8")

    assert script.company(file) == {"cik": "0000884394", "name": "SPDR S&P 500 ETF TRUST"}


def test_a_ticker_file_with_no_spy_or_two_is_an_error(script, tmp_path):
    none = tmp_path / "none.json"
    none.write_text(json.dumps({"0": {"cik_str": 320193, "ticker": "AAPL", "title": "Apple Inc."}}), encoding="utf-8")
    two = tmp_path / "two.json"
    two.write_text(json.dumps({"0": {"cik_str": 1, "ticker": "SPY", "title": "A"}, "1": {"cik_str": 2, "ticker": "SPY", "title": "B"}}),
                   encoding="utf-8")

    for file in (none, two):
        with pytest.raises(ValueError, match="SPY"):
            script.company(file)


def test_with_no_index_saved_the_count_is_one_call_and_the_older_lists_cannot_be_counted(script):
    """What succession.on_disk gives for a company with no saved index: ({}, [], 1)."""
    got = script.state(({}, [], 1))

    assert got == {"index_saved": False, "calls": 1, "older_lists_named": None, "older_lists_not_saved": None, "filings_held": 0}


def test_with_the_index_saved_the_count_is_the_older_lists_not_saved(script):
    filings = [{"form": "485BPOS", "filed": "2026-01-20", "accession": "0001-26-000001", "document": "a.htm", "items": ""}]

    assert script.state((_index(["one.json", "two.json"]), filings, 1)) == {
        "index_saved": True, "calls": 1, "older_lists_named": 2, "older_lists_not_saved": 1, "filings_held": 1}
    assert script.state((_index([]), filings, 0))["calls"] == 0


def test_the_plan_says_what_is_saved_what_a_run_would_fetch_and_what_cannot_be_counted_yet(script):
    fund = {"cik": "0000884394", "name": "SPDR S&P 500 ETF TRUST"}

    nothing = " ".join(script.plan(fund, script.state(({}, [], 1))))
    assert "0000884394" in nothing and "SPDR S&P 500 ETF TRUST" in nothing
    assert "TO FETCH NOW: 1" in nothing and "cannot be counted" in nothing

    some = " ".join(script.plan(fund, script.state((_index(["one.json", "two.json"]), [], 2))))
    assert "TO FETCH NOW: 2" in some and "cannot be counted" not in some

    assert "TO FETCH NOW: 0" in " ".join(script.plan(fund, script.state((_index([]), [], 0))))


def _listed(rows: list[tuple]) -> dict:
    """A made-up index whose latest block holds these (form, filed, period) rows."""
    return {"name": "SPDR S&P 500 ETF TRUST",
            "filings": {"recent": {"form": [row[0] for row in rows], "filingDate": [row[1] for row in rows],
                                   "reportDate": [row[2] for row in rows],
                                   "accessionNumber": [f"0001-{i:06d}" for i in range(len(rows))],
                                   "primaryDocument": [f"doc{i}.htm" for i in range(len(rows))]},
                        "files": []}}


def test_the_documents_are_chosen_by_form_and_period_before_any_is_read(script):
    """Every yearly report to holders for a year ended 30 September 2016 to 2026; the two half-yearly reports whose
    half holds March 2016 and 20 March 2026; the first yearly prospectus filed after 30 September 2016 and after
    30 September 2018. Nothing else."""
    index = _listed([
        ("N-30D", "2015-11-27", "2015-09-30"),        # a year before the bars: not read
        ("485BPOS", "2016-01-20", ""),                # filed before 30 September 2016: not read
        ("N-30D", "2016-05-27", "2016-03-31"),        # the half that holds March 2016
        ("N-30D", "2016-11-28", "2016-09-30"),        # a yearly report
        ("485BPOS", "2017-01-19", ""),                # the first prospectus after 30 September 2016
        ("497", "2017-01-25", ""),                    # a supplement: not read
        ("N-30D", "2017-05-25", "2017-03-31"),        # another half: not read
        ("485BPOS", "2018-01-18", ""),                # not the first after either day
        ("N-30D", "2018-11-27", "2018-09-30"),        # a yearly report
        ("485BPOS", "2019-01-17", ""),                # the first prospectus after 30 September 2018
        ("N-CEN", "2019-12-10", "2019-09-30"),        # not a report to holders
        ("N-30D", "2026-05-29", "2026-03-31"),        # the half that holds 20 March 2026
        ("N-30D", "2026-11-27", "2026-09-30"),        # a yearly report
    ])

    got = script.documents(index)

    assert [(doc["form"], doc["filed"], doc["why"]) for doc in got] == [
        ("N-30D", "2016-05-27", script.HALF), ("N-30D", "2016-11-28", script.YEAR), ("485BPOS", "2017-01-19", script.PROSPECTUS),
        ("N-30D", "2018-11-27", script.YEAR), ("485BPOS", "2019-01-17", script.PROSPECTUS),
        ("N-30D", "2026-05-29", script.HALF), ("N-30D", "2026-11-27", script.YEAR)]
    assert all(doc["accession"] and doc["document"] and "period" in doc for doc in got)


def test_a_count_over_the_cap_is_not_fetched_in_part(script):
    """The owner, 12 Dec 2026: "up to 15 documents from SEC ... Stop and bring me anything over a cap"."""
    assert script.MOST_DOCUMENTS == 15
    assert script.over_the_cap(15) is False and script.over_the_cap(16) is True


def test_what_is_gathered_from_a_document_is_counts_of_plain_words_and_the_passages_around_them(script):
    text = ("The Trust declares and distributes dividends quarterly. " + "x " * 400 +
            "The ex-dividend date for Units is the third Friday in each of March, June, September and December. " + "y " * 400 +
            "Less distributions from: Net investment income (4.21) (4.02)")

    got = script.gathered(text)

    assert got["plain_words"]["ex-dividend"] == 1 and got["plain_words"]["distribut"] == 2 and got["plain_words"]["quarter"] == 1
    assert got["chars"] == len(" ".join(text.split()))
    assert any("third Friday in each of March, June, September and December" in passage for passage in got["passages"])
    assert any("Net investment income (4.21)" in passage for passage in got["passages"])
    assert got["passages_found"] == len(got["passages"]) <= script.MOST_PASSAGES


def test_the_forms_are_counted_from_2016_on_with_their_first_and_last_day(script):
    filings = [{"form": "485BPOS", "filed": "2015-01-20"}, {"form": "485BPOS", "filed": "2016-01-20"},
               {"form": "485BPOS", "filed": "2026-01-20"}, {"form": "N-CEN", "filed": "2019-12-10"}]

    assert script.forms(filings) == {"485BPOS": {"filings": 2, "first": "2016-01-20", "last": "2026-01-20"},
                                     "N-CEN": {"filings": 1, "first": "2019-12-10", "last": "2019-12-10"}}
