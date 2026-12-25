"""Writes WS-02's findings report, research/findings/ws_02.md, from the words of findings_words.md and the figures of the result files (PROGRAM.md Section 8:
"every figure is copied from the harness's report for its entry ... none is worked out by hand"). It reads committed files only: no price, no return, no
database, no call. Nothing is run again. The pattern is WS-06's (research/workstreams/ws_06/findings.py), whose plain helpers it uses.

    (from the working copy's top) python -m research.workstreams.ws_02.findings

THE WORDS hold no figure. Where one belongs they hold its place, {{...}}, which names the exact path of the figure in its file:

    {{NOA.sp500:by_horizon/21/ic/mean|+.4f}}      results/WS02-NOA_sp500.json, that path, printed so
    {{file.power:each/WS02-NOA/sp500/bar|.2f}}    another result file of this workstream, results/power.json
    {{review.loose_ends_sp500:<path>|,.0f}}       a result file of the check before the first run, or of the red team's review, research/reviews/ws_02/results/
    {{registry.NOA:definition}}                   the entry's field in research/registry/ws_02.yaml
    {{words:<file>|<text>}}                       a text copied from one of TEXTS: an error if the file does not hold it
    {{count:<name>}}                              counted here (COUNTS)
    {{table:<name>}}                              a table made here (TABLES)
    {{head:<entry>}}, {{body:<entry>}}            an entry's heading, definition and links; its tables, with its own power

How a figure is printed: Python's own formats, or "yes" and "pct" (already in %, one decimal). A chance is given to a tenth of a %: the words "almost surely seen"
turn on 95%, and a whole % would hide on which side of it a chance is.

TWO QUESTIONS ARE KEPT APART (the review's issue 1). What a test could see is power, from power.json: its word "ruled out" is printed as "almost surely seen", and
the file is as it was. What a result leaves possible is the review's intervals, from left_possible.json, each entry by itself at 95% and all eight read at once. The
review saved a word for each size at 95% alone; for all eight at once the word is made here by the review's own function, `word_for`, from its own intervals.

`typed_by_hand` lists every figure of the words that is none of these. `rests_on_no_verdict` lists every place in them that points to a row of a report with no
verdict: such rows are in the tables, marked, and no sentence rests on one (PROGRAM.md Section 6.4). tests/research/ws_02/test_findings.py holds the report to all
of it, and reads the tables back by paths of its own."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

import yaml

from research.reviews.ws_02.left_possible import EDGE, INSIDE, OUTSIDE, word_for
from research.workstreams.ws_06.findings import PLACE, _line, _one_line, _printed, _table, at

ROOT = Path(__file__).resolve().parents[3]
REPORT = ROOT / "research" / "findings" / "ws_02.md"
WORDS = Path(__file__).with_name("findings_words.md")
RUNS = "research/workstreams/ws_02/results"                                  # read from, never written to
REVIEW = "research/reviews/ws_02/results"                                    # the check before the first run, and the review: read from, never written to
TEXTS = {"reopened": "research/workstreams/ws_02/literature/ws-02-papers-reopened.md", "notes": "research/workstreams/ws_02/literature/ws-02-additions.md",
         "candidates": "research/workstreams/ws_02/CANDIDATES.md", "owes": "research/workstreams/ws_02/FINDINGS_OWES.md", "log": "research/workstreams/ws_02/LOG.md",
         "design": "research/plans/combination-entry-design.md", "check": "research/reviews/ws_02/pre_run_check.md", "filed": "research/reports/02b-filed-figures.md"}
INDEXES = {"sp500": "S&P 500", "sp400": "S&P 400"}
LONGER = ("63", "126")                                                       # the longer holds that get a verdict, on the fixed offset
FACTORS = ("Mkt-RF", "SMB", "HML", "RMW", "CMA", "Mom")
YEARS = tuple(str(year) for year in range(2016, 2025))
TRUE_ICS = ("0.01", "0.02", "0.03", "0.05")
ALL = "ALL"
SEEN = {"almost surely seen": "ruled out", "mostly missed": "mostly missed", "neither": "neither"}      # the report's words for power, and power.json's
SIZES = ("0.0", *TRUE_ICS)
ALONE, AT_ONCE = "95%", "all eight at once"                                  # the review's two readings: each entry by itself, and all eight together
THREE_WAYS = ("by_students_t", "by_the_noise_bars_width", "by_blocks")
LEFT_OUT = ("Energy", "Telecom / Media", "Utilities")                        # the sectors that WS02-GPA and WS02-DGPA mostly leave out
QUARTER = "the controls skip the fourth quarter on about 84% of name-dates, and these figures do not"

# The figures that are names, dates, the protocol's own settings or what a question supposes ("a true rank IC of 0.03"), not results: all that the words
# may hold typed.
NOT_A_FIGURE = re.compile("|".join((
    r"https?://\S+", r"\b10\.\d{4,}/[^\s|)]+", r"S&P (500|400)", r"\bRussell [12]000\b", r"WS-?\d\d(-[A-Z0-9]+)?", r"`[^`\s]+`",
    r"\bSections? \d(\.\d)?", r"\b\d{1,2} Dec 2026\b", r"\((19|20)\d\d\)", r"\b(October 2018|September 2023)\b", r"\breport 02b\b", r"\btrue rank IC of 0\.0[1235]\b", r"\b95% or more\b", r"\bat 95%", r"\bunder 50%",
    r"\b21 trading days\b", r"\b63 and 126 trading days\b", r"\bat (5|0\.5)%", r"\b6000 to 6999\b", r"\babout 84% of name-dates\b", r"^#{1,6} ")), re.MULTILINE)

# The rows a sentence may rest on: those with a verdict or judged by their sign (PROGRAM.md Section 6.4), and what is not a row of returns at all.
MAY_BE_CITED = re.compile("|".join((
    r"verdict_at_the_registered_tier/.+", r"the_sp400s_clause/.+", r"by_horizon/21/ic/(mean|n_dates)",
    r"by_horizon/21/by_split/(discovery|validation)/(mean|sign/holds)", r"by_horizon/21/incremental/ic/(mean|sign/holds)",
    r"by_horizon/21/incremental/(measured_on|the_headline_is_measured_on)/.+", r"by_horizon/(63|126)/ic/non_overlapping/(both_bars/.+|by_offset/0/.+)", r"fdr_input/p",
    r"registered/.+", r"months/.+", r"coverage/.+", r"names_the_door_refused/.+", r"membership_table/.+", r"the_labs_tables/.+", r"factor_exposure/source/.+")))
# A tier B entry's clause in the S&P 400 is held to both bars at 5%: its t and those bars are the clause's own.
OF_THE_CLAUSE = re.compile(r"by_horizon/21/ic/both_bars/(t|students_bar|noise_bar)")
TIER_B = ("CFOA", "DGPA", ALL)


# --- reading ---------------------------------------------------------------------------------------------

@lru_cache(maxsize=None)
def _json(folder: str, name: str) -> dict:
    return json.loads((ROOT / folder / f"{name}.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _entries() -> dict[str, dict]:
    listed = yaml.safe_load((ROOT / "research" / "registry" / "ws_02.yaml").read_text(encoding="utf-8"))["questions"]
    return {entry["id"].removeprefix("WS02-"): entry for entry in listed}


def _members() -> list[str]:
    return [name for name in _entries() if name != ALL]


def _report(entry: str, index: str) -> dict:
    return _json(RUNS, f"WS02-{entry}_{index}")


def _power(entry: str, index: str = "sp500") -> dict:
    return _json(RUNS, "power")["each"][f"WS02-{entry}"][index]


def _covered(index: str, side: str = "after") -> dict:
    return _json(RUNS, f"coverage_change_{index}")["coverage"][side]


def _chance(value: float) -> str:
    """A chance to a tenth of a %. None is ever printed as certain."""
    return "over 99.9%" if value >= 0.9995 else f"{100 * value:.1f}%"


def _shown(value, how: str) -> str:
    return f"{value:.1f}%" if how == "pct" else _printed(value, how)


def _copied(asked: str) -> str:
    name, _, text = asked.partition("|")
    if _one_line(text) not in _one_line((ROOT / TEXTS[name]).read_text(encoding="utf-8")):
        raise ValueError(f"{_one_line(text)!r} is not in {TEXTS[name]}")
    return _one_line(text)


# --- counted over all the reports --------------------------------------------------------------------------

def _all() -> list[tuple[str, str, dict]]:
    return [(entry, index, _report(entry, index)) for entry in _entries() for index in INDEXES]


def _headlines() -> list[tuple[str, dict]]:
    return [(entry, _report(entry, "sp500")["verdict_at_the_registered_tier"]) for entry in _entries()]


def _longer() -> list[tuple[str, str, str, dict]]:
    return [(entry, index, hold, report["by_horizon"][hold]["ic"]["non_overlapping"]) for entry, index, report in _all() for hold in LONGER]


def _that_clear() -> list[tuple[str, str, str, dict]]:
    return [one for one in _longer() if one[3]["both_bars"]["clears_both"]]


def _by_chance(bars: dict) -> float:
    """The share of the row's own noise features that clear both of its bars: those beyond the higher of the two."""
    return min(bars["share_of_noise_beyond"], bars["share_of_noise_beyond_the_students_bar"])


