"""Writes WS-06's findings report, research/findings/ws_06.md, from the words of findings_words.md and the figures of the
result files (PROGRAM.md Section 8: "every figure is copied from the harness's report for its entry ... none is worked out by
hand"). It reads committed files only: no price, no return, no database, no call. Nothing is run again.

    (from the working copy's top) python -m research.workstreams.ws_06.findings

THE WORDS hold no figure. Where one belongs they hold its place, {{...}}, which names the exact path of the figure in its file:

    {{REV1M.sp500:by_horizon/21/ic/mean|+.4f}}   results/WS06-REV1M_sp500.json, that path, printed so
    {{shapes.sp500:alike/RSI/REV1M|+.2f}}        results/candidate_shapes_sp500.json (no return is in it)
    {{unjudged.SEASON.sp400:<path>|+.2f}}        as the first, for a row with no verdict: only in a line that says "no verdict"
    {{registry.REV1M:definition}}                the entry's field in research/registry/ws_06.yaml
    {{review.steady_ties_sp500:<path>|.3f}}      a result file of the red team's review, research/reviews/ws_06/results/
    {{power:<field>|<tier or all>|lowest|.3f}}   the lowest (or highest) of the entries' own figures in the review's
                                                 power_check.json; printed as "entry", whose it is
    {{paper:<row>|<column>}}                     a cell of the first table of research/literature/ws-06-additions.md
    {{words:<file>|<text>}}                      a text copied from one of TEXTS: an error if the file does not hold it
    {{count:<name>}}                             counted here, over all the reports (COUNTS)
    {{table:<name>}}, {{entry:<name>}}           a table made here (TABLES); an entry's two tables

`typed_by_hand` lists every figure of the words that is none of these. `rests_on_no_verdict` lists every place in them that
points to a row with no verdict: such rows are in the tables, marked, and no sentence rests on one (PROGRAM.md Section 6.4).
tests/research/ws_06/test_findings.py holds the report to all of it, and reads the tables back by paths of its own.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
REPORT = ROOT / "research" / "findings" / "ws_06.md"
WORDS = Path(__file__).with_name("findings_words.md")
RUNS = "research/workstreams/ws_06/results"                                  # read from, never written to
REVIEW = "research/reviews/ws_06/results"                                    # the red team's: read from, never written to
TEXTS = {"notes": "research/literature/ws-06-additions.md", "price": "research/literature/ws-06-price.md",
         "reopened": "research/workstreams/ws_06/literature/ws-06-papers-reopened.md",
         "candidates": "research/workstreams/ws_06/CANDIDATES.md", "program": "research/PROGRAM.md"}
INDEXES = {"sp500": "S&P 500", "sp400": "S&P 400"}
LONGER = ("63", "126")                                                       # the longer holds that get a verdict, on the fixed offset
FACTORS = ("Mkt-RF", "SMB", "HML", "RMW", "CMA", "Mom")
PLACE = re.compile(r"\{\{(.+?)\}\}", re.DOTALL)

# The figures that are names, dates, the protocol's own settings or what a question supposes ("if the true rank IC were
# 0.03"), not results: all that the words may hold typed.
NOT_A_FIGURE = re.compile("|".join((
    r"https?://\S+", r"\b10\.\d{4,}/[^\s|)]+",                               # an address, a DOI
    r"S&P (500|400)", r"WS-?\d\d(-[A-Z0-9]+)?", r"\b(REV1M|HIGH52)\b", r"\bw20591\b", r"`[^`\s]+`",
    r"\bSections? \d(\.\d)?", r"\b\d{1,2} Dec 2026\b", r"\((19|20)\d\d\)", r"\bMarch 2016\b", r"\b2018 draft\b", r"\bOctober 2018\b", r"\b2011 staff report\b",
    r"\btrue rank IC (were|of) 0\.0[35]\b", r"\b80% chance\b", r"\b[Aa] t of 2\b(?!\.\d)",
    r"\b21 trading days\b", r"\b63 (and|or) 126 trading days\b", r"\bat (5|0\.5)%", r"\b(50|200|14|20)-day\b", r"\b52-[Ww]eek\b", r"\b12-1 month\b",
    r"^#{1,6} ")), re.MULTILINE)

# The rows a sentence may rest on: those with a verdict or judged by their sign (PROGRAM.md Section 6.4), and what is not a
# row of returns at all (months, coverage, ties, names, the run's own marks).
MAY_BE_CITED = re.compile("|".join((
    r"verdict_at_the_registered_tier/.+", r"the_sp400s_clause/.+", r"by_horizon/21/ic/(mean|n_dates)",
    r"by_horizon/21/by_split/(discovery|validation)/sign/holds", r"by_horizon/21/incremental/ic/sign/holds",
    r"by_horizon/(63|126)/ic/non_overlapping/(both_bars/.+|by_offset/0/.+)", r"fdr_input/p", r"registered/.+", r"months/.+",
    r"coverage/.+", r"turnover/ties/.+", r"names_the_door_refused/.+", r"membership_table/.+", r"the_labs_tables/.+",
    r"factor_exposure/source/.+")))


# --- reading ---------------------------------------------------------------------------------------------

@lru_cache(maxsize=None)
def _json(name: str) -> dict:
    return json.loads((ROOT / RUNS / f"{name}.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _review(name: str) -> dict:
    return json.loads((ROOT / REVIEW / f"{name}.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _entries() -> dict[str, dict]:
    listed = yaml.safe_load((ROOT / "research" / "registry" / "ws_06.yaml").read_text(encoding="utf-8"))["questions"]
    return {entry["id"].removeprefix("WS06-"): entry for entry in listed}


@lru_cache(maxsize=None)
def _file(name: str) -> str:
    return (ROOT / TEXTS[name]).read_text(encoding="utf-8")


def _one_line(text: str) -> str:
    return " ".join(str(text).split())


def at(data, path: str):
    """What is at a path, its steps parted by "/". KeyError where a step is not there."""
    for step in path.split("/"):
        try:
            data = data[int(step)] if isinstance(data, list) else data[step]
        except (KeyError, IndexError, ValueError, TypeError):
            raise KeyError(f"no {step!r} on the path {path}") from None
    return data


def _report(entry: str, index: str) -> dict:
    return _json(f"WS06-{entry}_{index}")


def _printed(value, how: str) -> str:
    if value is None:
        raise ValueError(f"nothing to print as {how!r}: the file holds no figure there")
    if how == "yes":
        return "yes" if value else "no"
    if how == "share":
        return f"{100 * value:.0f}%"
    if how == "size":
        return f"{abs(value):.2f}"
    return format(value, how) if how else _one_line(value)


def _of_a_paper(asked: str) -> str:
    row, _, column = asked.rpartition("|")
    for line in _file("notes").splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split(" | ")]
        if line.startswith("|") and cells[0] == row:
            return cells[int(column)]
    raise KeyError(f"no row {row!r} in {TEXTS['notes']}")


def _copied(asked: str) -> str:
    name, _, text = asked.partition("|")
    if _one_line(text) not in _one_line(_file(name)):
        raise ValueError(f"{_one_line(text)!r} is not in {TEXTS[name]}")
    return _one_line(text)


def _power(asked: str) -> str:
    """The lowest or the highest of the entries' own figures in the review's power check, over a tier or all of them."""
    field, tier, which, how = asked.split("|")
    each = [(at(one, f"ws06s_words/{field}"), name) for name, one in _review("power_check")["each"].items() if tier in ("all", one["tier"])]
    value, name = {"lowest": min, "highest": max}[which](each)
    return name if how == "entry" else _printed(value, how)


# --- counted over all the reports --------------------------------------------------------------------------

def _all() -> list[tuple[str, str, dict]]:
    return [(entry, index, _report(entry, index)) for entry in _entries() for index in INDEXES]


def _headlines() -> list[tuple[str, dict]]:
    return [(entry, _report(entry, "sp500")["verdict_at_the_registered_tier"]) for entry in _entries()]


def _longer() -> list[tuple[str, str, str, dict]]:
    return [(entry, index, hold, report["by_horizon"][hold]["ic"]["non_overlapping"]) for entry, index, report in _all() for hold in LONGER]


def _largest() -> tuple[str, dict]:
    return max(_headlines(), key=lambda one: abs(one[1]["t"]))


def _best() -> tuple[str, dict]:
    """The largest t on the predicted side."""
    return max(_headlines(), key=lambda one: one[1]["t"])


def _smallest_p() -> str:
    return min(_entries(), key=lambda entry: _report(entry, "sp500")["fdr_input"]["p"])


def _months() -> list[int]:
    return [_report(entry, "sp500")["by_horizon"]["21"]["ic"]["n_dates"] for entry in _entries()]


def _rows_of_a_month() -> list[float]:
    """The t of every headline, split and incremental row at 21 trading days, in all the reports."""
    ones = [report["by_horizon"]["21"] for _, _, report in _all()]
    return [row["t"] for one in ones for row in (one["ic"], one["by_split"]["discovery"], one["by_split"]["validation"], one["incremental"]["ic"])]


def _steady_needs_in_the_sp400() -> str:
    """The mean IC at which STEADY's headline in the S&P 400 would reach the higher of its bars at 5%, at its own spread."""
    ic = _report("STEADY", "sp400")["by_horizon"]["21"]["ic"]
    return f"{max(ic['both_bars']['students_bar'], ic['both_bars']['noise_bar']) * ic['mean'] / ic['t']:.3f}"


