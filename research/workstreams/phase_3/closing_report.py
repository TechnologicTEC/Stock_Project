"""
THE CLOSING REPORT, put together: the words of closing_words.md with five tables made from the result files, written to
research/reports/03-closing.md. It works out nothing of its own: the step's and the watchlist's figures are those of
results/false_discovery.json and results/watchlist.json, the ranges are the bound's, and the chances are those the three
workstreams' own files hold. No entry is run and no return is read. A change to the report is a change to its words, and
then this again. tests/research/test_report_03.py holds what comes out to the result files, by code of its own.

    (from the working copy's top) python -m research.workstreams.phase_3.closing_report
"""
from __future__ import annotations

import json

from research.workstreams.phase_3 import false_discovery as step
from research.workstreams.phase_3 import watchlist

WORDS = step.HERE / "closing_words.md"
REPORT = step.REPO / "research" / "reports" / "03-closing.md"
SIZES = ("0.01", "0.02", "0.03", "0.05")
CHANCES = (("WS-06", "research/reviews/ws_06/results/power_check.json"), ("WS-02", "research/workstreams/ws_02/results/power.json"), ("WS-18", "research/workstreams/ws_18/results/power.json"))


def load(path) -> dict:
    return json.loads((step.REPO / path).read_text(encoding="utf-8"))


def table(head: list[str], rows: list[list[str]]) -> str:
    return "\n".join("| " + " | ".join(row) + " |" for row in (head, ["---"] * len(head), *rows))


def _yes(holds: bool) -> str:
    return "yes" if holds else "no"


def fdr() -> str:
    found = load(step.RESULT)
    first, second, theirs = found["readings"]["as_recorded"], found["readings"]["ws00_at_0"], step.entries()
    rows = []
    for name in sorted((name for name in first if first[name]["p"] < 1), key=lambda name: first[name]["p"]):
        a, b = first[name], second[name]
        rows.append([name, f"{a['p']:.4f}", str(a["rank"]), f"{a['line']:.4f}", _yes(a["passes"]), f"{b['p']:.4f}", str(b["rank"]), f"{b['line']:.4f}", _yes(b["passes"]) + ("" if name in theirs else ", set to 0")])
    return table(["Test", "p as recorded", "Rank", "Line", "Passes", "p, WS-00's at 0", "Rank", "Line", "Passes"], rows)


def fdr_ones() -> str:
    rows = {}
    for row in step.ws00_rows():
        if row["has_a_headline"] == "no":
            rows.setdefault(row["entry"], []).append(row)
    return table(["Entry", "Tests", "What it measured", "Why it has no headline"], [[name, str(len(each)), each[0]["what_was_measured"], each[0]["why"]] for name, each in rows.items()])


def the_watchlist() -> str:
    rows = []
    for name, one in load(watchlist.RESULT)["entries"].items():
        at, more = one["conditions"], one["asked_by_the_other_reading_too"]
        t = at["S&P 500 t at or above its line"]
        on, other = (("**on**" if is_on else "not on") for is_on in (one["on_the_list"], one["on_the_list_in_the_other_reading"]))
        rows.append([name, *(f"{_yes(at[row]['holds'])} ({at[row]['figure']:+.4f})" for row in ("discovery", "validation", "incremental row", "S&P 400 headline")),
                     f"{_yes(t['holds'])} ({t['figure']:+.2f}; line {t['line']:.2f})", " / ".join(f"{more[f'S&P 400 {row}']['figure']:+.4f}" for row in ("discovery", "validation", "incremental row")), f"{on}; {other}"])
    return table(["Entry", "Discovery", "Validation", "Incremental row", "S&P 400 headline", "S&P 500 t at or over its line", "S&P 400: discovery / validation / incremental row", "By L5 as L7 reads it; by the other reading"], rows)


def ranges() -> str:
    found, bound = load(watchlist.RESULT), load(watchlist.BOUND)["indexes"]["sp500"]["entries"]
    rows = []
    for name in found["ranges_that_cross_the_line"]:
        one = found["ranges_in_the_bound"][name]
        could = "any" if one["t_highest"] is None else f"{one['t_lowest']:+.2f} to {one['t_highest']:+.2f}"
        rows.append([name, f"{bound[name]['headline_21']['t']:+.2f}", f"{one['line']:.2f}", could])
    return table(["Entry", "Its t in the S&P 500", "Its line", "Its t could be, in the worst case"], rows)


def _chances(each: list[float]) -> str:
    low, high = min(each), max(each)
    return f"{100 * low:.1f}%" if len(each) == 1 else f"{100 * low:.1f}% to {'over 99.9' if high > 0.999 else f'{100 * high:.1f}'}%"


def power() -> str:
    groups = {}
    for key, path in CHANCES:
        for one in load(path)["each"].values():
            groups.setdefault((key, one["tier"]), []).append([one["formula"][size][one["tier"]] if key == "WS-06" else one["sp500"]["by_formula"][size] for size in SIZES])
    return table(["Workstream", "Tier", "Entries", *(f"True rank IC {size}" for size in SIZES)], [[key, tier, str(len(each)), *(_chances(list(column)) for column in zip(*each))] for (key, tier), each in groups.items()])


def build() -> str:
    text = WORDS.read_text(encoding="utf-8")
    for name, made in (("fdr", fdr), ("fdr_ones", fdr_ones), ("watchlist", the_watchlist), ("ranges", ranges), ("power", power)):
        if text.count("{{" + name + "}}") != 1:
            raise ValueError(f"the words have {text.count('{{' + name + '}}')} places for the table {name}, and one is asked for")
        text = text.replace("{{" + name + "}}", made())
    return text


def main() -> None:
    from research.lab.pull import no_network

    with no_network():
        REPORT.write_text(build(), encoding="utf-8", newline="\n")
    print(f"{REPORT.name}: {len(REPORT.read_text(encoding='utf-8').splitlines())} lines")


if __name__ == "__main__":
    main()
