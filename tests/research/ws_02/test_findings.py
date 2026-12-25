"""The findings report (research/findings/ws_02.md) held to the result files. Two ways: it is what the script gives, to the letter; and its tables are read back
here and each cell is held to its result file by a path written in this file, not the script's. The words between the figures (findings_words.md) hold no figure
typed by hand, the sentences rest on no row that has no verdict, and what FINDINGS_OWES.md lists is there."""
from __future__ import annotations

import json
import re

import pytest
import yaml

from research.workstreams.ws_02 import findings

ENTRIES = ["GPA", "NOA", "INVCH", "PACC", "ACCR", "CFOA", "DGPA", "ALL"]
SEVEN, TIER_B = ENTRIES[:-1], ["CFOA", "DGPA", "ALL"]
EVERY = pytest.mark.parametrize("entry", ENTRIES)
INDEXES = {"sp500": "S&P 500", "sp400": "S&P 400"}
RESULTS = findings.ROOT / "research" / "workstreams" / "ws_02" / "results"
WORDS = findings.ROOT / "research" / "workstreams" / "ws_02" / "findings_words.md"


def _text() -> str:
    return findings.REPORT.read_text(encoding="utf-8")


def _on_one_line(text: str) -> str:
    return " ".join(text.split())


def _file(name: str) -> dict:
    return json.loads((RESULTS / f"{name}.json").read_text(encoding="utf-8"))


def _result(entry: str, index: str) -> dict:
    return _file(f"WS02-{entry}_{index}")


def _review(name: str) -> dict:
    return json.loads((findings.ROOT / "research" / "reviews" / "ws_02" / "results" / f"{name}.json").read_text(encoding="utf-8"))


def _between(start: str, end: str) -> str:
    return _on_one_line(_text().split(start, 1)[1].split(end, 1)[0])


def _cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _lines(text: str) -> list[list[str]]:
    return [_cells(line) for line in text.splitlines() if line.startswith("|")]


def _rows(text: str) -> dict[str, list[str]]:
    return {cells[0]: cells[1:] for cells in _lines(text)}


def _under(heading: str) -> str:
    """The text under a heading of the third level."""
    return _text().split(f"\n### {heading}", 1)[1].split("\n### ", 1)[0].split("\n## ", 1)[0]


def _part(entry: str) -> str:
    return _under(f"WS02-{entry}:")


def _yes(value: bool) -> str:
    return "yes" if value else "no"


def _chance(value: float) -> str:
    return "over 99.9%" if value >= 0.9995 else f"{100 * value:.1f}%"


def _said(entry: str) -> str:
    """The S&P 400's clause as the report must say it, worked out from the row and not from the harness's own yes."""
    ic = _result(entry, "sp400")["by_horizon"]["21"]["ic"]
    out = f"on the predicted side: {_yes(ic['mean'] > 0)}"
    if entry in TIER_B:
        clears = abs(ic["t"]) > max(ic["both_bars"]["students_bar"], ic["both_bars"]["noise_bar"])
        out += f"; clears both bars at 5%: {_yes(clears)}" + (", on the side that was not predicted" if clears and ic["mean"] < 0 else "")
    return out


# --- the report is the script's ----------------------------------------------------------------------------

def test_the_report_is_what_the_script_gives_to_the_letter():
    assert _text() == findings.render()


def test_it_has_section_8s_headings_in_its_order_and_no_other():
    headings = [line for line in _text().splitlines() if re.match(r"#{1,2} ", line)]
    assert headings == ["# WS-02: Profitability and quality — Findings", "## Bottom line", "## Hypotheses tested", "## What worked (promote / watchlist)",
                        "## What didn't work (rejected)", "## Data", "## Ideas not tested and why", "## Risks to these conclusions", "## Recommendation for production"]


# --- its tables, read back and held to the result files by this file's own paths -----------------------------

@EVERY
def test_the_table_of_hypotheses_holds_each_reports_own_figures(entry):
    first, second = _result(entry, "sp500"), _result(entry, "sp400")
    judged, one = first["verdict_at_the_registered_tier"], first["by_horizon"]["21"]
    row = _rows(_text().split("## Hypotheses tested", 1)[1].split("## What worked", 1)[0])[f"WS02-{entry}"]
    assert row[1:] == [f"{first['registered']['predicted_sign']:+d}", first["registered"]["tier"], f"{one['ic']['mean']:+.4f}", f"{judged['t']:+.2f}",
                       f"{judged['students_bar']:.2f}", f"{judged['noise_bar']:.2f}", "not shown", f"{first['price_only_headline']['mean']:+.4f}",
                       f"{second['by_horizon']['21']['ic']['mean']:+.4f}", _said(entry),
                       f"{one['incremental']['ic']['mean']:+.4f} ({one['incremental']['ic']['t']:+.2f})", f"{one['sector_neutral']['ic']['mean']:+.4f}"]
    assert not judged["clears_both"] and max(abs(judged["t"]) - judged["students_bar"], abs(judged["t"]) - judged["noise_bar"]) < 0


