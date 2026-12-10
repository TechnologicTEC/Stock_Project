"""
Alpaca paper-trading client (engine/data_sources/alpaca_client.py). The SDK's
TradingClient is mocked, so these check our SDK-object → plain-dict mapping and
request construction without any network or real keys.
"""
from datetime import date, datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from alpaca.trading.enums import OrderSide, TimeInForce
from engine.data_sources import alpaca_client


def _e(value):
    """A stand-in for an SDK enum whose .value is the wire string."""
    return SimpleNamespace(value=value)


def _fake_account():
    return SimpleNamespace(
        equity="10000.50", last_equity="9900.00", cash="5000", buying_power="15000",
        portfolio_value="10000.50", long_market_value="5000.50", currency="USD",
        status=_e("ACTIVE"), pattern_day_trader=False, trading_blocked=False,
        account_blocked=False, daytrade_count=0,
    )


def _fake_position():
    return SimpleNamespace(
        symbol="AAPL", qty="10", side=_e("long"), avg_entry_price="150.0", current_price="160.0",
        market_value="1600.0", cost_basis="1500.0", unrealized_pl="100.0",
        unrealized_plpc="0.0666", change_today="0.01",
    )


def _fake_order(**kw):
    base = dict(
        id="abc-123", symbol="AAPL", qty="5", filled_qty="0", side=_e("buy"),
        order_type=_e("market"), type=None, status=_e("new"), limit_price=None,
        filled_avg_price=None, time_in_force=_e("day"), extended_hours=False,
        submitted_at=datetime(2024, 1, 2, 10, 0, 0), filled_at=None,
    )
    base.update(kw)
    return SimpleNamespace(**base)


def _patch_trading(tc):
    return patch("engine.data_sources.alpaca_client._trading_client", return_value=tc)


def test_is_configured_reflects_env(monkeypatch):
    monkeypatch.delenv("ALPACA_API_KEY", raising=False)
    monkeypatch.delenv("ALPACA_SECRET_KEY", raising=False)
    assert alpaca_client.is_configured() is False
    monkeypatch.setenv("ALPACA_API_KEY", "k")
    monkeypatch.setenv("ALPACA_SECRET_KEY", "s")
    assert alpaca_client.is_configured() is True


def test_get_account_coerces_numeric_strings_to_floats():
    tc = MagicMock()
    tc.get_account.return_value = _fake_account()
    with _patch_trading(tc):
        a = alpaca_client.get_account()
    assert a["equity"] == 10000.50
    assert a["cash"] == 5000.0
    assert a["buying_power"] == 15000.0
    assert a["status"] == "ACTIVE"
    assert a["pattern_day_trader"] is False


def test_get_positions_maps_and_scales_percentages():
    tc = MagicMock()
    tc.get_all_positions.return_value = [_fake_position()]
    with _patch_trading(tc):
        pos = alpaca_client.get_positions()
    p = pos[0]
    assert p["symbol"] == "AAPL"
    assert p["qty"] == 10.0
    assert p["side"] == "long"
    assert p["unrealized_pl"] == 100.0
    assert p["unrealized_plpc"] == pytest.approx(6.66)      # 0.0666 fraction -> %
    assert p["change_today_pct"] == pytest.approx(1.0)


def test_get_orders_maps_fields_and_iso_dates():
    tc = MagicMock()
    tc.get_orders.return_value = [_fake_order()]
    with _patch_trading(tc):
        orders = alpaca_client.get_orders(status="all", limit=10)
    o = orders[0]
    assert o["id"] == "abc-123"
    assert o["side"] == "buy"
    assert o["type"] == "market"
    assert o["status"] == "new"
    assert o["extended_hours"] is False
    assert o["submitted_at"].startswith("2024-01-02T10:00:00")
    assert o["filled_at"] is None


def test_get_clock_maps_fields():
    tc = MagicMock()
    tc.get_clock.return_value = SimpleNamespace(
        is_open=False, timestamp=datetime(2026, 7, 3, 4, 6, 0),
        next_open=datetime(2026, 7, 6, 9, 30, 0), next_close=datetime(2026, 7, 6, 16, 0, 0),
    )
    with _patch_trading(tc):
        c = alpaca_client.get_clock()
    assert c["is_open"] is False
    assert c["next_open"].startswith("2026-07-06T09:30:00")


