"""
A filing's XBRL data file (its "instance"): the cover-page share counts it
gives for each class of share, and which file of a filing's folder it is.

Why: SEC's company-facts files leave out a fact reported for one class of
share only, so a company with several classes has no cover-page count there.
The per-class counts are in each report's own data file. Reports from about
mid-2019 carry them inside the report's page; older ones only in this file.
Used to check, on a sample of older reports, that the classes' counts still
add up to the quarter's average (the owner, 5 Dec 2026).

The fixtures are written from the format as the lead knows it. They are
checked against a real filing by the script's one-report trial before any
wider run.
"""
from __future__ import annotations

from datetime import date

import pytest

from research.lab import xbrl_instance

HEAD = ('<?xml version="1.0" encoding="UTF-8"?>\n<xbrli:xbrl xmlns:xbrli="http://www.xbrl.org/2003/instance" '
        'xmlns:xbrldi="http://xbrl.org/2006/xbrldi" xmlns:dei="http://xbrl.sec.gov/dei/2014-01-31" '
        'xmlns:us-gaap="http://fasb.org/us-gaap/2015-01-31">')


def _context(name, day, member=None, axis="us-gaap:StatementClassOfStockAxis"):
    segment = (f'<xbrli:segment><xbrldi:explicitMember dimension="{axis}">{member}</xbrldi:explicitMember></xbrli:segment>'
               if member else "")
    return (f'<xbrli:context id="{name}"><xbrli:entity><xbrli:identifier scheme="http://www.sec.gov/CIK">0001326801'
            f'</xbrli:identifier>{segment}</xbrli:entity><xbrli:period><xbrli:instant>{day}</xbrli:instant></xbrli:period>'
            f'</xbrli:context>')


def _count(context, value, name="dei:EntityCommonStockSharesOutstanding"):
    return f'<{name} contextRef="{context}" decimals="0" unitRef="shares">{value}</{name}>'


def _file(*parts):
    return (HEAD + "".join(parts) + "</xbrli:xbrl>").encode("utf-8")


def test_each_class_of_share_is_read_with_its_count_and_the_day_it_describes():
    data = _file(_context("A", "2017-07-20", "us-gaap:CommonClassAMember"), _context("B", "2017-07-20", "us-gaap:CommonClassBMember"),
                 _count("A", 2371294467), _count("B", 530944914))

    assert xbrl_instance.class_counts(data) == [
        {"class": "CommonClassAMember", "shares": 2371294467.0, "on": date(2017, 7, 20)},
        {"class": "CommonClassBMember", "shares": 530944914.0, "on": date(2017, 7, 20)}]


def test_a_count_given_for_no_class_has_no_class():
    data = _file(_context("all", "2017-07-20"), _count("all", 100))

    assert xbrl_instance.class_counts(data) == [{"class": None, "shares": 100.0, "on": date(2017, 7, 20)}]


def test_a_member_of_another_axis_is_not_a_class_of_share():
    data = _file(_context("x", "2017-07-20", "abc:SubsidiaryMember", axis="dei:LegalEntityAxis"), _count("x", 100))

    assert xbrl_instance.class_counts(data)[0]["class"] is None


def test_other_facts_are_not_read_and_a_repeated_count_is_read_once():
    data = _file(_context("A", "2017-07-20", "us-gaap:CommonClassAMember"), _count("A", 5),
                 _count("A", 5), _count("A", 77, name="us-gaap:CommonStockSharesOutstanding"))

    assert xbrl_instance.class_counts(data) == [{"class": "CommonClassAMember", "shares": 5.0, "on": date(2017, 7, 20)}]


def test_a_file_written_without_the_xbrli_prefix_is_read_the_same():
    data = ('<xbrl xmlns="http://www.xbrl.org/2003/instance" xmlns:xbrldi="http://xbrl.org/2006/xbrldi" '
            'xmlns:dei="http://xbrl.sec.gov/dei/2012-01-31"><context id="A"><entity><identifier scheme="s">1</identifier>'
            '<segment><xbrldi:explicitMember dimension="us-gaap:StatementClassOfStockAxis">us-gaap:CommonClassAMember'
            '</xbrldi:explicitMember></segment></entity><period><instant>2013-04-19</instant></period></context>'
            '<dei:EntityCommonStockSharesOutstanding contextRef="A" unitRef="shares" decimals="0">12</dei:EntityCommonStockSharesOutstanding>'
            '</xbrl>').encode("utf-8")

    assert xbrl_instance.class_counts(data) == [{"class": "CommonClassAMember", "shares": 12.0, "on": date(2013, 4, 19)}]


