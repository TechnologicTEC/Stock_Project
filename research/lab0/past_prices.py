"""
Prices for a past index member, asked for by the ticker it had at the time.

The engine fetches by today's ticker (alpaca_client.get_bars_and_mode). That is
wrong for a past member in two ways, both measured on 2 Dec 2026:

- a renamed name asked for by its old ticker stops at the rename ("FBHS" ends in
  Dec 2022, though the company trades on as FBIN);
- a reused ticker returns two companies joined together ("FB" gave Facebook's
  history running into an unrelated fund's).

Alpaca's `asof` fixes both: the symbol is resolved to the company that held it
on that date, and that company's bars come back for the whole range.

Everything else is the engine's own rule, using the engine's own helpers:
split-adjusted bars, and where that series still has a cliff, raw bars if they
move less (alpaca_client.py:300-327).
"""
from __future__ import annotations

import json
import os
import re
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

COLUMNS = ["open", "high", "low", "close", "volume"]


def _frame(rows: list[dict]):
    import pandas as pd

    if not rows:
        return pd.DataFrame(columns=COLUMNS)
    return pd.DataFrame(rows).set_index("date").sort_index()[COLUMNS]


def plain_bars(symbol: str, start: date, end: date, client, *, adjustment: str, asof: date | None = None):
    """Daily bars indexed by date in exactly the `adjustment` asked for ("raw" =
    as traded, "split" = split-adjusted), with no second opinion. `asof`
    resolves the symbol to the company that held it on that date; without it
    Alpaca resolves the symbol as of today, which is what the engine does for
    today's names. An empty frame if Alpaca has nothing."""
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame

    from engine.data_sources import alpaca_client

    return _frame(alpaca_client._rows(_ask(symbol, start, end, client, adjustment, asof, StockBarsRequest, TimeFrame)))


def _ask(symbol, start, end, client, adjustment, asof, request_type, timeframe) -> list:
    from engine.data_sources import alpaca_client

    end_dt = min(datetime.combine(end, time.max),
                 datetime.now(timezone.utc).replace(tzinfo=None)
                 - timedelta(minutes=alpaca_client.RECENT_DATA_LAG_MINUTES))
    start_dt = datetime.combine(start, datetime.min.time())
    extra = {"asof": asof.isoformat()} if asof else {}
    req = request_type(symbol_or_symbols=symbol, timeframe=timeframe.Day, start=start_dt, end=end_dt,
                       adjustment=adjustment, **extra)
    return list(client.get_stock_bars(req).data.get(symbol, []))


def bars_as_of(symbol: str, asof: date, start: date, end: date, client) -> tuple[object, str]:
    """(daily bars indexed by date, "split" or "raw") for the company that held
    `symbol` on `asof`, over [start, end]. An empty frame if Alpaca has nothing."""
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame

    from engine.data_sources import alpaca_client

    def ask(adjustment: str) -> list:
        return _ask(symbol, start, end, client, adjustment, asof, StockBarsRequest, TimeFrame)

    bars, mode = ask("split"), "split"
    if alpaca_client._largest_one_day_move(bars) > alpaca_client.SPLIT_CLIFF_MOVE:
        raw = ask("raw")
        if raw and alpaca_client._largest_one_day_move(raw) < alpaca_client._largest_one_day_move(bars):
            bars, mode = raw, "raw"
    return _frame(alpaca_client._rows(bars)), mode


def longest_bars(symbol: str, asofs: list[date], start: date, end: date, client) -> tuple[object, str, date | None]:
    """`bars_as_of` for each date in `asofs`, keeping the answer with the most
    bars (the earliest in the list on a tie): (frame, mode, as-of date used).

    Why more than one date: asked as of a date after the name stopped trading,
    Alpaca returns only the stretch under its last ticker ("DAY" as of 7 Feb
    2026 starts at its Feb 2024 rename; as of 8 Jan 2026 it starts in 2020). An
    index removal is often dated a few days after the last trade, so the last
    member date alone is not safe. Every date in `asofs` must be one on which
    the caller has checked the symbol meant this company."""
    best = (_frame([]), "split", None)
    for asof in asofs:
        frame, mode = bars_as_of(symbol, asof, start, end, client)
        if len(frame) > len(best[0]):
            best = (frame, mode, asof)
    return best


