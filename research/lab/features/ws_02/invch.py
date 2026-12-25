"""WS02-INVCH, low growth of inventory (registry ws_02.yaml). Tier A.

    value = -(inventory - inventory a year before) / the average of assets and assets a year before

No blank is read as zero: a company with no inventory line has no value."""
from __future__ import annotations

from research.lab.features.ws_02 import parts


def work(view):
    now, before = parts.pair(view, "inventory")
    return -parts.over(now - before, parts.average_assets(view))


FEATURE = parts.feature("WS02-INVCH", ("inventory", "assets"), "Thomas and Zhang (2002), Review of Accounting Studies 7", work)
