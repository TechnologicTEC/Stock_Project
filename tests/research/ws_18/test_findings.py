"""The findings report (research/findings/ws_18.md) held to the result files. Two ways: it is what the script gives, to the letter; and its tables are read back here and each cell is held to its result
file by a path written in this file, not the script's. The words between the figures (findings_words.md) hold no figure typed by hand, the sentences rest on no row that has no verdict, and what the
hand-over of 29 Dec 2026 lists under "What the findings report owes" is there."""
from __future__ import annotations

import csv
import json
import re

import pytest
import yaml

from research.workstreams.ws_18 import findings

ENTRIES = ["RDM", "OCFP", "ALL"]
EVERY = pytest.mark.parametrize("entry", ENTRIES)
INDEXES = {"sp500": "S&P 500", "sp400": "S&P 400"}
BOTH = pytest.mark.parametrize("index", list(INDEXES))
OWN = "research/workstreams/ws_18/results"
RESULTS = findings.ROOT / OWN
WORDS = findings.ROOT / "research" / "workstreams" / "ws_18" / "findings_words.md"
SIZES = ("0.0", "0.01", "0.02", "0.03", "0.05")
TRUE = SIZES[1:]
ALONE, AT_ONCE = "95%", "all three at once"


def _text() -> str:
    return findings.REPORT.read_text(encoding="utf-8")


def _flat(text: str) -> str:
    return " ".join(text.split())


def _file(name: str, folder: str = OWN) -> dict:
    return json.loads((findings.ROOT / folder / f"{name}.json").read_text(encoding="utf-8"))


def _result(entry: str, index: str) -> dict:
    return _file(f"WS18-{entry}_{index}")


def _review(name: str) -> dict:
    return _file(name, "research/reviews/ws_18/results")


def _registry() -> list[dict]:
    return yaml.safe_load((findings.ROOT / "research" / "registry" / "ws_18.yaml").read_text(encoding="utf-8"))["questions"]


def _cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _rows(text: str) -> dict[str, list[str]]:
    return {cells[0]: cells[1:] for cells in (_cells(line) for line in text.splitlines() if line.startswith("|"))}


def _chapter(heading: str) -> str:
    return _text().split(f"\n## {heading}", 1)[1].split("\n## ", 1)[0]


def _under(heading: str) -> str:
    return _text().split(f"\n### {heading}", 1)[1].split("\n### ", 1)[0].split("\n## ", 1)[0]


def _part(entry: str) -> str:
    return _under(f"WS18-{entry}:")


def _plain(entry: str) -> str:
    return _flat(_part(entry)).split("**In plain words.**", 1)[1].split("**Why it may have failed.**", 1)[0]


def _headed(first: str) -> dict[str, list[str]]:
    return _rows(_text().split(f"| {first} |", 1)[1].split("\n\n", 1)[0])


def _yes(value: bool) -> str:
    return "yes" if value else "no"


def _chance(value: float) -> str:
    return "over 99.9%" if value >= 0.9995 else f"{100 * value:.1f}%"


def _said(entry: str) -> str:
    """The S&P 400's clause as the report must say it, worked out from the row and not from the harness's own yes."""
    ic = _result(entry, "sp400")["by_horizon"]["21"]["ic"]
    out = f"on the predicted side: {_yes(ic['mean'] > 0)}"
    if entry == "ALL":
        clears = abs(ic["t"]) > max(ic["both_bars"]["students_bar"], ic["both_bars"]["noise_bar"])
        out += f"; clears both bars at 5%: {_yes(clears)}"
    return out


# --- the report is the script's ----------------------------------------------------------------------------

def test_the_report_is_what_the_script_gives_to_the_letter():
    assert _text() == findings.render() and len(_text()) > 10_000


def test_it_has_section_8s_headings_in_its_order_and_no_other():
    headings = [line for line in _text().splitlines() if re.match(r"#{1,2} ", line)]
    assert headings == ["# WS-18: The final three — Findings", "## Bottom line", "## Hypotheses tested", "## What worked (promote / watchlist)", "## What didn't work (rejected)", "## Data",
                        "## Ideas not tested and why", "## Risks to these conclusions", "## Recommendation for production"]


# --- its tables, read back and held to the result files by this file's own paths -----------------------------

@EVERY
def test_the_table_of_hypotheses_holds_each_reports_own_figures(entry):
    first, second = _result(entry, "sp500"), _result(entry, "sp400")
    judged, one = first["verdict_at_the_registered_tier"], first["by_horizon"]["21"]
    row = _rows(_chapter("Hypotheses tested"))[f"WS18-{entry}"]
    assert row[1:] == [f"{first['registered']['predicted_sign']:+d}", first["registered"]["tier"], f"{one['ic']['mean']:+.4f}", f"{judged['t']:+.2f}", f"{judged['students_bar']:.2f}",
                       f"{judged['noise_bar']:.2f}", "not shown", f"{first['price_only_headline']['mean']:+.4f}", f"{second['by_horizon']['21']['ic']['mean']:+.4f}", _said(entry),
                       f"{one['incremental']['ic']['mean']:+.4f} ({one['incremental']['ic']['t']:+.2f})", f"{one['sector_neutral']['ic']['mean']:+.4f}"]
    assert judged["reads"] == "not shown" and abs(judged["t"]) < max(judged["students_bar"], judged["noise_bar"])


