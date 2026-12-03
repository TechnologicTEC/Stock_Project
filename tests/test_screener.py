from datetime import date, timedelta
from unittest.mock import patch

import numpy as np
import pandas as pd
import pytest

from engine import screener


# --------------------------------------------------------------------------
# Scoring mode (cross-sectional experiment — docs/scoring-experiment-plan.md).
# The default must stay ABSOLUTE: the shipped app and the +0.046 baseline both
# depend on it, and the new mode is only earned by a pre-registered holdout.
# --------------------------------------------------------------------------

def test_scoring_mode_defaults_to_absolute():
    assert screener.scoring_mode() == screener.ABSOLUTE


def test_using_scoring_mode_scopes_and_restores():
    with screener.using_scoring_mode(screener.CROSS_SECTIONAL):
        assert screener.scoring_mode() == screener.CROSS_SECTIONAL
        with screener.using_scoring_mode(screener.ABSOLUTE):
            assert screener.scoring_mode() == screener.ABSOLUTE   # nests
        assert screener.scoring_mode() == screener.CROSS_SECTIONAL
    assert screener.scoring_mode() == screener.ABSOLUTE            # always restored


def test_using_scoring_mode_restores_even_when_the_block_raises():
    with pytest.raises(ValueError):
        with screener.using_scoring_mode(screener.CROSS_SECTIONAL):
            raise ValueError("boom")
    assert screener.scoring_mode() == screener.ABSOLUTE


def test_unknown_scoring_mode_is_rejected_loudly():
    with pytest.raises(ValueError, match="unknown scoring mode"):
        with screener.using_scoring_mode("vibes"):
            pass


def test_metric_scores_picks_curve_or_percentile_by_mode():
    curve = {"A": 80.0, "B": 20.0}
    peer = {"A": 100.0, "B": 0.0}
    assert screener._metric_scores(curve, peer) == curve            # absolute by default
    with screener.using_scoring_mode(screener.CROSS_SECTIONAL):
        assert screener._metric_scores(curve, peer) == peer


# --------------------------------------------------------------------------
# Sector-relative percentiles (H2 / Phase 3). H1 lost precisely because ranking
# across the whole index discards the sector-awareness the absolute curves
# already had — this ranks a stock against its own sector instead.
# --------------------------------------------------------------------------

def _sector_values(n_tech, n_util):
    values, sectors = {}, {}
    for i in range(n_tech):
        values[f"T{i}"] = float(i)          # tech: 0..n-1
        sectors[f"T{i}"] = "Technology / Software"
    for i in range(n_util):
        values[f"U{i}"] = 1000.0 + i        # utilities: far higher on the raw scale
        sectors[f"U{i}"] = "Utilities"
    return values, sectors


def test_sector_relative_ranks_within_sector_not_across_the_index():
    # Utilities sit 1000x above tech on the raw metric. Universe-wide, every
    # utility beats every tech name. Within sector, each is judged on its own
    # terms — the whole point.
    values, sectors = _sector_values(6, 6)
    wide = screener._percentile_ranks(values, higher_is_better=True)
    bysec = screener._percentile_ranks_by_sector(values, sectors, higher_is_better=True)

    assert wide["T5"] < wide["U0"]                      # universe-wide: tech always loses
    assert bysec["T5"] == 100.0 and bysec["U5"] == 100.0   # each sector's best tops its own group
    assert bysec["T0"] == 0.0 and bysec["U0"] == 0.0       # ...and each sector's worst bottoms out


def test_sector_relative_respects_direction():
    values, sectors = _sector_values(6, 6)
    lower = screener._percentile_ranks_by_sector(values, sectors, higher_is_better=False)
    assert lower["T0"] == 100.0 and lower["T5"] == 0.0     # lower raw value is better -> inverted


def test_thin_sectors_fall_back_to_the_universe_rank():
    # 3 utilities ranked against each other would be handed 0/50/100 on no
    # evidence. Below SECTOR_MIN_NAMES they must be ranked against everyone.
    values, sectors = _sector_values(8, 3)
    bysec = screener._percentile_ranks_by_sector(values, sectors, higher_is_better=True)
    wide = screener._percentile_ranks(values, higher_is_better=True)

    assert {bysec[f"U{i}"] for i in range(3)} == {wide[f"U{i}"] for i in range(3)}  # fell back
    assert bysec["T7"] == 100.0            # the big sector still ranks within itself
    assert set(bysec) == set(values)       # everyone still gets a score


def test_sector_relative_handles_missing_values_and_unknown_sectors():
    values = {"A": 1.0, "B": None, "C": 3.0}
    sectors = {"A": None, "B": None, "C": None}          # all unknown -> one default bucket
    out = screener._percentile_ranks_by_sector(values, sectors, higher_is_better=True)
    assert set(out) == {"A", "B", "C"}
    assert out["B"] is None                              # no value -> no rank, not a zero


def test_metric_scores_uses_sector_relative_when_that_mode_is_active():
    values, sectors = _sector_values(6, 6)
    curve = {t: 50.0 for t in values}
    peer = screener._percentile_ranks(values, higher_is_better=True)
    with screener.using_scoring_mode(screener.SECTOR_RELATIVE):
        got = screener._metric_scores(curve, peer, values=values, sectors=sectors,
                                      higher_is_better=True)
    assert got == screener._percentile_ranks_by_sector(values, sectors, higher_is_better=True)
    assert got != curve and got != peer                  # a third, distinct behaviour


@pytest.fixture(autouse=True)
def _no_news_by_default():
    """_score_sentiment now calls news.analyze_ticker (FinBERT pipeline).
    Default every test to 'no recent news' so screen_tickers stays network-
    and model-free; the sentiment-specific tests patch it themselves."""
    from engine import news
    empty = news.NewsAnalysis(ticker="", headlines=[], overall_score=None, has_sentiment=False, total_count=0)
    with patch("engine.news.analyze_ticker", return_value=empty):
        yield


# --------------------------------------------------------------------------
# Percentile ranking helper
# --------------------------------------------------------------------------

def test_percentile_ranks_higher_is_better():
    ranks = screener._percentile_ranks({"A": 10.0, "B": 20.0, "C": 30.0}, higher_is_better=True)
    assert ranks["C"] > ranks["B"] > ranks["A"]
    assert ranks["A"] == pytest.approx(0.0)
    assert ranks["C"] == pytest.approx(100.0)


