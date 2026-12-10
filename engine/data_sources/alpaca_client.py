"""
Alpaca's market-data + paper-trading API — free, real-time-ish (IEX feed),
and the home of the Paper Trading API wired up in Phase 6 (Section 6.8). The
data side doubles as a backup quote/historical source per Section 4's map; the
trading side runs against the **paper** endpoint only (paper=True), so nothing
here can touch real money.

Every function returns plain JSON-friendly dicts rather than the SDK's model
objects, so the engine layer and tests don't depend on alpaca-py's object
shapes (matching how get_latest_quote/get_historical_bars already behave).
"""
from __future__ import annotations

import os
from datetime import date, datetime, time, timedelta, timezone
from functools import lru_cache

from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest, StockLatestQuoteRequest, StockLatestTradeRequest
from alpaca.data.timeframe import TimeFrame
from alpaca.trading.client import TradingClient
from alpaca.trading.enums import OrderSide, QueryOrderStatus, TimeInForce
from alpaca.trading.requests import GetOrdersRequest, LimitOrderRequest, MarketOrderRequest

from engine import config, credentials  # noqa: F401  (config: side effect loads .env)

# Alpaca's free data plan refuses a bar window reaching into the last ~15
# minutes ("subscription does not permit querying recent SIP data"). One
# minute of headroom over their stated 15.
RECENT_DATA_LAG_MINUTES = 16


class AlpacaConfigError(RuntimeError):
    pass


# Class shares are spelled two ways. Everything on our side writes BRK-B: the
# S&P snapshot, SEC's ticker list, Finnhub, yfinance, the journal, the price
# cache. Alpaca writes BRK.B, and answers "invalid symbol: BRK-B" — so until
# Oct 2026 BRK-B and BF-B never had a price, the leaderboard ranked them with
# no momentum score and the validation job reconstructed nothing for them.
# Convert at the boundary, both ways, so no other module sees Alpaca's form: a
# position that came back as BRK.B while the bot's targets said BRK-B would
# read as "held, not in the book" and be sold.

def to_alpaca(ticker: str) -> str:
    """Our ticker -> the symbol Alpaca expects (BRK-B -> BRK.B)."""
    return (ticker or "").strip().upper().replace("-", ".")


def from_alpaca(symbol: str) -> str:
    """Alpaca's symbol -> our ticker (BRK.B -> BRK-B)."""
    return (symbol or "").strip().upper().replace(".", "-")


def all_positions(client) -> list:
    """`client.get_all_positions()`, surviving a field value alpaca-py doesn't know.

    alpaca-py validates each position's `exchange` against a fixed list, and the
    Texas Stock Exchange isn't on it (still missing in 0.44.0). On 3 Nov 2026
    Alpaca moved TCBI's listing to "TXSE", and the whole call raised for the one
    account that held it — the bot page lost its live view, and the runner reads
    positions the same way. On that error this reads the same endpoint raw and
    hands back each position with the same attribute names, values as Alpaca
    sent them (strings), which every caller already converts. Only the parse is
    skipped; the request and its data are identical. (Same gap as
    `get_all_assets`, Oct 2026, which is read raw for the same reason.)"""
    from types import SimpleNamespace

    from pydantic import ValidationError

    try:
        return client.get_all_positions()
    except ValidationError:
        return [SimpleNamespace(**p) for p in client.get("/positions")]


# A one-day move this large is almost always a corporate-action artefact rather
# than a price. Real ones happen (GL fell 53% on a short-seller report), which
# is why this only triggers a COMPARISON rather than a correction.
SPLIT_CLIFF_MOVE = 0.35


def _largest_one_day_move(bars: list) -> float:
    """Biggest close-to-close move in a bar list, as a fraction."""
    closes = [float(b.close) for b in bars if getattr(b, "close", None)]
    return max((abs(b / a - 1.0) for a, b in zip(closes, closes[1:]) if a), default=0.0)


