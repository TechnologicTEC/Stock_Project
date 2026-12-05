"""
A fetch is checked against the rows already stored, and holes inside the stored
history are filled.

Measured in production's price_cache on 2 Dec 2026:

  SNDK  169 rows at 8x the right price. It split 8-for-1 on 20 Nov 2026. The
        nightly job re-reads 400 days, so every row older than that kept its
        pre-split price and the series fell 87.5% in one day.
  DD    164 rows at 1/3 of the right price, KLAC 5 rows at 10x. One weekly
        fetch each (29 Nov, 15 Nov) came back from Alpaca unadjusted and was
        written straight over good rows.
  KO, MSFT (330 trading days each), PLTR, VEEV (203 each) missing inside their
        history: left by old short-window fetches, and never noticed because
        ensure_cached only looked at the oldest and the newest stored day.

The network is mocked at the yfinance client, like the rest of the suite. The
fake source answers for exactly the range it is asked for.
"""
from datetime import date, datetime, timedelta
from unittest.mock import patch

from engine import cache, price_history

YF = "engine.price_history.yfinance_client.get_historical_ohlcv"


def _weekdays(start, end):
    out, d = [], start
    while d <= end:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def _source(price, *, closed=()):
    calls = []

    def fetch(ticker, start, stop):
        calls.append((start, stop))
        return [{"date": d, "open": price(d), "high": price(d), "low": price(d),
                 "close": price(d), "volume": 1}
                for d in _weekdays(start, stop) if d not in closed]

    fetch.calls = calls
    return fetch


def _stored(ticker, start, end):
    return {h["date"]: h["close"] for h in cache.get_price_history(ticker, "yfinance", start, end)}


# --------------------------------------------------------------------------
# Rows at a multiple of the right price: a split since they were stored.
# --------------------------------------------------------------------------

def test_a_split_reaches_the_rows_outside_the_refresh_window():
    """SNDK: after a split the source reports every past price on the new
    basis. The rows older than the window being refreshed must follow."""
    with patch(YF, side_effect=_source(lambda d: 80.0)):
        price_history.refresh("SNDK", date(2024, 1, 2), date(2024, 12, 31))
    with patch(YF, side_effect=_source(lambda d: 10.0)):          # 8-for-1 since
        price_history.refresh("SNDK", date(2024, 10, 1), date(2025, 1, 10))

    closes = _stored("SNDK", date(2024, 1, 2), date(2025, 1, 10))
    assert set(closes.values()) == {10.0}
    assert min(closes) == date(2024, 1, 2) and max(closes) == date(2025, 1, 10)


def test_an_older_window_fetched_after_a_split_does_not_leave_two_price_bases():
    """The same split, met by a request for OLDER history instead."""
    with patch(YF, side_effect=_source(lambda d: 80.0)):
        price_history.refresh("SNDK", date(2024, 6, 3), date(2024, 12, 31))
    with patch(YF, side_effect=_source(lambda d: 10.0)):
        price_history.ensure_cached("SNDK", date(2024, 1, 2), date(2024, 12, 31))

    closes = _stored("SNDK", date(2024, 1, 2), date(2024, 12, 31))
    assert set(closes.values()) == {10.0}
    assert min(closes) == date(2024, 1, 2)


# --------------------------------------------------------------------------
# Rows at a fraction (or multiple) of the right price: an unadjusted fetch.
# --------------------------------------------------------------------------

