"""
HOW FAR THE WRONG RETURNS COULD MOVE THE MEAN IC OF EACH RECORDED ENTRY (25 Dec 2026). A bound, worked out from the reports already written. NO ENTRY IS
RUN, no feature is made and no IC is computed. Written and committed before it is run. The method committed that evening was for Under Armour alone and
was never run: the two searches found more names, so it now takes them all.

WHAT IS TAKEN AS WRONG
  UAA       the holds market_caps_returns.py gives, with the lab's return and the right one, and its closes of 8 Apr to 6 Dec 2016
  a day     every day of market_caps_returns_more.py where a name moved by 15% or more against the middle move on a completed deal's report (its part 7), and
            every day on which two keys with one company's bars move 5% or more apart (its part 6), for each of the two keys. SOME OF THESE ARE REAL MOVES (a bank's
            failure, say). None is ruled here, and they are all taken as wrong: that can only make the bound larger. A MOVE UNDER 15%, or one that search
            cannot see, IS NOT IN IT.

THE BOUND, MONTH BY MONTH. A month's IC is Spearman's: the correlation of two rankings of n names.
  The return.    Putting one name's return right moves it past the names whose returns lie between the wrong figure and the right one, m places,
                 and moves each of those by one place. Whatever the feature's ranking is, the IC then changes by no more than
                     12 x (n x m - m x (m + 1) / 2) / (n x (n^2 - 1))
                 which some ranking does reach (the tests go through every ranking of five names). For UAA m is counted from the month's own returns of every
                 member, read through the returns door for the purpose "existing_score". For the others the right return is not on disk, or not looked at:
                 the name may move from one end to the other (m = n - 1, so 6 / (n + 1)), in every month whose hold has the day in it.
  The feature.   The same closes are what a feature on prices reads. How they moved the name's own rank is not worked out: it too may move from one end
                 to the other, in every month whose look-back reaches the day. Where an entry sets names against their industry, every member of the name's
                 two-digit SIC group is allowed the same: for those two entries the bound is very loose, and is said to be.
  Equal values   make a ranking's spread smaller and the bound larger. Both are raised by 5%, which covers a feature whose largest group of equal
                 values holds up to 30% of the names.
n is the names with a value that month, from the report, less 5 for those with no return. Several names in one month are added up.

THE LOOK-BACKS, in months, from the registered definitions, each rounded up: LOOK_BACK below. WS-02's eight read filed figures and no price. The
known nulls are noise. The existing score (WS00-H2016) has twelve-month momentum, and its valuation reads the close: 13 covers both.

THE MEAN moves by no more than the sum of the months' bounds over the number of months. THE t: its mean by that, and its standard deviation by no
more than the root of the sum of the squared bounds over (months - 1). THE NOISE BAR is made from the same returns: a noise feature's t moves by its
own mean's and standard deviation's bounds, at the smallest spread a noise IC has (1 over the root of n - 1); the bar is one of those t's, so it moves by no
more than the largest of them.
A VERDICT COULD CHANGE where the range of t reaches a bar: for one that reads "not shown", where the largest size of t reaches both bars, the noise bar
at its lowest; for one that clears, where the smallest does not pass both, the noise bar at its highest. "Could" is all it says: no more than that is
shown without running the entry.

GIVEN for each entry in each index: the headline at 21 trading days; the discovery months, judged by their sign; the fixed offsets at 63 and 126; the
mean at the four holds. In the S&P 400 an entry of a workstream has no verdict at its tier, only the side its mean is on: whether that could change is given.
The baseline and gate entries on 2021 to 2026 are not in it: they are entered from 28 July 2021 on, so the days of 2021 to 2023 below do reach them, and what
they read is the existing score's. They are listed for the report, not bounded.

RUN A SECOND TIME, FOR UNDER ARMOUR ALONE (added after the first run, which stands): the word UAA leaves the days out and changes nothing else. It is what
the owner's question named, and its result is a file of its own, market_caps_ic_bound_uaa.json.

AND ONCE MORE FROM THE COMMIT (ruling 7, 25 Dec 2026): the run for Under Armour alone was made before this script's last change was committed. as=<name> gives
the new result a name of its own; nothing else is changed by it.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.market_caps_ic_bound [UAA] [as=<name>]
"""
from __future__ import annotations

