"""Writes WS-18's findings report, research/findings/ws_18.md, from the words of findings_words.md and the figures of the result files (PROGRAM.md Section 8). It reads committed files only: no price,
no return, no database, no call. Nothing is run again. The pattern is WS-02's (research/workstreams/ws_02/findings.py), whose plain helpers it uses, and WS-06's before it.

    (from the working copy's top) python -m research.workstreams.ws_18.findings

THE WORDS hold no figure. Where one belongs they hold its place, {{...}}, which names the exact path of the figure in its file:

    {{RDM.sp500:by_horizon/21/ic/mean|+.4f}}      results/WS18-RDM_sp500.json, that path, printed so
    {{file.power:each/WS18-RDM/sp500/bar|.2f}}    another result file of this workstream
    {{review.days_sp500:figures|,}}               a result file of the review before the runs, research/reviews/ws_18/results/
    {{registry.RDM:definition}}                   the entry's field in research/registry/ws_18.yaml
    {{words:<file>|<text>}}                       a text copied from one of TEXTS: an error if the file does not hold it
    {{paper:<row>/<column>}}                      a figure of Hou, Xue and Zhang's Table 3 with its t, from paper_rows.csv
    {{count:<name>}}                              counted here (COUNTS)
    {{table:<name>}}                              a table made here (TABLES)
    {{head:<entry>}}, {{body:<entry>}}            an entry's heading, definition and links; its tables, with its own chances and interval

`typed_by_hand` lists every figure of the words that is none of these. `rests_on_no_verdict` lists every place in them that points to a row of a report with no verdict: such rows are in the tables,
marked, and no sentence rests on one (PROGRAM.md Section 6.4). tests/research/ws_18/test_findings.py holds the report to all of it, and reads the tables back by paths of its own.

TWO QUESTIONS ARE KEPT APART, as in WS-02's report: what a test could see (power.json) and what a result leaves possible (left_possible.json)."""
from __future__ import annotations

import csv
import json
import re
from functools import lru_cache
from pathlib import Path

import yaml

from research.workstreams.ws_02.findings import FACTORS, LONGER, OF_THE_CLAUSE, QUARTER, _between, _chance, _clause, _listed, _shown, _signs
from research.workstreams.ws_02.findings import MAY_BE_CITED as MAY_BE_CITED_IN_WS_02
from research.workstreams.ws_06.findings import PLACE, _one_line, _printed, _table, at
from research.workstreams.ws_18.left_possible import ALONE, AT_ONCE, SIZES, WAYS

ROOT = Path(__file__).resolve().parents[3]
REPORT = ROOT / "research" / "findings" / "ws_18.md"
WORDS = Path(__file__).with_name("findings_words.md")
PAPER = Path(__file__).with_name("paper_rows.csv")
RUNS = "research/workstreams/ws_18/results"                                  # read from, never written to
REVIEW = "research/reviews/ws_18/results"                                    # the review before the runs: read from, never written to
REPORT_00, BASELINE = ("research/workstreams/ws-00/results", "factor_tables"), ("research/workstreams/phase_2/results", "returns_baseline_compare")
TEXTS = {"design": "research/workstreams/ws_18/design.md", "log": "research/workstreams/ws_18/LOG.md", "program": "research/LOG.md", "check": "research/reviews/ws_18/before_the_runs.md",
         "reopened": "research/literature/ws-02-papers-reopened.md", "filed": "research/reports/02b-filed-figures.md", "caps": "research/reports/02c-market-caps.md",
         "returns": "research/reports/02d-returns.md"}
INDEXES = {"sp500": "S&P 500", "sp400": "S&P 400"}
YEARS = tuple(str(year) for year in range(2016, 2025))
TRUE_ICS = ("0.01", "0.02", "0.03", "0.05")
SIZE_WORDS = tuple(str(size) for size in SIZES)
WHERE_THE_SPENDING_IS = ("Technology / Software", "Biotech / Pharma", "Healthcare Services", "Industrials / Materials")      # the design's "technology, health care and industry"

