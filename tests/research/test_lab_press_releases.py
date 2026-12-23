"""
An independent check of the change logs: S&P's own press releases (the owner, 4 Dec
2026). The count gate cannot see a row missing from a log when the row both
adds and removes a name, so each release's summary table is read and compared
with the logs, name by name.
"""
from __future__ import annotations

from datetime import date

from research.lab import press_releases as releases
from research.lab0.membership import Change

PAGE = """<html><body><p>S&amp;P Dow Jones Indices will make the following changes ...</p>
<p>Following is a summary of the changes:</p>
<p><b>S&amp;P 500 INDEX &ndash; March 16, 2017</b></p>
<table>
<tr><td>&nbsp;</td><td>COMPANY</td><td>GICS ECONOMIC SECTOR</td><td>GICS SUB-INDUSTRY</td></tr>
<tr><td>ADDED</td><td>Synopsys</td><td>Information Technology</td><td>Application Software</td></tr>
<tr><td>DELETED</td><td>Harman International Industries</td><td>Consumer Discretionary</td><td>Consumer Electronics</td></tr>
</table>
<p><b>S&amp;P MIDCAP 400 INDEX &ndash; AUGUST 1, 2018</b></p>
<table>
<tr><td></td><td>COMPANY</td><td>GICS ECONOMIC SECTOR</td><td>GICS SUB-INDUSTRY</td></tr>
<tr><td>ADDED</td><td>World Wresting
Entertainment</td><td>Consumer Discretionary</td><td>Movies &amp; Entertainment</td></tr>
<tr><td></td><td>Orthofix International</td><td>Health Care</td><td>Health Care Equipment</td></tr>
<tr><td>DELETED</td><td>Quality Care<br>Properties</td><td>Real Estate</td><td>Health Care REITs</td></tr>
</table>
<p>S&amp;P SMALLCAP 600 INDEX - AUGUST 1, 2018</p>
<table><tr><td>ADDED</td><td>Granite Point Mortgage Trust</td><td>Financials</td><td>Mortgage REITs</td></tr></table>
<p>For more information about S&amp;P Dow Jones Indices, please visit www.spdji.com</p>
<table><tr><td>ADDED</td><td>Not A Company</td><td>x</td><td>y</td></tr></table>
</body></html>"""


def test_a_release_gives_each_index_its_date_and_who_was_added_and_deleted():
    got = releases.read_summary(PAGE)

    assert got == [
        {"index": "sp500", "date": date(2017, 3, 16), "action": "added", "company": "Synopsys"},
        {"index": "sp500", "date": date(2017, 3, 16), "action": "removed", "company": "Harman International Industries"},
        {"index": "sp400", "date": date(2018, 8, 1), "action": "added", "company": "World Wresting Entertainment"},
        {"index": "sp400", "date": date(2018, 8, 1), "action": "added", "company": "Orthofix International"},
        {"index": "sp400", "date": date(2018, 8, 1), "action": "removed", "company": "Quality Care Properties"},
        {"index": "sp600", "date": date(2018, 8, 1), "action": "added", "company": "Granite Point Mortgage Trust"},
    ]


def test_a_page_with_no_summary_table_gives_nothing_and_says_so():
    assert releases.read_summary("<html><body><p>Phoenix replaces Seattle in annual gains.</p></body></html>") == []


def test_an_index_heading_written_without_midcap_or_smallcap_is_still_a_heading():
    page = ("<p>Following is a summary of the changes:</p><table>"
            "<tr><td colspan='4'>S&amp;P 500 INDEX &ndash; April 4, 2017</td></tr>"
            "<tr><td>ADDED</td><td>Computer Sciences</td></tr>"
            "<tr><td colspan='4'>S&amp;P 400 INDEX &ndash; April 4, 2017</td></tr>"
            "<tr><td>DELETED</td><td>Computer Sciences</td></tr>"
            "<tr><td colspan='4'>S&amp;P 600 INDEX &ndash; APRIL 4, 2017</td></tr>"
            "<tr><td>ADDED</td><td>Some Small Co</td></tr></table>")

    got = releases.read_summary(page)

    assert [(e["index"], e["action"], e["company"]) for e in got] == [
        ("sp500", "added", "Computer Sciences"), ("sp400", "removed", "Computer Sciences"),
        ("sp600", "added", "Some Small Co")]


