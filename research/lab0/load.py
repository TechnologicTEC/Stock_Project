"""
Load what the rebuild needs for a list of names, and say which came up short.

The engine's loader wraps each fetch in `except Exception: pass`
(engine/screener_validation.py:419-427), so a bad key or a blocked source turns
into a quietly smaller universe. This one loads the same things and returns a
report naming every name that is missing filings, prices or a sector, and why.

A name with a shortfall is still loaded where it can be (empty filings, an empty
price frame), so the rebuild counts it as "not scored" instead of losing it. The
one exception is a name with no sector profile: it is left out and named, and
the caller has to supply a profile or decide to drop it.
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd

from research.lab0 import edgar_raw, sectors
from research.lab0.rebuild import NameData

_EMPTY_COLUMNS = ["open", "high", "low", "close", "volume"]


def _engine_prices(ticker: str, lo: date, hi: date):
    """Bars exactly as the engine's walk-forward loads them: through the price
    cache, in the adjustment the engine uses (screener_validation.py:420-421)."""
    from engine import price_history

    price_history.ensure_cached(ticker, lo, hi)
    return price_history.get_history_df(ticker, lo, hi)


def current_names(tickers: list[str], span_lo: date, span_hi: date, *, cik_by_ticker: dict,
                  profile_rows: list[dict], edgar_folder: Path, fetch_facts=None,
                  load_prices=None) -> tuple[dict, dict]:
    """({key: NameData}, report) for names that trade today under `tickers`.

    cik_by_ticker  from edgar_raw.ticker_map (one saved copy of SEC's list)
    profile_rows   copied `profile:<TICKER>` cache rows
    fetch_facts    cik -> companyfacts dict (default: the engine's throttled client)
    load_prices    (ticker, lo, hi) -> DataFrame (default: the engine's price cache)
    """
    load_prices = load_prices or _engine_prices
    tickers = [t.strip().upper() for t in tickers]
    profiles = sectors.profile_inputs(tickers, profile_rows)
    specs = [{"key": t, "ticker": t, "cik": cik_by_ticker.get(t), "profile": profiles.get(t)} for t in tickers]
    return _load(specs, edgar_folder, fetch_facts, lambda spec: load_prices(spec["ticker"], span_lo, span_hi))


def past_names(specs: list[dict], *, edgar_folder: Path, fetch_facts=None, load_prices) -> tuple[dict, dict]:
    """({key: NameData}, report) for past index members.

    Each spec is {"key", "ticker", "cik", "profile", ...}: the panel key (which
    is not always a ticker: "HR@2022-07-21"), the ticker the name had at the
    time, its SEC company number, and its (sector bucket, raw industry, company
    name). Nothing is looked up by ticker here, because a past member's ticker
    may be gone or belong to another company now.

    load_prices(spec) -> DataFrame. Shortfalls are reported by panel key, the
    same way as for current names."""
    return _load(specs, edgar_folder, fetch_facts, load_prices)


def _load(specs: list[dict], edgar_folder: Path, fetch_facts, load_prices) -> tuple[dict, dict]:
    report = {"n_requested": len(specs), "n_loaded": 0, "no_cik": [], "facts_error": {},
              "no_prices": [], "price_error": {}, "no_profile": []}
    names: dict[str, NameData] = {}

    for spec in specs:
        key = spec["key"]
        if not spec.get("profile"):
            report["no_profile"].append(key)
            continue

        pit: dict = {}
        if not spec.get("cik"):
            report["no_cik"].append(key)
        else:
            try:
                pit = edgar_raw.pit_from_file(
                    edgar_raw.companyfacts_path(spec["cik"], edgar_folder, fetch=fetch_facts))
            except Exception as exc:  # noqa: BLE001 - recorded by name, never swallowed
                report["facts_error"][key] = f"{type(exc).__name__}: {exc}"

        prices = pd.DataFrame(columns=_EMPTY_COLUMNS)
        try:
            loaded = load_prices(spec)
            if loaded is None or loaded.empty:
                report["no_prices"].append(key)
            else:
                prices = loaded
        except Exception as exc:  # noqa: BLE001
            report["price_error"][key] = f"{type(exc).__name__}: {exc}"

        names[key] = NameData(key=key, ticker=spec["ticker"], pit=pit, prices=prices, profile=spec["profile"])
        report["n_loaded"] += 1
    return names, report
