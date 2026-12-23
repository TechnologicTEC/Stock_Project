"""WS06-LOWVOL, low total volatility over a year (registry ws_06.yaml). Tier A.

    value = -(standard deviation, n - 1, of the last 252 daily changes of C)

A name needs 253 closes. A higher value is the calmer name."""
from __future__ import annotations

import numpy as np
import pandas as pd

from research.lab.features.interface import Feature, Label
from research.lab.features.ws_06 import parts


def less_volatility(closes: pd.Series) -> float:
    window = closes.to_numpy(dtype=float)[-(parts.YEAR + 1):]
    return -float((np.diff(window) / window[:-1]).std(ddof=1)) if len(window) == parts.YEAR + 1 else parts.BLANK


def compute(view, as_of) -> pd.Series:
    return parts.each_name(view, as_of, less_volatility)


FEATURE = Feature(Label(id="WS06-LOWVOL", workstream="ws-06", inputs=("prices",), lag_rule=parts.LAG_RULE, expected_sign=1,
                        literature_ref="Baker, Bradley and Wurgler (2011), Financial Analysts Journal 67(1)"), compute)
