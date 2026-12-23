"""WS06-REVIND, one-month reversal inside an industry (registry ws_06.yaml). Tier B.

    value = REV1M - the mean REV1M of the index's members in the same two-digit SIC code, itself included, 5 names or more

REV1M is WS06-REV1M's own value: less the return of the last calendar month. The codes are today's, applied to the past
(WS00-L1). A higher value is the name that fell the most against its industry."""
from __future__ import annotations

import pandas as pd

from research.lab.features.interface import Feature, Label
from research.lab.features.ws_06 import parts, rev1m


def compute(view, as_of) -> pd.Series:
    values = parts.each_name(view, as_of, lambda closes: rev1m.less_last_month(closes, as_of))
    return values - parts.industry_mean(view, as_of, values)


FEATURE = Feature(Label(id="WS06-REVIND", workstream="ws-06", inputs=("prices", "sic_codes"), lag_rule=parts.LAG_RULE, expected_sign=1,
                        literature_ref="Hameed and Mian (2015), JFQA 50(1-2); Da, Liu and Schaumburg (2014), Management Science 60(3)"), compute)
