"""WS18-ALL, the equal-weight average of the two entries' ranks (registry ws_18.yaml). Tier B. The lab's own function makes it (research.lab.features.combination): no signal is written again here."""
from __future__ import annotations

from research.lab.features import combination
from research.lab.features.ws_18 import ocfp, rdm

FEATURE = combination.of("WS18-ALL", "ws-18", [rdm.FEATURE, ocfp.FEATURE])
TABLES = ("filed_figures", "filed_for", "market_caps", "sic_codes")
