"""
The research rebuild loop: score every name on every date, point-in-time.

It mirrors engine/screener_validation.py:436-466 (universe_walk_forward) and
calls the very same engine functions to build and score each name:
`screener_history.historical_raw_data` and `score_reconstructed_batch`. Nothing
about a factor is re-implemented here.

It differs from the engine's loop in three ways, each on purpose:

1. **It never fetches.** Filings, prices and the sector are handed in per name
   (`NameData`). So a past index member, which today's ticker lookups cannot
   find or would confuse with a reused symbol, is scored like any other name,
   and a run cannot quietly depend on the network or on a cache's age.
2. **It never defaults a sector.** A name without a profile stops the run. The
   engine falls back to the generic curves silently (screener_history.py:86-99),
   which is the bug that mis-scored 9% of the live leaderboard.
3. **It accounts for every (name, date).** A name that cannot be scored is kept
   with the reason, and each date gets rows-in and rows-out by sector. The
   engine's loop drops those names without counting them.

Forward returns are not computed here (see research/lab0/returns.py): a score
is a fact about a date, and which return it is paired with is a separate choice.

Names are keyed by `key`, not ticker, because tickers get reused. For a current
name the key is its ticker; for a past member it is "<TICKER>@<CIK>".
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date

SCORED, NO_FUNDAMENTALS, NO_SCORE = "scored", "no_fundamentals", "no_score"


class MissingInputError(RuntimeError):
    """A name was handed in without something the rebuild refuses to guess."""


@dataclass
class NameData:
    """Everything the reconstruction needs for one name, already loaded.

    key      panel key (ticker for a current name, "<TICKER>@<CIK>" for a past one)
    ticker   the symbol, for display
    pit      first-filed fundamentals series in USD, as
             edgar_fundamentals.get_pit_fundamentals returns ({} = no filings)
    prices   daily bars indexed by date with a `close` column (may be empty,
             must not be None)
    profile  (sector bucket, raw industry, company name), as
             screener_history._profile_bits returns
    """
    key: str
    ticker: str
    pit: dict
    prices: object
    profile: tuple | None


def score_dates(names: dict[str, NameData], dates: list[date], *, adjust=None) -> tuple[list[dict], list[dict]]:
    """Score every name on every date. Returns (rows, coverage).

    rows: one dict per (name, date), sorted by date then key:
        date, key, ticker, status, score, recommendation, factors, metrics,
        sector_bucket, raw_industry
    coverage: one dict per date: n_in, n_scored, n_no_fundamentals, n_no_score,
        by_sector {bucket: {"in", "scored"}}

    Analyst and news factors are off, as in the monthly validation job
    (scripts/validate_universe.py:99,123).

    adjust(key, as_of, metrics) -> metrics, if given, is called once per name
    and date with a copy of the reconstructed fundamentals (peTTM, pbAnnual,
    psTTM, ...) and what it returns is scored in their place. It is how a
    corrected input (say a market cap fixed for splits) is scored by the same
    engine code as the original. Without it the result is the engine's own."""
    import dataclasses

    from engine import screener_history

    missing = sorted(k for k, n in names.items() if not n.profile)
    if missing:
        raise MissingInputError(
            f"{len(missing)} name(s) have no sector profile: {', '.join(missing[:20])}. "
            "Not scoring them on the default sector; supply a profile for each.")
    unpriced = sorted(k for k, n in names.items() if n.prices is None)
    if unpriced:
        raise MissingInputError(
            f"{len(unpriced)} name(s) have prices=None: {', '.join(unpriced[:20])}. "
            "Pass an empty frame for a name with no prices, or the engine would fetch.")

    rows: list[dict] = []
    coverage: list[dict] = []
    for as_of in dates:
        raw_by_key, company_names = {}, {}
        for key in sorted(names):
            name = names[key]
            built = screener_history.historical_raw_data(
                name.ticker, as_of, include_analyst=False, span_df=name.prices,
                inputs={"pit": name.pit, "profile": name.profile})
            if built is not None:
                raw, company_names[key] = built
                if adjust is not None:
                    raw = dataclasses.replace(raw, fundamentals=adjust(key, as_of, dict(raw.fundamentals)))
                raw_by_key[key] = raw

        scored = (screener_history.score_reconstructed_batch(
            raw_by_key, as_of, company_names=company_names, include_news=False)
            if raw_by_key else {})

        day = {"date": as_of, "n_in": 0, "n_scored": 0, "n_no_fundamentals": 0, "n_no_score": 0,
               "by_sector": {}}
        for key in sorted(names):
            name = names[key]
            result = scored.get(key)
            if result is None:
                status = NO_FUNDAMENTALS
            elif result["overall_score"] is None:
                status = NO_SCORE
            else:
                status = SCORED
            bucket, raw_industry, _ = name.profile
            rows.append({
                "date": as_of, "key": key, "ticker": name.ticker, "status": status,
                "score": result["overall_score"] if result else None,
                "recommendation": result["recommendation"] if status == SCORED else None,
                "factors": dict(result["factor_scores"]) if result else {},
                "metrics": dict(result["metrics"] or {}) if result else {},
                "sector_bucket": bucket, "raw_industry": raw_industry,
            })
            day["n_in"] += 1
            day[f"n_{status}"] += 1
            sector = day["by_sector"].setdefault(bucket, {"in": 0, "scored": 0})
            sector["in"] += 1
            sector["scored"] += status == SCORED
        coverage.append(day)
    return rows, coverage


def to_frame(rows: list[dict]):
    """Rows as one flat table: factor scores as f_<factor>, reconstructed
    fundamentals as m_<metric>. This is the shape saved to Parquet."""
    import pandas as pd

    from engine import screener

    flat = []
    for row in rows:
        out = {k: row[k] for k in ("date", "key", "ticker", "status", "score", "recommendation",
                                   "sector_bucket", "raw_industry")}
        for factor in screener.FACTOR_WEIGHTS:
            out[f"f_{factor}"] = row["factors"].get(factor)
        for metric, value in row["metrics"].items():
            out[f"m_{metric}"] = value
        flat.append(out)
    frame = pd.DataFrame(flat)
    factor_cols = [f"f_{factor}" for factor in screener.FACTOR_WEIGHTS]
    frame[factor_cols + ["score"]] = frame[factor_cols + ["score"]].astype("float64")
    return frame