@EVERY
def test_the_judged_rows_of_each_entry(entry):
    rows = _rows(_part(entry))
    beyond = next(label for label in rows if label.startswith("Incremental IC in the predicted direction"))
    assert "84% of name-dates" in beyond                                       # said beside every incremental row
    assert rows["The S&P 400's clause"][1].startswith(_said(entry))
    for place, index in enumerate(INDEXES):
        report = _result(entry, index)
        one = report["by_horizon"]["21"]
        assert rows["Headline mean rank IC, 21 trading days"][place] == f"{one['ic']['mean']:+.4f} on {one['ic']['n_dates']} months"
        for label, row in (("Predicted sign in discovery", one["by_split"]["discovery"]), ("Predicted sign in validation", one["by_split"]["validation"]),
                           (beyond, one["incremental"]["ic"])):
            assert rows[label][place] == f"{_yes(row['mean'] > 0)} ({row['mean']:+.4f})", (label, index)
        for hold in ("63", "126"):
            apart = report["by_horizon"][hold]["ic"]["non_overlapping"]
            fixed, bars = apart["by_offset"][0], apart["both_bars"]
            clears = abs(fixed["t"]) > max(bars["students_bar"], bars["noise_bar"])
            reads = f"clears both, on the side that was {'predicted' if fixed['mean'] > 0 else 'not predicted'}" if clears else "does not clear both"
            assert rows[f"{hold} trading days, dates whose holds do not overlap"][place] == (
                f"t {fixed['t']:+.2f} on {fixed['n_dates']} dates; bars {bars['students_bar']:.2f} and {bars['noise_bar']:.2f}: {reads}"), (hold, index)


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
    rules = _rows(_under("Section 6.4's rules"))[f"WS02-{entry}"]
    assert rules == ["not shown", *(_yes(row["mean"] > 0) for row in (one["by_split"]["discovery"], one["by_split"]["validation"], one["incremental"]["ic"])),
                     _said(entry), f"{first['fdr_input']['p']:.4f}"]


@EVERY
def test_no_judged_cell_and_no_figure_is_blank(entry):
    """A blank would hide a path that is not there. The one dash is the S&P 500's: the clause is the S&P 400's alone."""
    blank = [label for label, cells in _rows(_part(entry)).items() if any(re.search(r"(^|/ )-( /|$)", cell) for cell in cells)]
    assert blank == ["The S&P 400's clause"]


@EVERY
def test_the_harness_own_page_says_the_same(entry):
    page = (RESULTS / f"WS02-{entry}_sp500.md").read_text(encoding="utf-8")
    row = _rows(_text().split("## Hypotheses tested", 1)[1].split("## What worked", 1)[0])[f"WS02-{entry}"]
    headline = next(_cells(line) for line in page.splitlines() if line.startswith("| 21 trading days |"))
    assert (row[3], float(row[4])) == (headline[1], float(headline[2])) and "NOT SHOWN" in page


def test_the_definitions_are_the_registrys():
    entries = yaml.safe_load((findings.ROOT / "research" / "registry" / "ws_02.yaml").read_text(encoding="utf-8"))["questions"]
    assert [entry["id"] for entry in entries] == [f"WS02-{name}" for name in ENTRIES]
    for entry in entries:
        assert _on_one_line(entry["definition"]) in _on_one_line(_part(entry["id"].removeprefix("WS02-")))


# --- each entry's own power ----------------------------------------------------------------------------------

def _two(one: dict, true_ic: str) -> str:
    return " / ".join(_chance(one[way][true_ic]) for way in ("by_formula", "by_recorded_months"))


@EVERY
def test_the_power_of_each_entry_is_the_result_files(entry):
    one = _file("power")["each"][f"WS02-{entry}"]
    in_the_sp500 = _under("What each test could see").split("A tier B entry's clause in the S&P 400", 1)[0]       # a second table follows, on the clause
    row, big = _rows(in_the_sp500)[f"WS02-{entry}"], one["sp500"]
    assert row[:7] == [one["tier"], f"{big['bar']:.2f}", *(_two(big, x) for x in ("0.01", "0.02", "0.03", "0.05")),
                       f"{big['mean_ic_at_which_t_is_the_bar']:.3f}"]
    judged = _result(entry, "sp500")["verdict_at_the_registered_tier"]
    assert big["bar"] == max(judged["students_bar"], judged["noise_bar"])
    assert ", ".join(f"{_chance(big['by_formula'][x])} at {x}" for x in ("0.01", "0.02", "0.03", "0.05")) in _on_one_line(_part(entry))


def test_the_clauses_power_is_told_for_tier_b():
    second = [cells for cells in _lines(_under("What each test could see")) if len(cells) == 6 and cells[0].startswith("WS02-")]
    each = _file("power")["each"]
    assert [cells[0] for cells in second] == [f"WS02-{name}" for name in TIER_B]
    for cells in second:
        one = each[cells[0]]["sp400_at_5_percent"]
        assert cells[1:] == [f"{one['bar']:.2f}", *(_two(one, x) for x in ("0.01", "0.02", "0.03", "0.05"))]


def _almost_surely_seen(true_ic: str) -> list[str]:
    """By this file's own reading of the two chances: 95% or more in both."""
    each = _file("power")["each"]
    return [f"WS02-{name}" for name in ENTRIES if min(each[f"WS02-{name}"]["sp500"][way][true_ic] for way in ("by_formula", "by_recorded_months")) >= 0.95]