def is_configured() -> bool:
    """Whether both Alpaca keys are present — lets pages show a friendly setup
    prompt instead of raising when the account isn't wired up yet."""
    return bool(credentials.get("ALPACA_API_KEY") and credentials.get("ALPACA_SECRET_KEY"))


def is_market_data_configured() -> bool:
    """Whether price data can be read: this user's own pair, else the app's."""
    try:
        _market_data_keys()
        return True
    except AlpacaConfigError:
        return False


def _market_data_keys() -> tuple[str, str]:
    """The pair to read MARKET DATA with: the user's own, else the app's (env).

    Prices are shared — every page reads the same cached series — so a visitor
    without their own Alpaca keys (a guest, a friend) must read them from the
    same source as everyone else. They used to fall back to Yahoo, writing a
    second, different series for the demo's stocks. This pair only ever builds a
    StockHistoricalDataClient: the trading client takes `_require_keys()`, the
    user's own, so no one can trade on the app's account this way.
    """
    api_key, secret_key = credentials.get("ALPACA_API_KEY"), credentials.get("ALPACA_SECRET_KEY")
    if api_key and secret_key:
        return api_key, secret_key
    api_key, secret_key = os.environ.get("ALPACA_API_KEY"), os.environ.get("ALPACA_SECRET_KEY")
    if api_key and secret_key:
        return api_key, secret_key
    return _require_keys()          # raises, with the setup message


def _require_keys() -> tuple[str, str]:
    api_key = credentials.get("ALPACA_API_KEY")
    secret_key = credentials.get("ALPACA_SECRET_KEY")
    if not api_key or not secret_key:
        raise AlpacaConfigError(
            "ALPACA_API_KEY / ALPACA_SECRET_KEY are not set. Create a free paper "
            "trading account at alpaca.markets and add both keys to .env."
        )
    return api_key, secret_key


# Clients are cached PER KEY PAIR. They were `lru_cache(maxsize=1)` with no
# arguments — one client per process, built with whichever user's keys called
# first — so on the shared website the first visitor's account became everyone's
# (Paper Trading would show, and trade, someone else's paper account).
def _data_client() -> StockHistoricalDataClient:
    return _data_client_for(*_market_data_keys())


@lru_cache(maxsize=16)
def _data_client_for(api_key: str, secret_key: str) -> StockHistoricalDataClient:
    return StockHistoricalDataClient(api_key, secret_key)


# The only endpoint the trading half may ever talk to. Verified at runtime
# rather than inferred from paper=True — the same rail `engine/bot/accounts.py`
# applies to the bot's own accounts, kept here as a local constant because
# engine/data_sources must not import from engine/bot.
PAPER_HOST = "paper-api.alpaca.markets"


def _assert_paper(client: TradingClient) -> TradingClient:
    """Fail loudly unless this client resolved to the paper endpoint.

    paper=True is hardcoded below, so today this can only pass. It exists so that
    no future refactor, config change, or alpaca-py default can quietly point the
    Paper Trading page at real money — the bot has had exactly this check since it
    was built, and the manual page places orders through the same SDK.

    alpaca-py stores the URL as a BaseURL enum whose str() is the MEMBER NAME, so
    unwrap .value first. Getting that wrong fails closed (every call refused),
    which is the right direction but still a bug.
    """
    raw = getattr(client, "_base_url", "") or ""
    base_url = str(getattr(raw, "value", raw))
    sandbox = getattr(client, "_sandbox", None)
    if PAPER_HOST not in base_url or sandbox is False:
        raise AlpacaConfigError(
            f"Refusing to trade: client endpoint is {base_url!r} (sandbox={sandbox!r}), "
            f"which is not the paper endpoint ({PAPER_HOST}). This is a bug, not a "
            "config problem."
        )
    return client


def _trading_client() -> TradingClient:
    """The signed-in user's OWN paper account — never the app's (see _data_client)."""
    return _trading_client_for(*_require_keys())


