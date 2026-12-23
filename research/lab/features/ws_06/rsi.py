"""WS06-RSI, a low 14-day relative strength index (registry ws_06.yaml). Tier B.

    value = -100 x rise / (rise + fall)

over the last 100 closes: rise and fall start as the means of the first 14 daily steps up and down, and are carried on by
Wilder's smoothing, (13 x the last one + the new step) / 14. A name needs 100 closes; one whose price never moved has a blank.
A higher value is the more oversold name."""
from __future__ import annotations

import numpy as np
import pandas as pd

from research.lab.features.interface import Feature, Label
from research.lab.features.ws_06 import parts

DAYS = 14


def less_rsi(closes: pd.Series) -> float:
    if len(closes) < parts.WARM_UP:
        return parts.BLANK
    steps = np.diff(closes.to_numpy(dtype=float)[-parts.WARM_UP:])
    ups, downs = np.clip(steps, 0, None), np.clip(-steps, 0, None)
    rise, fall = ups[:DAYS].mean(), downs[:DAYS].mean()
    for up, down in zip(ups[DAYS:], downs[DAYS:]):
        rise, fall = ((DAYS - 1) * rise + up) / DAYS, ((DAYS - 1) * fall + down) / DAYS
    return -float(100 * rise / (rise + fall)) if rise + fall > 0 else parts.BLANK


def compute(view, as_of) -> pd.Series:
    return parts.each_name(view, as_of, less_rsi)


FEATURE = Feature(Label(id="WS06-RSI", workstream="ws-06", inputs=("prices",), lag_rule=parts.LAG_RULE, expected_sign=1,
                        literature_ref="none: a popular rule"), compute)
