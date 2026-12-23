"""WS06-HIGH52, nearness to the 52-week high (registry ws_06.yaml). Tier A.

    value = the newest C / the highest C of the last 252 closes, the newest included

A name needs 253 closes, as when the list was measured. The highest value, 1, is a name at its high."""
from __future__ import annotations

import pandas as pd

from research.lab.features.interface import Feature, Label
from research.lab.features.ws_06 import parts


def nearness(closes: pd.Series) -> float:
    values = closes.to_numpy(dtype=float)
    return float(values[-1] / values[-parts.YEAR:].max()) if len(values) >= parts.YEAR + 1 else parts.BLANK


def compute(view, as_of) -> pd.Series:
    return parts.each_name(view, as_of, nearness)


FEATURE = Feature(Label(id="WS06-HIGH52", workstream="ws-06", inputs=("prices",), lag_rule=parts.LAG_RULE, expected_sign=1,
                        literature_ref="George and Hwang (2004), Journal of Finance 59(5)"), compute)
