"""
SEC company numbers for names that left an index before 2021 (the owner, 4 Dec 2026).

SEC has no dated ticker lists before 2021, and the current ticker file is no
guide to dead companies or reused tickers. So a name is matched by COMPANY NAME,
former names included, against SEC's full company-name list, and each match is
confirmed with the company's own filings during its membership years. Anything
that does not come out as exactly one confirmed company is listed, not guessed.
"""
from __future__ import annotations

from datetime import date

import pytest

from research.lab import company_numbers as numbers


# --- names ------------------------------------------------------------------------------

@pytest.mark.parametrize("log_name, sec_name", [
    ("Aetna", "AETNA INC /PA/"),
    ("Airgas", "AIRGAS INC"),
    ("Towers Watson", "TOWERS WATSON & CO."),
    ("J. C. Penney", "PENNEY J C CO INC"),                 # SEC's older names are written surname first
    ("INC Research", "INC Research Holdings, Inc."),
    ("The ADT Corporation", "ADT Corp"),
    ("E*Trade", "E TRADE FINANCIAL CORP"),
    ("Tegna Inc.", "TEGNA INC"),
    ("Sotheby's", "SOTHEBYS"),                              # a possessive is one word, not two
    ("Cabela's", "CABELAS INC"),
    ("Westar Energy (renamed Evergy)", "WESTAR ENERGY INC /KS"),   # a note in brackets is not part of the name
])
def test_a_log_name_and_the_sec_name_for_the_same_company_get_the_same_key(log_name, sec_name):
    loose = numbers.name_key(log_name, loose=True) == numbers.name_key(sec_name, loose=True)
    tight = numbers.name_key(log_name) == numbers.name_key(sec_name)

    assert tight or loose


@pytest.mark.parametrize("one, other", [
    ("Spectra Energy", "SPECTRA ENERGY PARTNERS, LP"),
    ("Chubb", "CHUBB CAPITAL CORP"),
    ("INC Research", "RESEARCH INC"),
])
def test_different_companies_do_not_share_a_key(one, other):
    assert numbers.name_key(one) != numbers.name_key(other)
    assert numbers.name_key(one, loose=True) != numbers.name_key(other, loose=True)


def test_a_name_that_is_only_legal_words_keeps_them():
    assert numbers.name_key("The Company Inc") != ""


# --- SEC's name list --------------------------------------------------------------------

LIST = [
    b"AETNA INC /PA/:0001122304:\n",
    b"AETNA INC:0000002648:\n",                       # an earlier registrant with the same name
    b"AIRGAS INC:0000804212:\n",
    b"INC RESEARCH HOLDINGS, INC.:0001610950:\n",
    b"SYNEOS HEALTH, INC.:0001610950:\n",             # the same number under its later name
    b"TOWERS WATSON & CO.:0001470215:\n",
    b":0001003197:\n",                                # SEC's list has a few lines with no name
    b"CAF\xc9 SOMEONE INC:0000000099:\n",             # not UTF-8
]


def test_the_name_list_is_read_into_keys_that_point_at_company_numbers():
    index = numbers.read_name_list(LIST)

    assert index["names"] == 7 and index["lines"] == 8
    assert index["tight"][numbers.name_key("Aetna")] == {"0001122304", "0000002648"}
    assert index["tight"][numbers.name_key("Airgas")] == {"0000804212"}
    assert index["loose"][numbers.name_key("INC Research", loose=True)] == {"0001610950"}


def test_candidates_come_from_the_tight_key_first_and_the_loose_key_only_if_that_finds_nothing():
    index = numbers.read_name_list(LIST)

    assert numbers.candidates(["Aetna"], index) == {"tier": "exact", "ciks": ["0000002648", "0001122304"]}
    assert numbers.candidates(["INC Research"], index) == {"tier": "loose", "ciks": ["0001610950"]}
    assert numbers.candidates(["Nobody Corp"], index) == {"tier": None, "ciks": []}
    # Any of the names the log used for the company may match.
    assert numbers.candidates(["Nobody Corp", "Airgas"], index)["ciks"] == ["0000804212"]


# --- the company's own filings in its membership years ------------------------------------

def _index(name, former, filings):
    forms, dates = zip(*filings) if filings else ((), ())
    return {"name": name, "formerNames": [{"name": n} for n in former],
            "filings": {"recent": {"form": list(forms), "filingDate": list(dates)}, "files": []}}


