"""
A workstream's combination entry: the equal-weight average of all its entries' ranks (research/plans/combination-entry-design.md,
approved 23 Dec 2026, with the owner's two rules of 24 Dec 2026). One shared function, so that every workstream's is the same.

In a workstream's own module, research/lab/features/ws_XX/combined.py:

    from research.lab.features import combination
    from research.lab.features.ws_02 import accruals, gross_profit
    FEATURE = combination.of("WS02-ALL", "ws-02", [accruals.FEATURE, gross_profit.FEATURE])
    TABLES = ("filed_figures", "filed_for", "market_caps")        # the lab's tables its members read, all of them

The members are the entries its registry entry names under `combines`, in that order. The registry check holds that list to
the entry's first commit (research.lab.registry.combination_problems), and research.lab.enough_values shows, before the first
entry runs, that each member and the combination give enough values in both indexes.

DEFINITION is what is computed, in the words every workstream's entry registers. The combination calls its members' own
functions on the same view, so no signal is written twice. A member's value that the harness would refuse in the member's own
run (text, an infinite value, a name given twice) is refused here too: the harness sees the combination's values alone.
"""
from __future__ import annotations

import math
import numbers
from dataclasses import dataclass

import numpy as np
import pandas as pd

from research.lab.features.interface import Feature, Label

MIN_NAMES = 20                  # the harness's own minimum of names in a month (research.lab.stats.MIN_NAMES; a test holds them the same)
DECIMALS = 12
ENDS_IN = "-ALL"
DEFINITION = """\
The plain average of the ranks of every entry named under combines. Each month, inside the index: each entry's values are
ranked over the names that have one and put on a scale from -0.5 (lowest) to +0.5 (highest), where equal values share a rank;
an entry with fewer than 20 names that month counts as blank for all. A name's value is the sum of its ranks divided by the
number of entries, blanks included, so that a blank adds nothing; it is rounded to 12 decimals before it is ranked. A name
with a rank in fewer than half of the entries has no value."""


@dataclass(frozen=True)
class Combination(Feature):
    """A Feature that also says which features it averages, in the list's order."""
    members: tuple = ()


def _number(key, value, who: str) -> float:
    if value is None or value is pd.NA or value != value:
        return float("nan")
    if not isinstance(value, (numbers.Real, np.bool_)):
        raise ValueError(f"{who}: the value of {key} is not a number ({value!r})")
    if not math.isfinite(value):
        raise ValueError(f"{who}: the value of {key} is infinite")
    return float(value)


def scaled_ranks(values: pd.Series, keys, *, who: str = "a member") -> pd.Series:
    """One entry's values as ranks from -0.5 (lowest) to +0.5 (highest) over the names of the month that have one, for every name of
    `keys`; blank where a name has none, and for all where fewer than MIN_NAMES have one."""
    twice = sorted({str(key) for key in values.index[values.index.duplicated()]})
    if twice:
        raise ValueError(f"{who}: {', '.join(twice[:10])} given twice in one month")
    mine = pd.Series([_number(key, value, who) for key, value in values.items()], index=values.index, dtype=float).reindex(list(keys))
    have = int(mine.notna().sum())
    if have < MIN_NAMES:
        return pd.Series(np.nan, index=mine.index)
    return (mine.rank() - 1) / (have - 1) - 0.5


def average(ranks: list) -> pd.Series:
    """The combination's values from each entry's scaled ranks, all for the same names."""
    table = pd.concat(ranks, axis=1)
    total = table.sum(axis=1) / table.shape[1]                               # a blank adds nothing, and is counted
    return total.round(DECIMALS).where(2 * table.notna().sum(axis=1) >= table.shape[1])


def combined(values: dict, keys) -> pd.Series:
    """The combination's values from {member id: its own values that month}."""
    return average([scaled_ranks(found, keys, who=name) for name, found in values.items()])


def of(entry_id: str, workstream: str, members) -> Combination:
    """The feature of a workstream's combination entry, from its members' own features. ValueError where it is not named
    WSXX-ALL, has no member, or a member is given twice, is itself, is another workstream's or predicts another sign than +1."""
    members = tuple(members)
    prefix = str(workstream).upper().replace("-", "") + "-"
    if entry_id != prefix + ENDS_IN[1:]:
        raise ValueError(f"{entry_id}: the combination of {workstream} is {prefix}{ENDS_IN[1:]}")
    ids = [one.label.id for one in members]
    if not ids:
        raise ValueError(f"{entry_id}: it has no member")
    for one in members:
        name = one.label.id
        if name == entry_id:
            raise ValueError(f"{entry_id}: it names itself as a member")
        if ids.count(name) > 1:
            raise ValueError(f"{entry_id}: {name} is named twice")
        if not name.startswith(prefix):
            raise ValueError(f"{entry_id}: {name} is not one of {workstream}'s entries")
        if one.label.expected_sign != 1:
            raise ValueError(f"{entry_id}: {name}'s predicted sign is {one.label.expected_sign!r}, not +1, so its ranks cannot be added to the others'")

    def compute(view, as_of) -> pd.Series:
        return combined({one.label.id: one.values(view) for one in members}, view.keys())

    label = Label(id=entry_id, workstream=workstream, inputs=tuple(ids), lag_rule="each member's own: all of them read the one view, cut off at the as-of day",
                  expected_sign=1, literature_ref="none: the equal-weight average of this workstream's own entries")
    return Combination(label, compute, members)
