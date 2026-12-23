"""WS-06, PART 1: what each idea on the list needs, and how alike the ideas are. Measured before anything is registered.

NO RETURN IS READ HERE. For every member of an index, in every discovery and validation month, this works out each idea's
value from the closes known on the scoring day, and writes down three things about the values:
  1. the months each idea can be measured on (a month counts where at least 20 names have a value, the harness's own rule),
     and the share of the members that have one;
  2. how alike two ideas rank the stocks: the rank correlation across the names of a month, the median over the months;
  3. how much of an idea's top fifth is new each month: what a bot that held it would trade.
Whether an idea predicts anything is not in it.

THE RULE, WRITTEN BEFORE THE RUN (committed before the first run of this script). The list should test the popular
technicals with as few entries as test them fairly. So where two of GOLDEN, MAD, RSI, MACD and BOLL have a median rank
correlation of 0.90 or more, either sign, in the S&P 500, one of the two is left off the list: GOLDEN stays before MAD, and
RSI before BOLL (the ones the owner named first, or named at all). Every other pair is shown and no rule is taken from it.

THE IDEAS. Each is written so that a HIGHER value is the one predicted to do better, because the harness's top fifth is the
highest values. C is a split-adjusted close, the newest one no more than 14 days old (the platform's stale-price rule).
"Month end" is a name's last close of a calendar month. A window counts the name's own closes.
  REV1M    less the return of the last calendar month
  REVIND   REV1M less its mean over the index's members with the same two-digit SIC code (5 names or more)
  LOWVOL   less the standard deviation of the last 252 daily returns
  LOWBETA  less the slope of those 252 daily returns on SPY's
  LOWIVOL  less the standard deviation of what SPY does not explain in the last calendar month's daily returns (15 or more)
  HIGH52   C over the highest close of the last 252
  SEASON   the return of the same calendar month one year before the month held
  INDMOM   the mean return of the last six months over the members with the same two-digit SIC code (5 names or more)
  STEADY   the share of up days less the share of down days, from 252 to 21 trading days ago
  RESMOM   36 monthly returns regressed on SPY's: what is left over months 12 to 2 before the hold, over its own deviation
  GOLDEN   the 50-day average over the 200-day average, less 1 (above zero is a golden cross)
  MAD      the 21-day average over the 200-day average, less 1
  RSI      less the 14-day relative strength index (Wilder's smoothing, over the last 100 closes)
  MACD     the 12/26-day MACD line less its 9-day signal line, over C (the last 100 closes)
  BOLL     less C's distance from its 20-day average, in standard deviations of those 20 closes
  MOM      the engine's own 12-1 month momentum: a control, here to be compared with

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.ws_06.candidate_shapes sp500
    and the same with sp400: each index is a run of its own, and the two can run side by side
"""
from __future__ import annotations

import bisect
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

IDEAS = ("REV1M", "LOWVOL", "LOWBETA", "LOWIVOL", "HIGH52", "SEASON", "STEADY", "RESMOM", "GOLDEN", "MAD", "RSI", "MACD", "BOLL", "MOM")
OF_A_GROUP = ("REVIND", "INDMOM")
STALE_DAYS, MIN_NAMES, MIN_GROUP, YEAR, WARM_UP = 14, 20, 5, 252, 100
RESULTS = Path(__file__).resolve().parent / "results"


def _month_before(month: tuple[int, int], back: int) -> tuple[int, int]:
    count = month[0] * 12 + month[1] - 1 - back
    return count // 12, count % 12 + 1


def _month_ends(closes: pd.Series) -> dict:
    """{(year, month): the month's last close}, over the newest 900 closes: 37 months hold 851 at most."""
    kept = closes.iloc[-900:]
    return {(day.year, day.month): close for day, close in zip(kept.index, kept.tolist())}                    # the last one stays


def _change(ends: dict, newer: tuple, older: tuple) -> float:
    return ends[newer] / ends[older] - 1 if newer in ends and older in ends else np.nan


def _left_over(own: np.ndarray, market: np.ndarray) -> tuple[float, np.ndarray]:
    """(the slope of own on market, what the line leaves over)."""
    slope, level = np.polyfit(market, own, 1)
    return float(slope), own - level - slope * market


