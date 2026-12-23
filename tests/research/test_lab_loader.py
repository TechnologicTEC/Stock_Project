"""
The loader (plan task 2.14, first half): for one name in one month, what the
engine's own scoring code is handed. The company's filings, the name's own
split-adjusted closes with the price-series door applied, its splits for the
market-cap correction, and its sector profile.

Two things it must never do: hand over a bar, a filing or a split dated after
the day the month is scored on; and read a price change across a cut (the owner, 7
Dec 2026: "A cut is a day ruled no return across, or a join that is not one
share for one").
"""
from __future__ import annotations

from datetime import date

import pandas as pd
import pytest

from research.lab import loader, prices
from tests.research.test_lab_prices import BEFORE_MAY, FROM_MAY, _day, _files, _three_files


def _closes(pairs) -> pd.Series:
    return pd.Series([value for _, value in pairs], index=[_day(day) for day, _ in pairs], dtype="float64")


def _stretch(pairs, ends="end of the bars", link=None) -> dict:
    return {"closes": _closes(pairs), "ends": ends, "link": link, "piece": "first", "why": ""}


# --- nothing dated after the as-of day ---------------------------------------------------------

def test_no_bar_after_the_as_of_day_is_handed_over():
    closes = _closes([("2023-01-03", 10.0), ("2023-01-04", 11.0), ("2023-01-05", 12.0)])

    got = loader.upto(closes, _day("2023-01-04"))

    assert list(got.index) == [_day("2023-01-03"), _day("2023-01-04")]
    assert list(closes.index)[-1] == _day("2023-01-05")                 # what is handed in is not changed


def test_no_filing_after_the_as_of_day_is_handed_over_and_every_series_keeps_its_place():
    pit = {"revenue": [{"end": "2022-09-30", "filed": "2022-11-01", "value": 1.0}, {"end": "2022-12-31", "filed": "2023-02-10", "value": 2.0}],
           "shares": [{"end": "2022-12-31", "filed": "2023-02-10", "value": 5.0}]}

    got = loader.filed_by(pit, _day("2023-01-31"))

    assert got == {"revenue": [{"end": "2022-09-30", "filed": "2022-11-01", "value": 1.0}], "shares": []}
    # "shares" stays, empty: the engine tells a company with no filings at all ({}: not scored) from one
    # with nothing filed YET (scored on what there is). Dropping the key would turn one into the other.
    assert len(pit["revenue"]) == 2


def test_a_filing_made_on_the_as_of_day_itself_is_handed_over():
    pit = {"shares": [{"end": "2022-12-31", "filed": "2023-01-31", "value": 5.0}]}

    assert loader.filed_by(pit, _day("2023-01-31")) == pit


def test_a_company_with_no_filings_at_all_stays_that_way():
    assert loader.filed_by({}, _day("2023-01-31")) == {}


# --- the bars since the last cut ---------------------------------------------------------------

def test_a_plain_name_hands_over_its_bars_up_to_the_day():
    name = [_stretch([("2023-01-03", 10.0), ("2023-01-04", 11.0), ("2023-01-05", 12.0)])]

    closes, how = loader.segment_closes(name, _day("2023-01-04"))

    assert list(closes) == [10.0, 11.0] and how["cut_before"] is None


def test_after_a_cut_only_the_bars_since_the_cut_are_handed_over():
    # Ingersoll Rand, March 2020: a merger's exchange ratio. No return crosses the day, so no price change
    # across it may be read either.
    name = [_stretch([("2020-02-27", 34.0), ("2020-02-28", 33.0)], ends="no return across"),
            _stretch([("2020-03-02", 31.0), ("2020-03-03", 30.0)])]

    closes, how = loader.segment_closes(name, _day("2020-03-03"))

    assert list(closes.index) == [_day("2020-03-02"), _day("2020-03-03")]
    assert how["cut_before"] == "no return across"


def test_before_the_cut_the_earlier_bars_are_the_names():
    name = [_stretch([("2020-02-27", 34.0), ("2020-02-28", 33.0)], ends="no return across"),
            _stretch([("2020-03-02", 31.0), ("2020-03-03", 30.0)])]

    closes, how = loader.segment_closes(name, _day("2020-02-28"))

    assert list(closes) == [34.0, 33.0] and how["cut_before"] is None


