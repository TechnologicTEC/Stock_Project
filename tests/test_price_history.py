"""
price_history.refresh() — the unconditional fetch used by the scheduled warm job
(scripts/warm_cache.py) and forced refreshes. Unlike ensure_cached, it must hit
the source every call (that's how the warm job pulls in the day's new bar).
Network is mocked at the yfinance client, matching the rest of the suite.
"""
from datetime import date
from unittest.mock import patch

from engine import cache, price_history


def _bars(*days):
    return [{"date": date(2026, 6, d), "open": 1.0, "high": 2.0, "low": 0.5,
             "close": float(d), "volume": 100} for d in days]


def test_refresh_fetches_and_caches(monkeypatch):
    monkeypatch.delenv("PRICE_HISTORY_PREFER_ALPACA", raising=False)  # keep yfinance first so the mock is used
    with patch("engine.price_history.yfinance_client.get_historical_ohlcv", return_value=_bars(1, 2, 3)) as fetch:
        n = price_history.refresh("aapl", date(2026, 6, 1), date(2026, 6, 3))

    assert n == 3 and fetch.called
    cached = {h["date"]: h["close"]
              for h in cache.get_price_history("AAPL", "yfinance", date(2026, 6, 1), date(2026, 6, 3))}
    assert cached == {date(2026, 6, 1): 1.0, date(2026, 6, 2): 2.0, date(2026, 6, 3): 3.0}


def test_refresh_is_unconditional_unlike_ensure_cached(monkeypatch):
    monkeypatch.delenv("PRICE_HISTORY_PREFER_ALPACA", raising=False)
    with patch("engine.price_history.yfinance_client.get_historical_ohlcv", return_value=_bars(1, 2, 3)) as fetch:
        price_history.refresh("AAPL", date(2026, 6, 1), date(2026, 6, 3))
        price_history.refresh("AAPL", date(2026, 6, 1), date(2026, 6, 3))
        assert fetch.call_count == 2  # refresh always re-fetches...

        # ...whereas ensure_cached, with the range already cached, does NOT touch the source.
        fetch.reset_mock()
        price_history.ensure_cached("AAPL", date(2026, 6, 1), date(2026, 6, 3))
        assert fetch.call_count == 0


def test_refresh_returns_zero_and_caches_nothing_when_source_empty(monkeypatch):
    monkeypatch.delenv("PRICE_HISTORY_PREFER_ALPACA", raising=False)
    # yfinance empty; Alpaca not configured in tests -> nothing to cache, no crash.
    with patch("engine.price_history.yfinance_client.get_historical_ohlcv", return_value=[]):
        with patch("engine.data_sources.alpaca_client.is_configured", return_value=False):
            n = price_history.refresh("ZZZZ", date(2026, 6, 1), date(2026, 6, 3))
    assert n == 0
    assert cache.get_price_history("ZZZZ", "yfinance", date(2026, 6, 1), date(2026, 6, 3)) == []


# --------------------------------------------------------------------------
# canonical_source — decided identically everywhere so local and the Space (and
# a shared cache) reconstruct the SAME series. This is the local-vs-online fix.
# --------------------------------------------------------------------------

def test_canonical_source_explicit_env_wins(monkeypatch):
    monkeypatch.setenv("PRICE_HISTORY_SOURCE", "alpaca")
    assert price_history.canonical_source() == "alpaca"
    monkeypatch.setenv("PRICE_HISTORY_SOURCE", "yfinance")
    assert price_history.canonical_source() == "yfinance"
    # an unknown value falls back to the safe default rather than a bad label
    monkeypatch.setenv("PRICE_HISTORY_SOURCE", "bloomberg")
    assert price_history.canonical_source() == "yfinance"


def test_canonical_source_prefers_alpaca_when_configured(monkeypatch):
    monkeypatch.delenv("PRICE_HISTORY_SOURCE", raising=False)  # conftest sets it; clear for this test
    with patch("engine.data_sources.alpaca_client.is_market_data_configured", return_value=True):
        assert price_history.canonical_source() == "alpaca"
    with patch("engine.data_sources.alpaca_client.is_market_data_configured", return_value=False):
        assert price_history.canonical_source() == "yfinance"


def test_fetch_bars_uses_exactly_the_named_provider(monkeypatch):
    # Honest labelling: a bar cached under "alpaca" must have come from Alpaca, so
    # a shared cache never mixes providers into one inconsistent series.
    with patch("engine.price_history._alpaca_bars", return_value=_bars(1)) as alp, \
         patch("engine.price_history._yf_bars", return_value=_bars(2)) as yf:
        assert price_history._fetch_bars("AAPL", date(2026, 6, 1), date(2026, 6, 1), "alpaca") == _bars(1)
        assert alp.called and not yf.called


# --------------------------------------------------------------------------
# The raw/split choice is remembered per ticker (HON's Aug 2025 rows came back
# doubled from a window that decided differently from its neighbours).
# --------------------------------------------------------------------------