# The figures that are names, dates, the protocol's own settings or what a question supposes, not results: all that the words may hold typed.
NOT_A_FIGURE = re.compile("|".join((
    r"https?://\S+", r"\b10\.\d{4,}/[^\s|)]+", r"S&P (500|400)", r"WS-?\d\d(-[A-Z0-9]+)?", r"`[^`\s]+`", r"\bSections? \d{1,2}(\.\d)?", r"\b\d{1,2} Dec 2026\b", r"\((19|20)\d\d\)",
    r"\b[Rr]ulings? [FL]\d+((, | and | to )F\d+)*", r"\b[Rr]eports? (00|02[bcd])((, | and )02[bcd])*\b", r"\btrue rank IC of 0\.0[1235](, 0\.0[1235])*( or 0\.0[1235])?", r"\b95% or more\b", r"\bat 95%", r"\bunder 50%",
    r"\b21 trading days\b", r"\b63 and 126 trading days\b", r"\bat (5|0\.5)%", r"\babout 84% of name-dates\b", r"\b6000 to 6999\b", r"\bcode 6798\b", r"\b2021 to 2026\b", r"\bJanuary (2016|2021)\b",
    r"\bJune 2024\b", r"\bdiscovery \+ validation\b", r"^ *\d\. (?=\*\*)", r"^#{1,6} ")), re.MULTILINE)

# The rows a sentence may rest on: WS-02's list, how many noise features are beyond the headline's noise bar and beyond its own t, which is how that bar judges it, and how many the run made.
MAY_BE_CITED = re.compile(MAY_BE_CITED_IN_WS_02.pattern + r"|by_horizon/21/ic/both_bars/share_of_noise_beyond(_the_t)?|fdr_input/noise_features_with_a_t")


# --- reading ---------------------------------------------------------------------------------------------