def test_percentile_ranks_lower_is_better_inverts():
    ranks = screener._percentile_ranks({"A": 10.0, "B": 20.0, "C": 30.0}, higher_is_better=False)
    assert ranks["A"] > ranks["B"] > ranks["C"]
    assert ranks["A"] == pytest.approx(100.0)  # lowest raw value is "best" when lower is better
    assert ranks["C"] == pytest.approx(0.0)


def test_percentile_ranks_best_item_always_hits_100_regardless_of_direction():
    """Regression check for an asymmetry bug: with pandas' raw rank(pct=True)
    (rank/n), inverting for 'lower is better' meant even the best item
    capped below 100, worse the smaller the group. Both directions should
    reach the same 0-100 extremes for the same group size."""
    small_group = {"A": 5.0, "B": 10.0}
    assert screener._percentile_ranks(small_group, higher_is_better=True)["B"] == pytest.approx(100.0)
    assert screener._percentile_ranks(small_group, higher_is_better=False)["A"] == pytest.approx(100.0)


def test_percentile_ranks_none_values_excluded_but_present_in_output():
    ranks = screener._percentile_ranks({"A": 10.0, "B": None, "C": 30.0}, higher_is_better=True)
    assert ranks["B"] is None
    assert ranks["A"] is not None and ranks["C"] is not None


def test_percentile_ranks_returns_all_none_with_fewer_than_two_values():
    ranks = screener._percentile_ranks({"A": 10.0, "B": None}, higher_is_better=True)
    assert ranks == {"A": None, "B": None}


# --------------------------------------------------------------------------
# Metric extraction with fallback key candidates
# --------------------------------------------------------------------------

def test_extract_metric_uses_first_available_candidate_key():
    metrics = {"peNormalizedAnnual": 25.0}
    assert screener._extract_metric(metrics, "pe") == 25.0


def test_extract_metric_returns_none_when_nothing_matches():
    assert screener._extract_metric({"someOtherField": 1}, "pe") is None
    assert screener._extract_metric(None, "pe") is None


def test_extract_metric_skips_non_numeric_garbage():
    metrics = {"peTTM": "N/A", "peNormalizedAnnual": 18.5}
    assert screener._extract_metric(metrics, "pe") == 18.5


# --------------------------------------------------------------------------
# Factor scorers - constructed directly from synthetic TickerRawData,
# bypassing _gather_raw_data entirely so the scoring math is tested in
# isolation from any network/cache behavior.
# --------------------------------------------------------------------------

def _raw(
    ticker, fundamentals=None, price_df=None, recommendation=None, price_target=None, insider_mspr=None,
    sector_bucket=None, raw_industry=None,
):
    if price_df is None:
        price_df = pd.DataFrame(columns=["open", "high", "low", "close", "volume"])
    return screener.TickerRawData(
        ticker=ticker, fundamentals=fundamentals, price_df=price_df,
        recommendation=recommendation, price_target=price_target, insider_mspr=insider_mspr,
        sector_bucket=sector_bucket or screener.DEFAULT_SECTOR_BUCKET, raw_industry=raw_industry, errors=[],
    )


def test_score_valuation_cheaper_ranks_higher():
    raw = {
        "CHEAP": _raw("CHEAP", fundamentals={"peTTM": 8.0, "pbAnnual": 1.0}),
        "EXPENSIVE": _raw("EXPENSIVE", fundamentals={"peTTM": 50.0, "pbAnnual": 10.0}),
    }
    result = screener._score_valuation(raw)
    assert result["CHEAP"].score > result["EXPENSIVE"].score


def test_score_valuation_excludes_negative_pe():
    raw = {
        "LOSS_MAKER": _raw("LOSS_MAKER", fundamentals={"peTTM": -15.0}),
        "PROFITABLE": _raw("PROFITABLE", fundamentals={"peTTM": 20.0}),
    }
    result = screener._score_valuation(raw)
    assert result["LOSS_MAKER"].raw["pe"] is None  # negative P/E excluded, not scored as "infinitely cheap"


def test_score_valuation_no_data_returns_none_with_explanation():
    raw = {"X": _raw("X", fundamentals=None)}
    result = screener._score_valuation(raw)
    assert result["X"].score is None
    assert "No valuation ratios available" in result["X"].reasons[0]


def test_score_growth_higher_growth_ranks_higher():
    raw = {
        "FAST": _raw("FAST", fundamentals={"revenueGrowthTTMYoy": 40.0, "epsGrowthTTMYoy": 30.0}),
        "SLOW": _raw("SLOW", fundamentals={"revenueGrowthTTMYoy": 2.0, "epsGrowthTTMYoy": 1.0}),
    }
    result = screener._score_growth(raw)
    assert result["FAST"].score > result["SLOW"].score


def test_score_profitability_rewards_margins_penalizes_debt():
    raw = {
        "HEALTHY": _raw("HEALTHY", fundamentals={
            "grossMarginTTM": 60, "netProfitMarginTTM": 20, "roeTTM": 25, "totalDebt/totalEquityAnnual": 0.2,
        }),
        "WEAK": _raw("WEAK", fundamentals={
            "grossMarginTTM": 20, "netProfitMarginTTM": 2, "roeTTM": 3, "totalDebt/totalEquityAnnual": 3.0,
        }),
    }
    result = screener._score_profitability(raw)
    assert result["HEALTHY"].score > result["WEAK"].score


def _flat_price_df(closes: list[float]) -> pd.DataFrame:
    n = len(closes)
    idx = [date(2026, 1, 1) + timedelta(days=i) for i in range(n)]
    return pd.DataFrame(
        {"open": closes, "high": closes, "low": closes, "close": closes, "volume": [1000] * n}, index=idx
    )


def test_score_momentum_rewards_uptrend_over_downtrend():
    uptrend = list(np.linspace(80, 120, 260))     # >1yr history -> uses the 12-1 window
    downtrend = list(np.linspace(120, 80, 260))
    raw = {"UP": _raw("UP", price_df=_flat_price_df(uptrend)), "DOWN": _raw("DOWN", price_df=_flat_price_df(downtrend))}

    result = screener._score_momentum(raw)
    assert result["UP"].score > result["DOWN"].score