def file_stem(key: str) -> str:
    """A panel key as a file name ("UA/UAA" and "HR@2022-07-21" are both keys)."""
    return re.sub(r"[^A-Za-z0-9._@-]+", "_", key)


def cached_bars(key: str, folder: Path, fetch) -> tuple[object, str]:
    """`fetch() -> (frame, mode)`, saved to <folder>/<key>.json the first time
    and read from there afterwards. An empty answer is saved too, so a name
    Alpaca does not have is not asked for again on every run."""
    path = Path(folder) / f"{file_stem(key)}.json"
    if not path.is_file():
        frame, mode = fetch()
        rows = [{"date": day.isoformat(), **{c: (None if value != value else value)
                                             for c, value in zip(COLUMNS, values)}}
                for day, values in zip(frame.index, frame[COLUMNS].itertuples(index=False, name=None))]
        path.parent.mkdir(parents=True, exist_ok=True)
        partial = path.with_name(path.name + ".part")
        try:
            partial.write_bytes(json.dumps({"key": key, "mode": mode, "rows": rows},
                                           separators=(",", ":")).encode("utf-8"))
            os.replace(partial, path)
        finally:
            if partial.exists():
                partial.unlink()
    saved = json.loads(path.read_text(encoding="utf-8"))
    rows = [{**row, "date": date.fromisoformat(row["date"])} for row in saved["rows"]]
    return _frame(rows), saved["mode"]


def bars_cover_exit(kind: str, removed: date, first: date | None, last: date | None,
                    *, slack_days: int = 10) -> tuple[bool, str]:
    """(True, "") when a past member's daily bars start before it left the index
    and run to its last trading day; otherwise (False, why).

    The last trading day is not known from a second source, so it is judged
    against the removal date in the change log: the last bar must be no more
    than `slack_days` calendar days before it (a removal is often dated a few
    days after the last trade). For a takeover the bars must also stop within
    `slack_days` after it: bars that run on mean the ticker now belongs to
    someone else. A failure may trade on for years, so it has no upper limit.
    Dates only. No price is read."""
    if first is None or last is None:
        return False, "no bars"
    if first >= removed:
        return False, "no bar before it left the index"
    if last < removed - timedelta(days=slack_days):
        return False, f"bars stop {(removed - last).days} days before it left the index"
    if kind == "taken over or merged" and last > removed + timedelta(days=slack_days):
        return False, "bars run on after the takeover: another company may hold the ticker"
    return True, ""


def same_series(answers: list[dict]) -> bool:
    """Whether answers to the same question asked as of different days are one
    series: the same first bar, last bar and bar count. An empty list is False.

    This replaces "keep the longest answer". Two as-of dates on which the ticker
    meant the company must give the same history; if they do not, neither is
    taken on trust."""
    return bool(answers) and len({(a["bars"], a["first"], a["last"]) for a in answers}) == 1


def end_at_last_trade(frame):
    """The frame up to and including its last bar with volume above zero.

    After a company's last trade a source can go on returning bars that repeat
    the last price with no volume (measured 3 Dec 2026: IHS Markit, Signature
    Bank). Those bars are not trading and must never count as it: a name padded
    that way never looks gone. A bar with no volume INSIDE the series is kept;
    only the tail is cut. A frame with no traded bar comes back empty. A frame
    with no `volume` column is an error, because nothing can be said about it."""
    if "volume" not in frame.columns:
        raise ValueError("no volume column: cannot tell a traded bar from a padded one")
    traded = frame.index[(frame["volume"].fillna(0) > 0).to_numpy()] if len(frame) else []
    if not len(traded):
        return frame.iloc[0:0]
    return frame[frame.index <= traded[-1]]