@lru_cache(maxsize=None)
def _json(folder: str, name: str) -> dict:
    return json.loads((ROOT / folder / f"{name}.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _entries() -> dict[str, dict]:
    listed = yaml.safe_load((ROOT / "research" / "registry" / "ws_18.yaml").read_text(encoding="utf-8"))["questions"]
    return {entry["id"].removeprefix("WS18-"): entry for entry in listed}


def _report(entry: str, index: str) -> dict:
    return _json(RUNS, f"WS18-{entry}_{index}")


def _power(entry: str, index: str = "sp500") -> dict:
    return _json(RUNS, "power")["each"][f"WS18-{entry}"][index]


def _left(entry: str, index: str) -> dict:
    return _json(RUNS, "left_possible")["each"][f"WS18-{entry}"][index]


def _copied(asked: str) -> str:
    name, _, text = asked.partition("|")
    if _one_line(text) not in _one_line((ROOT / TEXTS[name]).read_text(encoding="utf-8")):
        raise ValueError(f"{_one_line(text)!r} is not in {TEXTS[name]}")
    return _one_line(text)


def _in_the_paper(asked: str) -> str:
    """A figure of Hou, Xue and Zhang's Table 3 with its t, as read at the authors' own site (paper_rows.csv; LOG.md, 30 Dec 2026)."""
    row, _, column = asked.partition("/")
    with PAPER.open(encoding="utf-8", newline="") as handle:
        found = [one for one in csv.DictReader(handle) if (one["row"], one["column"]) == (row, column)]
    if len(found) != 1:
        raise ValueError(f"{asked!r} is not one figure of {PAPER.name}")
    return f"{found[0]['figure']} (t {found[0]['t']})"


# --- counted here -------------------------------------------------------------------------------------------

def _all() -> list[dict]:
    return [_report(entry, index) for entry in _entries() for index in INDEXES]


def _longer() -> list[bool]:
    return [report["by_horizon"][hold]["ic"]["non_overlapping"]["both_bars"]["clears_both"] for report in _all() for hold in LONGER]


def _range(true_ic: str) -> str:
    """From the lowest of the entries to the highest, by the formula."""
    each = [_power(name)["by_formula"][true_ic] for name in _entries()]
    return f"{_chance(min(each))} to {_chance(max(each))}"


def _with_the_word(true_ic: str, word: str) -> list[str]:
    return [f"WS18-{name}" for name in _entries() if _power(name)["word"][true_ic] == word]


def _mostly_missed_at_each_of(sizes: tuple) -> int:
    return sum(all(_power(name)["word"][size] == "mostly missed" for size in sizes) for name in _entries())


def _that_are(word: str, size: str, index: str, level: str) -> list[str]:
    return [f"WS18-{name}" for name in _entries() if _left(name, index)["word"][level][size] == word]


def _inside_everywhere(sizes: tuple) -> int:
    """The entries for which each of the sizes is inside, in both indexes and by both readings."""
    return sum(all(_left(name, index)["word"][level][size] == "inside" for index in INDEXES for level in (ALONE, AT_ONCE) for size in sizes) for name in _entries())


def _where_the_spending_is(index: str) -> str:
    covered = _report("RDM", index)["coverage"]
    return f"{100 * sum(covered['by_sector'][name]['with_a_value'] for name in WHERE_THE_SPENDING_IS) / covered['all']['with_a_value']:.1f}%"


def _dated_late() -> int:
    return sum(one["figures"] - one["by_what_is_said"]["on the filing day"] for one in (_json(REVIEW, f"days_{index}") for index in INDEXES))


COUNTS = {
    "entries": lambda: len(_entries()),
    "tier A": lambda: sum(entry["tier"] == "A" for entry in _entries().values()),
    "tier B": lambda: sum(entry["tier"] == "B" for entry in _entries().values()),
    "reports": lambda: len(_all()),
    "stamped": lambda: sum(report["stamp"] is not None for report in _all()),
    "headlines that clear": lambda: sum(_report(name, "sp500")["verdict_at_the_registered_tier"]["clears_both"] for name in _entries()),
    "on the predicted side in the S&P 400": lambda: sum(_report(name, "sp400")["the_sp400s_clause"]["on_the_predicted_side"] for name in _entries()),
    "longer rows": lambda: len(_longer()),
    "longer rows that clear": lambda: sum(_longer()),
    "every sign in the S&P 500": lambda: _listed([f"WS18-{name}" for name in _entries() if all(_signs(_report(name, "sp500")))]),
    **{f"chance at {true}": lambda true=true: _range(true) for true in TRUE_ICS},
    **{f"how many almost surely seen at {true}": lambda true=true: len(_with_the_word(true, "almost surely seen")) for true in TRUE_ICS},
    "mostly missed at 0.01, 0.02 and 0.03": lambda: _mostly_missed_at_each_of(TRUE_ICS[:3]),
    "mostly missed at 0.05": lambda: _listed(_with_the_word("0.05", "mostly missed")),
    "inside at 0.01, 0.02 and 0.03 everywhere": lambda: _inside_everywhere(TRUE_ICS[:3]),
    **{f"{word} at {size}, {index}{once}": lambda word=word, size=size, index=index, level=level: _listed(_that_are(word, size, index, level))
       for word in ("inside", "outside", "at the edge") for size in SIZE_WORDS for index in INDEXES for once, level in (("", ALONE), (", at once", AT_ONCE))},
    **{f"where the spending is, {index}": lambda index=index: _where_the_spending_is(index) for index in INDEXES},
    "dated late": _dated_late,
    "figures behind a value": lambda: f"{sum(_json(REVIEW, f'days_{index}')['figures'] for index in INDEXES):,}",
}


# --- tables ------------------------------------------------------------------------------------------------

def _hypotheses() -> str:
    rows = []
    for name, entry in _entries().items():
        first, second = _report(name, "sp500"), _report(name, "sp400")
        one, judged = first["by_horizon"]["21"], first["verdict_at_the_registered_tier"]
        beyond = one["incremental"]["ic"]
        rows.append((entry["id"], entry["name"], f"{first['registered']['predicted_sign']:+d}", judged["tier"], f"{one['ic']['mean']:+.4f}", f"{judged['t']:+.2f}", f"{judged['students_bar']:.2f}",
                     f"{judged['noise_bar']:.2f}", judged["reads"], f"{first['price_only_headline']['mean']:+.4f}", f"{second['by_horizon']['21']['ic']['mean']:+.4f}", _clause(second),
                     f"{beyond['mean']:+.4f} ({beyond['t']:+.2f})", f"{one['sector_neutral']['ic']['mean']:+.4f}"))
    return _table(("ID", "Hypothesis", "Pred. sign", "Tier", "S&P 500: mean rank IC, 21 trading days", "t", "Student's bar", "Noise bar", "Verdict at the tier", "Price-only mean rank IC",
                   "S&P 400: mean rank IC, 21 trading days", "The S&P 400's clause", "Incremental IC (t)", "Sector-neutral IC"), rows)


def _promotion() -> str:
    rows = [(f"WS18-{name}", first["verdict_at_the_registered_tier"]["reads"], *(_printed(holds, "yes") for holds in _signs(first)), _clause(_report(name, "sp400")), f"{first['fdr_input']['p']:.4f}")
            for name in _entries() for first in [_report(name, "sp500")]]
    return _table(("Entry", "S&P 500 headline, both bars at the tier", "Predicted sign, discovery", "Predicted sign, validation", "Incremental IC in the predicted direction", "The S&P 400's clause",
                   "The false-discovery step's input, p"), rows)


def _two_ways(one: dict, true_ic: str) -> str:
    return f"{_chance(one['by_formula'][true_ic])} / {_chance(one['by_recorded_months'][true_ic])}"


def _power_table() -> str:
    rows = [(f"WS18-{name}", entry["tier"], f"{one['sd']:.3f}", one["months"], f"{one['bar']:.2f}", *(_two_ways(one, true) for true in TRUE_ICS), f"{one['mean_ic_at_which_t_is_the_bar']:.3f}",
             f"{one['true_ic_for_a_chance_of']['80%']:.3f}") for name, entry in _entries().items() for one in [_power(name)]]
    return _table(("Entry", "Tier", "Spread of its months", "Months", "The higher of its bars", *(f"True IC {true}" for true in TRUE_ICS), "Mean IC that reaches the bar", "True IC for an 80% chance"), rows)


def _power_in_the_sp400() -> str:
    one = _power("ALL", "sp400_at_5_percent")
    return _table(("Entry, tier B", "The higher of its bars at 5%", *(f"True IC {true}" for true in TRUE_ICS)), [("WS18-ALL", f"{one['bar']:.2f}", *(_two_ways(one, true) for true in TRUE_ICS))])


SIZE_HEADS = tuple(f"True IC {float(size):g}" for size in SIZE_WORDS)


def _left_alone(index: str) -> str:
    rows = [(f"WS18-{name}", f"{one['mean']:+.4f}", *(_between(*one[ALONE][way]) for way in WAYS), *(one["word"][ALONE][size] for size in SIZE_WORDS)) for name in _entries() for one in [_left(name, index)]]
    return _table((f"Each entry by itself, {INDEXES[index]}", "Mean IC", "By Student's t", "By the noise bar's width", "By blocks", *SIZE_HEADS), rows)


def _left_at_once(index: str) -> str:
    rows = [(f"WS18-{name}", _between(*one[AT_ONCE]["the_widest"]), *(one["word"][AT_ONCE][size] for size in SIZE_WORDS)) for name in _entries() for one in [_left(name, index)]]
    return _table((f"All three read at once, {INDEXES[index]}", "The widest of the three ways", *SIZE_HEADS), rows)


def _made_of() -> str:
    """How many of the combination's values rest on both entries. A name has a value where it has one of the two (its definition: a rank in half of the entries or more), so those with both are the two
    counts added, less the combination's."""
    rows = []
    for index, words in INDEXES.items():
        spend, cash, every = (_json(RUNS, f"features_match_{index}")["each"][f"WS18-{name}"]["with_a_value_in_both"] for name in _entries())
        rows.append((words, f"{every:,}", *(f"{count:,} ({100 * count / every:.1f}%)" for count in (spend + cash - every, every - cash, every - spend))))
    return _table(("Index", "Name-months with a value", "From both entries", "From WS18-RDM alone", "From WS18-OCFP alone"), rows)


def _by_year(index: str) -> str:
    held = _json(RUNS, f"values_only_{index}")["coverage"]
    rows = [(f"WS18-{name}", *(f"{held[f'WS18-{name}']['by_year'][year]:.1f}" for year in YEARS), f"{held[f'WS18-{name}']['of_all_members']:.1f}") for name in _entries()]
    return _table((f"{INDEXES[index]}, % of all member months", *YEARS[:-1], "2024, five months", "All"), rows)


def _by_sector() -> str:
    both = [_report("RDM", index)["coverage"]["by_sector"] for index in INDEXES]
    return _table(("The lab's sector", *(f"{words}: share with a value" for words in INDEXES.values())), [(sector, *(f"{one[sector]['pct']:.1f}%" for one in both)) for sector in both[0]])


def _tags() -> str:
    both = [_json(RUNS, f"values_only_{index}")["research_spending_by_tag_pct"] for index in INDEXES]
    return _table(("Tag", *INDEXES.values()), [(tag, *(f"{one[tag]:.1f}%" for one in both)) for tag in both[0]])


def _which_record() -> str:
    def cell(mean: float, t: float) -> str:
        return f"{mean:+.4f} (t {t:+.2f})"

    old = [_json(*REPORT_00)[index]["M_21d"]["baseline_total"]["valuation"]["raw"] for index in INDEXES]
    new = [_json(*BASELINE)["rule_2"]["tables"][f"{index} with_the_returns_too"]["figures"]["valuation"] for index in INDEXES]
    rows = [("Report 00", *(cell(one["mean"], one["t_stat"]) for one in old)),
            *((f"The lab's baseline of 28 Dec 2026, {which}", *(cell(one["mean_ic"][place], one["t"][place]) for one in new)) for place, which in enumerate(("without the ruled returns", "with the ruled returns")))]
    return _table(("The site's valuation factor, 2021 to 2026: mean rank IC, no verdict", *INDEXES.values()), rows)


def _judged(name: str) -> str:
    reports = [_report(name, index) for index in INDEXES]
    ones = [report["by_horizon"]["21"] for report in reports]
    judged, five = reports[0]["verdict_at_the_registered_tier"], ones[1]["ic"]["both_bars"]
    clause = _clause(reports[1]) + (f" (t {five['t']:+.2f}; bars {five['students_bar']:.2f} and {five['noise_bar']:.2f})" if judged["tier"] == "B" else "")

    def sign(row: dict) -> str:
        return f"{_printed(row['sign']['holds'], 'yes')} ({row['mean']:+.4f})"

    def apart(report: dict, hold: str) -> str:
        block = report["by_horizon"][hold]["ic"]["non_overlapping"]
        fixed, bars = block["by_offset"][block["fixed_offset"]], block["both_bars"]
        return f"t {fixed['t']:+.2f} on {fixed['n_dates']} dates; bars {bars['students_bar']:.2f} and {bars['noise_bar']:.2f}: {'clears both' if bars['clears_both'] else 'does not clear both'}"

    rows = [("Headline mean rank IC, 21 trading days", *(f"{one['ic']['mean']:+.4f} on {one['ic']['n_dates']} months" for one in ones)),
            (f"Verdict at tier {judged['tier']}, both bars at {100 * judged['level']:g}%", f"{judged['reads']} (t {judged['t']:+.2f}; bars {judged['students_bar']:.2f} and {judged['noise_bar']:.2f})",
             "none: the clause below"),
            ("The S&P 400's clause", "-", clause),
            ("Predicted sign in discovery", *(sign(one["by_split"]["discovery"]) for one in ones)),
            ("Predicted sign in validation", *(sign(one["by_split"]["validation"]) for one in ones)),
            (f"Incremental IC in the predicted direction ({QUARTER})", *(sign(one["incremental"]["ic"]) for one in ones)),
            *((f"{hold} trading days, dates whose holds do not overlap", *(apart(report, hold) for report in reports)) for hold in LONGER)]
    return _table(("Judged", *INDEXES.values()), rows)


def _not_judged(name: str) -> str:
    reports = [_report(name, index) for index in INDEXES]

    def row(label: str, printed) -> tuple:
        return (label, *(printed(report, report["by_horizon"]["21"]) for report in reports))

    def means(*blocks) -> str:
        return " / ".join(_printed(block["mean"], "+.4f") for block in blocks)

    rows = [row("Price-only mean rank IC", lambda r, one: f"{r['price_only_headline']['mean']:+.4f}"),
            row("Fifths, lowest to highest, over the index's mean, %", lambda r, one: " / ".join(f"{x:+.2f}" for x in one["quintiles"]["excess_by_group"])),
            row("Fifths rise in order", lambda r, one: _printed(one["quintiles"]["rises_group_by_group"], "yes")),
            row("Highest fifth less lowest, %", lambda r, one: f"{one['quintiles']['top_minus_bottom']:+.2f}"),
            row("Top fifth over the equal-weighted index / over SPY, %", lambda r, one: f"{one['top_quintile']['over_universe']:+.2f} / {_printed(one['top_quintile']['over_spy'], '+.2f')}"),
            row("Mean IC at 21 / 63 / 126 / 252 trading days", lambda r, one: " / ".join(_printed(r["ic_decay"][hold], "+.4f") for hold in ("21", "63", "126", "252"))),
            row("Top fifth replaced a month", lambda r, one: _printed(r["turnover"]["mean"], "share")),
            row("Cost drag a year", lambda r, one: f"{r['turnover']['cost_drag_pct_a_year']:.2f}% at {r['turnover']['cost_bps_per_side']:.0f} basis points a side"),
            row("Incremental IC measured on", lambda r, one: f"{one['incremental']['measured_on']['months']} months, {one['incremental']['measured_on']['name_months']} name-months"),
            row("Three-year blocks", lambda r, one: " / ".join(f"{years} {_printed(block['mean'], '+.4f')}" for years, block in one["by_three_year_block"].items())),
            row("Up markets / down markets", lambda r, one: means(one["by_market_direction"]["up"], one["by_market_direction"]["down"])),
            row("Sector-neutral / size-neutral", lambda r, one: means(one["sector_neutral"]["ic"], one["size_neutral"]["ic"])),
            row("Name-months with a value, of all members", lambda r, one: f"{r['coverage']['all']['pct']:.1f}%"),
            row("Known factors: alpha a hold, %", lambda r, one: f"{r['factor_exposure']['alpha']:+.2f} (t {r['factor_exposure']['t']['alpha']:+.2f})"),
            row(f"Known factors: {' / '.join(FACTORS)}", lambda r, one: " / ".join(f"{r['factor_exposure']['betas'][factor]:+.2f}" for factor in FACTORS))]
    return _table(("Figures, no verdict", *INDEXES.values()), rows)


def _own_power(name: str) -> str:
    chances = ", ".join(f"{_chance(_power(name)['by_formula'][true])} at {true}" for true in TRUE_ICS)
    return f"**What this test could see.** The chance that a true rank IC of that size clears both bars, by formula: {chances}."


def _own_interval(name: str) -> str:
    alone, at_once = ("; ".join(f"{_between(*_left(name, index)[level]['the_widest'])} in the {words}" for index, words in INDEXES.items()) for level in (ALONE, AT_ONCE))
    return (f"**What this result leaves possible.** The true rank ICs that the months are consistent with at 95%, at the widest of three ways: {alone}. With all three entries read at once: {at_once}.")


def _head(name: str) -> str:
    files = ", ".join(f"[{INDEXES[index]}](../workstreams/ws_18/results/WS18-{name}_{index}.json)" for index in INDEXES)
    return f"### WS18-{name}: {_entries()[name]['name']}\n\n**Definition** (registry). {_one_line(_entries()[name]['definition'])}\n\n**Reports.** {files}"


def _body(name: str) -> str:
    return f"{_judged(name)}\n\n{_own_power(name)}\n\n{_own_interval(name)}\n\n{_not_judged(name)}"


TABLES = {"hypotheses": _hypotheses, "promotion": _promotion, "power": _power_table, "power in the S&P 400": _power_in_the_sp400, "made of": _made_of,
          "by sector": _by_sector, "tags": _tags, "which record": _which_record,
          **{f"left possible, {words}": lambda index=index: _left_alone(index) for index, words in INDEXES.items()},
          **{f"left possible at once, {words}": lambda index=index: _left_at_once(index) for index, words in INDEXES.items()},
          **{f"coverage by year, {words}": lambda index=index: _by_year(index) for index, words in INDEXES.items()}}


# --- the words, filled ---------------------------------------------------------------------------------------

def _place(asked: str) -> str:
    kind, _, rest = asked.partition(":")
    if kind == "count":
        return str(COUNTS[rest]())
    if kind == "table":
        return TABLES[rest]()
    if kind in ("head", "body"):
        return {"head": _head, "body": _body}[kind](rest)
    if kind == "words":
        return _copied(rest)
    if kind == "paper":
        return _in_the_paper(rest)
    what, _, which = kind.partition(".")
    path, _, how = rest.partition("|")
    if what == "registry":
        return _shown(at(_entries()[which], path), how)
    if what in ("file", "review"):
        return _shown(at(_json(RUNS if what == "file" else REVIEW, which), path), how)
    return _shown(at(_report(what, which), path), how)


def fill(text: str) -> str:
    """The words with every place filled. An error, never a blank, where a file does not hold what is asked."""
    return PLACE.sub(lambda found: _place(found.group(1).strip()), text)


def typed_by_hand(text: str) -> list[str]:
    """Every figure of the words that is neither copied by the script nor one of NOT_A_FIGURE."""
    return re.findall(r"\S*\d\S*", NOT_A_FIGURE.sub(" ", PLACE.sub(" ", text)))


def rests_on_no_verdict(text: str) -> list[str]:
    """Every place in the words that points to a row of a report with no verdict."""
    out = []
    for found in PLACE.finditer(text):
        kind, _, rest = found.group(1).strip().partition(":")
        entry, _, index = kind.partition(".")
        path = rest.partition("|")[0]
        if index in INDEXES and not MAY_BE_CITED.fullmatch(path) and not (index == "sp400" and entry == "ALL" and OF_THE_CLAUSE.fullmatch(path)):
            out.append(f"{kind}:{path}")
    return out


def render() -> str:
    return fill(WORDS.read_text(encoding="utf-8"))


def main() -> None:
    words = WORDS.read_text(encoding="utf-8")
    wrong = typed_by_hand(words) + rests_on_no_verdict(words)
    if wrong:
        raise SystemExit(f"Nothing written. In the words, typed by hand or resting on a row with no verdict: {wrong}")
    REPORT.write_text(render(), encoding="utf-8", newline="\n")
    print(REPORT.relative_to(ROOT).as_posix(), "written:", len(PLACE.findall(words)), "places filled")


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