@lru_cache(maxsize=16)
def _trading_client_for(api_key: str, secret_key: str) -> TradingClient:
    # paper=True: this client can only ever hit the paper endpoint — and
    # _assert_paper verifies that rather than trusting the flag.
    return _assert_paper(TradingClient(api_key, secret_key, paper=True))


def get_latest_quote(ticker: str, feed: str = "delayed_sip") -> dict:
    """Latest bid/ask. Defaults to the free **delayed_sip** feed (15-min-delayed
    *consolidated* NBBO — the same quote Alpaca's own platform shows) rather than
    the default `iex` feed, whose single-venue quotes are often wildly wide/stale
    (e.g. AAPL bid 291.60 / ask 321.19 vs. a real 308.44 / 308.47). Drives the
    bid/ask on the Paper Trading page and the portfolio's backup mid-price."""
    ticker, symbol = from_alpaca(ticker), to_alpaca(ticker)
    req = StockLatestQuoteRequest(symbol_or_symbols=symbol, feed=feed)
    quote = _data_client().get_stock_latest_quote(req)[symbol]
    return {
        "ticker": ticker,
        "ask_price": quote.ask_price,
        "bid_price": quote.bid_price,
        "timestamp": quote.timestamp.isoformat(),
        "feed": feed,
    }


def get_latest_trade(ticker: str, feed: str = "iex") -> dict:
    """The most recent trade price. Defaults to `iex` (real-time-ish) — the
    'current price' on the Paper Trading page, and already accurate for liquid
    names, unlike the IEX *quote*."""
    ticker, symbol = from_alpaca(ticker), to_alpaca(ticker)
    req = StockLatestTradeRequest(symbol_or_symbols=symbol, feed=feed)
    trade = _data_client().get_stock_latest_trade(req)[symbol]
    return {"ticker": ticker, "price": trade.price, "timestamp": trade.timestamp.isoformat(), "feed": feed}


def get_historical_bars(ticker: str, start: date, end: date) -> list[dict]:
    """Backup historical source if yfinance is unavailable — daily bars only.

    `end` is INCLUSIVE of that calendar day, which it previously was not. The
    request used midnight at the *start* of `end`, so asking for bars through
    1 September returned nothing later than 31 August — the whole requested day
    fell outside the window. Everything downstream inherited that: warm-cache
    ran nightly and never captured the session it had just waited for, the
    bot's price-driven signals read a close a day older than intended, and
    `check_fills` could never grade a fill because the bar for its own day was
    never cached.

    The end is also clamped to `RECENT_DATA_LAG_MINUTES` ago. Alpaca's free
    data plan refuses a window reaching into the last ~15 minutes — it answers
    403 "subscription does not permit querying recent SIP data" — so simply
    asking for end-of-day would have swapped a silent one-day lag for a loud
    failure whenever the request ran before that day was old enough. Verified
    against the live API: end-of-start-of-day returns 31 Aug, 21:00 UTC returns
    1 Sep, and now-minus-5-minutes is a 403.
    """
    return get_bars_and_mode(ticker, start, end)[0]