def test_stretches_joined_as_the_same_shares_are_handed_over_on_one_base():
    # The earlier file sits on half the later file's base. The link is the return across the join
    # (research.lab.returns.link_across), here 45.0 / 44.5 inside the earlier file.
    name = [_stretch([("2017-11-15", 44.0), ("2017-11-16", 44.5)], ends="joins the next", link=45.0 / 44.5),
            _stretch([("2017-11-17", 90.0), ("2017-11-20", 91.0)])]

    closes, how = loader.segment_closes(name, _day("2017-11-20"))

    assert list(closes) == pytest.approx([88.0, 89.0, 90.0, 91.0])
    assert how["stretches_joined"] == 2


def test_a_join_is_put_on_one_base_by_its_link_never_by_comparing_two_files_levels():
    # "Shown by a filing": the raw close carried across, 100 to 101. The two files' adjusted levels (50 and
    # 200) say nothing about the move.
    name = [_stretch([("2018-10-29", 49.0), ("2018-10-30", 50.0)], ends="joins the next", link=1.01),
            _stretch([("2018-10-31", 200.0)])]

    closes, _ = loader.segment_closes(name, _day("2018-10-31"))

    assert list(closes) == pytest.approx([49.0 * 200.0 / 50.5, 200.0 / 1.01, 200.0])


def test_bars_before_a_gap_or_before_another_companys_bars_are_not_handed_over():
    name = [_stretch([("2020-06-25", 10.0), ("2020-06-26", 11.0)], ends="gone"), _stretch([("2021-02-10", 44.0)])]

    closes, how = loader.segment_closes(name, _day("2021-02-10"))

    assert list(closes) == [44.0] and how["cut_before"] == "gone"


def test_inside_a_gap_the_bars_before_it_are_still_the_names_latest():
    name = [_stretch([("2020-06-25", 10.0), ("2020-06-26", 11.0)], ends="gone"), _stretch([("2021-02-10", 44.0)])]

    closes, _ = loader.segment_closes(name, _day("2020-09-30"))

    assert list(closes) == [10.0, 11.0]                # stale, and the engine's own look-back says so


def test_a_name_with_no_bar_by_the_day_hands_over_none():
    name = [_stretch([("2023-01-03", 10.0)])]

    closes, how = loader.segment_closes(name, _day("2022-12-30"))

    assert closes.empty and how["cut_before"] is None
    assert loader.segment_closes([], _day("2022-12-30"))[0].empty


# --- one name in one month -----------------------------------------------------------------------

def _hand(**changes):
    given = dict(key="AAA", ticker="AAA", as_of=_day("2023-01-04"), cik="0000000001",
                 pit={"shares": [{"end": "2022-09-30", "filed": "2022-11-01", "value": 5.0},
                                 {"end": "2022-12-31", "filed": "2023-02-10", "value": 6.0}]},
                 closes=_closes([("2023-01-03", 10.0), ("2023-01-04", 11.0), ("2023-01-05", 12.0)]),
                 raw={_day("2023-01-03"): 20.0, _day("2023-01-04"): 22.0, _day("2023-01-05"): 24.0},
                 splits=[(_day("2022-06-01"), 2.0), (_day("2023-01-05"), 2.0)], profile=("Utilities", "Electric", "Aaa"))
    given.update(changes)
    return loader.hand_over(**given)


def test_what_is_handed_over_stops_at_the_as_of_day_in_every_part():
    got = _hand()

    assert list(got.prices.index) == [_day("2023-01-03"), _day("2023-01-04")] and list(got.prices["close"]) == [10.0, 11.0]
    assert got.pit == {"shares": [{"end": "2022-09-30", "filed": "2022-11-01", "value": 5.0}]}
    assert got.splits == ((_day("2022-06-01"), 2.0),)
    assert got.raw_close == 22.0                       # the close as traded on the newest bar handed over
    assert (got.key, got.cik, got.profile) == ("AAA", "0000000001", ("Utilities", "Electric", "Aaa"))


def test_a_frame_of_bars_is_cut_the_same_way_and_keeps_its_columns():
    days = [_day("2023-01-03"), _day("2023-01-04"), _day("2023-01-05")]
    frame = pd.DataFrame({"open": [1.0, 2.0, 3.0], "close": [10.0, 11.0, 12.0], "volume": [5, 5, 5]}, index=days)

    got = _hand(closes=frame)

    assert list(got.prices.columns) == ["open", "close", "volume"] and list(got.prices["close"]) == [10.0, 11.0]


