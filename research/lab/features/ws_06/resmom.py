"""WS06-RESMOM, momentum that the market does not explain (registry ws_06.yaml). Tier B.

    value = the sum of what is left over in the 11 months before this one / its standard deviation (n - 1)

What is left over comes from the name's last 36 monthly changes of C, month end to month end, this month's the latest,
regressed on SPY's with a constant. A name needs all 36, so 37 month ends. SPY's closes are the lab's total-return ones; the
name's have no dividends in them."""
from __future__ import annotations

import numpy as np
import pandas as pd

from research.lab.features.interface import Feature, Label
from research.lab.features.ws_06 import parts

MONTHS, SUMMED = 36, 11


def compute(view, as_of) -> pd.Series:
    months = [parts.month_before((as_of.year, as_of.month), back) for back in range(MONTHS - 1, -1, -1)]      # oldest first

    def monthly(closes: pd.Series) -> np.ndarray:
        ends = parts.month_ends(closes)
        return np.array([parts.change(ends, month, parts.month_before(month, 1)) for month in months])

    market = monthly(parts.spy_closes(view))

    def own_momentum(closes: pd.Series) -> float:
        own = monthly(closes)
        if not (np.isfinite(own).all() and np.isfinite(market).all()):
            return parts.BLANK
        summed = parts.left_over(own, market)[-(SUMMED + 1):-1]
        return float(summed.sum() / summed.std(ddof=1)) if summed.std(ddof=1) > 0 else parts.BLANK

    return parts.each_name(view, as_of, own_momentum)


FEATURE = Feature(Label(id="WS06-RESMOM", workstream="ws-06", inputs=("prices", "spy_closes"), lag_rule=parts.LAG_RULE, expected_sign=1,
                        literature_ref="Blitz, Huij and Martens (2011), Journal of Empirical Finance 18(3)"), compute)