import calendar as _calendar
import json
import math
import sys
from collections import Counter
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "market_caps_ic_bound.json"
RETURNS = HERE / "results" / "market_caps_returns.json"
MORE = HERE / "results" / "market_caps_returns_more.json"
WORKSTREAMS = HERE.parent
INDEXES = ("sp500", "sp400")
ARMOUR, SPAN = "UAA", (date(2016, 4, 8), date(2016, 12, 6))
A_MOVE, STEPS_APART = 0.15, 0.05
TIES, NO_RETURN = 1.05, 5
HOLDS = (21, 63, 126, 252)
LOOK_BACK = {"WS06-REV1M": 2, "WS06-BOLL": 2, "WS06-LOWIVOL": 2, "WS06-REVIND": 2, "WS06-RSI": 6, "WS06-MACD": 6, "WS06-INDMOM": 7, "WS06-GOLDEN": 11,
             "WS06-LOWVOL": 13, "WS06-SEASON": 13, "WS06-HIGH52": 13, "WS06-STEADY": 13, "WS06-RESMOM": 37, "WS00-H2016": 13}
BY_INDUSTRY = ("WS06-REVIND", "WS06-INDMOM")
NULLS = ("known_null", "known_null_2", "P1-KNOWN-NULL-3", "P1-KNOWN-NULL-4")
H2016_NAMES = {"sp500": 480, "sp400": 380}       # floors: 33,953 and 26,187 scored rows with a return over 68 and 66 months are 499 and 397 a month


def largest_change(n: int, places: int) -> float:
    """The most a Spearman correlation of n names can change when one name moves `places` places in one of the two rankings."""
    m = min(places, n - 1)
    return 12 * (n * m - m * (m + 1) / 2) / (n * (n * n - 1))


def places(returns: list[float], lab: float, right: float) -> int:
    """How many of the other names' returns lie between the two figures, the ends included; none where the figure does not change."""
    if lab == right:
        return 0
    low, high = sorted((lab, right))
    return sum(1 for one in returns if low <= one <= high)


def t_range(mean: float, sd: float, n: int, n_eff: float, changes: list[float]) -> tuple[float, float]:
    """(the lowest t, the highest) if each month's IC moves by no more than its own figure in `changes`."""
    moved, spread = sum(changes) / n, math.sqrt(sum(one * one for one in changes) / (n - 1))
    if sd <= spread:
        return -math.inf, math.inf
    ends = [(mean + sign * moved) / (sd + other * spread) * math.sqrt(n_eff) for sign in (-1, 1) for other in (-1, 1)]
    return min(ends), max(ends)


def could_change(low: float, high: float, *, students_bar: float, noise_bar: float, noise_moves: float, clears: bool) -> bool:
    """Whether a t anywhere from `low` to `high` could read the other way against both bars."""
    if clears:
        smallest = 0.0 if low <= 0 <= high else min(abs(low), abs(high))
        return smallest <= max(students_bar, noise_bar + noise_moves)
    return max(abs(low), abs(high)) >= max(students_bar, noise_bar - noise_moves)


def _months_before(day: date, months: int) -> date:
    at = day.year * 12 + day.month - 1 - months
    year, month = divmod(at, 12)
    return date(year, month + 1, min(day.day, _calendar.monthrange(year, month + 1)[1]))


def looks_back_over(as_of_days: list[date], span: tuple[date, date], *, months: int) -> list[date]:
    """The as-of days whose last `months` months reach into the span."""
    return [day for day in as_of_days if day >= span[0] and _months_before(day, months) <= span[1]]