@EVERY
def test_the_judged_rows_of_each_entry(entry):
    rows = _rows(_part(entry))
    beyond = next(label for label in rows if label.startswith("Incremental IC in the predicted direction"))
    assert "84% of name-dates" in beyond                                       # said beside every incremental row
    assert rows["The S&P 400's clause"][1].startswith(_said(entry))
    first = _result(entry, "sp500")["verdict_at_the_registered_tier"]
    level = "0.5%" if entry == "ALL" else "5%"
    assert rows[f"Verdict at tier {first['tier']}, both bars at {level}"] == [
        f"not shown (t {first['t']:+.2f}; bars {first['students_bar']:.2f} and {first['noise_bar']:.2f})", "none: the clause below"]
    for place, index in enumerate(INDEXES):
        report = _result(entry, index)
        one = report["by_horizon"]["21"]
        assert rows["Headline mean rank IC, 21 trading days"][place] == f"{one['ic']['mean']:+.4f} on {one['ic']['n_dates']} months"
        for label, row in (("Predicted sign in discovery", one["by_split"]["discovery"]), ("Predicted sign in validation", one["by_split"]["validation"]), (beyond, one["incremental"]["ic"])):
            assert rows[label][place] == f"{_yes(row['mean'] > 0)} ({row['mean']:+.4f})", (label, index)
        for hold in ("63", "126"):
            apart = report["by_horizon"][hold]["ic"]["non_overlapping"]
            fixed, bars = apart["by_offset"][0], apart["both_bars"]
            assert abs(fixed["t"]) < max(bars["students_bar"], bars["noise_bar"])
            assert rows[f"{hold} trading days, dates whose holds do not overlap"][place] == (
                f"t {fixed['t']:+.2f} on {fixed['n_dates']} dates; bars {bars['students_bar']:.2f} and {bars['noise_bar']:.2f}: does not clear both"), (hold, index)


@EVERY
def test_the_figures_with_no_verdict_of_each_entry(entry):
    rows = _rows(_part(entry))
    for place, index in enumerate(INDEXES):
        report = _result(entry, index)
        one, factors = report["by_horizon"]["21"], report["factor_exposure"]
        held = one["incremental"]["measured_on"]
        wanted = {
            "Price-only mean rank IC": f"{report['price_only_headline']['mean']:+.4f}",
            "Fifths, lowest to highest, over the index's mean, %": " / ".join(f"{x:+.2f}" for x in one["quintiles"]["excess_by_group"]),
            "Fifths rise in order": _yes(one["quintiles"]["rises_group_by_group"]),
            "Highest fifth less lowest, %": f"{one['quintiles']['top_minus_bottom']:+.2f}",
            "Top fifth over the equal-weighted index / over SPY, %": f"{one['top_quintile']['over_universe']:+.2f} / {one['top_quintile']['over_spy']:+.2f}",
            "Mean IC at 21 / 63 / 126 / 252 trading days": " / ".join(f"{report['ic_decay'][hold]:+.4f}" for hold in ("21", "63", "126", "252")),
            "Top fifth replaced a month": f"{100 * report['turnover']['mean']:.0f}%",
            "Cost drag a year": f"{report['turnover']['cost_drag_pct_a_year']:.2f}% at {report['turnover']['cost_bps_per_side']:.0f} basis points a side",
            "Incremental IC measured on": f"{held['months']} months, {held['name_months']} name-months",
            "Three-year blocks": " / ".join(f"{years} {block['mean']:+.4f}" for years, block in one["by_three_year_block"].items()),
            "Up markets / down markets": " / ".join(f"{one['by_market_direction'][way]['mean']:+.4f}" for way in ("up", "down")),
            "Sector-neutral / size-neutral": " / ".join(f"{one[way]['ic']['mean']:+.4f}" for way in ("sector_neutral", "size_neutral")),
            "Name-months with a value, of all members": f"{report['coverage']['all']['pct']:.1f}%",
            "Known factors: alpha a hold, %": f"{factors['alpha']:+.2f} (t {factors['t']['alpha']:+.2f})",
            "Known factors: Mkt-RF / SMB / HML / RMW / CMA / Mom": " / ".join(f"{factors['betas'][name]:+.2f}" for name in ("Mkt-RF", "SMB", "HML", "RMW", "CMA", "Mom"))}
        assert {label: rows[label][place] for label in wanted} == wanted, index


@EVERY
def test_the_rules_of_each_entry(entry):
    first = _result(entry, "sp500")
    one = first["by_horizon"]["21"]
    assert _rows(_under("Section 6.4's rules"))[f"WS18-{entry}"] == [
        "not shown", *(_yes(row["mean"] > 0) for row in (one["by_split"]["discovery"], one["by_split"]["validation"], one["incremental"]["ic"])), _said(entry), f"{first['fdr_input']['p']:.4f}"]


@EVERY
def test_no_judged_cell_and_no_figure_is_blank(entry):
    """A blank would hide a path that is not there. The one dash is the S&P 500's: the clause is the S&P 400's alone."""
    blank = [label for label, cells in _rows(_part(entry)).items() if any(re.search(r"(^|/ )-( /|$)|None|nan", cell) for cell in cells)]
    assert blank == ["The S&P 400's clause"]


@EVERY
def test_the_harness_own_page_and_the_registry_say_the_same(entry):
    page = (RESULTS / f"WS18-{entry}_sp500.md").read_text(encoding="utf-8")
    row = _rows(_chapter("Hypotheses tested"))[f"WS18-{entry}"]
    headline = next(_cells(line) for line in page.splitlines() if line.startswith("| 21 trading days |"))
    assert (row[3], float(row[4])) == (headline[1], float(headline[2])) and "NOT SHOWN" in page
    recorded = next(one["result"] for one in _registry() if one["id"] == f"WS18-{entry}")
    assert recorded.startswith(f"not shown (t {float(row[4]):.2f})") and recorded.split("the S&P 400, ", 1)[1].replace(", clears", "; clears") == _said(entry)


def test_the_definitions_are_the_registrys():
    assert [one["id"] for one in _registry()] == [f"WS18-{name}" for name in ENTRIES]
    for one in _registry():
        assert _flat(one["definition"]) in _flat(_part(one["id"].removeprefix("WS18-")))


# --- what size the months could and could not have seen --------------------------------------------------------

def _two(one: dict, true_ic: str) -> str:
    return " / ".join(_chance(one[way][true_ic]) for way in ("by_formula", "by_recorded_months"))


