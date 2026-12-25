"""
Part B of the market caps (25 Dec 2026): the SEC calls the rulings name (research/workstreams/phase_2/market_caps_filings.py), and a second result under a
name of its own. Made-up figures only: no file of data is read and no call is made.
"""
from __future__ import annotations

import json
from datetime import date

import pytest

from research.workstreams.phase_2 import market_caps_deals as deals
from research.workstreams.phase_2 import market_caps_filings as filings
from research.workstreams.phase_2 import market_caps_ic_bound as bound


def d(text):
    return date.fromisoformat(text)


# --- a second result under a name of its own ----------------------------------------------------------------------

def test_a_result_keeps_its_name_unless_another_is_given():
    assert deals.result_path([], deals.RESULT) == deals.RESULT
    assert deals.result_path(["as=market_caps_deals_full_lists"], deals.RESULT) == deals.RESULT.with_name("market_caps_deals_full_lists.json")


@pytest.mark.parametrize("words", [["full"], ["as="], ["as=../x"], ["as=a", "as=b"]])
def test_a_word_the_script_does_not_know_stops_it(words):
    with pytest.raises(SystemExit):
        deals.result_path(words, deals.RESULT)


def test_the_bound_for_under_armour_alone_takes_a_name_too():
    assert bound.asked([]) == (False, bound.RESULT)
    assert bound.asked(["UAA"]) == (True, bound.RESULT.with_name("market_caps_ic_bound_uaa.json"))
    assert bound.asked(["UAA", "as=market_caps_ic_bound_uaa_run2"]) == (True, bound.RESULT.with_name("market_caps_ic_bound_uaa_run2.json"))
    with pytest.raises(SystemExit):
        bound.asked(["DWDP"])


# --- which pages of SEC's filing lists are wanted -----------------------------------------------------------------

PAGES = [{"name": "one.json", "filingFrom": "2001-01-01", "filingTo": "2014-01-31"}, {"name": "two.json", "filingFrom": "2014-02-01", "filingTo": "2017-06-30"}]


def test_a_page_is_wanted_where_it_reaches_into_a_months_days():
    assert filings.pages_wanted(PAGES, set(), [(d("2014-01-31"), d("2016-02-29"))]) == ["two.json"]        # the days AFTER the first one
    assert filings.pages_wanted(PAGES, set(), [(d("2014-01-30"), d("2016-02-29"))]) == ["one.json", "two.json"]
    assert filings.pages_wanted(PAGES, set(), [(d("2017-06-30"), d("2019-02-28"))]) == []


def test_a_page_on_disk_is_not_asked_for_again_and_one_two_months_need_is_asked_for_once():
    spans = [(d("2013-01-31"), d("2016-01-29")), (d("2013-02-28"), d("2016-02-29"))]
    assert filings.pages_wanted(PAGES, {"one.json"}, spans) == ["two.json"]


def test_a_months_days_go_back_two_years_before_the_count_and_the_oldest_count_there_can_be_is_280_days_old():
    assert filings.span_of(d("2020-06-30"), d("2020-04-30")) == (date.fromordinal(d("2020-04-30").toordinal() - 730), d("2020-06-30"))
    assert filings.span_of(d("2020-06-30"), None) == (date.fromordinal(d("2020-06-30").toordinal() - 280 - 730), d("2020-06-30"))


# --- the dry run counts what the run fetches ----------------------------------------------------------------------

def _jobs(tmp_path):
    return [{"url": "https://data.sec.gov/a", "path": tmp_path / "a.json", "json": True}, {"url": "https://data.sec.gov/b", "path": tmp_path / "b.json", "json": True},
            {"url": "https://www.sec.gov/c", "path": tmp_path / "c.htm", "json": False}]


def test_the_run_makes_exactly_the_calls_the_count_gives_and_saves_each_once(tmp_path):
    asked = []

    def get(url):
        asked.append(url)
        return json.dumps({"form": []}).encode()

    jobs = _jobs(tmp_path)
    (tmp_path / "b.json").write_text("{}", encoding="utf-8")
    assert [job["url"] for job in filings.to_fetch(jobs)] == ["https://data.sec.gov/a", "https://www.sec.gov/c"]
    done = filings.fetch(jobs, get)
    assert asked == ["https://data.sec.gov/a", "https://www.sec.gov/c"] and [one["file"] for one in done] == ["a.json", "c.htm"]
    assert filings.to_fetch(jobs) == [] and filings.fetch(jobs, get) == [] and not list(tmp_path.glob("*.part"))


def test_an_answer_that_is_not_what_was_asked_for_is_not_kept(tmp_path):
    with pytest.raises(ValueError):
        filings.fetch(_jobs(tmp_path)[:1], lambda url: b"<html>Request rate threshold exceeded</html>")
    with pytest.raises(ValueError):
        filings.fetch(_jobs(tmp_path)[2:], lambda url: b"")
    assert not list(tmp_path.iterdir())


def test_more_calls_than_were_allowed_stops_it_before_the_first(tmp_path):
    with pytest.raises(SystemExit):
        filings.fetch(_jobs(tmp_path), lambda url: pytest.fail("a call was made"), most=2)


def test_the_filings_are_the_ones_the_rulings_name():
    assert {name: len(found) for name, found in filings.FILINGS.items()} == {"under_armour": 2, "carnival": 3}
    urls = [job["url"] for job in filings.filing_jobs("carnival")]
    assert urls[0] == "https://www.sec.gov/Archives/edgar/data/815097/000081509726000037/ccl-20260228.htm"