def test_reports_filed_in_the_membership_years_are_counted():
    index = _index("AETNA INC /PA/", [], [("10-K", "2018-02-23"), ("10-Q", "2018-10-30"), ("8-K", "2018-11-28"),
                                          ("10-K", "2012-02-24"), ("4", "2018-05-01")])

    got = numbers.reports_in_span(index, date(2015, 12, 31), date(2018, 11, 29))

    assert got == {"annual_or_quarterly": 2, "other_company_filings": 1, "oldest_listed": "2012-02-24",
                   "older_filings_not_listed_here": False}


def test_a_filing_index_that_does_not_reach_back_far_enough_says_so():
    index = _index("LIVE CO", [], [("10-Q", "2026-10-30"), ("10-K", "2024-02-20")])
    index["filings"]["files"] = [{"name": "CIK0000000001-submissions-001.json", "filingFrom": "1996-01-01",
                                  "filingTo": "2024-01-31"}]

    got = numbers.reports_in_span(index, date(2015, 12, 31), date(2018, 6, 4))

    assert got["annual_or_quarterly"] == 0
    assert got["older_filings_not_listed_here"] is True


SPAN = (date(2015, 12, 31), date(2018, 11, 29))


def test_one_candidate_that_reported_in_those_years_is_the_company():
    indexes = {"0001122304": _index("AETNA INC /PA/", [], [("10-K", "2018-02-23"), ("10-Q", "2018-10-30")]),
               "0000002648": _index("AETNA INC", [], [("10-K", "1996-03-01")])}

    got = numbers.resolve(["Aetna"], ["0001122304", "0000002648"], indexes, *SPAN)

    assert got["status"] == "matched" and got["cik"] == "0001122304"
    assert got["rejected"] == {"0000002648": "no annual or quarterly report filed in its membership years"}


def test_two_candidates_that_both_reported_are_not_chosen_between():
    indexes = {"1": _index("TWIN CORP", [], [("10-K", "2017-02-23")]),
               "2": _index("TWIN CORP /DE/", [], [("10-Q", "2017-05-01")])}

    got = numbers.resolve(["Twin"], ["1", "2"], indexes, *SPAN)

    assert got["status"] == "ambiguous" and got["cik"] is None
    assert sorted(got["confirmed"]) == ["1", "2"]


def test_no_candidate_or_none_that_reported_is_unmatched():
    assert numbers.resolve(["Nobody"], [], {}, *SPAN) == {
        "status": "unmatched", "cik": None, "confirmed": [], "rejected": {}, "why": "no company of that name in SEC's list"}

    indexes = {"1": _index("OLD NAME CORP", [], [("10-K", "2001-02-23")])}
    got = numbers.resolve(["Old Name"], ["1"], indexes, *SPAN)
    assert got["status"] == "unmatched"
    assert got["why"] == "no candidate filed an annual or quarterly report in its membership years"


def test_a_candidate_whose_filings_are_not_all_listed_is_not_rejected_on_what_is_missing():
    index = _index("LIVE CO", [], [("10-Q", "2026-10-30")])
    index["filings"]["files"] = [{"name": "older.json", "filingFrom": "1996-01-01", "filingTo": "2024-01-31"}]

    got = numbers.resolve(["Live"], ["1"], {"1": index}, *SPAN)

    assert got["status"] == "needs older filings"
    assert got["needs"] == ["1"]


def test_a_candidate_with_no_filing_index_is_named():
    got = numbers.resolve(["Ghost"], ["9"], {}, *SPAN)

    assert got["status"] == "unmatched"
    assert got["rejected"] == {"9": "no filing index"}


# --- widening the search only when nothing is confirmed ------------------------------------

def test_a_legal_form_written_as_separate_letters_is_still_a_legal_form():
    assert numbers.name_key("Core Laboratories") == numbers.name_key("CORE LABORATORIES N V")
    assert numbers.name_key("J. C. Penney") != numbers.name_key("PENNEY")          # initials are not a legal form


WIDE = [
    b"EXPRESS SCRIPTS INC:0000885721:\n",                # the pre-2012 registrant: an exact match on the name
    b"EXPRESS SCRIPTS HOLDING CO.:0001532063:\n",        # the company that was in the index
    b"WELLCARE HEALTH PLANS, INC.:0001279363:\n",
    b"WELLCARE MANAGEMENT GROUP INC:0000900000:\n",
    b"WELL CARE PARTNERS LP:0000900001:\n",
]


