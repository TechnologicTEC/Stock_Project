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
    ties = [f"{r['by_horizon']['21']['ties']['top_edge']} of {r['by_horizon']['21']['ties']['n_dates']}" if "ties" in r["by_horizon"]["21"] else "not in the report"
            for r in (first, second)]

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


# --- the words ---------------------------------------------------------------------------------------------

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