COUNTS = {
    "entries": lambda: len(_entries()),
    "smallest rough size": lambda: min(entry["rough_size"] for entry in _entries().values()),
    "largest rough size": lambda: max(entry["rough_size"] for entry in _entries().values()),
    "rows of a month": lambda: len(_rows_of_a_month()),
    "largest t of them": lambda: f"{max(_rows_of_a_month(), key=abs):+.2f}",
    "what STEADY needs in the S&P 400": _steady_needs_in_the_sp400,
    "reports": lambda: len(_all()),
    "stamped": lambda: sum(report["stamp"] is not None for _, _, report in _all()),
    "off the pinned engine": lambda: sum(not report["run"]["on_pinned_engine"] for _, _, report in _all()),
    "from an unclean copy": lambda: sum(not report["working_copy"]["clean"] for _, _, report in _all()),
    "headlines that clear": lambda: sum(judged["clears_both"] for _, judged in _headlines()),
    "tier A": lambda: sum(entry["tier"] == "A" for entry in _entries().values()),
    "tier B": lambda: sum(entry["tier"] == "B" for entry in _entries().values()),
    "largest t's entry": lambda: f"WS06-{_largest()[0]}",
    "largest t": lambda: f"{_largest()[1]['t']:+.2f}",
    "its lower bar": lambda: f"{min(_largest()[1]['students_bar'], _largest()[1]['noise_bar']):.2f}",
    "largest predicted t's entry": lambda: f"WS06-{_best()[0]}",
    "largest predicted t": lambda: f"{_best()[1]['t']:+.2f}",
    "its lowest bar": lambda: f"{min(_best()[1]['students_bar'], _best()[1]['noise_bar']):.2f}",
    "lowest bar of all": lambda: f"{min(min(judged['students_bar'], judged['noise_bar']) for _, judged in _headlines()):.2f}",
    "fewest months": lambda: min(_months()),
    "most months": lambda: max(_months()),
    "longer rows": lambda: len(_longer()),
    "longer rows that clear": lambda: sum(apart["both_bars"]["clears_both"] for *_, apart in _longer()),
    "of them on the wrong side": lambda: sum(apart["both_bars"]["clears_both"] and apart["by_offset"][0]["mean"] < 0 for *_, apart in _longer()),
    "every sign in the S&P 500": lambda: sum(all(_signs(_report(entry, "sp500"))) for entry in _entries()),
    "on the predicted side in the S&P 400": lambda: sum(_report(entry, "sp400")["the_sp400s_clause"]["on_the_predicted_side"] for entry in _entries()),
    "smallest p": lambda: f"{_report(_smallest_p(), 'sp500')['fdr_input']['p']:.4f}",
    "smallest p's entry": lambda: f"WS06-{_smallest_p()}",
}


