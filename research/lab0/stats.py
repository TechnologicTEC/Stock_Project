"""
Research statistics.

The numbers that decide anything come from the engine's own code, so research
and the monthly validation cannot drift apart:

- the per-date rank IC is `engine.screener_validation.per_date_ics`;
- the effective number of independent dates is the engine's formula
  (screener_validation.py:733): n_dates * min(step / horizon, 1);
- the bar is Student's t at those dates less one (`t_critical`), never 1.96.

Added here, because the engine has no committed code for them:

- `ic_by_date` keeps each IC with its date (the engine returns a bare list), so
  two measurements can be paired date by date;
- `paired` is the per-date difference between two IC series, on their common
  dates, judged against the same bar. Two noisy series that move together can
  differ by a small steady amount that neither level alone could show;
- `group_returns` is the forward return of the top and bottom score groups over
  the equal-weight universe on the same date.

Points have the engine's shape: {"date", "ticker", "score", "forward_return_pct",
"factors": {...}}.
"""
from __future__ import annotations

import math


def ic_by_date(points: list[dict], *, factor: str | None = None, min_names: int = 20) -> dict:
    """{date: rank IC} for every date with at least `min_names` usable names."""
    from engine import screener_validation as validation

    by_date: dict = {}
    for point in points:
        by_date.setdefault(point["date"], []).append(point)
    out = {}
    for day in sorted(by_date):
        ics = validation.per_date_ics(by_date[day], factor=factor, min_names=min_names)
        if ics:
            out[day] = ics[0]
    return out


def summarise(by_date: dict, *, step_days: int, horizon_days: int) -> dict:
    """Mean of a per-date series with an honest t: effective dates deflated for
    overlapping returns, bar from Student's t at those dates less one."""
    from engine import screener_validation as validation

    values = [by_date[d] for d in sorted(by_date)]
    n = len(values)
    out = {"n_dates": n, "n_dates_eff": 0.0, "mean": None, "sd": None, "t_stat": None,
           "t_bar": None, "hit_rate": None, "significant": False}
    if n < 2:
        return out
    mean = sum(values) / n
    sd = math.sqrt(sum((v - mean) ** 2 for v in values) / (n - 1))
    eff = max(1.0, n * min(step_days / max(horizon_days, 1), 1.0))
    bar = validation.t_critical(validation.SIGNIFICANCE_ALPHA, eff - 1)
    t_stat = mean / (sd / math.sqrt(eff)) if sd > 0 else None
    out.update({"n_dates_eff": eff, "mean": mean, "sd": sd, "t_stat": t_stat, "t_bar": bar,
                "hit_rate": sum(v > 0 for v in values) / n,
                "significant": bool(t_stat is not None and abs(t_stat) > bar)})
    return out


def paired(a: dict, b: dict, *, step_days: int, horizon_days: int) -> dict:
    """The per-date difference a - b on the dates both series have."""
    common = sorted(set(a) & set(b))
    out = summarise({d: a[d] - b[d] for d in common}, step_days=step_days, horizon_days=horizon_days)
    out.update({"mean_a": sum(a[d] for d in common) / len(common) if common else None,
                "mean_b": sum(b[d] for d in common) / len(common) if common else None,
                "only_a": len(set(a) - set(b)), "only_b": len(set(b) - set(a))})
    return out