def _best() -> tuple[str, dict]:
    return max(_headlines(), key=lambda one: one[1]["t"])


def _smallest_p() -> str:
    return min(_entries(), key=lambda entry: _report(entry, "sp500")["fdr_input"]["p"])


def _chances(true_ic: str, way: str, tier: str | None = None) -> list[float]:
    return [_power(name)[way][true_ic] for name, entry in _entries().items() if tier in (None, entry["tier"])]


def _range(true_ic: str, tier: str | None = None) -> str:
    """From the lowest of the entries to the highest, by the formula."""
    each = _chances(true_ic, "by_formula", tier)
    return f"{_chance(min(each))} to {_chance(max(each))}"


def _with_the_word(true_ic: str, word: str) -> list[str]:
    return [f"WS02-{name}" for name in _entries() if _power(name)["word"][true_ic] == SEEN[word]]


def _three(entry: str, index: str, level: str) -> list[list[float]]:
    """The review's three intervals of true rank ICs that an entry's months are consistent with."""
    one = _json(REVIEW, "left_possible")["each"][f"WS02-{entry}"][index][level]
    return [one[way] for way in THREE_WAYS]


def _left(entry: str, index: str, size: str, level: str) -> str:
    """"outside" all three intervals, "inside" all three, or "at the edge": the review's saved word, or its own function on its own intervals."""
    if level == ALONE:
        return _json(REVIEW, "left_possible")["each"][f"WS02-{entry}"][index]["word"][size]
    return word_for(float(size), _three(entry, index, level))