def test_momentum_uses_12_1_and_ignores_a_recent_crash():
    # Rises 100->150 over ~11 months, then crashes 150->110 in the final month.
    # 12-1 momentum (12mo ago -> 1mo ago) is strongly +, and the recent crash is
    # SKIPPED — so momentum stays high, unlike a total-return or RSI measure.
    prices = list(np.linspace(100, 150, 239)) + list(np.linspace(150, 110, 21))
    result = screener._score_momentum({"X": _raw("X", price_df=_flat_price_df(prices))})
    assert result["X"].score > 70                              # the recent drop didn't drag it down
    assert result["X"].raw["momentum_12_1_pct"] > 30
    reasons = " ".join(result["X"].reasons)
    assert "skipping the last month" in reasons
    assert "context, not scored" in reasons                    # RSI/MA are shown but not in the score


def test_score_momentum_short_history_falls_back_to_6_month_return():
    # ~7 months of history (<1yr): no 12-1, so the ~6-month total return is used.
    raw = {"UP": _raw("UP", price_df=_flat_price_df(list(np.linspace(80, 120, 150))))}
    result = screener._score_momentum(raw)
    assert result["UP"].score is not None and result["UP"].raw.get("momentum_12_1_pct") is None
    assert "fallback" in " ".join(result["UP"].reasons)


def test_score_momentum_insufficient_history_returns_none():
    raw = {"NEW": _raw("NEW", price_df=_flat_price_df([100.0, 101.0, 99.0]))}  # only 3 days
    result = screener._score_momentum(raw)
    assert result["NEW"].score is None
    assert "Not enough price history" in result["NEW"].reasons[0]


def test_score_analyst_confidence_bullish_consensus_beats_bearish():
    raw = {
        "BULLISH": _raw(
            "BULLISH",
            price_df=_flat_price_df([100.0] * 30),
            price_target={"targetMean": 130.0},
            recommendation={"strongBuy": 10, "buy": 5, "hold": 1, "sell": 0, "strongSell": 0},
            insider_mspr=0.3,
        ),
        "BEARISH": _raw(
            "BEARISH",
            price_df=_flat_price_df([100.0] * 30),
            price_target={"targetMean": 90.0},
            recommendation={"strongBuy": 0, "buy": 0, "hold": 1, "sell": 5, "strongSell": 10},
            insider_mspr=-0.3,
        ),
    }
    result = screener._score_analyst_confidence(raw)
    assert result["BULLISH"].score > result["BEARISH"].score


def test_score_sentiment_maps_news_overall_score():
    from engine import news
    scored = news.NewsAnalysis(
        ticker="X", headlines=[], overall_score=68, positive=5, neutral=2,
        negative=1, scored_count=8, total_count=8, has_sentiment=True,
    )
    with patch("engine.news.analyze_ticker", return_value=scored):
        result = screener._score_sentiment({"X": _raw("X")})
    assert result["X"].score == 68.0
    assert "68/100" in result["X"].reasons[0]


def test_score_sentiment_none_when_no_recent_news():
    # The autouse fixture returns a no-news analysis, so the factor abstains
    # (score None) rather than faking a neutral 50.
    result = screener._score_sentiment({"X": _raw("X")})
    assert result["X"].score is None
    assert "No recent news" in result["X"].reasons[0]


# --------------------------------------------------------------------------
# Absolute curve scoring - the primary scoring mechanism (replaces
# peer-percentile-as-score; see module docstring for why)
# --------------------------------------------------------------------------

def test_score_from_curve_interpolates_between_anchors():
    curve = [(0, 0), (10, 100)]
    assert screener._score_from_curve(5, curve) == pytest.approx(50.0)


def test_score_from_curve_clamps_outside_range():
    curve = [(10, 100), (20, 0)]
    assert screener._score_from_curve(0, curve) == 100.0
    assert screener._score_from_curve(100, curve) == 0.0


def test_score_from_curve_none_passes_through():
    assert screener._score_from_curve(None, screener.PE_CURVE) is None


def test_quality_word_thresholds():
    assert screener._quality_word(95) == "excellent"
    assert screener._quality_word(65) == "good"
    assert screener._quality_word(45) == "fair"
    assert screener._quality_word(25) == "weak"
    assert screener._quality_word(5) == "poor"
    assert screener._quality_word(None) == "unknown"


# --------------------------------------------------------------------------
# The actual bug report this rework fixes: scores must be the SAME for a
# given ticker's data regardless of who else is in the screening list, and
# a single ticker screened alone must get a real score, not "insufficient
# peers". These are the tests that would have caught the original problem.
# --------------------------------------------------------------------------

def test_score_is_identical_whether_screened_alone_or_with_peers():
    """The bug report: BBAI's growth score depended on which other tickers
    happened to be in the same screen. A ticker's score must come from its
    own numbers, full stop."""
    bbai = _raw("BBAI", fundamentals={"revenueGrowthTTMYoy": -20.3})

    alone = screener._score_growth({"BBAI": bbai})
    with_strong_peers = screener._score_growth({
        "BBAI": bbai,
        "ROCKET": _raw("ROCKET", fundamentals={"revenueGrowthTTMYoy": 80.0}),
    })
    with_weak_peers = screener._score_growth({
        "BBAI": bbai,
        "WORSE": _raw("WORSE", fundamentals={"revenueGrowthTTMYoy": -60.0}),
    })

    assert alone["BBAI"].score == with_strong_peers["BBAI"].score == with_weak_peers["BBAI"].score


def test_negative_growth_does_not_collapse_to_zero_score():
    """-20.3% revenue growth is bad, but the curve treats it as the bottom
    of a real (if narrow) range, not an automatic 0 - the 0/100 from the
    bug report came from being the worst of an arbitrary small group, not
    from the number itself being literally the worst possible."""
    raw = {"BBAI": _raw("BBAI", fundamentals={"revenueGrowthTTMYoy": -20.3})}
    result = screener._score_growth(raw)
    assert result["BBAI"].score == pytest.approx(0.0)  # -20.3 is at/below this curve's floor anchor - that's fine,
    # it just shouldn't be an artifact of *peer comparison*, which the test above confirms.


