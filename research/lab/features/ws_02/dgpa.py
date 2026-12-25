"""WS02-DGPA, a year's rise in gross profit over assets (registry ws_02.yaml). Tier B.

    value = gross_profit / assets - gross_profit a year before / assets a year before

No blank is read as zero."""
from __future__ import annotations

from research.lab.features.ws_02 import parts


def work(view):
    gross, gross_before = parts.pair(view, "gross_profit")
    assets, assets_before = parts.pair(view, "assets")
    return parts.over(gross, assets) - parts.over(gross_before, assets_before)


FEATURE = parts.feature("WS02-DGPA", ("gross_profit", "assets"),
                        "none on the list: our own reading of Akbas, Jiang and Koch (2017), The Accounting Review 92(5)", work)
