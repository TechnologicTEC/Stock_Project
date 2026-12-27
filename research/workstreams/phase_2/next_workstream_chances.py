"""
WHICH WORKSTREAM NEXT: THE CHANCES (27 Dec 2026). The method is research/plans/next-workstream-method.md, committed at
346c58e before any literature note was read, with its Section 5a added before this script existed. This text says only
how that method is carried out. NO BAR IS CHANGED BY IT, AND IT DECIDES NOTHING.

NO NEW RETURN IS READ. The inputs are:
  - the recorded reports of WS-06's 13 entries and WS-02's 8, in both indexes, as the working copy has them: each
    entry's mean rank IC at 21 trading days, its month-to-month spread, its months, its Student's and noise bars at 5%
    and at 0.5%, and its top-minus-bottom quintile return (a recorded figure with no verdict, used here as a unit of
    measure alone);
  - next_workstream_ideas.csv, COMMITTED BEFORE THIS SCRIPT IS RUN: one row an idea, with the figure a source gives and
    how it is read (its grouping, and whether it is of large stocks and of years after publication).

WHAT IT WORKS OUT
  1. The conversion: for each index, the slope through zero of the 21 entries' quintile spread on their mean IC, used
     only if the pairs' correlation is NEAR_A_LINE or more; otherwise the assumed figure, and the result says which.
  2. Each idea's central and high case (method 2a and 5a). The low case is zero for every idea.
  3. Each idea's chance, by report 02a's formula (bars_power.chance), in each index (method 2b).
  4. Each workstream's combination entry at three values of how alike its members are (method 3).
  5. Each workstream's floor and ceiling, its tests and the t a lone discovery needs after them (method 4 and 5), the
     ranking by the method's one figure, and the same ranking by the first tier rule and without the ideas that are
     close to a row already seen.
  6. Beside it: how many months an effect of a given size needs for a chance of one in two and of four in five.

    (from the working copy's top) python -m research.workstreams.phase_2.next_workstream_chances
"""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
LABS_SLOPE = "--labs-slope" in sys.argv                   # beside the main run: the lab's own slope, though it is not near a line
RESULT = HERE / "results" / ("next_workstream_chances_labs_slope.json" if LABS_SLOPE else "next_workstream_chances.json")
IDEAS = HERE / "next_workstream_ideas.csv"
PUBLISHED = HERE / "next_workstream_published.csv"
WS06 = ("REV1M", "LOWVOL", "SEASON", "HIGH52", "REVIND", "INDMOM", "GOLDEN", "RSI", "MACD", "BOLL", "LOWIVOL", "STEADY", "RESMOM")
WS02 = ("GPA", "NOA", "INVCH", "PACC", "ACCR", "CFOA", "DGPA")
INDEXES = ("sp500", "sp400")
TESTS_NOW, WINDOW, FDR = 62, 101, 0.10                    # the program's count of tests (the hand-over of 27 Dec 2026)
GAP = {"10": 3.51, "5": 2.80, "3": 2.18}                  # top less bottom group of a standard normal, in its own spread
NEAR_A_LINE = 0.8
ASSUMED = {"sp500": 2.80 * 8.0, "sp400": 2.80 * 10.0}     # % a month of quintile spread for an IC of 1, if no line is found
CUT, SIZE, STEP, CAP = 0.58, 0.5, 0.005, 0.05
BASES = {"large_after": (1.0, 1.0), "large_before": (1.0 - CUT, 1.0), "all_after": (SIZE, SIZE),
         "all_before": (SIZE * (1.0 - CUT), SIZE), "none": None}   # (central, high) as shares of the source's figure
ALIKE, ALIKE_CENTRAL, TIE = (0.1, 0.3, 0.6), 0.3, 0.05
DATA_ORDER = {"has": 0, "request": 1, "pull": 2, "none": 3}
SIZES, WANTED = (0.005, 0.01, 0.015, 0.02, 0.03, 0.05), (0.5, 0.8)


def conversion(pairs) -> dict:
    """The slope through zero of the quintile spread (% a month) on the mean rank IC, and whether the pairs lie near a line."""
    x, y = np.array([p[0] for p in pairs], dtype="float64"), np.array([p[1] for p in pairs], dtype="float64")
    corr = float(np.corrcoef(x, y)[0, 1])
    return {"slope": float((x * y).sum() / (x * x).sum()), "corr": corr, "pairs": len(pairs), "used": bool(corr >= NEAR_A_LINE)}