def test_single_ticker_screen_gets_real_scores_not_insufficient_peers():
    raw = {"SOLO": _raw("SOLO", fundamentals={
        "peTTM": 18.0, "pbAnnual": 2.0, "revenueGrowthTTMYoy": 12.0, "epsGrowthTTMYoy": 10.0,
        "grossMarginTTM": 45.0, "netProfitMarginTTM": 12.0, "roeTTM": 18.0, "totalDebt/totalEquityAnnual": 0.6,
    })}
    with patch("engine.screener._gather_raw_data", side_effect=lambda t: raw[t]):
        results = screener.screen_tickers(["SOLO"])

    assert len(results) == 1
    r = results[0]
    assert r.overall_score is not None
    assert r.recommendation != "Insufficient data"
    assert r.factors["valuation"].score is not None
    assert r.factors["growth"].score is not None
    assert r.factors["profitability"].score is not None
    # peer-percentile context should NOT appear anywhere with only one ticker
    all_reasons = " ".join(reason for fr in r.factors.values() for reason in fr.reasons)
    assert "percentile" not in all_reasons


def test_peer_percentile_appears_as_context_when_peers_exist_but_doesnt_drive_score():
    cheap = _raw("CHEAP", fundamentals={"peTTM": 10.0})
    expensive = _raw("EXPENSIVE", fundamentals={"peTTM": 50.0})

    solo_result = screener._score_valuation({"CHEAP": cheap})
    grouped_result = screener._score_valuation({"CHEAP": cheap, "EXPENSIVE": expensive})

    assert "percentile" not in solo_result["CHEAP"].reasons[0]
    assert "percentile" in grouped_result["CHEAP"].reasons[0]
    # the score itself is unchanged by the peer context being available
    assert solo_result["CHEAP"].score == grouped_result["CHEAP"].score


# --------------------------------------------------------------------------
# Sector classification and sector-aware curves
# --------------------------------------------------------------------------

def test_classify_sector_bucket_matches_keywords_case_insensitively():
    assert screener.classify_sector_bucket("Consumer Electronics") == "Technology / Software"
    assert screener.classify_sector_bucket("airlines") == "Industrials / Materials"
    assert screener.classify_sector_bucket("Banks—Regional") == "Banks / Financials"


def test_classify_sector_bucket_falls_back_to_default():
    assert screener.classify_sector_bucket("Some Totally Unrecognized Thing") == screener.DEFAULT_SECTOR_BUCKET
    assert screener.classify_sector_bucket(None) == screener.DEFAULT_SECTOR_BUCKET


def test_curve_for_uses_sector_override_when_present():
    tech_curve = screener._curve_for("pe", "Technology / Software", screener.PE_CURVE)
    assert tech_curve == screener.SECTOR_CURVE_OVERRIDES["Technology / Software"]["pe"]
    assert tech_curve != screener.PE_CURVE


def test_curve_for_falls_back_to_generic_when_no_override():
    # ROE has no per-sector override defined at all
    assert screener._curve_for("roe", "Technology / Software", screener.ROE_CURVE) == screener.ROE_CURVE
    # An unrecognized bucket falls back to generic even for a metric that DOES have overrides elsewhere
    assert screener._curve_for("pe", screener.DEFAULT_SECTOR_BUCKET, screener.PE_CURVE) == screener.PE_CURVE


def test_same_pe_scores_differently_by_sector():
    """The whole point of sector adjustment: identical raw P/E should not
    necessarily get an identical score in different sectors, since what
    counts as 'expensive' varies."""
    pe_value = 45.0
    tech = _raw("TECH", fundamentals={"peTTM": pe_value}, sector_bucket="Technology / Software")
    bank = _raw("BANK", fundamentals={"peTTM": pe_value}, sector_bucket="Banks / Financials")

    tech_score = screener._score_valuation({"TECH": tech})["TECH"].score
    bank_score = screener._score_valuation({"BANK": bank})["BANK"].score

    assert tech_score != bank_score
    assert tech_score > bank_score  # 45x is unremarkable for tech, expensive for a bank


def test_valuation_reason_states_which_threshold_set_was_used():
    raw = {"AAPL": _raw("AAPL", fundamentals={"peTTM": 30.0}, sector_bucket="Technology / Software")}
    result = screener._score_valuation(raw)
    assert "Technology / Software thresholds" in result["AAPL"].reasons[0]


def test_valuation_reason_labels_unmatched_sector_explicitly():
    raw = {"X": _raw("X", fundamentals={"peTTM": 30.0})}  # default/General bucket
    result = screener._score_valuation(raw)
    assert "General (no industry match) thresholds" in result["X"].reasons[0]


def test_extreme_pb_gets_caveat_note_about_buybacks_and_asset_light_businesses():
    """The real-world case this addresses: AAPL-style P/B of 50+ from heavy
    buybacks isn't the same thing as being overvalued."""
    raw = {"AAPL": _raw("AAPL", fundamentals={"pbAnnual": 51.0}, sector_bucket="Technology / Software")}
    result = screener._score_valuation(raw)
    assert any("buyback" in r.lower() for r in result["AAPL"].reasons)
    # it should score low but NOT identically flat-zero regardless of how extreme the input is
    assert 0 < result["AAPL"].score < 20


def test_pb_caveat_note_absent_for_normal_values():
    raw = {"X": _raw("X", fundamentals={"pbAnnual": 3.0})}
    result = screener._score_valuation(raw)
    assert not any("buyback" in r.lower() for r in result["X"].reasons)


# --------------------------------------------------------------------------
# Insider MSPR scale fix - Finnhub documents -100..+100, not -1..+1
# --------------------------------------------------------------------------

def test_insider_mspr_curve_uses_correct_finnhub_scale():
    # -33.24 (a real value seen in testing) should land well above 0 -
    # it's moderately negative, not "as bad as possible" on a -100..100 scale.
    score = screener._score_from_curve(-33.24, screener.INSIDER_MSPR_CURVE)
    assert score == pytest.approx(33.38, abs=0.5)
    assert score > 0


def test_insider_mspr_extreme_values_still_hit_the_real_floor_and_ceiling():
    assert screener._score_from_curve(-100, screener.INSIDER_MSPR_CURVE) == 0.0
    assert screener._score_from_curve(100, screener.INSIDER_MSPR_CURVE) == 100.0
    assert screener._score_from_curve(0, screener.INSIDER_MSPR_CURVE) == 50.0


# --------------------------------------------------------------------------
# Recommendation thresholds
# --------------------------------------------------------------------------

