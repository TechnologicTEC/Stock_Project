"""WS02-PACC, low percent operating accruals (registry ws_02.yaml). Tier A.

    value = -(net_income - operating_cash_flow) / |net_income|, and over 0.01 where net income is nil

No blank is read as zero."""
from __future__ import annotations

from research.lab.features.ws_02 import parts

AT_NIL = 0.01


def work(view):
    income, _ = parts.pair(view, "net_income")
    cash_flow, _ = parts.pair(view, "operating_cash_flow")
    size = income.abs()
    return -parts.over(income - cash_flow, size.mask(size == 0, AT_NIL))


FEATURE = parts.feature("WS02-PACC", ("net_income", "operating_cash_flow", "assets"),
                        "Hafzalla, Lundholm and Van Winkle (2011), The Accounting Review 86(1)", work)