def test_each_tier_can_be_asked_for_on_its_own():
    index = numbers.read_name_list(WIDE)

    assert numbers.candidates_at(["Express Scripts"], index, "exact") == ["0000885721"]
    assert numbers.candidates_at(["Express Scripts"], index, "loose") == ["0000885721", "0001532063"]
    # "contains": every word of the log's name is in SEC's name, which has at most two more.
    assert numbers.candidates_at(["WellCare"], index, "exact") == []
    assert numbers.candidates_at(["WellCare"], index, "contains") == ["0000900000", "0001279363"]


def test_a_short_common_name_is_not_searched_for_inside_other_names():
    index = numbers.read_name_list([b"CA, INC.:0000356028:\n", b"CA HOLDINGS BANK:0000000001:\n"])

    assert numbers.candidates_at(["CA Technologies"], index, "contains") == []      # CA, INC. lacks "TECHNOLOGIES"
    assert numbers.candidates_at(["CA"], index, "contains") is None                 # too short to search inside names


def test_too_many_names_containing_it_is_not_searched_further():
    lines = [f"ENERGY PARTNERS {i} LP:{i:010d}:\n".encode() for i in range(1, 40)]
    index = numbers.read_name_list(lines)

    assert numbers.candidates_at(["Energy Partners"], index, "contains") is None


def test_of_two_that_reported_the_one_reporting_at_both_ends_of_its_membership_is_the_company():
    # A member from before 2016 until May 2020. One registrant of that name stopped reporting in early
    # 2015 (caught only by the margin before the first month); the other reported at both ends.
    indexes = {"old": _index("ALLERGAN INC", [], [("10-K", "2015-02-19")]),
               "new": _index("Allergan plc", [], [("10-K", "2016-02-26"), ("10-K", "2020-02-18")])}

    got = numbers.resolve(["Allergan"], ["old", "new"], indexes, date(2015, 12, 31), date(2020, 5, 12))

    assert got["status"] == "matched" and got["cik"] == "new"
    assert got["decided_by"] == "the only one filing reports both when its membership began and when it ended"


def test_a_successor_that_only_reported_at_the_end_does_not_win():
    # Left in July 2017 when it merged into a new company of the same name, which first reported that month.
    indexes = {"old": _index("BAKER HUGHES INC", [], [("10-K", "2016-02-16"), ("10-Q", "2017-04-28")]),
               "new": _index("Baker Hughes Co", [], [("10-Q", "2017-07-28"), ("10-K", "2018-02-23")])}

    got = numbers.resolve(["Baker Hughes"], ["old", "new"], indexes, date(2015, 12, 31), date(2017, 7, 7))

    assert got["status"] == "matched" and got["cik"] == "old"


def test_two_reporting_at_both_ends_stay_ambiguous():
    indexes = {"a": _index("TWIN INC", [], [("10-K", "2016-02-20"), ("10-K", "2020-02-20")]),
               "b": _index("Twin Corp", [], [("10-K", "2016-03-01"), ("10-Q", "2020-05-18")])}

    got = numbers.resolve(["Twin"], ["a", "b"], indexes, date(2015, 12, 31), date(2020, 4, 1))

    assert got["status"] == "ambiguous" and got["cik"] is None


def test_none_reporting_at_both_ends_stays_ambiguous():
    indexes = {"a": _index("ARCONIC INC", [], [("10-K", "2020-02-20")]),
               "b": _index("Arconic Corp", [], [("10-Q", "2020-05-18")])}

    got = numbers.resolve(["Arconic"], ["a", "b"], indexes, date(2016, 10, 31), date(2020, 4, 1))

    assert got["status"] == "ambiguous" and got["cik"] is None


def test_a_company_number_given_to_two_names_is_set_aside_for_both():
    rows = [{"key": "CHFC", "status": "matched", "cik": "0000019612"},
            {"key": "TCF", "status": "matched", "cik": "0000019612", "decided_by": "x"},
            {"key": "AET", "status": "matched", "cik": "0001122304"},
            {"key": "ZZZ", "status": "unmatched", "cik": None}]

    got = numbers.set_aside_shared(rows)

    assert [(r["key"], r["status"], r["cik"]) for r in got] == [
        ("CHFC", "shared number", None), ("TCF", "shared number", None),
        ("AET", "matched", "0001122304"), ("ZZZ", "unmatched", None)]
    assert got[0]["shared_number"] == "0000019612" and got[0]["shared_with"] == ["TCF"]


