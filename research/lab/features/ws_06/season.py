"""WS06-SEASON, the same calendar month a year before (registry ws_06.yaml). Tier A.

    value = C at the month end 11 months before this month's / C at the one 12 months before it - 1

This month is the one the scoring day is in, and the month held is the next: scored at the end of May 2019, it is June 2018's
return. A name that lacks either month end has a blank."""
from __future__ import annotations

import pandas as pd

from research.lab.features.interface import Feature, Label
from research.lab.features.ws_06 import parts


def compute(view, as_of) -> pd.Series:
    this_month = (as_of.year, as_of.month)
    newer, older = parts.month_before(this_month, 11), parts.month_before(this_month, 12)
    return parts.each_name(view, as_of, lambda closes: parts.change(parts.month_ends(closes), newer, older))


FEATURE = Feature(Label(id="WS06-SEASON", workstream="ws-06", inputs=("prices",), lag_rule=parts.LAG_RULE, expected_sign=1,
                        literature_ref="Heston and Sadka (2008), Journal of Financial Economics 87(2)"), compute)
