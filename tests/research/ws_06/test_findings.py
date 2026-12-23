"""The findings report (research/findings/ws_06.md) held to the result files. Two ways: it is what the script gives, to the
letter; and its tables are read back here and each cell is held to its result file by a path written in this file, not the
script's. The words between the figures (findings_words.md) hold no figure typed by hand, and the sentences rest on no row
that has no verdict."""
from __future__ import annotations

import json
import re

import pytest
import yaml

from research.workstreams.ws_06 import findings

ENTRIES = ["REV1M", "LOWVOL", "SEASON", "HIGH52", "REVIND", "INDMOM", "GOLDEN", "RSI", "MACD", "BOLL", "LOWIVOL", "STEADY", "RESMOM"]
EVERY = pytest.mark.parametrize("entry", ENTRIES)
RESULTS = findings.ROOT / "research" / "workstreams" / "ws_06" / "results"


def _text() -> str:
    return findings.REPORT.read_text(encoding="utf-8")


def _on_one_line(text: str) -> str:
    return " ".join(text.split())


def _result(entry: str, index: str) -> dict:
    return json.loads((RESULTS / f"WS06-{entry}_{index}.json").read_text(encoding="utf-8"))


def _review(name: str) -> dict:
    """A result file of the red team's review: read, never written."""
    return json.loads((findings.ROOT / "research" / "reviews" / "ws_06" / "results" / f"{name}.json").read_text(encoding="utf-8"))


def _between(start: str, end: str) -> str:
    return _on_one_line(_text().split(start, 1)[1].split(end, 1)[0])


def _cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _rows(text: str) -> dict[str, list[str]]:
    """{the first cell: the others} of every table line of a text."""
    return {cells[0]: cells[1:] for cells in map(_cells, (line for line in text.splitlines() if line.startswith("|")))}


def _part(entry: str) -> str:
    return _text().split(f"\n### WS06-{entry}:", 1)[1].split("\n### ", 1)[0].split("\n## ", 1)[0]


def _yes(value: bool) -> str:
    return "yes" if value else "no"


# --- the report is the script's ----------------------------------------------------------------------------

def test_the_report_is_what_the_script_gives_to_the_letter():
    assert _text() == findings.render()


def test_it_has_section_8s_headings_in_its_order_and_no_other():
    headings = [line for line in _text().splitlines() if re.match(r"#{1,2} ", line)]
    assert headings == ["# WS-06: Price-based signals — Findings", "## Bottom line", "## Hypotheses tested", "## What worked (promote / watchlist)",
                        "## What didn't work (rejected)", "## Data", "## Ideas not tested and why", "## Risks to these conclusions",
                        "## Recommendation for production"]


# --- its tables, read back and held to the result files by this file's own paths -----------------------------

@EVERY
def test_the_table_of_hypotheses_holds_each_reports_own_figures(entry):
    first, second = _result(entry, "sp500"), _result(entry, "sp400")
    judged, one = first["verdict_at_the_registered_tier"], first["by_horizon"]["21"]
    clause = second["the_sp400s_clause"]
    asked = f"; clears both bars at 5%: {_yes(clause['clears_both_at_5_percent'])}" if first["registered"]["tier"] == "B" else ""
    row = _rows(_text().split("## Hypotheses tested", 1)[1].split("## What worked", 1)[0])[f"WS06-{entry}"]

    assert row[1:] == [f"{first['registered']['predicted_sign']:+d}", first["registered"]["tier"], f"{one['ic']['mean']:+.4f}", f"{judged['t']:+.2f}",
                       f"{judged['students_bar']:.2f}", f"{judged['noise_bar']:.2f}", judged["reads"], f"{first['price_only_headline']['mean']:+.4f}",
                       f"{second['by_horizon']['21']['ic']['mean']:+.4f}", f"on the predicted side: {_yes(clause['on_the_predicted_side'])}{asked}",
                       f"{one['incremental']['ic']['mean']:+.4f} ({one['incremental']['ic']['t']:+.2f})", f"{one['sector_neutral']['ic']['mean']:+.4f}"]


