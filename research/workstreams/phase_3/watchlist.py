"""
THE WATCHLIST'S ONE RULE, ruling L5 as ruling L7 reads it (word for word in research/LOG.md, 28 and 30 Dec 2026). Applied
once, to the 24 entries of WS-06, WS-02 and WS-18 together, read from their recorded reports. This text is how the
ruling is carried out, committed before the script is run.

THE RULING'S CONDITIONS, all of them, for an entry
  not promoted          It has not both cleared its tier's two bars and passed the false-discovery step
                        (false_discovery.py's result, "as_recorded"). One that had done both would be put to the
                        owner under Section 6.4 first: the script stops.
  discovery, validation, incremental row
                        The mean rank IC at 21 trading days in the S&P 500's report is on the predicted side: times
                        the registered sign it is above zero. Zero is not.
  S&P 400 headline      The same of the S&P 400's headline alone (ruling L7).
  S&P 500 t at or above its line
                        The headline's t, times the registered sign, is at or above the one-sided 5% value of
                        Student's t at the entry's own months less one.

THE OTHER READING, beside it, by ruling L7: discovery, validation and the incremental row of the S&P 400 on the predicted
side as well. An entry that is on the list in one reading and not in the other is named.

BESIDE IT, DECIDING NOTHING, by ruling L6: each entry whose range of t in the worst-case bound of 28 Dec 2026
(phase_2/results/returns_d_bound.json, S&P 500) has its two ends on two sides of its line. WS-18 is not in that bound: it
ran on the tables made after it.

WHAT WAS KNOWN WHEN. L5 was written on 28 Dec 2026, when the 21 results of WS-06 and WS-02 were known and those of
WS-18 were not. L7, on what "in the S&P 400" means, was settled on 30 Dec 2026, when every result was known. So was this
text.

WHAT BEING ON THE LIST GIVES. L5: "Being on it gives no second run, no place in the score, the site or a bot, and no
claim. It names what to look at first if the search opens again."

NO ENTRY IS RUN AND NO RETURN IS READ. The script refuses to run while this text or a file it reads has an uncommitted
change, and it writes its result once.

    (from the working copy's top) python -m research.workstreams.phase_3.watchlist
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from research.workstreams.phase_3 import false_discovery as step

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "watchlist.json"
BOUND = "research/workstreams/phase_2/results/returns_d_bound.json"
STEP = step.RESULT.relative_to(step.REPO).as_posix()
LEVEL = 0.05


def line(months: float) -> float:
    """The one-sided 5% value of Student's t at these months less one."""
    from research.lab import stats

    return stats.students_t_bar(months - 1, alpha=2 * LEVEL)


def crosses(low, high, at: float) -> bool:
    """Whether a range of t has its two ends on two sides of a line. An end that is not known (None, or no limit) is on the far side."""
    return (low is None or low < at) and (high is None or high >= at)


def _rows(report: dict) -> dict:
    at_21 = report["by_horizon"]["21"]
    return {"discovery": at_21["by_split"]["discovery"]["mean"], "validation": at_21["by_split"]["validation"]["mean"], "incremental row": at_21["incremental"]["ic"]["mean"]}


def read_entry(name: str, sign: int, large: dict, mid: dict, passes: bool) -> dict:
    """Each condition of ruling L5 for one entry, with its figure; the same for what the other reading asks too."""
    for report, index in ((large, "sp500"), (mid, "sp400")):
        if (report["universe"], report["registered"]["id"], report["registered"]["predicted_sign"]) != (index, name, sign):
            raise ValueError(f"{name}: the {index} report handed over is {report['registered']['id']}'s in {report['universe']}, sign {report['registered']['predicted_sign']}")
    clears = large["verdict_at_the_registered_tier"]["clears_both"]
    if clears and passes:
        raise SystemExit(f"{name} clears its bars and passes the false-discovery step: it is put to the owner under Section 6.4 before any list is made")
    side = lambda mean: {"figure": mean, "holds": mean * sign > 0}                      # noqa: E731
    ic, other = large["by_horizon"]["21"]["ic"], mid["by_horizon"]["21"]["ic"]
    at = line(ic["n_dates_eff"])
    conditions = {"not promoted": {"clears_both_bars": clears, "passes_the_false_discovery_step": passes, "holds": True}, **{row: side(mean) for row, mean in _rows(large).items()},
                  "S&P 400 headline": side(other["mean"]), "S&P 500 t at or above its line": {"figure": ic["t"], "line": at, "months": ic["n_dates_eff"], "holds": ic["t"] * sign >= at}}
    more = {f"S&P 400 {row}": side(mean) for row, mean in _rows(mid).items()}
    on = all(one["holds"] for one in conditions.values())
    return {"conditions": conditions, "on_the_list": on, "asked_by_the_other_reading_too": more, "on_the_list_in_the_other_reading": on and all(one["holds"] for one in more.values())}


def build() -> dict:
    from research.lab import registry

    entries = step.entries()
    ours = Path(__file__).resolve().relative_to(step.REPO).as_posix()
    read = step.held([ours, STEP, BOUND, *(one[index] for one in entries.values() for index in ("sp500", "sp400"))])
    load = lambda path: json.loads((step.REPO / path).read_text(encoding="utf-8"))      # noqa: E731
    made, bound = load(STEP), load(BOUND)["indexes"]["sp500"]["entries"]
    if made["the_work_stops"]:
        raise SystemExit("the false-discovery step stopped the work (ruling L8): no list is made")
    passes = {name: made["readings"]["as_recorded"][name]["passes"] for name in entries}
    each = {name: read_entry(name, one["predicted_sign"], load(one["sp500"]), load(one["sp400"]), passes[name]) for name, one in entries.items()}
    ranges = {}
    for name, one in each.items():
        if name in bound:
            low, high = (None if math.isinf(end) else end for end in (bound[name]["headline_21"]["t_lowest"], bound[name]["headline_21"]["t_highest"]))
            at = one["conditions"]["S&P 500 t at or above its line"]["line"]
            ranges[name] = {"t_lowest": low, "t_highest": high, "line": at, "crosses": crosses(low, high, at)}
    lists = {"ruling_l5_as_l7_reads_it": [name for name, one in each.items() if one["on_the_list"]],
             "the_other_reading": [name for name, one in each.items() if one["on_the_list_in_the_other_reading"]]}
    return {"what_it_is": __doc__, "commit": registry._git(step.REPO, "rev-parse", "HEAD")[1].strip(), "entries": each, "on_the_list": lists,
            "changed_by_the_choice": sorted(set(lists["ruling_l5_as_l7_reads_it"]) ^ set(lists["the_other_reading"])),
            "ranges_in_the_bound": ranges, "ranges_that_cross_the_line": [name for name, one in ranges.items() if one["crosses"]], "read": read}


def main() -> None:
    from research.lab import results
    from research.lab.pull import no_network

    with no_network():
        found = build()
    results.write_new(RESULT, found)
    print(f"on the list: {found['on_the_list']}")
    print(f"changed by the choice of reading: {found['changed_by_the_choice']}")
    print(f"ranges that cross the line: {found['ranges_that_cross_the_line']}")


if __name__ == "__main__":
    main()