@EVERY
def test_the_power_of_each_entry_is_the_result_files_and_its_bar_the_reports(entry):
    one = _file("power")["each"][f"WS18-{entry}"]
    big, row = one["sp500"], _headed("Entry | Tier | Spread of its months")[f"WS18-{entry}"]
    assert row == [one["tier"], f"{big['sd']:.3f}", str(big["months"]), f"{big['bar']:.2f}", *(_two(big, x) for x in TRUE), f"{big['mean_ic_at_which_t_is_the_bar']:.3f}",
                   f"{big['true_ic_for_a_chance_of']['80%']:.3f}"]
    judged, ic = _result(entry, "sp500")["verdict_at_the_registered_tier"], _result(entry, "sp500")["by_horizon"]["21"]["ic"]
    assert big["bar"] == max(judged["students_bar"], judged["noise_bar"]) and big["months"] == ic["n_dates"] and big["sd"] == pytest.approx(ic["sd"], abs=1e-12)
    assert ", ".join(f"{_chance(big['by_formula'][x])} at {x}" for x in TRUE) in _flat(_part(entry))


def test_the_clauses_power_is_told_for_the_combination():
    one = _file("power")["each"]["WS18-ALL"]["sp400_at_5_percent"]
    assert _headed("Entry, tier B | The higher of its bars at 5%")["WS18-ALL"] == [f"{one['bar']:.2f}", *(_two(one, x) for x in TRUE)]


def _with(test, true_ic: str) -> int:
    each = _file("power")["each"]
    return sum(test([each[f"WS18-{name}"]["sp500"][way][true_ic] for way in ("by_formula", "by_recorded_months")]) for name in ENTRIES)


def test_what_would_have_been_seen_and_what_missed_is_said_by_both_ways():
    part = _flat(_under("What each test could see"))
    assert [_with(lambda two: min(two) >= 0.95, x) for x in TRUE] == [0, 0, 0, 0]
    assert [_with(lambda two: max(two) < 0.5, x) for x in TRUE] == [3, 3, 3, 1]
    assert "0 of the 3 would almost surely have been seen, even with a true rank IC of 0.05" in part
    assert "With a true rank IC of 0.01, 0.02 or 0.03 that is so of all 3" in part and "With a true rank IC of 0.05 it is so of WS18-ALL" in part
    assert "after the six runs" in part and "before any of the chances was looked at" in part


@EVERY
@BOTH
def test_the_intervals_of_each_entry(entry, index):
    one = _file("left_possible")["each"][f"WS18-{entry}"][index]
    span = lambda two: f"{two[0]:+.4f} to {two[1]:+.4f}"  # noqa: E731
    mean = _result(entry, index)["by_horizon"]["21"]["ic"]["mean"]
    three = {level: [one[level][way] for way in ("by_students_t", "by_the_noise_bars_width", "by_blocks")] for level in (ALONE, AT_ONCE)}

    def left(level: str, size: str) -> str:
        held = [low <= float(size) <= high for low, high in three[level]]
        return "inside" if all(held) else "at the edge" if any(held) else "outside"

    widest = {level: (min(low for low, _ in three[level]), max(high for _, high in three[level])) for level in three}
    assert _headed(f"Each entry by itself, {INDEXES[index]}")[f"WS18-{entry}"] == [f"{mean:+.4f}", *(span(two) for two in three[ALONE]), *(left(ALONE, size) for size in SIZES)]
    assert _headed(f"All three read at once, {INDEXES[index]}")[f"WS18-{entry}"] == [span(widest[AT_ONCE]), *(left(AT_ONCE, size) for size in SIZES)]
    said = _flat(_part(entry)).split("**What this result leaves possible.**", 1)[1].split("|", 1)[0]
    assert span(widest[ALONE]) in said and span(widest[AT_ONCE]) in said


def test_the_part_on_what_is_left_possible_says_what_it_is_and_what_it_is_not():
    part = _flat(_under("What each result leaves possible"))
    for words in ("no new test", "changes no verdict", "Each entry by itself at 95% is the main reading", "It says nothing of other years"):
        assert words in part, words
    each = _file("left_possible")["each"]
    for index in INDEXES:
        for size in ("0.01", "0.02", "0.03"):
            assert all(each[f"WS18-{name}"][index]["word"][level][size] == "inside" for name in ENTRIES for level in (ALONE, AT_ONCE))
    assert "A true rank IC of 0.01, 0.02 or 0.03 is inside for all 3, in both indexes" in part
    assert [each[f"WS18-{name}"]["sp500"]["word"][ALONE]["0.0"] for name in ENTRIES] == ["at the edge", "inside", "inside"]
    assert "Zero is at the edge for WS18-RDM in the S&P 500" in part
    both = each["WS18-RDM"]["sp500"][AT_ONCE]                                                    # what speaks for the entry is told as well
    assert both["by_students_t"][0] < 0 and both["by_the_noise_bars_width"][0] < 0 < both["by_blocks"][0]
    assert "With all three read at once it is still at the edge, outside by blocks alone" in part
    assert "As large as in the source it would be 0.025." in part


@pytest.mark.parametrize("too_much", ["The bars were set before any run", "could see only a large effect", "leans on the site's", "every one for want of a price file"])
def test_what_the_first_draft_said_beyond_its_evidence_is_gone(too_much):
    """The noise bar is made in the run; an effect of 0.05 is not the only one that can be seen; a likeness of ranks is not a dependence; no S&P 400 name was refused."""
    assert too_much not in _flat(_text())


def test_a_count_of_the_whole_table_is_said_to_be_one():
    limits = _flat(_under("Known limits"))
    assert "Over the whole table, both indexes and all its years, a count filed on the as-of day is used even after the close (1,210 months)" in limits


# --- the summary -----------------------------------------------------------------------------------------------