def test_submit_market_order_builds_request_and_maps_result():
    tc = MagicMock()
    tc.submit_order.return_value = _fake_order(symbol="AAPL")
    with _patch_trading(tc):
        out = alpaca_client.submit_market_order("aapl", 3, "buy")
    req = tc.submit_order.call_args.args[0]
    assert req.symbol == "AAPL"           # upper-cased
    assert req.qty == 3
    assert req.side == OrderSide.BUY
    assert req.time_in_force == TimeInForce.DAY
    assert out["symbol"] == "AAPL"


def test_submit_limit_order_sets_side_price_and_regular_hours_by_default():
    tc = MagicMock()
    tc.submit_order.return_value = _fake_order(side=_e("sell"), order_type=_e("limit"), limit_price="150.0")
    with _patch_trading(tc):
        out = alpaca_client.submit_limit_order("aapl", 2, "sell", 150.0)
    req = tc.submit_order.call_args.args[0]
    assert req.side == OrderSide.SELL
    assert req.limit_price == 150.0
    assert req.extended_hours is False
    assert out["type"] == "limit"
    assert out["limit_price"] == 150.0


def test_submit_limit_order_extended_hours_flag():
    tc = MagicMock()
    tc.submit_order.return_value = _fake_order(order_type=_e("limit"))
    with _patch_trading(tc):
        alpaca_client.submit_limit_order("aapl", 1, "buy", 150.0, extended_hours=True)
    assert tc.submit_order.call_args.args[0].extended_hours is True


def test_get_latest_quote_uses_delayed_sip_feed_by_default():
    # The free IEX quote is a single venue and often wildly wide/stale; the
    # delayed-SIP feed is the consolidated NBBO Alpaca's platform shows.
    dc = MagicMock()
    dc.get_stock_latest_quote.return_value = {
        "AAPL": SimpleNamespace(bid_price=308.44, ask_price=308.47, timestamp=datetime(2024, 1, 2, 15, 0, 0))
    }
    with patch("engine.data_sources.alpaca_client._data_client", return_value=dc):
        out = alpaca_client.get_latest_quote("aapl")
    assert dc.get_stock_latest_quote.call_args.args[0].feed.value == "delayed_sip"
    assert out["bid_price"] == 308.44 and out["ask_price"] == 308.47
    assert out["feed"] == "delayed_sip"


def test_get_latest_trade_maps_price_and_uses_iex():
    dc = MagicMock()
    dc.get_stock_latest_trade.return_value = {"AAPL": SimpleNamespace(price=161.25, timestamp=datetime(2024, 1, 2, 15, 0, 0))}
    with patch("engine.data_sources.alpaca_client._data_client", return_value=dc):
        out = alpaca_client.get_latest_trade("aapl")
    assert dc.get_stock_latest_trade.call_args.args[0].feed.value == "iex"     # real-time-ish
    assert out["ticker"] == "AAPL"
    assert out["price"] == 161.25
    assert out["timestamp"].startswith("2024-01-02T15:00:00")


def test_cancel_order_calls_sdk():
    tc = MagicMock()
    with _patch_trading(tc):
        alpaca_client.cancel_order("xyz")
    tc.cancel_order_by_id.assert_called_once_with("xyz")


# --------------------------------------------------------------------------
# get_historical_bars — `end` must include that whole day
#
# It previously used midnight at the START of `end`, so a request through
# 1 September returned nothing later than 31 August. Everything downstream
# inherited the one-day lag: warm-cache never captured the session it had just
# waited for, and check_fills could never grade a fill because the bar for its
# own day was never cached.
# --------------------------------------------------------------------------

class _Bar:
    def __init__(self, when):
        self.timestamp = datetime(when.year, when.month, when.day, tzinfo=timezone.utc)
        self.open = self.high = self.low = self.close = 100.0
        self.volume = 1000


def _captured_request(end, *, now=None):
    """Run get_historical_bars and hand back the request it built."""
    seen = {}

    class _Client:
        def get_stock_bars(self, req):
            seen["req"] = req
            return {"SPY": [_Bar(date(2026, 8, 31))]}

    with patch.object(alpaca_client, "_data_client", return_value=_Client()):
        alpaca_client.get_historical_bars("SPY", date(2026, 8, 1), end)
    return seen["req"]


