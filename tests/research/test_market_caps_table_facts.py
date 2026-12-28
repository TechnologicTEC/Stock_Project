"""
The figures the README, the skill and a report's limit give of the market caps, counted from the table in use (research/workstreams/phase_2/market_caps_table_facts.py; issues
13 and 14 of the review). The counting is tested on a made-up table; the words are held to the committed result.
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from research.lab import feature_tables, ruled_counts
from research.workstreams.phase_2 import market_caps_table_facts as facts

REPO = Path(__file__).resolve().parents[2]


def row(ticker, month, day, close, cap, *, source="cover page", age=10.0, how="the newest count, accepted", why=None, sector="Energy"):
    return {"ticker": ticker, "month": month, "date": day, "close": close, "market_cap": cap, "share_count_source": source, "share_count_age_days": age, "share_count_how": how,
            "no_market_cap_why": why, "sector": sector}


ONE, TWO, LATE = date(2015, 12, 31), date(2016, 1, 29), date(2024, 5, 31)


def made():
    return pd.DataFrame([row("A", "2016-01", ONE, None, None, source=None, age=None, why="no close on the day"), row("A", "2016-02", TWO, 1.0, 5.0, age=120.0),
                         row("B", "2016-02", TWO, 1.0, None, why="a deal", sector="Banks"), row("A", "2024-06", LATE, 1.0, 5.0, source="quarter's average", age=150.0)])


def test_the_table_is_counted_by_reason_by_sector_and_by_source():
    got = facts.of_the_table(made())
    assert (got["member_months"], got["with_a_price"], got["with_a_price_and_no_market_cap"]) == (4, 3, 1)
    assert got["why_none_where_there_is_a_price"] == {"a deal": 1}
    assert got["by_sector_with_a_price"] == {"Banks": {"none": 1, "of": 1}, "Energy": {"none": 0, "of": 2}}
    assert got["counts_in_use_by_source"] == {"cover page": 1, "quarter's average": 1}
    assert got["how_old"]["cover page"] == {"months": 1, "median_days": 120.0, "oldest_days": 120.0, "over_100_days": 1}


def test_what_a_feature_is_handed_leaves_out_the_first_month():
    handed = pd.DataFrame({"date": [TWO, LATE], "key": ["A", "A"]})
    got = facts.of_what_is_handed(made(), handed)
    assert got["after_the_first_month"] == {"member_months": 3, "none": 1} and got["in_the_test_window"] == {"member_months": 2, "none": 1}
    assert got["names"] == 2 and got["names_with_none_in_any_month"] == ["B"]
    assert got["by_sector_after_the_first_month"] == {"Banks": {"none": 1, "of": 1}, "Energy": {"none": 0, "of": 2}}


# --- the words, held to the result ------------------------------------------------------------------------------------

def result():
    if not facts.RESULT.is_file():
        pytest.skip("the table has not been counted yet")
    return json.loads(facts.RESULT.read_text(encoding="utf-8"))["found"]


def words(relative):
    return " ".join((REPO / relative).read_text(encoding="utf-8").split())


def test_the_readme_gives_the_figures_of_the_table_in_use():
    both, readme = result()["both"]["the_table"], words("research/lab/README.md")
    assert "the SEVENTH build" in readme and "SIXTH build" not in readme
    for figure in (both["with_a_price"], both["with_a_price_and_no_market_cap"], *both["why_none_where_there_is_a_price"].values(), *both["counts_in_use_by_source"].values()):
        assert f"{figure:,}" in readme, figure
    for sector, one in both["by_sector_with_a_price"].items():
        assert f"| {sector} | {one['none']:,} | {one['of']:,} | {one['none'] / one['of']:.1%} |" in readme, sector


def test_the_skill_and_the_limit_a_report_prints_say_what_a_value_entry_must_know():
    found, skill, limit = result(), words(".claude/skills/evaluate-factor/SKILL.md"), feature_tables.MARKET_CAP_LIMIT
    for index in ("sp500", "sp400"):
        handed = found[index]["handed"]["after_the_first_month"]
        assert f"{handed['none'] / handed['member_months']:.2%}" in skill
    telecom = found["sp500"]["handed"]["by_sector_after_the_first_month"]["Telecom / Media"]
    assert f"{telecom['none'] / telecom['of']:.1%}" in skill
    for text in (skill, limit):
        assert "200 days" in text and "280 days" in text and "81 member months" in text and "31 Oct 2016" in text and "S-4" in text
        assert "known to be wrong" not in text and all(key in text for key in {row["key"] for row in ruled_counts.read()} | {"CZR", "GRMN", "GME", "RGEN"})
    assert "filed.market_cap_counts(view)" in skill and "4pm New York" in skill
    assert "blank to August 2016" not in limit
