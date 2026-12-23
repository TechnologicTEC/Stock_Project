"""
Which company's annual report shows the traded ticker (the owner's rules of 4 Dec
2026 for names with more than one candidate company).

From 2019 an annual report's cover has a "Trading Symbol(s)" column. Before
that the cover names the class of stock and the exchange, and the report says
further in that the stock trades "under the symbol ...". Either is the company
saying, in its own filing, which ticker is its own.
"""
from __future__ import annotations

from research.lab import annual_reports as reports

COVER_2020 = """<html><body><div>UNITED STATES SECURITIES AND EXCHANGE COMMISSION</div><div>FORM 10-K</div>
<p>Commission File Number 1-13274 Mack-Cali Realty Corporation</p>
<p>Commission File Number 333-57103 Mack-Cali Realty, L.P.</p>
<p>SECURITIES REGISTERED PURSUANT TO SECTION 12(b) OF THE ACT:</p>
<table><tr><td>Title of each class</td><td>Trading Symbol(s)</td><td>Name of each exchange on which registered</td></tr>
<tr><td>Mack-Cali Realty Corporation: Common Stock, $0.01 par value</td><td>CLI</td><td>New York Stock Exchange</td></tr>
<tr><td>Mack-Cali Realty, L.P.: None</td><td>N/A</td><td>None</td></tr></table>
<p>Indicate by check mark ...</p></body></html>"""

BODY_2017 = """<html><body><p>FORM 10-K</p><p>SECURITIES REGISTERED PURSUANT TO SECTION 12(b) OF THE ACT:
Common Stock, par value $.01 per share. New York Stock Exchange.</p>""" + "<p>filler text.</p>" * 3000 + """
<p>Item 5. Market for Registrant&#8217;s Common Equity. Our common stock is listed on the New York Stock Exchange
under the symbol &#8220;AET&#8221;. As of January 31, 2018 there were 6,000 holders of record.</p></body></html>"""


def test_a_cover_with_a_trading_symbol_column_states_the_ticker_on_the_cover():
    text = reports.as_text(COVER_2020)

    got = reports.states_ticker(text, "CLI")

    assert got and got[0]["where"] == "cover"
    assert "CLI" in got[0]["snippet"]


def test_a_ticker_stated_in_the_body_of_an_older_report_is_found_and_said_to_be_in_the_body():
    text = reports.as_text(BODY_2017)

    got = reports.states_ticker(text, "AET")

    assert [hit["where"] for hit in got] == ["body"]
    assert "under the symbol" in got[0]["snippet"]


def test_a_ticker_is_a_whole_word_next_to_the_word_symbol():
    text = reports.as_text("<p>Our shares trade under the symbol &quot;AETN&quot;. AET is a registered mark. "
                           "The symbol of our preferred stock is AET.PR.</p>")

    assert reports.states_ticker(text, "AET") == []           # AETN is not AET; "AET is a mark" is not a symbol
    assert reports.states_ticker(text, "AETN")


def test_an_exchange_and_ticker_in_brackets_counts():
    text = reports.as_text("<p>Yahoo! Inc. (NASDAQ: YHOO) is a guide to digital information.</p>")

    assert reports.states_ticker(text, "YHOO")


def test_a_share_class_ticker_is_matched_with_a_dot_or_a_dash():
    text = reports.as_text("<p>Class A Common Stock trades under the symbol BF.A and Class B under BF.B.</p>")

    assert reports.states_ticker(text, "BF-B") and reports.states_ticker(text, "BF.B")


def test_the_cover_section_about_registered_shares_is_given_for_a_person_to_read():
    got = reports.registered_shares_section(reports.as_text(COVER_2020))

    assert "Mack-Cali Realty Corporation: Common Stock" in got
    assert "Mack-Cali Realty, L.P.: None" in got
    assert reports.registered_shares_section("no such section here") == ""


def test_names_a_release_gives_for_a_ticker_are_found():
    page = ("S&P MidCap 400 constituent CalAtlantic Group Inc. (NYSE: CAA) is being acquired. "
            "Total System Services Inc. (NYSE:TSS) will be removed. CA Inc. (NASD: CA) too.")

    assert reports.names_for_ticker(page, "CAA") == ["S&P MidCap 400 constituent CalAtlantic Group Inc."]
    assert reports.names_for_ticker(page, "TSS") == ["Total System Services Inc."]
    assert reports.names_for_ticker(page, "CA") == ["CA Inc."]
    assert reports.names_for_ticker(page, "ZZZ") == []


def test_a_name_with_and_in_it_is_kept_whole():
    page = "S&P 500 constituent Apartment Investment and Management Co. (NYSE: AIV) is spinning off a company."

    assert reports.names_for_ticker(page, "AIV") == ["S&P 500 constituent Apartment Investment and Management Co."]


def _candidate(cik, *reports_filed_and_where):
    return {"cik": cik, "annual_reports": [
        {"filed": filed, "accession": f"acc-{cik}-{filed}",
         "states_ticker": ({"XYZ": [{"where": w, "snippet": "..."} for w in where]} if where else {})}
        for filed, where in reports_filed_and_where]}


def test_the_only_candidate_whose_report_states_the_ticker_is_the_company():
    got = reports.companies_stating([_candidate("1", ("2017-02-20", ["body"])), _candidate("2", ("2017-02-21", []))])

    assert [c["cik"] for c in got] == ["1"]
    assert got[0]["reports"] == [{"filed": "2017-02-20", "accession": "acc-1-2017-02-20", "where": "body"}]


def test_from_mid_2019_only_the_cover_counts():
    # From 2019 the cover has a trading-symbol column. A mention further in is then usually about
    # ANOTHER company (Aptiv's reports say what its spun-off company trades as).
    mention = _candidate("1", ("2018-02-05", ["body"]), ("2020-02-03", ["body"]))
    cover = _candidate("2", ("2020-02-13", ["cover", "body"]))

    got = reports.companies_stating([mention, cover])

    assert [(c["cik"], [r["filed"] for r in c["reports"]]) for c in got] == [("1", ["2018-02-05"]), ("2", ["2020-02-13"])]


def test_no_candidate_stating_it_gives_nothing():
    assert reports.companies_stating([_candidate("1", ("2017-02-20", []))]) == []


def test_the_tail_of_a_phrase_is_tried_as_the_name_longest_first():
    assert reports.name_tails("S&P MidCap 400 constituent CalAtlantic Group Inc.")[:3] == [
        "S&P MidCap 400 constituent CalAtlantic Group Inc.", "MidCap 400 constituent CalAtlantic Group Inc.",
        "400 constituent CalAtlantic Group Inc."]
    assert reports.name_tails("CA Inc.") == ["CA Inc.", "Inc."]