def test_the_bottom_line_says_what_was_tested_that_none_is_shown_and_what_that_means_and_does_not():
    bottom = _flat(_chapter("Bottom line"))
    opening = bottom.split("- **", 1)[0]
    for words in ("research spending", "operating cash flow", "the average of the two", "None of the 3 is shown", "none is put forward for promotion"):
        assert words in opening, words
    assert "**What that means.**" in bottom and "**What it does not mean.**" in bottom
    chances = [one["sp500"]["by_formula"] for one in _file("power")["each"].values()]
    assert f"With a true rank IC of 0.03 an entry clears its bars {_chance(min(one['0.03'] for one in chances))} to {_chance(max(one['0.03'] for one in chances))} of the time" in bottom
    assert "WS18-RDM" in bottom and "passed Student's bar and not the noise bar" in bottom


def test_no_effect_is_never_said():
    assert re.findall(r"\bno (true |real )?effects?\b|\bdoes not work\b|\bdo not work\b|\bworthless\b|\bdisproved?\b|\bruled out\b|\brules? out\b", _flat(_text()), re.IGNORECASE) == []


NEARLY = (r"\b(near(ly)?[ -](shown|significant|miss|clears?)|almost (shown|significant|clears?|cleared)|close to (the|its) bars?|just (under|below|short|misse[sd])|narrowly|borderline|promising result|"
          r"the best of|strongest|encouraging|hints?|suggests? that)\b")


def test_nothing_is_called_nearly_shown():
    assert re.findall(NEARLY, _flat(_text()), re.IGNORECASE) == []


# --- WS18-RDM ------------------------------------------------------------------------------------------------------

def test_rdm_is_told_plainly():
    told, first, second = _plain("RDM"), _result("RDM", "sp500"), _result("RDM", "sp400")
    judged, ic = first["verdict_at_the_registered_tier"], second["by_horizon"]["21"]["ic"]
    assert judged["students_bar"] < judged["t"] < judged["noise_bar"] and ic["mean"] > 0
    assert "WS18-RDM is not shown." in told and "It passed Student's bar and not the noise bar in the S&P 500" in told
    for value in (f"{first['by_horizon']['21']['ic']['mean']:+.4f}", f"{judged['t']:+.2f}", f"{judged['students_bar']:.2f}", f"{judged['noise_bar']:.2f}", f"{ic['mean']:+.4f}"):
        assert value in told, value
    beyond = first["by_horizon"]["21"]["ic"]["both_bars"]["share_of_noise_beyond_the_t"]
    assert f"{100 * beyond:.1f}%" in told and "either side" in told


def test_rdm_is_treated_as_the_design_said_before_any_run():
    told = _plain("RDM")
    design = _flat((findings.ROOT / "research/workstreams/ws_18/design.md").read_text(encoding="utf-8"))
    for words in ('is treated in every way as any other "not shown"', "no second look, no other window, no other universe, no sector version", "what luck gives about one time in twenty",
                  "The months cannot tell the two apart."):
        assert words in told and words in design, words
    assert "Section 7" in told and "written before any run" in told


def test_where_rdms_values_lie_is_counted():
    told, shares = _plain("RDM"), []
    for index in INDEXES:
        covered = _result("RDM", index)["coverage"]
        inside = sum(covered["by_sector"][name]["with_a_value"] for name in ("Technology / Software", "Biotech / Pharma", "Healthcare Services", "Industrials / Materials"))
        shares.append(f"{100 * inside / covered['all']['with_a_value']:.1f}%")
        assert f"{covered['all']['pct']:.1f}%" in told
    bullet = told.split("**It speaks only for companies that file research spending**", 1)[1]
    assert f"nothing is said of the rest. The lab's sectors for technology, health care and industry hold {shares[0]} of its values in the S&P 500 and {shares[1]} in the S&P 400." in bullet


# --- the red team's nine issues, each settled by ruling F22 (research/reviews/ws_18_review.md; this workstream's log, 30 Dec 2026) ---------

def test_issue_1_the_size_of_rdms_sp400_figure_is_not_told_as_a_reason():
    mean = f"{_result('RDM', 'sp400')['by_horizon']['21']['ic']['mean']:+.4f}"
    assert f"In the S&P 400 its headline is on the predicted side ({mean}), which is all its clause asks." in _flat(_chapter("Bottom line"))
    assert f"**In the S&P 400 its headline is on the predicted side**: {mean}. That is all its clause asks, and the size of that figure has no verdict." in _plain("RDM")
    assert "near zero" not in _flat(_text())


def test_issue_1_rdms_sector_neutral_row_has_no_table_and_no_paragraph_of_its_own():
    """Its mean stands in the two tables where every entry has one. Its t stands nowhere."""
    assert "Its sector-neutral row" not in _text() and "sector-neutral, 21 trading days" not in _text() and "sector-neutral" not in findings.TABLES
    for entry in ENTRIES:
        assert "Sector-neutral / size-neutral" in _rows(_part(entry))
    for index in INDEXES:
        assert f"{_result('RDM', index)['by_horizon']['21']['sector_neutral']['ic']['t']:+.2f} |" not in _part("RDM")


def test_issue_2_what_the_sp400_asks_is_told_by_tier():
    tiers = [one["tier"] for one in _registry()]
    asked = [_result(entry, "sp400")["the_sp400s_clause"] for entry in ENTRIES]
    assert all(one["on_the_predicted_side"] for one in asked) and [one.get("clears_both_at_5_percent") for one in asked] == [None, None, False] and tiers == ["A", "A", "B"]
    assert ("WS18-RDM has all three signs as predicted in the S&P 500. In the S&P 400 the headline of each of the 3 entries is on the predicted side, which is all Section 6.4 asks there of the 2 entries "
            "of tier A. Of WS18-ALL, tier B, it also asks for both bars at 5%, which it does not clear.") in _flat(_under("Section 6.4's rules"))