def _that_are(word: str, size: str, index: str, level: str) -> list[str]:
    return [f"WS02-{name}" for name in _entries() if _left(name, index, size, level) == word]


def _expected(word: str, index: str, level: str) -> list[str]:
    """The entries whose own registered rough size is so placed."""
    return [f"WS02-{name}" for name, entry in _entries().items() if _left(name, index, str(entry["rough_size"]), level) == word]


def _between(low: float, high: float) -> str:
    return f"{low:+.4f} to {high:+.4f}"


def _widest(entry: str, index: str, level: str) -> str:
    three = _three(entry, index, level)
    return _between(min(low for low, _ in three), max(high for _, high in three))


def _no_value(index: str) -> dict:
    return _json(REVIEW, f"values_again_{index}")["who_has_no_value"]


def _left_out_hold(index: str) -> str:
    """The share of the member months, not financial, that the sectors of LEFT_OUT hold."""
    sectors = _no_value(index)["WS02-GPA"]["by_sector"]
    return f"{100 * sum(sectors[name]['member_months'] for name in LEFT_OUT) / sum(one['member_months'] for one in sectors.values()):.1f}%"


def _widest_size_gap(index: str) -> str:
    return f"{max(abs(one['by_size']['largest_fifth_less_smallest_points']) for one in _no_value(index).values()):.1f}"


def _in_one_version_only(index: str) -> str:
    """The name-months of the seven with a value in the features or in the second version, and not in both."""
    each = _json(REVIEW, f"compare_{index}")["each"]
    return f"{sum(each[f'WS02-{name}']['name_months'][side] for name in _members() for side in ('only_mine', 'only_theirs')):,}"


