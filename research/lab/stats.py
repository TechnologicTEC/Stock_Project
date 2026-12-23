"""
The lab's statistics: every metric of PROGRAM.md Section 6.2 (plan task 2.15).

THE STANDARD IS THE PLATFORM'S (PROGRAM.md principle 8; registry phase-1.yaml,
conventions). A per-date Spearman rank IC across names, at least 20 names a
date; the mean over dates; t = mean / (sd / sqrt(eff)) with eff = dates x
min(step / horizon, 1), the effective number of independent dates; the bar is
the two-sided 5% Student's t at eff - 1 degrees of freedom. Never 1.96. For
overlapping holds the Newey-West t is reported beside it.

THE BAR IS THE EXACT STUDENT'S T, at every number of degrees of freedom
(the owner, 8 Dec 2026: "The lab's own tests use the exact Student's t at every
degree of freedom. P1-G1 keeps the engine's function, since it copies
production."). `students_t_bar` is scipy's figure. The engine's own function
(engine.screener_validation.t_critical) is an expansion that says of itself
it holds "from df 5 up": measured, it gives 11.30 where the exact figure is
12.71 at 1 degree of freedom, and with no degrees of freedom it returns the
normal's 1.96. A summary names both; `bar="engine"` is for what copies
production (P1-G1) and for nothing else.

Everything here is a pure function on a plain table with the columns
  date   the day a month is entered (one row a name a date)
  key    the name
  value  the feature's value (blank where it has none)
  ret    the forward return in percent (blank where there is none)
and, where a function says so, sector, market_cap or a control's column.
A blank is left out of what it is blank for. It is never filled in.

Step and horizon are in trading days on the monthly grid (21 a month).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

MIN_NAMES = 20                 # engine.screener_validation.CROSS_SECTIONAL_MIN_NAMES
ALARM_AT = 0.10                # registry phase-1.yaml, P1-G3: a mean rank IC this large, either sign, is treated as a bug until explained
ALARM_STAMP = "suspect: treat as a bug until explained"
TRADING_DAYS_A_YEAR = 252
GROUPS = 5
BARS = ("exact", "engine")     # the lab's bar, and the engine's own function for what copies production (P1-G1)
# (step, hold) in trading days where the remedy for a long hold gives a t: 63 and 126 trading days on the monthly grid,
# the two holds the second calibration run of P1-G7 tests. Every other overlapping hold is figures only (252 above all).
T_GIVEN_AT = ((21, 63), (21, 126))


# --- 1 and 2. the rank IC and its summary ----------------------------------------------------------------

def rank_ic(values, returns, *, min_names: int = MIN_NAMES) -> float | None:
    """The Spearman rank correlation of values and returns over the names that have both, as the engine
    computes it (ranks with ties averaged, then Pearson). None with fewer than `min_names` such names,
    or where either side has no spread."""
    pairs = pd.DataFrame({"value": pd.to_numeric(pd.Series(list(values)), errors="coerce"),
                          "ret": pd.to_numeric(pd.Series(list(returns)), errors="coerce")}).dropna()
    if len(pairs) < min_names:
        return None
    found = pairs["value"].rank().corr(pairs["ret"].rank())
    return float(found) if pd.notna(found) else None


def ic_by_date(frame: pd.DataFrame, *, value: str = "value", ret: str = "ret", min_names: int = MIN_NAMES) -> dict:
    """{date: rank IC} for every date with an IC."""
    out = {}
    for day, rows in frame.groupby("date", sort=True):
        found = rank_ic(rows[value], rows[ret], min_names=min_names)
        if found is not None:
            out[day] = found
    return out


def newey_west_lag(step: int, horizon: int) -> int:
    """The lag for a hold of `horizon` sampled every `step`: the number of later dates whose hold overlaps
    this one (Section 6.2 asked for a lag of at least that until 12 Dec 2026, commit a3bbc2f). It now says: "The
    platform's t and the Newey-West t at a hold longer than 21 trading days are not calibrated, and neither is asked
    for" (PROGRAM.md Section 6.2). The harness keeps both in the result file with no verdict."""
    return max(math.ceil(horizon / max(step, 1)) - 1, 0)


