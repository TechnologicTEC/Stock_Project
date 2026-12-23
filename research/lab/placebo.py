"""
The placebo bar (the owner, 8 Dec 2026; registry phase-1.yaml,
decisions_added_8_dec_2026_evening, and gate P1-G8).

WHY. Gate P1-G7 did not pass, and the measurement on the real returns showed
why at 21 trading days: of 4,000 STICKY noise features (one number a name,
held all period, which is what a real factor looks like) 7.25% clear the
exact Student's bar on the 2021-24 history, where 5% is honest (6.47% to
8.10%). Why is not tested. So the Student's bar alone lets too much through
for a feature that does not change.

THE RULE. "At every hold that gets a verdict, the composite must clear BOTH
the exact Student's t bar and the t that 5% of that noise clears (same
sidedness as the ordinary bar). Report both bars, the t, and the share of
noise beyond it."

  THE STUDENT'S BAR  the exact two-sided 5% Student's t at the dates less one
                     (research.lab.stats.students_t_bar)
  THE NOISE BAR      the |t| that 5% of 4,000 sticky noise features are
                     beyond, scored on the same names, months and returns as
                     the figure (research.lab.stats.t_that_a_share_are_beyond)
  CLEARS BOTH        |t| above each: two-sided, and on a bar is not above it

THE HOLDS THAT GET A VERDICT: a hold of one step or less (21 trading days on
the monthly grid), by the ordinary t on every date; and the two holds the
remedy gives a t at (research.lab.stats.T_GIVEN_AT: 63 and 126 trading days),
by the ordinary t on the fixed offset. Anywhere else there is no t to hold a
bar to, and `sticky_ts` refuses.

THE NOISE FEATURES are the calibration's own (research.lab.calibration.draw):
`blocks` blocks of `block` features, block c from the seed [seed, c] (a seed
given in parts keeps its parts first: [20162021, 500, c]). Only the sticky
part of a draw is used; the draw makes a plain part first, and nothing is
read from it. THE DRAW IS FOR THE RUN'S MONTHS AND NAMES, given by the
caller, not for the months one hold's table holds: so a feature is the same
feature at every hold. A name takes part in a month only if it is given as a
member of it: the caller gives the names the figure itself has a value for.

No seed is kept here. Whoever asks gives the seed their registration names.
"""
from __future__ import annotations

from research.lab import calibration, stats

SHARE = 0.05                    # the share of the noise a noise bar lets through
BLOCKS, BLOCK = 10, 400         # 4,000 sticky noise features, in the calibration's blocks of 400
# TIER B (the owner, 12 Dec 2026: "Build Tier B's 0.5% bar on about 20,000 noise features with the faster path"; PROGRAM.md
# Section 6.4: "the same, but at the 0.5% two-sided critical value"). Fifty blocks of 400 from the run's seed: the
# first ten are the 4,000 the 5% bar is made from. Of 20,000, 0.5% is the 100 largest.
TIER_B_SHARE = 0.005
TIER_B_BLOCKS = 50
NO_NOISE_BAR = "no verdict: no noise bar"


def gets_a_verdict(step: int, horizon: int) -> bool:
    """Whether a figure at this hold has a t a bar can be held to: a hold of one step or less, or one of
    the two holds the remedy gives a t at."""
    return horizon <= step or (step, horizon) in stats.T_GIVEN_AT


def noise_bar(ts: list, share: float = SHARE) -> dict:
    """THE NOISE BAR from the noise features' t's: the |t| that `share` of them are beyond, with its
    interval from the order of the values (no shape assumed). A t of None is counted and left out. With
    no t at all there is no noise bar."""
    found = stats.t_that_a_share_are_beyond(ts, share)
    return {"noise_bar": found["abs_t"], "interval": found["interval"], "features": len(ts),
            "features_with_a_t": found["features_with_a_t"], "share": share}


def clears_both(t, students_bar, the_noise_bar) -> bool:
    """True only when |t| is above the Student's bar AND above the noise bar. Two-sided, as the ordinary
    bar is. With no t, or with either bar missing, nothing clears."""
    if t is None or students_bar is None or the_noise_bar is None:
        return False
    return bool(abs(t) > students_bar and abs(t) > the_noise_bar)


def share_beyond(ts: list, t) -> float | None:
    """The share of the noise features, among those that have a t, whose |t| is beyond |t|. None with no t
    to compare or no noise t."""
    have = [abs(one) for one in ts if one is not None]
    if t is None or not have:
        return None
    return sum(one > abs(t) for one in have) / len(have)


def share_at_or_beyond(ts: list, t) -> float | None:
    """The share of the noise features, among those that have a t, whose |t| is AT OR BEYOND |t|: the noise's own p
    for the FDR step (PROGRAM.md Section 6.4: "the share of the 20,000 noise features at or beyond its |t|"). None
    with no t to compare or no noise t."""
    have = [abs(one) for one in ts if one is not None]
    if t is None or not have:
        return None
    return sum(one >= abs(t) for one in have) / len(have)