def get_bars_and_mode(ticker: str, start: date, end: date, *,
                      mode: str | None = None) -> tuple[list[dict], str]:
    """`get_historical_bars`, plus which adjustment the bars came back in
    ("split" or "raw"), and `mode="raw"` to ask for raw directly.

    The choice between the two (below) is made per fetch, from the bars in that
    window, and a window can decide differently from the next. HON has a
    reverse split and a spin-off on 29 Jun 2026 that nearly cancel: a window
    containing that day picks raw, and one ending before it has no cliff to see
    and stays split-adjusted - double. Four rows fetched that way on 16 Sep sat
    at 2x their neighbours. So the caller (engine/price_history) remembers a
    "raw" decision and passes it back in. Raw is still checked on the way: if it
    shows a cliff of its own (a real split since), the choice is made afresh.
    """
    symbol = to_alpaca(ticker)
    end_dt = datetime.combine(end, time.max)
    cutoff = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(
        minutes=RECENT_DATA_LAG_MINUTES)
    end_dt = min(end_dt, cutoff)
    start_dt = datetime.combine(start, datetime.min.time())
    if end_dt <= start_dt:
        return [], mode or "split"   # window entirely inside the delay period

    if mode == "raw":
        raw_req = StockBarsRequest(symbol_or_symbols=symbol, timeframe=TimeFrame.Day,
                                   start=start_dt, end=end_dt, adjustment="raw")
        raw_bars = _data_client().get_stock_bars(raw_req)[symbol]
        if _largest_one_day_move(raw_bars) <= SPLIT_CLIFF_MOVE:
            return _rows(raw_bars), "raw"

    req = StockBarsRequest(
        symbol_or_symbols=symbol,
        timeframe=TimeFrame.Day,
        start=start_dt,
        end=end_dt,
        # SPLIT-ADJUSTED. Alpaca defaults to "raw", which leaves a permanent
        # cliff in the series at every split: APH 2-for-1 on 2026-09-03 came
        # back as 2 Sep close 160.08 then 3 Sep close 82.07. Nothing downstream
        # can tell that from a 49% crash — the screener's momentum factor reads
        # it as one, golden_cross's 50/200 SMAs straddle it, the backtest and
        # the validation forward-returns inherit it, and the bot page priced a
        # rebuilt position off the pre-split open and showed APH bought at
        # $160.06 against an all-time high of $89.
        #
        # "split", not "all": dividend adjustment rewrites history to prices
        # that never traded, and these bars are also what `check_fills` grades a
        # real fill against. It does mean a fill placed BEFORE a split no longer
        # matches its (now adjusted) bar — narrow, and a diagnostic reporting an
        # anomaly there is the correct outcome.
        #
        # This also makes Alpaca agree with yfinance, whose OHLC is already
        # split-adjusted (auto_adjust=False only turns off the DIVIDEND
        # adjustment). The two sources silently disagreed before.
        adjustment="split",
    )
    bars = _data_client().get_stock_bars(req)[symbol]
    used = "split"

    # Neither adjustment mode is right for every name, so pick the one that
    # actually produces a continuous series.
    #
    # "split" is correct for a genuine split: APH went 2-for-1 on 2026-09-03 and
    # raw reads 160.08 -> 82.07, a 49% cliff that nothing downstream can tell
    # from a crash. But HON's 1-for-2 reverse split on 2026-06-29 came with a
    # spin-off (0.5 HONA a share) that took back about half the price, so the
    # two nearly cancel: raw runs 232.21 -> 227.80 (-1.9%; the real move counting
    # HONA was -3.5%) while split gives 464.42 -> 227.80 (-50.9%), and Honeywell
    # looked to the screener like it halved. (The reverse split was first
    # thought spurious; it is real, offset by the spin-off. Oct 2026.)
    #
    # So: when the adjusted series still contains a cliff, fetch raw and keep
    # whichever moved less. A real crash looks identical in both (GL fell 53%
    # either way), so the comparison leaves it alone and the default stands.
    # The extra call only happens on the rare name that trips the threshold.
    if _largest_one_day_move(bars) > SPLIT_CLIFF_MOVE:
        try:
            raw_req = StockBarsRequest(symbol_or_symbols=symbol, timeframe=TimeFrame.Day,
                                       start=start_dt, end=end_dt, adjustment="raw")
            raw_bars = _data_client().get_stock_bars(raw_req)[symbol]
            if raw_bars and _largest_one_day_move(raw_bars) < _largest_one_day_move(bars):
                bars, used = raw_bars, "raw"
        except Exception:                # noqa: BLE001 — a second opinion, not a requirement
            pass

    return _rows(bars), used


