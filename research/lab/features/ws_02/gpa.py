"""WS02-GPA, gross profit over assets (registry ws_02.yaml). Tier A.

    value = gross_profit / assets

No blank is read as zero: a company with no gross profit has no value."""
from __future__ import annotations

from research.lab.features.ws_02 import parts


def work(view):
    gross, _ = parts.pair(view, "gross_profit")
    assets, _ = parts.pair(view, "assets")
    return parts.over(gross, assets)


FEATURE = parts.feature("WS02-GPA", ("gross_profit", "assets"), "Novy-Marx (2013), Journal of Financial Economics 108(1)", work)