def _listed(names: list[str]) -> str:
    return "none" if not names else names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"


def _lost(index: str, entry: str, what: str):
    return _json(RUNS, f"coverage_change_{index}")["what_took_the_lost_values"][entry][what]


def _positive_members(index: str) -> list[str]:
    return [name for name in _members() if _report(name, index)["by_horizon"]["21"]["ic"]["mean"] > 0]


def _in_both() -> str:
    """The members on the predicted side, where they are the same ones in both indexes: an error where they are not."""
    if _positive_members("sp500") != _positive_members("sp400"):
        raise ValueError("the members on the predicted side are not the same in the two indexes")
    return _listed([f"WS02-{name}" for name in _positive_members("sp500")])


def _too_low_name_months() -> int:
    return sum(row[-1] for row in _low_ranks())


COUNTS = {
    "entries": lambda: len(_entries()),
    "members": lambda: len(_members()),
    "tier A": lambda: sum(entry["tier"] == "A" for entry in _entries().values()),
    "tier B": lambda: sum(entry["tier"] == "B" for entry in _entries().values()),
    "reports": lambda: len(_all()),
    "stamped": lambda: sum(report["stamp"] is not None for _, _, report in _all()),
    "headlines that clear": lambda: sum(judged["clears_both"] for _, judged in _headlines()),
    "largest predicted t": lambda: f"{_best()[1]['t']:+.2f}",
    "largest predicted t's entry": lambda: f"WS02-{_best()[0]}",
    "its lower bar": lambda: f"{min(_best()[1]['students_bar'], _best()[1]['noise_bar']):.2f}",
    "its higher bar": lambda: f"{max(_best()[1]['students_bar'], _best()[1]['noise_bar']):.2f}",
    "longer rows": lambda: len(_longer()),
    "longer rows that clear": lambda: len(_that_clear()),
    "of them on the side not predicted": lambda: sum(apart["by_offset"][0]["mean"] < 0 for *_, apart in _that_clear()),
    "of them on the predicted side": lambda: sum(apart["by_offset"][0]["mean"] > 0 for *_, apart in _that_clear()),
    "longer rows that clear by chance": lambda: f"{sum(_by_chance(apart['both_bars']) for *_, apart in _longer()):.1f}",
    "every sign in the S&P 500": lambda: _listed([f"WS02-{name}" for name in _entries() if all(_signs(_report(name, "sp500")))]),
    "on the predicted side in the S&P 400": lambda: sum(_report(name, "sp400")["the_sp400s_clause"]["on_the_predicted_side"] for name in _entries()),
    "smallest p": lambda: f"{_report(_smallest_p(), 'sp500')['fdr_input']['p']:.4f}",
    "smallest p's entry": lambda: f"WS02-{_smallest_p()}",
    "members on the predicted side in the S&P 500": lambda: len(_positive_members("sp500")),
    "members on the predicted side in the S&P 400": lambda: len(_positive_members("sp400")),
    "their names in both": _in_both,
    "name-months of the lowest ranks": _too_low_name_months,
    **{f"last year's figures read, {index}": lambda index=index: f"{sum(_json(REVIEW, f'what_is_read_{index}')['a_year_before']['days_apart'].values()):,}" for index in INDEXES},
    **{f"chance at {true_ic}": lambda true_ic=true_ic: _range(true_ic) for true_ic in TRUE_ICS},
    **{f"chance at {true_ic}, tier {tier}": lambda true_ic=true_ic, tier=tier: _range(true_ic, tier) for true_ic in TRUE_ICS for tier in "AB"},
    **{f"{word} at {true_ic}": lambda true_ic=true_ic, word=word: _listed(_with_the_word(true_ic, word)) for true_ic in TRUE_ICS for word in SEEN},
    **{f"how many {word} at {true_ic}": lambda true_ic=true_ic, word=word: len(_with_the_word(true_ic, word)) for true_ic in TRUE_ICS for word in SEEN},
    # what the results leave possible: "outside at 0.03, sp500", or with ", at once" for all eight read together
    **{f"{many}{word} at {size}, {index}{once}": lambda size=size, index=index, word=word, level=level, show=show: show(_that_are(word, size, index, level))
       for size in SIZES for index in INDEXES for word in (OUTSIDE, INSIDE, EDGE) for once, level in (("", ALONE), (", at once", AT_ONCE))
       for many, show in (("", _listed), ("how many ", len))},
    **{f"{many}the size expected {word}, {index}{once}": lambda index=index, word=word, level=level, show=show: show(_expected(word, index, level))
       for index in INDEXES for word in (OUTSIDE, INSIDE, EDGE) for once, level in (("", ALONE), (", at once", AT_ONCE)) for many, show in (("", _listed), ("how many ", len))},
    **{f"interval of {name}, {index}{once}": lambda name=name, index=index, level=level: _widest(name, index, level)
       for name in ("NOA", "DGPA") for index in INDEXES for once, level in (("", ALONE), (", at once", AT_ONCE))},
    **{f"the sectors mostly left out hold, {index}": lambda index=index: _left_out_hold(index) for index in INDEXES},
    **{f"widest size gap, {index}": lambda index=index: _widest_size_gap(index) for index in INDEXES},
    **{f"in one version only, {index}": lambda index=index: _in_one_version_only(index) for index in INDEXES},
}


