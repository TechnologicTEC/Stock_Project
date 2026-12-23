"""WS06-INDMOM, industry momentum over six months (registry ws_06.yaml). Tier A.

    value = the mean of (C at this month end / C at the month end six months before - 1) over the index's members in the
            same two-digit SIC code, itself included, 5 names or more

Every name of an industry has one value. A name with no six-month return of its own has a blank. The codes are today's, applied
to the past (WS00-L1)."""
from __future__ import annotations

import pandas as pd

from research.lab.features.interface import Feature, Label
from research.lab.features.ws_06 import parts


def compute(view, as_of) -> pd.Series:
    this_month = (as_of.year, as_of.month)
    before = parts.month_before(this_month, 6)
    values = parts.each_name(view, as_of, lambda closes: parts.change(parts.month_ends(closes), this_month, before))
    return parts.industry_mean(view, as_of, values).where(values.notna())


FEATURE = Feature(Label(id="WS06-INDMOM", workstream="ws-06", inputs=("prices", "sic_codes"), lag_rule=parts.LAG_RULE, expected_sign=1,
                        literature_ref="Moskowitz and Grinblatt (1999), Journal of Finance 54(4)"), compute)
