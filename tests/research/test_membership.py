"""
Index membership by date. The platform applies today's S&P 500 and S&P 400 lists
to every past date. To measure what that costs, membership is rebuilt for each
past date by replaying the public change log backwards from today's list.
"""
from __future__ import annotations

from datetime import date

from research.lab0 import membership

# Both row styles found in the real pages on 2 Dec 2026: one cell per line, and
# cells on one line separated by "||"; plus a date shared by two rows (rowspan).
CHANGES = """
Some text before.
{| class="wikitable sortable" id="changes"
|-
! rowspan="2" | Date
! colspan="2" | Added
! colspan="2" | Removed
! rowspan="2" | Reason
|-
! Ticker || Security ||  Ticker ||  Security
|-
|October 30, 2026
|OKTA
|[[Okta, Inc.]]
|KVUE
|[[Kenvue]]
|S&P 500 constituent [[Kimberly-Clark]] acquired Kenvue.
|<ref>{{Cite web |title=Okta Set to Join |url=https://example.test/a.pdf |date=October 30, 2026}}</ref>
|-
|October 6, 2026
|
|
|CTVA
|[[Corteva]]
|Market capitalization changes.
|<ref name=":1" />
|-
|| October 1, 2026
|| VYLR
|| [[Vylor]]
||
||
|| Corteva completed the corporate spin-off of Vylor
|-
| rowspan="2" |September 21, 2026 || BE || [[Bloom Energy]] || TAP || [[Molson Coors]] || Market capitalization changes.<ref name="x">{{cite web|url=https://example.test/b.pdf|title=B}}</ref>
|-
| {{NasdaqSymbol|ILMN}} || [[Illumina, Inc.|Illumina]] || {{NyseSymbol|BF.B}} || [[Brown-Forman]] || Market capitalization change.
|}
Text after, with another table that must be ignored:
{| class="wikitable"
|-
| January 1, 2020 || ZZZ || Nope || YYY || Nope || Nope
|}
"""


def test_every_change_row_is_read_in_both_row_styles():
    changes = membership.parse_changes(CHANGES)

    assert [(c.date, c.added, c.removed) for c in changes] == [
        (date(2026, 10, 30), "OKTA", "KVUE"),
        (date(2026, 10, 6), None, "CTVA"),
        (date(2026, 10, 1), "VYLR", None),
        (date(2026, 9, 21), "BE", "TAP"),
        (date(2026, 9, 21), "ILMN", "BF.B"),      # the date carried down by rowspan
    ]


def test_names_and_reasons_are_cleaned_of_links_references_and_templates():
    changes = membership.parse_changes(CHANGES)

    assert changes[0].added_name == "Okta, Inc."
    assert changes[0].removed_name == "Kenvue"
    assert changes[0].reason == "S&P 500 constituent Kimberly-Clark acquired Kenvue."
    assert changes[3].reason == "Market capitalization changes."
    assert changes[4].added_name == "Illumina"


def test_a_row_whose_date_cannot_be_read_is_reported_not_dropped():
    text = """{| class="wikitable" id="changes"
|-
| sometime in 2019 || AAA || Aaa || BBB || Bbb || Reason
|-
| March 3, 2019 || CCC || Ccc || DDD || Ddd || Reason
|}"""

    changes, unread = membership.parse_changes(text, with_unread=True)

    assert [(c.added, c.removed) for c in changes] == [("CCC", "DDD")]
    assert len(unread) == 1 and "sometime in 2019" in unread[0]


def _changes():
    return membership.parse_changes(CHANGES)


def test_membership_today_is_todays_list():
    members, problems = membership.members_on(date(2026, 12, 1), {"OKTA", "VYLR", "BE", "ILMN", "AAPL"}, _changes())

    assert members == {"OKTA", "VYLR", "BE", "ILMN", "AAPL"}
    assert problems == []


def test_changes_after_the_date_are_undone_and_earlier_ones_are_not():
    today = {"OKTA", "VYLR", "BE", "ILMN", "AAPL"}

    # 2 Oct 2026: after VYLR joined (1 Oct), before CTVA left (6 Oct) and OKTA replaced KVUE (30 Oct)
    members, problems = membership.members_on(date(2026, 10, 2), today, _changes())

    assert members == {"VYLR", "BE", "ILMN", "AAPL", "CTVA", "KVUE"}
    assert problems == []


