"""
Prices for a past index member, asked for by the ticker it had at the time.

Measured against Alpaca on 2 Dec 2026 (daily bars, Nov 2020 to Nov 2026):
- "FB" with no as-of date returned 762 bars ending in 2026 at $43.86: Facebook's
  history joined to whatever uses the ticker now. With asof=2022-01-03 it
  returned Meta's full 1,525 bars.
- "FBHS" with no as-of date stopped at its rename (Dec 2022); with an as-of date
  it ran on to today under the new ticker.
- A delisted name (XLNX) returned the same bars either way, ending at its last
  trading day.
- The bars come back keyed by the symbol that was asked for.
- Asked as of a date AFTER the name stopped trading, Alpaca returns only the
  stretch under its last ticker: "DAY" (Ceridian, renamed from CDAY on 1 Feb
  2024, last trade 3 Feb 2026) gave 503 bars from 2024-02-01 with asof=2026-02-07
  and 1,427 bars from 2020 with asof=2026-01-08.

The fake below behaves that way: it resolves (symbol, asof) to a company, and
honours the adjustment and the date range of each request.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from types import SimpleNamespace

import pandas as pd

from research.lab0 import past_prices

LO, HI = date(2021, 1, 4), date(2021, 3, 31)
DAYS = list(pd.bdate_range(LO, HI).date)


def _bar(day, close):
    return SimpleNamespace(timestamp=datetime(day.year, day.month, day.day, 5, tzinfo=timezone.utc),
                           open=close, high=close, low=close, close=close, volume=1000)


class FakeAlpaca:
    """Companies by id; `owners` says who held a symbol from which date."""

    def __init__(self, series, owners):
        self.series, self.owners, self.requests = series, owners, []

    def get_stock_bars(self, req):
        self.requests.append(req)
        symbol = req.symbol_or_symbols
        asof = date.fromisoformat(req.asof) if req.asof else date.today()
        held = [(since, company) for since, company in self.owners.get(symbol, []) if since <= asof]
        if not held:
            return SimpleNamespace(data={})
        since, company = max(held)
        adjustment = getattr(req.adjustment, "value", req.adjustment)
        bars = [_bar(day, close) for day, close in self.series[company][adjustment]
                if req.start.date() <= day <= req.end.date()]
        if bars and asof > bars[-1].timestamp.date():      # asked after it stopped: last ticker's stretch only
            bars = [b for b in bars if b.timestamp.date() >= since]
        return SimpleNamespace(data={symbol: bars} if bars else {})


def _flat(days, close=50.0):
    return [(d, close) for d in days]


def test_the_request_names_the_as_of_date_and_asks_for_split_adjusted_daily_bars():
    client = FakeAlpaca({"meta": {"split": _flat(DAYS), "raw": _flat(DAYS)}}, {"FB": [(date(2012, 5, 18), "meta")]})

    frame, mode = past_prices.bars_as_of("FB", date(2021, 12, 1), LO, HI, client)

    req = client.requests[0]
    assert (req.asof, getattr(req.adjustment, "value", req.adjustment)) == ("2021-12-01", "split")
    assert mode == "split"
    assert list(frame.index) == DAYS and list(frame.columns) == ["open", "high", "low", "close", "volume"]
    assert frame["close"].iloc[0] == 50.0


def test_a_reused_ticker_returns_the_company_that_held_it_on_the_as_of_date():
    client = FakeAlpaca({"meta": {"split": _flat(DAYS, 300.0), "raw": _flat(DAYS, 300.0)},
                         "etf": {"split": _flat(DAYS, 43.0), "raw": _flat(DAYS, 43.0)}},
                        {"FB": [(date(2012, 5, 18), "meta"), (date(2025, 6, 1), "etf")]})

    frame, _ = past_prices.bars_as_of("FB", date(2021, 12, 1), LO, HI, client)

    assert set(frame["close"]) == {300.0}


def test_a_symbol_alpaca_does_not_know_gives_an_empty_frame_not_an_error():
    frame, mode = past_prices.bars_as_of("NOPE", date(2021, 12, 1), LO, HI, FakeAlpaca({}, {}))

    assert frame.empty and list(frame.columns) == ["open", "high", "low", "close", "volume"]
    assert mode == "split"


def test_a_cliff_that_only_the_split_adjusted_series_has_switches_to_raw_as_the_engine_does():
    # A reverse split offset by a spin-off (the engine's HON case): adjusted halves, raw is continuous.
    half = len(DAYS) // 2
    split = _flat(DAYS[:half], 200.0) + _flat(DAYS[half:], 100.0)
    client = FakeAlpaca({"hon": {"split": split, "raw": _flat(DAYS, 100.0)}}, {"HON": [(date(2000, 1, 1), "hon")]})

    frame, mode = past_prices.bars_as_of("HON", date(2021, 3, 1), LO, HI, client)

    assert mode == "raw" and set(frame["close"]) == {100.0}
    assert client.requests[1].asof == "2021-03-01"            # the second opinion asks as of the same date


def test_a_real_crash_looks_the_same_both_ways_and_stays_split_adjusted():
    half = len(DAYS) // 2
    crash = _flat(DAYS[:half], 100.0) + _flat(DAYS[half:], 40.0)
    client = FakeAlpaca({"x": {"split": crash, "raw": crash}}, {"X": [(date(2000, 1, 1), "x")]})

    _, mode = past_prices.bars_as_of("X", date(2021, 3, 1), LO, HI, client)

    assert mode == "split"


def test_the_window_never_reaches_into_the_last_few_minutes():
    # Alpaca's free plan refuses a window that reaches the last ~15 minutes (403).
    client = FakeAlpaca({"x": {"split": _flat(DAYS), "raw": _flat(DAYS)}}, {"X": [(date(2000, 1, 1), "x")]})

    past_prices.bars_as_of("X", date(2021, 3, 1), LO, date.today(), client)

    latest = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(minutes=15)
    assert client.requests[0].end.replace(tzinfo=None) <= latest


def test_bars_are_saved_once_and_read_back_identically(tmp_path):
    client = FakeAlpaca({"x": {"split": _flat(DAYS), "raw": _flat(DAYS)}}, {"X": [(date(2000, 1, 1), "x")]})
    fetch = lambda: past_prices.bars_as_of("X", date(2021, 3, 1), LO, HI, client)  # noqa: E731

    first, mode = past_prices.cached_bars("UA/UAA", tmp_path, fetch)
    again, mode_again = past_prices.cached_bars("UA/UAA", tmp_path, fetch)

    assert len(client.requests) == 1                          # the second read made no call
    assert mode == mode_again == "split"
    assert list(again.index) == list(first.index) == DAYS and again["close"].equals(first["close"])
    assert isinstance(again.index[0], date)


def test_an_empty_answer_is_remembered_too(tmp_path):
    client = FakeAlpaca({}, {})
    fetch = lambda: past_prices.bars_as_of("NOPE", date(2021, 3, 1), LO, HI, client)  # noqa: E731

    past_prices.cached_bars("NOPE", tmp_path, fetch)
    frame, _ = past_prices.cached_bars("NOPE", tmp_path, fetch)

    assert frame.empty and len(client.requests) == 1


def test_the_longest_answer_among_the_as_of_dates_is_kept():
    # DAY: renamed from CDAY on 15 Feb 2021 here, last bar 31 Mar 2021. Asked as of
    # 5 Apr (after it stopped) only the DAY stretch comes back; as of 20 Mar, all of it.
    client = FakeAlpaca({"dayforce": {"split": _flat(DAYS), "raw": _flat(DAYS)}},
                        {"CDAY": [(date(2018, 4, 26), "dayforce")], "DAY": [(date(2021, 2, 15), "dayforce")]})

    frame, mode, used = past_prices.longest_bars(
        "DAY", [date(2021, 4, 5), date(2021, 3, 20), date(2021, 2, 20)], LO, date(2021, 4, 30), client)

    assert list(frame.index) == DAYS and used == date(2021, 3, 20) and mode == "split"


def test_longest_bars_reports_no_as_of_date_when_nothing_came_back():
    frame, _, used = past_prices.longest_bars("NOPE", [date(2021, 3, 20)], LO, HI, FakeAlpaca({}, {}))

    assert frame.empty and used is None


# --- one adjustment, no second opinion: what the split check compares ---------

def test_plain_bars_returns_exactly_the_adjustment_asked_for():
    half = len(DAYS) // 2
    raw = _flat(DAYS[:half], 200.0) + _flat(DAYS[half:], 100.0)        # a 2-for-1 split: raw halves
    client = FakeAlpaca({"x": {"split": _flat(DAYS, 100.0), "raw": raw}}, {"X": [(date(2000, 1, 1), "x")]})

    raw_frame = past_prices.plain_bars("X", LO, HI, client, adjustment="raw")
    split_frame = past_prices.plain_bars("X", LO, HI, client, adjustment="split")

    assert raw_frame["close"].iloc[0] == 200.0 and raw_frame["close"].iloc[-1] == 100.0   # the cliff is kept
    assert set(split_frame["close"]) == {100.0}
    assert [getattr(r.adjustment, "value", r.adjustment) for r in client.requests] == ["raw", "split"]


def test_plain_bars_passes_an_as_of_date_only_when_given_one():
    client = FakeAlpaca({"meta": {"split": _flat(DAYS, 300.0), "raw": _flat(DAYS, 300.0)},
                         "etf": {"split": _flat(DAYS, 43.0), "raw": _flat(DAYS, 43.0)}},
                        {"FB": [(date(2012, 5, 18), "meta"), (date(2020, 6, 1), "etf")]})

    then = past_prices.plain_bars("FB", LO, HI, client, adjustment="raw", asof=date(2020, 1, 2))
    now = past_prices.plain_bars("FB", LO, HI, client, adjustment="raw")

    assert set(then["close"]) == {300.0} and set(now["close"]) == {43.0}
    assert client.requests[0].asof == "2020-01-02" and client.requests[1].asof is None


# --- does a past member's history cover the day it left? ----------------------
# Shapes measured on 2 Dec 2026 (results/delisted_price_test.json): a takeover's
# bars end a few days before the index removal (ROKU: last bar 6 Nov, removed 11
# Nov 2026); a failure's can run on for years off the exchange (SBNY).

def test_bars_that_span_the_removal_cover_it():
    cover = past_prices.bars_cover_exit
    assert cover("taken over or merged", date(2026, 11, 11), date(2020, 11, 2), date(2026, 11, 6)) == (True, "")
    assert cover("failed or delisted", date(2023, 3, 15), date(2020, 11, 2), date(2025, 3, 21)) == (True, "")


def test_missing_or_cut_short_bars_do_not_cover_it():
    cover = past_prices.bars_cover_exit
    assert cover("taken over or merged", date(2020, 10, 12), None, None) == (False, "no bars")
    ok, why = cover("taken over or merged", date(2020, 10, 12), date(2020, 10, 12), date(2026, 11, 30))
    assert not ok and "before it left" in why
    ok, why = cover("failed or delisted", date(2019, 1, 18), date(2016, 1, 4), date(2018, 12, 1))
    assert not ok and "48 days before" in why


def test_a_takeover_whose_bars_run_on_is_flagged_as_a_possible_other_company():
    ok, why = past_prices.bars_cover_exit("taken over or merged", date(2020, 7, 24), date(2016, 1, 4), date(2026, 11, 30))
    assert not ok and "another company" in why


def test_answers_asked_on_different_days_must_be_one_series():
    same = past_prices.same_series
    a = {"bars": 711, "first": "2017-12-05", "last": "2020-10-01"}
    assert same([a, dict(a)]) is True
    assert same([a, {"bars": 1196, "first": "2016-01-04", "last": "2020-10-01"}]) is False    # DLPH, 3 Dec 2026
    assert same([a]) is True
    assert same([]) is False


# --- a series ends at its last bar with volume ---------------------------------
# Measured 3 Dec 2026 in the saved files: after a company's last trade Alpaca can
# go on returning bars that repeat the last price with zero volume (IHS Markit:
# 25 Feb 2022 to Oct 2024; Signature Bank: 509 such bars).

def _volume_frame(volumes, start=date(2022, 2, 21)):
    days = [start + timedelta(days=i) for i in range(len(volumes))]
    return pd.DataFrame({"open": 1.0, "high": 1.0, "low": 1.0, "close": 108.61, "volume": volumes}, index=days)


def test_a_series_ends_at_its_last_bar_with_volume():
    frame = _volume_frame([500, 700, 0, 900, 39985553, 0, 0, 0])
    ended = past_prices.end_at_last_trade(frame)
    assert list(ended.index) == list(frame.index[:5])            # the three padded bars are gone
    assert ended["volume"].iloc[2] == 0                          # a day with no volume inside the series stays


def test_a_series_that_never_traded_is_empty_and_a_missing_volume_is_an_error():
    assert past_prices.end_at_last_trade(_volume_frame([0, 0, 0])).empty
    assert past_prices.end_at_last_trade(_volume_frame([None, float("nan"), 0])).empty
    assert past_prices.end_at_last_trade(_volume_frame([])).empty
    import pytest
    with pytest.raises(ValueError):
        past_prices.end_at_last_trade(pd.DataFrame({"close": [1.0]}, index=[date(2022, 2, 21)]))
