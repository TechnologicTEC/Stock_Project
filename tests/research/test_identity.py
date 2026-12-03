"""
Which company a ticker meant at the time.

SEC's live ticker list only has companies that trade today, and a ticker gets
reused. Dated copies of the list say which company number (CIK) held a ticker
on a past date. These tests pin the lookup: it reads only copies dated inside
the span asked for, reports every CIK it saw there (never picks one quietly),
and checks the company name against the change log's.
"""
from __future__ import annotations

import json
from datetime import date, timedelta

from research.lab0 import identity


def _copy(folder, stamp, pairs):
    body = {str(i): {"cik_str": cik, "ticker": ticker, "title": title}
            for i, (ticker, cik, title) in enumerate(pairs)}
    (folder / f"{stamp}.json").write_text(json.dumps(body), encoding="utf-8")


def _history(tmp_path):
    _copy(tmp_path, "20210802", [("XLNX", 743988, "XILINX INC"), ("FB", 1326801, "Facebook Inc")])
    _copy(tmp_path, "20220103", [("XLNX", 743988, "XILINX INC"), ("FB", 1326801, "Meta Platforms, Inc.")])
    _copy(tmp_path, "20230103", [("META", 1326801, "Meta Platforms, Inc.")])
    _copy(tmp_path, "20260105", [("META", 1326801, "Meta Platforms, Inc."), ("FB", 999, "ProShares FB ETF")])
    (tmp_path / "MANIFEST.json").write_text("{}", encoding="utf-8")   # not a copy; must be skipped
    return identity.load_history(tmp_path)


def test_history_is_read_in_date_order_and_skips_the_manifest(tmp_path):
    history = _history(tmp_path)

    assert [day for day, _ in history] == [date(2021, 8, 2), date(2022, 1, 3), date(2023, 1, 3), date(2026, 1, 5)]
    assert history[0][1]["XLNX"] == ("0000743988", "XILINX INC")


def test_a_ticker_resolves_to_the_company_that_held_it_inside_the_span(tmp_path):
    found = identity.cik_at("XLNX", date(2021, 9, 1), date(2022, 2, 1), _history(tmp_path))

    assert found == {"ciks": {"0000743988": 2}, "titles": {"0000743988": "XILINX INC"}, "copies_in_span": 2}


def test_a_reused_ticker_is_not_confused_with_its_later_owner(tmp_path):
    then = identity.cik_at("FB", date(2021, 9, 1), date(2022, 5, 1), _history(tmp_path))
    now = identity.cik_at("FB", date(2026, 1, 1), date(2026, 2, 1), _history(tmp_path))

    assert list(then["ciks"]) == ["0001326801"]
    assert list(now["ciks"]) == ["0000000999"]


def test_copies_just_outside_the_span_count_within_the_slack(tmp_path):
    history = _history(tmp_path)

    # the only copy with XLNX near March 2022 is 3 Jan 2022: 57 days before the span
    assert identity.cik_at("XLNX", date(2022, 3, 1), date(2022, 3, 5), history, slack_days=45)["ciks"] == {}
    assert identity.cik_at("XLNX", date(2022, 3, 1), date(2022, 3, 5), history, slack_days=60)["ciks"] == {
        "0000743988": 1}


def test_two_companies_under_one_ticker_inside_the_span_are_both_reported(tmp_path):
    found = identity.cik_at("FB", date(2021, 9, 1), date(2026, 2, 1), _history(tmp_path))

    assert found["ciks"] == {"0001326801": 2, "0000000999": 1}


def test_class_share_tickers_match_whatever_separator_the_copy_used(tmp_path):
    _copy(tmp_path, "20210802", [("BRK-B", 1067983, "BERKSHIRE HATHAWAY INC")])
    history = identity.load_history(tmp_path)

    assert identity.cik_at("BRK.B", date(2021, 8, 1), date(2021, 9, 1), history)["ciks"] == {"0001067983": 1}


def test_names_agree_when_they_share_a_distinctive_word():
    assert identity.names_agree("Xilinx", ["XILINX INC"])
    assert identity.names_agree("Fortune Brands Home & Security", ["Fortune Brands Innovations, Inc."])
    assert identity.names_agree("II-VI", ["COHERENT CORP", "II-VI INC"])


def test_names_do_not_agree_on_filler_words_alone():
    assert not identity.names_agree("First Republic Bank", ["First Horizon Corp"])
    assert not identity.names_agree("Signature Bank", ["Bank of America Corp"])


# --- is a saved price series the company's own? --------------------------------
# Shapes measured on 3 Dec 2026 in the saved 2021-26 files:
# - IHS Markit (INFO): SEC lists carry its company number from the first copy to
#   1 Mar 2022; its saved bars trade to 25 Feb 2022 and then repeat the last
#   price with zero volume to Nov 2026.
# - the old Healthcare Realty (HR): company number listed to 1 Aug 2022; its
#   saved bars go on trading after that, as the company that took its name.

def _copies(*rows):
    """[(copy date, {ticker: (cik, title)})] as identity.load_history returns it."""
    return [(day, {t: (cik, "x") for t, cik in listing.items()}) for day, listing in rows]