def test_a_raw_choice_is_remembered_and_handed_back():
    from datetime import date as _d
    from unittest.mock import patch as _patch

    from engine import cache as _cache
    from engine import price_history as ph

    seen = []

    def fake(ticker, start, end, *, mode=None):
        seen.append(mode)
        return [], "raw"

    # _alpaca_bars asks is_market_data_configured, not is_configured. This test
    # used to patch only the second and passed because the developer's .env
    # happened to hold Alpaca keys; with none in the environment it read nothing.
    with _patch("engine.data_sources.alpaca_client.is_market_data_configured", return_value=True), \
         _patch("engine.data_sources.alpaca_client.get_bars_and_mode", side_effect=fake):
        ph._alpaca_bars("HON", _d(2026, 6, 1), _d(2026, 6, 30))
        ph._alpaca_bars("HON", _d(2025, 8, 1), _d(2025, 8, 20))
    assert seen == [None, "raw"]
    assert _cache.get_value("price_mode:HON") == "raw"


def test_a_name_that_needs_no_raw_choice_leaves_nothing_behind():
    from datetime import date as _d
    from unittest.mock import patch as _patch

    from engine import cache as _cache
    from engine import price_history as ph

    with _patch("engine.data_sources.alpaca_client.is_configured", return_value=True), \
         _patch("engine.data_sources.alpaca_client.get_bars_and_mode", return_value=([], "split")):
        ph._alpaca_bars("APH", _d(2026, 6, 1), _d(2026, 6, 30))
    assert _cache.get_value("price_mode:APH") is None


def test_trading_days_are_the_days_spy_has_a_bar():
    """The market's own calendar — weekdays minus holidays (and today before its bar)."""
    from datetime import date as _d
    from unittest.mock import patch as _patch

    from engine import price_history as ph

    bars = [{"date": _d(2026, 1, d), "open": 1, "high": 1, "low": 1, "close": 1.0, "volume": 1}
            for d in (2, 5, 6, 7, 8)]                                      # no bar on the 1st (a holiday)
    with _patch("engine.price_history.yfinance_client.get_historical_ohlcv", return_value=bars):
        assert ph.trading_days(_d(2026, 1, 1), _d(2026, 1, 8)) == [_d(2026, 1, d) for d in (2, 5, 6, 7, 8)]



def test_a_guest_reads_the_same_price_source_as_everyone_else(monkeypatch):
    """Guests have no Alpaca pair of their own, so they used to switch to Yahoo and
    write a second series for the demo's stocks (AAPL, KO, MSFT, SPY, 27 Oct)."""
    from engine import credentials
    from engine import price_history as ph

    monkeypatch.delenv("PRICE_HISTORY_SOURCE", raising=False)
    monkeypatch.setenv("ALPACA_API_KEY", "app")
    monkeypatch.setenv("ALPACA_SECRET_KEY", "app-secret")
    with credentials.using_keys({}, fallback=credentials.FALLBACK_SHARED):
        assert ph.canonical_source() == "alpaca"


# --------------------------------------------------------------------------
# Older history: a gap at the START of the window was never fetched.
# --------------------------------------------------------------------------

def _range_bars(start, end):
    from datetime import timedelta
    out, d = [], start
    while d <= end:
        if d.weekday() < 5:
            out.append({"date": d, "open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0, "volume": 1})
        d += timedelta(days=1)
    return out


def test_an_older_window_than_the_cache_holds_is_fetched():
    """SPY was stored from 18 Jul 2025 only: once a ticker had recent bars, a
    request reaching further back saw "newest is current" and never fetched the
    start, so a 2-year backtest compared 2 years of a stock with 15 months of SPY."""
    recent_start, end = date(2026, 6, 1), date(2026, 6, 30)
    cache.save_price_bars("SPY", "yfinance", _range_bars(recent_start, end))

    def source(ticker, start, stop):
        return _range_bars(start, stop)

    with patch("engine.price_history.yfinance_client.get_historical_ohlcv", side_effect=source) as fetch:
        price_history.ensure_cached("SPY", date(2026, 1, 5), end)
    assert fetch.called
    got = {h["date"] for h in cache.get_price_history("SPY", "yfinance", date(2026, 1, 5), end)}
    assert min(got) == date(2026, 1, 5)


def test_history_that_does_not_exist_is_not_asked_for_again():
    """A company listed after `start` has no older bars; ask once, then remember."""
    end = date(2026, 6, 30)
    cache.save_price_bars("NEWCO", "yfinance", _range_bars(date(2026, 6, 1), end))
    with patch("engine.price_history.yfinance_client.get_historical_ohlcv", return_value=[]) as fetch:
        price_history.ensure_cached("NEWCO", date(2026, 1, 5), end)
        price_history.ensure_cached("NEWCO", date(2026, 1, 6), end)
        price_history.ensure_cached("NEWCO", date(2025, 6, 1), end)
    assert fetch.call_count == 1


def test_trading_days_fall_back_when_spy_does_not_cover_the_window():
    """A calendar that starts months late would silently shorten the window."""
    cache.save_price_bars("SPY", "yfinance", _range_bars(date(2026, 6, 1), date(2026, 6, 30)))
    with patch("engine.price_history.yfinance_client.get_historical_ohlcv", return_value=[]):
        assert price_history.trading_days(date(2026, 1, 5), date(2026, 6, 30)) == []
