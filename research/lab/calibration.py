"""
The features the lab's own gate checks are run with (registry phase-1.yaml,
P1-G3 and P1-G7). None of them is a signal: they are checks of the tool.

THE CALIBRATION'S RANDOM FEATURES (P1-G7). 400 features of pure noise, drawn
ONCE from the registered seed, 20261204, each run two ways:
  plain    a fresh number for every name every month
  sticky   one number a name, held all period (closer to a real factor)
If the bar is honest, about 5% of them clear it: 12 to 29 of the 400.

THE DRAW ORDER, written here before any number was drawn (8 Dec 2026):
  1. the months are the ones given, in calendar order;
  2. the names are every key that is a member in any of those months, in
     sorted order;
  3. ONE generator, numpy.random.default_rng(seed);
  4. FIRST the plain block: standard normal numbers in the shape (features,
     months, names), filled feature by feature, then month by month, then
     name by name (numpy's own order for one call);
  5. THEN the sticky block from the same generator: (features, names).
A number is drawn for a name in a month it is not a member; it is not used.
So the draw does not move with who is a member when, and a month dropped at
a longer hold changes no other month's numbers.

THE DIRECT PATH. Putting 800 features through the whole harness would work
out every metric of Section 6.2 for each. The calibration reads three figures
a feature: the mean rank IC, the platform's t and the Newey-West t. `summaries`
makes exactly those, with the functions the harness itself calls
(research.lab.stats.ic_by_date and summarise) on returns from the lab's one
door, for the months the boundary rule lets count (`returns_table`). The tests
hold it to the harness's own report, figure for figure.

THE PLANTED LOOKAHEAD (P1-G3): the NEXT month's return mixed with noise. It is
what a lookahead bug looks like, and the harness's alarm must trip on it.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date

import numpy as np
import pandas as pd

from research.lab import calendar, returns, stats
from research.lab.features.interface import Feature, Label

SEED = 20261204                 # registry phase-1.yaml, P1-G7: written there before any random number was drawn
N_FEATURES = 400
ACCEPTED = (12, 29)             # of the 400, both ends included
KINDS = ("plain", "sticky")


@dataclass(frozen=True)
class Draw:
    """One draw. plain[feature, month, name] and sticky[feature, name], with the months and names they are for."""
    seed: int
    labels: tuple
    names: tuple
    plain: np.ndarray
    sticky: np.ndarray


def draw(seed: int, n_features: int, labels: list[str], members: dict) -> Draw:
    """The numbers of `n_features` random features for the months `labels`, in THE DRAW ORDER of this
    module's docstring. members: {month label: the keys that are members that month}."""
    labels = list(labels)
    if labels != sorted(set(labels)):
        raise ValueError("the months of a draw are given in calendar order, each once")
    names = sorted({key for label in labels for key in members[label]})
    rng = np.random.default_rng(seed)
    plain = rng.standard_normal((n_features, len(labels), len(names)))
    sticky = rng.standard_normal((n_features, len(names)))
    return Draw(seed=seed, labels=tuple(labels), names=tuple(names), plain=plain, sticky=sticky)


def feature(drawn: Draw, kind: str, i: int) -> Feature:
    """Random feature number `i` of one kind, as the harness takes a feature. A month's value for a name is
    the number drawn for it; a name that is no member that month is not in the answer."""
    if kind not in KINDS:
        raise ValueError(f"a random feature is plain or sticky, not {kind!r}")
    month_at = {label: m for m, label in enumerate(drawn.labels)}
    name_at = {key: j for j, key in enumerate(drawn.names)}

    def compute(view, as_of: date) -> pd.Series:
        if view.month.label not in month_at:
            raise KeyError(f"the month {view.month.label} was not drawn; the draw is for {drawn.labels[0]} to {drawn.labels[-1]}")
        keys = view.keys()
        at = [name_at[key] for key in keys]
        numbers = drawn.plain[i, month_at[view.month.label], at] if kind == "plain" else drawn.sticky[i, at]
        return pd.Series(numbers, index=keys, dtype="float64")

    label = Label(id=f"P1-G7-{kind.upper()}-{i:03d}", workstream="phase-1", inputs=("random numbers",),
                  lag_rule="none: pure noise, drawn before any return was read", expected_sign=None,
                  literature_ref="registry phase-1.yaml, P1-G7")
    return Feature(label, compute)


def returns_table(members: dict, months: list, trading_days: list[date], horizon: int, load_name, *, universe: str, purpose: str,
                  no_return=frozenset(), registry=None, freeze: str | None = None) -> tuple[pd.DataFrame, dict]:
    """(table, dropped): the returns of every member of every month that COUNTS at this hold, through the
    lab's one door, and how many months the boundary rule dropped, by reason.

    The table has the columns month, date (the entry day), key, ret: one row a member a month, in the
    order of `months` and of each month's keys. It is what the harness works on at one holding period
    (research.lab.harness.evaluate): the same boundary rule, the same door, the same locks."""
    counted, dropped = [], {}
    for month in months:
        got = calendar.place(month, horizon, trading_days, freeze=freeze)
        if got["split"]:
            counted.append(month)
        else:
            dropped[got["dropped"]] = dropped.get(got["dropped"], 0) + 1
    rows = [{"month": month.label, "entry": month.entry, "universe": universe, "key": key} for month in counted for key in members[month.label]]
    frame = pd.DataFrame(rows, columns=["month", "entry", "universe", "key"])
    if not len(frame):
        return pd.DataFrame(columns=["month", "date", "key", "ret"]), dropped
    got = returns.for_members(frame, load_name, trading_days, horizon, purpose=purpose, registry=registry, freeze=freeze, no_return=no_return)
    table = pd.DataFrame({"month": frame["month"], "date": frame["entry"], "key": frame["key"],
                          "ret": pd.to_numeric(pd.Series(list(got["return_pct"]), index=frame.index), errors="coerce")})
    return table, dropped