def judged(t, students_bar, ts: list, *, share: float = SHARE) -> dict:
    """One figure held to both bars: what the owner asked to be reported ("both bars, the t, and the share of
    noise beyond it"), and the share of the noise beyond the Student's bar beside it."""
    bar = noise_bar(ts, share)
    return {"t": t, "students_bar": students_bar, "noise_bar": bar["noise_bar"], "noise_bar_interval": bar["interval"],
            "noise_features": bar["features"], "noise_features_with_a_t": bar["features_with_a_t"], "share_of_noise_beyond": share,
            "clears_both": clears_both(t, students_bar, bar["noise_bar"]),
            "share_of_noise_beyond_the_t": share_beyond(ts, t),
            "share_of_noise_beyond_the_students_bar": share_beyond(ts, students_bar)}


PATHS = ("exact", "fast")
EVERY_MONTH, INCREMENTAL = "every month", "incremental"


def _values(drawn, kind: str, table):
    """values[feature, row]: the number each noise feature of one kind has for each row of the table."""
    import numpy as np

    if kind not in calibration.KINDS:
        raise ValueError(f"a random feature is plain or sticky, not {kind!r}")
    month_at = {label: m for m, label in enumerate(drawn.labels)}
    name_at = {key: j for j, key in enumerate(drawn.names)}
    missing = sorted(set(table["month"]) - set(month_at))
    if missing:
        raise KeyError(f"the month {missing[0]} was not drawn; the draw is for {drawn.labels[0]} to {drawn.labels[-1]}")
    m = np.asarray([month_at[label] for label in table["month"]], dtype="int64")
    j = np.asarray([name_at[key] for key in table["key"]], dtype="int64")
    return drawn.plain[:, m, j] if kind == "plain" else drawn.sticky[:, j]


def _rank_corr(ranks, ret_ranks):
    """The Pearson correlation of each row of `ranks` (features x names) with `ret_ranks` (names): the rank IC of
    every feature on one date. NaN where either side has no spread."""
    import numpy as np

    a = ranks - ranks.mean(axis=1, keepdims=True)
    b = ret_ranks - ret_ranks.mean()
    den = np.sqrt((a * a).sum(axis=1) * float(b @ b))
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(den > 0.0, (a @ b) / den, np.nan)


def ics_of(drawn, kind: str, table, *, controls=(), min_names: int = stats.MIN_NAMES, path: str = "exact"):
    """(the dates in order, ICs[feature, date]): the per-date rank IC of every noise feature of one kind of a draw
    on one hold's returns table, NaN where a feature has no IC on a date (fewer than `min_names` names with a
    return, or no spread).

    table     month, date, key, ret: a row for each name that takes part in a month (and a column for each
              control)
    controls  the table's control columns. With any, the IC is the INCREMENTAL one: of what the controls do not
              explain of the feature (research.lab.stats.residual), as the harness makes a feature's
    path      "exact": the harness's own functions, one feature at a time (research.lab.stats.ic_by_date and
              residual). "fast": every feature at once, date by date. GATE CHECK P1-C4 holds the fast path to
              the exact one on the real returns; the tests do on made-up numbers. The fast path does what the
              exact one does, in the same order: ranks with ties averaged (pandas' rule, scipy's rankdata), the
              same least-squares routine for the residual, the same rounding of a residual to zero under 1e-9."""
    import numpy as np
    import pandas as pd

    if path not in PATHS:
        raise ValueError(f"the path is {' or '.join(PATHS)}, not {path!r}")
    controls = list(controls)
    values = _values(drawn, kind, table)
    days = sorted(set(table["date"]))
    day_at = {day: n for n, day in enumerate(days)}
    out = np.full((values.shape[0], len(days)), np.nan)

    if path == "exact":
        base = table[["date", "key", "ret", *controls]].copy()
        for i in range(values.shape[0]):
            base["value"] = values[i]
            found = stats.ic_by_date(stats.residual(base, controls=controls) if controls else base, min_names=min_names)
            for day, ic in found.items():
                out[i, day_at[day]] = ic
        return days, out

    from scipy.stats import rankdata

    ret = pd.to_numeric(table["ret"], errors="coerce").to_numpy(dtype="float64")
    held = table[controls].apply(pd.to_numeric, errors="coerce") if controls else None
    positions = {day: np.asarray(rows, dtype="int64") for day, rows in table.groupby("date", sort=True).indices.items()}
    for day in days:
        rows = positions[day]
        if controls:
            usable = held.iloc[rows].notna().all(axis=1).to_numpy()
            rows = rows[usable]
            if len(rows) < len(controls) + 2:
                continue
            ranks = rankdata(values[:, rows], axis=1)                                   # features x names, ties averaged
            design = np.column_stack([np.ones(len(rows)), held.iloc[rows].rank().to_numpy(dtype="float64")])
            fitted, *_ = np.linalg.lstsq(design, ranks.T, rcond=None)
            left = ranks.T - design @ fitted                                             # names x features
            mine = np.where(np.abs(left) < 1e-9, 0.0, left).T
        else:
            mine = values[:, rows]
        with_a_return = ~np.isnan(ret[rows])
        if int(with_a_return.sum()) < min_names:
            continue
        out[:, day_at[day]] = _rank_corr(rankdata(mine[:, with_a_return], axis=1), rankdata(ret[rows][with_a_return]))
    return days, out