HISTORY = _copies(
    (date(2021, 1, 3), {"OLD": "0000000001", "KEEP": "0000000003"}),
    (date(2021, 2, 3), {"OLD": "0000000001", "KEEP": "0000000003"}),
    (date(2021, 3, 1), {"OLD": "0000000001", "KEEP": "0000000003", "NEWCO": "0000000002"}),
    (date(2021, 4, 1), {"KEEP": "0000000003", "NEWCO": "0000000002"}),
    (date(2021, 5, 1), {"KEPT": "0000000003", "NEWCO": "0000000002", "OLD": "0000000009"}),
)


def test_listed_span_is_read_from_the_company_number_whatever_its_ticker():
    span = identity.listed_span("0000000003", HISTORY)            # renamed KEEP -> KEPT, still listed
    assert (span["first_seen"], span["last_seen"]) == (date(2021, 1, 3), date(2021, 5, 1))
    assert span["absent_before"] is None and span["absent_after"] is None
    gone = identity.listed_span("0000000001", HISTORY)            # gone after February; ticker reused in May
    assert (gone["last_seen"], gone["absent_after"]) == (date(2021, 3, 1), date(2021, 4, 1))
    late = identity.listed_span("0000000002", HISTORY)            # first listed in March
    assert (late["absent_before"], late["first_seen"]) == (date(2021, 2, 3), date(2021, 3, 1))
    assert identity.listed_span("0000000042", HISTORY) is None


def _bars(start, n, volume=1000):
    return [(start + timedelta(days=i), volume) for i in range(n)]


def test_bars_inside_the_listing_dates_are_the_companys_own():
    span = identity.listed_span("0000000001", HISTORY)
    verdict = identity.series_verdict(_bars(date(2020, 12, 1), 100), date(2021, 1, 10), date(2021, 2, 20), span)
    assert verdict["verdict"] == identity.OWN and verdict["last_traded"] == date(2021, 3, 10)


def test_traded_bars_after_the_company_left_are_a_splice():
    span = identity.listed_span("0000000001", HISTORY)            # first copy without it: 1 Apr 2021
    verdict = identity.series_verdict(_bars(date(2020, 12, 1), 200), date(2021, 1, 10), date(2021, 2, 20), span)
    assert verdict["verdict"] == identity.SPLICED
    assert verdict["traded_after_listing"] == 78 and verdict["first_foreign_bar"] == date(2021, 4, 2)


def test_traded_bars_before_the_company_was_listed_are_a_splice():
    span = identity.listed_span("0000000002", HISTORY)            # last copy without it: 3 Feb 2021
    verdict = identity.series_verdict(_bars(date(2021, 1, 1), 120), date(2021, 3, 5), date(2021, 4, 20), span)
    assert verdict["verdict"] == identity.SPLICED and verdict["traded_before_listing"] == 33


def test_a_repeated_last_price_with_no_volume_is_padding_not_a_splice():
    span = identity.listed_span("0000000001", HISTORY)
    bars = _bars(date(2020, 12, 1), 95) + _bars(date(2021, 3, 6), 300, volume=0)
    verdict = identity.series_verdict(bars, date(2021, 1, 10), date(2021, 2, 20), span)
    assert verdict["verdict"] == identity.PADDED
    assert (verdict["last_traded"], verdict["padded_bars"]) == (date(2021, 3, 5), 300)


def test_no_traded_bar_while_it_was_a_member_is_not_its_series():
    span = identity.listed_span("0000000003", HISTORY)
    verdict = identity.series_verdict(_bars(date(2021, 4, 1), 20), date(2021, 1, 10), date(2021, 2, 20), span)
    assert verdict["verdict"] == identity.NOT_COVERED


# --- the part of a series that is the company's own ----------------------------

def _frame(pairs):
    import pandas as pd
    return pd.DataFrame({"close": 10.0, "volume": [v for _, v in pairs]}, index=[d for d, _ in pairs])


def test_own_bars_end_at_the_last_trade_and_drop_what_is_someone_elses():
    span = identity.listed_span("0000000001", HISTORY)            # listed to 1 Mar; first copy without it 1 Apr 2021
    # its own bars, then padding, then another holder of the ticker trading in May
    frame = _frame(_bars(date(2020, 12, 1), 95) + _bars(date(2021, 3, 6), 40, volume=0) + _bars(date(2021, 5, 1), 30))
    own = identity.own_bars(frame, span)
    assert (own.index[0], own.index[-1], len(own)) == (date(2020, 12, 1), date(2021, 3, 5), 95)


def test_own_bars_stop_before_the_day_the_company_is_known_to_have_left():
    span = identity.listed_span("0000000003", HISTORY)            # still on the newest copy: no end known from SEC
    frame = _frame(_bars(date(2020, 12, 1), 200))
    own = identity.own_bars(frame, span, left_on=date(2021, 2, 10))
    assert own.index[-1] == date(2021, 2, 9)


def test_padded_bars_never_count_as_trading_in_the_verdict():
    span = identity.listed_span("0000000001", HISTORY)
    bars = _bars(date(2020, 12, 1), 95) + _bars(date(2021, 3, 6), 300, volume=0)
    verdict = identity.series_verdict(bars, date(2021, 1, 10), date(2021, 2, 20), span)
    assert verdict["last_traded"] == date(2021, 3, 5) and verdict["traded_after_listing"] == 0