# --- tables ------------------------------------------------------------------------------------------------

def _line(*cells) -> str:
    return "| " + " | ".join(str(cell) for cell in cells) + " |"


def _table(head: tuple, rows: list) -> str:
    return "\n".join([_line(*head), "|" + "---|" * len(head), *(_line(*row) for row in rows)])


def _signs(report: dict) -> tuple[bool, bool, bool]:
    one = report["by_horizon"]["21"]
    return one["by_split"]["discovery"]["sign"]["holds"], one["by_split"]["validation"]["sign"]["holds"], one["incremental"]["ic"]["sign"]["holds"]


def _clause(report: dict) -> str:
    clause = report["the_sp400s_clause"]
    more = f"; clears both bars at 5%: {_printed(clause['clears_both_at_5_percent'], 'yes')}" if clause["tier"] == "B" else ""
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
                   "Price-only mean rank IC", "S&P 400: mean rank IC, 21 trading days", "The S&P 400's clause", "Incremental IC (t)", "Sector-neutral IC"),
                  rows)


def _promotion() -> str:
    rows = []
    for name in _entries():
        first, second = _report(name, "sp500"), _report(name, "sp400")
        rows.append((f"WS06-{name}", first["verdict_at_the_registered_tier"]["reads"], *(_printed(holds, "yes") for holds in _signs(first)), _clause(second),
                     f"{first['fdr_input']['p']:.4f}"))
    return _table(("Entry", "S&P 500 headline, both bars at the tier", "Predicted sign, discovery", "Predicted sign, validation", "Incremental IC in the predicted direction",
                   "The S&P 400's clause", "The FDR step's input, p"), rows)