def _daily(closes: pd.Series) -> pd.Series:
    return pd.Series(closes.to_numpy()[1:] / closes.to_numpy()[:-1] - 1, index=closes.index[1:])


def _rsi(c: np.ndarray) -> float:
    steps = np.diff(c)
    up, down = np.clip(steps, 0, None), np.clip(-steps, 0, None)
    gain, loss = up[:14].mean(), down[:14].mean()
    for one_up, one_down in zip(up[14:], down[14:]):
        gain, loss = (13 * gain + one_up) / 14, (13 * loss + one_down) / 14
    return 100 * gain / (gain + loss) if gain + loss > 0 else np.nan


def _macd(c: np.ndarray) -> float:
    prices = pd.Series(c)
    line = prices.ewm(span=12, adjust=False).mean() - prices.ewm(span=26, adjust=False).mean()
    return float((line - line.ewm(span=9, adjust=False).mean()).iloc[-1] / c[-1])


def values(closes: pd.Series, as_of: date, spy: pd.Series | None) -> dict:
    """{idea: its value for one name on one scoring day}, not a number where the closes do not reach. `closes` hold nothing
    after the day; `spy` is SPY's closes by day (the days after the scoring day are not read), or None."""
    out = dict.fromkeys(("PAST6", *IDEAS), np.nan)
    if closes is None or not len(closes) or (as_of - closes.index[-1]).days > STALE_DAYS:
        return out
    c, ends, now = closes.to_numpy(dtype=float), _month_ends(closes), (as_of.year, as_of.month)
    out["REV1M"] = -_change(ends, now, _month_before(now, 1))
    out["PAST6"] = _change(ends, now, _month_before(now, 6))
    out["SEASON"] = _change(ends, _month_before(now, 11), _month_before(now, 12))
    if len(c) >= 20 and c[-20:].std() > 0:
        out["BOLL"] = -(c[-1] - c[-20:].mean()) / c[-20:].std()
    if len(c) >= WARM_UP:
        out["RSI"], out["MACD"] = -_rsi(c[-WARM_UP:]), _macd(c[-WARM_UP:])
    if len(c) >= 200:
        out["GOLDEN"], out["MAD"] = c[-50:].mean() / c[-200:].mean() - 1, c[-21:].mean() / c[-200:].mean() - 1
    if len(c) >= YEAR + 1:
        window = c[-(YEAR + 1):]
        out["LOWVOL"] = -(np.diff(window) / window[:-1]).std(ddof=1)
        out["HIGH52"] = c[-1] / c[-YEAR:].max()
        out["MOM"] = c[-22] / c[-(YEAR + 1)] - 1
        steps = np.diff(c[-(YEAR + 1):-21])
        out["STEADY"] = float((steps > 0).mean() - (steps < 0).mean())
    if spy is not None:
        _beside_spy(out, closes, as_of, spy.iloc[:bisect.bisect_right(spy.index, as_of)], ends, now)
    return out


def _beside_spy(out: dict, closes: pd.Series, as_of: date, spy: pd.Series, ends: dict, now: tuple) -> None:
    joined = pd.concat([_daily(closes.iloc[-(YEAR + 1):]), _daily(spy.iloc[-(YEAR + 60):])], axis=1, join="inner")
    both = joined.to_numpy()
    if len(closes) >= YEAR + 1 and len(both) >= 200:
        out["LOWBETA"] = -_left_over(both[:, 0], both[:, 1])[0]
    of_month = [i for i, day in enumerate(joined.index) if (day.year, day.month) == now]
    if len(of_month) >= 15:
        out["LOWIVOL"] = -_left_over(both[of_month, 0], both[of_month, 1])[1].std(ddof=2)
    market = _month_ends(spy)
    months = [_month_before(now, back) for back in range(35, -1, -1)]                 # the 36 months before the hold, oldest first
    own, theirs = (np.array([_change(of, month, _month_before(month, 1)) for month in months]) for of in (ends, market))
    if np.isfinite(own).all() and np.isfinite(theirs).all():
        kept = _left_over(own, theirs)[1][-12:-1]                                     # months 12 to 2 before the hold
        out["RESMOM"] = float(kept.sum() / kept.std(ddof=1)) if kept.std(ddof=1) > 0 else np.nan