def summaries(drawn: Draw, kind: str, table: pd.DataFrame, *, step: int, horizon: int, min_names: int = stats.MIN_NAMES) -> list[dict]:
    """One summary a feature (research.lab.stats.summarise: the mean rank IC, the platform's t, the
    Newey-West t, the bar and whether each t clears it), for every random feature of one kind, on a
    returns table of one holding period. THE DIRECT PATH: the harness's own functions, and nothing else."""
    if kind not in KINDS:
        raise ValueError(f"a random feature is plain or sticky, not {kind!r}")
    month_at = {label: m for m, label in enumerate(drawn.labels)}
    name_at = {key: j for j, key in enumerate(drawn.names)}
    missing = sorted(set(table["month"]) - set(month_at))
    if missing:
        raise KeyError(f"the month {missing[0]} was not drawn; the draw is for {drawn.labels[0]} to {drawn.labels[-1]}")
    m = np.asarray([month_at[label] for label in table["month"]], dtype="int64")
    j = np.asarray([name_at[key] for key in table["key"]], dtype="int64")
    base = table[["date", "key", "ret"]].copy()
    out = []
    for i in range(drawn.plain.shape[0]):
        base["value"] = drawn.plain[i, m, j] if kind == "plain" else drawn.sticky[i, j]
        out.append(stats.summarise(stats.ic_by_date(base, min_names=min_names), step=step, horizon=horizon))
    return out


def non_overlapping(drawn: Draw, kind: str, table: pd.DataFrame, *, first_month: str, step: int, horizon: int,
                    min_names: int = stats.MIN_NAMES) -> list[dict]:
    """THE DIRECT PATH OF THE REMEDY FOR A LONG HOLD (the owner, 8 Dec 2026): for every random feature of one
    kind, on a returns table of one holding period, research.lab.stats.non_overlapping of its per-date rank
    ICs: the dates whose holds do not overlap, counted from the window's first month. The harness's own two
    functions and nothing else; the tests hold it to the harness's report, figure for figure. The fixed
    offset's verdict here is the raw comparison (the harness's report keeps it blank until it is switched
    on): the second calibration run counts it."""
    if kind not in KINDS:
        raise ValueError(f"a random feature is plain or sticky, not {kind!r}")
    month_at = {label: m for m, label in enumerate(drawn.labels)}
    name_at = {key: j for j, key in enumerate(drawn.names)}
    missing = sorted(set(table["month"]) - set(month_at))
    if missing:
        raise KeyError(f"the month {missing[0]} was not drawn; the draw is for {drawn.labels[0]} to {drawn.labels[-1]}")
    m = np.asarray([month_at[label] for label in table["month"]], dtype="int64")
    j = np.asarray([name_at[key] for key in table["key"]], dtype="int64")
    base = table[["date", "key", "ret"]].copy()
    out = []
    for i in range(drawn.plain.shape[0]):
        base["value"] = drawn.plain[i, m, j] if kind == "plain" else drawn.sticky[i, j]
        out.append(stats.non_overlapping(stats.ic_by_date(base, min_names=min_names), first_month=first_month, step=step, horizon=horizon))
    return out


def counts(found: list[dict]) -> dict:
    """How many of the features clear the two-sided 5% bar, by the platform's t and by the Newey-West t.
    Both are judged against Student's t at the effective dates less one (research.lab.stats.summarise)."""
    return {"features": len(found), "platform_t": sum(bool(one["significant"]) for one in found),
            "newey_west_t": sum(bool(one["significant_newey_west"]) for one in found)}


def inside(count: int) -> bool:
    """True when a count is in the registered range, 12 to 29, both ends included."""
    return ACCEPTED[0] <= count <= ACCEPTED[1]


def planted(ahead: dict, *, noise_multiple: float, seed: int) -> Feature:
    """A PLANTED LOOKAHEAD: a name's value is its return over the month that FOLLOWS, plus noise.

    ahead           {(month label, key): the forward return in percent, or None}
    noise_multiple  the noise is normal with a spread of this many times the month's own spread of
                    returns across names (the sample standard deviation)
    seed            a month's noise comes from numpy.random.default_rng([seed, year, month]), drawn for
                    the month's names in the order the view gives them, so it is the same whenever and
                    however often the month is asked

    A name with no return has no value."""
    def compute(view, as_of: date) -> pd.Series:
        keys = view.keys()
        known = pd.to_numeric(pd.Series([ahead.get((view.month.label, key)) for key in keys], index=keys), errors="coerce")
        spread = float(known.std(ddof=1)) if known.notna().sum() > 1 else 0.0
        year, month = (int(part) for part in view.month.label.split("-"))
        noise = np.random.default_rng([seed, year, month]).standard_normal(len(keys))
        return known + noise_multiple * spread * noise

    label = Label(id="P1-G3-PLANTED-LOOKAHEAD", workstream="phase-1", inputs=("the NEXT month's return", "random numbers"),
                  lag_rule="none: it reads the future on purpose", expected_sign=1, literature_ref="registry phase-1.yaml, P1-G3")
    return Feature(label, compute)
