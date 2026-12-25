"""
HOW FAR UNDER ARMOUR'S WRONG CLOSES COULD MOVE THE MEAN IC OF EACH RECORDED ENTRY (25 Dec 2026). A bound, worked out from the reports already
written. NO ENTRY IS RUN, no feature is made and no IC is computed. Written and committed before it is run. It reads the holds that
market_caps_returns.py found touched, and the entries' own reports. It is about that one name: the only one that script's first two parts can find
wrong. If its fourth part finds another, this is not the whole answer and says so.

THE BOUND, MONTH BY MONTH. A month's IC is Spearman's: the correlation of two rankings of n names.
  The return.    Putting one name's return right moves it past the names whose returns lie between the wrong figure and the right one, m places,
                 and moves each of those by one place. Whatever the feature's ranking is, the IC then changes by no more than
                     12 x (n x m - m x (m + 1) / 2) / (n x (n^2 - 1))
                 which some ranking does reach (the tests go through every ranking of five names). m is counted from the month's own returns of
                 every member, read through the returns door for the purpose "existing_score"; it cannot be smaller among fewer names.
  The feature.   The same closes are what a feature on prices reads. Which way they moved Under Armour's own rank is not worked out: it is allowed to
                 move from one end to the other (m = n - 1, so 6 / (n + 1)), in every month whose look-back reaches into 8 Apr to 6 Dec 2016. Where an
                 entry sets names against their industry, every member of its two-digit SIC group is allowed the same.
  Equal values   make a ranking's spread smaller and the bound larger. Both are raised by 5%, which covers a feature whose largest group of equal
                 values holds up to 30% of the names.
n is the names with a value that month, from the report, less 5 for those with no return.

THE LOOK-BACKS, in months, from the registered definitions, each rounded up: LOOK_BACK below. WS-02's eight read filed figures and no price. The
known nulls are noise. The existing score (WS00-H2016) has twelve-month momentum, and its valuation reads the close: 13 covers both.

THE MEAN moves by no more than the sum of the months' bounds over the number of months. THE t: its mean by that, and its standard deviation by no
more than the root of the sum of the squared bounds over (months - 1). THE NOISE BAR is made from the same returns: a noise feature's t moves by its
own mean's and standard deviation's bounds, at the smallest spread a noise IC has (1 over the root of n - 1); the bar is one of those t's, so it moves by no
more than the largest of them.
A VERDICT COULD CHANGE where the range of t reaches a bar: for one that reads "not shown", where the largest size of t reaches both bars, the noise bar
at its lowest; for one that clears, where the smallest does not pass both, the noise bar at its highest.

GIVEN for each entry in the S&P 500, for the headline at 21 trading days, the discovery months (judged by their sign) and the fixed offsets at 63 and
126, and the mean alone at the four holds. In the S&P 400 the key was not a member in any month these closes reach: that is checked, not assumed.
The entries on 2021 to 2026 (WS-00's others, P1-G1 to G8) are entered from 28 July 2021 on and look back a year: the closes do not reach them.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.market_caps_ic_bound
"""
from __future__ import annotations

import calendar as _calendar
import json
import math
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "market_caps_ic_bound.json"
RETURNS = HERE / "results" / "market_caps_returns.json"
WORKSTREAMS = HERE.parent
KEY, SPAN = "UAA", (date(2016, 4, 8), date(2016, 12, 6))
TIES, NO_RETURN = 1.05, 5
HOLDS = (21, 63, 126, 252)
LOOK_BACK = {"WS06-REV1M": 2, "WS06-BOLL": 2, "WS06-LOWIVOL": 2, "WS06-REVIND": 2, "WS06-RSI": 6, "WS06-MACD": 6, "WS06-INDMOM": 7, "WS06-GOLDEN": 11,
             "WS06-LOWVOL": 13, "WS06-SEASON": 13, "WS06-HIGH52": 13, "WS06-STEADY": 13, "WS06-RESMOM": 37, "WS00-H2016": 13}
BY_INDUSTRY = ("WS06-REVIND", "WS06-INDMOM")
NULLS = ("known_null", "known_null_2", "P1-KNOWN-NULL-3", "P1-KNOWN-NULL-4")
H2016_NAMES = 480                        # a floor: 33,953 scored rows with a return over 68 months is 499 a month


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