# --- what each result leaves possible: the review's intervals -----------------------------------------------------

SIZES = ("0.0", "0.01", "0.02", "0.03", "0.05")
ALONE, AT_ONCE = "95%", "all eight at once"
ONE_BY_ONE, TOGETHER = "Each entry by itself, {}", "All eight read at once, {}"


def _three(entry: str, index: str, level: str) -> list[list[float]]:
    one = _review("left_possible")["each"][f"WS02-{entry}"][index][level]
    return [one[way] for way in ("by_students_t", "by_the_noise_bars_width", "by_blocks")]


def _left(entry: str, index: str, size: str, level: str) -> str:
    """This file's own reading of the three intervals: outside all, inside all, or neither."""
    held = [low <= float(size) <= high for low, high in _three(entry, index, level)]
    return "inside" if all(held) else "at the edge" if any(held) else "outside"


def _that_are(word: str, size: str, index: str, level: str) -> list[str]:
    return [f"WS02-{name}" for name in ENTRIES if _left(name, index, size, level) == word]


def _list(names: list[str]) -> str:
    return names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"


def _table_headed(first: str) -> dict[str, list[str]]:
    return _rows(_text().split(f"| {first} |", 1)[1].split("\n\n", 1)[0])


@EVERY
@pytest.mark.parametrize("index", list(INDEXES))
def test_the_intervals_of_each_entry_are_the_reviews(entry, index):
    low_high = lambda low, high: f"{low:+.4f} to {high:+.4f}"  # noqa: E731
    mean = _result(entry, index)["by_horizon"]["21"]["ic"]["mean"]
    alone, together = _three(entry, index, ALONE), _three(entry, index, AT_ONCE)
    assert _table_headed(ONE_BY_ONE.format(INDEXES[index]))[f"WS02-{entry}"] == [
        f"{mean:+.4f}", *(low_high(*one) for one in alone), *(_left(entry, index, size, ALONE) for size in SIZES)]
    assert _table_headed(TOGETHER.format(INDEXES[index]))[f"WS02-{entry}"] == [
        low_high(min(low for low, _ in together), max(high for _, high in together)), *(_left(entry, index, size, AT_ONCE) for size in SIZES)]
    said = _on_one_line(_part(entry)).split("**What this result leaves possible.**", 1)[1].split("|", 1)[0]
    for three in (alone, together):
        assert low_high(min(low for low, _ in three), max(high for _, high in three)) in said


@EVERY
@pytest.mark.parametrize("index", list(INDEXES))
def test_this_files_reading_is_the_word_the_review_saved(entry, index):
    saved = _review("left_possible")["each"][f"WS02-{entry}"][index]["word"]
    assert {size: _left(entry, index, size, ALONE) for size in SIZES} == saved


def test_the_part_on_what_is_left_possible_says_what_it_is_and_what_it_is_not():
    part = _on_one_line(_under("What each result leaves possible"))
    for words in ("no new test", "changes no verdict", "Each entry by itself at 95% is the main reading", "after the results were known", "ws_02_review.md",
                  "It says nothing of other years"):
        assert words in part, words
    assert f"{_review('left_possible')['each']['WS02-GPA']['sp500']['the_widest_of_the_three_at_95'][1]:+.5f}" in part      # 0.03 is outside by this much
    zero = _on_one_line(part)
    assert _that_are("outside", "0.0", "sp400", ALONE) == ["WS02-DGPA"] and _that_are("outside", "0.0", "sp400", AT_ONCE) == []
    assert "not consistent with a true rank IC of zero" in zero and "on the side that was not predicted" in zero


def _expected(word: str, index: str, level: str) -> list[str]:
    sizes = {entry["id"].removeprefix("WS02-"): entry["rough_size"] for entry in
             yaml.safe_load((findings.ROOT / "research" / "registry" / "ws_02.yaml").read_text(encoding="utf-8"))["questions"]}
    return [f"WS02-{name}" for name in ENTRIES if _left(name, index, str(sizes[name]), level) == word]


def test_ruled_out_is_said_of_nothing_but_the_result_files_own_word():
    text = _on_one_line(_text())
    assert re.findall(r"[^.]*\bruled out\b[^.]*\.", text) == [] or [one for one in re.findall(r"[^.]*\bruled out\b[^.]*\.", text) if 'calls this "ruled out"' not in one] == []
    assert re.search(r"\b(rules|rule) out\b", text) is None


def test_the_power_table_is_kept_under_a_word_that_names_the_test():
    part = _on_one_line(_under("What each test could see"))
    seen = _almost_surely_seen("0.05")
    assert "would almost surely have been seen" in part and _list(seen) in part and _almost_surely_seen("0.03") == []
    assert "after the runs and before the chances were worked out" in part                                                   # issue 6


# --- every longer hold that clears its bars --------------------------------------------------------------------