# --- tables ------------------------------------------------------------------------------------------------

def _signs(report: dict) -> tuple[bool, bool, bool]:
    one = report["by_horizon"]["21"]
    return one["by_split"]["discovery"]["sign"]["holds"], one["by_split"]["validation"]["sign"]["holds"], one["incremental"]["ic"]["sign"]["holds"]


def _clause(report: dict) -> str:
    """The harness's clause. It asks the bars of the size of t and not of its side, so a "yes" on the side that was not predicted says so."""
    clause = report["the_sp400s_clause"]
    more = ""
    if clause["tier"] == "B":
        clears = clause["clears_both_at_5_percent"]
        more = f"; clears both bars at 5%: {_printed(clears, 'yes')}" + (", on the side that was not predicted" if clears and not clause["on_the_predicted_side"] else "")
    return f"on the predicted side: {_printed(clause['on_the_predicted_side'], 'yes')}{more}"


def _hypotheses() -> str:
    rows = []
    for name, entry in _entries().items():
        first, second = _report(name, "sp500"), _report(name, "sp400")
        one, judged = first["by_horizon"]["21"], first["verdict_at_the_registered_tier"]
        beyond = one["incremental"]["ic"]
        rows.append((entry["id"], entry["name"], f"{first['registered']['predicted_sign']:+d}", judged["tier"], f"{one['ic']['mean']:+.4f}", f"{judged['t']:+.2f}",
                     f"{judged['students_bar']:.2f}", f"{judged['noise_bar']:.2f}", judged["reads"], f"{first['price_only_headline']['mean']:+.4f}",
                     f"{second['by_horizon']['21']['ic']['mean']:+.4f}", _clause(second), f"{beyond['mean']:+.4f} ({beyond['t']:+.2f})",
                     f"{one['sector_neutral']['ic']['mean']:+.4f}"))
    return _table(("ID", "Hypothesis", "Pred. sign", "Tier", "S&P 500: mean rank IC, 21 trading days", "t", "Student's bar", "Noise bar", "Verdict at the tier",
                   "Price-only mean rank IC", "S&P 400: mean rank IC, 21 trading days", "The S&P 400's clause", "Incremental IC (t)", "Sector-neutral IC"), rows)


def _promotion() -> str:
    rows = []
    for name in _entries():
        first, second = _report(name, "sp500"), _report(name, "sp400")
        rows.append((f"WS02-{name}", first["verdict_at_the_registered_tier"]["reads"], *(_printed(holds, "yes") for holds in _signs(first)), _clause(second),
                     f"{first['fdr_input']['p']:.4f}"))
    return _table(("Entry", "S&P 500 headline, both bars at the tier", "Predicted sign, discovery", "Predicted sign, validation", "Incremental IC in the predicted direction",
                   "The S&P 400's clause", "The FDR step's input, p"), rows)