# --- which company a key was on a day (5 Dec 2026) ---------------------------------------------
#
# Exxon's number today (0002115436, a new holding company) first reported on 3 August 2026. Before
# that the company under XOM was 0000034088. A wrong company number is a data error (the owner).

EXXON_TODAY, EXXON_BEFORE = "0002115436", "0000034088"
TODAY = {"XOM": EXXON_TODAY, "AAPL": "0000320193"}
EARLIER = {"XOM": [{"key": "XOM", "first_day": "2016-01-04", "last_day": "2026-08-02", "cik": EXXON_BEFORE}]}


def test_a_key_is_its_earlier_company_on_a_day_its_row_covers():
    got = numbers.number_for("XOM", date(2021, 9, 30), date(2021, 10, 1), TODAY, EARLIER)

    assert got == EXXON_BEFORE


def test_a_key_is_todays_company_after_the_earlier_companys_last_day():
    assert numbers.number_for("XOM", date(2026, 8, 31), date(2026, 9, 1), TODAY, EARLIER) == EXXON_TODAY


def test_the_month_scored_on_the_last_day_itself_is_still_the_earlier_companys():
    # Scored on Friday 31 July 2026 and entered on Monday 3 August, the day today's number first
    # reported. What was public on the score day is the earlier company's.
    assert numbers.number_for("XOM", date(2026, 7, 31), date(2026, 8, 3), TODAY, EARLIER) == EXXON_BEFORE


def test_the_first_month_is_covered_though_it_is_scored_before_the_first_bar():
    # January 2016 is scored on 31 December 2015 and entered on 4 January 2016, the rows' first day.
    assert numbers.number_for("XOM", date(2015, 12, 31), date(2016, 1, 4), TODAY, EARLIER) == EXXON_BEFORE


def test_a_key_with_no_earlier_company_is_todays_on_every_day():
    assert numbers.number_for("AAPL", date(2016, 1, 29), date(2016, 2, 1), TODAY, EARLIER) == "0000320193"
    assert numbers.number_for("ZZZZ", date(2016, 1, 29), date(2016, 2, 1), TODAY, EARLIER) is None


def test_two_rows_that_name_the_same_company_for_a_day_agree():
    earlier = {"SKYD": [{"key": "SKYD", "first_day": "2016-01-04", "last_day": "2021-08-31", "cik": "0000813828"},
                        {"key": "SKYD", "first_day": "2016-01-04", "last_day": "2025-05-13", "cik": "0000813828"}]}

    assert numbers.number_for("SKYD", date(2020, 1, 31), date(2020, 2, 3), {"SKYD": "0002041610"}, earlier) == "0000813828"


def test_two_rows_that_name_different_companies_for_one_day_are_an_error_not_a_choice():
    earlier = {"DD": [{"key": "DD", "first_day": "2016-01-04", "last_day": "2017-08-31", "cik": "0000030554"},
                      {"key": "DD", "first_day": "2016-01-04", "last_day": "2017-11-05", "cik": "0000029915"}]}

    with pytest.raises(ValueError, match="DD"):
        numbers.number_for("DD", date(2017, 1, 31), date(2017, 2, 1), {"DD": "0001666700"}, earlier)


# --- a key with TWO companies in the lists, one after the other (NWE, 8 Dec 2026) -------------------
#
# The owner: "NWE: 0000073088 to 1 October 2023, 0001993004 from 2 October 2023". October 2023 is scored on
# Friday 29 September and entered on Monday 2 October, the successor's first day, so both rows cover
# it. What was public on the score day is the earlier company's (the rule the Exxon test above holds),
# so of two rows that cover a month the one whose own days hold the SCORE day is the company.

NWE_ROWS = {"NWE": [{"key": "NWE", "first_day": "2016-01-04", "last_day": "2023-10-01", "cik": "0000073088"},
                    {"key": "NWE", "first_day": "2023-10-02", "last_day": "2026-12-01", "cik": "0001993004"}]}


def test_the_month_entered_on_a_successors_first_day_is_still_the_earlier_companys():
    assert numbers.number_for("NWE", date(2023, 9, 29), date(2023, 10, 2), {}, NWE_ROWS) == "0000073088"


def test_the_month_after_it_is_the_successors():
    assert numbers.number_for("NWE", date(2023, 10, 31), date(2023, 11, 1), {}, NWE_ROWS) == "0001993004"


