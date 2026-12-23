"""
One sector source for every name in the lab: SEC industry codes, mapped once
(the owner, 4 Dec 2026; plan task 2.4).

The table turns a company's 4-digit SEC industry code (SIC) into one of the
engine's own sector buckets, so the lab's sectors can be compared with the
Finnhub buckets name for name. It was written from what the codes mean, before
any disagreement with Finnhub was measured. It is not tuned to match Finnhub.
"""
from __future__ import annotations

import pytest

from engine import screener
from research.lab import sectors

ENGINE_BUCKETS = set(screener.SECTOR_KEYWORDS) | {screener.DEFAULT_SECTOR_BUCKET}


@pytest.mark.parametrize("sic, bucket", [
    ("2834", "Biotech / Pharma"),            # pharmaceutical preparations
    ("2836", "Biotech / Pharma"),            # biological products
    ("8731", "Biotech / Pharma"),            # commercial physical and biological research
    ("3674", "Technology / Software"),       # semiconductors
    ("7372", "Technology / Software"),       # prepackaged software
    ("3571", "Technology / Software"),       # electronic computers
    ("6021", "Banks / Financials"),          # national commercial banks
    ("6331", "Banks / Financials"),          # fire, marine and casualty insurance
    ("6211", "Banks / Financials"),          # security brokers and dealers
    ("6324", "Healthcare Services"),         # hospital and medical service plans
    ("8062", "Healthcare Services"),         # general medical and surgical hospitals
    ("3841", "Healthcare Services"),         # surgical and medical instruments
    ("5122", "Healthcare Services"),         # drugs wholesale
    ("4911", "Utilities"),                   # electric services
    ("4924", "Utilities"),                   # natural gas distribution
    ("4941", "Utilities"),                   # water supply
    ("1311", "Energy"),                      # crude petroleum and natural gas
    ("2911", "Energy"),                      # petroleum refining
    ("4922", "Energy"),                      # natural gas transmission
    ("3533", "Energy"),                      # oil and gas field machinery
    ("6798", "Real Estate / REITs"),         # real estate investment trusts
    ("6512", "Real Estate / REITs"),         # operators of nonresidential buildings
    ("5331", "Retail / Consumer"),           # variety stores
    ("5812", "Retail / Consumer"),           # eating places
    ("2080", "Retail / Consumer"),           # beverages
    ("2844", "Retail / Consumer"),           # perfumes, cosmetics
    ("3021", "Retail / Consumer"),           # rubber and plastics footwear
    ("7011", "Retail / Consumer"),           # hotels and motels
    ("3711", "Industrials / Materials"),     # motor vehicles (the engine files autos here)
    ("3721", "Industrials / Materials"),     # aircraft
    ("4512", "Industrials / Materials"),     # scheduled air transportation
    ("2821", "Industrials / Materials"),     # plastic materials, synthetic resins
    ("1040", "Industrials / Materials"),     # gold and silver ores
    ("5160", "Industrials / Materials"),     # chemicals, wholesale (moved 4 Dec 2026: CHANGELOG.md)
    ("5169", "Industrials / Materials"),     # chemicals, wholesale
    ("5159", "Retail / Consumer"),           # farm-product raw materials, wholesale
    ("5141", "Retail / Consumer"),           # groceries, wholesale
    ("4953", "Industrials / Materials"),     # refuse systems
    ("4813", "Telecom / Media"),             # telephone communications
    ("4841", "Telecom / Media"),             # cable and other pay television
    ("2711", "Telecom / Media"),             # newspapers
    ("7311", "Telecom / Media"),             # advertising agencies
    ("7389", "General"),                     # business services not elsewhere classified
    ("8200", "General"),                     # educational services
    ("9995", "General"),                     # non-operating establishments
])
def test_a_code_lands_in_the_bucket_its_meaning_gives_it(sic, bucket):
    assert sectors.bucket_for_sic(sic) == bucket


@pytest.mark.parametrize("sic", [None, "", "   ", "abcd", "0", "99", "10000", "28.34"])
def test_a_code_that_is_missing_or_not_a_code_has_no_bucket(sic):
    assert sectors.bucket_for_sic(sic) is None


def test_a_number_or_a_padded_string_reads_the_same_as_the_code():
    assert sectors.bucket_for_sic(2834) == sectors.bucket_for_sic(" 2834 ") == "Biotech / Pharma"
    assert sectors.bucket_for_sic("0100") == sectors.bucket_for_sic(100)


def test_the_table_uses_only_the_engines_own_bucket_names():
    assert {bucket for _, _, bucket in sectors.TABLE} <= ENGINE_BUCKETS
    assert sectors.GENERAL == screener.DEFAULT_SECTOR_BUCKET


def test_the_table_covers_every_code_once_with_no_gap_and_no_overlap():
    assert sectors.TABLE[0][0] == 100
    assert sectors.TABLE[-1][1] == 9999
    for (_, hi, _), (lo, _, _) in zip(sectors.TABLE, sectors.TABLE[1:]):
        assert lo == hi + 1
    assert all(lo <= hi for lo, hi, _ in sectors.TABLE)


# --- how often the two sources disagree ---------------------------------------------

def _row(key, sic, industry):
    return {"key": key, "sic": sic, "finnhub_industry": industry}


def test_compare_sorts_every_name_into_exactly_one_outcome():
    rows = [
        _row("A", "7372", "Software"),                       # both say Technology
        _row("B", "2834", "Pharmaceuticals"),                # both say Biotech / Pharma
        _row("C", "5912", "Health Care"),                    # SEC: Retail; Finnhub: Healthcare
        _row("D", "3620", "Electrical Equipment"),           # Finnhub's words match no bucket
        _row("E", "7389", "Financial Services"),             # SEC code is a catch-all
        _row("F", "7389", "Professional Services"),          # neither names a sector
        _row("G", None, "Banking"),                          # no SEC code
        _row("H", "6021", None),                             # no Finnhub industry
        _row("I", None, None),                               # neither
    ]

    got = sectors.compare(rows)

    assert got["n"] == 9
    assert got["counts"] == {
        "same_bucket": 2,
        "different_bucket": 1,
        "only_sec_names_a_sector": 1,
        "only_finnhub_names_a_sector": 1,
        "neither_names_a_sector": 1,
        "no_sec_code": 1,
        "no_finnhub_industry": 1,
        "no_source_at_all": 1,
    }
    assert sum(got["counts"].values()) == got["n"]
    assert got["different"] == [{"key": "C", "sic": "5912", "sec": "Retail / Consumer",
                                 "finnhub_industry": "Health Care", "finnhub": "Healthcare Services"}]
    assert got["cells"] == {"Healthcare Services -> Retail / Consumer": 1}
    assert got["by_finnhub_bucket"]["Technology / Software"] == {"n": 1, "same": 1}
    assert got["by_finnhub_bucket"]["Healthcare Services"] == {"n": 1, "same": 0}


def test_compare_gives_the_share_that_agree_among_names_both_sources_place():
    rows = [_row("A", "7372", "Software"), _row("B", "2834", "Pharmaceuticals"),
            _row("C", "5912", "Health Care"), _row("D", "3620", "Electrical Equipment")]

    got = sectors.compare(rows)

    assert got["both_name_a_sector"] == 3
    assert got["share_same_of_both"] == pytest.approx(2 / 3)


def test_compare_of_nothing_has_no_share():
    got = sectors.compare([])

    assert got["n"] == 0 and got["both_name_a_sector"] == 0
    assert got["share_same_of_both"] is None
