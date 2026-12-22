"""P1-KNOWN-NULL-4: noise, one number a name, the same in every month (registry phase-1.yaml). A check of the harness, not a
signal: it reads the month's names and nothing else, and predicts nothing."""
from __future__ import annotations

import numpy as np
import pandas as pd

from research.lab.features.interface import Feature, Label

FEATURE_SEED = 222121802                       # the entry's own feature_seed; a test holds the two the same


def compute(view, as_of) -> pd.Series:
    """A standard normal number for each name of the month, drawn from the seed and the name alone."""
    return pd.Series({key: np.random.default_rng([FEATURE_SEED, *key.encode()]).standard_normal() for key in view.keys()}, dtype=float)


FEATURE = Feature(Label(id="P1-KNOWN-NULL-4", workstream="phase-1", inputs=("the month's names",),
                        lag_rule="none: it reads the month's names and nothing dated", expected_sign=1,
                        literature_ref="none: noise, a check of the harness (registry phase-1.yaml)"), compute)