@EVERY
def test_the_judged_rows_of_each_entry(entry):
    rows = _rows(_part(entry))
    for place, index in enumerate(("sp500", "sp400")):
        report = _result(entry, index)
        one = report["by_horizon"]["21"]
        assert rows["Headline mean rank IC, 21 trading days"][place] == f"{one['ic']['mean']:+.4f} on {one['ic']['n_dates']} months"
        for label, row in (("Predicted sign in discovery", one["by_split"]["discovery"]), ("Predicted sign in validation", one["by_split"]["validation"]),
                           ("Incremental IC in the predicted direction", one["incremental"]["ic"])):
            assert rows[label][place] == f"{_yes(row['mean'] > 0)} ({row['mean']:+.4f})", (label, index)
        for hold in ("63", "126"):
            apart = report["by_horizon"][hold]["ic"]["non_overlapping"]
            fixed, bars = apart["by_offset"][0], apart["both_bars"]
            clears = abs(fixed["t"]) > bars["students_bar"] and abs(fixed["t"]) > bars["noise_bar"]
            reads = ("clears both, on the predicted side" if fixed["mean"] > 0 else "clears both, on the wrong side") if clears else "does not clear both"
            assert rows[f"{hold} trading days, dates whose holds do not overlap"][place] == (
                f"t {fixed['t']:+.2f} on {fixed['n_dates']} dates; bars {bars['students_bar']:.2f} and {bars['noise_bar']:.2f}: {reads}"), (hold, index)


@EVERY
def test_the_figures_with_no_verdict_of_each_entry(entry):
    rows = _rows(_part(entry))
    for place, index in enumerate(("sp500", "sp400")):
        report = _result(entry, index)
        one = report["by_horizon"]["21"]
        means = lambda *found: " / ".join("-" if block["mean"] is None else f"{block['mean']:+.4f}" for block in found)  # noqa: E731
        held, factors = one["incremental"]["measured_on"], report["factor_exposure"]
        wanted = {
            "Price-only mean rank IC": f"{report['price_only_headline']['mean']:+.4f}",
            "Fifths, lowest to highest, over the index's mean, %": " / ".join(f"{x:+.2f}" for x in one["quintiles"]["excess_by_group"]),
            "Highest fifth less lowest, %": f"{one['quintiles']['top_minus_bottom']:+.2f}",
            "Top fifth over the equal-weighted index / over SPY, %": f"{one['top_quintile']['over_universe']:+.2f} / {one['top_quintile']['over_spy']:+.2f}",
            "Mean IC at 21 / 63 / 126 / 252 trading days": " / ".join(f"{report['ic_decay'][hold]:+.4f}" for hold in ("21", "63", "126", "252")),
            "Top fifth replaced a month": f"{100 * report['turnover']['mean']:.0f}%",
            "Cost drag a year": f"{report['turnover']['cost_drag_pct_a_year']:.2f}% at {report['turnover']['cost_bps_per_side']:.0f} basis points a side",
            "Incremental IC measured on": f"{held['months']} months, {held['name_months']} name-months",
            # the harness names the blocks from an entry's first year with a value: 2016, 2017 or 2019
            "Three-year blocks": " / ".join(f"{years} {block['mean']:+.4f}" for years, block in one["by_three_year_block"].items()),
            "Up markets / down markets": means(one["by_market_direction"]["up"], one["by_market_direction"]["down"]),
            "Sector-neutral / size-neutral": means(one["sector_neutral"]["ic"], one["size_neutral"]["ic"]),
            "Name-months with a value": f"{report['coverage']['all']['pct']:.1f}%",
            "Known factors: alpha a hold, %": f"{factors['alpha']:+.2f} (t {factors['t']['alpha']:+.2f})",
            "Known factors: Mkt-RF / SMB / HML / RMW / CMA / Mom": " / ".join(f"{factors['betas'][name]:+.2f}" for name in
                                                                               ("Mkt-RF", "SMB", "HML", "RMW", "CMA", "Mom")),
        }
        assert {label: rows[label][place] for label in wanted} == wanted, index


