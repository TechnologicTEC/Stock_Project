"""WS18-RDM, research spending over market value (registry ws_18.yaml). Tier A.

    value = research_and_development / market cap

A company that files no such line has no value, and is never read as zero. A filed zero is zero. A figure below zero is blank, and the second tag does not fill it. Property trusts (SIC code 6798)
have no value; banks and insurers that file the line are kept."""
from __future__ import annotations

from research.lab.features.ws_18 import parts

FEATURE = parts.feature("WS18-RDM", "research_and_development", "Chan, Lakonishok and Sougiannis (2001), Journal of Finance 56(6)", left_out=(6798, 6798), keep=lambda amount: amount >= 0)
