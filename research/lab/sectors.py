"""
One sector source for every name in the lab: SEC industry codes, mapped once
(the owner, 4 Dec 2026).

`TABLE` turns a company's 4-digit SEC industry code (SIC, from its SEC filing
index) into one of the engine's own sector buckets (engine.screener
SECTOR_KEYWORDS, plus "General"). Using the engine's bucket names is what lets
the lab's sectors be compared with the Finnhub buckets name for name.

How the table was made: from what each range of codes means, on 4 Dec 2026,
BEFORE any disagreement with Finnhub was measured. It is not tuned to match
Finnhub. If a range is ever changed, the change and its reason go in
research/CHANGELOG.md. One has been: codes 5160-5169 (chemicals, wholesale)
moved from "Retail / Consumer" to "Industrials / Materials" the same day, on
the owner's word, as a mapping error fixed before any return was computed.

Limits, stated once:
- A company has ONE code, and it is today's. There is no dated history of
  codes, so this is today's label applied to the past, the same limit Phase 0
  stated for the Finnhub buckets (registry WS00-L1).
- SEC codes are coarse. Several are catch-alls ("7389 business services not
  elsewhere classified" holds payment networks beside staffing firms). Those
  ranges map to "General" on purpose, and `compare` counts them apart.
- The Finnhub buckets stay in use only to reproduce platform numbers.
"""
from __future__ import annotations

from bisect import bisect_right

TECH = "Technology / Software"
PHARMA = "Biotech / Pharma"
FIN = "Banks / Financials"
UTIL = "Utilities"
ENERGY = "Energy"
REAL = "Real Estate / REITs"
CONS = "Retail / Consumer"
IND = "Industrials / Materials"
MEDIA = "Telecom / Media"
HEALTH = "Healthcare Services"
GENERAL = "General"

# (first code, last code, bucket). Ascending, every code from 0100 to 9999 once.
TABLE: list[tuple[int, int, str]] = [
    (100, 999, CONS),        # agriculture, forestry, fishing: food producers
    (1000, 1199, IND),       # metal mining
    (1200, 1399, ENERGY),    # coal; oil and gas extraction
    (1400, 1799, IND),       # non-metallic minerals; construction
    (1800, 1999, GENERAL),   # not used by the SEC
    (2000, 2399, CONS),      # food, beverages, tobacco, textiles, apparel
    (2400, 2499, IND),       # lumber and wood
    (2500, 2599, CONS),      # furniture
    (2600, 2699, IND),       # paper
    (2700, 2799, MEDIA),     # printing and publishing
    (2800, 2832, IND),       # chemicals
    (2833, 2836, PHARMA),    # medicinal chemicals, pharmaceuticals, diagnostics, biologicals
    (2837, 2839, IND),       # chemicals
    (2840, 2844, CONS),      # soap, cleaners, cosmetics
    (2845, 2899, IND),       # chemicals
    (2900, 2999, ENERGY),    # petroleum refining
    (3000, 3019, IND),       # tyres, rubber
    (3020, 3029, CONS),      # rubber and plastics footwear
    (3030, 3099, IND),       # rubber and plastics products
    (3100, 3199, CONS),      # leather, footwear
    (3200, 3532, IND),       # stone, glass, metals, fabricated metals, machinery
    (3533, 3533, ENERGY),    # oil and gas field machinery
    (3534, 3569, IND),       # machinery
    (3570, 3579, TECH),      # computers and office equipment
    (3580, 3629, IND),       # machinery; electrical equipment
    (3630, 3639, CONS),      # household appliances
    (3640, 3649, IND),       # lighting and wiring
    (3650, 3659, CONS),      # household audio and video
    (3660, 3689, TECH),      # communications equipment, electronic components, semiconductors
    (3690, 3819, IND),       # misc electrical; vehicles, aircraft, ships, rail; navigation and defence
    (3820, 3825, TECH),      # measuring and controlling instruments
    (3826, 3826, PHARMA),    # laboratory analytical instruments (life-science tools)
    (3827, 3839, TECH),      # optical and other instruments
    (3840, 3859, HEALTH),    # medical, surgical, dental and ophthalmic instruments
    (3860, 3899, GENERAL),   # photographic equipment, watches
    (3900, 3999, CONS),      # jewellery, toys, sporting goods
    (4000, 4599, IND),       # rail, trucking, water and air transport
    (4600, 4699, ENERGY),    # pipelines
    (4700, 4799, IND),       # transport services
    (4800, 4899, MEDIA),     # telephone, broadcasting, cable
    (4900, 4921, UTIL),      # electric services
    (4922, 4922, ENERGY),    # natural gas transmission
    (4923, 4949, UTIL),      # gas distribution, combined utilities, water
    (4950, 4959, IND),       # refuse and sanitary services
    (4960, 4999, UTIL),      # steam, cogeneration
    (5000, 5046, IND),       # wholesale, durable goods
    (5047, 5047, HEALTH),    # medical and hospital supplies, wholesale
    (5048, 5099, IND),       # wholesale, durable goods
    (5100, 5121, CONS),      # wholesale, non-durable goods
    (5122, 5122, HEALTH),    # drugs, wholesale
    (5123, 5159, CONS),      # wholesale, non-durable goods
    (5160, 5169, IND),       # chemicals and allied products, wholesale (moved from the row above on
                             # 4 Dec 2026, a mapping error fixed before any return was computed)
    (5170, 5172, ENERGY),    # petroleum products, wholesale
    (5173, 5999, CONS),      # wholesale non-durable; all retail trade; restaurants
    (6000, 6323, FIN),       # banks, credit, brokers, insurance
    (6324, 6324, HEALTH),    # hospital and medical service plans
    (6325, 6499, FIN),       # insurance, agents
    (6500, 6599, REAL),      # real estate
    (6600, 6797, FIN),       # holding and investment offices
    (6798, 6798, REAL),      # real estate investment trusts
    (6799, 6999, FIN),       # investors not elsewhere classified
    (7000, 7299, CONS),      # hotels; personal services
    (7300, 7309, GENERAL),   # business services
    (7310, 7319, MEDIA),     # advertising
    (7320, 7369, GENERAL),   # credit reporting, equipment rental, staffing
    (7370, 7379, TECH),      # computer services and software
    (7380, 7799, GENERAL),   # business services not elsewhere classified; auto and other repair
    (7800, 7899, MEDIA),     # motion pictures
    (7900, 7999, CONS),      # amusement and recreation
    (8000, 8099, HEALTH),    # health services
    (8100, 8730, GENERAL),   # legal, education, social services, engineering, accounting
    (8731, 8731, PHARMA),    # commercial physical and biological research
    (8732, 9999, GENERAL),   # other research and management services; public administration; unclassified
]
_STARTS = [lo for lo, _, _ in TABLE]