def ic_of(spread: float, groups: str, per_ic: float) -> float:
    """A source's long-short return (% a month) as a rank IC. `per_ic` is the quintile spread that goes with an IC of 1."""
    if groups.startswith("flag:"):
        share = float(groups.split(":")[1])
        return spread * math.sqrt(share * (1.0 - share)) / (per_ic / GAP["5"])
    return spread * (GAP["5"] / GAP[groups]) / per_ic


def _stepped(ic: float) -> float:
    return round(round(ic / STEP) * STEP, 6)


def share_before(found: dict | None) -> float:
    """The share of a source's sample years that are before the idea's publication. 1 where nothing is recorded."""
    if not found:
        return 1.0
    first, last = int(found["sample_from"]), int(found["sample_to"])
    return min(1.0, max(0.0, (int(found["published"]) - first) / (last - first + 1)))


def cases(row: dict, per_ic: float, *, default: tuple, before: float = 1.0) -> tuple:
    """(central, high) for one idea. The low case is zero for every idea (method 5a, point 2). `before` is the share of
    the source's years that are before publication: the cut falls on those alone (the review's point 1). A figure that
    mixes x before and (1 - CUT) x after leaves (1 - CUT) / (before + (1 - CUT)(1 - before)) of itself after publication."""
    if BASES[row["basis"]] is None:
        return default
    central_share, high_share = BASES[row["basis"]]
    if row["basis"].endswith("_before"):
        central_share = high_share * (1.0 - CUT) / (before + (1.0 - CUT) * (1.0 - before))
    source = ic_of(float(row["spread"]), row["groups"], per_ic)
    high = source * high_share
    if row["high_spread"]:
        high = ic_of(float(row["high_spread"]), row["high_groups"] or row["groups"], per_ic)
    return min(_stepped(source * central_share), CAP), _stepped(high)


def combined(ics, r: float) -> float:
    """The IC of the equal-weight average of K signals whose ranks are alike by `r` on average."""
    k = len(ics)
    return float(sum(ics) / math.sqrt(k + k * (k - 1) * r)) if k else 0.0


def floor_and_ceiling(chances) -> tuple:
    """The best single entry's chance, and the chance of at least one if the entries were independent."""
    chances = list(chances)
    return (max(chances), 1.0 - math.prod(1.0 - c for c in chances)) if chances else (0.0, 0.0)


def ranked(rows) -> list:
    """By the ceiling. The rows within TIE of the highest one left are tied: the lower chance at zero, then the data the
    lab already has, then fewer tests."""
    left, out = sorted(rows, key=lambda row: -row["ceiling"]), []
    while left:
        tied = [row for row in left if row["ceiling"] >= left[0]["ceiling"] - TIE - 1e-12]
        best = min(tied, key=lambda row: (row["at_zero"], DATA_ORDER[row["data"]], row["tests"], -row["ceiling"]))
        out.append(best)
        left.remove(best)
    return out


def ideas() -> list:
    with IDEAS.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def published() -> dict:
    """{(workstream, idea): its year of publication and its source's sample years}, for the sources that span it."""
    with PUBLISHED.open(encoding="utf-8", newline="") as handle:
        return {(row["ws"], row["idea"]): row for row in csv.DictReader(handle)}


def _recorded(workstream: str, entry: str, index: str) -> dict:
    path = REPO / "research" / "workstreams" / workstream / "results" / f"{entry}_{index}.json"
    at = json.loads(path.read_text(encoding="utf-8"))["by_horizon"]["21"]
    ic = at["ic"]
    return {"mean": ic["mean"], "sd": ic["sd"], "n": ic["n_dates"], "spread": at["quintiles"]["top_minus_bottom"],
            "noise_5": ic["both_bars"]["noise_bar"], "noise_half": ic["tier_b"]["noise_bar"]}


def _median(values) -> float:
    return float(np.median(list(values)))


def _bar(months: int, noise: float, alpha: float) -> float:
    from research.lab import stats

    return max(stats.students_t_bar(months - 1, alpha=alpha), noise)


def _months_needed(power, ic: float, sd: float, noise: float, alpha: float, wanted: float):
    low, high = 12, 12_000
    if power.chance(ic, sd=sd, n=high, bar=_bar(high, noise, alpha)) < wanted:
        return None
    while low < high:
        middle = (low + high) // 2
        low, high = (low, middle) if power.chance(ic, sd=sd, n=middle, bar=_bar(middle, noise, alpha)) >= wanted else (middle + 1, high)
    return low


