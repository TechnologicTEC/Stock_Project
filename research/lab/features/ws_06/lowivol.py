"""WS06-LOWIVOL, low idiosyncratic volatility last month (registry ws_06.yaml). Tier B.

    value = -(standard deviation, n - 2, of what is left over when the name's daily changes of C in this month are regressed on
              SPY's on the same days, with a constant)

This month is the one the scoring day is in. 15 days or more that both have. SPY's closes are the lab's total-return ones; the
name's have no dividends in them. The first month has no row of SPY's, so no name has a value."""
from __future__ import annotations

import pandas as pd

from research.lab.features.interface import Feature, Label
from research.lab.features.ws_06 import parts

FEWEST_DAYS = 15
DAYS_READ = 40                                 # closes: more than any month and the day before it


def compute(view, as_of) -> pd.Series:
    this_month = as_of.replace(day=1)
    market = parts.daily_changes(parts.spy_closes(view))

    def less_own_noise(closes: pd.Series) -> float:
        own = parts.daily_changes(closes.iloc[-DAYS_READ:])
        both = [day for day in own.index if day >= this_month and day in market.index]
        if len(both) < FEWEST_DAYS:
            return parts.BLANK
        return -float(parts.left_over(own[both].to_numpy(), market[both].to_numpy()).std(ddof=2))

    return parts.each_name(view, as_of, less_own_noise)


FEATURE = Feature(Label(id="WS06-LOWIVOL", workstream="ws-06", inputs=("prices", "spy_closes"), lag_rule=parts.LAG_RULE, expected_sign=1,
                        literature_ref="Ang, Hodrick, Xing and Zhang (2006), Journal of Finance 61(1)"), compute)
