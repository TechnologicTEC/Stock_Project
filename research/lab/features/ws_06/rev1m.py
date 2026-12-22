"""WS06-REV1M, one-month reversal (registry ws_06.yaml): less the return of the last calendar month. Tier A, Jegadeesh (1990).

    value = -(C at this month end / C at the month end before - 1)

C is the split-adjusted close, the only price the lab hands a feature, so the month's return has no dividend in it. A month
end is the name's last close of a calendar month; this month is the one the scoring day is in. A name whose newest close is
more than 14 days old, or that lacks either month end, has a blank: it is left out and counted. A higher value is the one
predicted to do better: the name that fell the most."""
from __future__ import annotations

import pandas as pd

from research.lab.features.interface import Feature, Label

STALE_DAYS = 14                                # the platform's stale-price rule (PROGRAM.md Section 5, the universe table)


def less_last_month(closes: pd.Series, as_of) -> float:
    """The value for one name, from its closes by day, none of them after `as_of`. Not a number where there is none."""
    if not len(closes) or (as_of - closes.index[-1]).days > STALE_DAYS:
        return float("nan")
    this_month = as_of.replace(day=1)
    before = closes[[day < this_month for day in closes.index]]
    if closes.index[-1] < this_month or not len(before):
        return float("nan")
    newest_before = before.index[-1]
    months_apart = (as_of.year - newest_before.year) * 12 + as_of.month - newest_before.month
    if months_apart != 1:                      # no close in the month before: not one month's return
        return float("nan")
    return -(float(closes.iloc[-1]) / float(before.iloc[-1]) - 1.0)


def compute(view, as_of) -> pd.Series:
    return pd.Series({key: less_last_month(view.name(key).prices["close"], as_of) for key in view.keys()}, dtype=float)


FEATURE = Feature(Label(id="WS06-REV1M", workstream="ws-06", inputs=("prices",),
                        lag_rule="the closes up to the as-of day, the prior month's last trading day; nothing later is handed over",
                        expected_sign=1,
                        literature_ref="Jegadeesh (1990), Evidence of Predictable Behavior of Security Returns, Journal of Finance 45(3)"), compute)