def test_a_key_with_two_companies_in_a_row_is_each_one_inside_its_own_days():
    assert numbers.number_for("NWE", date(2016, 9, 30), date(2016, 10, 3), {}, NWE_ROWS) == "0000073088"
    assert numbers.number_for("NWE", date(2023, 8, 31), date(2023, 9, 1), {}, NWE_ROWS) == "0000073088"
    assert numbers.number_for("NWE", date(2026, 11, 30), date(2026, 12, 1), {}, NWE_ROWS) == "0001993004"


def test_two_rows_that_both_hold_the_score_day_are_still_an_error_not_a_choice():
    overlapping = {"NWE": [{"key": "NWE", "first_day": "2016-01-04", "last_day": "2023-10-31", "cik": "0000073088"},
                           {"key": "NWE", "first_day": "2023-10-02", "last_day": "2026-12-01", "cik": "0001993004"}]}

    with pytest.raises(ValueError, match="NWE"):
        numbers.number_for("NWE", date(2023, 10, 31), date(2023, 11, 1), {}, overlapping)


def test_two_rows_of_which_neither_holds_the_score_day_are_still_an_error():
    # January 2016, scored on 31 December 2015 before either row's first day: nothing says which.
    both_from_the_first_bar = {"DD": [{"key": "DD", "first_day": "2016-01-04", "last_day": "2017-08-31", "cik": "0000030554"},
                                      {"key": "DD", "first_day": "2016-01-04", "last_day": "2017-11-05", "cik": "0000029915"}]}

    with pytest.raises(ValueError, match="DD"):
        numbers.number_for("DD", date(2015, 12, 31), date(2016, 1, 4), {}, both_from_the_first_bar)


def test_the_earlier_companies_are_read_from_several_lists_together(tmp_path):
    header = "key,traded_as,first_day,last_day,cik,sec_name,its_last_periodic_report,how,name_searched,evidence\n"
    one, two = tmp_path / "predecessors.csv", tmp_path / "earlier_numbers.csv"
    one.write_text(header + "SKYD,CBS/VIAC,2016-01-04,2021-08-31,0000813828,Paramount Global,2025-07-31,automatic,CBS Corp,x\n"
                   + "ZZZ,ZZZ,2016-01-04,2016-05-12,,,,NOT SETTLED,Zed,x\n", encoding="utf-8")
    two.write_text(header + "XOM,XOM,2016-01-04,2026-08-02,0000034088,EXXON MOBIL CORP,2026-08-03,automatic,Exxon,x\n", encoding="utf-8")

    got = numbers.read_earlier([one, two])

    assert sorted(got) == ["SKYD", "XOM"]                       # a row with no number settles nothing
    assert got["XOM"][0]["cik"] == "0000034088" and got["SKYD"][0]["last_day"] == "2021-08-31"


# --- whose filings stand for a key in a month (the owner, 5 Dec 2026) -------------------------------
#
# After a change of number the new company's first reports hold only part of the earlier history.
# The owner: carry the earlier company's filings across ONLY where the new company's filing shows a
# holding-company reorganisation (successor issuer, one share for one). Never for a merger.

CARRIED = {("XOM", EXXON_BEFORE)}


def test_before_the_change_only_the_earlier_companys_filings_stand():
    got = numbers.filings_for("XOM", date(2021, 9, 30), date(2021, 10, 1), TODAY, EARLIER, CARRIED)

    assert got == [(EXXON_BEFORE, None)]


def test_after_a_change_that_is_carried_on_the_earlier_filings_stand_up_to_its_last_day():
    got = numbers.filings_for("XOM", date(2026, 8, 31), date(2026, 9, 1), TODAY, EARLIER, CARRIED)

    assert got == [(EXXON_TODAY, None), (EXXON_BEFORE, date(2026, 8, 2))]


def test_after_a_change_that_is_not_carried_on_only_todays_filings_stand():
    # A merger, or a change no filing shows to be a reorganisation: nothing is carried.
    got = numbers.filings_for("XOM", date(2026, 8, 31), date(2026, 9, 1), TODAY, EARLIER, set())

    assert got == [(EXXON_TODAY, None)]


def test_a_key_with_no_earlier_company_has_todays_filings_and_an_unknown_key_none():
    assert numbers.filings_for("AAPL", date(2020, 1, 31), date(2020, 2, 3), TODAY, EARLIER, CARRIED) == [("0000320193", None)]
    assert numbers.filings_for("ZZZZ", date(2020, 1, 31), date(2020, 2, 3), TODAY, EARLIER, CARRIED) == []