TYPED = """<p>Following is a summary of the changes:</p>
<pre>
                            S&amp;P 100 INDEX - SEPTEMBER 7, 2016
                            ---------------------------------

                COMPANY               GICS ECONOMIC SECTOR       GICS SUB-INDUSTRY
                -------               --------------------       -----------------

    ADDED   The Kraft Heinz             Consumer Staples      Packaged Foods &amp; Meats
                Company
    ---         -------

    DELETED       EMC                Information Technology    Technology Hardware,
                                                               Storage &amp; Peripherals
    ---

                            S&amp;P 500 INDEX - SEPTEMBER 7, 2016
                            ---------------------------------

    ADDED   Charter Communications   Consumer Discretionary   Cable &amp; Satellite
    DELETED       EMC                Information Technology    Technology Hardware,
</pre>
<p>ABOUT S&amp;P DOW JONES INDICES</p>"""


def test_a_table_typed_out_in_columns_is_read_too():
    # One saved release has its table typed out like this. A name that wraps onto a second typed
    # line keeps only its first line ("The Kraft Heinz"): enough to match on, and stated here.
    got = releases.read_summary(TYPED)

    assert [(e["index"], e["action"], e["company"]) for e in got] == [
        ("sp100", "added", "The Kraft Heinz"), ("sp100", "removed", "EMC"),
        ("sp500", "added", "Charter Communications"), ("sp500", "removed", "EMC")]
    assert got[2]["date"] == date(2016, 9, 7)


NEWER = """<p>S&amp;P SmallCap 600 constituent Sunrun Inc. will replace Legg Mason Inc. in the S&amp;P MidCap 400.</p>
<table>
<tr><td>Effective Date</td><td>Index Name</td><td>Action</td><td>Company Name</td><td>Ticker</td><td>GICS Sector</td></tr>
<tr><td>Sept. 21, 2020</td><td>S&amp;P 500</td><td>Addition</td><td>Etsy</td><td>ETSY</td><td>Consumer Discretionary</td></tr>
<tr><td>Sept. 21, 2020</td><td>S&amp;P 500</td><td>Deletion</td><td>H&amp;R Block</td><td>HRB</td><td>Consumer Discretionary</td></tr>
<tr><td>July 2, 2021</td><td>S&amp;P MidCap 400</td><td>Addition</td><td>DT Midstream</td><td>DTM</td><td>Energy</td></tr>
<tr><td></td><td>S&amp;P MidCap 400</td><td>Deletion</td><td>PRA Health Sciences</td><td>PRAH</td><td>Health Care</td></tr>
<tr><td>August 3, 2020</td><td>S&amp;P SmallCap 600</td><td>Addition</td><td>Bancfirst</td><td>BANF</td><td>Financials</td></tr>
<tr><td>Dec. 21, 2020</td><td>S&amp;P 100</td><td>Addition</td><td>Tesla</td><td>TSLA</td><td>Consumer Discretionary</td></tr>
</table>
<p>For more information about S&amp;P Dow Jones Indices, please visit www.spdji.com</p>"""


def test_the_table_used_from_mid_2020_is_read_with_its_tickers():
    # From July 2020 the releases use one table with a date, an index, an action and a ticker on
    # every row. A blank date means the date of the row above. Not every such release says
    # "Following is a summary".
    got = releases.read_summary(NEWER)

    assert got == [
        {"index": "sp500", "date": date(2020, 9, 21), "action": "added", "company": "Etsy", "ticker": "ETSY"},
        {"index": "sp500", "date": date(2020, 9, 21), "action": "removed", "company": "H&R Block", "ticker": "HRB"},
        {"index": "sp400", "date": date(2021, 7, 2), "action": "added", "company": "DT Midstream", "ticker": "DTM"},
        {"index": "sp400", "date": date(2021, 7, 2), "action": "removed", "company": "PRA Health Sciences",
         "ticker": "PRAH"},
        {"index": "sp600", "date": date(2020, 8, 3), "action": "added", "company": "Bancfirst", "ticker": "BANF"},
        {"index": "sp100", "date": date(2020, 12, 21), "action": "added", "company": "Tesla", "ticker": "TSLA"},
    ]


