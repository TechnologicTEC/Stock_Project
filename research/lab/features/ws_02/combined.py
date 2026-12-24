"""WS02-ALL, the equal-weight average of the seven entries' ranks (registry ws_02.yaml). Tier B. The lab's own function makes it
(research.lab.features.combination): no signal is written again here."""
from __future__ import annotations

from research.lab.features import combination
from research.lab.features.ws_02 import accr, cfoa, dgpa, gpa, invch, noa, pacc

FEATURE = combination.of("WS02-ALL", "ws-02", [gpa.FEATURE, noa.FEATURE, invch.FEATURE, pacc.FEATURE, accr.FEATURE, cfoa.FEATURE, dgpa.FEATURE])
# No member reads market_caps. The three tables on company numbers are asked for together (research.lab.feature_tables).
TABLES = ("filed_figures", "filed_for", "market_caps", "sic_codes")