def _longer_that_clear() -> str:
    rows = [(f"WS02-{entry}", INDEXES[index], hold, f"{apart['both_bars']['t']:+.2f}", apart["by_offset"][0]["n_dates"], f"{apart['both_bars']['students_bar']:.2f}",
             f"{apart['both_bars']['noise_bar']:.2f}", "predicted" if apart["by_offset"][0]["mean"] > 0 else "not predicted",
             f"{100 * apart['both_bars']['share_of_noise_beyond_the_t']:.1f}%") for entry, index, hold, apart in _that_clear()]
    return _table(("Entry", "Index", "Hold, trading days", "t", "Dates", "Student's bar at 5%", "Noise bar at 5%", "Side", "Noise features with a t as large, either side"), rows)


def _two_ways(one: dict, true_ic: str) -> str:
    return f"{_chance(one['by_formula'][true_ic])} / {_chance(one['by_recorded_months'][true_ic])}"


def _power_table() -> str:
    rows = [(f"WS02-{name}", entry["tier"], f"{_power(name)['bar']:.2f}", *(_two_ways(_power(name), true) for true in TRUE_ICS),
             f"{_power(name)['mean_ic_at_which_t_is_the_bar']:.3f}", f"{_power(name)['true_ic_for_a_chance_of']['80%']:.3f}") for name, entry in _entries().items()]
    return _table(("Entry", "Tier", "The higher of its bars", *(f"True IC {true}" for true in TRUE_ICS), "Mean IC that reaches the bar", "True IC for an 80% chance"), rows)


def _power_in_the_sp400() -> str:
    rows = []
    for name in TIER_B:
        one = _power(name, "sp400_at_5_percent")
        rows.append((f"WS02-{name}", f"{one['bar']:.2f}", *(_two_ways(one, true) for true in TRUE_ICS)))
    return _table(("Entry, tier B", "The higher of its bars at 5%", *(f"True IC {true}" for true in TRUE_ICS)), rows)


SIZE_HEADS = tuple(f"True IC {float(size):g}" for size in SIZES)


def _left_alone(index: str) -> str:
    rows = []
    for name in _entries():
        mean = _report(name, index)["by_horizon"]["21"]["ic"]["mean"]
        rows.append((f"WS02-{name}", f"{mean:+.4f}", *(_between(*one) for one in _three(name, index, ALONE)), *(_left(name, index, size, ALONE) for size in SIZES)))
    return _table((f"Each entry by itself, {INDEXES[index]}", "Mean IC", "By Student's t", "By the noise bar's width", "By blocks", *SIZE_HEADS), rows)


def _left_at_once(index: str) -> str:
    rows = [(f"WS02-{name}", _widest(name, index, AT_ONCE), *(_left(name, index, size, AT_ONCE) for size in SIZES)) for name in _entries()]
    return _table((f"All eight read at once, {INDEXES[index]}", "The widest of the three ways", *SIZE_HEADS), rows)


def _who_has_no_value() -> str:
    """The share with a value, in %, of the member months that are not financial; and the sectors the review counts as far from it: 20 points or more."""
    rows = []
    for name in _entries():
        for index, words in INDEXES.items():
            one = _no_value(index)[f"WS02-{name}"]
            fifths, far = one["by_size"]["share_with_a_value_by_fifth_smallest_first"], one["words"]["sectors_far_from_the_entrys_share"]
            fewer, more = (", ".join(f"{sector} {pct:.1f}" for sector, pct in far.items() if (pct < one["pct"]) == below) or "none" for below in (True, False))
            rows.append((f"WS02-{name}", words, f"{one['pct']:.1f}", f"{fifths['1']:.1f}", f"{fifths['5']:.1f}", fewer, more))
    return _table(("Entry", "Index", "Share with a value, %", "Smallest fifth", "Largest fifth", "Sectors far below", "Sectors far above"), rows)


def _member_signs() -> str:
    rows = []
    for name in (*_members(), ALL):
        cells = []
        for index in INDEXES:
            mean = _report(name, index)["by_horizon"]["21"]["ic"]["mean"]
            cells.append(f"{'predicted' if mean > 0 else 'not predicted'} ({mean:+.4f})")
        rows.append((f"WS02-{name}", *cells, _report(name, "sp500")["verdict_at_the_registered_tier"]["reads"]))
    return _table(("Entry", "Side of the headline, S&P 500", "Side of the headline, S&P 400", "Verdict"), rows)