def newey_west_t(values, *, lag: int) -> float | None:
    """mean / its Newey-West standard error (Bartlett weights 1 - j / (lag + 1)), with the small-sample
    correction n / (n - 1), so that at lag 0 it is exactly the ordinary t. None with fewer than two
    values, with no spread, or where the long-run variance does not come out above zero."""
    x = np.asarray([float(v) for v in values], dtype="float64")
    n = len(x)
    if n < 2:
        return None
    centred = x - x.mean()
    long_run = float(centred @ centred) / n
    for j in range(1, min(lag, n - 1) + 1):
        long_run += 2.0 * (1.0 - j / (lag + 1.0)) * float(centred[j:] @ centred[:-j]) / n
    long_run *= n / (n - 1.0)
    if not long_run > 1e-18:
        return None
    return float(x.mean() / math.sqrt(long_run / n))


def students_t_bar(df: float | None, *, alpha: float = 0.05) -> float | None:
    """THE LAB'S BAR: the exact |t| a two-sided test at `alpha` must clear with `df` degrees of freedom,
    whole or not (scipy's Student's t). None where there are no degrees of freedom (`df` zero or less):
    then there is no bar, and nothing clears it."""
    if df is None or not df > 0:
        return None
    from scipy import stats as scipy_stats

    return float(scipy_stats.t.ppf(1.0 - alpha / 2.0, df))


def students_p(t: float | None, df: float | None) -> float | None:
    """The exact two-sided Student's p of a t with `df` degrees of freedom, whole or not: the level at which the t
    would sit on `students_t_bar`. None with no t or no degrees of freedom. (PROGRAM.md Section 6.4, the FDR step.)"""
    if t is None or df is None or not df > 0:
        return None
    from scipy import stats as scipy_stats

    return float(2.0 * scipy_stats.t.sf(abs(t), df))


def binomial_interval(count: int, n: int, level: float = 0.95) -> tuple[float, float]:
    """The exact (Clopper-Pearson) interval for a share: `count` of `n` INDEPENDENT tries. (the owner, 8 Dec 2026:
    "report the share clearing the bar with its 95% interval".) It is right only where the tries are
    independent: for noise features on one history of returns that is true GIVEN the history, so the
    interval is for the share that history lets through and for no other."""
    if n <= 0:
        raise ValueError("a share of no tries has no interval")
    from scipy import stats as scipy_stats

    tail = (1.0 - level) / 2.0
    low = 0.0 if count == 0 else float(scipy_stats.beta.ppf(tail, count, n - count + 1))
    high = 1.0 if count == n else float(scipy_stats.beta.ppf(1.0 - tail, count + 1, n - count))
    return low, high


def t_that_a_share_are_beyond(ts: list, share: float = 0.05, level: float = 0.95) -> dict:
    """The |t| that `share` of the features are beyond (the point of the absolute t's that many exceed, by
    numpy's own rule), which is the bar itself where a bar at that share is honest. A t of None is left
    out. With it, an interval from the ORDER of the values alone: the two ranks (counted from 1) between
    which a binomial puts that point of any distribution with confidence `level`. No shape is assumed."""
    import numpy as np
    from scipy import stats as scipy_stats

    have = np.sort(np.abs(np.asarray([t for t in ts if t is not None], dtype="float64")))
    n = len(have)
    if n == 0:
        return {"features_with_a_t": 0, "abs_t": None, "interval": None, "ranks": None}
    tail = (1.0 - level) / 2.0
    low_rank = max(int(scipy_stats.binom.ppf(tail, n, 1.0 - share)), 1)
    high_rank = min(int(scipy_stats.binom.ppf(1.0 - tail, n, 1.0 - share)) + 1, n)
    return {"features_with_a_t": n, "abs_t": float(np.quantile(have, 1.0 - share)),
            "interval": [float(have[low_rank - 1]), float(have[high_rank - 1])], "ranks": [low_rank, high_rank]}