def test_a_change_takes_effect_on_its_own_date():
    today = {"OKTA", "VYLR", "BE", "ILMN", "AAPL"}

    on_the_day, _ = membership.members_on(date(2026, 10, 30), today, _changes())
    day_before, _ = membership.members_on(date(2026, 10, 29), today, _changes())

    assert "OKTA" in on_the_day and "KVUE" not in on_the_day
    assert "KVUE" in day_before and "OKTA" not in day_before


def test_going_back_before_every_change_restores_all_removed_names():
    today = {"OKTA", "VYLR", "BE", "ILMN", "AAPL"}

    members, problems = membership.members_on(date(2026, 1, 1), today, _changes())

    assert members == {"AAPL", "KVUE", "CTVA", "TAP", "BF.B"}
    assert problems == []


def test_a_log_that_does_not_fit_the_list_is_reported():
    """An addition that is not in today's list (a rename, or a later removal the
    log missed) and a removal that is already there: each leaves the count wrong
    by one, so each is named."""
    today = {"VYLR", "BE", "ILMN", "AAPL", "KVUE"}     # OKTA missing, KVUE still present

    members, problems = membership.members_on(date(2026, 10, 29), today, _changes())

    assert len(problems) == 2
    assert any("OKTA" in p and "not a member" in p for p in problems)
    assert any("KVUE" in p and "already a member" in p for p in problems)


def test_a_rename_is_followed_so_one_company_is_not_counted_as_two():
    """FB was added, then renamed META. Today's list says META; the log says FB."""
    log = membership.parse_changes("""{| class="wikitable" id="changes"
|-
| December 23, 2013 || FB || Facebook || TER || Teradyne || Market capitalization change.
|}""")
    renames = [membership.Rename(old="FB", new="META", date=date(2022, 6, 9))]

    before, problems_before = membership.members_on(date(2013, 12, 1), {"META", "AAPL"}, log, renames)
    middle, problems_middle = membership.members_on(date(2015, 1, 1), {"META", "AAPL"}, log, renames)

    assert before == {"AAPL", "TER"} and problems_before == []
    assert middle == {"FB", "AAPL"} and problems_middle == []     # under the ticker it had then


CONSTITUENTS = """
{| class="wikitable sortable mw-collapsible sticky-header" id="constituents"
|-
! Symbol !! Security !! GICS Sector !! GICS Sub-Industry !! Headquarters Location !! Date added !! CIK !! Founded
|-
|| {{NyseSymbol|MMM}}
|| [[3M]]
|| Industrials
|| Industrial Conglomerates
|| [[Saint Paul, Minnesota]]
|| 1957-03-04
|| 0000066740
|| 1902
|-
|| {{NyseSymbol|BRK.B}} <!-- DO NOT CHANGE THIS TICKER -->
|| [[Berkshire Hathaway]]
|| Financials
|| Multi-Sector Holdings
|| [[Omaha, Nebraska]]
|| 2010-02-16
|| 0001067983
|| 1839
|}
"""


CONSTITUENTS_400 = """
{| class="wikitable sortable sticky-header" id="constituents"
|-
! style="border-color:inherit;" | [[Symbol]]
! style="border-color:inherit;" | [[Public company|Security]]
! [[Global Industry Classification Standard|GICS]] Sector
! GICS Sub-Industry
! Headquarters Location
! [[SEC filings]]
|-
| style="border-color:inherit;" | {{NyseSymbol|AA}}
| style="border-color:inherit;" | [[Alcoa]]
| Materials
| Aluminum
| [[Pittsburgh]], Pennsylvania
| [https://www.sec.gov/cgi-bin/browse-edgar?CIK=AA&action=getcompany reports]
|-
| style="border-color:inherit;" | {{NasdaqSymbol|AAON}}
| style="border-color:inherit;" | [[AAON]]
| Industrials
| Building Products
| [[Tulsa, Oklahoma]]
| [https://www.sec.gov/cgi-bin/browse-edgar?CIK=824142&action=getcompany reports]
|}
"""


def test_the_mid_cap_list_has_no_date_added_and_takes_its_cik_from_the_filings_link():
    rows = membership.parse_constituents(CONSTITUENTS_400)

    assert rows == [
        {"ticker": "AA", "name": "Alcoa", "sector": "Materials", "sub_industry": "Aluminum",
         "date_added": None, "cik": None},              # the link carries the ticker, not a CIK
        {"ticker": "AAON", "name": "AAON", "sector": "Industrials", "sub_industry": "Building Products",
         "date_added": None, "cik": "0000824142"},
    ]