def test_a_fetch_that_comes_back_unadjusted_is_not_written_over_good_rows():
    """KLAC and DD: the source answered with unadjusted prices for one fetch.
    The stored rows did not have that 90% one-day fall; the fetch does. Keep
    the stored rows, save nothing, and say so."""
    split = date(2024, 6, 12)
    with patch(YF, side_effect=_source(lambda d: 100.0)):
        price_history.refresh("KLAC", date(2024, 1, 2), date(2024, 11, 8))
    with patch(YF, side_effect=_source(lambda d: 1000.0 if d < split else 100.0)):
        saved = price_history.refresh("KLAC", date(2024, 1, 8), date(2024, 11, 15))

    assert saved == 0
    closes = _stored("KLAC", date(2024, 1, 2), date(2024, 11, 15))
    assert set(closes.values()) == {100.0}
    assert max(closes) == date(2024, 11, 8)            # nothing from the bad fetch
    conflict = price_history.conflict("KLAC", "yfinance")
    assert conflict and "KLAC" in conflict["message"]

    # The next fetch is fine again: it is saved, and the flag goes.
    with patch(YF, side_effect=_source(lambda d: 100.0)):
        assert price_history.refresh("KLAC", date(2024, 1, 15), date(2024, 11, 22)) > 0
    assert max(_stored("KLAC", date(2024, 1, 2), date(2024, 11, 22))) == date(2024, 11, 22)
    assert price_history.conflict("KLAC", "yfinance") is None


def test_a_clean_fetch_replaces_rows_that_were_stored_unadjusted():
    """The other way round: the STORED rows hold the artificial fall (a split
    the source had not applied when they were saved). A clean fetch wins."""
    split = date(2024, 6, 12)
    with patch(YF, side_effect=_source(lambda d: 1000.0 if d < split else 100.0)):
        price_history.refresh("KLAC", date(2024, 1, 2), date(2024, 11, 8))
    with patch(YF, side_effect=_source(lambda d: 100.0)):
        price_history.refresh("KLAC", date(2024, 3, 1), date(2024, 11, 15))

    assert set(_stored("KLAC", date(2024, 1, 2), date(2024, 11, 15)).values()) == {100.0}
    assert price_history.conflict("KLAC", "yfinance") is None


def test_a_real_crash_is_stored_as_it_is():
    """GL fell 53% in a day. The stored rows and the fetch both show it, so
    there is nothing to disagree about."""
    crash = date(2024, 4, 11)
    source = _source(lambda d: 100.0 if d < crash else 47.0)
    with patch(YF, side_effect=source):
        price_history.refresh("GL", date(2024, 1, 2), date(2024, 6, 28))
        assert price_history.refresh("GL", date(2024, 1, 8), date(2024, 7, 5)) > 0
    assert _stored("GL", date(2024, 7, 5), date(2024, 7, 5)) == {date(2024, 7, 5): 47.0}
    assert _stored("GL", date(2024, 4, 10), date(2024, 4, 10)) == {date(2024, 4, 10): 100.0}
    assert price_history.conflict("GL", "yfinance") is None


def test_todays_unfinished_bar_may_still_change():
    """A bar saved while its session was open is not final; the close that
    replaces it that evening is not a disagreement.

    "Today" is a fixed Wednesday and the clock is held on it. With the real
    date this test failed every Saturday and Sunday: the made-up source only
    has weekday bars, so on a weekend it had no bar for today to bring."""
    today = date(2026, 12, 2)
    clock = datetime(2026, 12, 2, 20, 0)          # 3pm in New York: the session is open
    start = today - timedelta(days=30)
    with patch("engine.cache._utcnow", return_value=clock):
        cache.save_price_bars("AAPL", "yfinance", _source(lambda d: 100.0)("AAPL", start, today))
        cache.save_price_bars("AAPL", "yfinance", [{"date": today, "open": 100.0, "high": 100.0,
                                                    "low": 100.0, "close": 100.0, "volume": 1}])
        with patch(YF, side_effect=_source(lambda d: 104.0 if d == today else 100.0)):
            price_history.refresh("AAPL", start, today)
    assert _stored("AAPL", today, today) == {today: 104.0}
    assert price_history.conflict("AAPL", "yfinance") is None