def days_taken_as_wrong(more: dict) -> list[tuple[str, date]]:
    """[(key, day)] from the second search's result, by the two lines above."""
    found = {(one["key"], date.fromisoformat(one["day"])) for one in more["7_a_handout_the_series_does_not_carry"]["candidates"]
             if one["against_the_middle"] <= 1 - A_MOVE or one["against_the_middle"] >= 1 / (1 - A_MOVE)}
    found |= {(key, date.fromisoformat(step["day"])) for pair in more["6_two_keys_one_companys_bars"]["with_a_step_apart"] for step in pair["steps_apart"]
              if abs(step["one"] / step["two"] - 1) >= STEPS_APART for key in pair["keys"]}
    return sorted(found)


def asked(words: list[str]) -> tuple[bool, Path]:
    """(whether it is Under Armour alone, where the result goes)."""
    from research.workstreams.phase_2.market_caps_deals import result_path

    alone = words[:1] == [ARMOUR]
    return alone, result_path(words[1:] if alone else words, RESULT.with_name("market_caps_ic_bound_uaa.json") if alone else RESULT)


def main() -> None:
    import pandas as pd

    from research.lab import engine_pin, paths, results, run_settings
    from research.lab import returns as door
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    armour = json.loads(RETURNS.read_text(encoding="utf-8"))["1_under_armour"]["holds"]
    alone, result = asked(sys.argv[1:])
    wrong_days = [] if alone else days_taken_as_wrong(json.loads(MORE.read_text(encoding="utf-8")))
    out: dict = {"what_it_is": __doc__, "run": engine_pin.stamp(), "days_taken_as_wrong": wrong_days, "indexes": {}}
    for index in INDEXES:
        settings = run_settings.for_index(index)
        by_label = {month.label: month for month in settings.months}
        months_of: dict[str, list] = {}
        for month in settings.months:
            for key in {ARMOUR, *(key for key, _ in wrong_days)} & set(settings.members[month.label]):
                months_of.setdefault(key, []).append(month)
        place = {day: at for at, day in enumerate(settings.days)}

        # the return's side: {(entry day, hold): [places moved, or None for end to end]}
        moved: dict = {}
        shown = []
        for one in armour:
            if one["index"] != index or one["lab_pct"] is None:
                continue
            month = by_label[one["month"]]
            table = pd.DataFrame({"month": month.label, "entry": month.entry, "universe": index, "key": [key for key in settings.members[month.label] if key != ARMOUR]})
            got = door.for_members(table, settings.load_name, settings.days, one["hold"], purpose="existing_score", no_return=settings.no_return)
            theirs = [float(value) for value in got["return_pct"] if value is not None and value == value]
            m = places(theirs, one["lab_pct"], one["right_pct"])
            moved.setdefault((one["entry"], one["hold"]), []).append(m)
            shown.append({"key": ARMOUR, "entry": one["entry"], "hold": one["hold"], "places": m, "names_with_a_return": len(theirs) + 1})
        holds_with_a_day = Counter()
        for key in sorted({key for key, _ in wrong_days}):
            days = [day for other, day in wrong_days if other == key]
            for month in months_of.get(key, []):
                for hold in HOLDS:
                    at = place.get(month.entry)
                    if at is not None and at + hold < len(settings.days) and any(month.entry < day <= settings.days[at + hold] for day in days):
                        moved.setdefault((month.entry.isoformat(), hold), []).append(None)
                        holds_with_a_day[(key, hold)] += 1

        # the feature's side: {look-back in months: {entry day: [the keys it reaches]}}
        universe = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet")), columns=["month", "ticker", "sic"])
        group: dict = {}
        for row in universe.itertuples():
            if isinstance(row.sic, str) and row.sic.strip():
                group.setdefault(row.month, {})[row.ticker] = row.sic.strip().zfill(4)[:2]
        size = {(label, key): sum(1 for code in codes.values() if code == codes[key]) for label, codes in group.items() for key in months_of if key in codes}
        spans = [(ARMOUR, SPAN)] + [(key, (day, day)) for key, day in wrong_days]
        reached = {back: {} for back in set(LOOK_BACK.values())}
        for back, by_entry in reached.items():
            for key, span in spans:
                days = set(looks_back_over([month.as_of for month in months_of.get(key, [])], span, months=back))
                for month in months_of.get(key, []):
                    if month.as_of in days:
                        by_entry.setdefault(month.entry.isoformat(), {})[key] = month.label

        def from_returns(entry: str, hold: int, n: int) -> float:
            return sum(largest_change(n, n - 1 if m is None else m) for m in moved.get((entry, hold), []))

        def of_dates(name: str, hold: int, names: dict) -> dict[str, float]:
            """{entry day: the most that month's IC can change} for one entry at one hold."""
            result = {}
            for entry, n in names.items():
                change = from_returns(entry, hold, n)
                for key, label in (reached[LOOK_BACK[name]].get(entry, {}) if name in LOOK_BACK else {}).items():
                    change += (size.get((label, key), 1) if name in BY_INDUSTRY else 1) * largest_change(n, n - 1)
                result[entry] = change * TIES
            return result

        def judged(name: str, hold: int, names: dict, *, mean, sd, t, n_eff, students_bar, noise_bar, clears) -> dict:
            changes = of_dates(name, hold, names)
            low, high = t_range(mean, sd, len(changes), n_eff, list(changes.values()))
            noise, spread = [TIES * from_returns(entry, hold, n) for entry, n in names.items()], 1 / math.sqrt(max(names.values()) - 1)
            ends = t_range(noise_bar * spread / math.sqrt(n_eff), spread, len(noise), n_eff, noise)
            moves = max(ends[1] - noise_bar, noise_bar - ends[0])
            most = sum(changes.values()) / len(changes)
            return {"months": len(changes), "months_touched": sum(1 for one in changes.values() if one), "mean_ic": mean, "the_mean_moves_by_at_most": most, "its_side_could_change": abs(mean) <= most,
                    "t": t, "t_lowest": low, "t_highest": high, "students_bar": students_bar, "noise_bar": noise_bar, "the_noise_bar_moves_by_at_most": moves, "clears_both": clears,
                    "the_verdict_could_change": could_change(low, high, students_bar=students_bar, noise_bar=noise_bar, noise_moves=moves, clears=clears)}

        entries: dict = {}
        paths_of = {path.stem.removesuffix(f"_{index}"): path for folder in ("ws_06", "ws_02") for path in sorted((WORKSTREAMS / folder / "results").glob(f"WS*_{index}.json"))}
        paths_of.update({name: WORKSTREAMS / "phase-1" / "results" / f"{name}_{index}.json" for name in NULLS})
        for name, path in paths_of.items():
            report = json.loads(path.read_text(encoding="utf-8"))
            counted = {entry: one["with_a_value"] - NO_RETURN for entry, one in report["coverage"]["by_date"].items()}
            verdict, head = report["verdict_at_the_registered_tier"] or {}, report["by_horizon"]["21"]["ic"]      # the S&P 400's is empty
            bars = head.get("both_bars") or {}
            entry: dict = {"id": report["feature"]["id"], "reads": verdict.get("reads"), "has_a_verdict_at_its_tier": index == "sp500", "headline_21": judged(
                name, 21, {day: counted[day] for day in head["by_date"]}, mean=head["mean"], sd=head["sd"], t=head["t"], n_eff=head["n_dates_eff"], students_bar=verdict.get("students_bar") or bars.get("students_bar") or head["t_bar"],
                noise_bar=verdict.get("noise_bar") or bars.get("noise_bar") or head["t_bar"], clears=bool(verdict.get("clears_both")))}
            entry["the_mean_at_each_hold"] = {}
            for hold in HOLDS:
                ic = report["by_horizon"][str(hold)]["ic"]
                changes = of_dates(name, hold, {day: counted[day] for day in ic["by_date"]})
                entry["the_mean_at_each_hold"][hold] = {"mean_ic": ic["mean"], "moves_by_at_most": sum(changes.values()) / len(changes)}
            early = report["by_horizon"]["21"]["by_split"]["discovery"]
            first = dict(list(sorted(of_dates(name, 21, {day: counted[day] for day in head["by_date"]}).items()))[:early["n_dates"]])
            most = sum(first.values()) / len(first)
            entry["discovery_21"] = {"months": len(first), "mean_ic": early["mean"], "moves_by_at_most": most, "its_sign_could_change": abs(early["mean"]) <= most}
            for hold in (63, 126):
                parts = report["by_horizon"][str(hold)]["ic"].get("non_overlapping") or {}
                offset = next((one for one in parts.get("by_offset", []) if one["offset"] == parts.get("fixed_offset")), None)
                bars = parts.get("both_bars")
                if offset and bars and offset["t"] is not None and bars.get("noise_bar") is not None:
                    entry[f"fixed_offset_{hold}"] = judged(name, hold, {day: counted[day] for day in offset["dates"]}, mean=offset["mean"], sd=offset["sd"], t=offset["t"], n_eff=offset["n_dates"],
                                                           students_bar=bars["students_bar"], noise_bar=bars["noise_bar"], clears=bars["clears_both"])
            entries[name] = entry
        whole = json.loads((WORKSTREAMS / "phase-1" / "results" / "ws00_h2016.json").read_text(encoding="utf-8"))["indexes"][index]
        test = whole["primary_test"]
        months = [month.entry.isoformat() for month in settings.months][:test["n_dates"]]
        entries["WS00-H2016"] = {"id": "WS00-H2016", "reads": whole["reading"], "has_a_verdict_at_its_tier": True, "months_from_to": [months[0], months[-1]], "headline_21": judged(
            "WS00-H2016", 21, {day: H2016_NAMES[index] for day in months}, mean=test["mean_ic"], sd=test["sd"], t=test["t"], n_eff=test["n_dates"], students_bar=test["students_bar"], noise_bar=test["noise_bar"], clears=test["clears_both"])}
        verdicts = {name: entry for name, entry in entries.items() if entry["has_a_verdict_at_its_tier"]}
        summary = {"verdicts": len(verdicts), "headline_verdicts_that_could_change": [name for name, entry in verdicts.items() if entry["headline_21"]["the_verdict_could_change"]],
                   "headline_means_whose_side_could_change": [name for name, entry in entries.items() if entry["headline_21"]["its_side_could_change"]],
                   "discovery_signs_that_could_change": [name for name, entry in entries.items() if entry.get("discovery_21", {}).get("its_sign_could_change")],
                   "fixed_offsets_that_could_change": [f"{name} {hold}" for name, entry in entries.items() for hold in (63, 126) if entry.get(f"fixed_offset_{hold}", {}).get("the_verdict_could_change")]}
        out["indexes"][index] = {"holds_with_a_wrong_day_in_them": {f"{key} {hold}": n for (key, hold), n in sorted(holds_with_a_day.items())}, "places_moved": shown, "entries": entries, "summary": summary}
        for name, entry in entries.items():
            head = entry["headline_21"]
            print(f"{index} {name:16s} mean {head['mean_ic']:+.4f} by at most {head['the_mean_moves_by_at_most']:.5f} | t {head['t']:+.2f} from {head['t_lowest']:+.2f} to {head['t_highest']:+.2f} | bars {head['students_bar']:.2f} {head['noise_bar']:.2f} "
                  f"(moves {head['the_noise_bar_moves_by_at_most']:.3f}) | could change: {head['the_verdict_could_change']}", flush=True)
        print(index, json.dumps(summary), flush=True)
    guard.assert_scratch(paths.scratch_db())
    print(results.write_new(result, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