def summarise(ics: dict, *, step: int, horizon: int, alpha: float = 0.05, bar: str = "exact") -> dict:
    """The mean of a per-date series with an honest t: the platform's (effective dates deflated for
    overlapping holds) and Newey-West's beside it, both judged against Student's t at the effective dates
    less one.

    bar   "exact": the lab's bar, `students_t_bar`. "engine": the engine's own function, for what copies
          production (gate check P1-G1). `t_bar` is the one used; `t_bar_exact` and `t_bar_engine` are both
          always given. With no bar (no degrees of freedom) nothing clears it."""
    from engine import screener_validation as validation

    if bar not in BARS:
        raise ValueError(f"the bar is {' or '.join(BARS)}, not {bar!r}")
    values = [ics[day] for day in sorted(ics)]
    n = len(values)
    lag = newey_west_lag(step, horizon)
    out = {"n_dates": n, "n_dates_eff": 0.0, "mean": None, "sd": None, "t": None, "t_bar": None, "bar": bar, "t_bar_exact": None,
           "t_bar_engine": None, "share_positive": None,
           "ic_ir": None, "ic_ir_annual": None, "significant": False, "newey_west_lag": lag, "t_newey_west": None,
           "significant_newey_west": False}
    if not n:
        return out
    mean = sum(values) / n
    out.update({"mean": mean, "share_positive": sum(v > 0 for v in values) / n})
    if n < 2:
        return out
    sd = math.sqrt(sum((v - mean) ** 2 for v in values) / (n - 1))
    eff = max(1.0, n * min(step / max(horizon, 1), 1.0))
    exact, engines = students_t_bar(eff - 1, alpha=alpha), validation.t_critical(alpha, eff - 1)
    used = exact if bar == "exact" else engines
    t = mean / (sd / math.sqrt(eff)) if sd > 0 else None
    nw = newey_west_t(values, lag=lag)
    out.update({"n_dates_eff": eff, "sd": sd, "t": t, "t_bar": used, "t_bar_exact": exact, "t_bar_engine": engines,
                "ic_ir": mean / sd if sd > 0 else None,
                "ic_ir_annual": mean / sd * math.sqrt(TRADING_DAYS_A_YEAR / step) if sd > 0 else None,
                "significant": bool(t is not None and used is not None and abs(t) > used), "t_newey_west": nw,
                "significant_newey_west": bool(nw is not None and used is not None and abs(nw) > used)})
    return out


def _month_number(year: int, month: int) -> int:
    return year * 12 + month - 1