@EVERY
def test_the_rules_and_the_coverage_of_each_entry(entry):
    first, second = _result(entry, "sp500"), _result(entry, "sp400")
    one = first["by_horizon"]["21"]
    rules = _rows(_text().split("### Section 6.4's rules", 1)[1].split("\n### ", 1)[0])[f"WS06-{entry}"]
    cover = _rows(_text().split("### Coverage", 1)[1].split("\n### ", 1)[0])[f"WS06-{entry}"]
    # the count that goes with the fifths' own rows; the one beside the turnover also counts names with no return
    ties = [f"{r['by_horizon']['21']['ties']['top_edge']} of {r['by_horizon']['21']['ties']['n_dates']}" for r in (first, second) if "ties" in r["by_horizon"]["21"]]
    counted = [_review(f"tie_to_reports_{index}")["each"][f"WS06-{entry}"]["ties"]["mine"] for index in ("sp500", "sp400")]
    if entry == "REV1M":
        assert ties == [] and [one["top_edge"] for one in counted] == [0, 0]
        ties = ["0 of 99 (the review's count)"] * 2
    if entry == "STEADY":
        assert [one["top_edge"] for one in counted] == [80, 77] and ties == ["74 of 88", "67 of 88"]
        ties = ["80 of 88 by the definition; 74 of 88 as run", "77 of 88 by the definition; 67 of 88 as run"]

    assert rules[0] == "not shown" and rules[5] == f"{first['fdr_input']['p']:.4f}"
    assert rules[1:4] == [_yes(row["mean"] > 0) for row in (one["by_split"]["discovery"], one["by_split"]["validation"], one["incremental"]["ic"])]
    assert rules[4].startswith(f"on the predicted side: {_yes(second['by_horizon']['21']['ic']['mean'] > 0)}")
    assert cover == [str(one["ic"]["n_dates"]), str(101 - one["ic"]["n_dates"]), f"{first['coverage']['all']['pct']:.1f}%", f"{second['coverage']['all']['pct']:.1f}%", *ties]


@EVERY
def test_no_judged_cell_and_no_figure_is_blank(entry):
    """A blank would hide a path that is not there. The one dash is the S&P 500's: the clause is the S&P 400's alone."""
    blank = [(label, cells) for label, cells in _rows(_part(entry)).items() if any(re.search(r"(^|/ )-( /|$)", cell) for cell in cells)]
    assert [label for label, _ in blank] == ["The S&P 400's clause"]


@EVERY
def test_the_harness_own_page_says_the_same(entry):
    page = (RESULTS / f"WS06-{entry}_sp500.md").read_text(encoding="utf-8")
    row = _rows(_text().split("## Hypotheses tested", 1)[1].split("## What worked", 1)[0])[f"WS06-{entry}"]
    headline = next(_cells(line) for line in page.splitlines() if line.startswith("| 21 trading days |"))
    assert (row[3], float(row[4])) == (headline[1], float(headline[2]))
    assert row[7].upper() == "NOT SHOWN" and "NOT SHOWN" in page


def test_every_longer_hold_that_clears_both_bars_is_told_and_no_other():
    """The hand-over of 23 Dec 2026 did not name them. They are the only rows of the 26 reports that clear anything."""
    found = set()
    for entry in ENTRIES:
        for index in ("sp500", "sp400"):
            for hold in ("63", "126"):
                bars = _result(entry, index)["by_horizon"][hold]["ic"]["non_overlapping"]["both_bars"]
                if abs(bars["t"]) > max(bars["students_bar"], bars["noise_bar"]):
                    found.add((f"WS06-{entry}", {"sp500": "S&P 500", "sp400": "S&P 400"}[index], hold, f"{bars['t']:+.2f}"))
    table = _text().split("Longer holds that clear both bars", 1)[1].split("\n### ", 1)[0]
    told = {(row[0], row[1], row[2], row[3]) for row in map(_cells, (line for line in table.splitlines() if line.startswith("| WS06-")))}
    assert told == found and len(found) == 4


# --- what the red team's review asked for (research/reviews/ws_06_review.md) ---------------------------------

def _least_and_most(field: str, tier: str | None = None) -> tuple[tuple[float, str], tuple[float, str]]:
    each = [(one["ws06s_words"][field], name) for name, one in _review("power_check")["each"].items() if tier in (None, one["tier"])]
    assert len(each) == {None: 13, "A": 5, "B": 8}[tier]
    return min(each), max(each)


