"""
The four existing factors and their composite, wrapped (plan task 2.14).

Nothing about a factor is written here. The scores come from the engine's own
reconstruction and scoring functions, called through Phase 0's rebuild loop
(research.lab0.rebuild.score_dates), on what the loader hands over
(research.lab.loader.Handed). What this adds is the market cap the valuation
factor reads, in three named versions:

  "engine"         the engine's own: the split-adjusted close times the share
                   count as first reported. What the monthly validation job
                   measures (gate check P1-G1).
  "phase0"         Phase 0's registered correction (research.lab0.market_cap
                   .correction, registry WS00-S1): the close as traded times
                   the count, the count scaled by every split after the day
                   it describes. What Phase 0's saved panels hold.
  "phase0 fixed"   the same with the split scaling fixed (research.lab
                   .market_cap.phase0_correction_fixed): a split the count
                   already stands on is not applied again. What the one-time
                   2016-2021 test uses (WS00-H2016, split_scaling_fixed).

The steps are Phase 0's own (ws-00/build_return_panel.py, lines 155 to 183),
one month at a time: the correction factor k for each name; the engine's
scores; the scores again with P/E, P/B and P/S multiplied by k for the names
where k is not 1; a k within 0.002 of 1 is rounding and is not applied.

The table has Phase 0's columns: `score` and `f_valuation` are the engine's
own; `score_corrected` and `f_valuation_corrected` use the corrected market
cap; growth, profitability and momentum do not read market cap.
"""
from __future__ import annotations

from datetime import date, timedelta

import pandas as pd

from research.lab.features.interface import Feature, Label

MARKET_CAPS = ("engine", "phase0", "phase0 fixed")
SAME = 0.002                                  # ws-00/s1_split_test.SAME: |k - 1| under this is rounding
FACTORS = ("valuation", "growth", "profitability", "momentum")
COLUMNS = ("date", "key", "ticker", "status", "sector_bucket", "score", "score_corrected", "f_valuation_corrected", "k",
           "f_valuation", "f_growth", "f_profitability", "f_momentum")


def _correction(market_cap: str):
    if market_cap == "phase0":
        from research.lab0 import market_cap as phase0_cap

        return phase0_cap.correction
    from research.lab import market_cap as lab_cap

    return lab_cap.phase0_correction_fixed


def score_names(handed: dict, as_of: date, *, market_cap: str, left_out: list | None = None) -> pd.DataFrame:
    """One month's scores for the names handed over ({key: research.lab.loader.Handed}), one row a name,
    in key order, with COLUMNS.

    left_out   a list that is given the keys with no sector profile. They are not scored: the engine
               would put them on the generic curves without saying so (the bug that mis-scored 9% of
               the leaderboard), and Phase 0 left them out the same way."""
    if market_cap not in MARKET_CAPS:
        raise ValueError(f"the market cap is one of {', '.join(MARKET_CAPS)}, not {market_cap!r}")
    from engine import screener
    from research.lab0 import market_cap as phase0_cap
    from research.lab0 import rebuild

    names = {}
    for key in sorted(handed):
        got = handed[key]
        if not got.profile:
            if left_out is not None:
                left_out.append(key)
            continue
        names[key] = rebuild.NameData(key=key, ticker=got.ticker, pit=got.pit, prices=got.prices, profile=got.profile)
    if not names:
        return pd.DataFrame(columns=list(COLUMNS))

    factor_for: dict[str, float] = {}
    if market_cap != "engine":
        correction = _correction(market_cap)
        lookback = timedelta(days=screener.MOMENTUM_LOOKBACK_DAYS)
        for key in names:
            got = handed[key]
            if not len(got.prices) or got.prices.index[-1] < as_of - lookback:
                continue                      # no price the engine would use that day: it computed no market cap either
            found = correction(got.pit.get("shares", []), as_of, list(got.splits), raw_close=got.raw_close,
                               engine_close=float(got.prices["close"].iloc[-1]))
            if found and abs(found["k"] - 1.0) >= SAME:
                factor_for[key] = found["k"]

    engine_rows, _ = rebuild.score_dates(names, [as_of])
    frame = rebuild.to_frame(engine_rows)
    frame["score_corrected"], frame["f_valuation_corrected"] = frame["score"], frame["f_valuation"]
    if factor_for:
        corrected_rows, _ = rebuild.score_dates({key: names[key] for key in factor_for}, [as_of],
                                                adjust=lambda key, _day, metrics: phase0_cap.scale(metrics, factor_for[key]))
        again = rebuild.to_frame(corrected_rows).set_index("key")
        touched = frame["key"].isin(factor_for)
        frame.loc[touched, "score_corrected"] = frame.loc[touched, "key"].map(again["score"])
        frame.loc[touched, "f_valuation_corrected"] = frame.loc[touched, "key"].map(again["f_valuation"])
    frame["k"] = [factor_for.get(key, 1.0) for key in frame["key"]]
    return frame[list(COLUMNS)].reset_index(drop=True)


_PAPERS = {
    "composite": "the platform's own score; PROGRAM.md Section 2",
    "valuation": "Fama and French (1992); Basu (1977)",
    "growth": "Lakonishok, Shleifer and Vishny (1994) for the caution; the platform's own definition",
    "profitability": "Novy-Marx (2013)",
    "momentum": "Jegadeesh and Titman (1993)",
}
_INPUTS = {
    "composite": ("SEC filings", "prices", "share count", "sector"),
    "valuation": ("SEC filings", "prices", "share count", "sector"),
    "growth": ("SEC filings",),
    "profitability": ("SEC filings",),
    "momentum": ("prices",),
}


_MADE: list[Feature] = []                     # every feature `features` has made in this process


def is_own(feature) -> bool:
    """Whether this is one of the existing score's own features: one that `features` made, the object itself. (the owner,
    12 Dec 2026: "The other purposes accept only the existing score's own features (features/existing); any other
    feature under another purpose is refused, so no new feature can skip the registry.") A feature that carries an
    existing feature's label, or is put together again from its parts, is not one of them."""
    return any(feature is made for made in _MADE)


def features(market_cap: str) -> dict[str, Feature]:
    """{"composite", "valuation", "growth", "profitability", "momentum"}: the existing score and its
    four factors as features, on one version of the market cap. The five share one scoring run a
    month."""
    if market_cap not in MARKET_CAPS:
        raise ValueError(f"the market cap is one of {', '.join(MARKET_CAPS)}, not {market_cap!r}")
    corrected = market_cap != "engine"
    column = {"composite": "score_corrected" if corrected else "score",
              "valuation": "f_valuation_corrected" if corrected else "f_valuation",
              "growth": "f_growth", "profitability": "f_profitability", "momentum": "f_momentum"}

    def table(view) -> pd.DataFrame:
        return view.remember(("existing scores", market_cap), lambda: score_names(
            {key: view.name(key) for key in view.keys()}, view.as_of, market_cap=market_cap).set_index("key"))

    def make(name: str) -> Feature:
        label = Label(id=f"WS00-{name.upper()}-{market_cap.replace(' ', '-')}", workstream="ws-00", inputs=_INPUTS[name],
                      lag_rule="filings by the day they were filed; the close of the as-of day; nothing later is handed over",
                      expected_sign=1, literature_ref=_PAPERS[name])
        return Feature(label, lambda view, as_of, name=name: table(view)[column[name]].astype("float64"))

    made = {name: make(name) for name in column}
    _MADE.extend(made.values())
    return made