def _coverage() -> str:
    """Both sides of the tables made again on 24 Dec 2026: the shares are of the member months that are not financial companies."""
    rows = []
    for name in _entries():
        cells = []
        for pick in (lambda one: f"{one['name_months']}", lambda one: f"{one['of_those_not_financial']:.1f}%"):
            for side in ("before", "after"):
                cells.append(" / ".join(pick(_covered(index, side)["each"][f"WS02-{name}"]) for index in INDEXES))
        cells.append(" / ".join(f"{_covered(index)['each'][f'WS02-{name}']['of_all_members']:.1f}%" for index in INDEXES))
        cells.append(" / ".join(str(_covered(index)["each"][f"WS02-{name}"]["names_in_the_middle_month"]) for index in INDEXES))
        rows.append((f"WS02-{name}", *cells))
    return _table(("Entry", "Name-months before", "Name-months, as run", "Share before", "Share, as run", "Share of all members, as run", "Names in the middle month, as run"), rows)


def _by_year(index: str) -> str:
    rows = []
    for name in _entries():
        cells = []
        for year in YEARS:
            after, before = (_covered(index, side)["each"][f"WS02-{name}"]["by_year"][year]["of_those_not_financial"] for side in ("after", "before"))
            cells.append(f"{after:.1f} ({before:.1f})")
        rows.append((f"WS02-{name}", *cells))
    return _table((f"{INDEXES[index]}, %", *YEARS[:-1], "2024, five months"), rows)


def _what_took_them() -> str:
    """For each line that was read as zero and no longer may be: how many values lost it, and what holds the zero back."""
    rules = ("1 a tag that names the line", "2 last year's balance", "3 an interest cost", "4 the second kind alone")
    rows = []
    for entry, lines in (("WS02-NOA", ("long_term_debt", "short_term_investments", "minority_interest")),
                         ("WS02-ACCR", ("short_term_borrowings", "debt_due_in_a_year", "short_term_investments"))):
        for line in lines:
            found = [_lost(index, entry, "lines")[line] for index in INDEXES]
            other = [sum(one["by_rule"].values()) - one["by_rule"].get("held back", 0) for one in found]
            rows.append((f"{entry}, {line}", " / ".join(str(one["values"]) for one in found),
                         *(" / ".join(str(one["held_back_each_once"].get(rule, 0)) for one in found) for rule in rules), " / ".join(map(str, other))))
    return _table(("Entry and line", "Values that lost it", "A tag that names the line", "Last year's balance", "Interest cost", "A total, or another part, alone",
                   "Not a zero: a year before filed again, or whose filings"), rows)


def _low_ranks() -> list[tuple]:
    """The names whose assets a year before are a new holding company's own: under 50 million dollars. The other values over 5 in size are on assets of
    hundreds of millions or more."""
    rows = []
    for index in INDEXES:
        for name, one in _json(REVIEW, f"loose_ends_{index}")["very_large_values"]["WS02-NOA"]["names"].items():
            if max(one["assets_it_was_divided_by"]) < 50e6:
                first, last, months = one["months"]
                values = list(dict.fromkeys(f"{one[end]:,.0f}" for end in ("highest", "lowest")))      # once, where the two are one
                rows.append((name, INDEXES[index], f"{first} to {last}", " and ".join(f"{assets:,.0f}" for assets in one["assets_it_was_divided_by"]), " to ".join(values), months))
    return rows


def _low_ranks_table() -> str:
    return _table(("Name", "Index", "Between", "Assets a year before, dollars", "WS02-NOA", "Months"), _low_ranks())


def _tags() -> str:
    held = {index: _json(RUNS, f"tag_share_{index}") for index in INDEXES}
    every = sorted({tag for one in held.values() for tag in one["share_of_the_figures_by_tag"]}, key=lambda tag: -held["sp500"]["share_of_the_figures_by_tag"].get(tag, 0.0))
    return _table(("Tag", *INDEXES.values()), [(tag, *(f"{one['share_of_the_figures_by_tag'].get(tag, 0.0):.1f}%" for one in held.values())) for tag in every])


