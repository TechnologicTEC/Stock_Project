"""WS06-MACD, the MACD line above its signal line (registry ws_06.yaml). Tier B.

    value = (line - signal line) / C, on the newest day

over the last 100 closes: the line is the 12-day exponential average less the 26-day one, the signal line the 9-day
exponential average of the line, each started at its first value with weight 2 / (days + 1). A name needs 100 closes."""
from __future__ import annotations

import pandas as pd

from research.lab.features.interface import Feature, Label
from research.lab.features.ws_06 import parts

FAST, SLOW, SIGNAL = 12, 26, 9


def _average(values: pd.Series, days: int) -> pd.Series:
    return values.ewm(span=days, adjust=False).mean()


def above_signal(closes: pd.Series) -> float:
    if len(closes) < parts.WARM_UP:
        return parts.BLANK
    newest = pd.Series(closes.to_numpy(dtype=float)[-parts.WARM_UP:])
    line = _average(newest, FAST) - _average(newest, SLOW)
    return float((line - _average(line, SIGNAL)).iloc[-1] / newest.iloc[-1])


def compute(view, as_of) -> pd.Series:
    return parts.each_name(view, as_of, above_signal)


FEATURE = Feature(Label(id="WS06-MACD", workstream="ws-06", inputs=("prices",), lag_rule=parts.LAG_RULE, expected_sign=1,
                        literature_ref="none: a popular rule"), compute)