def _longer_that_clear() -> str:
    rows = [(f"WS06-{entry}", INDEXES[index], hold, f"{apart['both_bars']['t']:+.2f}", apart["by_offset"][0]["n_dates"], f"{apart['both_bars']['students_bar']:.2f}",
             f"{apart['both_bars']['noise_bar']:.2f}", "predicted" if apart["by_offset"][0]["mean"] > 0 else "wrong")
            for entry, index, hold, apart in _longer() if apart["both_bars"]["clears_both"]]
    return _table(("Entry", "Index", "Hold, trading days", "t", "Dates", "Student's bar at 5%", "Noise bar at 5%", "Side"), rows)


def _ties(name: str, index: str) -> str:
    """Months in which equal values cross the top fifth's edge. The report's count is the one that goes with the fifths; the
    one beside the turnover also counts names with no return. WS06-REV1M's reports were made before there was a count, and
    WS06-STEADY's follows rounding: for those two the review's own count is given, and said to be."""
    held, counted = _report(name, index)["by_horizon"]["21"].get("ties"), _review(f"tie_to_reports_{index}")["each"][f"WS06-{name}"]["ties"]["mine"]
    by_the_review = f"{counted['top_edge']} of {counted['n_dates']}"
    if held is None:
        return f"{by_the_review} (the review's count)"
    as_run = f"{held['top_edge']} of {held['n_dates']}"
    return f"{by_the_review} by the definition; {as_run} as run" if name == "STEADY" else as_run


def _coverage() -> str:
    rows = []
    for name in _entries():
        first, second = _report(name, "sp500"), _report(name, "sp400")
        ties = [_ties(name, index) for index in INDEXES]
        rows.append((f"WS06-{name}", first["by_horizon"]["21"]["ic"]["n_dates"], len(first["coverage"]["too_few_names"]["months"]),
                     *(f"{r['coverage']['all']['pct']:.1f}%" for r in (first, second)), *ties))
    return _table(("Entry", "Months measured", "Months lost to history", "S&P 500: name-months with a value", "S&P 400: name-months with a value",
                   "S&P 500: months in which equal values cross the top fifth's edge", "S&P 400: the same"), rows)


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
        reads = f"clears both, on the {'predicted' if fixed['mean'] > 0 else 'wrong'} side" if bars["clears_both"] else "does not clear both"
        return f"t {fixed['t']:+.2f} on {fixed['n_dates']} dates; bars {bars['students_bar']:.2f} and {bars['noise_bar']:.2f}: {reads}"

    rows = [("Headline mean rank IC, 21 trading days", *(f"{one['ic']['mean']:+.4f} on {one['ic']['n_dates']} months" for one in ones)),
            (f"Verdict at tier {judged['tier']}, both bars at {100 * judged['level']:g}%",
             f"{judged['reads']} (t {judged['t']:+.2f}; bars {judged['students_bar']:.2f} and {judged['noise_bar']:.2f})", "none: the clause below"),
            ("The S&P 400's clause", "-", clause),
            ("Predicted sign in discovery", *(sign(one["by_split"]["discovery"]) for one in ones)),
            ("Predicted sign in validation", *(sign(one["by_split"]["validation"]) for one in ones)),
            ("Incremental IC in the predicted direction", *(sign(one["incremental"]["ic"]) for one in ones)),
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
            # named by the harness from the entry's first year with a value: the report's own names are printed
            row("Three-year blocks", lambda r, one: " / ".join(f"{years} {_printed(block['mean'], '+.4f')}" for years, block in one["by_three_year_block"].items())),
            row("Up markets / down markets", lambda r, one: means(one["by_market_direction"]["up"], one["by_market_direction"]["down"])),
            row("Sector-neutral / size-neutral", lambda r, one: means(one["sector_neutral"]["ic"], one["size_neutral"]["ic"])),
            row("Name-months with a value", lambda r, one: f"{r['coverage']['all']['pct']:.1f}%"),
            row("Known factors: alpha a hold, %", lambda r, one: f"{r['factor_exposure']['alpha']:+.2f} (t {r['factor_exposure']['t']['alpha']:+.2f})"),
            row(f"Known factors: {' / '.join(FACTORS)}", lambda r, one: " / ".join(f"{r['factor_exposure']['betas'][factor]:+.2f}" for factor in FACTORS))]
    return _table(("Figures, no verdict", *INDEXES.values()), rows)