def non_overlapping(ics: dict, *, first_month: str, step: int, horizon: int, alpha: float = 0.05) -> dict | None:
    """THE REMEDY FOR A HOLD LONGER THAN THE STEP (the owner, 8 Dec 2026, after gate P1-G7 did not pass and its
    cause was studied on noise: with so few dates neither the platform's t nor the Newey-West t is honest
    when holds overlap). "At 63 and 126 trading days: only dates whose holds do not overlap. The offset is
    fixed now, before any result: holds that start in the window's first month. The other offsets are shown
    beside it, with no verdict from them. The bar is the exact Student's t at those dates less one. At 252
    trading days: figures only. The mean IC at each offset, no t, no verdict."

    ics          {entry day: rank IC}, one a month
    first_month  THE WINDOW'S FIRST MONTH, "2021-11": given by the caller, never read from the ICs, so a
                 month with no IC cannot move the dates

    A hold of k steps (horizon / step, rounded up) is measured on every k-th CALENDAR month. Offset 0 is the
    window's first month and every k-th after it: THE FIXED OFFSET. A month with no IC is not replaced by
    its neighbour. Each offset says the month it opens on ("first_month") and the first of its months that has
    an IC ("first_month_with_a_value"; None where none has), which is later for a feature whose data starts late.

    Where a t is given (T_GIVEN_AT: the two holds the second calibration run tests), each offset has the
    ordinary t, mean / (sd / root of its dates). ONLY THE FIXED OFFSET has a bar, the exact Student's t at
    its dates less one, and a verdict. Every other long hold is figures only: the mean IC at each offset.

    None where the holds do not overlap (a hold of one step or less): there is nothing to remedy.

    SAID WITH IT: such dates are not quite apart. A quarter is not always 63 trading days, so two holds
    three months apart can share a day or two (measured in the study: 12 of 26 neighbouring pairs at 63
    trading days share 1 to 3 trading days)."""
    k = math.ceil(horizon / max(step, 1))
    if k <= 1:
        return None
    first = _month_number(int(first_month[:4]), int(first_month[5:7]))
    t_given = (step, horizon) in T_GIVEN_AT
    parts: list[dict] = [{} for _ in range(k)]
    for day in sorted(ics):
        at = _month_number(day.year, day.month) - first
        if at < 0:
            raise ValueError(f"{day} is before the window's first month, {first_month}")
        parts[at % k][day] = ics[day]

    each = []
    for offset, part in enumerate(parts):
        values = [part[day] for day in sorted(part)]
        n = len(values)
        opens = first + offset
        held = min(part) if part else None       # the first month that has a value (the owner, 23 Dec 2026); it moves no offset
        one = {"offset": offset, "first_month": f"{opens // 12:04d}-{opens % 12 + 1:02d}",
               "first_month_with_a_value": f"{held.year:04d}-{held.month:02d}" if held else None, "n_dates": n, "dates": sorted(part),
               "mean": sum(values) / n if n else None, "sd": None, "t": None, "t_bar": None, "significant": None}
        if t_given and n >= 2:
            sd = math.sqrt(sum((v - one["mean"]) ** 2 for v in values) / (n - 1))
            one["sd"] = sd
            one["t"] = one["mean"] / (sd / math.sqrt(n)) if sd > 0 else None
        if t_given and offset == 0:
            one["t_bar"] = students_t_bar(n - 1, alpha=alpha)
            one["significant"] = bool(one["t"] is not None and one["t_bar"] is not None and abs(one["t"]) > one["t_bar"])
        each.append(one)
    return {"every": k, "first_month": first_month, "fixed_offset": 0, "t_given": t_given, "by_offset": each}


def alarm(mean_ic_by_horizon: dict) -> dict:
    """{"tripped", "at"}: tripped when the mean rank IC is 0.10 or more, either sign, at any holding
    period (registry phase-1.yaml, P1-G3). `at` lists the holding periods."""
    at = [horizon for horizon, mean in mean_ic_by_horizon.items() if mean is not None and abs(mean) >= ALARM_AT - 1e-12]
    return {"tripped": bool(at), "at": at}


# --- 3 and 4. quintiles and the long-only top quintile ---------------------------------------------------

def _groups_on(rows: pd.DataFrame, groups: int) -> list[pd.DataFrame]:
    """The names of one date that have a value and a return, in `groups` parts from the lowest value to
    the highest, sizes within one of each other (the larger parts last); ties in value broken by key."""
    ordered = rows.sort_values(["value", "key"], kind="mergesort")
    size, extra = divmod(len(ordered), groups)
    out, start = [], 0
    for g in range(groups):
        stop = start + size + (1 if g >= groups - extra else 0)
        out.append(ordered.iloc[start:stop])
        start = stop
    return out


def _usable(frame: pd.DataFrame) -> pd.DataFrame:
    kept = frame.copy()
    kept["value"], kept["ret"] = pd.to_numeric(kept["value"], errors="coerce"), pd.to_numeric(kept["ret"], errors="coerce")
    return kept.dropna(subset=["value", "ret"])


def quintiles(frame: pd.DataFrame, *, groups: int = GROUPS, min_names: int = MIN_NAMES) -> dict:
    """The mean forward return of each value group less the equal-weighted mean of every usable name on
    the date, averaged over dates; whether the groups rise (or fall) in order; the top less the bottom."""
    per_date = []
    for _, rows in _usable(frame).groupby("date", sort=True):
        if len(rows) < max(min_names, groups):
            continue
        everyone = rows["ret"].mean()
        per_date.append([part["ret"].mean() - everyone for part in _groups_on(rows, groups)])
    if not per_date:
        return {"n_dates": 0, "excess_by_group": None, "top_minus_bottom": None, "rises_group_by_group": None, "falls_group_by_group": None}
    mean = [float(np.mean([row[g] for row in per_date])) for g in range(groups)]
    return {"n_dates": len(per_date), "excess_by_group": mean, "top_minus_bottom": mean[-1] - mean[0],
            "rises_group_by_group": all(b > a for a, b in zip(mean, mean[1:])),
            "falls_group_by_group": all(b < a for a, b in zip(mean, mean[1:]))}


