"""WS18-OCFP, operating cash flow to price (registry ws_18.yaml). Tier A.

    value = operating_cash_flow / market cap

A negative cash flow is kept and ranks lowest. A company that files none has no value, and nothing stands in for it. Banks, insurers and property companies (SIC codes 6000 to 6999) have no value."""
from __future__ import annotations

from research.lab.features.ws_18 import parts

FEATURE = parts.feature("WS18-OCFP", "operating_cash_flow", "Desai, Rajgopal and Venkatachalam (2004), The Accounting Review 79(2)", left_out=(6000, 6999))
