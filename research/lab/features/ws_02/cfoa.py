"""WS02-CFOA, operating cash flow over assets (registry ws_02.yaml). Tier B.

    value = operating_cash_flow / assets

No blank is read as zero."""
from __future__ import annotations

from research.lab.features.ws_02 import parts


def work(view):
    cash_flow, _ = parts.pair(view, "operating_cash_flow")
    assets, _ = parts.pair(view, "assets")
    return parts.over(cash_flow, assets)


FEATURE = parts.feature("WS02-CFOA", ("operating_cash_flow", "assets"),
                        "none on the list: a part of Asness, Frazzini and Pedersen (2019), Review of Accounting Studies 24", work)