def top_quintile(frame: pd.DataFrame, *, spy: dict | None = None, groups: int = GROUPS, min_names: int = MIN_NAMES) -> dict:
    """The long-only top group's mean return less the equal-weighted universe's, and less SPY's over the
    same hold ({date: SPY's return in percent}), averaged over dates. A date SPY has no return for is
    left out of the SPY figure and counted."""
    over_universe, over_spy, top_series = [], [], {}
    for day, rows in _usable(frame).groupby("date", sort=True):
        if len(rows) < max(min_names, groups):
            continue
        top = _groups_on(rows, groups)[-1]["ret"].mean()
        top_series[day] = float(top - rows["ret"].mean())
        over_universe.append(top - rows["ret"].mean())
        if spy is not None and spy.get(day) is not None and spy[day] == spy[day]:
            over_spy.append(top - spy[day])
    return {"n_dates": len(over_universe), "over_universe": float(np.mean(over_universe)) if over_universe else None,
            "over_spy": float(np.mean(over_spy)) if over_spy else None, "dates_with_spy": len(over_spy),
            "over_universe_by_date": top_series}


def ties_at_the_edges(frame: pd.DataFrame, *, with_a_return: bool = True, groups: int = GROUPS, min_names: int = MIN_NAMES) -> dict:
    """In how many months equal values cross the edge of a value group (the owner, 23 Dec 2026: "Ties: change no figure. The
    report says in how many months equal values cross the edge of a fifth."): the last value of one group is the first of
    the next, so the ticker decided which of the names of that value is in which group (`_groups_on`).

    {"n_dates": the months that have groups, "any_edge": those where it happens at one edge or more, "top_edge": those
    where it happens at the edge of the top group}. Counted on the names the groups are made of: those with a value and
    a return (the quintiles, the top quintile), or, with_a_return=False, those with a value (the turnover)."""
    if with_a_return:
        kept = _usable(frame)
    else:
        kept = frame.assign(value=pd.to_numeric(frame["value"], errors="coerce")).dropna(subset=["value"])
    n_dates = any_edge = top_edge = 0
    for _, rows in kept.groupby("date", sort=True):
        if len(rows) < max(min_names, groups):
            continue
        parts = _groups_on(rows, groups)
        crossed = [bool(low["value"].iloc[-1] == high["value"].iloc[0]) for low, high in zip(parts, parts[1:])]
        n_dates, any_edge, top_edge = n_dates + 1, any_edge + any(crossed), top_edge + crossed[-1]
    return {"n_dates": n_dates, "any_edge": any_edge, "top_edge": top_edge}


# --- 6. turnover and its cost -----------------------------------------------------------------------------

def turnover(frame: pd.DataFrame, *, step: int, cost_bps_per_side: float, groups: int = GROUPS, min_names: int = MIN_NAMES) -> dict:
    """The share of the top value group that is new since the date before, by date and on average, and
    what it costs a year: each replaced holding is sold and bought, `cost_bps_per_side` each way, at
    every one of the year's rebalances. The top group is of the names with a value (a return is not
    needed to hold a name)."""
    kept = frame.copy()
    kept["value"] = pd.to_numeric(kept["value"], errors="coerce")
    kept = kept.dropna(subset=["value"])
    tops = {}
    for day, rows in kept.groupby("date", sort=True):
        if len(rows) >= max(min_names, groups):
            tops[day] = set(_groups_on(rows, groups)[-1]["key"])
    days = sorted(tops)
    by_date = {day: 1.0 - len(tops[day] & tops[before]) / len(tops[day]) for before, day in zip(days, days[1:])}
    if not by_date:
        return {"by_date": {}, "mean": None, "cost_drag_pct_a_year": None, "cost_bps_per_side": cost_bps_per_side}
    mean = float(np.mean(list(by_date.values())))
    return {"by_date": by_date, "mean": mean, "cost_bps_per_side": cost_bps_per_side,
            "cost_drag_pct_a_year": cost_drag(mean, cost_bps_per_side, step=step)}