def group_returns(points: list[dict], *, groups: int = 5, factor: str | None = None,
                  min_names: int = 20) -> dict:
    """Mean forward return of the top and bottom score groups minus the
    equal-weight universe, date by date, then averaged over dates.

    Each group is the top or bottom 1/`groups` of names by score on that date
    (at least one name; ties broken by ticker so the result is reproducible)."""
    by_date: dict = {}
    for point in points:
        score = point["score"] if factor is None else (point.get("factors") or {}).get(factor)
        if score is None or point.get("forward_return_pct") is None:
            continue
        by_date.setdefault(point["date"], []).append((score, point.get("ticker") or "", point["forward_return_pct"]))

    universe, top, bottom = [], [], []
    for day in sorted(by_date):
        rows = sorted(by_date[day])
        if len(rows) < min_names:
            continue
        size = max(1, len(rows) // groups)
        everyone = sum(r[2] for r in rows) / len(rows)
        universe.append(everyone)
        top.append(sum(r[2] for r in rows[-size:]) / size - everyone)
        bottom.append(sum(r[2] for r in rows[:size]) / size - everyone)
    n = len(universe)
    if not n:
        return {"n_dates": 0, "universe_mean_return": None, "top_minus_universe": None,
                "bottom_minus_universe": None, "top_minus_bottom": None}
    mean = lambda xs: sum(xs) / len(xs)  # noqa: E731
    return {"n_dates": n, "universe_mean_return": mean(universe), "top_minus_universe": mean(top),
            "bottom_minus_universe": mean(bottom), "top_minus_bottom": mean(top) - mean(bottom)}


def _score_of(point: dict, factor: str | None):
    return point.get("score") if factor is None else (point.get("factors") or {}).get(factor)


def sector_neutral(points: list[dict], *, factor: str | None = None, min_group: int = 5) -> tuple[list[dict], int]:
    """(points, names left out) with the comparison made inside sectors.

    Inside each date and sector with at least `min_group` usable names, the score
    (the composite, or `factor`) is replaced by its rank within the group scaled
    to 0..1 (ties share a rank) and the return by its difference from the
    group's mean. The result is in the engine's point shape with the ranked
    value as "score", so `ic_by_date(points)` is the sector-neutral IC.

    Each point needs a "sector". Names in a smaller group are left out and
    counted; names with no score or no return are dropped as the IC would."""
    import pandas as pd

    groups: dict = {}
    for point in points:
        score, ret = _score_of(point, factor), point.get("forward_return_pct")
        if score is None or ret is None or score != score or ret != ret:
            continue
        groups.setdefault((point["date"], point["sector"]), []).append((point, float(score), float(ret)))
    out, left_out = [], 0
    for members in groups.values():
        if len(members) < min_group:
            left_out += len(members)
            continue
        ranks = pd.Series([score for _, score, _ in members]).rank()
        mean_return = sum(ret for _, _, ret in members) / len(members)
        for (point, _, ret), rank in zip(members, ranks):
            out.append({"date": point["date"], "ticker": point["ticker"], "sector": point["sector"],
                        "score": (rank - 1.0) / (len(members) - 1.0), "forward_return_pct": ret - mean_return,
                        "factors": {}})
    return out, left_out


def residual_points(points: list[dict], factor: str, others: list[str]) -> list[dict]:
    """Points whose "score" is what `factor` says beyond the `others`.

    On each date, among names that have all of these factors and a return, the
    factor's rank is regressed on the other factors' ranks (least squares with a
    constant) and the residual becomes the score. `ic_by_date` of the result is
    the factor's incremental IC. A date with too few names to fit is skipped."""
    import numpy as np
    import pandas as pd

    by_date: dict = {}
    for point in points:
        values = [(point.get("factors") or {}).get(name) for name in (factor, *others)]
        ret = point.get("forward_return_pct")
        if ret is None or ret != ret or any(v is None or v != v for v in values):
            continue
        by_date.setdefault(point["date"], []).append((point, values))
    out = []
    for day in sorted(by_date):
        members = by_date[day]
        if len(members) < len(others) + 2:
            continue
        ranks = pd.DataFrame([values for _, values in members]).rank().to_numpy(dtype="float64")
        design = np.column_stack([np.ones(len(members)), ranks[:, 1:]])
        fitted, *_ = np.linalg.lstsq(design, ranks[:, 0], rcond=None)
        residual = ranks[:, 0] - design @ fitted
        for (point, _), value in zip(members, residual):
            out.append({"date": day, "ticker": point["ticker"], "score": float(value),
                        "forward_return_pct": point["forward_return_pct"], "factors": {}})
    return out