def test_every_longer_hold_that_clears_both_bars_is_told_with_its_side_and_no_other():
    found, by_chance, rows = set(), 0.0, 0
    for entry in ENTRIES:
        for index, words in INDEXES.items():
            noise = _file(f"WS02-{entry}_{index}_noise1")["t_in_ten_thousandths"]
            for hold in ("63", "126"):
                block = _result(entry, index)["by_horizon"][hold]["ic"]["non_overlapping"]
                bars, rows = block["both_bars"], rows + 1
                bar = max(bars["students_bar"], bars["noise_bar"])
                # counted again from the noise features' own t values, and not from the share the report prints
                drawn = [abs(float(t)) / 10_000 for t in str(noise[f"{hold}, the fixed offset"]).split()[:4000]]
                by_chance += sum(t > bar for t in drawn) / len(drawn)
                if abs(bars["t"]) > bar:
                    found.add((f"WS02-{entry}", words, hold, f"{bars['t']:+.2f}", "predicted" if block["by_offset"][0]["mean"] > 0 else "not predicted"))
    part = _under("Longer holds that clear both bars")
    told = {(cells[0], cells[1], cells[2], cells[3], cells[7]) for cells in _lines(part) if cells[0].startswith("WS02-")}
    assert told == found and len(found) == 3 and rows == 32
    assert f"about {by_chance:.1f} would clear by chance" in _on_one_line(part)


# --- the coverage, before and after -----------------------------------------------------------------------------

@EVERY
def test_the_coverage_before_and_after(entry):
    row = _rows(_under("Coverage"))[f"WS02-{entry}"]
    sides = {(index, side): _file(f"coverage_change_{index}")["coverage"][side]["each"][f"WS02-{entry}"] for index in INDEXES for side in ("before", "after")}
    both = lambda side, field, how: " / ".join(how(sides[index, side][field]) for index in INDEXES)  # noqa: E731
    pct = lambda value: f"{value:.1f}%"  # noqa: E731
    assert row == [both("before", "name_months", str), both("after", "name_months", str), both("before", "of_those_not_financial", pct),
                   both("after", "of_those_not_financial", pct), both("after", "of_all_members", pct), both("after", "names_in_the_middle_month", str)]
    for index in INDEXES:                                                     # the reports ran on the coverage called "as run"
        assert _result(entry, index)["coverage"]["all"]["with_a_value"] == sides[index, "after"]["name_months"]


@EVERY
@pytest.mark.parametrize("index", list(INDEXES))
def test_the_coverage_by_year(entry, index):
    table = _under("Coverage by year").split(f"| {INDEXES[index]}, %", 1)[1].split("\n\n", 1)[0]
    covered = _file(f"coverage_change_{index}")["coverage"]
    after, before = (covered[side]["each"][f"WS02-{entry}"]["by_year"] for side in ("after", "before"))
    assert _rows(table)[f"WS02-{entry}"] == [f"{after[str(year)]['of_those_not_financial']:.1f} ({before[str(year)]['of_those_not_financial']:.1f})" for year in range(2016, 2025)]


def test_what_took_the_lost_values():
    rows = _rows(_under("What took the lost values"))
    for entry, lines in (("WS02-NOA", ("long_term_debt", "short_term_investments", "minority_interest")),
                         ("WS02-ACCR", ("short_term_borrowings", "debt_due_in_a_year", "short_term_investments"))):
        for line in lines:
            both = [_file(f"coverage_change_{index}")["what_took_the_lost_values"][entry]["lines"][line] for index in INDEXES]
            row = rows[f"{entry}, {line}"]
            assert row[0] == " / ".join(str(one["values"]) for one in both)
            for place, index_part in enumerate(zip(*(cell.split(" / ") for cell in row[1:]))):
                assert sum(map(int, index_part)) == both[place]["values"]      # each value is put down once


def test_how_many_lost_values_rest_on_a_total_of_debt_or_another_part():
    part = _on_one_line(_under("What took the lost values"))
    for entry, by_debt in (("WS02-NOA", {"long_term_debt"}), ("WS02-ACCR", {"short_term_borrowings", "debt_due_in_a_year"})):
        counts = [(len(rows), sum(set(row["lines"]) <= by_debt for row in rows)) for index in INDEXES
                  for rows in [[row for row in _file(f"second_kind_alone_{index}")["rows"] if row["entry"] == entry]]]
        assert f"{counts[0][0]} / {counts[1][0]}" in part and f"{counts[0][1]} / {counts[1][1]}" in part, (entry, counts)


# --- what FINDINGS_OWES.md lists ----------------------------------------------------------------------------------

def test_the_lowest_ranks_that_are_not_the_companys_are_named():
    rows = [cells for cells in _lines(_under("Known limits")) if cells[0] in ("WRK", "AMCR", "LIN", "ARRS", "AM")]
    assert [(cells[0], cells[1], cells[5]) for cells in rows] == [("AMCR", "S&P 500", "3"), ("LIN", "S&P 500", "4"), ("WRK", "S&P 500", "3"), ("AM", "S&P 400", "3"), ("ARRS", "S&P 400", "4")]
    for cells in rows:
        index = "sp500" if cells[1] == "S&P 500" else "sp400"
        one = _review(f"loose_ends_{index}")["very_large_values"]["WS02-NOA"]["names"][cells[0]]
        assert f"{one['highest']:,.0f}" in cells[4] and f"{one['lowest']:,.0f}" in cells[4] and f"{one['assets_it_was_divided_by'][0]:,.0f}" in cells[3]
    limits = _on_one_line(_under("Known limits"))
    assert "These 17 name-months" in limits and "at the bottom of its month's ranking" in limits
    for name in ("AMD", "CHTR", "INCY", "LOGM", "HRC", "BKR", "CTLT", "FTI"):
        assert name in limits, name
    others = [one["months"][2] for index in INDEXES for name, one in _review(f"loose_ends_{index}")["very_large_values"]["WS02-NOA"]["names"].items()
              if name in ("AMD", "CHTR", "INCY", "LOGM")]
    assert sum(others) == 9 and "nine more values over 5 in size" in limits.lower()
    top = _review("loose_ends_sp400")["very_large_values"]
    for entry in ("WS02-GPA", "WS02-DGPA", "WS02-CFOA"):
        assert f"{top[entry]['names']['HRC']['highest']:,.0f}" in limits