def _rows(bars) -> list[dict]:
    return [
        {
            "date": b.timestamp.date(),
            "open": b.open,
            "high": b.high,
            "low": b.low,
            "close": b.close,
            "volume": int(b.volume),
        }
        for b in bars
    ]


# Alpaca validates `types` server-side and 400s the whole request on an unknown
# one ("spin_offs" and "spinoff" both fail); "spin_off" is the accepted name.
_CORPORATE_ACTIONS_URL = "https://data.alpaca.markets/v1beta1/corporate-actions"
_CA_SYMBOLS_PER_CALL = 100


def get_spin_offs(tickers, start: date, end: date) -> list[dict]:
    """Every spin-off Alpaca has on record for `tickers` with an ex-date in
    [start, end], as Alpaca returns them (`source_symbol`, `new_symbol`,
    `source_rate`, `new_rate`, `ex_date`, ...), symbols in OUR form.

    Raises on an HTTP error: an outage must not read as "no spin-offs"."""
    import requests

    key, secret = _require_keys()
    symbols = sorted({to_alpaca(t) for t in tickers if t})
    out: list[dict] = []
    for i in range(0, len(symbols), _CA_SYMBOLS_PER_CALL):
        params = {"symbols": ",".join(symbols[i:i + _CA_SYMBOLS_PER_CALL]),
                  "start": start.isoformat(), "end": end.isoformat(),
                  "types": "spin_off", "limit": 1000}
        while True:
            resp = requests.get(_CORPORATE_ACTIONS_URL, params=params, timeout=20,
                                headers={"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": secret})
            resp.raise_for_status()
            body = resp.json()
            for action in (body.get("corporate_actions") or {}).get("spin_offs") or []:
                out.append({**action,
                            "source_symbol": from_alpaca(action.get("source_symbol", "")),
                            "new_symbol": from_alpaca(action.get("new_symbol", ""))})
            token = body.get("next_page_token")
            if not token:
                break
            params = {**params, "page_token": token}
    return out


def get_raw_close(ticker: str, day: date) -> float | None:
    """The UNADJUSTED close on `day`, or on the first session after it within a
    week. None when there is no such bar (a symbol that never traded, say).

    The week ends no later than `RECENT_DATA_LAG_MINUTES` ago. For a day under a
    week old it would otherwise end in the future, and Alpaca's free plan
    refuses that window with a 403 (IP and SMDS, ex-date 7 Dec 2026, asked on
    10 Dec): raised inside spinoffs.plan, it stopped every spin-off adjustment
    that night. A day not yet old enough gets None without a call."""
    symbol = to_alpaca(ticker)
    start = datetime.combine(day, datetime.min.time())
    cutoff = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(minutes=RECENT_DATA_LAG_MINUTES)
    end = min(datetime.combine(day + timedelta(days=7), datetime.min.time()), cutoff)
    if end <= start:
        return None
    req = StockBarsRequest(symbol_or_symbols=symbol, timeframe=TimeFrame.Day,
                           start=start, end=end, adjustment="raw")
    try:
        bars = _data_client().get_stock_bars(req)[symbol]
    except KeyError:
        return None
    first = next((b for b in bars if b.timestamp.date() >= day), None)
    return float(first.close) if first is not None else None


# --------------------------------------------------------------------------
# Paper trading (Section 6.8). All against paper=True — no real money.
# --------------------------------------------------------------------------

def _enum_value(value) -> str | None:
    """SDK enums stringify as 'OrderSide.BUY'; we want the wire value 'buy'."""
    if value is None:
        return None
    return str(getattr(value, "value", value))


def _num(value) -> float | None:
    """Alpaca returns numerics as strings; coerce, tolerating None."""
    return float(value) if value is not None else None