def test_the_risks_give_the_entries_own_power_and_not_the_estimate_made_before():
    risks = _between("**Low power.**", "**One stretch of time.**")
    for field in ("mean_ic_at_which_t_is_2", "mean_ic_at_which_t_is_its_own_tiers_bar", "true_ic_for_an_80%_chance_at_its_own_tier"):
        (low, least), (high, most) = _least_and_most(field)
        assert f"{low:.3f} ({least}) to {high:.3f} ({most})" in risks, field
    for true_ic in ("0.03", "0.05"):
        for tier in "AB":
            (low, _), (high, _) = _least_and_most(f"chance_at_its_own_tier_if_the_true_ic_is_{true_ic}", tier)
            assert f"{100 * low:.0f}% to {100 * high:.0f}% for the {'five' if tier == 'A' else 'eight'} of tier {tier}" in risks, (true_ic, tier)
    assert "power_check.json" in risks
    assert "as calm as the score" not in _on_one_line(_text())


def test_the_bottom_line_says_that_a_real_signal_would_mostly_read_not_shown():
    bottom = _between("## Bottom line", "## Hypotheses tested")
    (low, _), (high, _) = _least_and_most("chance_at_its_own_tier_if_the_true_ic_is_0.03")
    assert high < 0.5 and f"{100 * low:.0f}% to {100 * high:.0f}% of the time" in bottom
    assert 'a signal of the size the papers find would mostly read "not shown" here' in bottom
    assert "a small effect would not be seen" not in bottom


def test_the_rounding_of_steady_is_a_known_limit_with_its_ceiling():
    limit = _between("**The order of WS06-STEADY partly follows rounding.**", "**Known factors**")
    ones = {index: (_result("STEADY", index), _review(f"steady_ties_{index}"), _review(f"tie_to_reports_{index}")["each"]["WS06-STEADY"]) for index in ("sp500", "sp400")}
    for report, measured, tied in ones.values():
        assert f"{measured['most_the_mean_rank_ic_could_differ']:.3f}" in limit
        assert f"{100 * measured['share_of_name_months_whose_rank_differs']:.0f}%" in limit
        assert f"{tied['turnover_months_apart']} of {tied['turnover_months']['mine']}" in limit
        assert f"{report['by_horizon']['21']['ic']['mean']:+.4f}" in limit
    report, measured, _ = ones["sp500"]
    needs = _review("power_check")["each"]["WS06-STEADY"]["ws06s_words"]["mean_ic_at_which_t_is_its_own_tiers_bar"]
    assert f"{needs:.3f}" in limit and report["by_horizon"]["21"]["ic"]["mean"] + measured["most_the_mean_rank_ic_could_differ"] < needs
    second, theirs, _ = ones["sp400"]
    ic = second["by_horizon"]["21"]["ic"]
    five = max(ic["both_bars"]["students_bar"], ic["both_bars"]["noise_bar"]) * ic["sd"] / ic["n_dates"] ** 0.5
    assert f"{five:.3f}" in limit and ic["mean"] + theirs["most_the_mean_rank_ic_could_differ"] < five


def test_the_rows_of_steady_that_the_ceiling_covers_are_the_ones_named():
    """Every row judged by its sign but one: validation in the S&P 400."""
    outside = []
    for index in ("sp500", "sp400"):
        one, ceiling = _result("STEADY", index)["by_horizon"]["21"], _review(f"steady_ties_{index}")["most_the_mean_rank_ic_could_differ"]
        rows = {"discovery": one["by_split"]["discovery"], "validation": one["by_split"]["validation"], "incremental": one["incremental"]["ic"], "headline": one["ic"]}
        outside += [(index, name) for name, row in rows.items() if abs(row["mean"]) >= ceiling]
    assert outside == [("sp400", "validation")]
    assert "every row judged by its sign is smaller than the ceiling, but validation in the S&P 400" in _on_one_line(_text())


def test_the_alphabet_is_said_of_indmom_alone():
    limits = _between("### Known limits", "### What more data would settle")
    assert "**Equal values are cut by ticker in WS06-INDMOM.**" in limits
    assert "WS06-STEADY gives many names the same one" not in limits