def test_last_years_figure_is_said_not_to_be_held_to_one_day():
    limits = _on_one_line(_under("Known limits"))
    read, loose = ([_review(f"{name}_{index}") for index in INDEXES] for name in ("what_is_read", "loose_ends"))
    apart = [str(one["a_year_before"]["a_before_of_another_day_than_assets_before"]) for one in read]
    of = [f"{sum(one['a_year_before']['days_apart'].values()):,}" for one in read]
    assert f"{apart[0]} of {of[0]}" in limits and f"{apart[1]} of {of[1]}" in limits
    two = [one["two_balance_sheets"] for one in loose]
    for one in two:
        assert f"{one['with_two_balance_sheets_of_different_values']} of {one['name_months_with_assets_a_year_before']:,}" in limits
    assert f"{two[0]['apart_by_over_5_percent']} and {two[1]['apart_by_over_5_percent']}" in limits
    assert "as the lab hands it over" in limits


@pytest.mark.parametrize("entry, words", [
    ("NOA", "all of shareholders' equity, preferred stock in it"),
    ("NOA", "debt due within a year"),
    ("NOA", "leaves financial companies in"),
    ("INVCH", "leaves financial companies in"),
    ("PACC", "leaves financial companies in"),
    ("ACCR", "leaves financial companies in"),
    ("PACC", "falls back on the balance sheet"),
    ("CFOA", "has capital spending taken off and this one has not"),
])
def test_the_differences_from_the_lists_code_stand_beside_the_definition(entry, words):
    assert words in _on_one_line(_part(entry))


def test_the_tags_of_the_short_term_investments():
    rows = _rows(_under("Which tag the short-term investments came from"))
    held = [_file(f"tag_share_{index}") for index in INDEXES]
    every = set(held[0]["figures_by_tag"]) | set(held[1]["figures_by_tag"])
    assert {name for name in rows if name in every} == every
    for tag in every:
        assert rows[tag] == [f"{one['share_of_the_figures_by_tag'].get(tag, 0.0):.1f}%" for one in held]
    said = _on_one_line(_under("Which tag the short-term investments came from"))
    for one in held:
        assert f"{one['read_as_a_figure']:,}" in said and f"{one['read_as_zero']:,}" in said


@pytest.mark.parametrize("words", ["two businesses", "at another scale", "no second version", "A wrong sign can stand", "A zero can still be wrong", "today's, applied to the past"])
def test_the_known_limits_of_the_tables_are_named(words):
    assert words in _on_one_line(_under("Known limits"))


# --- what the report must say, and must not --------------------------------------------------------------------------

def test_noa_is_told_plainly():
    part, first, second = _on_one_line(_part("NOA")), _result("NOA", "sp500"), _result("NOA", "sp400")
    told = part.split("**In plain words.**", 1)[1].split("**Why it may have failed.**", 1)[0]
    judged = first["verdict_at_the_registered_tier"]
    for value in (f"{judged['t']:+.2f}", f"{judged['students_bar']:.2f}", f"{judged['noise_bar']:.2f}", f"{first['fdr_input']['p']:.4f}",
                  *(f"{one['by_horizon']['21']['incremental']['ic']['mean']:+.4f}" for one in (first, second)),
                  *(f"{one['by_horizon']['21']['by_split'][split]['mean']:+.4f}" for one in (first, second) for split in ("discovery", "validation"))):
        assert value in told, value
    assert "WS02-NOA is not shown." in told


NEARLY = r"\b(near(ly)?[ -](shown|significant|miss|clears?)|almost (shown|significant|clears?|cleared)|close to (the|its) bars?|just (under|below|short|misse[sd])|narrowly|borderline|promising result|the best of|strongest|encouraging|hints?|suggests? that)\b"


def test_nothing_is_called_nearly_shown():
    found = re.findall(NEARLY, _on_one_line(_text()), re.IGNORECASE)
    assert found == []


def test_dgpas_yes_is_never_given_without_its_side():
    ic = _result("DGPA", "sp400")["by_horizon"]["21"]["ic"]
    assert ic["mean"] < 0 and abs(ic["t"]) > max(ic["both_bars"]["students_bar"], ic["both_bars"]["noise_bar"])
    text = _on_one_line(_text())
    every = [text[found.end():found.end() + 40] for found in re.finditer(r"clears both bars at 5%: yes", text)]
    assert len(every) >= 3 and all(after.startswith(", on the side that was not predicted") for after in every)
    assert "on the side that was not predicted" in _on_one_line(_part("DGPA").split("**In plain words.**", 1)[1])