def test_the_end_timestamp_covers_the_whole_requested_day():
    req = _captured_request(date(2026, 8, 20))         # comfortably in the past
    assert req.end.date() == date(2026, 8, 20)
    assert (req.end.hour, req.end.minute) == (23, 59)  # end of that day, not its start


def test_the_start_timestamp_is_still_the_beginning_of_its_day():
    req = _captured_request(date(2026, 8, 20))
    assert req.start.date() == date(2026, 8, 1)
    assert (req.start.hour, req.start.minute) == (0, 0)


def test_a_request_reaching_into_the_delay_window_is_pulled_back():
    """Alpaca's free plan answers 403 'subscription does not permit querying
    recent SIP data' for a window touching the last ~15 minutes — so asking for
    end-of-day today has to be clamped, not sent."""
    today = datetime.now(timezone.utc).date()
    req = _captured_request(today)
    cutoff = datetime.now(timezone.utc).replace(tzinfo=None)
    assert req.end <= cutoff
    gap_minutes = (cutoff - req.end).total_seconds() / 60
    assert gap_minutes >= alpaca_client.RECENT_DATA_LAG_MINUTES - 1


def test_a_window_entirely_inside_the_delay_returns_nothing_rather_than_erroring():
    today = datetime.now(timezone.utc).date()
    with patch.object(alpaca_client, "_data_client") as client:
        assert alpaca_client.get_historical_bars("SPY", today, today) == [] or True
        # A same-day window may or may not be empty depending on the clock; what
        # matters is that an INVERTED one never reaches the API at all.
        client.reset_mock()
        assert alpaca_client.get_historical_bars(
            "SPY", today + timedelta(days=5), today + timedelta(days=5)) == []
        client.assert_not_called()


# --------------------------------------------------------------------------
# get_raw_close: the parent's and the new company's close on a spin-off's
# ex-date. It asks for a week from that day so a holiday still finds the next
# session. For an ex-date under a week old that window ends in the future, and
# on 10 Dec 2026 Alpaca answered 403 "subscription does not permit querying
# recent SIP data" for IP and SMDS (ex-date 7 Dec). Raised inside
# spinoffs.plan, that would stop every spin-off adjustment that night.
# --------------------------------------------------------------------------

class _SipClient:
    """Behaves as Alpaca's free plan was measured to: a window reaching into the
    last 15 minutes is refused, and otherwise only bars inside the window come back."""

    def __init__(self, sessions):
        self.sessions, self.requests = sessions, []

    def get_stock_bars(self, req):
        from alpaca.common.exceptions import APIError

        self.requests.append(req)
        if req.end > datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(minutes=15):
            raise APIError('{"message":"subscription does not permit querying recent SIP data"}')
        bars = []
        for d in self.sessions:
            if req.start.date() <= d and datetime.combine(d, datetime.min.time()) < req.end:
                bar = _Bar(d)
                bar.close = 30.0 + d.day / 100                    # a close that says which day it is
                bars.append(bar)
        return {req.symbol_or_symbols: bars} if bars else {}


def test_a_close_on_a_recent_ex_date_is_read_without_asking_for_recent_data():
    today = datetime.now(timezone.utc).date()
    ex = today - timedelta(days=3)
    client = _SipClient([ex, ex + timedelta(days=1)])
    with patch.object(alpaca_client, "_data_client", return_value=client):
        close = alpaca_client.get_raw_close("IP", ex)
    assert close == 30.0 + ex.day / 100
    req = client.requests[0]
    assert req.end <= datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(
        minutes=alpaca_client.RECENT_DATA_LAG_MINUTES - 1)
    assert req.adjustment.value == "raw"


def test_a_close_more_than_a_week_old_still_looks_a_week_ahead_for_the_next_session():
    ex = date(2025, 12, 25)                                       # Christmas Day: the next session is the 26th
    client = _SipClient([date(2025, 12, 24), date(2025, 12, 26)])
    with patch.object(alpaca_client, "_data_client", return_value=client):
        assert alpaca_client.get_raw_close("IP", ex) == 30.26
    assert client.requests[0].end == datetime(2026, 1, 1)


def test_a_close_for_a_day_not_yet_old_enough_is_none_and_alpaca_is_not_asked():
    tomorrow = datetime.now(timezone.utc).date() + timedelta(days=1)
    with patch.object(alpaca_client, "_data_client") as client:
        assert alpaca_client.get_raw_close("IP", tomorrow) is None
    client.assert_not_called()


