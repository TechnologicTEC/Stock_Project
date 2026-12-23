"""WS06-BOLL, low in the 20-day Bollinger band (registry ws_06.yaml). Tier B.

    value = -(the newest C - the mean of the last 20 closes) / the standard deviation (n) of those 20 closes

A name needs 20 closes that are not all the same. A higher value is the name furthest below its average."""
from __future__ import annotations

import pandas as pd

from research.lab.features.interface import Feature, Label
from research.lab.features.ws_06 import parts

DAYS = 20


def below_average(closes: pd.Series) -> float:
    window = closes.to_numpy(dtype=float)[-DAYS:]
    if len(window) < DAYS or not window.std() > 0:
        return parts.BLANK
    return -float((window[-1] - window.mean()) / window.std())


def compute(view, as_of) -> pd.Series:
    return parts.each_name(view, as_of, below_average)


FEATURE = Feature(Label(id="WS06-BOLL", workstream="ws-06", inputs=("prices",), lag_rule=parts.LAG_RULE, expected_sign=1,
                        literature_ref="none: a popular rule"), compute)