def main() -> None:
    import pandas as pd

    from research.lab import engine_pin, paths, results, run_settings
    from research.lab import returns as door
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    settings = run_settings.for_index("sp500")
    found = json.loads(RETURNS.read_text(encoding="utf-8"))
    touched = {(one["entry"], one["hold"]): one for one in found["1_under_armour"]["holds"] if one["index"] == "sp500" and one["lab_pct"] is not None}
    other_wrong = found["4a_in_the_price_series"]["the_count_follows"]
    by_label = {month.label: month for month in settings.months}

    # how many places the right return is from the lab's, among every member of the month
    moved: dict = {}
    for (entry, hold), one in sorted(touched.items()):
        month = by_label[one["month"]]
        others = [key for key in settings.members[month.label] if key != KEY]
        table = pd.DataFrame({"month": month.label, "entry": month.entry, "universe": "sp500", "key": others})
        got = door.for_members(table, settings.load_name, settings.days, hold, purpose="existing_score", no_return=settings.no_return)
        theirs = [float(value) for value in got["return_pct"] if value is not None and value == value]
        moved[(entry, hold)] = {"places": places(theirs, one["lab_pct"], one["right_pct"]), "names_with_a_return": len(theirs) + 1}
    universe = pd.read_parquet(paths.must_exist(paths.panels("phase1", "universe_sp500.parquet")), columns=["month", "ticker", "sic"])
    group_of = {}
    for label, rows in universe.groupby("month"):
        code = {row.ticker: str(row.sic).zfill(4)[:2] for row in rows.itertuples() if isinstance(row.sic, str) and row.sic.strip()}
        group_of[label] = sum(1 for one in code.values() if one == code.get(KEY)) if KEY in code else 0
    member = {month.entry.isoformat(): month for month in settings.months if KEY in settings.members[month.label]}

    def of_dates(name: str, hold: int, names: dict) -> dict[str, float]:
        """{entry day: the most that month's IC can change} for one entry at one hold."""
        back = LOOK_BACK.get(name)
        reached = {month.entry.isoformat() for month in member.values() if back and looks_back_over([month.as_of], SPAN, months=back)}
        out = {}
        for entry, n in names.items():
            change = largest_change(n, moved[(entry, hold)]["places"]) if (entry, hold) in moved else 0.0
            if entry in reached:
                change += (group_of[member[entry].label] if name in BY_INDUSTRY else 1) * largest_change(n, n - 1)
            out[entry] = change * TIES
        return out

    def noise_moves(mean_like: float, names: dict, hold: int, n_eff: float) -> float:
        """The most a noise feature's t moves: the returns alone, at the smallest spread a noise IC has."""
        changes = [TIES * largest_change(n, moved[(entry, hold)]["places"]) if (entry, hold) in moved else 0.0 for entry, n in names.items()]
        sd = 1 / math.sqrt(max(names.values()) - 1)
        low, high = t_range(mean_like * sd / math.sqrt(n_eff), sd, len(changes), n_eff, changes)
        return max(high - mean_like, mean_like - low)

    def judged(name: str, hold: int, names: dict, *, mean, sd, t, n_eff, students_bar, noise_bar, clears) -> dict:
        changes = of_dates(name, hold, names)
        low, high = t_range(mean, sd, len(changes), n_eff, list(changes.values()))
        moves = noise_moves(noise_bar, names, hold, n_eff)
        return {"months": len(changes), "months_touched": sum(1 for one in changes.values() if one), "mean_ic": mean, "the_mean_moves_by_at_most": sum(changes.values()) / len(changes),
                "t": t, "t_lowest": low, "t_highest": high, "students_bar": students_bar, "noise_bar": noise_bar, "the_noise_bar_moves_by_at_most": moves, "clears_both": clears,
                "the_verdict_could_change": could_change(low, high, students_bar=students_bar, noise_bar=noise_bar, noise_moves=moves, clears=clears)}

    out: dict = {"what_it_is": __doc__, "run": engine_pin.stamp(), "another_name_found_wrong_by_the_returns_script": other_wrong,
                 "places_moved": [{"entry": entry, "hold": hold, "lab_pct": touched[(entry, hold)]["lab_pct"], "right_pct": touched[(entry, hold)]["right_pct"], **got} for (entry, hold), got in moved.items()], "entries": {}}
    paths_of = {path.stem.removesuffix("_sp500"): path for folder in ("ws_06", "ws_02") for path in sorted((WORKSTREAMS / folder / "results").glob("WS*_sp500.json"))}
    paths_of.update({name: WORKSTREAMS / "phase-1" / "results" / f"{name}_sp500.json" for name in NULLS})
    for name, path in paths_of.items():
        report = json.loads(path.read_text(encoding="utf-8"))
        counted = {entry: one["with_a_value"] - NO_RETURN for entry, one in report["coverage"]["by_date"].items()}
        verdict, head = report["verdict_at_the_registered_tier"], report["by_horizon"]["21"]["ic"]
        entry: dict = {"id": report["feature"]["id"], "reads": verdict["reads"], "headline_21": judged(
            name, 21, {day: counted[day] for day in head["by_date"]}, mean=head["mean"], sd=head["sd"], t=head["t"], n_eff=head["n_dates_eff"], students_bar=verdict["students_bar"], noise_bar=verdict["noise_bar"], clears=verdict["clears_both"])}
        entry["the_mean_at_each_hold"] = {}
        for hold in HOLDS:
            ic = report["by_horizon"][str(hold)]["ic"]
            changes = of_dates(name, hold, {day: counted[day] for day in ic["by_date"]})
            entry["the_mean_at_each_hold"][hold] = {"mean_ic": ic["mean"], "moves_by_at_most": sum(changes.values()) / len(changes)}
        found_split = report["by_horizon"]["21"]["by_split"]["discovery"]
        early = of_dates(name, 21, {day: counted[day] for day in head["by_date"] if day < "2021-11"})
        first = dict(list(sorted(early.items()))[:found_split["n_dates"]])
        most = sum(first.values()) / len(first)
        entry["discovery_21"] = {"months": len(first), "mean_ic": found_split["mean"], "moves_by_at_most": most, "its_sign_could_change": abs(found_split["mean"]) <= most}
        for hold in (63, 126):
            apart = report["by_horizon"][str(hold)]["ic"].get("non_overlapping") or {}
            offset = next((one for one in apart.get("by_offset", []) if one["offset"] == apart.get("fixed_offset")), None)
            bars = apart.get("both_bars")
            if offset and bars and offset["t"] is not None and bars.get("noise_bar") is not None:
                entry[f"fixed_offset_{hold}"] = judged(name, hold, {day: counted[day] for day in offset["dates"]}, mean=offset["mean"], sd=offset["sd"], t=offset["t"], n_eff=offset["n_dates"],
                                                       students_bar=bars["students_bar"], noise_bar=bars["noise_bar"], clears=bars["clears_both"])
        out["entries"][name] = entry
    h2016 = json.loads((WORKSTREAMS / "phase-1" / "results" / "ws00_h2016.json").read_text(encoding="utf-8"))["indexes"]["sp500"]
    test = h2016["primary_test"]
    months = [month.entry.isoformat() for month in settings.months][:test["n_dates"]]
    out["entries"]["WS00-H2016"] = {"id": "WS00-H2016", "reads": h2016["reading"], "months_from_to": [months[0], months[-1]], "headline_21": judged(
        "WS00-H2016", 21, {day: H2016_NAMES for day in months}, mean=test["mean_ic"], sd=test["sd"], t=test["t"], n_eff=test["n_dates"], students_bar=test["students_bar"], noise_bar=test["noise_bar"], clears=test["clears_both"])}
    sp400 = run_settings.for_index("sp400")
    in_400 = [month.as_of for month in sp400.months if KEY in sp400.members[month.label]]
    out["the_sp400"] = {"member_months_of_the_key": len(in_400), "first": min(in_400, default=None), "of_them_reached_by_the_longest_look_back": len(looks_back_over(in_400, SPAN, months=max(LOOK_BACK.values()))),
                        "holds_touched": sum(1 for one in found["1_under_armour"]["holds"] if one["index"] == "sp400")}
    out["any_verdict_could_change"] = [f"{name} {part}" for name, entry in out["entries"].items() for part, one in entry.items() if isinstance(one, dict) and one.get("the_verdict_could_change")]
    out["any_discovery_sign_could_change"] = [name for name, entry in out["entries"].items() if entry.get("discovery_21", {}).get("its_sign_could_change")]
    for name, entry in out["entries"].items():
        head = entry["headline_21"]
        print(f"{name:18s} mean {head['mean_ic']:+.4f} by at most {head['the_mean_moves_by_at_most']:.5f} | t {head['t']:+.2f} from {head['t_lowest']:+.2f} to {head['t_highest']:+.2f} | bars {head['students_bar']:.2f} {head['noise_bar']:.2f} "
              f"(moves {head['the_noise_bar_moves_by_at_most']:.3f}) | could change: {head['the_verdict_could_change']}", flush=True)
    print("the S&P 400", out["the_sp400"], "| verdicts that could change", out["any_verdict_could_change"], "| signs", out["any_discovery_sign_could_change"], "| other names", len(other_wrong))
    guard.assert_scratch(paths.scratch_db())
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