def test_the_current_list_is_read_with_sector_date_added_and_cik():
    rows = membership.parse_constituents(CONSTITUENTS)

    assert rows == [
        {"ticker": "MMM", "name": "3M", "sector": "Industrials", "sub_industry": "Industrial Conglomerates",
         "date_added": date(1957, 3, 4), "cik": "0000066740"},
        {"ticker": "BRK.B", "name": "Berkshire Hathaway", "sector": "Financials",
         "sub_industry": "Multi-Sector Holdings", "date_added": date(2010, 2, 16), "cik": "0001067983"},
    ]


def test_a_ticker_inside_any_exchange_link_template_is_read():
    """The S&P 500 page wraps Cboe's ticker in {{BZX link|CBOE}}, not a *Symbol
    template; read as nothing, it left a blank ticker in today's list."""
    page = CONSTITUENTS.replace("{{NyseSymbol|MMM}}", "{{BZX link|CBOE}}")

    assert membership.parse_constituents(page)[0]["ticker"] == "CBOE"


def test_a_rowspan_written_without_quotes_still_carries_the_date_and_reason_down():
    """The S&P 400 page writes `rowspan=10 |`. Read as plain text, those rows and
    the nine under each were lost: 99 of 628 rows on 2 Dec 2026."""
    text = """{| class="wikitable" id="changes"
|-
| rowspan=2 | June 22, 2020 || ADS || [[Alliance Data Systems]] || TDY || [[Teledyne Technologies]] || rowspan=2 | Market capitalization changes
|-
| JWN || [[Nordstrom]] || BIO || [[Bio-Rad Laboratories]]
|}"""

    changes, unread = membership.parse_changes(text, with_unread=True)

    assert unread == []
    assert [(c.date, c.added, c.removed, c.reason) for c in changes] == [
        (date(2020, 6, 22), "ADS", "TDY", "Market capitalization changes"),
        (date(2020, 6, 22), "JWN", "BIO", "Market capitalization changes"),
    ]


def test_a_dual_class_cell_reads_the_same_whichever_way_round_it_is_written():
    """Under Armour joined the S&P 400 as "UA/UAA" and left as "UAA/UA"."""
    log = membership.parse_changes("""{| class="wikitable" id="changes"
|-
| December 22, 2025 || PINS || [[Pinterest]] || UAA/UA || [[Under Armour]] || Market capitalization change.
|-
| June 21, 2022 || UA/UAA || [[Under Armour]] || TRN || [[Trinity Industries]] || Market capitalization change.
|}""")

    assert log[0].removed == log[1].added == "UA/UAA"
    members, problems = membership.members_on(date(2023, 1, 1), {"PINS"}, log)
    assert members == {"UA/UAA"} and problems == []


def _log(rows: str):
    return membership.parse_changes("\n".join(['{| class="wikitable" id="changes"', rows, "|}"]))


def test_an_alias_joins_a_company_logged_under_two_tickers():
    """Pure Storage joined as PSTG and left as P after renaming to Everpure."""
    log = _log("""|-
| September 21, 2026 || XXX || Xxx || P || Everpure || Market capitalization change.
|-
| January 5, 2024 || PSTG || Pure Storage || YYY || Yyy || Market capitalization change.""")
    aliases = [membership.Alias(ticker="PSTG", canonical="P")]

    plain, plain_problems = membership.members_on(date(2023, 1, 1), {"XXX"}, log)
    fixed, problems = membership.members_on(date(2023, 1, 1), {"XXX"}, membership.canonicalise(log, aliases))
    during, _ = membership.members_on(date(2025, 1, 1), {"XXX"}, membership.canonicalise(log, aliases))

    assert plain == {"P", "YYY"} and len(plain_problems) == 1     # the error an alias removes
    assert fixed == {"YYY"} and problems == []
    assert during == {"P"}                                         # under today's ticker


def test_an_alias_can_be_limited_to_one_row_when_a_ticker_was_reused():
    """Healthcare Trust of America (HTA) bought Healthcare Realty (HR) and took
    its name and ticker. In the log the same day shows HTA added and HR removed:
    the added company is today's HR, the removed one is a company that is gone."""
    log = _log("""|-
| July 21, 2022 || HTA || Healthcare Trust of America || HR || Healthcare Realty Trust || Acquisition.""")
    aliases = [membership.Alias(ticker="HTA", canonical="HR"),
               membership.Alias(ticker="HR", canonical="HR@2022-07-21", on=date(2022, 7, 21), side="removed")]

    fixed = membership.canonicalise(log, aliases)
    before, problems = membership.members_on(date(2022, 1, 1), {"HR"}, fixed)
    after, _ = membership.members_on(date(2022, 8, 1), {"HR"}, fixed)

    assert (fixed[0].added, fixed[0].removed) == ("HR", "HR@2022-07-21")
    assert before == {"HR@2022-07-21"} and problems == []
    assert after == {"HR"}


