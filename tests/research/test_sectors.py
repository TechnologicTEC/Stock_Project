"""
Sector coverage of a universe. A stock with no sector is scored on the generic
valuation curves instead of its sector's, with no error: the bug that mis-scored
9% of the live leaderboard. The historical rebuild has the same silent fallback,
so research code counts it before it scores anything.
"""
from __future__ import annotations

from research.lab0 import sectors


def _profile(ticker, sector):
    blob = ('{"ticker": "%s", "name": "%s Inc", "sector": %s, "country": "US", '
            '"market_cap": 1000.0, "currency": "USD"}'
            % (ticker, ticker, "null" if sector is None else '"%s"' % sector))
    return {"cache_key": f"profile:{ticker}", "value_json": blob, "fetched_at": "2026-11-29T13:11:05"}


ROWS = [
    _profile("A", "Life Sciences Tools & Services"),
    _profile("NEE", "Electric Utilities"),
    _profile("CTAS", "Commercial Services & Supplies"),   # real industry, no keyword matches it
    _profile("XYZ", None),
    _profile("NOTINUNIVERSE", "Banks"),
]


def test_each_name_is_placed_in_exactly_one_group():
    found = sectors.sector_coverage(["A", "NEE", "CTAS", "XYZ", "GONE"], ROWS)

    assert found["no_profile"] == ["GONE"]
    assert found["no_industry"] == ["XYZ"]
    assert found["unmatched_industry"] == {"CTAS": "Commercial Services & Supplies"}
    assert found["buckets"] == {"Biotech / Pharma": 1, "Utilities": 1, "General": 3}
    assert found["n_tickers"] == 5


def test_names_outside_the_universe_are_not_counted():
    found = sectors.sector_coverage(["A"], ROWS)

    assert found["buckets"] == {"Biotech / Pharma": 1}
    assert found["no_profile"] == [] and found["no_industry"] == []


def test_ticker_case_and_spacing_do_not_lose_a_profile():
    found = sectors.sector_coverage([" nee "], ROWS)

    assert found["no_profile"] == []
    assert found["buckets"] == {"Utilities": 1}


def test_profiles_for_inputs_gives_the_engine_the_same_triple_it_builds_itself():
    """The rebuild passes the sector in (inputs['profile']) so the engine never
    falls back silently. The triple is (bucket, raw industry, company name), as
    engine.screener_history._profile_bits returns."""
    triples = sectors.profile_inputs(["A", "XYZ", "GONE"], ROWS)

    assert triples["A"] == ("Biotech / Pharma", "Life Sciences Tools & Services", "A Inc")
    assert triples["XYZ"] == ("General", None, "XYZ Inc")
    assert "GONE" not in triples


# --- sector from the SEC industry code, for names with no profile ------------

SIC_PAIRS = [("6022", "Banks / Financials"), ("6022", "Banks / Financials"), ("6022", "General"),
             ("6021", "Banks / Financials"), ("3674", "Technology / Software"), ("3672", "General"),
             ("3672", "Industrials / Materials"), ("2834", "Biotech / Pharma")]


def test_a_code_gets_the_bucket_most_of_todays_names_with_that_code_have():
    assert sectors.bucket_for_sic("6022", SIC_PAIRS) == ("Banks / Financials", 4)


def test_an_unseen_code_falls_back_to_three_digits_then_two():
    assert sectors.bucket_for_sic("6029", SIC_PAIRS) == ("Banks / Financials", 3)
    assert sectors.bucket_for_sic("2890", SIC_PAIRS) == ("Biotech / Pharma", 2)


def test_a_code_with_no_relative_at_all_gets_no_bucket():
    assert sectors.bucket_for_sic("9995", SIC_PAIRS) == (None, 0)
    assert sectors.bucket_for_sic("", SIC_PAIRS) == (None, 0)
    assert sectors.bucket_for_sic(None, SIC_PAIRS) == (None, 0)


def test_a_tie_is_broken_the_same_way_every_time():
    assert sectors.bucket_for_sic("3672", SIC_PAIRS) == ("General", 4)
    assert sectors.bucket_for_sic("3672", list(reversed(SIC_PAIRS))) == ("General", 4)