def _judged(name: str) -> str:
    reports = [_report(name, index) for index in INDEXES]
    ones = [report["by_horizon"]["21"] for report in reports]
    judged = reports[0]["verdict_at_the_registered_tier"]
    five = ones[1]["ic"]["both_bars"]
    clause = _clause(reports[1]) + (f" (t {five['t']:+.2f}; bars {five['students_bar']:.2f} and {five['noise_bar']:.2f})" if judged["tier"] == "B" else "")

    def sign(row: dict) -> str:
        return f"{_printed(row['sign']['holds'], 'yes')} ({row['mean']:+.4f})"

    def apart(report: dict, hold: str) -> str:
        block = report["by_horizon"][hold]["ic"]["non_overlapping"]
        fixed, bars = block["by_offset"][block["fixed_offset"]], block["both_bars"]
        reads = f"clears both, on the side that was {'predicted' if fixed['mean'] > 0 else 'not predicted'}" if bars["clears_both"] else "does not clear both"
        return f"t {fixed['t']:+.2f} on {fixed['n_dates']} dates; bars {bars['students_bar']:.2f} and {bars['noise_bar']:.2f}: {reads}"

    rows = [("Headline mean rank IC, 21 trading days", *(f"{one['ic']['mean']:+.4f} on {one['ic']['n_dates']} months" for one in ones)),
            (f"Verdict at tier {judged['tier']}, both bars at {100 * judged['level']:g}%",
             f"{judged['reads']} (t {judged['t']:+.2f}; bars {judged['students_bar']:.2f} and {judged['noise_bar']:.2f})", "none: the clause below"),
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
            row("Top fifth over the equal-weighted index / over SPY, %",
                lambda r, one: f"{one['top_quintile']['over_universe']:+.2f} / {_printed(one['top_quintile']['over_spy'], '+.2f')}"),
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
    one = _power(name)
    chances = ", ".join(f"{_chance(one['by_formula'][true])} at {true}" for true in TRUE_ICS)
    return f"**What this test could see.** The chance that a true rank IC of that size clears both bars, by formula: {chances}."


def _own_interval(name: str) -> str:
    alone, at_once = ("; ".join(f"{_widest(name, index, level)} in the {words}" for index, words in INDEXES.items()) for level in (ALONE, AT_ONCE))
    return (f"**What this result leaves possible.** The true rank ICs that the months are consistent with at 95%, at the widest of three ways: {alone}. "
            f"With all eight entries read at once: {at_once}.")


def _head(name: str) -> str:
    entry = _entries()[name]
    files = ", ".join(f"[{INDEXES[index]}](../workstreams/ws_02/results/WS02-{name}_{index}.json)" for index in INDEXES)
    return (f"### WS02-{name}: {entry['name']}\n\n**Definition** (registry). {_one_line(entry['definition'])}\n\n"
            f"**Reports.** {files}")


def _body(name: str) -> str:
    return f"{_judged(name)}\n\n{_own_power(name)}\n\n{_own_interval(name)}\n\n{_not_judged(name)}"


TABLES = {"hypotheses": _hypotheses, "promotion": _promotion, "longer holds that clear": _longer_that_clear, "power": _power_table,
          "power in the S&P 400": _power_in_the_sp400, "member signs": _member_signs, "coverage": _coverage, "coverage by year, S&P 500": lambda: _by_year("sp500"),
          **{f"left possible, {words}": lambda index=index: _left_alone(index) for index, words in INDEXES.items()},
          **{f"left possible at once, {words}": lambda index=index: _left_at_once(index) for index, words in INDEXES.items()}, "who has no value": _who_has_no_value,
          "coverage by year, S&P 400": lambda: _by_year("sp400"), "what took the lost values": _what_took_them, "lowest ranks": _low_ranks_table, "tags": _tags}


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
        if index in INDEXES and not MAY_BE_CITED.fullmatch(path) and not (index == "sp400" and entry in TIER_B and OF_THE_CLAUSE.fullmatch(path)):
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