def test_issue_3_whose_test_plan_said_not_shown_was_likely():
    said = {one["id"]: '"Not shown" is the likeliest result' in _flat(one["test_plan"]) for one in _registry()}
    assert said == {"WS18-RDM": True, "WS18-OCFP": True, "WS18-ALL": False}
    design = _flat((findings.ROOT / "research/workstreams/ws_18/design.md").read_text(encoding="utf-8")).split("## 6. ", 1)[1].split("## 7. ", 1)[0]
    assert "At 0.015 it clears Tier B's bars 1% to 3.5% of the time" in design
    assert ('would mostly read "not shown", as the test plans of WS18-RDM and WS18-OCFP said before any run. Of WS18-ALL the design said, in its Section 6, that at 0.015 it clears its bars 1% to 3.5% '
            "of the time.") in _flat(_under("What each test could see"))


def test_issue_4_that_the_values_were_made_once_before_registration_is_said():
    assert ("The values of the two had been made once before registration, with no return read, to measure how alike they are to rows already seen and whether they give enough values (rulings F6, F10 and "
            "F17).") in _flat(_chapter("Hypotheses tested"))


def test_issue_5_the_two_signals_chances_and_the_combinations_are_told_apart():
    each = {name: _chance(one["sp500"]["by_formula"]["0.01"]) for name, one in _file("power")["each"].items()}
    assert (f"With a true rank IC of 0.01, the size expected for each of the two signals, they clear their bars {each['WS18-RDM']} and {each['WS18-OCFP']} of the time, and the combination "
            f"{each['WS18-ALL']}. With a true rank IC of 0.03") in _flat(_chapter("Bottom line"))


def test_issue_6_the_two_shares_of_the_noise_are_each_said_to_be_of_what():
    first = _result("RDM", "sp500")
    bars, step = first["by_horizon"]["21"]["ic"]["both_bars"], first["fdr_input"]
    assert (f"Of the {bars['noise_features_with_a_t']:,}, {100 * bars['share_of_noise_beyond_the_t']:.1f}% have a t as large as this entry's, on either side ({100 * step['p']:.1f}% of all "
            f"{step['noise_features_with_a_t']:,} that the run made, which is the last column of the rules table).") in _plain("RDM")
    assert step["p"] == step["share_of_noise_at_or_beyond_the_t"]


def test_issue_7_the_combinations_values_are_in_the_second_known_limit():
    changed = [_review(f"own_values_{index}")["each"]["WS18-ALL"]["values_the_other_reading_of_one_day_two_rows_would_change"] for index in INDEXES]
    assert f"and none of WS18-RDM. Through the ranks it would change {changed[0]:,} values of WS18-ALL in the S&P 500 and {changed[1]:,} in the S&P 400." in _flat(_under("Known limits"))


def _paper() -> dict[tuple[str, str], str]:
    """The two rows of Hou, Xue and Zhang's Table 3 as read at the authors' own site (this workstream's log, 30 Dec 2026)."""
    with open(findings.ROOT / "research/workstreams/ws_18/paper_rows.csv", encoding="utf-8", newline="") as handle:
        return {(one["row"], one["column"]): f"{one['figure']} (t {one['t']})" for one in csv.DictReader(handle)}


def test_issue_8_the_reason_gives_what_was_left_out_on_both_sides():
    row = _paper()
    assert (f"The same row has more on both sides: {row['Rdm', 'NYSE-EW']} with every company counted equally, and in the first paper's years a size-weighted slope of {row['Rdm', 'FM-WLS-SS']}. The "
            "list's own evidence for both signals is an equal-weighted sort.") in _flat(_part("RDM")).split("**Why it may have failed.**", 1)[1]


def test_issue_9_the_report_says_a_red_team_has_read_it_and_where_what_it_found_is_settled():
    part = _flat(_chapter("Risks to these conclusions"))
    assert "A red team has read this report: `research/reviews/ws_18_review.md`. What it found is settled where the workstream's log says." in part
    assert "No red team" not in part


def test_the_share_of_rdms_values_from_each_tag():
    rows = _rows(_under("Which tag the research spending came from"))
    held = [_file(f"values_only_{index}")["research_spending_by_tag_pct"] for index in INDEXES]
    assert set(held[0]) == set(held[1]) and len(held[0]) == 2
    for tag in held[0]:
        assert rows[tag] == [f"{one[tag]:.1f}%" for one in held]


# --- WS18-OCFP and WS18-ALL -------------------------------------------------------------------------------------------

def test_ocfp_is_told_plainly():
    told, first, second = _plain("OCFP"), _result("OCFP", "sp500"), _result("OCFP", "sp400")
    assert "WS18-OCFP is not shown." in told
    for value in (f"{first['by_horizon']['21']['ic']['mean']:+.4f}", f"{first['verdict_at_the_registered_tier']['t']:+.2f}", f"{second['by_horizon']['21']['ic']['mean']:+.4f}"):
        assert value in told, value
    assert "a fuller price ratio did not do visibly better than the site's own three. It does not say that the site's factor fails." in told
    for index in INDEXES:
        assert _result("OCFP", index)["by_horizon"]["21"]["by_split"]["discovery"]["mean"] < 0 and _result("OCFP", index)["by_horizon"]["21"]["incremental"]["ic"]["mean"] < 0
    assert "discovery and the incremental row are not on the predicted side, in both indexes" in told


def test_the_combination_is_said_to_be_one_entry_for_most_names():
    part = _flat(_part("ALL"))
    rows = _rows(_part("ALL").split("| Index | Name-months with a value |", 1)[1])
    for index, words in INDEXES.items():
        spend, cash, every = (_file(f"features_match_{index}")["each"][f"WS18-{name}"]["with_a_value_in_both"] for name in ENTRIES)
        both = spend + cash - every
        assert rows[words] == [f"{every:,}", f"{both:,} ({100 * both / every:.1f}%)", f"{every - cash:,} ({100 * (every - cash) / every:.1f}%)", f"{every - spend:,} ({100 * (every - spend) / every:.1f}%)"]
        assert both < every / 2 and _result("ALL", index)["coverage"]["all"]["with_a_value"] == every
        assert _file(f"enough_values_{index}")["entries"]["WS18-ALL"]["months_with_20_names"] == 100
    assert "For most names it is one entry and not the average of two" in part and "over-represented in its top and bottom fifths" in part and "It was not counted" in part