def test_an_alias_that_matches_nothing_in_the_log_is_reported():
    log = _log("""|-
| January 5, 2024 || PSTG || Pure Storage || YYY || Yyy || Market capitalization change.""")

    _, unused = membership.canonicalise(log, [membership.Alias(ticker="NOPE", canonical="X")], with_unused=True)

    assert [a.ticker for a in unused] == ["NOPE"]


# --- why a name left (the WS00-U4 sample rule) --------------------------------
# Every reason below is a row of the real change logs as read on 2 Dec 2026.

def _removal(day, ticker, name, reason):
    return membership.Change(day, None, None, ticker, name, reason)


def test_a_takeover_is_read_from_the_reason_when_it_names_the_removed_company():
    kind = membership.exit_kind
    assert kind(_removal(date(2026, 10, 30), "KVUE", "Kenvue",
                         "S&P 500 constituent Kimberly-Clark acquired Kenvue.")) == membership.TAKEN_OVER
    assert kind(_removal(date(2020, 5, 12), "AGN", "Allergan", "Allergan was acquired by AbbVie.")) == membership.TAKEN_OVER
    # the log sometimes names the company by its ticker, or spells it another way
    assert kind(_removal(date(2019, 9, 23), "TSS", "TSYS", "Global Payments acquired TSS.")) == membership.TAKEN_OVER
    assert kind(_removal(date(2020, 10, 7), "ETFC", "E-Trade", "Morgan Stanley acquired E*Trade.")) == membership.TAKEN_OVER


def test_a_reason_about_the_other_half_of_the_row_is_not_a_takeover():
    kind = membership.exit_kind
    # Goodyear left for size; the reason describes the company that was added.
    assert kind(_removal(date(2019, 2, 27), "GT", "The Goodyear Tire & Rubber Company",
                         "Wabtec acquired GE transportation business")) is None
    assert kind(_removal(date(2020, 3, 3), "XEC", "Cimarex Energy",
                         "Gardner Denver acquired Ingersoll Rand's industrial businesses then changed its name "
                         "to the \"new\" Ingersoll Rand Inc.")) is None
    assert kind(_removal(date(2020, 9, 21), "KSS", "Kohl's", "Market capitalization changes.")) is None
    assert kind(membership.Change(date(2020, 9, 21), "ETSY", "Etsy", None, None, "Market capitalization changes.")) is None


def test_a_failure_is_read_from_the_reason():
    kind = membership.exit_kind
    assert kind(_removal(date(2019, 1, 18), "PCG", "Pacific Gas & Electric Company",
                         "Pacific Gas & Electric Company filed for bankruptcy.")) == membership.FAILED
    assert kind(_removal(date(2023, 3, 15), "SIVB", "SVB Financial Group",
                         "The FDIC placed SVB's main subsidiary, Silicon Valley Bank, into receivership.")) == membership.FAILED
    assert kind(_removal(date(2025, 11, 13), "LNW", "Light & Wonder",
                         "Light & Wonder delisted from the NASDAQ Stock Exchange but kept its primary listing "
                         "exclusively in Australia.")) == membership.FAILED


def test_the_sample_is_the_most_recent_of_each_kind_inside_the_dates():
    log = [
        _removal(date(2021, 2, 1), "AAA", "Alpha", "Zed acquired Alpha."),            # after the dates
        _removal(date(2020, 10, 12), "NBL", "Noble Energy", "Chevron acquired Noble Energy."),
        _removal(date(2020, 9, 21), "KSS", "Kohl's", "Market capitalization changes."),
        _removal(date(2020, 10, 7), "ETFC", "E-Trade", "Morgan Stanley acquired E*Trade."),
        _removal(date(2020, 5, 12), "AGN", "Allergan", "Allergan was acquired by AbbVie."),
        _removal(date(2020, 1, 28), "WCG", "WellCare", "Centene acquired Wellcare."),   # a fourth: left out
        _removal(date(2019, 1, 18), "PCG", "Pacific Gas & Electric Company",
                 "Pacific Gas & Electric Company filed for bankruptcy."),
        _removal(date(2015, 6, 1), "BBB", "Beta", "Beta filed for bankruptcy."),        # before the dates
    ]
    sample = membership.most_recent_exits(log, date(2016, 1, 1), date(2020, 12, 31), per_kind=3)
    assert [c.removed for c in sample[membership.TAKEN_OVER]] == ["NBL", "ETFC", "AGN"]
    assert [c.removed for c in sample[membership.FAILED]] == ["PCG"]


