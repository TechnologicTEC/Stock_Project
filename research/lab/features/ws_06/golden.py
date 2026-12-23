"""WS06-GOLDEN, the distance of the 50-day average above the 200-day (registry ws_06.yaml). Tier B.

    value = the mean of the last 50 closes / the mean of the last 200 - 1

Above zero is a golden cross. A name needs 200 closes."""
from __future__ import annotations

import pandas as pd

from research.lab.features.interface import Feature, Label
from research.lab.features.ws_06 import parts

SHORT, LONG = 50, 200


def distance(closes: pd.Series) -> float:
    values = closes.to_numpy(dtype=float)
    return float(values[-SHORT:].mean() / values[-LONG:].mean() - 1) if len(values) >= LONG else parts.BLANK


def compute(view, as_of) -> pd.Series:
    return parts.each_name(view, as_of, distance)


FEATURE = Feature(Label(id="WS06-GOLDEN", workstream="ws-06", inputs=("prices",), lag_rule=parts.LAG_RULE, expected_sign=1,
                        literature_ref="none: a popular rule. Nearest: Avramov, Kaplanski and Subrahmanyam (2021), Review of Financial Economics 39(2)"), compute)