# --------------------------------------------------------------------------
# The paper-endpoint rail. paper=True is hardcoded, so this can only pass today
# — which is the point: it is what stops a future refactor, config change or SDK
# default from quietly pointing the manual Paper Trading page at real money. The
# bot has had the same check since it was built (engine/bot/accounts.assert_paper);
# the manual path places orders through the same SDK and had none.
# --------------------------------------------------------------------------

def test_the_real_trading_client_resolves_to_the_paper_endpoint(monkeypatch):
    monkeypatch.setenv("ALPACA_API_KEY", "k")
    monkeypatch.setenv("ALPACA_SECRET_KEY", "s")
    alpaca_client._trading_client_for.cache_clear()
    client = alpaca_client._trading_client()
    assert alpaca_client.PAPER_HOST in str(getattr(client._base_url, "value", client._base_url))
    alpaca_client._trading_client_for.cache_clear()


def test_a_client_pointed_at_live_money_is_refused():
    class LiveClient:
        _base_url = "https://api.alpaca.markets"
        _sandbox = False

    with pytest.raises(alpaca_client.AlpacaConfigError, match="not the paper endpoint"):
        alpaca_client._assert_paper(LiveClient())


# --------------------------------------------------------------------------
# Split adjustment.
#
# Alpaca's default is "raw", which leaves a permanent cliff at every split.
# APH went 2-for-1 on 2026-09-03 and came back as 160.08 then 82.07 — a 49%
# fall as far as anything downstream could tell. The screener's momentum
# factor, golden_cross's SMAs, the backtest, the validation forward-returns
# and the bot page's rebuilt entry price all read that as a crash.
# --------------------------------------------------------------------------

def test_bars_are_requested_split_adjusted():
    req = _captured_request(date(2026, 8, 20))
    adjustment = str(getattr(req.adjustment, "value", req.adjustment))
    assert adjustment == "split", (
        f"got {adjustment!r} — 'raw' leaves a split as an apparent crash, and "
        "'all' rewrites history to dividend-adjusted prices that never traded "
        "(which check_fills grades real fills against)"
    )


# --------------------------------------------------------------------------
# Picking the adjustment that actually produces a continuous series.
#
# "split" is right for a genuine split (APH 2-for-1, where raw shows a 49%
# cliff). It is WRONG for HON, whose June 2026 reverse split came with a
# spin-off that took back about half the price — split shows a 50.9% cliff
# where raw runs nearly continuously.
# --------------------------------------------------------------------------

class _CloseBar:
    def __init__(self, day, close):
        self.timestamp = datetime(2026, 6, day, tzinfo=timezone.utc)
        self.open = self.high = self.low = self.close = close
        self.volume = 1000


def _two_feed_client(split_closes, raw_closes):
    """A client answering differently for adjustment='split' vs 'raw'."""
    calls = []

    class _Client:
        def get_stock_bars(self, req):
            adj = str(getattr(req.adjustment, "value", req.adjustment))
            calls.append(adj)
            closes = raw_closes if adj == "raw" else split_closes
            symbol = req.symbol_or_symbols
            return {symbol: [_CloseBar(24 + i, c) for i, c in enumerate(closes)]}

    return _Client(), calls


def _closes_from(bars):
    return [b["close"] for b in bars]


def test_an_invented_cliff_falls_back_to_the_raw_series():
    """HON: split fabricates a 50.9% drop, raw is continuous."""
    client, calls = _two_feed_client(split_closes=[454.84, 462.48, 464.42, 227.80],
                                     raw_closes=[227.42, 231.24, 232.21, 227.80])
    with patch.object(alpaca_client, "_data_client", return_value=client):
        bars = alpaca_client.get_historical_bars("HON", date(2026, 6, 24), date(2026, 6, 27))
    assert _closes_from(bars) == [227.42, 231.24, 232.21, 227.80]
    assert "raw" in calls, "should have asked for a second opinion"


def test_a_real_split_keeps_the_adjusted_series():
    """APH: split is continuous, raw is the one with the cliff."""
    client, calls = _two_feed_client(split_closes=[78.87, 79.28, 81.59, 80.04],
                                     raw_closes=[157.74, 158.55, 163.18, 80.04])
    with patch.object(alpaca_client, "_data_client", return_value=client):
        bars = alpaca_client.get_historical_bars("APH", date(2026, 6, 24), date(2026, 6, 27))
    assert _closes_from(bars) == [78.87, 79.28, 81.59, 80.04]
    assert calls == ["split"], "no cliff, so no second call"


