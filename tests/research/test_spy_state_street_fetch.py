"""The script that downloads State Street's own published history of SPDR distributions
(research/workstreams/phase-1/spy_state_street_fetch.py; the owner, 12 Dec 2026, session 4: "up to 2 calls for State
Street's own published distribution history. Save that download under research/data/raw/ with a manifest (address,
time fetched, what it holds). Nothing behind a sign-in."). The script is loaded without being run: no call is made
here."""
from __future__ import annotations

import importlib.util
from datetime import date
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "research" / "workstreams" / "phase-1" / "spy_state_street_fetch.py"
PAGE_ADDRESS = "https://www.ssga.com/us/en/intermediary/resources/documents/etf-dividend-distributions"


@pytest.fixture(scope="module")
def script():
    spec = importlib.util.spec_from_file_location("spy_state_street_fetch", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _page(*links: str) -> str:
    return "<html><body>" + "".join(f'<a class="x" href="{href}">{text}</a>' for href, text in
                                    [link.split("|") for link in links]) + "</body></html>"


def test_loading_the_script_starts_nothing_and_it_keeps_the_rules(script):
    text = SCRIPT.read_text(encoding="utf-8")
    top = text.split("def main(")[0]
    code = " ".join(text.split()).split('"""', 2)[2]

    assert "use_scratch(" not in top and "urlopen(" not in top.split("def get(")[0]
    assert "no_network_on_a_dry_run(sys.argv)" in code          # a dry run cannot reach the network
    assert "results.write_new(OUT, " in code                    # a result is never written over
    assert "downloads.fetch_once(" in code                      # each file once, recorded in the manifest
    assert script.MOST_CALLS == 2                               # his cap
    assert script.CLIENT == "factor-lab-research/1.0"           # the request names no person and no project
    assert script.PAGE["url"] == PAGE_ADDRESS and script.PAGE["url"].startswith("https://www.ssga.com/")


def test_the_files_address_is_read_from_state_streets_own_page_never_typed(script):
    page = _page("/library-content/products/fund-data/etfs/us/distribution/SPDR_Dividend_Distribution_Schedule.pdf|SPDR Dividend Distribution Schedule",
                 "/library-content/products/fund-data/etfs/us/distribution/spdr-historical-distributions.xlsx|SPDR Historical Distributions",
                 "/us/en/intermediary/fund-finder|Products")

    assert script.history_link(page, PAGE_ADDRESS) == ("https://www.ssga.com/library-content/products/fund-data/etfs/us/distribution/"
                                                       "spdr-historical-distributions.xlsx")


def test_a_page_with_no_such_link_or_two_or_one_on_another_site_is_an_error(script):
    none = _page("/us/en/intermediary/fund-finder|Products", "/a/product-data.xlsx|Download Product Data")
    two = _page("/a/spdr-historical-distributions.xlsx|SPDR Historical Distributions",
                "/b/other-historical-distributions.xlsx|Historical Distributions")
    elsewhere = _page("https://files.example.com/spdr-historical-distributions.xlsx|SPDR Historical Distributions")

    for page, says in ((none, "no link"), (two, "2 links"), (elsewhere, "State Street's own")):
        with pytest.raises(ValueError, match=says):
            script.history_link(page, PAGE_ADDRESS)


def test_the_same_file_linked_twice_is_one_link(script):
    page = _page("/a/spdr-historical-distributions.xlsx|SPDR Historical Distributions",
                 "/a/spdr-historical-distributions.xlsx|Historical Distributions XLSX")

    assert script.history_link(page, PAGE_ADDRESS) == "https://www.ssga.com/a/spdr-historical-distributions.xlsx"


def test_the_count_is_one_call_for_each_of_the_two_not_held(script):
    page, history = script.PAGE["name"], {"file": "h.xlsx", "what": script.HISTORY_WHAT}

    assert script.calls_to_make({}) == 2
    assert script.calls_to_make({page: {"file": page, "what": script.PAGE["what"]}}) == 1
    assert script.calls_to_make({page: {"file": page, "what": script.PAGE["what"]}, "h.xlsx": history}) == 0


def test_the_shape_of_the_file_is_its_sheets_and_how_many_rows_name_spy(script, tmp_path):
    import openpyxl

    book = openpyxl.Workbook()
    sheet = book.active
    sheet.title = "Distributions"
    sheet.append(["FUND NAME", "TICKER", "CUSIP", "EX-DATE", "RECORD DATE", "PAYABLE DATE", "DIVIDEND ($)"])
    sheet.append(["SPDR S&P 500 ETF Trust", "SPY", "78462F103", date(2016, 3, 18), date(2016, 3, 22), date(2016, 4, 29), 1.05])
    sheet.append(["SPDR Dow Jones", "DIA", "78467X109", date(2016, 3, 18), date(2016, 3, 22), date(2016, 4, 11), 0.2])
    sheet.append(["SPDR S&P 500 ETF Trust", "SPY", "78462F103", date(2016, 6, 17), date(2016, 6, 21), date(2016, 7, 29), 1.08])
    path = tmp_path / "h.xlsx"
    book.save(path)

    got = script.shape(path)

    assert got["sheets"] == [{"sheet": "Distributions", "rows": 4, "columns": 7, "rows_that_name_spy": 2,
                              "first_rows": [["FUND NAME", "TICKER", "CUSIP", "EX-DATE", "RECORD DATE", "PAYABLE DATE", "DIVIDEND ($)"],
                                             ["SPDR S&P 500 ETF Trust", "SPY", "78462F103", "2016-03-18", "2016-03-22", "2016-04-29", "1.05"],
                                             ["SPDR Dow Jones", "DIA", "78467X109", "2016-03-18", "2016-03-22", "2016-04-11", "0.2"]]}]


def test_a_file_that_is_not_a_workbook_is_an_error_not_an_empty_shape(script, tmp_path):
    """A sign-in page saved under the file's name must not read as "no rows"."""
    path = tmp_path / "h.xlsx"
    path.write_text("<html><body>Please sign in</body></html>", encoding="utf-8")

    with pytest.raises(ValueError, match="not a workbook"):
        script.shape(path)