@pytest.mark.parametrize("entry", ["RSI", "MACD", "BOLL"])
def test_no_reason_is_given_where_no_paper_read_tests_the_rule(entry):
    reason = _on_one_line(_part(entry)).split("**Why it may have failed.**", 1)[1].strip()
    assert reason.startswith("No paper read tests this rule") and "Avramov" not in reason and not re.search(r"\d\.\d", reason)


@pytest.mark.parametrize("entry, said", [
    ("HIGH52", ["0.13% a month (t 0.38)", "0.56% a month (t 2.01)", "hold for six months", "not completely after calm months"]),
    ("REVIND", ["1.20% a month (t 5.87)", "0.46% a month (t 3.40)", "0.67% a month (t 4.83)", "news about cash flows is taken out"]),
    ("INDMOM", ["0.68% a month, t 2.86", "the simple average", "financial firms are left out"]),
    ("LOWVOL", ["0.35% a month (t 1.25)", "0.80% (t 3.70)", "size, valuation and profitability"]),
])
def test_the_four_sentences_say_what_their_papers_say(entry, said):
    text = _on_one_line(_part(entry))
    assert [words for words in said if words not in text] == []


@pytest.mark.parametrize("gone", ["most of the effect is in return for the risk taken", "both find reversal inside industries among large, liquid stocks",
                                  "find that it holds with large companies carrying the weight (0.68%", "That fits a signal with little in it"])
def test_the_wider_sentences_are_gone(gone):
    assert gone not in _on_one_line(_text())


def test_the_missing_differences_from_the_papers_are_told():
    risks = _between("**The definitions are not always the papers'.**", "**Members before the dated lists.**")
    for words in ("up to 60 months of returns", "WS06-INDMOM weighs an industry's members equally", "WS06-HIGH52 is held for one month",
                  "**A day passes between the signal and the hold.**", "WS06-REV1M, WS06-REVIND, WS06-RSI, WS06-BOLL and WS06-MACD", "was not measured"):
        assert words in risks, words


def test_seasons_left_out_figures_stand_in_one_line_marked_as_having_no_verdict():
    line = next(line for line in _part("SEASON").splitlines() if line.startswith("**Figures with no verdict"))
    first, second = (_result("SEASON", index)["by_horizon"]["21"] for index in ("sp500", "sp400"))
    for value in (second["ic"]["t"], first["by_split"]["discovery"]["t"], second["by_split"]["discovery"]["t"], first["by_split"]["validation"]["t"],
                  second["by_split"]["validation"]["t"], second["incremental"]["ic"]["t"]):
        assert f"{value:+.2f}" in line
    rows = [abs(row["t"]) for entry in ENTRIES for index in ("sp500", "sp400") for one in [_result(entry, index)["by_horizon"]["21"]]
            for row in (one["ic"], one["by_split"]["discovery"], one["by_split"]["validation"], one["incremental"]["ic"])]
    assert max(rows) == abs(second["incremental"]["ic"]["t"]) and f"the largest in size of {len(rows)}" in line
    assert "Nothing is concluded from them" in line and "revers" not in line.lower()


def test_the_corrections_stand_beside_the_registered_text():
    """Dated comments: what is registered is read as it was, so no entry's words, tier, sign or seed can have moved."""
    text = (findings.ROOT / "research" / "registry" / "ws_06.yaml").read_text(encoding="utf-8")
    for entry in ("REV1M", "LOWVOL", "INDMOM", "MACD", "STEADY"):
        block = text.split(f"  - id: WS06-{entry}\n", 1)[1].split("\n  - id: ", 1)[0]
        assert re.search(r"^    # CORRECTION, 2[34] Dec 2026 \(the review's issue", block, re.MULTILINE), entry
    head = text.split("  # THE OTHER 12 OF THE LIST", 1)[1].split("\n  - id: ", 1)[0]
    assert re.search(r"# CORRECTION, 2[34] Dec 2026 \(the review's issue 8\)", head)


# --- the words ---------------------------------------------------------------------------------------------

