"""WS06-STEADY, a year of many small rises (registry ws_06.yaml). Tier B.

    value = the share of up days - the share of down days, over the 231 daily steps from 252 to 21 trading days ago

A day with no change is in the total and in neither share. A name needs 253 closes. Names can share a value."""
from __future__ import annotations

import numpy as np
import pandas as pd

from research.lab.features.interface import Feature, Label
from research.lab.features.ws_06 import parts

LATEST_LEFT_OUT = 21


def up_less_down(closes: pd.Series) -> float:
    if len(closes) < parts.YEAR + 1:
        return parts.BLANK
    steps = np.diff(closes.to_numpy(dtype=float)[-(parts.YEAR + 1):-LATEST_LEFT_OUT])
    return float((steps > 0).mean() - (steps < 0).mean())


def compute(view, as_of) -> pd.Series:
    return parts.each_name(view, as_of, up_less_down)


FEATURE = Feature(Label(id="WS06-STEADY", workstream="ws-06", inputs=("prices",), lag_rule=parts.LAG_RULE, expected_sign=1,
                        literature_ref="none: our own reading of Da, Gurun and Warachka (2014), Review of Financial Studies 27(7)"), compute)