def test_a_name_with_no_bars_is_handed_over_with_an_empty_frame_and_no_close():
    got = _hand(closes=pd.Series(dtype="float64"), raw={})

    assert got.prices.empty and "close" in got.prices.columns and got.raw_close is None


def test_the_check_refuses_anything_dated_after_the_day():
    good = _hand()
    loader.check_nothing_after(good)                   # passes

    import dataclasses

    late_bar = dataclasses.replace(good, prices=pd.DataFrame({"close": [1.0]}, index=[_day("2023-01-05")]))
    late_filing = dataclasses.replace(good, pit={"shares": [{"end": "2022-12-31", "filed": "2023-02-10", "value": 6.0}]})
    late_split = dataclasses.replace(good, splits=((_day("2023-01-05"), 2.0),))
    for bad, what in ((late_bar, "bar"), (late_filing, "filing"), (late_split, "split")):
        with pytest.raises(loader.HandedOverLate, match=what):
            loader.check_nothing_after(bad)


# --- the lab's own files -------------------------------------------------------------------------

FACTS = {"0000000001": {"cik": 1, "entityName": "Community Health", "facts": {"us-gaap": {"CommonStockSharesOutstanding": {"units": {"shares": [
    {"end": "2015-12-31", "filed": "2016-02-20", "val": 113000000.0, "form": "10-K", "fy": 2015, "fp": "FY"},
    {"end": "2016-03-31", "filed": "2016-05-04", "val": 113500000.0, "form": "10-Q", "fy": 2016, "fp": "Q1"}]}}}}}}


def _lab(tmp_path, *, fixes="", factors=None, pieces="") -> loader.Lab:
    return loader.Lab(_files(tmp_path, fixes=fixes, factors=factors, pieces=pieces), today={"CYH": "0000000001"}, earlier={}, carried=set(),
                      facts_of=lambda cik: FACTS.get(cik), profile_of=lambda key, cik: ("Healthcare Services", "Hospitals", "Community Health"))


def test_the_lab_hands_the_engine_split_adjusted_closes_through_the_price_door(tmp_path):
    # Community Health's spin-off of 2 May 2016, listed as a one-for-four split. Scored on 6 May the engine
    # must see 20 x 0.8 = 16 before the day, not 80: there was no fall of three quarters.
    _three_files(tmp_path / "first", "CYH", [(d, 20.0, 80.0, 76.0) for d in BEFORE_MAY] + [(d, 15.0, 15.0, 14.25) for d in FROM_MAY])
    lab = _lab(tmp_path, fixes="CYH,2016-05-02,0.25,none,spin-off factor,spin-off\n", factors=[("CYH", "2016-05-02", 0.8)])

    got = lab.name("CYH", _day("2016-05-05"), _day("2016-05-06"))

    assert list(got.prices["close"]) == pytest.approx([16.0] * 5 + [15.0] * 4)
    assert got.raw_close == 15.0
    assert got.splits == ()                            # a spin-off scales no share count
    assert got.cik == "0000000001" and got.profile[0] == "Healthcare Services"
    assert [fact["filed"] for fact in got.pit["shares"]] == ["2016-02-20", "2016-05-04"]
    loader.check_nothing_after(got)


def test_the_lab_hands_over_only_what_was_filed_and_traded_by_the_day(tmp_path):
    _three_files(tmp_path / "first", "CYH", [(d, 20.0, 20.0, 19.0) for d in BEFORE_MAY] + [(d, 15.0, 15.0, 14.25) for d in FROM_MAY])
    lab = _lab(tmp_path)

    got = lab.name("CYH", _day("2016-04-29"), _day("2016-05-02"))

    assert got.prices.index[-1] == _day("2016-04-29") and len(got.prices) == 5
    assert [fact["filed"] for fact in got.pit["shares"]] == ["2016-02-20"]
    assert got.raw_close == 20.0


def test_the_lab_hands_over_only_the_bars_since_the_last_cut(tmp_path):
    _three_files(tmp_path / "first", "CYH", [(d, 30.0, 34.0, 34.0) for d in BEFORE_MAY] + [(d, 31.0, 31.0, 31.0) for d in FROM_MAY])
    lab = _lab(tmp_path, fixes="CYH,2016-05-02,0.8824,none,no return across,a merger's exchange ratio; not one for one\n")

    got = lab.name("CYH", _day("2016-05-05"), _day("2016-05-06"))

    assert list(got.prices.index) == [_day(d) for d in FROM_MAY[:4]]
    assert got.notes["cut_before"] == "no return across"