def test_a_file_that_is_not_xml_is_an_error_not_an_empty_answer():
    with pytest.raises(xbrl_instance.InstanceError):
        xbrl_instance.class_counts(b"<html><body>Not found</body>")


def test_a_companys_own_fact_is_read_by_name_with_its_day_and_what_it_is_given_for():
    # Visa's as-converted share total is under its own tag, which SEC's company-facts files do not hold.
    head = HEAD.replace("xmlns:us-gaap", 'xmlns:v="http://www.visa.com/20170630" xmlns:us-gaap')
    data = (head + _context("total", "2017-06-30") + _context("A", "2017-06-30", "us-gaap:CommonClassAMember")
            + '<xbrli:context id="q"><xbrli:entity><xbrli:identifier scheme="s">1</xbrli:identifier></xbrli:entity><xbrli:period>'
              '<xbrli:startDate>2017-04-01</xbrli:startDate><xbrli:endDate>2017-06-30</xbrli:endDate></xbrli:period></xbrli:context>'
            + '<v:SharesOutstandingAsConvertedBasis contextRef="total" decimals="-6" unitRef="shares">2331000000</v:SharesOutstandingAsConvertedBasis>'
            + '<v:SharesOutstandingAsConvertedBasis contextRef="A" decimals="-6" unitRef="shares">1840000000</v:SharesOutstandingAsConvertedBasis>'
            + '<v:WeightedAverageNumberSharesOutstandingAsConvertedBasis contextRef="q" decimals="-6" unitRef="shares">2350000000'
              '</v:WeightedAverageNumberSharesOutstandingAsConvertedBasis>'
            + '<v:SharesOutstandingAsConvertedBasis contextRef="total" xsi:nil="true" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"/>'
            + "</xbrli:xbrl>").encode("utf-8")

    assert xbrl_instance.facts(data, "SharesOutstandingAsConvertedBasis") == [
        {"value": 2331000000.0, "on": date(2017, 6, 30), "start": None, "members": {}},
        {"value": 1840000000.0, "on": date(2017, 6, 30), "start": None, "members": {"StatementClassOfStockAxis": "CommonClassAMember"}}]
    assert xbrl_instance.facts(data, "WeightedAverageNumberSharesOutstandingAsConvertedBasis") == [
        {"value": 2350000000.0, "on": date(2017, 6, 30), "start": date(2017, 4, 1), "members": {}}]
    assert xbrl_instance.facts(data, "NoSuchFact") == []


def test_the_data_file_of_an_older_filing_is_its_one_xml_file_that_is_not_a_linkbase():
    names = ["fb-06302017x10q.htm", "fb-20170630.xml", "fb-20170630.xsd", "fb-20170630_cal.xml", "fb-20170630_def.xml",
             "fb-20170630_lab.xml", "fb-20170630_pre.xml", "FilingSummary.xml", "R1.htm", "R2.xml", "Financial_Report.xlsx"]

    assert xbrl_instance.instance_file(names, "fb-06302017x10q.htm") == "fb-20170630.xml"


def test_the_data_file_of_a_filing_with_its_facts_in_the_page_is_the_one_made_from_the_page():
    names = ["meta-20260930.htm", "meta-20260930_htm.xml", "meta-20260930.xsd", "meta-20260930_cal.xml", "FilingSummary.xml"]

    assert xbrl_instance.instance_file(names, "meta-20260930.htm") == "meta-20260930_htm.xml"


def test_no_single_data_file_is_none_not_a_guess():
    assert xbrl_instance.instance_file(["a-20170630.xml", "FilingSummary.xml"], "a.htm") == "a-20170630.xml"
    assert xbrl_instance.instance_file(["a-20170630.xml", "b-20170630.xml", "FilingSummary.xml"], "a.htm") is None
    assert xbrl_instance.instance_file(["a.htm", "FilingSummary.xml"], "a.htm") is None