# NorthWestern (the owner, 8 and 10 Dec 2026: "carry on NWE's earlier filings, like APA and Bunge"). The key has NO number today:
# both its companies are rows of the list of earlier companies, one after the other. The successor's months carry the
# earlier company's filings, up to that company's last day, when that change is ruled "carried on".

NWE_CARRIED = {("NWE", "0000073088")}


def test_a_successor_that_is_itself_an_earlier_row_carries_the_row_before_it_when_that_change_is_ruled_carried_on():
    got = numbers.filings_for("NWE", date(2026, 11, 30), date(2026, 12, 1), {}, NWE_ROWS, NWE_CARRIED)

    assert got == [("0001993004", None), ("0000073088", date(2023, 10, 1))]


def test_a_successor_that_is_an_earlier_row_carries_nothing_when_the_change_is_not_ruled_carried_on():
    assert numbers.filings_for("NWE", date(2026, 11, 30), date(2026, 12, 1), {}, NWE_ROWS, set()) == [("0001993004", None)]


def test_the_earlier_companys_own_months_carry_nothing_and_a_later_company_is_never_carried_back():
    # Both pairs "ruled", to show that the row AFTER a month's company is never carried into it.
    both = {("NWE", "0000073088"), ("NWE", "0001993004")}

    assert numbers.filings_for("NWE", date(2023, 8, 31), date(2023, 9, 1), {}, NWE_ROWS, both) == [("0000073088", None)]
    # October 2023 is scored on 29 September, inside the earlier company's days: it is still that company's month
    assert numbers.filings_for("NWE", date(2023, 9, 29), date(2023, 10, 2), {}, NWE_ROWS, both) == [("0000073088", None)]


def test_a_row_that_does_not_end_before_the_months_company_starts_is_not_carried_into_it():
    # Two rows whose days overlap are not "one after the other": nothing is carried between them.
    side_by_side = {"ZED": [{"key": "ZED", "first_day": "2016-01-04", "last_day": "2020-06-30", "cik": "0000000001"},
                            {"key": "ZED", "first_day": "2019-01-02", "last_day": "2026-12-01", "cik": "0000000002"}]}

    got = numbers.filings_for("ZED", date(2026, 11, 30), date(2026, 12, 1), {}, side_by_side, {("ZED", "0000000001")})

    assert got == [("0000000002", None)]


def test_only_the_rows_ruled_carried_on_are_read_as_carried(tmp_path):
    path = tmp_path / "carried_on.csv"
    path.write_text("key,earlier_cik,new_cik,ruling,form,filed,accession,what_the_new_companys_filing_shows\n"
                    "XOM,0000034088,0002115436,carried on,8-K12B,2026-07-01,a,x\n"
                    "DIS,0001001039,0001744489,for the owner,8-K12B,2019-03-20,b,x\n"
                    "DD,0000030554,0001666700,not carried on,8-K12B,2017-09-01,c,x\n", encoding="utf-8")

    assert numbers.read_carried_on(path) == {("XOM", "0000034088")}


def test_companies_facts_are_put_together_and_an_earlier_companys_stop_at_its_last_day():
    def fact(end, value, filed):
        return {"end": end, "val": value, "filed": filed, "form": "10-Q"}

    today = {"cik": 2115436, "entityName": "New", "facts": {"us-gaap": {"Assets": {"units": {"USD": [fact("2026-06-30", 30, "2026-08-03")]}}}}}
    before = {"cik": 34088, "entityName": "Old", "facts": {"us-gaap": {
        "Assets": {"units": {"USD": [fact("2026-03-31", 20, "2026-05-01"), fact("2026-06-30", 99, "2026-08-10")]}},
        "Liabilities": {"units": {"USD": [fact("2026-03-31", 5, "2026-05-01")]}}}}}

    got = numbers.facts_together([(today, None), (before, date(2026, 8, 2))])

    assets = got["facts"]["us-gaap"]["Assets"]["units"]["USD"]
    assert [(f["end"], f["val"]) for f in assets] == [("2026-06-30", 30), ("2026-03-31", 20)]     # the 99 was filed after the last day
    assert got["facts"]["us-gaap"]["Liabilities"]["units"]["USD"] == [fact("2026-03-31", 5, "2026-05-01")]
    assert got["entityName"] == "New"
    assert before["facts"]["us-gaap"]["Assets"]["units"]["USD"][1]["val"] == 99                    # nothing handed in is changed