def test_a_key_with_no_company_number_is_handed_over_with_no_filings(tmp_path):
    _three_files(tmp_path / "first", "BKH", [(d, 20.0, 20.0, 19.0) for d in BEFORE_MAY])
    lab = _lab(tmp_path)

    got = lab.name("BKH", _day("2016-04-29"), _day("2016-05-02"))

    assert got.cik is None and got.pit == {} and len(got.prices) == 5


def test_a_key_with_no_price_file_is_handed_over_with_no_bars(tmp_path):
    lab = _lab(tmp_path)

    got = lab.name("CYH", _day("2016-04-29"), _day("2016-05-02"))

    assert got.prices.empty and got.raw_close is None and got.pit["shares"]


# --- Phase 0's own inputs, plain and corrected (the owner, 7 Dec 2026) -----------------------------------

def _shares(*facts) -> dict:
    return {"facts": {"us-gaap": {"CommonStockSharesOutstanding": {"units": {"shares": [
        {"end": end, "filed": filed, "val": value, "form": "10-Q", "fy": 2022, "fp": "Q1"} for end, filed, value in facts]}}}}}


def _phase0(corrected: bool, **changes) -> loader.Phase0:
    days = [_day(d) for d in ("2022-01-03", "2022-01-04", "2022-01-05", "2022-01-06", "2022-01-07", "2022-01-10",
                              "2022-01-11", "2022-01-12", "2022-01-13", "2022-01-14", "2022-01-18", "2022-01-19")]
    raw = pd.Series([40.0] * 6 + [10.0] * 6, index=days)                      # a listed factor of 0.25 on 11 January
    split = pd.Series([160.0] * 6 + [10.0] * 6, index=days)
    bars = pd.DataFrame({"close": list(split), "volume": [5.0] * 12}, index=days)
    given = dict(corrected=corrected, today={"XOM": "0000000002"},
                 earlier={"XOM": [{"key": "XOM", "cik": "0000000001", "first_day": "2016-01-04", "last_day": "2022-01-31"}]},
                 carried=set(), fixes={"XOM": [{"day": _day("2022-01-11"), "count_scaling": None, "price_series": "spin-off factor",
                                               "list_factor": 0.25, "why": "spin-off"}]},
                 facts_of=lambda cik: {"0000000001": _shares(("2021-09-30", "2021-11-01", 100.0)),
                                       "0000000002": _shares(("2022-03-31", "2022-05-01", 200.0))}.get(cik),
                 bars_of=lambda key: bars, raw_and_split_of=lambda key: (raw, split),
                 profile_of=lambda key, cik: ("Energy", "Oil & Gas", "Exxon"))
    given.update(changes)
    return loader.Phase0(**given)


def test_phase_0s_own_inputs_are_the_number_it_held_and_its_split_list_as_it_stands():
    got = _phase0(corrected=False).name("XOM", _day("2022-01-19"), _day("2022-01-20"))

    assert got.cik == "0000000002" and got.pit["shares"] == []          # the later company: nothing filed yet
    assert got.splits == ((_day("2022-01-11"), pytest.approx(0.25)),)   # the listed factor, as Phase 0 read it
    assert list(got.prices["close"]) == [160.0] * 6 + [10.0] * 6 and got.raw_close == 10.0
    assert got.profile[0] == "Energy"


def test_the_corrected_inputs_use_the_company_the_key_was_and_the_split_list_fix():
    got = _phase0(corrected=True).name("XOM", _day("2022-01-19"), _day("2022-01-20"))

    assert got.cik == "0000000001" and [fact["value"] for fact in got.pit["shares"]] == [100.0]
    assert got.splits == ()                                             # a spin-off's factor scales no share count
    assert list(got.prices["close"]) == [160.0] * 6 + [10.0] * 6        # the prices are Phase 0's either way


def test_a_fix_dated_before_phase_0s_list_begins_is_passed_over():
    fixes = {"XOM": [{"day": _day("2021-06-01"), "count_scaling": None, "price_series": "as is", "list_factor": 1.3, "why": "spin-off"}]}

    got = _phase0(corrected=True, fixes=fixes).name("XOM", _day("2022-01-19"), _day("2022-01-20"))

    assert got.splits == ((_day("2022-01-11"), pytest.approx(0.25)),)


