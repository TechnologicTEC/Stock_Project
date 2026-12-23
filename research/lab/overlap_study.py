"""
The measures of the study of gate P1-G7's cause (the owner, 8 Dec 2026; registry
phase-1.yaml, decisions_added_8_dec_2026). A STUDY OF THE TOOL ON NOISE. None
of this is a rule of the lab: research.lab.stats is the rule, and nothing here
changes it or is read by the harness.

P1-G7 found that at 63 trading days on the monthly grid the platform's t lets
too few random features through and the Newey-West t, for sticky ones, too
many. The study measures plain and sticky noise at 63, 126 and 252 trading
days:
  (a) the platform's t                       research.lab.stats.summarise
  (b) the Newey-West t as built              the same: Bartlett weights at the
                                             overlap lag
  (c) equal weights at the overlap lag       long_run_t(weights="equal"), the
                                             Hansen-Hodrick estimate
  (d) Newey-West at longer lags              research.lab.stats.newey_west_t
                                             at longer_lags
  (e) only dates whose holds do not overlap  by_offset, then the ordinary t
  and each feature's IC autocorrelation at lags 1 to 6 (autocorrelations),
  with what the overlap alone gives beside it (overlap_alone).

THE SEED is 63126252, registered before any number was drawn from it. The
noise is the calibration's own (research.lab.calibration.draw, its order).

MADE-UP RETURNS (the study's second arm). For feature number i:
  numpy.random.default_rng([seed, 1, i]).standard_normal((days, names))
one number for every trading day AFTER the first entry day, in order, and
every name of the draw, in the draw's order. A name's return over a hold
entered at the close of day e is the sum of its numbers for the `hold`
trading days after e. So two holds share exactly the days they overlap and
nothing else, and no feature shares a market with another. A rank IC does not
change with the scale of a return, so the scale is left at 1.

No real price is read here. The returns of the first arm come through the
lab's one door, in the script.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from research.lab import calibration, stats

SEED = 63126252               # registry phase-1.yaml, decisions_added_8_dec_2026: written there before any number was drawn
N_FEATURES = 400
STEP = 21
HOLDS = (63, 126, 252)
CONTROL_HOLD = 21               # where the gate passed
LAGS_SHOWN = 6
WEIGHTS = ("bartlett", "equal")


def long_run_t(values, *, lag: int, weights: str) -> float | None:
    """mean / the standard error from a long-run variance that counts the autocovariances up to `lag`.

    "bartlett"  the lab's Newey-West t itself (research.lab.stats.newey_west_t): the autocovariance at
                lag j is weighted 1 - j / (lag + 1)
    "equal"     Hansen and Hodrick's: every autocovariance up to the lag counts in full. With the same
                small-sample correction n / (n - 1), so that at lag 0 both are the ordinary t.
    None with fewer than two values, with no spread, or where the long-run variance does not come out
    above zero. With equal weights that can happen on real numbers; with Bartlett's it cannot."""
    if weights not in WEIGHTS:
        raise ValueError(f"the weights are {' or '.join(WEIGHTS)}, not {weights!r}")
    if weights == "bartlett":
        return stats.newey_west_t(values, lag=lag)
    x = np.asarray([float(v) for v in values], dtype="float64")
    n = len(x)
    if n < 2:
        return None
    centred = x - x.mean()
    long_run = float(centred @ centred) / n
    for j in range(1, min(lag, n - 1) + 1):
        long_run += 2.0 * float(centred[j:] @ centred[:-j]) / n
    long_run *= n / (n - 1.0)
    if not long_run > 1e-18:
        return None
    return float(x.mean() / math.sqrt(long_run / n))


def longer_lags(step: int, horizon: int) -> list[int]:
    """The lags longer than the overlap lag that the study tries, fixed in CHANGELOG.md before the run.
    With k the hold in steps and the overlap lag k - 1: one and a half times the overlap lag (rounded
    up), twice it, and 2k - 1, 3k - 1 and 4k - 1 (the overlap lag of a hold two, three and four times
    as long). [] where the holds do not overlap."""
    k = math.ceil(horizon / max(step, 1))
    overlap = stats.newey_west_lag(step, horizon)
    if overlap == 0:
        return []
    return sorted({lag for lag in (math.ceil(1.5 * overlap), 2 * overlap, 2 * k - 1, 3 * k - 1, 4 * k - 1) if lag > overlap})


def autocorrelations(values, *, lags: int = LAGS_SHOWN) -> list:
    """The sample autocorrelation of a series at lags 1 to `lags`: the autocovariance at the lag over the
    variance, both about the series' own mean and both divided by the number of values. None at a lag
    with no pair of values that far apart, and at every lag for a series with no spread."""
    x = np.asarray([float(v) for v in values], dtype="float64")
    n = len(x)
    centred = x - x.mean() if n else x
    spread = float(centred @ centred) if n else 0.0
    if n < 2 or not spread > 1e-18:
        return [None] * lags
    return [float(centred[j:] @ centred[:-j]) / spread if j < n else None for j in range(1, lags + 1)]