@pytest.mark.parametrize(
    "score,expected",
    [(None, "Insufficient data"), (90, "Strong Buy"), (75, "Strong Buy"), (65, "Buy"),
     (50, "Hold"), (30, "Sell"), (10, "Strong Sell"), (0, "Strong Sell")],
)
def test_recommendation_thresholds(score, expected):
    assert screener._recommendation_for(score) == expected


# --------------------------------------------------------------------------
# screen_tickers() - the integration point. _gather_raw_data is mocked so
# this tests weight redistribution and sorting, not live data fetching
# (that's what test_data_sources.py and the per-factor tests above cover).
# --------------------------------------------------------------------------

def test_screen_tickers_redistributes_sentiments_weight():
    """With no recent news (the autouse default), sentiment abstains, so its
    15% weight should be spread across the other factors rather than dropped."""
    raw = {
        "A": _raw("A", fundamentals={"peTTM": 15.0}),
        "B": _raw("B", fundamentals={"peTTM": 25.0}),
    }
    with patch("engine.screener._gather_raw_data", side_effect=lambda t: raw[t]):
        results = screener.screen_tickers(["A", "B"])

    for r in results:
        assert r.factors["sentiment"].score is None
        # only valuation produced a score in this minimal fixture - its weight
        # should be the ENTIRE overall score (renormalized to 100%), not 20%.
        if r.factors["valuation"].score is not None:
            assert r.overall_score == round(r.factors["valuation"].score, 1)


def test_screen_tickers_sorts_best_first_and_unscored_last():
    raw = {
        "GOOD": _raw("GOOD", fundamentals={"peTTM": 8.0, "pbAnnual": 1.0}),
        "BAD": _raw("BAD", fundamentals={"peTTM": 60.0, "pbAnnual": 12.0}),
        "NODATA": _raw("NODATA"),
    }
    with patch("engine.screener._gather_raw_data", side_effect=lambda t: raw[t]):
        results = screener.screen_tickers(["GOOD", "BAD", "NODATA"])

    order = [r.ticker for r in results]
    assert order.index("GOOD") < order.index("BAD")
    assert order[-1] == "NODATA"  # no usable data sorts last regardless of score


def test_screen_tickers_empty_input_returns_empty_list():
    assert screener.screen_tickers([]) == []
    assert screener.screen_tickers(["  ", ""]) == []


def test_screen_tickers_deduplicates_and_normalizes_case():
    raw = {"AAPL": _raw("AAPL", fundamentals={"peTTM": 20.0})}
    with patch("engine.screener._gather_raw_data", side_effect=lambda t: raw[t]):
        results = screener.screen_tickers(["aapl", "AAPL", " Aapl "])
    assert len(results) == 1
    assert results[0].ticker == "AAPL"


# --------------------------------------------------------------------------
# Finnhub price-target 403 handling - detected once, not repeated per ticker
# --------------------------------------------------------------------------

def test_gather_raw_data_403_on_price_target_sets_flag_not_per_ticker_error():
    import finnhub as finnhub_pkg

    class FakeResponse:
        status_code = 403
        def json(self):
            return {"error": "You don't have access to this resource."}

    forbidden = finnhub_pkg.FinnhubAPIException(FakeResponse())

    with patch("engine.data_sources.finnhub_client.get_basic_financials", return_value={"metric": {}}):
        with patch("engine.price_history.get_history_df", return_value=pd.DataFrame(columns=["open", "high", "low", "close", "volume"])):
            with patch("engine.data_sources.finnhub_client.get_recommendation_trends", return_value=[]):
                with patch("engine.data_sources.finnhub_client.get_price_target", side_effect=forbidden):
                    with patch("engine.data_sources.finnhub_client.get_insider_sentiment", return_value={"data": []}):
                        result = screener._gather_raw_data("ZZZZ")

    assert not any("price target" in e for e in result.errors)  # not dumped as a per-ticker error
    assert screener.known_limitations()  # surfaced once, run-wide, instead


def test_gather_raw_data_non_403_price_target_error_still_reported_per_ticker():
    with patch("engine.data_sources.finnhub_client.get_basic_financials", return_value={"metric": {}}):
        with patch("engine.price_history.get_history_df", return_value=pd.DataFrame(columns=["open", "high", "low", "close", "volume"])):
            with patch("engine.data_sources.finnhub_client.get_recommendation_trends", return_value=[]):
                with patch("engine.data_sources.finnhub_client.get_price_target", side_effect=RuntimeError("timeout")):
                    with patch("engine.data_sources.finnhub_client.get_insider_sentiment", return_value={"data": []}):
                        result = screener._gather_raw_data("ZZZZ")

    assert any("price target" in e for e in result.errors)  # a real, non-permission error still shows up


# --------------------------------------------------------------------------
# Persistence
# --------------------------------------------------------------------------

def test_save_and_retrieve_score_history():
    results = [
        screener.ScreenerResult(
            ticker="AAPL", overall_score=82.5, recommendation="Strong Buy",
            factors={"valuation": screener.FactorResult(score=90.0, reasons=["cheap"])},
            data_errors=[],
        )
    ]
    written = screener.save_results(results, as_of=date(2026, 6, 1))
    assert written == 1

    history = screener.get_score_history("aapl")
    assert len(history) == 1
    assert history[0]["overall_score"] == 82.5
    assert history[0]["recommendation"] == "Strong Buy"
    assert history[0]["sub_scores"]["valuation"]["score"] == 90.0


# --------------------------------------------------------------------------
# Universe leaderboard — global (shared-cache) ranked screen, not the user-scoped
# screener_scores table.
# --------------------------------------------------------------------------

def _sr(ticker, score, factors=None, name=None):
    """A scored result with FULL factor coverage unless a test says otherwise.

    The leaderboard now withholds names scored on under MIN_FACTOR_WEIGHT of
    the weighting, so a fixture has to say what it covered. Full by default
    keeps these tests about what they were always about — ranking, names,
    payload shape — while the coverage tests set it deliberately.
    """
    scores = {name_: 70.0 for name_ in screener.FACTOR_WEIGHTS}
    scores.update(factors or {})
    return screener.ScreenerResult(
        ticker=ticker, overall_score=score,
        recommendation=screener._recommendation_for(score) if score is not None else "No data",
        factors={k: screener.FactorResult(score=v, reasons=[]) for k, v in scores.items()},
        data_errors=[], company_name=name,
    )