def _entry(name: str) -> str:
    entry = _entries()[name]
    files = ", ".join(f"[{INDEXES[index]}](../workstreams/ws_06/results/WS06-{name}_{index}.json)" for index in INDEXES)
    return (f"### WS06-{name}: {entry['name']}\n\n**Definition** (registry). {_one_line(entry['definition'])}\n\n"
            f"**Reports.** {files}\n\n{_judged(name)}\n\n{_not_judged(name)}")


TABLES = {"hypotheses": _hypotheses, "promotion": _promotion, "longer holds that clear": _longer_that_clear, "coverage": _coverage}


# --- the words, filled ---------------------------------------------------------------------------------------

def _place(asked: str) -> str:
    kind, _, rest = asked.partition(":")
    if kind == "count":
        return str(COUNTS[rest]())
    if kind == "table":
        return TABLES[rest]()
    if kind == "entry":
        return _entry(rest)
    if kind == "paper":
        return _of_a_paper(_one_line(rest))
    if kind == "words":
        return _copied(rest)
    if kind == "power":
        return _power(rest)
    what, _, which = kind.removeprefix("unjudged.").partition(".")
    path, _, how = rest.partition("|")
    if what == "registry":
        return _printed(at(_entries()[which], path), how)
    if what == "review":
        return _printed(at(_review(which), path), how)
    return _printed(at(_json(f"candidate_shapes_{which}") if what == "shapes" else _report(what, which), path), how)


def fill(text: str) -> str:
    """The words with every place filled. An error, never a blank, where a file does not hold what is asked."""
    return PLACE.sub(lambda found: _place(found.group(1).strip()), text)


def typed_by_hand(text: str) -> list[str]:
    """Every figure of the words that is neither copied by the script nor one of NOT_A_FIGURE."""
    return re.findall(r"\S*\d\S*", NOT_A_FIGURE.sub(" ", PLACE.sub(" ", text)))


def rests_on_no_verdict(text: str) -> list[str]:
    """Every place in the words that points to a row of a report with no verdict, but one marked "unjudged" in a line that
    says so: such a line shows the figure and rests nothing on it."""
    out = []
    for found in PLACE.finditer(text):
        kind, _, rest = found.group(1).strip().partition(":")
        path = rest.partition("|")[0]
        if kind.startswith("unjudged."):
            line = text[text.rfind("\n", 0, found.start()) + 1:].partition("\n")[0]
            wrong = "no verdict" not in PLACE.sub(" ", line)
        else:
            wrong = kind.partition(".")[2] in INDEXES and not kind.startswith("shapes.") and not MAY_BE_CITED.fullmatch(path)
        if wrong:
            out.append(f"{kind}:{path}")
    return out


def render() -> str:
    return fill(WORDS.read_text(encoding="utf-8"))


def main() -> None:
    wrong = typed_by_hand(WORDS.read_text(encoding="utf-8")) + rests_on_no_verdict(WORDS.read_text(encoding="utf-8"))
    if wrong:
        raise SystemExit(f"Nothing written. In the words, typed by hand or resting on a row with no verdict: {wrong}")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(render(), encoding="utf-8", newline="\n")
    print(REPORT.relative_to(ROOT).as_posix(), "written:", len(PLACE.findall(WORDS.read_text(encoding="utf-8"))), "places filled")


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