def overlap_alone(step: int, horizon: int, *, lags: int = LAGS_SHOWN) -> list[float]:
    """What the overlap of the holds alone gives a feature that does not change, where returns have no
    memory: two holds `lag` steps apart share 1 - lag x step / horizon of their days, and nothing once
    they are a hold apart."""
    return [max(0.0, 1.0 - lag * step / horizon) for lag in range(1, lags + 1)]


def _month_number(label: str) -> int:
    return int(label[:4]) * 12 + int(label[5:7])


def by_offset(ics: dict, month_of: dict, k: int) -> list[dict]:
    """A per-date series split into the `k` series of every k-th month: [{date: IC}] for offsets 0 to
    k - 1, the first holding the series' first month. Counted in CALENDAR months (month_of: {date: its
    month, "2022-01"}), so a month with no IC does not shift the ones after it. Holds of k months entered
    k months apart do not overlap."""
    parts: list[dict] = [{} for _ in range(k)]
    if not ics:
        return parts
    first = min(_month_number(month_of[day]) for day in ics)
    for day in sorted(ics):
        parts[(_month_number(month_of[day]) - first) % k][day] = ics[day]
    return parts


def made_up_cumulative(seed: int, feature: int, n_days: int, n_names: int) -> np.ndarray:
    """One feature's made-up market, in THE ORDER of this module's docstring: row t, column j is the sum
    of name j's numbers for the first t trading days after the first entry day. Row 0 is zero."""
    daily = np.random.default_rng([seed, 1, feature]).standard_normal((n_days, n_names))
    return np.vstack([np.zeros((1, n_names)), np.cumsum(daily, axis=0)])


def made_up_returns(cumulative: np.ndarray, entry_at, name_at, hold: int, real) -> np.ndarray:
    """The made-up return of each row: the name's numbers for the `hold` trading days after its entry day,
    added up. entry_at: the entry day's place, counted in trading days from the first entry day;
    name_at: the name's place in the draw; real: the real return of the row, read only for whether there
    is one, so that a cell with no real return has no made-up one either. A hold that runs past the
    made-up days is an error, never a shorter sum."""
    entry_at, name_at = np.asarray(entry_at, dtype="int64"), np.asarray(name_at, dtype="int64")
    days = cumulative.shape[0] - 1
    if len(entry_at) and int(entry_at.max()) + hold > days:
        raise ValueError(f"a hold of {hold} trading days entered on day {int(entry_at.max())} runs past the {days} made-up days")
    out = cumulative[entry_at + hold, name_at] - cumulative[entry_at, name_at]
    return np.where(np.isnan(np.asarray(real, dtype="float64")), np.nan, out)


def ic_series(drawn, kind: str, table: pd.DataFrame, *, ret_of=None, min_names: int = stats.MIN_NAMES) -> list[dict]:
    """{date: rank IC} for every random feature of one kind, on a returns table of one holding period
    (research.lab.calibration.returns_table). The harness's own function for the rank IC
    (research.lab.stats.ic_by_date), as research.lab.calibration.summaries uses it; this keeps the series
    where that keeps its summary. ret_of(i): the returns to use for feature i in the table's row order,
    in place of the table's own (the made-up arm)."""
    if kind not in calibration.KINDS:
        raise ValueError(f"a random feature is plain or sticky, not {kind!r}")
    month_at = {label: m for m, label in enumerate(drawn.labels)}
    name_at = {key: j for j, key in enumerate(drawn.names)}
    m = np.asarray([month_at[label] for label in table["month"]], dtype="int64")
    j = np.asarray([name_at[key] for key in table["key"]], dtype="int64")
    base = table[["date", "key", "ret"]].copy()
    out = []
    for i in range(drawn.plain.shape[0]):
        if ret_of is not None:
            base["ret"] = ret_of(i)
        base["value"] = drawn.plain[i, m, j] if kind == "plain" else drawn.sticky[i, j]
        out.append(stats.ic_by_date(base, min_names=min_names))
    return out


def _tally(ts: list, bar: float, bar_at_dates: float) -> dict:
    have = [t for t in ts if t is not None]
    return {"clear": sum(abs(t) > bar for t in have),
            "clear_at_students_t_at_the_dates_less_one": sum(abs(t) > bar_at_dates for t in have),
            "no_t": len(ts) - len(have),
            "sd_of_the_t": float(np.std(have, ddof=1)) if len(have) > 1 else None,
            "abs_t_that_5pct_are_beyond": float(np.quantile(np.abs(have), 0.95)) if have else None}


