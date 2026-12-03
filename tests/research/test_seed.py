"""
Seeding the scratch database with the reference rows production already holds
(sector profiles, spin-off adjustments, the remembered price mode), so a research
rebuild reads the same sectors and the same adjusted prices as production,
instead of silently diverging or calling Finnhub 900 times.
"""
from __future__ import annotations

import sqlite3
from datetime import date, datetime

import pytest

from db import session as db_session
from engine import cache, price_history, screener_history, spinoffs
from engine.data_sources import finnhub_client
from research.lab0 import guard, seed

# Rows shaped exactly as copied from production api_cache on 2 Dec 2026.
PROFILE_A = {"cache_key": "profile:A", "fetched_at": "2026-11-20T13:11:05.825468",
             "value_json": '{"ticker": "A", "name": "Agilent Technologies Inc", '
                           '"sector": "Life Sciences Tools & Services", "country": "US", '
                           '"market_cap": 50746.984399368426, "currency": "USD"}'}
SPINOFFS = {"cache_key": "spinoff_adjustments", "fetched_at": "2026-11-03T03:11:26.887173",
            "value_json": '{"APTV": [{"ex_date": "2026-04-01", "factor": 0.869933, "new_symbol": "VGNT", '
                          '"rate": 0.33333333333, "applied_at": "2026-10-17T08:30:37"}]}'}
PRICE_MODE = {"cache_key": "price_mode:HON", "fetched_at": "2026-10-17T08:47:27.269048",
              "value_json": '"raw"'}
NOW = datetime(2026, 12, 2, 6, 0, 0)


@pytest.fixture(autouse=True)
def restore_database_url(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)


def test_seeding_is_refused_unless_the_app_is_on_the_scratch_file(tmp_path):
    # conftest's in-memory database is not the scratch file
    with pytest.raises(guard.NotScratchError):
        seed.seed_api_cache([PROFILE_A], scratch=tmp_path / "lab.db", now=NOW)

    assert cache.get_value("profile:A") is None  # and nothing was written where it was pointed


def test_a_seeded_profile_gives_the_engine_its_sector_without_calling_finnhub(tmp_path, monkeypatch):
    """The copied profile is 12 days old and the engine's profile cache expires
    after 7, so a row seeded with its original timestamp would be refetched from
    Finnhub for every name (and blanked to the default sector on any refusal)."""
    scratch = tmp_path / "lab.db"
    guard.use_scratch(scratch)

    def no_network(ticker):
        raise AssertionError(f"Finnhub was called for {ticker}")
    monkeypatch.setattr(finnhub_client, "get_company_profile", no_network)

    seed.seed_api_cache([PROFILE_A], scratch=scratch, now=datetime.utcnow())

    bucket, raw_industry, name = screener_history._profile_bits("A")
    assert raw_industry == "Life Sciences Tools & Services"
    assert name == "Agilent Technologies Inc"
    assert bucket == "Biotech / Pharma"   # "life sciences" is one of that bucket's keywords


def test_seeded_spin_off_adjustments_are_applied_to_freshly_fetched_bars(tmp_path):
    scratch = tmp_path / "lab.db"
    guard.use_scratch(scratch)
    seed.seed_api_cache([SPINOFFS], scratch=scratch, now=NOW)

    bars = [{"date": date(2026, 3, 31), "open": 100.0, "high": 100.0, "low": 100.0, "close": 100.0, "volume": 1},
            {"date": date(2026, 4, 1), "open": 87.0, "high": 87.0, "low": 87.0, "close": 87.0, "volume": 1}]
    adjusted = spinoffs.adjust_bars("APTV", bars)

    assert adjusted[0]["close"] == pytest.approx(86.9933)   # before the ex-date: scaled
    assert adjusted[1]["close"] == 87.0                      # on the ex-date: untouched


def test_the_seeded_price_mode_is_what_the_price_loader_remembers(tmp_path):
    scratch = tmp_path / "lab.db"
    guard.use_scratch(scratch)
    seed.seed_api_cache([PRICE_MODE], scratch=scratch, now=NOW)

    assert cache.get_value(price_history._price_mode_key("HON")) == "raw"


def test_reference_rows_keep_their_date_and_only_ttl_rows_are_restamped(tmp_path):
    scratch = tmp_path / "lab.db"
    guard.use_scratch(scratch)

    counts = seed.seed_api_cache([PROFILE_A, SPINOFFS, PRICE_MODE], scratch=scratch, now=NOW)
    db_session.get_engine().dispose()

    assert counts == {"profile": 1, "spinoff_adjustments": 1, "price_mode": 1}
    with sqlite3.connect(scratch) as raw:
        stamps = dict(raw.execute("select cache_key, substr(fetched_at, 1, 19) from api_cache").fetchall())
    assert stamps == {"profile:A": "2026-12-02 06:00:00",
                      "spinoff_adjustments": "2026-11-03 03:11:26",
                      "price_mode:HON": "2026-10-17 08:47:27"}


def test_seeding_twice_updates_rows_instead_of_failing_or_duplicating(tmp_path):
    scratch = tmp_path / "lab.db"
    guard.use_scratch(scratch)
    seed.seed_api_cache([PRICE_MODE], scratch=scratch, now=NOW)

    seed.seed_api_cache([{**PRICE_MODE, "value_json": '"split"'}], scratch=scratch, now=NOW)

    assert cache.get_value("price_mode:HON") == "split"