def test_taken_private_is_a_takeover_too():
    # S&P 400 log, 1 Jul 2026.
    assert membership.exit_kind(_removal(
        date(2026, 7, 1), "JHG", "Janus Henderson",
        "Janus Henderson taken private by Trian Fund Management, L.P., General Catalyst Group Management, LLC, "
        "and Qatar Investment Authority.")) == membership.TAKEN_OVER


def test_the_earliest_leavers_are_taken_whatever_the_reason():
    log = [   # newest first, as the page lists it
        _removal(date(2019, 1, 18), "PCG", "Pacific Gas & Electric Company", "Pacific Gas & Electric Company filed for bankruptcy."),
        _removal(date(2016, 3, 4), "CNX", "CONSOL Energy", ""),
        _removal(date(2016, 2, 1), "PCP", "Precision Castparts", ""),
        _removal(date(2016, 2, 1), "BRCM", "Broadcom", ""),
        membership.Change(date(2016, 1, 19), "EXR", "Extra Space Storage", None, None, "An addition only."),
        _removal(date(2016, 1, 5), "FOSL", "Fossil Group", "Market capitalization changes."),
        _removal(date(2015, 12, 29), "CMCSK", "Comcast", "Share class merged."),          # before the dates
    ]
    picked = membership.earliest_exits(log, date(2016, 1, 1), date(2018, 12, 31), n=3)
    assert [c.removed for c in picked] == ["FOSL", "PCP", "BRCM"]        # a tie keeps the page's order


def test_a_long_reason_that_only_mentions_the_removed_company_later_is_not_a_takeover():
    # S&P 400 log, 19 Jan 2016: both left for size. The takeover in the reason is somebody else's.
    kind = membership.exit_kind
    assert kind(_removal(date(2016, 1, 19), "ATW", "Atwood Oceanics",
                         "Microsemi acquired PMC-Sierra Inc. (NASD: PMCS) and the combined company's market "
                         "capitalization was more representative of the mid-cap market space. Atwood Oceanics was "
                         "ranked at the bottom of the S&P MidCap 400 and had a market capitalization more "
                         "representative of the small-cap market space.")) is None
    assert kind(_removal(date(2016, 1, 19), "EXR", "Extra Space Storage",
                         "S&P 500 constituent ACE Ltd. (NYSE:ACE) acquired Chubb. S&P MidCap 400 constituent Extra "
                         "Space Storage Inc. (NYSE:EXR) replaced The Chubb Corp. (NYSE:CB) in the S&P 500.")) is None
    assert kind(_removal(date(2016, 1, 5), "TW", "Towers Watson",
                         "Willis Group merged with Towers Watson. The combined company replaces Fossil Group in "
                         "the S&P 500.")) == membership.TAKEN_OVER


def test_leavers_that_were_members_for_a_whole_year_first():
    add = lambda day, ticker: membership.Change(day, ticker, ticker + " Inc", None, None, "Added.")  # noqa: E731
    log = [   # newest first, as the page lists it
        _removal(date(2019, 3, 1), "LATE", "Late", "Market capitalization changes."),      # after the dates
        _removal(date(2017, 6, 2), "FOUR", "Four", "Market capitalization changes."),      # a fourth: left out
        _removal(date(2017, 4, 5), "THREE", "Three", "Market capitalization changes."),
        _removal(date(2017, 3, 1), "JOINED", "Joined", "Zed acquired Joined."),            # joined during 2016
        _removal(date(2017, 2, 1), "TWO", "Two", "Zed acquired Two."),
        _removal(date(2017, 1, 5), "ONE", "One", ""),
        _removal(date(2016, 11, 1), "EARLY", "Early", "Left during 2016."),                # before the dates
        add(date(2016, 5, 2), "JOINED"),
        add(date(2014, 5, 2), "ONE"),                                                       # joined long before
    ]
    picked = membership.earliest_exits_of_standing_members(
        log, member_from=date(2016, 1, 1), lo=date(2017, 1, 1), hi=date(2018, 12, 31), n=3)
    assert [c.removed for c in picked] == ["ONE", "TWO", "THREE"]