def measures(series: list[dict], month_of: dict, *, step: int, horizon: int, exact=None) -> dict:
    """Every measure of the study for the features of one kind at one hold, from their IC series
    ([{date: IC}], one a feature; month_of: {date: its month}).

    "clear" is always against THE BAR AS BUILT: Student's t at the effective dates less one, from the
    engine's own function (research.lab.stats.summarise). Beside it, with no pass mark: the count against
    Student's t at the dates less one, the spread of the t over the features (1.0 where a t is honest)
    and the |t| that 5% of the features are beyond (the bar that would let through exactly 5%).
    (e) is the ordinary t on every k-th month, against Student's t at THOSE dates less one.
    exact(df): the exact two-sided 5% Student's t, if the caller has one (scipy); then (e) is also
    counted against it, and the exact bar at the effective dates less one is given."""
    from engine import screener_validation as validation

    # bar="engine", here and below: the study ran on 8 Dec 2026 against the bar as it was then built, the engine's own
    # function. The lab's bar became the exact Student's t later that day; this keeps what the study measured.
    summaries = [stats.summarise(one, step=step, horizon=horizon, bar="engine") for one in series]
    dates = {one["n_dates"] for one in summaries}
    if len(dates) != 1:
        raise ValueError(f"the features do not have an IC on the same number of dates: {sorted(dates)}")
    n, eff, bar = summaries[0]["n_dates"], summaries[0]["n_dates_eff"], summaries[0]["t_bar"]
    overlap = stats.newey_west_lag(step, horizon)
    k = math.ceil(horizon / max(step, 1))
    bar_at_dates = validation.t_critical(0.05, n - 1)
    values = [[one[day] for day in sorted(one)] for one in series]
    bars = {"as_built": bar, "students_t_at_the_dates_less_one": bar_at_dates}
    if exact is not None:
        bars["exact_students_t_at_the_same_degrees_of_freedom"] = exact(eff - 1)

    not_overlapping = None
    if k > 1:
        split = [by_offset(one, month_of, k) for one in series]
        each = []
        for offset in range(k):
            own = [stats.summarise(parts[offset], step=horizon, horizon=horizon, bar="engine") for parts in split]
            counted = {one["n_dates"] for one in own}
            if len(counted) != 1:
                raise ValueError(f"offset {offset}: the features do not have an IC on the same number of dates: {sorted(counted)}")
            ts = [one["t"] for one in own]
            have = [t for t in ts if t is not None]
            item = {"offset": offset, "dates": own[0]["n_dates"], "degrees_of_freedom": own[0]["n_dates"] - 1, "bar": own[0]["t_bar"],
                    "clear": sum(bool(one["significant"]) for one in own), "no_t": len(ts) - len(have),
                    "sd_of_the_t": float(np.std(have, ddof=1)) if len(have) > 1 else None}
            if exact is not None:
                item["bar_exact"] = exact(item["degrees_of_freedom"]) if item["dates"] >= 2 else None
                item["clear_at_the_exact_bar"] = sum(abs(t) > item["bar_exact"] for t in have) if item["bar_exact"] is not None else 0
            each.append(item)
        not_overlapping = {"every": k, "by_offset": each, "mean_clear": sum(item["clear"] for item in each) / k}

    auto = np.array([[np.nan if r is None else r for r in autocorrelations(one)] for one in values], dtype="float64")
    means = [one["mean"] for one in summaries]
    return {
        "features": len(series), "dates": n, "independent_dates": eff, "overlap_lag": overlap, "bars": bars,
        "mean_ic": {"mean_over_the_features": float(np.mean(means)), "sd_over_the_features": float(np.std(means, ddof=1))},
        "a_the_platforms_t": _tally([one["t"] for one in summaries], bar, bar_at_dates),
        "b_newey_west_as_built": _tally([one["t_newey_west"] for one in summaries], bar, bar_at_dates),
        "c_equal_weights_at_the_overlap_lag": _tally([long_run_t(one, lag=overlap, weights="equal") for one in values], bar, bar_at_dates),
        "d_newey_west_at_longer_lags": {lag: _tally([stats.newey_west_t(one, lag=lag) for one in values], bar, bar_at_dates)
                                        for lag in longer_lags(step, horizon)},
        "e_dates_whose_holds_do_not_overlap": not_overlapping,
        "autocorrelation_of_the_ic_at_lags_1_to_6": {
            "mean": [float(v) for v in np.nanmean(auto, axis=0)], "lower_quartile": [float(v) for v in np.nanquantile(auto, 0.25, axis=0)],
            "median": [float(v) for v in np.nanmedian(auto, axis=0)], "upper_quartile": [float(v) for v in np.nanquantile(auto, 0.75, axis=0)],
            "the_overlap_alone_gives": overlap_alone(step, horizon)},
    }
