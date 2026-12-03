"""
The research rebuild loop. It scores every name on every date with the engine's
own reconstruction and scoring functions, and differs from the engine's loop in
three ways only: it never fetches anything (all inputs are handed in), it never
defaults a sector silently, and it accounts for every (name, date) instead of
dropping the ones that cannot be scored.
"""
from __future__ import annotations

from datetime import date, timedelta

import pandas as pd
import pytest

from engine import price_history, screener_history
from engine.data_sources import analyst_history, edgar_fundamentals
from research.lab0 import rebuild

DATES = [date(2025, 3, 3), date(2025, 6, 2), date(2025, 9, 1)]


def _prices(start_close: float, daily_step: float) -> pd.DataFrame:
    days = pd.bdate_range("2023-01-02", "2025-12-31").date
    closes = [start_close + i * daily_step for i in range(len(days))]
    return pd.DataFrame({"open": closes, "high": closes, "low": closes, "close": closes,
                         "volume": [1_000_000] * len(days)}, index=list(days))


def _pit(revenue: float, net_income: float, shares: float) -> dict:
    """Ten quarters of first-filed facts, each filed 40 days after period end."""
    ends = [date(2023, 3, 31), date(2023, 6, 30), date(2023, 9, 30), date(2023, 12, 31),
            date(2024, 3, 31), date(2024, 6, 30), date(2024, 9, 30), date(2024, 12, 31),
            date(2025, 3, 31), date(2025, 6, 30)]

    def series(base: float, growth: float = 0.02) -> list[dict]:
        return [{"end": e.isoformat(), "filed": (e + timedelta(days=40)).isoformat(),
                 "value": base * (1 + growth) ** i, "currency": "USD"} for i, e in enumerate(ends)]

    return {"revenue": series(revenue), "gross_profit": series(revenue * 0.45),
            "net_income": series(net_income), "eps_diluted": series(net_income / shares),
            "equity": series(revenue * 2.0, 0.01), "assets": series(revenue * 5.0, 0.01),
            "liabilities": series(revenue * 3.0, 0.01), "long_term_debt": series(revenue * 1.0, 0.0),
            "shares": series(shares, 0.0)}


def _universe() -> dict[str, rebuild.NameData]:
    return {
        "AAA": rebuild.NameData(key="AAA", ticker="AAA", pit=_pit(1e9, 1.5e8, 1e8), prices=_prices(50, 0.05),
                                profile=("Technology / Software", "Software", "Aaa Inc")),
        "BBB": rebuild.NameData(key="BBB", ticker="BBB", pit=_pit(4e9, 2.0e8, 5e8), prices=_prices(20, -0.004),
                                profile=("Utilities", "Electric Utilities", "Bbb Corp")),
    }


@pytest.fixture
def no_fetching(monkeypatch):
    """Every way the engine's reconstruction can reach outside what it was given."""
    def refuse(name):
        def _refuse(*args, **kwargs):
            raise AssertionError(f"the rebuild reached for {name}")
        return _refuse
    monkeypatch.setattr(price_history, "get_history_df", refuse("price_history.get_history_df"))
    monkeypatch.setattr(edgar_fundamentals, "get_pit_fundamentals", refuse("EDGAR"))
    monkeypatch.setattr(screener_history, "_profile_bits", refuse("the profile cache"))
    monkeypatch.setattr(analyst_history, "recommendation_as_of", refuse("yfinance analyst history"))


def test_scores_equal_the_engines_own_single_name_reconstruction(no_fetching):
    names = _universe()

    rows, _ = rebuild.score_dates(names, DATES)

    assert len(rows) == 6
    for row in rows:
        data = names[row["key"]]
        engine = screener_history.historical_screener_score(
            data.ticker, row["date"], include_news=False, include_analyst=False,
            span_df=data.prices, inputs={"pit": data.pit, "profile": data.profile})
        assert engine["overall_score"] is not None            # the fixture really is scoreable
        assert row["score"] == engine["overall_score"]
        assert row["factors"] == engine["factor_scores"]
        assert row["recommendation"] == engine["recommendation"]
        assert row["status"] == "scored"


def test_the_sector_handed_in_is_the_sector_scored_on(no_fetching):
    rows, _ = rebuild.score_dates(_universe(), DATES[:1])

    by_key = {r["key"]: r for r in rows}
    assert (by_key["AAA"]["sector_bucket"], by_key["AAA"]["raw_industry"]) == ("Technology / Software", "Software")
    assert (by_key["BBB"]["sector_bucket"], by_key["BBB"]["raw_industry"]) == ("Utilities", "Electric Utilities")


def test_a_name_with_no_profile_stops_the_run_instead_of_scoring_on_the_default_sector(no_fetching):
    names = _universe()
    names["CCC"] = rebuild.NameData(key="CCC", ticker="CCC", pit=_pit(1e9, 1e8, 1e8),
                                    prices=_prices(10, 0.01), profile=None)

    with pytest.raises(rebuild.MissingInputError) as stopped:
        rebuild.score_dates(names, DATES)

    assert "CCC" in str(stopped.value)


def test_names_that_cannot_be_scored_are_kept_and_say_why(no_fetching):
    names = _universe()
    names["NOFACTS"] = rebuild.NameData(key="NOFACTS", ticker="NOFACTS", pit={}, prices=_prices(10, 0.01),
                                        profile=("General", None, "No Facts Ltd"))
    names["NOTHING"] = rebuild.NameData(
        key="NOTHING", ticker="NOTHING", profile=("General", None, "Nothing Ltd"),
        # facts exist, but none was filed before the dates, and there are no prices
        pit={k: [{"end": "2025-09-30", "filed": "2025-11-09", "value": 1.0, "currency": "USD"}]
             for k in ("revenue", "net_income", "shares")},
        prices=_prices(10, 0.01).iloc[0:0])

    rows, _ = rebuild.score_dates(names, DATES)

    status = {(r["key"], r["date"]): r["status"] for r in rows}
    assert len(rows) == 12                                   # 4 names x 3 dates, none dropped
    assert {status[("NOFACTS", d)] for d in DATES} == {"no_fundamentals"}
    assert {status[("NOTHING", d)] for d in DATES} == {"no_score"}
    assert all(r["score"] is None for r in rows if r["status"] != "scored")