# The eight things `compare` can say about one name, in the order reported.
OUTCOMES = ("same_bucket", "different_bucket", "only_sec_names_a_sector", "only_finnhub_names_a_sector",
            "neither_names_a_sector", "no_sec_code", "no_finnhub_industry", "no_source_at_all")


def bucket_for_sic(sic) -> str | None:
    """The sector bucket for an SEC industry code, or None when there is no
    code or it is not a code from 0100 to 9999. None is "unknown", which is not
    the same as the "General" bucket: count the two apart."""
    text = str(sic).strip() if sic is not None else ""
    if not text.isdigit():
        return None
    code = int(text)
    if not TABLE[0][0] <= code <= TABLE[-1][1]:
        return None
    return TABLE[bisect_right(_STARTS, code) - 1][2]


def compare(rows: list[dict]) -> dict:
    """How the SEC-code bucket and the Finnhub bucket line up, name by name.

    rows  [{"key", "sic", "finnhub_industry"}]. The Finnhub bucket is the
          engine's own reading of that industry string
          (engine.screener.classify_sector_bucket).

    Every name is in exactly one of OUTCOMES. "Names a sector" means a bucket
    other than "General". The share that agree is taken only over names both
    sources place in a sector.
    """
    from engine import screener

    counts = dict.fromkeys(OUTCOMES, 0)
    different, cells, by_finnhub = [], {}, {}
    for row in rows:
        sec = bucket_for_sic(row.get("sic"))
        industry = row.get("finnhub_industry") or None
        finnhub = screener.classify_sector_bucket(industry) if industry else None
        if sec is None or finnhub is None:
            outcome = ("no_source_at_all" if sec is None and finnhub is None
                       else "no_sec_code" if sec is None else "no_finnhub_industry")
        elif sec == GENERAL or finnhub == GENERAL:
            outcome = ("neither_names_a_sector" if sec == finnhub
                       else "only_finnhub_names_a_sector" if sec == GENERAL else "only_sec_names_a_sector")
        else:
            outcome = "same_bucket" if sec == finnhub else "different_bucket"
            tally = by_finnhub.setdefault(finnhub, {"n": 0, "same": 0})
            tally["n"] += 1
            tally["same"] += sec == finnhub
            if sec != finnhub:
                different.append({"key": row["key"], "sic": str(row["sic"]).strip(), "sec": sec,
                                  "finnhub_industry": industry, "finnhub": finnhub})
                cell = f"{finnhub} -> {sec}"
                cells[cell] = cells.get(cell, 0) + 1
        counts[outcome] += 1

    both = counts["same_bucket"] + counts["different_bucket"]
    return {
        "n": len(rows),
        "counts": counts,
        "both_name_a_sector": both,
        "share_same_of_both": counts["same_bucket"] / both if both else None,
        "by_finnhub_bucket": dict(sorted(by_finnhub.items())),
        "cells": dict(sorted(cells.items(), key=lambda item: (-item[1], item[0]))),   # "Finnhub -> SEC"
        "different": different,
    }