# --- figures that stand in a sentence or a small table, held a second way -----------------------------------------------

def test_the_signs_in_rdms_words_are_its_reports():
    told, first, second = _plain("RDM"), *(_result("RDM", index)["by_horizon"]["21"] for index in INDEXES)
    split = first["by_split"]
    assert (f"discovery {split['discovery']['mean']:+.4f}, validation {split['validation']['mean']:+.4f}, incremental {first['incremental']['ic']['mean']:+.4f}. In the S&P 400 the incremental row is not "
            f"on the predicted side ({second['incremental']['ic']['mean']:+.4f})") in told


def test_the_bottom_lines_words_on_rdm_are_its_reports():
    judged = _result("RDM", "sp500")["verdict_at_the_registered_tier"]
    assert f"(t {judged['t']:+.2f}, bars {judged['students_bar']:.2f} and {judged['noise_bar']:.2f}), and an entry must clear both. In the S&P 400" in _flat(_chapter("Bottom line"))


def test_who_rdm_speaks_for_and_ocfps_bars_and_the_combinations_clause():
    pct = [_result("RDM", index)["coverage"]["all"]["pct"] for index in INDEXES]
    assert f"{pct[0]:.1f}% of the S&P 500's member months and {pct[1]:.1f}% of the S&P 400's" in _plain("RDM")
    judged, bars = _result("OCFP", "sp500")["verdict_at_the_registered_tier"], _result("ALL", "sp400")["by_horizon"]["21"]["ic"]["both_bars"]
    assert f"against bars of {judged['students_bar']:.2f} and {judged['noise_bar']:.2f}" in _plain("OCFP")
    assert _rows(_part("ALL"))["The S&P 400's clause"][1].endswith(f"(t {bars['t']:+.2f}; bars {bars['students_bar']:.2f} and {bars['noise_bar']:.2f})")


def test_the_sizes_expected_are_the_registrys():
    size = {one["id"]: one["rough_size"] for one in _registry()}
    assert size["WS18-RDM"] == size["WS18-OCFP"]
    assert f"were {size['WS18-RDM']} for WS18-RDM and WS18-OCFP and {size['WS18-ALL']} for WS18-ALL" in _flat(_under("What each test could see"))


@pytest.mark.parametrize("words, source", [
    ("1.6% and 2.5% of the figures put together from pieces", "workstreams/ws_18/design.md"), ("3.6% and 4.3% of the figures put together", "workstreams/ws_18/design.md"),
    ("at most 0.16% of member months in any item", "reports/02b-filed-figures.md"), ("0.1% of member months or less for every item", "reports/02b-filed-figures.md"),
    ("(3 Aug 2020, about 3.8%)", "reports/02d-returns.md"), ("38,839 months", "reports/02c-market-caps.md")])
def test_the_sizes_of_the_labs_limits_are_their_reports(words, source):
    assert words in _flat(_under("Known limits")) and words in _flat((findings.ROOT / "research" / source).read_text(encoding="utf-8"))


def test_the_combinations_words_have_its_reports_bars():
    judged, mean = _result("ALL", "sp500")["verdict_at_the_registered_tier"], _result("ALL", "sp500")["by_horizon"]["21"]["ic"]["mean"]
    assert f"mean rank IC is {mean:+.4f} and its t {judged['t']:+.2f}, against tier B's bars of {judged['students_bar']:.2f} and {judged['noise_bar']:.2f}" in _plain("ALL")


def test_which_sectors_file_research_spending():
    rows = _rows(_under("Which sectors file research spending"))
    both = [_result("RDM", index)["coverage"]["by_sector"] for index in INDEXES]
    assert set(rows) - {"The lab's sector", "---"} == set(both[0]) == set(both[1])
    for sector in both[0]:
        assert rows[sector] == [f"{100 * one[sector]['with_a_value'] / one[sector]['names']:.1f}%" for one in both]


@pytest.mark.parametrize("entry, row, columns", [("RDM", "Rdm, research spending to market", (0, 1, 3)), ("OCFP", "Ocp, operating cash flow to price", (0, 1, 3))])
def test_the_papers_figures_are_the_designs_own_table(entry, row, columns):
    design = (findings.ROOT / "research/workstreams/ws_18/design.md").read_text(encoding="utf-8")
    cells = next(_cells(line)[1:] for line in design.splitlines() if line.startswith(f"| {row} |"))
    reason = _flat(_part(entry)).split("**Why it may have failed.**", 1)[1].split("The same row has more on both sides", 1)[0]
    assert sorted(re.findall(r"\d\.\d\d \(t \d\.\d\d\)", reason)) == sorted(cells[column].strip("*") for column in columns)


def test_the_headings_of_the_size_tables_are_the_sizes_in_order():
    heads = [_cells(line) for line in _text().splitlines() if line.startswith("|") and "True IC 0.01" in line]
    assert len(heads) == 6
    for cells in heads:
        sizes = [cell for cell in cells if re.fullmatch(r"True IC [\d.]+", cell)]
        assert sizes in (["True IC 0.01", "True IC 0.02", "True IC 0.03", "True IC 0.05"], ["True IC 0", "True IC 0.01", "True IC 0.02", "True IC 0.03", "True IC 0.05"])


