"""
Loading everything the rebuild needs for a list of current names, and saying
exactly which names came up short and why. The engine's own loader swallows
every failure (screener_validation.py:419-427), which is how a bad key or a
blocked source turns into a quietly smaller universe.
"""
from __future__ import annotations

from datetime import date

import pandas as pd

from research.lab0 import load

LO, HI = date(2024, 1, 1), date(2024, 12, 31)

FACTS = {"cik": 1, "entityName": "Example", "facts": {"us-gaap": {
    "CommonStockSharesOutstanding": {"units": {"shares": [
        {"end": "2024-03-31", "val": 5000.0, "form": "10-Q", "filed": "2024-05-02"}]}}}}}

PROFILES = [
    {"cache_key": "profile:AAA", "fetched_at": "2026-11-29T00:00:00",
     "value_json": '{"ticker": "AAA", "name": "Aaa Inc", "sector": "Software", "country": "US", '
                   '"market_cap": 1.0, "currency": "USD"}'},
    {"cache_key": "profile:NOCIK", "fetched_at": "2026-11-29T00:00:00",
     "value_json": '{"ticker": "NOCIK", "name": "No Cik Plc", "sector": "Banks", "country": "GB", '
                   '"market_cap": 1.0, "currency": "USD"}'},
    {"cache_key": "profile:BADSEC", "fetched_at": "2026-11-29T00:00:00",
     "value_json": '{"ticker": "BADSEC", "name": "Bad Sec Inc", "sector": "Banks", "country": "US", '
                   '"market_cap": 1.0, "currency": "USD"}'},
    {"cache_key": "profile:NOPX", "fetched_at": "2026-11-29T00:00:00",
     "value_json": '{"ticker": "NOPX", "name": "No Prices Inc", "sector": "Banks", "country": "US", '
                   '"market_cap": 1.0, "currency": "USD"}'},
]
CIKS = {"AAA": "0000000001", "BADSEC": "0000000002", "NOPX": "0000000003", "NOPROFILE": "0000000004"}


def _bars(ticker, lo, hi):
    if ticker == "NOPX":
        return pd.DataFrame(columns=["open", "high", "low", "close", "volume"])
    if ticker == "BADSEC":
        raise ConnectionError("alpaca timed out")
    days = list(pd.bdate_range(lo, hi).date)
    return pd.DataFrame({"close": [10.0] * len(days)}, index=days)


def _facts(cik):
    if cik == "0000000002":
        raise RuntimeError("404 Client Error")
    return FACTS


def _load(tmp_path, tickers):
    return load.current_names(tickers, LO, HI, cik_by_ticker=CIKS, profile_rows=PROFILES,
                              edgar_folder=tmp_path, fetch_facts=_facts, load_prices=_bars)


def test_a_complete_name_is_loaded_with_filings_prices_and_sector(tmp_path):
    names, report = _load(tmp_path, ["AAA"])

    aaa = names["AAA"]
    assert (aaa.key, aaa.ticker) == ("AAA", "AAA")
    assert aaa.pit["shares"] == [{"end": "2024-03-31", "filed": "2024-05-02", "value": 5000.0, "currency": None}]
    assert len(aaa.prices) == 262 and aaa.prices["close"].iloc[0] == 10.0
    assert aaa.profile == ("Technology / Software", "Software", "Aaa Inc")
    assert report == {"n_requested": 1, "n_loaded": 1, "no_cik": [], "facts_error": {},
                      "no_prices": [], "price_error": {}, "no_profile": []}