def test_a_blank_index_cell_means_the_index_of_the_row_above():
    # As saved: only the first row of a group names the date and the index.
    page = ("<table><tr><td>Effective Date</td><td>Index Name</td><td>Action</td><td>Company Name</td>"
            "<td>Ticker</td><td>GICS Sector</td></tr>"
            "<tr><td>June 9, 2021</td><td>S&amp;P MidCap 400</td><td>Addition</td><td>Targa Resources</td><td>TRGP</td><td>Energy</td></tr>"
            "<tr><td></td><td></td><td>Addition</td><td>Envestnet</td><td>ENV</td><td>Information Technology</td></tr>"
            "<tr><td></td><td></td><td>Deletion</td><td>CoreLogic</td><td>CLGX</td><td>Industrials</td></tr>"
            "<tr><td></td><td>S&amp;P SmallCap 600</td><td>Addition</td><td>CoreCivic</td><td>CXW</td><td>Real Estate</td></tr>"
            "<tr><td></td><td></td><td>Deletion</td><td>Some Small Co</td><td>SSC</td><td>Energy</td></tr></table>")

    got = releases.read_summary(page)

    assert [(e["index"], e["date"], e["action"], e["ticker"]) for e in got] == [
        ("sp400", date(2021, 6, 9), "added", "TRGP"), ("sp400", date(2021, 6, 9), "added", "ENV"),
        ("sp400", date(2021, 6, 9), "removed", "CLGX"), ("sp600", date(2021, 6, 9), "added", "CXW"),
        ("sp600", date(2021, 6, 9), "removed", "SSC")]


def test_a_ticker_in_the_release_matches_the_logs_ticker_whatever_the_names_say():
    events = [{"index": "sp400", "date": date(2020, 6, 22), "action": "removed", "company": "NOW", "ticker": "DNOW"},
              {"index": "sp400", "date": date(2020, 6, 22), "action": "added", "company": "Some Co", "ticker": "BRK.B"}]
    log = {"sp400": _log(("2020-06-22", "BRK-B", "A Different Spelling", "DNOW", "DNOW Inc."))}

    got = releases.compare(events, log, first=date(2020, 6, 1), last=date(2020, 6, 30))

    assert got["matched"] == 2 and got["in_a_release_not_in_the_log"] == []


def test_a_match_more_than_a_week_out_is_found_on_a_second_pass_and_marked():
    events = [{"index": "sp400", "date": date(2019, 12, 23), "action": "added", "company": "TripAdvisor"},
              {"index": "sp400", "date": date(2018, 11, 19), "action": "removed", "company": "LifePoint Health"},
              {"index": "sp400", "date": date(2018, 6, 1), "action": "added", "company": "Wyndham Hotels & Resorts"}]
    log = {"sp400": _log(("2019-12-13", "TRIP", "TripAdvisor", "ZBRA", "Zebra Technologies"),
                         ("2018-11-06", "NSP", "Insperity", "LPNT", "LifePoint Health Inc."),
                         ("2018-05-31", "WYND", "Wyndham Destinations", "MSCC", "Microsemi"))}

    got = releases.compare(events, log, first=date(2018, 1, 1), last=date(2019, 12, 31))

    assert got["matched"] == 2
    assert sorted((row["company"], row["days_apart"]) for row in got["matched_more_than_a_week_apart"]) == [
        ("LifePoint Health", 13), ("TripAdvisor", 10)]
    # Wyndham Destinations joined a day before Wyndham Hotels & Resorts. They share a word and are
    # different companies: neither name's words are all in the other's, so they are not matched,
    # and the Hotels addition is listed as missing from the log (which it was).
    assert got["matched_on_a_different_date"] == []
    assert [e["company"] for e in got["in_a_release_not_in_the_log"]] == ["Wyndham Hotels & Resorts"]


def test_spelling_differences_in_a_name_do_not_hide_a_match():
    events = [{"index": "sp400", "date": date(2016, 2, 12), "action": "added", "company": "F.N.B."},
              {"index": "sp500", "date": date(2016, 9, 2), "action": "added", "company": "Mettler-Toledo"}]
    log = {"sp400": _log(("2016-02-09", "FNB", "FNB Corporation", "RCII", "Rent-A-Center")),
           "sp500": _log(("2016-09-06", "MTD", "Mettler Toledo", "TYC", "Tyco International"))}

    got = releases.compare(events, log, first=date(2016, 1, 1), last=date(2016, 12, 31))

    assert got["matched"] == 2


def _log(*rows):
    return [Change(date.fromisoformat(d), added, added_name, removed, removed_name, "") for
            d, added, added_name, removed, removed_name in rows]