def ts_of(days: list, ics, *, step: int, horizon: int, first_month: str | None = None, group_of: dict | None = None, group=None) -> list:
    """The t of every feature from its per-date ICs (`ics_of`), by the harness's own summary: at a hold of one
    step or less the ordinary t on every date (research.lab.stats.summarise), or on the dates of one group
    (`group_of` {date: group}, `group`: a split's months, as research.lab.stats.by_group); at a long hold the
    fixed offset's (research.lab.stats.non_overlapping, counted from `first_month`)."""
    out = []
    for row in ics:
        one = {day: float(ic) for day, ic in zip(days, row) if ic == ic and (group_of is None or group_of.get(day) == group)}
        if horizon <= step:
            out.append(stats.summarise(one, step=step, horizon=horizon)["t"])
        else:
            if group_of is not None:
                raise ValueError("a group's t is given at a hold of one step only")
            apart = stats.non_overlapping(one, first_month=first_month, step=step, horizon=horizon)
            out.append(apart["by_offset"][apart["fixed_offset"]]["t"])
    return out


def sticky_row_ts(seed, labels: list, members: dict, table, *, step: int, horizon: int, group_of: dict | None = None, groups=(), controls=(),
                  blocks: int = BLOCKS, block: int = BLOCK, min_names: int = stats.MIN_NAMES, path: str = "exact") -> dict:
    """THE NOISE FOR THE ROWS SECTION 6.4 JUDGES (the owner, 11 Dec 2026: "the rows that get a noise bar and a verdict
    are exactly those PROGRAM's Tier A and Tier B rules judge"), from ONE draw of the sticky noise features:
    {"every month": [t], "group:<name>": [t] for each of `groups`, "incremental": [t] where there are controls},
    each in the order drawn. A hold of one step or less only ("on the 1-month horizon").

    group_of  {entry date: its group}: a month's split, as the harness places it
    controls  the table's control columns, for the incremental row"""
    if horizon > step:
        raise ValueError(f"the rows' noise is for a hold of one step or less, not {horizon} trading days every {step}")
    parts = list(seed) if isinstance(seed, (list, tuple)) else [seed]
    out = {EVERY_MONTH: [], **{f"group:{name}": [] for name in groups}}
    if controls:
        out[INCREMENTAL] = []
    for c in range(blocks):
        drawn = calibration.draw([*parts, c], block, labels, members)
        days, ics = ics_of(drawn, "sticky", table, min_names=min_names, path=path)
        out[EVERY_MONTH] += ts_of(days, ics, step=step, horizon=horizon)
        for name in groups:
            out[f"group:{name}"] += ts_of(days, ics, step=step, horizon=horizon, group_of=group_of, group=name)
        if controls:
            days, ics = ics_of(drawn, "sticky", table, controls=controls, min_names=min_names, path=path)
            out[INCREMENTAL] += ts_of(days, ics, step=step, horizon=horizon)
    return out


def sticky_ts(seed, labels: list, members: dict, table, *, first_month: str, step: int, horizon: int, blocks: int = BLOCKS,
              block: int = BLOCK, min_names: int = stats.MIN_NAMES, path: str = "exact") -> list:
    """The t of every sticky noise feature at one hold, in the order drawn: at a hold of one step or less
    the ordinary t on every date (research.lab.calibration.summaries); at 63 and 126 trading days the
    fixed offset's (research.lab.calibration.non_overlapping).

    seed      a whole number, or its parts as a list; block c is drawn from [*seed, c]
    labels    THE RUN'S MONTHS, in calendar order: the same at every hold
    members   {month label: the names that take part that month}
    table     the returns of one hold: month, date, key, ret, a row for each member of a month that counts
    path      "exact": the calibration's own direct path, one feature at a time, as written on 8 Dec.
              "fast": every feature of a block at once (`ics_of`, `ts_of`); held to the exact path by gate
              check P1-C4"""
    if not gets_a_verdict(step, horizon):
        raise ValueError(f"a hold of {horizon} trading days every {step} gets no verdict: there is no t to hold a noise bar to")
    if path not in PATHS:
        raise ValueError(f"the path is {' or '.join(PATHS)}, not {path!r}")
    parts = list(seed) if isinstance(seed, (list, tuple)) else [seed]
    out = []
    for c in range(blocks):
        drawn = calibration.draw([*parts, c], block, labels, members)
        if path == "fast":
            days, ics = ics_of(drawn, "sticky", table, min_names=min_names, path="fast")
            out += ts_of(days, ics, step=step, horizon=horizon, first_month=first_month)
        elif horizon <= step:
            out += [one["t"] for one in calibration.summaries(drawn, "sticky", table, step=step, horizon=horizon, min_names=min_names)]
        else:
            apart = calibration.non_overlapping(drawn, "sticky", table, first_month=first_month, step=step, horizon=horizon,
                                                min_names=min_names)
            out += [one["by_offset"][one["fixed_offset"]]["t"] for one in apart]
    return out