def test_every_shortfall_is_named_and_the_name_is_still_loaded_where_it_can_be(tmp_path):
    names, report = _load(tmp_path, ["AAA", "NOCIK", "BADSEC", "NOPX", "NOPROFILE"])

    assert report["no_cik"] == ["NOCIK"]
    assert report["facts_error"] == {"BADSEC": "RuntimeError: 404 Client Error"}
    assert report["price_error"] == {"BADSEC": "ConnectionError: alpaca timed out"}
    assert report["no_prices"] == ["NOPX"]
    assert report["no_profile"] == ["NOPROFILE"]
    assert (report["n_requested"], report["n_loaded"]) == (5, 4)

    assert names["NOCIK"].pit == {}                 # no filings: kept, and will be counted as such
    assert names["BADSEC"].pit == {} and names["BADSEC"].prices.empty
    assert names["NOPX"].prices.empty and names["NOPX"].prices is not None
    assert "NOPROFILE" not in names                 # never scored on a guessed sector


def test_ticker_case_and_spacing_are_normalised(tmp_path):
    names, report = _load(tmp_path, [" aaa "])

    assert list(names) == ["AAA"] and report["n_loaded"] == 1


# --- past index members: keyed by the panel key, filings by CIK ---------------

PAST = [
    {"key": "XLNX", "ticker": "XLNX", "cik": "0000000001", "asof": date(2021, 12, 1),
     "profile": ("Technology / Software", "Semiconductors", "Xilinx")},
    {"key": "HR@2022-07-21", "ticker": "HR", "cik": "0000000003", "asof": date(2022, 6, 1),
     "profile": ("Real Estate / REITs", "REIT", "Healthcare Realty Trust")},
    {"key": "NOCIK", "ticker": "NOCIK", "cik": None, "asof": date(2022, 6, 1),
     "profile": ("General", None, "No Cik Plc")},
    {"key": "BADSEC", "ticker": "BADSEC", "cik": "0000000002", "asof": date(2022, 6, 1),
     "profile": ("Banks / Financials", "Banks", "Bad Sec Inc")},
    {"key": "NOSECTOR", "ticker": "NOSECTOR", "cik": "0000000001", "asof": date(2022, 6, 1), "profile": None},
]


def _past_bars(spec):
    if spec["ticker"] == "HR":
        return pd.DataFrame(columns=["open", "high", "low", "close", "volume"])
    if spec["ticker"] == "BADSEC":
        raise ConnectionError("alpaca timed out")
    days = list(pd.bdate_range(LO, HI).date)
    return pd.DataFrame({"close": [10.0] * len(days)}, index=days)


def test_a_past_member_is_loaded_under_its_panel_key_with_filings_by_cik(tmp_path):
    names, report = load.past_names(PAST[:1], edgar_folder=tmp_path, fetch_facts=_facts, load_prices=_past_bars)

    xlnx = names["XLNX"]
    assert (xlnx.key, xlnx.ticker) == ("XLNX", "XLNX")
    assert xlnx.pit["shares"][0]["value"] == 5000.0
    assert xlnx.profile == ("Technology / Software", "Semiconductors", "Xilinx")
    assert (tmp_path / "CIK0000000001.json.gz").is_file()        # the filings were cached by CIK
    assert report == {"n_requested": 1, "n_loaded": 1, "no_cik": [], "facts_error": {},
                      "no_prices": [], "price_error": {}, "no_profile": []}


def test_past_member_shortfalls_are_named_by_panel_key(tmp_path):
    names, report = load.past_names(PAST, edgar_folder=tmp_path, fetch_facts=_facts, load_prices=_past_bars)

    assert report["no_cik"] == ["NOCIK"]
    assert report["facts_error"] == {"BADSEC": "RuntimeError: 404 Client Error"}
    assert report["price_error"] == {"BADSEC": "ConnectionError: alpaca timed out"}
    assert report["no_prices"] == ["HR@2022-07-21"]
    assert report["no_profile"] == ["NOSECTOR"]
    assert (report["n_requested"], report["n_loaded"]) == (5, 4)
    assert names["HR@2022-07-21"].ticker == "HR" and names["HR@2022-07-21"].prices.empty
    assert names["NOCIK"].pit == {} and "NOSECTOR" not in names