def test_a_name_phase_0_held_no_number_or_no_facts_for_has_no_filings():
    no_number = _phase0(corrected=False, today={}).name("XOM", _day("2022-01-19"), _day("2022-01-20"))
    no_facts = _phase0(corrected=False, facts_of=lambda cik: None).name("XOM", _day("2022-01-19"), _day("2022-01-20"))

    assert (no_number.cik, no_number.pit) == (None, {}) and no_facts.pit == {}


def test_nothing_after_the_day_is_handed_over_from_phase_0s_inputs_either():
    got = _phase0(corrected=False).name("XOM", _day("2022-01-07"), _day("2022-01-10"))

    assert got.prices.index[-1] == _day("2022-01-07") and got.splits == () and got.raw_close == 40.0


# --- what the monthly validation job gets, for gate check P1-G1 (the owner, 8 Dec 2026) -----------------------
#
# "The third source hands over Gate 2b's inputs as they are: that is what the job's own fetch gets by today's
# ticker. The identity cut belongs to the corrected runs, not to this reproduction." And: "Q and SKYD: no
# trim, test only. The test fails if the inputs ever hold a bar before 3 November 2025 (Q) or 7 August 2025
# (SKYD)."

def _stored(days_and_closes) -> pd.DataFrame:
    """Bars as the engine's store lays them out: indexed by day, open/high/low/close/volume."""
    days = [_day(day) for day, _ in days_and_closes]
    closes = [close for _, close in days_and_closes]
    return pd.DataFrame({"open": closes, "high": closes, "low": closes, "close": closes, "volume": [1000] * len(days)}, index=days)


# SW as production and Gate 2b's inputs hold it: WestRock's bars to 5 July 2024, then Smurfit Westrock's.
SW_BARS = [("2024-07-03", 51.0), ("2024-07-05", 51.51), ("2024-07-08", 46.22), ("2024-07-09", 46.5), ("2024-07-10", 47.0)]


def _platform(bars: dict, **changes) -> loader.Platform:
    given = dict(bars_of=lambda ticker: _stored(bars.get(ticker, [])) if bars.get(ticker) else pd.DataFrame(columns=loader.EMPTY_COLUMNS),
                 cik_of={"SW": "0000000001", "Q": "0000000001", "SKYD": "0000000001"},
                 facts_of=lambda cik: FACTS.get(cik),
                 profile_of=lambda ticker: ("Materials", "Packaging", "Smurfit Westrock"))
    given.update(changes)
    return loader.Platform(**given)


def test_the_platform_source_hands_over_the_stored_bars_as_they_are_another_companys_included():
    got = _platform({"SW": SW_BARS}).name("SW", _day("2024-07-09"), _day("2024-07-10"))

    # no identity cut and no price door: WestRock's bars and the step from 51.51 to 46.22 are handed over,
    # because that is what the monthly job scores
    assert list(got.prices.index) == [_day(day) for day, _ in SW_BARS[:4]]
    assert list(got.prices["close"]) == [51.0, 51.51, 46.22, 46.5]
    assert list(got.prices.columns) == ["open", "high", "low", "close", "volume"]          # the engine's own frame
    assert (got.key, got.ticker, got.cik, got.profile[0]) == ("SW", "SW", "0000000001", "Materials")
    loader.check_nothing_after(got)


def test_the_platform_source_hands_over_nothing_for_a_market_cap_correction():
    got = _platform({"SW": SW_BARS}).name("SW", _day("2024-07-09"), _day("2024-07-10"))

    assert got.splits == () and got.raw_close is None           # the engine's market cap, as the job computes it


def test_the_platform_sources_filings_are_those_of_todays_ticker_cut_at_the_day():
    source = _platform({"SW": SW_BARS}, facts_of=lambda cik: FACTS.get(cik))

    assert [fact["filed"] for fact in source.name("SW", _day("2024-07-09"), _day("2024-07-10")).pit["shares"]] == ["2016-02-20", "2016-05-04"]
    assert [fact["filed"] for fact in _platform({"SW": SW_BARS}).name("SW", _day("2016-03-01"), _day("2016-03-02")).pit["shares"]] == ["2016-02-20"]


def test_a_ticker_with_no_company_number_or_no_facts_file_has_no_filings_as_in_gate_2b():
    no_number = _platform({"SW": SW_BARS}, cik_of={}).name("SW", _day("2024-07-09"), _day("2024-07-10"))
    no_facts = _platform({"SW": SW_BARS}, facts_of=lambda cik: None).name("SW", _day("2024-07-09"), _day("2024-07-10"))

    assert (no_number.cik, no_number.pit) == (None, {}) and no_facts.pit == {}
    assert len(no_number.prices) == 4                           # it keeps its bars: the engine then leaves it unscored, and it is counted