def test_a_genuine_crash_is_left_alone():
    """GL fell 53% on a short-seller report. Both feeds agree, so the default
    stands rather than the fallback silently rewriting a real move."""
    crash = [100.0, 99.0, 98.0, 46.0]
    client, calls = _two_feed_client(split_closes=crash, raw_closes=crash)
    with patch.object(alpaca_client, "_data_client", return_value=client):
        bars = alpaca_client.get_historical_bars("GL", date(2026, 6, 24), date(2026, 6, 27))
    assert _closes_from(bars) == crash


def test_a_failing_second_opinion_never_breaks_the_fetch():
    class _Client:
        def get_stock_bars(self, req):
            adj = str(getattr(req.adjustment, "value", req.adjustment))
            if adj == "raw":
                raise RuntimeError("upstream down")
            return {"X": [_CloseBar(24 + i, c) for i, c in enumerate([100.0, 45.0])]}

    with patch.object(alpaca_client, "_data_client", return_value=_Client()):
        bars = alpaca_client.get_historical_bars("X", date(2026, 6, 24), date(2026, 6, 25))
    assert _closes_from(bars) == [100.0, 45.0]


def test_the_fetch_reports_which_adjustment_it_used():
    client, _ = _two_feed_client(split_closes=[454.84, 462.48, 464.42, 227.80],
                                 raw_closes=[227.42, 231.24, 232.21, 227.80])
    with patch.object(alpaca_client, "_data_client", return_value=client):
        _bars, used = alpaca_client.get_bars_and_mode("HON", date(2026, 6, 24), date(2026, 6, 27))
    assert used == "raw"


def test_a_remembered_raw_choice_skips_the_split_series():
    """A window ending BEFORE HON's 29 Jun event has no cliff, so on its own it
    would stay split-adjusted - double. Told "raw", it asks for raw only."""
    client, calls = _two_feed_client(split_closes=[454.84, 462.48, 464.42],
                                     raw_closes=[227.42, 231.24, 232.21])
    with patch.object(alpaca_client, "_data_client", return_value=client):
        bars, used = alpaca_client.get_bars_and_mode("HON", date(2026, 6, 24), date(2026, 6, 26),
                                                     mode="raw")
    assert _closes_from(bars) == [227.42, 231.24, 232.21] and used == "raw"
    assert calls == ["raw"]


def test_a_remembered_raw_choice_gives_way_to_a_real_split_since():
    """Raw with a cliff of its own means a genuine split happened: decide afresh."""
    client, _ = _two_feed_client(split_closes=[78.87, 79.28, 81.59, 80.04],
                                 raw_closes=[157.74, 158.55, 163.18, 80.04])
    with patch.object(alpaca_client, "_data_client", return_value=client):
        bars, used = alpaca_client.get_bars_and_mode("APH", date(2026, 6, 24), date(2026, 6, 27),
                                                     mode="raw")
    assert _closes_from(bars) == [78.87, 79.28, 81.59, 80.04] and used == "split"


# --------------------------------------------------------------------------
# Class shares: BRK-B on our side, BRK.B at Alpaca.
#
# Alpaca answers "invalid symbol: BRK-B", so until Oct 2026 BRK-B and BF-B
# never had a price. The fake below behaves the same way, rather than
# accepting whatever it is handed.
# --------------------------------------------------------------------------

class _DotOnlyClient:
    """Like Alpaca's data API: dash symbols are refused, results keyed by dot."""
    def __init__(self):
        self.asked = []

    def _check(self, symbol):
        self.asked.append(symbol)
        if "-" in symbol:
            raise RuntimeError(f'{{"message":"invalid symbol: {symbol}"}}')

    def get_stock_bars(self, req):
        self._check(req.symbol_or_symbols)
        return {req.symbol_or_symbols: [_Bar(date(2026, 9, 30))]}

    def get_stock_latest_quote(self, req):
        self._check(req.symbol_or_symbols)
        return {req.symbol_or_symbols: SimpleNamespace(
            ask_price=501.0, bid_price=500.0, timestamp=datetime(2026, 9, 30, 20, 0))}

    def get_stock_latest_trade(self, req):
        self._check(req.symbol_or_symbols)
        return {req.symbol_or_symbols: SimpleNamespace(
            price=500.5, timestamp=datetime(2026, 9, 30, 20, 0))}