def main() -> None:
    from research.lab import results
    from research.workstreams.phase_2 import bars_power as power

    seen = {index: {**{f"WS06-{e}": _recorded("ws_06", f"WS06-{e}", index) for e in WS06},
                    **{f"WS02-{e}": _recorded("ws_02", f"WS02-{e}", index) for e in WS02 + ("ALL",)}} for index in INDEXES}
    found = {index: conversion([(one["mean"], one["spread"]) for one in seen[index].values()]) for index in INDEXES}
    per_ic = {index: found[index]["slope"] if (found[index]["used"] or LABS_SLOPE) else ASSUMED[index] for index in INDEXES}
    when = published()
    before = lambda row: share_before(when.get((row["ws"], row["idea"])))
    spread, noise = {}, {}
    for index in INDEXES:
        price = _median(seen[index][f"WS06-{e}"]["sd"] for e in WS06)
        filed = _median(seen[index][f"WS02-{e}"]["sd"] for e in WS02)
        spread[index] = {"price": price, "filed": filed, "other": max(price, filed)}
        noise[index] = {0.05: _median(one["noise_5"] for one in seen[index].values()),
                        0.005: _median(one["noise_half"] for one in seen[index].values())}
    level = {"A": 0.05, "B": 0.005}

    rows = ideas()
    sourced = [cases(row, per_ic["sp500"], default=(0.0, 0.0), before=before(row)) for row in rows
               if row["counted"] == "yes" and row["basis"] != "none"]
    default = (_median(c for c, _ in sourced), _median(h for _, h in sourced))
    by_ws: dict = {}
    for row in rows:
        by_ws.setdefault(row["ws"], []).append(row)

    def chance(ic, index, family, months, alpha):
        return power.chance(ic, sd=spread[index][family], n=months, bar=_bar(months, noise[index][alpha], alpha)) if months > 1 else 0.0

    each, workstreams = [], {}
    for ws, its in by_ws.items():
        counted = [row for row in its if row["counted"] == "yes"]
        tests = len(counted) + 1
        lone = lambda months: power.lone_fdr_bar(n=months, tests=TESTS_NOW + tests)
        for row in its:
            central, high = cases(row, per_ic["sp500"], default=default, before=before(row))
            months, family = int(row["months"]), row["family"]
            sizes = {"zero": 0.0, "central": central, "high": high}
            one = {**{key: row[key] for key in ("ws", "idea", "what", "tier", "tier_note", "family", "data", "close", "counted", "source")},
                   "months": months, "central": central, "high": high, "a_default": row["basis"] == "none",
                   "share_of_the_sources_years_before_publication": before(row),
                   "sp500": {"at_its_tier": {k: chance(v, "sp500", family, months, level[row["tier"]]) for k, v in sizes.items()},
                             "at_the_first_rules_tier": {k: chance(v, "sp500", family, months, level[row["tier_note"]]) for k, v in sizes.items()}},
                   "sp400": {"on_the_predicted_side": {k: (power.chance(v, sd=spread["sp400"][family], n=months, bar=0.0) if months > 1 else 0.0)
                                                       for k, v in sizes.items()},
                             "both_bars_at_5": {k: chance(v, "sp400", family, months, 0.05) for k, v in sizes.items()}}}
            if months > 1:
                bar = max(_bar(months, noise["sp500"][level[row["tier"]]], level[row["tier"]]), lone(months))
                one["sp500"]["and_a_lone_fdr"] = {k: power.chance(v, sd=spread["sp500"][family], n=months, bar=bar) for k, v in sizes.items()}
            each.append(one)
        mine = [one for one in each if one["ws"] == ws and one["counted"] == "yes"]
        if not mine:
            workstreams[ws] = {"ideas": 0, "tests": 0, "why": "no idea can be built on free data in the window"}
            continue
        months = max(one["months"] for one in mine)
        family = max((one["family"] for one in mine), key=lambda f: spread["sp500"][f])
        combination = {}
        for r in ALIKE:
            ics = {size: combined([one[size] for one in mine], r) for size in ("central", "high")}
            combination[str(r)] = {"central_ic": ics["central"], "high_ic": ics["high"],
                                   "sp500_tier_b": {"zero": chance(0.0, "sp500", family, months, 0.005),
                                                    **{size: chance(ic, "sp500", family, months, 0.005) for size, ic in ics.items()}},
                                   "sp400_both_bars_at_5": {size: chance(ic, "sp400", family, months, 0.05) for size, ic in ics.items()}}
        all_in = combination[str(ALIKE_CENTRAL)]["sp500_tier_b"]

        def both(which, members, with_all=True):
            out = {}
            for size in ("zero", "central", "high"):
                floor, ceiling = floor_and_ceiling([one["sp500"][which][size] for one in members] + ([all_in[size]] if with_all and len(members) > 1 else []))
                out[size] = {"floor": floor, "ceiling": ceiling}
            return out

        fdr_bar = lone(months)
        through = floor_and_ceiling([one["sp500"]["and_a_lone_fdr"]["central"] for one in mine]
                                    + ([power.chance(combination[str(ALIKE_CENTRAL)]["central_ic"], sd=spread["sp500"][family], n=months,
                                                     bar=max(_bar(months, noise["sp500"][0.005], 0.005), fdr_bar))] if len(mine) > 1 else []))
        workstreams[ws] = {"ideas": len(mine), "tests": tests if len(mine) > 1 else len(mine),
                           "data": max((one["data"] for one in mine), key=DATA_ORDER.get),
                           "ideas_on_data_the_lab_has": sum(one["data"] == "has" for one in mine),
                           "by_the_lists_tier": both("at_its_tier", mine), "by_the_first_rules_tier": both("at_the_first_rules_tier", mine),
                           "without_the_ideas_close_to_a_seen_row": both("at_its_tier", [one for one in mine if one["close"] == "no"]),
                           "the_entries_alone": both("at_its_tier", mine, with_all=False),
                           "combination": combination, "combination_family": family,
                           "t_a_lone_discovery_needs_after_it": fdr_bar,
                           "through_a_lone_fdr_central": {"floor": through[0], "ceiling": through[1]}}

    def order(which):
        rows_ = [{"ws": ws, "ceiling": w[which]["central"]["ceiling"], "at_zero": w[which]["zero"]["ceiling"], "data": w["data"], "tests": w["tests"]}
                 for ws, w in workstreams.items() if w["ideas"]]
        return [row["ws"] for row in ranked(rows_)]

    all_tests = sum(w["tests"] for w in workstreams.values())
    needed = {f"{family} tier {tier}": {str(ic): {str(w): _months_needed(power, ic, spread["sp500"][family], noise["sp500"][level[tier]], level[tier], w)
                                                  for w in WANTED} for ic in SIZES}
              for family in ("price", "filed") for tier in "AB"}
    at_101 = {f"{family} tier {tier}": {str(ic): chance(ic, "sp500", family, WINDOW, level[tier]) for ic in (0.0,) + SIZES}
              for family in ("price", "filed") for tier in "AB"}
    path = results.write_new(RESULT, {
        "what": "the chance of clearing the program's bars, idea by idea and workstream by workstream; the method is "
                "research/plans/next-workstream-method.md", "no_return_read": True, "tests_now": TESTS_NOW,
        "run": "the lab's own slope, beside the main run" if LABS_SLOPE else "the main run, the second: the cut falls on the years before publication alone",
        "conversion": {index: {**found[index], "quintile_spread_for_an_ic_of_1": per_ic[index], "assumed_if_not_used": ASSUMED[index]} for index in INDEXES},
        "spread_by_family": spread, "noise_bars": {index: {str(a): b for a, b in noise[index].items()} for index in INDEXES},
        "bars_at_101_months": {index: {tier: _bar(WINDOW, noise[index][level[tier]], level[tier]) for tier in "AB"} for index in INDEXES},
        "the_default_case": {"central": default[0], "high": default[1], "from_ideas": len(sourced)},
        "ws02_all_spread_beside_its_members": {index: {"all": seen[index]["WS02-ALL"]["sd"], "members_median": spread[index]["filed"]} for index in INDEXES},
        "chance_at_101_months": at_101, "months_needed": needed,
        "fdr": {"t_a_lone_discovery_needs_now": power.lone_fdr_bar(n=WINDOW, tests=TESTS_NOW),
                "tests_if_every_counted_idea_were_registered": TESTS_NOW + all_tests,
                "t_a_lone_discovery_needs_then": power.lone_fdr_bar(n=WINDOW, tests=TESTS_NOW + all_tests)},
        "ranking": {"by_the_lists_tier": order("by_the_lists_tier"), "by_the_first_rules_tier": order("by_the_first_rules_tier"),
                    "without_the_ideas_close_to_a_seen_row": order("without_the_ideas_close_to_a_seen_row")},
        "workstreams": workstreams, "ideas": each})
    print(path.name)
    print("conversion:", {index: (round(found[index]["slope"], 1), round(found[index]["corr"], 2), found[index]["used"]) for index in INDEXES})
    print("spread:", {index: {k: round(v, 3) for k, v in spread[index].items()} for index in INDEXES}, "| default:", default)
    for ws in order("by_the_lists_tier"):
        w = workstreams[ws]
        c, h, z = (w["by_the_lists_tier"][size] for size in ("central", "high", "zero"))
        print(ws, "ideas", w["ideas"], "tests", w["tests"], "| central", round(c["floor"], 3), round(c["ceiling"], 3),
              "| high", round(h["floor"], 3), round(h["ceiling"], 3), "| zero", round(z["ceiling"], 3))


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