def test_a_figure_with_no_verdict_may_stand_only_in_a_line_that_says_so():
    place = "{{unjudged.SEASON.sp400:by_horizon/21/incremental/ic/t|+.2f}}"
    assert findings.fill(place) == f"{_result('SEASON', 'sp400')['by_horizon']['21']['incremental']['ic']['t']:+.2f}"
    assert findings.rests_on_no_verdict(f"These have no verdict: {place}.") == []
    assert findings.rests_on_no_verdict(f"The line before says no verdict.\nThe t is {place}.\nSo does the one after: no verdict.") == ["unjudged.SEASON.sp400:by_horizon/21/incremental/ic/t"]


def test_no_figure_in_the_words_is_typed_by_hand():
    assert findings.typed_by_hand(findings.WORDS.read_text(encoding="utf-8")) == []


@pytest.mark.parametrize("typed", ["a t of 0.98", "99 months", "all 13 entries", "-0.0195", "about 87% of names", "4 of the rows"])
def test_and_a_figure_that_is_typed_is_found(typed):
    assert findings.typed_by_hand(f"Some words with {typed} in them.") != []


def test_no_sentence_rests_on_a_row_with_no_verdict():
    assert findings.rests_on_no_verdict(findings.WORDS.read_text(encoding="utf-8")) == []


@pytest.mark.parametrize("path", ["by_horizon/21/sector_neutral/ic/mean", "price_only_headline/mean", "by_horizon/21/by_market_direction/up/t", "turnover/mean",
                                  "by_horizon/252/ic/mean", "by_horizon/21/incremental/ic/t", "by_horizon/63/ic/non_overlapping/by_offset/1/t"])
def test_and_a_sentence_that_does_is_found(path):
    assert findings.rests_on_no_verdict("The figure is {{REV1M.sp500:" + path + "|+.4f}}.") == [f"REV1M.sp500:{path}"]


def test_a_path_that_is_not_there_is_an_error_and_so_are_words_no_file_holds():
    with pytest.raises(KeyError):
        findings.fill("{{REV1M.sp500:by_horizon/21/ic/no_such_field|.2f}}")
    with pytest.raises(ValueError, match="not in"):
        findings.fill("{{words:notes|a sentence that no note holds}}")


def test_a_paper_is_cited_where_it_is_listed_and_listed_where_it_is_cited():
    text = _text()
    before, listed = text.split("### Papers cited", 1)
    listed, after = listed.split("\n## ", 1)
    names = {re.match(r"(.*?\(\d{4}\))", _cells(line)[0]).group(1) for line in listed.splitlines() if re.match(r"\| [A-Z].*\(\d{4}\)", line)}
    cited = _on_one_line(before + after)
    years = set(re.findall(r"[A-Z][a-z]+ \(\d{4}\)", cited))

    assert len(names) >= 10
    assert [name for name in names if name not in cited] == []
    assert [one for one in years if not any(name.endswith(one) for name in names)] == []


@pytest.mark.parametrize("words", [
    "It is not proof of no effect",
    "It does not test the live golden-cross bot's own rule",
    "In effect that figure is zero",
    "judged on plain returns",
    "today's, applied to the past",
])
def test_what_the_report_must_say(words):
    assert words in _on_one_line(_text())


def test_the_zero_is_told_with_its_own_figure():
    """REVIND in the S&P 400: a "yes" by its sign, on a mean IC that four decimals print as zero."""
    mean = _result("REVIND", "sp400")["the_sp400s_clause"]["mean"]
    assert 0 < mean < 0.0001 and f"{mean:+.5f}" in _part("REVIND")


def test_it_is_written_neutrally():
    text = _on_one_line(_text()).lower()
    assert [word for word in ("the owner", "delta", "approved", "asked for", "his word", "please", "i ", "we ", "our ") if re.search(rf"\b{word.strip()}\b", text)] == []


def test_the_definitions_are_the_registrys():
    entries = yaml.safe_load((findings.ROOT / "research" / "registry" / "ws_06.yaml").read_text(encoding="utf-8"))["questions"]
    assert [entry["id"] for entry in entries] == [f"WS06-{name}" for name in ENTRIES]
    for entry in entries:
        assert _on_one_line(entry["definition"]) in _on_one_line(_part(entry["id"].removeprefix("WS06-")))