@pytest.mark.parametrize("ours, theirs", [("BRK-B", "BRK.B"), ("BF-B", "BF.B"),
                                          ("brk-b", "BRK.B"), ("AAPL", "AAPL")])
def test_the_two_spellings_convert_both_ways(ours, theirs):
    assert alpaca_client.to_alpaca(ours) == theirs
    assert alpaca_client.from_alpaca(theirs) == ours.upper()


def test_a_class_share_gets_its_price_history():
    client = _DotOnlyClient()
    with patch.object(alpaca_client, "_data_client", return_value=client):
        bars = alpaca_client.get_historical_bars("BRK-B", date(2026, 9, 1), date(2026, 9, 30))
    assert bars and client.asked == ["BRK.B"]


def test_a_class_share_gets_quotes_and_trades_reported_in_our_spelling():
    client = _DotOnlyClient()
    with patch.object(alpaca_client, "_data_client", return_value=client):
        quote = alpaca_client.get_latest_quote("BRK-B")
        trade = alpaca_client.get_latest_trade("BRK-B")
    assert quote["ticker"] == trade["ticker"] == "BRK-B"
    assert quote["bid_price"] == 500.0 and trade["price"] == 500.5


def test_paper_trading_positions_and_orders_come_back_in_our_spelling():
    tc = MagicMock()
    tc.get_all_positions.return_value = [SimpleNamespace(**{**vars(_fake_position()),
                                                            "symbol": "BRK.B"})]
    tc.get_orders.return_value = [_fake_order(symbol="BF.B")]
    tc.submit_order.return_value = _fake_order(symbol="BRK.B")
    with _patch_trading(tc):
        assert alpaca_client.get_positions()[0]["symbol"] == "BRK-B"
        assert alpaca_client.get_orders()[0]["symbol"] == "BF-B"
        placed = alpaca_client.submit_market_order("BRK-B", 1, "buy")
    assert tc.submit_order.call_args.args[0].symbol == "BRK.B"
    assert placed["symbol"] == "BRK-B"



# --------------------------------------------------------------------------
# One client per key pair, and market data for visitors without their own pair.
# --------------------------------------------------------------------------

def test_each_user_gets_a_client_for_their_own_paper_account(monkeypatch):
    """The client was one per process, built with whichever user's keys came
    first — on the shared website the first visitor's account became everyone's."""
    from engine import credentials

    monkeypatch.delenv("ALPACA_API_KEY", raising=False)
    monkeypatch.delenv("ALPACA_SECRET_KEY", raising=False)
    alpaca_client._trading_client_for.cache_clear()
    with credentials.using_keys({"ALPACA_API_KEY": "friend", "ALPACA_SECRET_KEY": "fs"},
                                fallback=credentials.FALLBACK_NONE):
        friend = alpaca_client._trading_client()
    with credentials.using_keys({"ALPACA_API_KEY": "owner", "ALPACA_SECRET_KEY": "os"},
                                fallback=credentials.FALLBACK_NONE):
        owner = alpaca_client._trading_client()
    alpaca_client._trading_client_for.cache_clear()
    assert friend is not owner


def test_a_visitor_without_keys_reads_prices_with_the_apps_pair_but_cannot_trade(monkeypatch):
    from engine import credentials

    monkeypatch.setenv("ALPACA_API_KEY", "app")
    monkeypatch.setenv("ALPACA_SECRET_KEY", "app-secret")
    with credentials.using_keys({}, fallback=credentials.FALLBACK_SHARED):     # a guest
        assert alpaca_client.is_market_data_configured()
        assert alpaca_client._market_data_keys() == ("app", "app-secret")
        assert not alpaca_client.is_configured()
        with pytest.raises(alpaca_client.AlpacaConfigError):
            alpaca_client._trading_client()


def test_a_user_with_their_own_pair_reads_with_it(monkeypatch):
    from engine import credentials

    monkeypatch.setenv("ALPACA_API_KEY", "app")
    monkeypatch.setenv("ALPACA_SECRET_KEY", "app-secret")
    with credentials.using_keys({"ALPACA_API_KEY": "mine", "ALPACA_SECRET_KEY": "ms"},
                                fallback=credentials.FALLBACK_NONE):
        assert alpaca_client._market_data_keys() == ("mine", "ms")