def test_the_combination_is_told_with_every_members_sign():
    part = _part("ALL")
    rows = _rows(part.split("| Entry | Side of the headline", 1)[1])
    for name in ENTRIES:
        means = [_result(name, index)["by_horizon"]["21"]["ic"]["mean"] for index in INDEXES]
        assert rows[f"WS02-{name}"] == [*(f"{'predicted' if mean > 0 else 'not predicted'} ({mean:+.4f})" for mean in means), "not shown"]
    said = _on_one_line(part)
    up = [sum(_result(name, index)["by_horizon"]["21"]["ic"]["mean"] > 0 for name in SEVEN) for index in INDEXES]
    assert "This helps only if most of them are real." in said and f"{up[0]} of the 7 in the S&P 500 and {up[1]} of the 7 in the S&P 400" in said


def test_the_bottom_line_keeps_the_two_questions_apart():
    bottom = _between("## Bottom line", "## Hypotheses tested")
    could_see, left = bottom.split("**What the tests could see.**", 1)[1].split("**What the results leave possible.**", 1)
    chances = [one["sp500"]["by_formula"]["0.01"] for one in _file("power")["each"].values()]
    assert f"{_chance(min(chances))} to {_chance(max(chances))}" in could_see
    assert f"{_list(_almost_surely_seen('0.05'))} would almost surely have been seen" in could_see and "inside" not in could_see and "outside" not in could_see
    assert _almost_surely_seen("0.03") == [] and "0.03" in could_see
    alone, together = left.split("With all eight read at once", 1)
    assert "at 95%" in alone and "S&P 500" in alone and "clear" not in left                                                  # nothing of the bars in it
    assert len(_that_are("outside", "0.05", "sp500", ALONE)) == 8 and "0.05 is outside what its months are consistent with for each of the 8" in alone
    assert _list(_that_are("outside", "0.03", "sp500", ALONE)) in alone
    assert f"{len(_that_are('outside', '0.05', 'sp500', AT_ONCE))} of the 8" in together and _list(_that_are("outside", "0.03", "sp500", AT_ONCE)) in together
    assert "not proof of no effect" in bottom


@pytest.mark.parametrize("where", ["bottom", "recommendation"])
def test_the_size_expected_is_told_by_both_readings(where):
    text = _between("## Bottom line", "## Hypotheses tested") if where == "bottom" else _on_one_line(_text().split("## Recommendation for production", 1)[1])
    alone, together = text.split("size expected", 1)[1].split("ll eight read at once" if where == "recommendation" else "With all eight read at once", 1)
    assert _list(_expected("inside", "sp500", ALONE)) in alone and _list(_expected("at the edge", "sp500", ALONE)) in alone and _expected("outside", "sp500", ALONE) == []
    assert len(_expected("inside", "sp500", AT_ONCE)) == 8 and "all 8" in together


def test_the_watchlist_is_left_to_the_end_of_the_program():
    text = _on_one_line(_text())
    for part in (_between("## Bottom line", "## Hypotheses tested"), _between("## What worked (promote / watchlist)", "## What didn't work"), _on_one_line(_part("NOA"))):
        assert "watchlist now" in part and "at the end of the program, by one written rule" in part
    assert '"not shown" is not one' not in text and "is for a result that is promising" not in text


# --- the review's other issues ---------------------------------------------------------------------------------------

def test_noa_is_said_to_meet_every_rule_judged_by_a_sign_and_to_fail_the_bars():
    told = _on_one_line(_part("NOA")).split("**In plain words.**", 1)[1].split("**Why it may have failed.**", 1)[0]
    by_sign = {}
    for name in ENTRIES:
        first, second = _result(name, "sp500"), _result(name, "sp400")
        one = first["by_horizon"]["21"]
        by_sign[name] = min(one["by_split"]["discovery"]["mean"], one["by_split"]["validation"]["mean"], one["incremental"]["ic"]["mean"], second["by_horizon"]["21"]["ic"]["mean"]) > 0
    assert [name for name in ENTRIES if by_sign[name]] == ["NOA", "CFOA"] and "CFOA" in TIER_B and "NOA" not in TIER_B
    assert "meets every rule of Section 6.4 that is judged by a sign, and fails the bars" in told and "WS02-CFOA" in told
    first, second = _result("NOA", "sp500"), _result("NOA", "sp400")
    assert first["by_horizon"]["21"]["ic"]["mean"] >= 0.01 and "at or above the size expected" in told and "0.01" in told
    assert second["by_horizon"]["21"]["by_split"]["validation"]["mean"] < 0 and "In the S&P 400 its validation sign is not as predicted" in told
    assert _chance(_file("power")["each"]["WS02-NOA"]["sp500"]["by_formula"]["0.01"]) in told
    assert "**What speaks for it.**" in told and "**What speaks against it.**" in told


NOTES = findings.ROOT / "research" / "workstreams" / "ws_02" / "literature" / "ws-02-papers-reopened.md"