def with_groups(frame: pd.DataFrame) -> pd.DataFrame:
    """One month's rows with REVIND and INDMOM, from the column `group` (blank: none)."""
    out = frame.copy()
    means = out.groupby("group")[["REV1M", "PAST6"]].transform("mean")
    sizes = out.groupby("group")[["REV1M", "PAST6"]].transform("count")
    means = means.where(sizes >= MIN_GROUP)
    out["REVIND"], out["INDMOM"] = out["REV1M"] - means["REV1M"], means["PAST6"].where(out["PAST6"].notna())
    return out


def months_kept(frame: pd.DataFrame, name: str, labels: list) -> dict:
    """The months of `labels` with at least 20 names that have the idea's value."""
    counts = frame.dropna(subset=[name]).groupby("month").size()
    kept = [label for label in labels if counts.get(label, 0) >= MIN_NAMES]
    members = frame[frame["month"].isin(kept)]
    return {"months": len(kept), "lost": len(labels) - len(kept), "first_month": kept[0] if kept else None,
            "of_members_in_those_months": round(float(members[name].notna().mean()), 4) if kept else None}


def alike(frame: pd.DataFrame, names: list) -> dict:
    """{idea: {idea: the median over the months of the rank correlation across names}}."""
    each = [rows[names].corr(method="spearman", min_periods=MIN_NAMES) for _, rows in frame.groupby("month", sort=True)]
    middle = pd.DataFrame(np.nanmedian(np.stack([one.to_numpy() for one in each]), axis=0), index=names, columns=names)
    return {one: {other: round(float(middle.loc[one, other]), 4) for other in names} for one in names}


def top_fifth_new(frame: pd.DataFrame, name: str) -> float | None:
    """The share of the top fifth that was not in it the month before, averaged over the months."""
    tops = []
    for _, rows in frame.dropna(subset=[name]).groupby("month", sort=True):
        if len(rows) >= MIN_NAMES:
            tops.append(set(rows.sort_values([name, "key"])["key"].tail(len(rows) // 5)))
    shares = [len(now - before) / len(now) for before, now in zip(tops, tops[1:])]
    return round(float(np.mean(shares)), 4) if shares else None


def measure(index: str) -> dict:
    from research.lab import loader, paths, run_settings

    lab = run_settings.for_index(index)
    months, spy = lab.months_in(), lab.spy_closes()
    facts = pd.read_parquet(paths.panels("phase1", f"universe_{index}.parquet"), columns=["month", "ticker", "sic"])
    codes = {(row.month, row.ticker): str(row.sic).zfill(4)[:2] for row in facts.itertuples() if isinstance(row.sic, str)}
    parts = []
    for month in months:
        rows = []
        for key in lab.members[month.label]:
            closes, _ = loader.segment_closes(lab.load_price_only(key), month.as_of)
            rows.append({"month": month.label, "key": key, "group": codes.get((month.label, key)), **values(closes, month.as_of, spy)})
        parts.append(with_groups(pd.DataFrame(rows)))
    frame, labels, names = pd.concat(parts, ignore_index=True), [month.label for month in months], [*IDEAS, *OF_A_GROUP]
    return {"index": index, "months_asked": [labels[0], labels[-1], len(labels)], "member_months": len(frame),
            "names_the_door_refused": dict(lab.not_loaded_price_only), "no_return_read": True,
            "history": {name: months_kept(frame, name, labels) for name in names}, "alike": alike(frame, names),
            "top_fifth_new_each_month": {name: top_fifth_new(frame, name) for name in names}}


def main(index: str) -> None:
    from research.lab import paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    got = measure(index)
    print(index, got["member_months"], "member months; written to", results.write_new(RESULTS / f"candidate_shapes_{index}.json", got).name)


if __name__ == "__main__":
    import sys

    from research.lab import pull

    with pull.no_network():
        main(*sys.argv[1:])