def test_the_other_figures_of_the_risks():
    part, held = _flat(_chapter("Risks to these conclusions")), [_file(f"values_only_{index}") for index in INDEXES]
    chances = [one["sp500"]["by_formula"]["0.03"] for one in _file("power")["each"].values()]
    assert f"With a true rank IC of 0.03 an entry clears its bars {_chance(min(chances))} to {_chance(max(chances))} of the time" in part
    alike = [one["alike_among_themselves"]["WS18-RDM"]["WS18-OCFP"] for one in held]
    assert f"They rank the S&P 500's stocks {alike[0]:+.2f} alike and the S&P 400's {alike[1]:+.2f}" in part
    names = [one["coverage"]["WS18-RDM"]["names_in_the_middle_month"] for one in held]
    assert f"ranks {names[0]} names in the S&P 500's middle month and {names[1]} in the S&P 400's" in part
    same = [_review(f"compare_values_{index}")["each"]["WS18-ALL"] for index in INDEXES]
    assert all(one["with_a_value_in_both"] == one["the_same_to_the_last_digit"] for one in same)
    assert f"{same[0]['with_a_value_in_both']:,} of WS18-ALL's in the S&P 500 and {same[1]['with_a_value_in_both']:,} in the S&P 400" in part


# --- what the closing report still has to do ---------------------------------------------------------------------------

def test_what_waits_for_the_closing_report_is_listed_and_neither_step_is_applied():
    part = _flat(_under("What waits for the closing report"))
    log = _flat((findings.ROOT / "research/LOG.md").read_text(encoding="utf-8"))
    for words in ("over 65 tests", "ruling L5", "Neither is applied here", "false-discovery step"):
        assert words in part, words
    assert "It is applied once, in the closing report" in part and "It is applied once, in the closing report" in log
    assert "those of WS-18 were not" in part                                                       # when the rule was written, said beside it as the rule asks
    rest = _flat(_text()).replace(part, "")
    assert not re.search(r"(meets|passes|fails|satisfies) (ruling L5|the watchlist)|(is|goes) on the watchlist|would (go|be) on the watchlist|(survives|passes|fails) the false-discovery", rest + part)


# --- the data, and what is owed there ------------------------------------------------------------------------------------

@EVERY
@BOTH
def test_the_coverage_by_year(entry, index):
    held = _file(f"values_only_{index}")["coverage"][f"WS18-{entry}"]
    assert _headed(f"{INDEXES[index]}, % of all member months")[f"WS18-{entry}"] == [f"{held['by_year'][str(year)]:.1f}" for year in range(2016, 2025)] + [f"{held['of_all_members']:.1f}"]
    assert f"{_result(entry, index)['coverage']['all']['pct']:.1f}" == f"{held['of_all_members']:.1f}"


def test_the_reviews_five_known_limits_are_there_with_their_sizes():
    part = _flat(_under("Known limits")).split("**Five from the review before the runs", 1)[1].split("**The lab's own", 1)[0]
    older = {(entry, index): _review(f"first_tag_older_{index}")["each"][f"WS18-{entry}"] for entry in ("RDM", "OCFP") for index in INDEXES}
    for one in older.values():
        assert f"{one['values_on_a_figure_older_than_the_second_tags']} of {one['of_values']:,}" in part
    two_ways = [_review(f"own_values_{index}")["each"]["WS18-OCFP"]["values_the_other_reading_of_one_day_two_rows_would_change"] for index in INDEXES]
    assert f"{two_ways[0]} values of WS18-OCFP in the S&P 500 and {two_ways[1]} in the S&P 400" in part
    days = [_review(f"days_{index}") for index in INDEXES]
    late = sum(one["figures"] - one["by_what_is_said"]["on the filing day"] for one in days)
    assert late == 10 and f"{late} of {sum(one['figures'] for one in days):,} figures" in part and "111 days" in part and "Late, never early" in part
    for words in ("as first filed", "filed on the scoring day"):
        assert words in part, words
    assert re.findall(r" (\d)\. \*\*", part) == ["1", "2", "3", "4", "5"]


@pytest.mark.parametrize("words", ["today's, applied to the past", "skip the fourth quarter", "January 2016", "no second version", "at another scale", "Occidental", "no price file", "more than 200 days",
                                   "just bought", "as they stood on the day of download", "used even after the close", "before January 2021"])
def test_the_labs_own_limits_that_touch_these_entries_are_named(words):
    assert words in _flat(_under("Known limits")).split("**The lab's own", 1)[1], words


def test_the_valuation_factors_rows_are_given_from_both_records_by_name():
    part = _under("The site's valuation factor: which record")
    rows = _rows(part)
    old = _file("factor_tables", "research/workstreams/ws-00/results")
    new = _file("returns_baseline_compare", "research/workstreams/phase_2/results")["rule_2"]["tables"]
    first = [old[index]["M_21d"]["baseline_total"]["valuation"]["raw"] for index in INDEXES]
    assert next(cells for name, cells in rows.items() if "Report 00" in name) == [f"{one['mean']:+.4f} (t {one['t_stat']:+.2f})" for one in first]
    for place, name in enumerate(("without the ruled returns", "with the ruled returns")):
        held = [new[f"{index} with_the_returns_too"]["figures"]["valuation"] for index in INDEXES]
        assert next(cells for label, cells in rows.items() if "baseline of 28 Dec 2026" in label and name in label) == [f"{one['mean_ic'][place]:+.4f} (t {one['t'][place]:+.2f})" for one in held]
    assert [f"{one['mean']:+.4f} ({one['t_stat']:.2f})" for one in first] == ["+0.0218 (1.17)", "+0.0249 (1.48)"]
    said = _flat(part)
    assert "no verdict" in said and "not evidence for or against" in said and "The registry's entries quote report 00's" in said
    elsewhere = _text().replace(part, "")
    assert "+0.0218" not in elsewhere and "+0.0249" not in elsewhere                             # nowhere with one record alone


def test_the_tables_the_runs_read_are_said_to_be_the_ones_put_right():
    part = _flat(_under("Sources and history"))
    assert "28 Dec 2026" in part and "after the returns and the market caps were put right" in part


# --- what was not tested, and what comes of it ------------------------------------------------------------------------------