def test_an_event_in_a_release_is_looked_for_in_the_log_by_name_within_a_week():
    events = [{"index": "sp400", "date": date(2018, 6, 1), "action": "added", "company": "Wyndham Hotels & Resorts"},
              {"index": "sp400", "date": date(2018, 6, 4), "action": "removed", "company": "GameStop"},
              {"index": "sp400", "date": date(2018, 5, 31), "action": "added", "company": "PRA Health Sciences"},
              {"index": "sp600", "date": date(2018, 6, 4), "action": "added", "company": "GameStop"}]
    log = {"sp400": _log(("2018-05-31", "PRAH", "PRA Health Sciences", "ABMD", "Abiomed"),
                         ("2018-05-10", "APY", "Apergy Corp.", "DDD", "3D Systems"))}

    got = releases.compare(events, log, first=date(2018, 5, 1), last=date(2018, 6, 30))

    assert got["events_checked"] == 3                      # the S&P 600 is not one of our indexes
    assert [(e["company"], e["action"]) for e in got["in_a_release_not_in_the_log"]] == [
        ("Wyndham Hotels & Resorts", "added"), ("GameStop", "removed")]
    assert got["matched"] == 1
    # And the other way round: log rows no release accounts for, oldest first.
    assert [(row["ticker"], row["side"]) for row in got["in_the_log_not_in_a_release"]] == [
        ("APY", "added"), ("DDD", "removed"), ("ABMD", "removed")]


def test_a_date_a_few_days_out_still_matches_and_is_reported():
    events = [{"index": "sp500", "date": date(2019, 12, 23), "action": "added", "company": "Live Nation Entertainment"}]
    log = {"sp500": _log(("2019-12-19", "LYV", "Live Nation", "AMG", "Affiliated Managers Group"))}

    got = releases.compare(events, log, first=date(2019, 12, 1), last=date(2019, 12, 31))

    assert got["matched"] == 1 and got["in_a_release_not_in_the_log"] == []
    assert got["matched_on_a_different_date"] == [
        {"index": "sp500", "company": "Live Nation Entertainment", "action": "added", "release_date": "2019-12-23",
         "log_date": "2019-12-19", "log_ticker": "LYV"}]


def test_an_event_outside_the_dates_is_not_checked():
    events = [{"index": "sp500", "date": date(2015, 12, 28), "action": "added", "company": "Church & Dwight"}]

    got = releases.compare(events, {"sp500": []}, first=date(2016, 1, 1), last=date(2021, 8, 31))

    assert got["events_checked"] == 0


REAL_SHAPE = """<p>Following is a summary of the changes:</p>

<div>
<table border="1" class="prntblns">
	<tbody>
		<tr>
			<td class="prngen2" colspan="4">
			<p class="prnews_p"><span class="prnews_span"><b>S&amp;P 500 INDEX &ndash; December 28, 2015</b></span></p>
			</td>
		</tr>
		<tr>
			<td class="prngen3">&nbsp;</td>
			<td class="prngen4">
			<p class="prnews_p"><span class="prnews_span">COMPANY</span></p>
			</td>
			<td class="prngen4">
			<p class="prnews_p"><span class="prnews_span">GICS ECONOMIC SECTOR</span></p>
			</td>
		</tr>
		<tr>
			<td class="prngen5">
			<p class="prnews_p"><span class="prnews_span">ADDED</span></p>
			</td>
			<td class="prngen4">
			<p class="prnews_p"><span class="prnews_span">Church &amp; Dwight</span></p>
			</td>
			<td class="prngen4">
			<p class="prnews_p"><span class="prnews_span">Consumer Staples</span></p>
			</td>
		</tr>
		<tr>
			<td class="prngen5">
			<p class="prnews_p"><span class="prnews_span">DELETED</span></p>
			</td>
			<td class="prngen4">
			<p class="prnews_p"><span class="prnews_span">Altera</span></p>
			</td>
			<td class="prngen4">
			<p class="prnews_p"><span class="prnews_span">Information Technology</span></p>
			</td>
		</tr>
	</tbody>
</table>
</div>
<p>Additions to and deletions from S&amp;P Dow Jones Indices do not reflect an opinion.</p>"""


def test_a_table_laid_out_the_way_the_real_pages_are_is_read():
    # The saved releases put a paragraph inside every cell and the index heading inside a table row.
    assert releases.read_summary(REAL_SHAPE) == [
        {"index": "sp500", "date": date(2015, 12, 28), "action": "added", "company": "Church & Dwight"},
        {"index": "sp500", "date": date(2015, 12, 28), "action": "removed", "company": "Altera"},
    ]