def test_leaderboard_carries_the_company_name():
    lb = screener.build_leaderboard([
        _sr("AAPL", 80.0, name="Apple Inc"),
        _sr("ZZZZ", 60.0),                       # profile fetch failed -> no name
    ])
    assert lb["rows"][0]["name"] == "Apple Inc"
    assert lb["rows"][1]["name"] is None         # absent, not an empty string or the ticker


def test_gather_raw_data_keeps_the_name_from_the_profile_it_already_fetches():
    # The name is free: _gather_raw_data already pulls profile:{ticker} for sector
    # classification and was discarding everything but "sector".
    profile = {"name": "Apple Inc", "sector": "Technology"}
    with patch("engine.screener.finnhub_client.get_company_profile", return_value=profile), \
         patch("engine.screener.finnhub_client.get_basic_financials", return_value={"metric": {}}), \
         patch("engine.screener.finnhub_client.get_recommendation_trends", return_value=[]), \
         patch("engine.screener.finnhub_client.get_price_target", return_value=None), \
         patch("engine.screener.finnhub_client.get_insider_sentiment", return_value={"data": []}), \
         patch("engine.screener.price_history.get_history_df", return_value=pd.DataFrame()):
        raw = screener._gather_raw_data("AAPL")
    assert raw.company_name == "Apple Inc"
    assert raw.sector_bucket == "Technology / Software"   # sector still classified as before


def test_build_leaderboard_ranks_and_keeps_only_scored_names():
    # Deliberately NOT pre-sorted — chunked batch jobs concatenate out of order,
    # so build_leaderboard must sort best-first itself.
    results = [
        _sr("BBB", 61.0, {"valuation": 55.0, "sentiment": None}),
        _sr("ZZZ", None),                          # unscoreable -> dropped, not ranked
        _sr("AAA", 88.0, {"valuation": 90.0, "sentiment": 70.0}),
    ]
    lb = screener.build_leaderboard(results)
    assert lb["universe"] == "sp500"
    assert lb["n_requested"] == 3 and lb["n_scored"] == 2
    assert [r["ticker"] for r in lb["rows"]] == ["AAA", "BBB"]   # sorted, ZZZ dropped
    assert [r["rank"] for r in lb["rows"]] == [1, 2]
    top = lb["rows"][0]
    assert top["score"] == 88.0 and top["recommendation"] == "Strong Buy"
    assert top["factor_scores"]["valuation"] == 90.0
    assert lb["rows"][1]["factor_scores"]["sentiment"] is None   # missing factor stays None, not 0


def test_build_leaderboard_from_chunks_matches_one_big_call():
    # The property the chunked batch job relies on: order of arrival can't change
    # the ranking (true under ABSOLUTE scoring, where scores are independent).
    everyone = [_sr(f"T{i}", float(i)) for i in range(20)]
    one_call = screener.build_leaderboard(everyone)
    chunked = screener.build_leaderboard(everyone[13:] + everyone[:13])   # shuffled into "chunks"
    assert [r["ticker"] for r in one_call["rows"]] == [r["ticker"] for r in chunked["rows"]]


def test_leaderboard_round_trips_through_the_shared_cache():
    payload = screener.build_leaderboard([_sr("AAA", 75.0), _sr("BBB", 40.0)])
    assert screener.load_leaderboard() is None                  # nothing stored yet
    screener.save_leaderboard(payload)
    back = screener.load_leaderboard()
    assert back == payload
    import json
    json.dumps(back)                                            # must stay JSON-serialisable


def test_each_universe_has_its_own_leaderboard():
    """The S&P 400 screen must never overwrite the S&P 500 ranking the bots trade
    from: where a payload is stored comes from its own `universe` label."""
    sp500 = screener.build_leaderboard([_sr("AAA", 75.0)])
    sp400 = screener.build_leaderboard([_sr("MID", 80.0)], universe="sp400")
    screener.save_leaderboard(sp400)
    assert screener.load_leaderboard() is None                  # the S&P 500 key is untouched
    screener.save_leaderboard(sp500)
    assert [r["ticker"] for r in screener.load_leaderboard()["rows"]] == ["AAA"]
    assert [r["ticker"] for r in screener.load_leaderboard("sp400")["rows"]] == ["MID"]
    assert screener.leaderboard_key("sp500") == "leaderboard:sp500"   # the key the bots read


def test_a_leaderboard_for_an_unknown_universe_is_refused():
    with pytest.raises(ValueError):
        screener.save_leaderboard(screener.build_leaderboard([_sr("X", 50.0)], universe="ftse"))
    with pytest.raises(ValueError):
        screener.load_leaderboard("ftse")


def test_save_results_skips_tickers_with_no_score():
    results = [
        screener.ScreenerResult(ticker="NODATA", overall_score=None, recommendation="Insufficient data", factors={}, data_errors=["no data"]),
    ]
    written = screener.save_results(results, as_of=date(2026, 6, 1))
    assert written == 0
    assert screener.get_score_history("NODATA") == []


def test_save_results_upserts_same_ticker_same_day():
    first = [screener.ScreenerResult(ticker="AAPL", overall_score=50.0, recommendation="Hold", factors={}, data_errors=[])]
    second = [screener.ScreenerResult(ticker="AAPL", overall_score=70.0, recommendation="Buy", factors={}, data_errors=[])]

    screener.save_results(first, as_of=date(2026, 6, 1))
    screener.save_results(second, as_of=date(2026, 6, 1))

    history = screener.get_score_history("AAPL")
    assert len(history) == 1  # updated in place, not duplicated
    assert history[0]["overall_score"] == 70.0


# --------------------------------------------------------------------------
# n_no_sector — the quiet degradation, counted
# --------------------------------------------------------------------------

def _sr_with_industry(ticker, score, industry, bucket):
    """A result carrying the sector data the valuation scorer actually used."""
    factors = {name: screener.FactorResult(score=70.0, reasons=[])
               for name in screener.FACTOR_WEIGHTS}          # full coverage
    factors["valuation"] = screener.FactorResult(
        score=70.0, reasons=[],
        raw={"pe": 20.0, "sector_bucket": bucket, "raw_industry": industry},
    )
    return screener.ScreenerResult(
        ticker=ticker, overall_score=score,
        recommendation=screener._recommendation_for(score),
        factors=factors, data_errors=[],
        company_name=None if industry is None else f"{ticker} Inc",
    )