def test_coverage_counts_every_name_in_and_out_by_date_and_sector(no_fetching):
    names = _universe()
    names["NOFACTS"] = rebuild.NameData(key="NOFACTS", ticker="NOFACTS", pit={}, prices=_prices(10, 0.01),
                                        profile=("Utilities", "Gas Utilities", "No Facts Ltd"))

    _, coverage = rebuild.score_dates(names, DATES[:2])

    assert coverage == [
        {"date": DATES[0], "n_in": 3, "n_scored": 2, "n_no_fundamentals": 1, "n_no_score": 0,
         "by_sector": {"Technology / Software": {"in": 1, "scored": 1},
                       "Utilities": {"in": 2, "scored": 1}}},
        {"date": DATES[1], "n_in": 3, "n_scored": 2, "n_no_fundamentals": 1, "n_no_score": 0,
         "by_sector": {"Technology / Software": {"in": 1, "scored": 1},
                       "Utilities": {"in": 2, "scored": 1}}},
    ]


def test_a_key_can_differ_from_the_ticker_so_a_past_member_is_not_confused_with_a_reused_symbol(no_fetching):
    names = {"AAA@0000001": rebuild.NameData(key="AAA@0000001", ticker="AAA", pit=_pit(1e9, 1.5e8, 1e8),
                                             prices=_prices(50, 0.05),
                                             profile=("Technology / Software", "Software", "Old Aaa Inc")),
             "AAA@0000002": rebuild.NameData(key="AAA@0000002", ticker="AAA", pit=_pit(4e9, 2.0e8, 5e8),
                                             prices=_prices(20, -0.004),
                                             profile=("Utilities", "Electric Utilities", "New Aaa Corp"))}

    rows, _ = rebuild.score_dates(names, DATES[:1])

    by_key = {r["key"]: r for r in rows}
    assert set(by_key) == {"AAA@0000001", "AAA@0000002"}
    assert by_key["AAA@0000001"]["score"] != by_key["AAA@0000002"]["score"]
    assert by_key["AAA@0000001"]["ticker"] == by_key["AAA@0000002"]["ticker"] == "AAA"


def test_rows_flatten_to_one_table_row_per_name_date():
    rows, _ = rebuild.score_dates(_universe(), DATES[:1])

    frame = rebuild.to_frame(rows)

    assert list(frame["key"]) == ["AAA", "BBB"]
    assert {"date", "key", "ticker", "status", "score", "recommendation", "sector_bucket", "raw_industry",
            "f_valuation", "f_growth", "f_profitability", "f_momentum", "f_sentiment",
            "f_analyst_confidence", "m_peTTM", "m_pbAnnual", "m_psTTM"} <= set(frame.columns)
    assert frame.loc[0, "f_valuation"] == rows[0]["factors"]["valuation"]
    assert frame.loc[0, "m_peTTM"] == pytest.approx(rows[0]["metrics"]["peTTM"])
    assert pd.isna(frame.loc[0, "f_sentiment"])


# --- corrected inputs: the same scoring on fundamentals changed by the caller ---

def test_an_adjustment_changes_only_the_names_and_metrics_it_touches(no_fetching):
    names = _universe()
    plain, _ = rebuild.score_dates(names, DATES)
    seen = []

    def double_aaa_valuation(key, as_of, metrics):
        seen.append((key, as_of))
        if key != "AAA":
            return metrics
        return {**metrics, **{m: metrics[m] * 2 for m in ("peTTM", "pbAnnual", "psTTM") if m in metrics}}

    adjusted, _ = rebuild.score_dates(names, DATES, adjust=double_aaa_valuation)

    assert sorted(seen) == sorted((key, d) for key in names for d in DATES)     # asked once per name-date
    for before, after in zip(plain, adjusted):
        if before["key"] == "BBB":
            assert after == before
            continue
        assert after["metrics"]["peTTM"] == pytest.approx(before["metrics"]["peTTM"] * 2)
        assert after["factors"]["valuation"] < before["factors"]["valuation"]     # dearer scores lower
        for factor in ("growth", "profitability", "momentum"):
            assert after["factors"][factor] == before["factors"][factor]


def test_an_adjustment_that_returns_the_metrics_unchanged_changes_nothing(no_fetching):
    names = _universe()

    plain, coverage = rebuild.score_dates(names, DATES)
    same, coverage_again = rebuild.score_dates(names, DATES, adjust=lambda key, as_of, metrics: metrics)

    assert same == plain and coverage_again == coverage


def test_the_engines_own_inputs_are_not_altered_by_an_adjustment(no_fetching):
    names = _universe()
    built = screener_history.historical_raw_data("AAA", DATES[0], include_analyst=False,
                                                 span_df=names["AAA"].prices,
                                                 inputs={"pit": names["AAA"].pit, "profile": names["AAA"].profile})
    before = dict(built[0].fundamentals)

    rebuild.score_dates(names, DATES, adjust=lambda key, as_of, metrics: {**metrics, "peTTM": 1.0})
    again = screener_history.historical_raw_data("AAA", DATES[0], include_analyst=False,
                                                 span_df=names["AAA"].prices,
                                                 inputs={"pit": names["AAA"].pit, "profile": names["AAA"].profile})

    assert dict(again[0].fundamentals) == before