def cost_drag(mean_turnover: float | None, cost_bps_per_side: float, *, step: int) -> float | None:
    """What a mean turnover costs a year, in percent: each replaced holding is sold and bought,
    `cost_bps_per_side` each way, at every one of the year's rebalances. None with no turnover figure."""
    if mean_turnover is None:
        return None
    return mean_turnover * 2.0 * cost_bps_per_side / 100.0 * (TRADING_DAYS_A_YEAR / step)


# --- 7. what a feature adds beyond its controls ----------------------------------------------------------

def residual(frame: pd.DataFrame, *, controls: list[str]) -> pd.DataFrame:
    """The table with `value` replaced by what the controls do not explain. On each date, among the names
    that have the value and every control, the value's rank is fitted on the controls' ranks (least
    squares with a constant) and the residual is the new value. Its IC is the feature's incremental IC.
    A name missing any of them is left out; a date with too few names to fit is left out."""
    parts = []
    for _, rows in frame.groupby("date", sort=True):
        usable = rows.copy()
        for column in ("value", *controls):
            usable[column] = pd.to_numeric(usable[column], errors="coerce")
        usable = usable.dropna(subset=["value", *controls])
        if len(usable) < len(controls) + 2:
            continue
        ranks = usable[["value", *controls]].rank().to_numpy(dtype="float64")
        design = np.column_stack([np.ones(len(usable)), ranks[:, 1:]])
        fitted, *_ = np.linalg.lstsq(design, ranks[:, 0], rcond=None)
        left = ranks[:, 0] - design @ fitted
        usable["value"] = np.where(np.abs(left) < 1e-9, 0.0, left)      # ranks are whole and half numbers: less than this is rounding
        parts.append(usable)
    return pd.concat(parts) if parts else frame.iloc[0:0].copy()


# --- 8. stability -----------------------------------------------------------------------------------------