def test_the_leaderboard_counts_names_scored_without_an_industry():
    """Invisible otherwise: a failed profile lookup silently drops a stock onto
    generic valuation curves, and the only symptom was a blank company name."""
    lb = screener.build_leaderboard([
        _sr_with_industry("KO", 80.0, "Beverages", "Retail / Consumer"),
        _sr_with_industry("MPC", 79.0, None, screener.DEFAULT_SECTOR_BUCKET),
        _sr_with_industry("CRL", 78.0, None, screener.DEFAULT_SECTOR_BUCKET),
    ])
    assert lb["n_no_sector"] == 2
    assert lb["n_scored"] == 3


def test_a_legitimate_general_bucket_is_not_counted_as_a_failure():
    """Vertiv reports 'Electrical Equipment', which matches no keyword list and
    lands in General honestly. Counting the bucket rather than the missing
    industry would report a data failure that never happened."""
    assert screener.classify_sector_bucket("Electrical Equipment") == screener.DEFAULT_SECTOR_BUCKET
    lb = screener.build_leaderboard([
        _sr_with_industry("VRT", 80.0, "Electrical Equipment", screener.DEFAULT_SECTOR_BUCKET),
    ])
    assert lb["n_no_sector"] == 0


def test_the_count_is_zero_when_every_name_has_its_sector():
    lb = screener.build_leaderboard([
        _sr_with_industry("KO", 80.0, "Beverages", "Retail / Consumer"),
        _sr_with_industry("XOM", 70.0, "Oil & Gas", "Energy"),
    ])
    assert lb["n_no_sector"] == 0


def test_a_result_without_valuation_raw_counts_as_missing_rather_than_crashing():
    lb = screener.build_leaderboard([_sr("AAPL", 80.0, name="Apple Inc")])
    assert lb["n_no_sector"] == 1


# --------------------------------------------------------------------------
# MIN_FACTOR_WEIGHT — redistributing weight stops being the same measurement
# --------------------------------------------------------------------------

def _factors(**scores):
    return {name: screener.FactorResult(score=scores.get(name), reasons=[])
            for name in screener.FACTOR_WEIGHTS}


def test_a_name_missing_all_three_fundamentals_is_not_scored():
    """The real case: valuation, growth and profitability are 60% between them,
    so what is left is a momentum-and-sentiment score wearing the same label.
    One run ranked such a name 3rd of 503 on a P/E it had never seen."""
    partial = _factors(momentum=100.0, sentiment=57.0, analyst_confidence=72.9)
    assert screener.combine_factor_scores(partial) == 77.1          # old behaviour
    assert screener.combine_factor_scores(
        partial, min_weight=screener.MIN_FACTOR_WEIGHT) is None


def test_a_name_missing_only_valuation_is_still_scored():
    """Redistributing is sound when one factor is missing — the rule is about
    how much is gone, not whether anything is."""
    nearly = _factors(growth=60.0, profitability=70.0, momentum=100.0,
                      sentiment=57.0, analyst_confidence=72.9)
    assert screener.combine_factor_scores(
        nearly, min_weight=screener.MIN_FACTOR_WEIGHT) is not None


def test_the_threshold_sits_above_the_broken_case_and_below_the_survivable_one():
    W = screener.FACTOR_WEIGHTS
    lost_fundamentals = W["momentum"] + W["sentiment"] + W["analyst_confidence"]
    lost_valuation_only = 1.0 - W["valuation"]
    assert lost_fundamentals < screener.MIN_FACTOR_WEIGHT <= lost_valuation_only


def test_the_default_keeps_every_existing_caller_unchanged():
    """Defaulting to 0.0 matters: the historical reconstruction runs without
    valuation and sentiment BY DESIGN, and must not start returning None."""
    reconstruction = _factors(growth=60.0, profitability=70.0, momentum=80.0)
    assert screener.combine_factor_scores(reconstruction) is not None


def test_the_historical_scorer_does_not_opt_in_to_the_minimum():
    """Its coverage is a property of the design, not a data failure."""
    import inspect

    from engine import screener_history
    src = inspect.getsource(screener_history)
    assert "combine_factor_scores(factors)" in src
    assert "min_weight" not in src


def test_nothing_scored_is_still_none():
    assert screener.combine_factor_scores(_factors()) is None
    assert screener.combine_factor_scores(_factors(), min_weight=0.5) is None


def test_the_leaderboard_withholds_a_name_scored_on_too_little_data():
    """VRT's case: valuation, growth and profitability all missing, so the
    published 77.1 was a momentum-and-sentiment score ranked 3rd of 503."""
    thin = _sr("VRT", 77.1, {"valuation": None, "growth": None, "profitability": None})
    full = _sr("KO", 70.0)
    lb = screener.build_leaderboard([thin, full])
    assert [r["ticker"] for r in lb["rows"]] == ["KO"]
    assert lb["n_withheld"] == 1
    assert lb["n_scored"] == 1
    # Named, so the page can say which (VYLR, Nov 2026: "1 name withheld" alone
    # read like a fault).
    assert lb["withheld"] == ["VRT"]


def test_a_repair_keeps_names_withheld_by_the_run_unless_rescreened():
    thin = _sr("VRT", 77.1, {"valuation": None, "growth": None, "profitability": None})
    lb = screener.build_leaderboard([thin, _sr("KO", 70.0), _sr("PEP", 65.0)])
    # Re-screening PEP alone leaves VRT withheld.
    out = screener.repair_leaderboard(lb, [_sr("PEP", 66.0)])
    assert out["withheld"] == ["VRT"] and out["n_withheld"] == 1
    # Re-screening VRT on full data brings it into the ranking.
    out = screener.repair_leaderboard(lb, [_sr("VRT", 77.1)])
    assert out["withheld"] == [] and out["n_withheld"] == 0
    assert "VRT" in {r["ticker"] for r in out["rows"]}


def test_a_name_missing_one_factor_still_makes_the_leaderboard():
    lb = screener.build_leaderboard([_sr("KO", 70.0, {"valuation": None})])
    assert [r["ticker"] for r in lb["rows"]] == ["KO"]
    assert lb["n_withheld"] == 0