def test_a_ticker_with_no_stored_bars_is_handed_over_with_an_empty_frame():
    got = _platform({}).name("SW", _day("2024-07-09"), _day("2024-07-10"))

    assert got.prices.empty and "close" in got.prices.columns


def test_the_platform_source_reads_a_tickers_bars_once():
    asked = []

    def bars_of(ticker):
        asked.append(ticker)
        return _stored(SW_BARS)

    source = _platform({}, bars_of=bars_of)
    source.name("SW", _day("2024-07-08"), _day("2024-07-09"))
    source.name("SW", _day("2024-07-09"), _day("2024-07-10"))

    assert asked == ["SW"]


def test_the_whole_stored_frame_of_a_ticker_is_there_for_the_price_only_return():
    source = _platform({"SW": SW_BARS})

    assert list(source.bars("SW").index) == [_day(day) for day, _ in SW_BARS]          # past the scoring day too: the return needs it


@pytest.mark.parametrize("ticker, first_day, day_before", [("Q", "2025-11-03", "2025-10-31"), ("SKYD", "2025-08-07", "2025-08-06")])
def test_an_earlier_bar_of_q_or_skyd_stops_the_reproduction_it_is_not_trimmed(ticker, first_day, day_before):
    fine = _platform({ticker: [(first_day, 10.0), ("2026-01-05", 11.0)]})
    assert len(fine.name(ticker, _day("2026-01-05"), _day("2026-01-06")).prices) == 2

    changed = _platform({ticker: [(day_before, 9.0), (first_day, 10.0), ("2026-01-05", 11.0)]})
    with pytest.raises(loader.InputsChanged, match=f"{ticker}.*{day_before}"):
        changed.name(ticker, _day("2026-01-05"), _day("2026-01-06"))
    with pytest.raises(loader.InputsChanged):
        changed.bars(ticker)


def test_the_two_first_days_are_the_ones_production_was_read_to_hold():
    import json
    from pathlib import Path

    read = json.loads((Path(__file__).resolve().parents[2] / "research" / "workstreams" / "phase-1" / "results" / "prod_bars_read.json")
                      .read_text(encoding="utf-8"))["each"]

    assert loader.NO_BAR_BEFORE == {"Q": _day(read["Q"]["by_source"]["alpaca"]["first_day"]),
                                    "SKYD": _day(read["SKYD"]["by_source"]["alpaca"]["first_day"])}
    assert loader.NO_BAR_BEFORE == {"Q": _day("2025-11-03"), "SKYD": _day("2025-08-07")}


def test_stored_bars_are_read_from_the_store_under_alpaca_and_nothing_is_fetched(monkeypatch):
    from engine import cache, price_history

    asked = []

    def read(ticker, source, lo, hi):
        asked.append((ticker, source, lo, hi))
        return [{"date": _day("2024-07-08"), "open": 46.0, "high": 47.0, "low": 45.0, "close": 46.22, "volume": 5},
                {"date": _day("2024-07-05"), "open": 51.0, "high": 52.0, "low": 50.0, "close": 51.51, "volume": 7}]

    def fetch(*args, **kwargs):
        raise AssertionError("the store's reader asked the engine to fetch")

    monkeypatch.setattr(cache, "get_price_history", read)
    monkeypatch.setattr(price_history, "ensure_cached", fetch)
    monkeypatch.setattr(price_history, "get_history_df", fetch)

    got = loader.stored_bars("SW", _day("2020-12-15"), _day("2026-11-30"))

    assert asked == [("SW", "alpaca", _day("2020-12-15"), _day("2026-11-30"))]
    assert list(got.index) == [_day("2024-07-05"), _day("2024-07-08")] and list(got["close"]) == [51.51, 46.22]


def test_stored_bars_of_a_ticker_the_store_does_not_hold_are_the_engines_empty_frame(monkeypatch):
    from engine import cache

    monkeypatch.setattr(cache, "get_price_history", lambda *args: [])

    got = loader.stored_bars("NOPE", _day("2020-12-15"), _day("2026-11-30"))

    assert got.empty and list(got.columns) == ["open", "high", "low", "close", "volume"]