def three_year_blocks(days) -> dict:
    """{date: "2016-2018"}: each date's three-year block, counted from the year of the first date."""
    days = sorted(days)
    if not days:
        return {}
    first = days[0].year
    return {day: (lambda start: f"{start}-{start + 2}")(first + 3 * ((day.year - first) // 3)) for day in days}


def by_group(ics: dict, group_of: dict, *, step: int, horizon: int) -> dict:
    """{group: summarise of the ICs of its dates}. A date with no group is left out."""
    names = sorted({group_of[day] for day in ics if day in group_of}, key=str)
    return {name: summarise({day: ic for day, ic in ics.items() if group_of.get(day) == name}, step=step, horizon=horizon)
            for name in names}


def market_direction(frame: pd.DataFrame) -> dict:
    """{date: "up" or "down"} by the equal-weighted mean return of the date's names. A date with no
    return at all has no direction."""
    out = {}
    for day, rows in frame.groupby("date", sort=True):
        returns = pd.to_numeric(rows["ret"], errors="coerce").dropna()
        if len(returns):
            out[day] = "up" if returns.mean() > 0 else "down"
    return out


def ic_by_sector(frame: pd.DataFrame, *, min_names: int = MIN_NAMES) -> dict:
    """{sector: {date: rank IC among the sector's names}}. A sector with too few names on every date has
    an empty entry: it is shown, not hidden."""
    return {sector: ic_by_date(rows, min_names=min_names) for sector, rows in frame.groupby("sector", sort=True)}


# --- sector-neutral and size-neutral versions (PROGRAM.md Section 6.1) ------------------------------------

def neutral(frame: pd.DataFrame, *, by: str, min_group: int = 5) -> tuple[pd.DataFrame, int]:
    """(table, names left out): the comparison made INSIDE groups. Inside each date and group (`by`: a
    column, the sector or a size group) with at least `min_group` usable names, the value is replaced by
    its rank scaled to 0..1 and the return by its difference from the group's mean. Phase 0's rule for
    the sector-neutral figure (research.lab0.stats.sector_neutral). Names in a smaller group, or with no
    group, are left out and counted."""
    kept = _usable(frame)
    parts, left_out = [], int(kept[by].isna().sum())
    for _, rows in kept.dropna(subset=[by]).groupby(["date", by], sort=True):
        if len(rows) < min_group:
            left_out += len(rows)
            continue
        rows = rows.copy()
        rows["value"] = (rows["value"].rank() - 1.0) / (len(rows) - 1.0)
        rows["ret"] = rows["ret"] - rows["ret"].mean()
        parts.append(rows)
    return (pd.concat(parts) if parts else kept.iloc[0:0].copy()), left_out


def size_groups(frame: pd.DataFrame, *, groups: int = GROUPS) -> pd.Series:
    """Each row's size group on its date: 1 (the smallest fifth by market cap) to `groups`; None where
    there is no market cap. Parts within one name of each other in size, the larger parts last."""
    out = pd.Series([None] * len(frame), index=frame.index, dtype="object")
    for _, rows in frame.groupby("date", sort=True):
        sized = rows.assign(market_cap=pd.to_numeric(rows["market_cap"], errors="coerce")).dropna(subset=["market_cap"])
        ordered = sized.sort_values(["market_cap", "key"], kind="mergesort")
        size, extra = divmod(len(ordered), groups)
        start = 0
        for g in range(groups):
            stop = start + size + (1 if g >= groups - extra else 0)
            out.loc[ordered.index[start:stop]] = g + 1
            start = stop
    return out


# --- 9. coverage ------------------------------------------------------------------------------------------

def _share(rows: pd.DataFrame) -> dict:
    names = int(len(rows))
    have = int(pd.to_numeric(rows["value"], errors="coerce").notna().sum())
    return {"names": names, "with_a_value": have, "pct": round(100.0 * have / names, 1) if names else None}


def coverage(frame: pd.DataFrame) -> dict:
    """The share of the names that have a value: {"all", "by_date", "by_sector"}. Every row of the table
    is a name the feature was asked for; a blank value is a name it could not be computed for."""
    out = {"all": _share(frame), "by_date": {day: _share(rows) for day, rows in frame.groupby("date", sort=True)}}
    if "sector" in frame.columns:
        out["by_sector"] = {sector: _share(rows) for sector, rows in frame.groupby("sector", sort=True)}
    return out


# --- 10. exposure to known factors ------------------------------------------------------------------------

def factor_exposure(series: dict, factors: dict | None) -> dict:
    """A least-squares fit of a per-date return series on known factors' returns over the same holds:
    {"computed", "alpha", "betas", "t", "r_squared", "n_dates"}. factors: {date: {factor: return}}.
    Not computed without the factor file, or unless there are more dates than things to fit (the factors
    and the constant)."""
    if factors is None:
        return {"computed": False, "why": "no factor file"}
    days = sorted(day for day in series if day in factors and series[day] is not None)
    names = sorted({name for day in days for name in factors[day]})
    if len(days) <= len(names) + 1:
        return {"computed": False, "why": f"{len(days)} dates for {len(names)} factors: too few to fit"}
    y = np.asarray([series[day] for day in days], dtype="float64")
    x = np.column_stack([np.ones(len(days))] + [[factors[day][name] for day in days] for name in names])
    fitted, *_ = np.linalg.lstsq(x, y, rcond=None)
    left = y - x @ fitted
    spread = float(((y - y.mean()) ** 2).sum())
    dof = len(days) - x.shape[1]
    t = {}
    if dof > 0 and float(left @ left) > 1e-18:
        covariance = float(left @ left) / dof * np.linalg.pinv(x.T @ x)
        errors = np.sqrt(np.diag(covariance))
        t = {name: float(fitted[i] / errors[i]) if errors[i] > 0 else None for i, name in enumerate(["alpha", *names])}
    return {"computed": True, "alpha": float(fitted[0]), "betas": {name: float(fitted[i + 1]) for i, name in enumerate(names)},
            "t": t, "r_squared": 1.0 - float(left @ left) / spread if spread > 0 else None, "n_dates": len(days)}