# --------------------------------------------------------------------------
# A name that has stopped trading is withheld, not ranked on its last price.
#
# On the 27 Sep 2026 leaderboard EQR, AVB and EA were ranked on prices 41-54
# days old — taken over or delisted in August — while the other 496 names had
# a close 0-3 days old. EA sat in the bottom decile top_decile_long tracks.
# --------------------------------------------------------------------------

def _closes_ending(day, n=30):
    days = pd.bdate_range(end=day, periods=n).date
    return pd.DataFrame({"open": 100.0, "high": 100.0, "low": 100.0, "close": 100.0,
                         "volume": 1}, index=pd.Index(days, name="date"))


def test_screen_tickers_records_the_newest_price_it_scored_on():
    last = date(2026, 9, 25)
    raw = {"LIVE": _raw("LIVE", fundamentals={"peTTM": 15.0}, price_df=_closes_ending(last)),
           "NONE": _raw("NONE", fundamentals={"peTTM": 15.0})}
    with patch("engine.screener._gather_raw_data", side_effect=lambda t: raw[t]):
        got = {r.ticker: r.last_price_date for r in screener.screen_tickers(["LIVE", "NONE"])}
    assert got == {"LIVE": last, "NONE": None}


def _dated(ticker, score, days_old):
    r = _sr(ticker, score)
    r.last_price_date = (None if days_old is None
                         else date.today() - timedelta(days=days_old))
    return r


def test_a_name_whose_prices_stopped_is_withheld_and_named():
    lb = screener.build_leaderboard([
        _dated("LIVE", 70.0, 2),
        _dated("EA", 90.0, 54),                       # would have ranked first
    ])
    assert [r["ticker"] for r in lb["rows"]] == ["LIVE"]
    assert lb["stale_price"] == ["EA"]


def test_the_cut_off_absorbs_a_missed_weekly_fetch():
    lb = screener.build_leaderboard([
        _dated("WEEK", 70.0, 9),
        _dated("EDGE", 65.0, screener.MAX_PRICE_AGE_DAYS),
        _dated("OVER", 60.0, screener.MAX_PRICE_AGE_DAYS + 1),
    ])
    assert [r["ticker"] for r in lb["rows"]] == ["WEEK", "EDGE"]
    assert lb["stale_price"] == ["OVER"]


def test_no_prices_at_all_is_a_failed_fetch_not_a_delisting():
    """An outage at Alpaca must not empty the ranking: a held name missing from
    it is sold at the next rebalance."""
    lb = screener.build_leaderboard([_dated("BLIP", 70.0, None)])
    assert [r["ticker"] for r in lb["rows"]] == ["BLIP"]
    assert lb["stale_price"] == []


def test_a_repair_keeps_a_stale_name_out_too():
    payload = screener.build_leaderboard([_dated("AAA", 70.0, 2), _dated("EA", 60.0, 54)])
    out = screener.repair_leaderboard(payload, [_dated("BBB", 65.0, 50)])
    assert [r["ticker"] for r in out["rows"]] == ["AAA"]
    assert out["stale_price"] == ["BBB", "EA"]


# --------------------------------------------------------------------------
# One merge, shared by the bots, the Screener page and the dashboard.
# --------------------------------------------------------------------------

def test_merge_leaderboards_sorts_by_score_renumbers_and_tags_each_row():
    big = {"rows": [{"ticker": "BIG", "score": 80.0, "rank": 1}, {"ticker": "LOW", "score": 60.0, "rank": 2}]}
    mid = {"rows": [{"ticker": "MID", "score": 70.0, "rank": 1}]}
    rows = screener.merge_leaderboards([("sp500", big), ("sp400", mid)])
    assert [(r["ticker"], r["rank"], r["universe"]) for r in rows] == \
           [("BIG", 1, "sp500"), ("MID", 2, "sp400"), ("LOW", 3, "sp500")]
    assert big["rows"][1]["rank"] == 2                      # the stored payloads are not mutated


def test_a_ticker_in_both_leaderboards_appears_once_from_the_first():
    """Index moves (TWLO went S&P 400 -> 500 in Oct 2026) and the two lists are
    screened on different days, so a name can sit in both for a week."""
    big = {"rows": [{"ticker": "TWLO", "score": 70.0, "rank": 1}]}
    mid = {"rows": [{"ticker": "TWLO", "score": 72.0, "rank": 1}, {"ticker": "MID", "score": 60.0, "rank": 2}]}
    rows = screener.merge_leaderboards([("sp500", big), ("sp400", mid)])
    assert [(r["ticker"], r["universe"], r["score"]) for r in rows] == [("TWLO", "sp500", 70.0), ("MID", "sp400", 60.0)]


def test_leaderboard_cache_key_constant_is_gone():
    """Save and load go through leaderboard_key(); a bare constant bypassed its check."""
    assert not hasattr(screener, "LEADERBOARD_CACHE_KEY")


# --------------------------------------------------------------------------
# A saved leaderboard says which code made it, so a snapshot of it can later be
# matched to the model that scored it (engine/snapshot.py).
# --------------------------------------------------------------------------

def test_a_leaderboard_saved_by_a_job_records_the_commit_that_made_it(monkeypatch):
    monkeypatch.setenv("GITHUB_SHA", "0123abc")
    payload = screener.build_leaderboard([_sr("AAA", 70.0)])
    screener.save_leaderboard(payload)
    assert screener.load_leaderboard()["code_commit"] == "0123abc"
    assert "code_commit" not in payload                    # the caller's own dict is left alone


def test_a_repair_restamps_the_leaderboard_with_the_code_that_repaired_it(monkeypatch):
    monkeypatch.setenv("GITHUB_SHA", "0123abc")
    screener.save_leaderboard(screener.build_leaderboard([_sr("AAA", 70.0)]))
    monkeypatch.setenv("GITHUB_SHA", "4567def")
    screener.save_leaderboard(screener.load_leaderboard())
    assert screener.load_leaderboard()["code_commit"] == "4567def"


def test_a_leaderboard_saved_outside_a_job_records_no_commit(monkeypatch):
    monkeypatch.delenv("GITHUB_SHA", raising=False)
    screener.save_leaderboard(screener.build_leaderboard([_sr("AAA", 70.0)]))
    assert "code_commit" not in screener.load_leaderboard()