def get_clock() -> dict:
    """Market clock — whether the regular session is open right now and when it
    next opens/closes. Lets the page explain why a working order isn't filling."""
    c = _trading_client().get_clock()
    return {
        "is_open": c.is_open,
        "timestamp": c.timestamp.isoformat() if c.timestamp else None,
        "next_open": c.next_open.isoformat() if c.next_open else None,
        "next_close": c.next_close.isoformat() if c.next_close else None,
    }


def get_account() -> dict:
    a = _trading_client().get_account()
    return {
        "equity": _num(a.equity),
        "last_equity": _num(a.last_equity),
        "cash": _num(a.cash),
        "buying_power": _num(a.buying_power),
        "portfolio_value": _num(a.portfolio_value),
        "long_market_value": _num(a.long_market_value),
        "currency": a.currency,
        "status": _enum_value(a.status),
        "pattern_day_trader": a.pattern_day_trader,
        "trading_blocked": a.trading_blocked,
        "account_blocked": a.account_blocked,
        "daytrade_count": a.daytrade_count,
    }


def get_positions() -> list[dict]:
    return [
        {
            "symbol": from_alpaca(p.symbol),
            "qty": _num(p.qty),
            "side": _enum_value(p.side),
            "avg_entry_price": _num(p.avg_entry_price),
            "current_price": _num(p.current_price),
            "market_value": _num(p.market_value),
            "cost_basis": _num(p.cost_basis),
            "unrealized_pl": _num(p.unrealized_pl),
            "unrealized_plpc": (_num(p.unrealized_plpc) or 0.0) * 100.0,  # fraction -> %
            "change_today_pct": (_num(p.change_today) or 0.0) * 100.0,
        }
        for p in all_positions(_trading_client())
    ]


def _order_to_dict(o) -> dict:
    return {
        "id": str(o.id),
        "symbol": from_alpaca(o.symbol),
        "qty": _num(o.qty),
        "filled_qty": _num(o.filled_qty),
        "side": _enum_value(o.side),
        "type": _enum_value(o.order_type or o.type),
        "status": _enum_value(o.status),
        "limit_price": _num(o.limit_price),
        "filled_avg_price": _num(o.filled_avg_price),
        "time_in_force": _enum_value(o.time_in_force),
        "extended_hours": bool(o.extended_hours),
        "submitted_at": o.submitted_at.isoformat() if o.submitted_at else None,
        "filled_at": o.filled_at.isoformat() if o.filled_at else None,
    }


_ORDER_STATUS_QUERY = {
    "all": QueryOrderStatus.ALL,
    "open": QueryOrderStatus.OPEN,
    "closed": QueryOrderStatus.CLOSED,
}


def get_orders(status: str = "all", limit: int = 50) -> list[dict]:
    req = GetOrdersRequest(status=_ORDER_STATUS_QUERY.get(status, QueryOrderStatus.ALL), limit=limit)
    return [_order_to_dict(o) for o in _trading_client().get_orders(filter=req)]


def _order_side(side: str) -> OrderSide:
    return OrderSide.BUY if side.strip().lower() == "buy" else OrderSide.SELL


def submit_market_order(symbol: str, qty: float, side: str) -> dict:
    req = MarketOrderRequest(
        symbol=to_alpaca(symbol), qty=qty, side=_order_side(side), time_in_force=TimeInForce.DAY
    )
    return _order_to_dict(_trading_client().submit_order(req))


def submit_limit_order(symbol: str, qty: float, side: str, limit_price: float, extended_hours: bool = False) -> dict:
    # extended_hours=True routes to pre-market / after-hours / the overnight
    # (24/5) session — Alpaca only allows this on limit DAY orders.
    req = LimitOrderRequest(
        symbol=to_alpaca(symbol), qty=qty, side=_order_side(side),
        time_in_force=TimeInForce.DAY, limit_price=limit_price, extended_hours=extended_hours,
    )
    return _order_to_dict(_trading_client().submit_order(req))


def cancel_order(order_id: str) -> None:
    _trading_client().cancel_order_by_id(order_id)