def test_a_bar_saved_two_days_before_is_final_and_a_different_close_is_held_back():
    """The other side of the same rule, on the same fixed Wednesday: once the
    clock is two days past the bar, the stored close is evidence, and a fetch
    that disagrees with it is not written over it."""
    day = date(2026, 12, 2)
    start = day - timedelta(days=30)
    with patch("engine.cache._utcnow", return_value=datetime(2026, 12, 2, 20, 0)):
        cache.save_price_bars("AAPL", "yfinance", _source(lambda d: 100.0)("AAPL", start, day))
    with patch("engine.cache._utcnow", return_value=datetime(2026, 12, 4, 20, 0)):
        cache.save_price_bars("AAPL", "yfinance", [{"date": day, "open": 100.0, "high": 100.0,
                                                    "low": 100.0, "close": 100.0, "volume": 1}])
        with patch(YF, side_effect=_source(lambda d: 104.0 if d == day else 100.0)):
            price_history.refresh("AAPL", start, day)
    assert _stored("AAPL", day, day) == {day: 100.0}
    assert price_history.conflict("AAPL", "yfinance") is not None


# --------------------------------------------------------------------------
# Missing days inside the stored history.
# --------------------------------------------------------------------------

def test_missing_days_inside_the_stored_history_are_fetched():
    """KO: islands of days with holes between them. The oldest and the newest
    stored day both look fine, so the holes were never fetched."""
    whole = _source(lambda d: 60.0)
    for a, b in ((date(2024, 1, 2), date(2024, 1, 12)), (date(2024, 1, 22), date(2024, 2, 2)),
                 (date(2024, 2, 12), date(2024, 3, 1))):
        cache.save_price_bars("KO", "yfinance", whole("KO", a, b))
    every_day = _weekdays(date(2024, 1, 2), date(2024, 3, 1))
    assert len(_stored("KO", date(2024, 1, 2), date(2024, 3, 1))) < len(every_day)

    with patch(YF, side_effect=whole):
        df = price_history.get_history_df("KO", date(2024, 1, 2), date(2024, 3, 1))

    assert set(df.index) == set(every_day)


def test_a_short_window_past_the_newest_row_leaves_a_hole_that_the_next_read_fills():
    """How the holes were made: a short look-up well after the newest stored
    day saves an island. The next read that spans the gap must close it."""
    whole = _source(lambda d: 60.0)
    cache.save_price_bars("KO", "yfinance", whole("KO", date(2024, 1, 2), date(2024, 1, 31)))
    with patch(YF, side_effect=whole):
        price_history.close_on_or_before("KO", date(2024, 6, 10))          # a 10-day window
        df = price_history.get_history_df("KO", date(2024, 1, 2), date(2024, 6, 10))

    assert set(df.index) == set(_weekdays(date(2024, 1, 2), date(2024, 6, 10)))


def test_a_hole_the_source_cannot_fill_is_asked_for_once():
    """A stock that really did not trade for a week has no bars to give."""
    halted = _weekdays(date(2024, 1, 15), date(2024, 1, 19))
    source = _source(lambda d: 60.0, closed=halted)
    cache.save_price_bars("HALT", "yfinance", source("HALT", date(2024, 1, 2), date(2024, 3, 1)))
    source.calls.clear()
    with patch(YF, side_effect=source):
        price_history.ensure_cached("HALT", date(2024, 1, 2), date(2024, 3, 1))
        price_history.ensure_cached("HALT", date(2024, 1, 2), date(2024, 3, 1))
    assert len(source.calls) == 1


def test_a_single_market_holiday_is_not_a_hole():
    """One missing weekday is a holiday (about 9 a year). Chasing each of them
    would hit the source on every page load."""
    source = _source(lambda d: 60.0, closed=[date(2024, 1, 15)])      # MLK day
    cache.save_price_bars("KO", "yfinance", source("KO", date(2024, 1, 2), date(2024, 3, 1)))
    source.calls.clear()
    with patch(YF, side_effect=source):
        price_history.ensure_cached("KO", date(2024, 1, 2), date(2024, 3, 1))
    assert source.calls == []