@pytest.mark.parametrize("entry, words", [
    ("GPA", ("0.37% a month (t 2.63)", "0.12 (t 2.05)", "0.16% a month (t 1.04)", "1.95% a year (t 1.49)", "after estimated trading costs", "value included")),
    ("PACC", ("-0.39 (t -2.89)", "-0.07 (t -1.51)", "-0.11 (t -5.02)", "by its market value", "Neither is a clean match")),
    ("ACCR", ("-0.27 (t -2.19)", "-0.10 (t -1.66)", "1.27% a year (t 1.18)", "2.02% a year (t 2.45)", "after estimated trading costs")),
    ("DGPA", ("operating profit over book equity", "0.31% a month (t 2.14)", "2.10% a month (t 12.10)", "0.011 in the Russell 3000", "0.011 in the Russell 1000", "inside each sector",
              "not a reason for the side that was not predicted")),
    ("NOA", ("-0.44 (t -3.25)", "-0.18 (t -4.87)")),
    ("INVCH", ("-0.44 (t -3.33)",)),
])
def test_the_reasons_give_what_the_same_papers_also_find(entry, words):
    reason, notes = _on_one_line(_part(entry)).split("**Why it may have failed.**", 1)[1], _on_one_line(NOTES.read_text(encoding="utf-8"))
    for one in words:
        assert one in reason, one
        if re.search(r"\(t -?\d", one) or "Russell" in one:
            assert one in notes, one


def test_a_t_carries_the_sign_of_its_figure():
    text = _on_one_line(_text())
    pairs = re.findall(r"([+-]?\d+\.\d+)(?:%| in % a month| a month| a year)*\s*\(t ([+-]?\d+\.\d+)", text)
    assert len(pairs) > 25 and [pair for pair in pairs if (float(pair[0]) < 0) != (float(pair[1]) < 0) and float(pair[0]) != 0] == []


@EVERY
@pytest.mark.parametrize("index", list(INDEXES))
def test_who_has_no_value_is_the_reviews_count(entry, index):
    rows = [cells for cells in _lines(_under("Who has no value")) if cells[:2] == [f"WS02-{entry}", INDEXES[index]]]
    one = _review(f"values_again_{index}")["who_has_no_value"][f"WS02-{entry}"]
    fifths = one["by_size"]["share_with_a_value_by_fifth_smallest_first"]
    far = {name: sector["pct"] for name, sector in one["by_sector"].items() if sector["share_of_the_member_months_pct"] >= 3 and abs(sector["pct"] - one["pct"]) >= 20}
    assert far == one["words"]["sectors_far_from_the_entrys_share"]
    listed = lambda wanted: ", ".join(f"{name} {pct:.1f}" for name, pct in far.items() if wanted(pct)) or "none"  # noqa: E731
    assert rows == [[f"WS02-{entry}", INDEXES[index], f"{one['pct']:.1f}", f"{fifths['1']:.1f}", f"{fifths['5']:.1f}", listed(lambda pct: pct < one["pct"]), listed(lambda pct: pct > one["pct"])]]


def test_the_risk_says_what_was_counted_and_not_what_may_be():
    risk, part = _between("**Missing companies are not missing at random.**", "- **The definitions"), _on_one_line(_under("Who has no value"))
    assert "can go with its industry or its size" not in _on_one_line(_text())
    for words in ("energy, telecom and media, and utility companies", "WS02-GPA", "WS02-DGPA", "WS02-INVCH", "Size is not what separates them"):
        assert words in risk, words
    gaps = {index: {name: one["by_size"]["largest_fifth_less_smallest_points"] for name, one in _review(f"values_again_{index}")["who_has_no_value"].items()} for index in INDEXES}
    assert f"within {max(abs(gap) for gap in gaps['sp500'].values()):.1f} points" in part
    assert [name for name, gap in gaps["sp400"].items() if abs(gap) >= 10] == ["WS02-GPA", "WS02-DGPA"]
    assert f"{gaps['sp400']['WS02-GPA']:.1f} points" in part and f"{gaps['sp400']['WS02-DGPA']:.1f}" in part
    for index in INDEXES:
        sectors = _review(f"values_again_{index}")["who_has_no_value"]["WS02-GPA"]["by_sector"]
        held = sum(sectors[name]["member_months"] for name in ("Energy", "Telecom / Media", "Utilities")) / sum(one["member_months"] for one in sectors.values())
        assert f"{100 * held:.1f}%" in part


def test_the_second_version_is_said_to_differ_in_who_has_a_value():
    checked = _on_one_line(_text().split("- **What was checked.**", 1)[1].split("\n## ", 1)[0])
    for index in INDEXES:
        each = _review(f"compare_{index}")["each"]
        assert all(each[f"WS02-{name}"]["values_apart"] == 0 for name in SEVEN)
        only = sum(each[f"WS02-{name}"]["name_months"][side] for name in SEVEN for side in ("only_mine", "only_theirs"))
        assert f"{only:,}" in checked
    assert "who has a value" in checked and "No red team has read" not in checked and "ws_02_review.md" in checked


def test_the_registrys_prior_evidence_is_said_to_be_read_or_not():
    part = _on_one_line(_under("The registry's prior evidence"))
    for words in ("WS02-GPA", "after estimated trading costs", "WS02-ACCR", "the balance sheet", "WS02-DGPA", "The paper was not opened", "equal weights"):
        assert words in part, words