def test_nsi_is_under_the_ideas_not_tested_with_why():
    part = _flat(_chapter("Ideas not tested and why"))
    sixty = _file("count_averages_sixty")
    assert "WS18-NSI" in part and "never registered" in part and "F15" in part and "F19" in part and "before any return" in part
    assert "FFIN" in part and "four of the S&P 500's ten largest falls" in part
    text = json.dumps(sixty)
    assert "FFIN" in text and "48" in part and "35" in part                                      # what each version kept of the fifty-five right
    assert "None was added, swapped or varied" in part


def test_the_search_closes_and_nothing_new_is_put_forward():
    text = _flat(_text())
    log = _flat((findings.ROOT / "research/workstreams/ws_18/LOG.md").read_text(encoding="utf-8"))
    words = "After these entries the search closes, whatever they show. It opens again only for a new source of data or a longer history, by a new ruling."
    assert words in text and words in log
    assert re.findall(r"worth (testing|trying|a look)|should be (tested|tried|run)|could be (tested|tried|run) (again|next)|next step is to test|we recommend|a follow-up test", text, re.IGNORECASE) == []


def test_production_changes_nothing():
    end = _flat(_chapter("Recommendation for production"))
    rows = _rows(_chapter("Recommendation for production"))
    assert rows["Screener"][0].startswith("None") and rows["Bots"][0] == "None"
    assert "Nothing here speaks for or against the site's own valuation factor." in end


def test_the_risks_name_what_a_reader_should_look_at_hard():
    part = _flat(_chapter("Risks to these conclusions"))
    alike = [_file(f"values_only_{index}")["alike"] for index in INDEXES]
    for value in (alike[0]["WS18-RDM"]["valuation"], alike[1]["WS18-RDM"]["valuation"], alike[0]["WS18-OCFP"]["valuation"], alike[1]["WS18-OCFP"]["valuation"], alike[0]["WS18-OCFP"]["SALES_TO_PRICE"]):
        assert f"{value:+.2f}" in part, value
    for words in ("Low power", "F18", "F6", "before any return of it was read", "singled out after the results"):
        assert words in part, words


@EVERY
def test_a_reason_is_given_only_with_a_paper_that_was_opened(entry):
    reason = _flat(_part(entry)).split("**Why it may have failed.**", 1)[1].strip()
    assert reason.startswith("No paper") or "Hou, Xue and Zhang (2020)" in reason


def test_a_t_carries_the_sign_of_its_figure():
    pairs = re.findall(r"([+-]?\d+\.\d+)(?:%| in % a month| a month| a year)*\s*\(t ([+-]?\d+\.\d+)", _flat(_text()))
    assert len(pairs) > 12 and [pair for pair in pairs if (float(pair[0]) < 0) != (float(pair[1]) < 0) and float(pair[0]) != 0] == []


def test_it_is_written_neutrally():
    text = _flat(_text()).lower()
    assert [word for word in ("the owner", "delta", "approved", "asked for", "his word", "his ruling", "please", "you", "i", "we", "our") if re.search(rf"\b{word}\b", text)] == []


def test_a_paper_is_cited_where_it_is_listed_and_listed_where_it_is_cited():
    before, listed = _text().split("### Papers cited", 1)
    listed, after = listed.split("\n## ", 1)
    names = {re.match(r"(.*?\(\d{4}\))", _cells(line)[0]).group(1) for line in listed.splitlines() if re.match(r"\| [A-Z].*\(\d{4}\)", line)}
    cited = _flat(before + after)
    assert len(names) == 5 and [name for name in names if name not in cited] == []
    assert [one for one in set(re.findall(r"[A-Z][a-z]+ \(\d{4}\)", cited)) if not any(name.endswith(one) for name in names)] == []


def test_every_file_it_links_or_names_is_there():
    text = _text()
    links = [path for path in re.findall(r"\]\((\.\./[^)]+)\)", text)]
    named = [path for path in re.findall(r"`(research/[^`*]+\.(?:json|md|py|yaml|csv))`", text)]
    assert len(links) == 6 and len(named) > 5
    assert [path for path in links if not (findings.REPORT.parent / path).resolve().exists()] + [path for path in named if not (findings.ROOT / path).exists()] == []


# --- the words ------------------------------------------------------------------------------------------------------------------

def test_no_figure_in_the_words_is_typed_by_hand():
    assert findings.typed_by_hand(WORDS.read_text(encoding="utf-8")) == []


@pytest.mark.parametrize("typed", ["a t of 2.19", "100 months", "all 3 entries", "+0.0329", "about 74% of names", "3 of the rows", "an IC of 0.03", "t 2.75", "15,375 values"])
def test_and_a_figure_that_is_typed_is_found(typed):
    assert findings.typed_by_hand(f"Some words with {typed} in them.") != []


def test_no_sentence_rests_on_a_row_with_no_verdict():
    assert findings.rests_on_no_verdict(WORDS.read_text(encoding="utf-8")) == []


@pytest.mark.parametrize("path", ["by_horizon/21/sector_neutral/ic/mean", "price_only_headline/mean", "by_horizon/21/by_market_direction/up/t", "turnover/mean", "factor_exposure/alpha",
                                  "by_horizon/252/ic/mean", "by_horizon/21/incremental/ic/t", "by_horizon/63/ic/non_overlapping/by_offset/1/t", "by_horizon/21/ic/both_bars/t", "ic_decay/63",
                                  "by_horizon/21/quintiles/top_minus_bottom"])
def test_and_a_sentence_that_does_is_found(path):
    assert findings.rests_on_no_verdict("The figure is {{RDM.sp400:" + path + "|+.4f}}.") == [f"RDM.sp400:{path}"]


def test_a_path_that_is_not_there_is_an_error_and_so_are_words_no_file_holds():
    with pytest.raises(KeyError):
        findings.fill("{{RDM.sp500:by_horizon/21/ic/no_such_field|.2f}}")
    with pytest.raises(ValueError, match="not in"):
        findings.fill("{{words:design|a sentence that no note holds}}")