def test_a_dated_note_beside_dgpas_entry_gives_its_yes_a_side():
    text = (findings.ROOT / "research" / "registry" / "ws_02.yaml").read_text(encoding="utf-8")
    block = text.split("  - id: WS02-DGPA", 1)[1].split("  - id: WS02-ALL", 1)[0]
    note = _on_one_line(" ".join(line.strip().lstrip("#") for line in block.splitlines() if line.strip().startswith("#")))
    ic = _result("DGPA", "sp400")["by_horizon"]["21"]["ic"]
    assert "NOTE, 25 Dec 2026" in note and "stays as recorded" in note and "the side that was not predicted" in note
    assert f"{ic['mean']:+.4f}" in note and f"{ic['t']:+.2f}" in note
    entry = next(one for one in yaml.safe_load(text)["questions"] if one["id"] == "WS02-DGPA")
    assert entry["result"] == "not shown (t -1.23); the S&P 400, on the predicted side: no, clears both bars at 5%: yes"


def test_the_sites_own_factor_is_said_not_to_be_one_of_these():
    end = _on_one_line(_text().split("## Recommendation for production", 1)[1])
    assert "The site's own profitability factor is not one of these entries. Nothing here speaks for or against it." in end


@EVERY
def test_a_reason_is_given_only_with_a_paper_that_was_opened(entry):
    reason = _on_one_line(_part(entry)).split("**Why it may have failed.**", 1)[1]
    opened = ("Novy-Marx, Quality Investing", "Hou, Xue and Zhang (2020)", "Green, Hand and Soliman (2011)",
              "Lim, Sotes-Paladino, Wang and Yao (2024)")
    assert reason.strip().startswith("No paper") or any(paper in reason for paper in opened)


def test_it_is_written_neutrally():
    text = _on_one_line(_text()).lower()
    assert [word for word in ("the owner", "delta", "approved", "asked for", "his word", "please", "i ", "we ", "our ") if re.search(rf"\b{word.strip()}\b", text)] == []


def test_a_paper_is_cited_where_it_is_listed_and_listed_where_it_is_cited():
    before, listed = _text().split("### Papers cited", 1)
    listed, after = listed.split("\n## ", 1)
    names = {re.match(r"(.*?\(\d{4}\))", _cells(line)[0]).group(1) for line in listed.splitlines() if re.match(r"\| [A-Z].*\(\d{4}\)", line)}
    cited = _on_one_line(before + after)
    assert len(names) >= 10 and [name for name in names if name not in cited] == []
    assert [one for one in set(re.findall(r"[A-Z][a-z]+ \(\d{4}\)", cited)) if not any(name.endswith(one) for name in names)] == []
    assert "Novy-Marx, Quality Investing" in listed and "Novy-Marx, Quality Investing" in cited


# --- the words ---------------------------------------------------------------------------------------------

def test_no_figure_in_the_words_is_typed_by_hand():
    assert findings.typed_by_hand(WORDS.read_text(encoding="utf-8")) == []


@pytest.mark.parametrize("typed", ["a t of 1.83", "101 months", "all 8 entries", "-0.0150", "about 74% of names", "3 of the rows", "an IC of 0.03", "t 2.63"])
def test_and_a_figure_that_is_typed_is_found(typed):
    assert findings.typed_by_hand(f"Some words with {typed} in them.") != []


def test_no_sentence_rests_on_a_row_with_no_verdict():
    assert findings.rests_on_no_verdict(WORDS.read_text(encoding="utf-8")) == []


@pytest.mark.parametrize("path", ["by_horizon/21/sector_neutral/ic/mean", "price_only_headline/mean", "by_horizon/21/by_market_direction/up/t", "turnover/mean", "factor_exposure/alpha",
                                  "by_horizon/252/ic/mean", "by_horizon/21/incremental/ic/t", "by_horizon/63/ic/non_overlapping/by_offset/1/t", "by_horizon/21/ic/both_bars/t"])
def test_and_a_sentence_that_does_is_found(path):
    assert findings.rests_on_no_verdict("The figure is {{NOA.sp400:" + path + "|+.4f}}.") == [f"NOA.sp400:{path}"]


def test_the_clauses_own_bars_may_be_cited_for_tier_b_in_the_sp400_alone():
    assert findings.rests_on_no_verdict("{{DGPA.sp400:by_horizon/21/ic/both_bars/t|+.2f}}") == []
    assert findings.rests_on_no_verdict("{{DGPA.sp500:by_horizon/21/ic/both_bars/t|+.2f}}") != []


def test_a_path_that_is_not_there_is_an_error_and_so_are_words_no_file_holds():
    with pytest.raises(KeyError):
        findings.fill("{{NOA.sp500:by_horizon/21/ic/no_such_field|.2f}}")
    with pytest.raises(ValueError, match="not in"):
        findings.fill("{{words:reopened|a sentence that no note holds}}")


@pytest.mark.parametrize("value, printed", [(0.0094, "0.9%"), (0.9474, "94.7%"), (0.9994, "99.9%"), (0.9995, "over 99.9%"), (1.0, "over 99.9%")])
def test_a_chance_is_never_printed_as_certain(value, printed):
    assert findings._chance(value) == printed
