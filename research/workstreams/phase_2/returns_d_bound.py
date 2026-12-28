"""
HOW FAR THE RETURNS PUT RIGHT COULD MOVE THE MEAN IC OF EACH RECORDED ENTRY: the bound made again with the confirmed events only (ruling 5 of 25 Dec 2026, ruling L4 of 28
Dec 2026: "The bound takes the 57 ruled days and UAA, with the lab's return before and after each fix, and counts the places really moved. Where a feature's own move is not known,
it is taken as end to end, as before. If any verdict could still change, write the result, run no entry again, and stop before any push."). The rule is this text, committed before
it is run, once. NO ENTRY IS RUN, no feature is made, no IC is computed and no return is joined to a signal: it is worked out from the reports already written.

IT IS market_caps_ic_bound.py'S WAY, with its own functions for the largest change of a rank correlation, the range of a t and what "could change" means. That text says why each
is a bound. Two things are different, both by ruling L4:

  The return.    Not end to end. Every member's return is read through the returns door, for the purpose "existing_score", twice: with the price tables the recorded entries ran on
                 (UAA's pieces of fa5c10f, and the split list, the spin-offs in no list and the single days of cbb3b65), and with today's. In each month the names whose return
                 differs are moved one at a time, in the order of the alphabet, from the old figure to the new, and each is counted past the names it passes as they then
                 stand: m places, and the month's IC changes by no more than the sum of the parts. A name with a return on one side alone is taken end to end, and counted. A
                 difference under 1e-9 points is none. Entries to 31 May 2024 alone.
  The feature.   A feature reads the split-adjusted closes, so a day reaches it only where those closes changed: 47 of the 57 days, and UAA's of 8 Apr to 6 Dec 2016. On the other ten (cash
                 dividends, and cash put right) the closes a feature reads are the same to the last digit (returns_b_every_key_cc.json), so nothing moves. Where a day does
                 reach it, how far the name's rank moved is not known: end to end, in every month whose look-back has the day in it. For the two entries that set names against their
                 industry, every member of the name's two-digit SIC group is allowed the same.

THE REST IS AS BEFORE: 5% on top for equal values; n is the names with a value that month less 5; the noise bar moves with the same returns; the look-backs in months, WS-02's none.

GIVEN for every entry in both indexes, and for the 2016 to 2021 test (WS00-H2016), which is never run again whatever this shows: the headline at 21 trading days and whether its verdict
could change; whether the side its mean is on could; the discovery months' sign; the fixed offsets at 63 and 126; the mean at the four holds. In the S&P 400 an entry of a workstream has
no verdict at its tier, only a side. A VERDICT is the headline's: the entries' in the S&P 500, and the 2016 to 2021 test's in both.
Beside each headline, deciding nothing: how much of the bound comes from the returns and how much from the features' own unknown moves.

The baseline and gate entries on 2021 to 2026 are not in it: the baseline is made again in this same piece of work.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.returns_d_bound
"""
from __future__ import annotations

import dataclasses
import json
import math
import subprocess
import tempfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path
from statistics import median

from research.workstreams.phase_2.market_caps_ic_bound import ARMOUR, BY_INDUSTRY, H2016_NAMES, HOLDS, INDEXES, LOOK_BACK, NO_RETURN, NULLS, SPAN, TIES, WORKSTREAMS, could_change, largest_change, looks_back_over, t_range

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "returns_d_bound.json"
CHANGES = HERE / "results" / "returns_b_every_key_cc.json"
PIECES_AT, BEFORE, PHASE_1 = "fa5c10f", "cbb3b65", "research/workstreams/phase-1"
SAME, CLOSE_SAME, PARTS, WORKERS = 1e-9, 1e-9, 4, 6


def one_by_one(before: dict, after: dict) -> list[tuple[str, int | None]]:
    """[(name, the places it moves)] for the names whose return differs, moved one after the other; None: a return on one side alone, end to end."""
    now, out = dict(before), []
    for key in sorted(before):
        old, new = before[key], after[key]
        if old == new or (old is not None and new is not None and abs(old - new) < SAME):
            continue
        if old is None or new is None:
            out.append((key, None))
        else:
            low, high = min(old, new), max(old, new)
            out.append((key, sum(1 for other, value in now.items() if other != key and value is not None and low <= value <= high)))
        now[key] = new
    return out


def reaches(changes: list[dict], armour: tuple[str, tuple[date, date]]) -> list[tuple[str, tuple[date, date]]]:
    """[(key, (first day, last day))]: what of the days put right changed the closes a feature reads."""
    out = [armour]
    for one in changes:
        if abs(one["momentum_after"] / one["momentum_before"] - 1) > CLOSE_SAME:
            day = date.fromisoformat(one["day"])
            out.append((one["key"], (day, day)))
    return out


def returns_of(job: tuple) -> dict:
    """{(month's entry day, hold): {key: (the return before, the return now)}} for one group of an index's names: a job for a worker."""
    index, part, changed, folder = job
    import pandas as pd

    from research.lab import returns as door
    from research.lab import run_settings
    from research.workstreams.phase_2.market_caps_returns import LAST_ENTRY

    now, was = run_settings.for_index(index), run_settings.for_index(index)
    at = Path(folder)
    was.files = dataclasses.replace(was.files, pieces=at / "price_pieces.csv", fixes=at / "split_list_fixes.csv", no_list=at / "spin_offs_in_no_list.csv", days_ruled=None)
    months = [month for month in now.months if month.entry <= LAST_ENTRY]
    names = sorted({key for month in months for key in now.members[month.label]})[part::PARTS]
    mine = set(names)
    table = pd.DataFrame([{"month": month.label, "entry": month.entry, "universe": index, "key": key} for month in months for key in now.members[month.label] if key in mine])

    def read(settings, rows, hold: int) -> dict:
        got = door.for_members(rows, settings.load_name, settings.days, hold, purpose="existing_score", no_return=settings.no_return)
        return {(entry, key): (float(value) if value is not None and value == value else None) for entry, key, value in zip(got["entry"], got["key"], got["return_pct"])}

    out: dict = {}
    for hold in HOLDS:
        today = read(now, table, hold)
        before = today | read(was, table[table["key"].isin(changed)], hold)
        for (entry, key), value in today.items():
            out.setdefault((entry.isoformat(), hold), {})[key] = (before[(entry, key)], value)
    return out


def _offline() -> None:
    from research.workstreams.phase_2 import market_caps_returns

    market_caps_returns._offline()


@dataclasses.dataclass
class Index:
    """What moved in one index: the returns by (entry day, hold), and the names a feature's look-back reaches, by its months and the entry day."""
    returns: dict
    reached: dict
    group_size: dict

    def from_returns(self, entry: str, hold: int, n: int) -> float:
        return sum(largest_change(n, n - 1 if m is None else m) for _, m in self.returns.get((entry, hold), []))

    def from_features(self, name: str, entry: str, n: int) -> float:
        there = self.reached[LOOK_BACK[name]].get(entry, {}) if name in LOOK_BACK else {}
        return sum((self.group_size.get((label, key), 1) if name in BY_INDUSTRY else 1) * largest_change(n, n - 1) for key, label in there.items())

    def of_dates(self, name: str, hold: int, names: dict) -> dict[str, float]:
        return {entry: TIES * (self.from_returns(entry, hold, n) + self.from_features(name, entry, n)) for entry, n in names.items()}

    def judged(self, name: str, hold: int, names: dict, *, mean, sd, t, n_eff, students_bar, noise_bar, clears) -> dict:
        changes = self.of_dates(name, hold, names)
        low, high = t_range(mean, sd, len(changes), n_eff, list(changes.values()))
        noise, spread = [TIES * self.from_returns(entry, hold, n) for entry, n in names.items()], 1 / math.sqrt(max(names.values()) - 1)
        ends = t_range(noise_bar * spread / math.sqrt(n_eff), spread, len(noise), n_eff, noise)
        moves, most = max(ends[1] - noise_bar, noise_bar - ends[0]), sum(changes.values()) / len(changes)
        return {"months": len(changes), "months_touched": sum(1 for one in changes.values() if one), "mean_ic": mean, "the_mean_moves_by_at_most": most,
                "of_it_from_the_returns": sum(noise) / len(noise), "of_it_from_the_features_unknown_moves": most - sum(noise) / len(noise), "its_side_could_change": abs(mean) <= most,
                "t": t, "t_lowest": low, "t_highest": high, "students_bar": students_bar, "noise_bar": noise_bar, "the_noise_bar_moves_by_at_most": moves, "clears_both": clears,
                "the_verdict_could_change": could_change(low, high, students_bar=students_bar, noise_bar=noise_bar, noise_moves=moves, clears=clears)}

    def of_report(self, name: str, report: dict, index: str) -> dict:
        """One recorded entry in one index, from its report."""
        counted = {entry: one["with_a_value"] - NO_RETURN for entry, one in report["coverage"]["by_date"].items()}
        verdict, head = report["verdict_at_the_registered_tier"] or {}, report["by_horizon"]["21"]["ic"]              # the S&P 400's is empty
        bars, names = head.get("both_bars") or {}, {day: counted[day] for day in head["by_date"]}
        out: dict = {"id": report["feature"]["id"], "reads": verdict.get("reads"), "has_a_verdict_at_its_tier": index == "sp500", "headline_21": self.judged(
            name, 21, names, mean=head["mean"], sd=head["sd"], t=head["t"], n_eff=head["n_dates_eff"], students_bar=verdict.get("students_bar") or bars.get("students_bar") or head["t_bar"],
            noise_bar=verdict.get("noise_bar") or bars.get("noise_bar") or head["t_bar"], clears=bool(verdict.get("clears_both")))}
        out["the_mean_at_each_hold"] = {}
        for hold in HOLDS:
            ic = report["by_horizon"][str(hold)]["ic"]
            changes = self.of_dates(name, hold, {day: counted[day] for day in ic["by_date"]})
            out["the_mean_at_each_hold"][hold] = {"mean_ic": ic["mean"], "moves_by_at_most": sum(changes.values()) / len(changes)}
        early = report["by_horizon"]["21"]["by_split"]["discovery"]
        first = [change for _, change in sorted(self.of_dates(name, 21, names).items())][:early["n_dates"]]
        out["discovery_21"] = {"months": len(first), "mean_ic": early["mean"], "moves_by_at_most": sum(first) / len(first), "its_sign_could_change": abs(early["mean"]) <= sum(first) / len(first)}
        for hold in (63, 126):
            parts = report["by_horizon"][str(hold)]["ic"].get("non_overlapping") or {}
            offset = next((one for one in parts.get("by_offset", []) if one["offset"] == parts.get("fixed_offset")), None)
            bars = parts.get("both_bars")
            if offset and bars and offset["t"] is not None and bars.get("noise_bar") is not None:
                out[f"fixed_offset_{hold}"] = self.judged(name, hold, {day: counted[day] for day in offset["dates"]}, mean=offset["mean"], sd=offset["sd"], t=offset["t"], n_eff=offset["n_dates"],
                                                          students_bar=bars["students_bar"], noise_bar=bars["noise_bar"], clears=bars["clears_both"])
        return out


def _moved(index_returns: dict) -> dict:
    """{hold: how many member holds differ, how many are one-sided, the middle and the most places}."""
    out = {}
    for hold in HOLDS:
        some = [m for (_, held), found in index_returns.items() if held == hold for _, m in found]
        known = [m for m in some if m is not None]
        out[str(hold)] = {"holds": len(some), "with_a_return_on_one_side_alone": len(some) - len(known), "middle_places": median(known) if known else None, "most_places": max(known) if known else None}
    return out


def main() -> None:
    import pandas as pd

    from research.lab import engine_pin, paths, results, run_settings

    if RESULT.exists():
        raise SystemExit(f"{RESULT.name} is there already: the bound is run once")
    changes = json.loads(CHANGES.read_text(encoding="utf-8"))["each"]
    spans, changed = reaches(changes, (ARMOUR, SPAN)), {ARMOUR, *(one["key"] for one in changes)}
    out: dict = {"what_it_is": __doc__, "run": engine_pin.stamp(), "days_put_right": len(changes), "days_that_reach_a_feature": len(spans) - 1, "keys": len(changed), "indexes": {}}
    with tempfile.TemporaryDirectory() as folder:
        for name, at in (("price_pieces.csv", PIECES_AT), ("split_list_fixes.csv", BEFORE), ("spin_offs_in_no_list.csv", BEFORE)):
            (Path(folder) / name).write_bytes(subprocess.run(["git", "show", f"{at}:{PHASE_1}/{name}"], capture_output=True, check=True, cwd=HERE).stdout)
        jobs = [(index, part, changed, folder) for index in INDEXES for part in range(PARTS)]
        with ProcessPoolExecutor(WORKERS, initializer=_offline) as pool:
            read = dict(zip([job[:2] for job in jobs], pool.map(returns_of, jobs)))
    for index in INDEXES:
        whole: dict = {}
        for part in range(PARTS):
            for place, some in read[(index, part)].items():
                whole.setdefault(place, {}).update(some)
        moved = {place: one_by_one({key: pair[0] for key, pair in some.items()}, {key: pair[1] for key, pair in some.items()}) for place, some in whole.items()}

        settings = run_settings.for_index(index)
        months_of = {key: [month for month in settings.months if key in settings.members[month.label]] for key, _ in spans}
        universe, group = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet")), columns=["month", "ticker", "sic"]), {}
        for row in universe.itertuples():
            if isinstance(row.sic, str) and row.sic.strip():
                group.setdefault(row.month, {})[row.ticker] = row.sic.strip().zfill(4)[:2]
        size = {(label, key): sum(1 for code in codes.values() if code == codes[key]) for label, codes in group.items() for key in months_of if key in codes}
        reached: dict = {back: {} for back in set(LOOK_BACK.values())}
        for back, by_entry in reached.items():
            for key, span in spans:
                days = set(looks_back_over([month.as_of for month in months_of[key]], span, months=back))
                for month in months_of[key]:
                    if month.as_of in days:
                        by_entry.setdefault(month.entry.isoformat(), {})[key] = month.label
        own = Index(moved, reached, size)

        paths_of = {path.stem.removesuffix(f"_{index}"): path for some in ("ws_06", "ws_02") for path in sorted((WORKSTREAMS / some / "results").glob(f"WS*_{index}.json"))}
        paths_of.update({name: WORKSTREAMS / "phase-1" / "results" / f"{name}_{index}.json" for name in NULLS})
        entries = {name: own.of_report(name, json.loads(path.read_text(encoding="utf-8")), index) for name, path in paths_of.items()}
        test = json.loads((WORKSTREAMS / "phase-1" / "results" / "ws00_h2016.json").read_text(encoding="utf-8"))["indexes"][index]
        primary = test["primary_test"]
        months = [month.entry.isoformat() for month in settings.months][:primary["n_dates"]]
        entries["WS00-H2016"] = {"id": "WS00-H2016", "reads": test["reading"], "has_a_verdict_at_its_tier": True, "months_from_to": [months[0], months[-1]], "headline_21": own.judged(
            "WS00-H2016", 21, {day: H2016_NAMES[index] for day in months}, mean=primary["mean_ic"], sd=primary["sd"], t=primary["t"], n_eff=primary["n_dates"], students_bar=primary["students_bar"],
            noise_bar=primary["noise_bar"], clears=primary["clears_both"])}
        verdicts = {name: entry for name, entry in entries.items() if entry["has_a_verdict_at_its_tier"]}
        summary = {"entries": len(entries), "verdicts": len(verdicts), "headline_verdicts_that_could_change": [name for name, entry in verdicts.items() if entry["headline_21"]["the_verdict_could_change"]],
                   "headline_means_whose_side_could_change": [name for name, entry in entries.items() if entry["headline_21"]["its_side_could_change"]],
                   "discovery_signs_that_could_change": [name for name, entry in entries.items() if entry.get("discovery_21", {}).get("its_sign_could_change")],
                   "fixed_offsets_that_could_change": [f"{name} {hold}" for name, entry in entries.items() for hold in (63, 126) if entry.get(f"fixed_offset_{hold}", {}).get("the_verdict_could_change")]}
        out["indexes"][index] = {"member_holds_whose_return_differs": _moved(moved), "every_place_moved": {f"{entry} {hold}": found for (entry, hold), found in sorted(moved.items()) if found},
                                 "feature_months_reached": {str(back): sum(map(len, by_entry.values())) for back, by_entry in sorted(reached.items())}, "entries": entries, "summary": summary}
        print(index, out["indexes"][index]["member_holds_whose_return_differs"], out["indexes"][index]["feature_months_reached"])
        for name, entry in entries.items():
            head = entry["headline_21"]
            print(f"{index} {name:16s} mean {head['mean_ic']:+.4f} by at most {head['the_mean_moves_by_at_most']:.4f} ({head['of_it_from_the_returns']:.5f} returns) | t {head['t']:+.2f}: {head['t_lowest']:+.2f} to "
                  f"{head['t_highest']:+.2f} | bars {head['students_bar']:.2f} {head['noise_bar']:.2f} (moves {head['the_noise_bar_moves_by_at_most']:.3f}) | could change: {head['the_verdict_could_change']}")
        print(index, json.dumps(summary))
    out["a_verdict_could_still_change"] = {index: one["summary"]["headline_verdicts_that_could_change"] for index, one in out["indexes"].items()}
    print(results.write_new(RESULT, out, default=str).name, "a verdict could still change:", out["a_verdict_could_still_change"], Counter(len(some) for some in out["a_verdict_could_still_change"].values()).total())


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        from research.lab import paths
        from research.lab0 import guard

        guard.use_scratch(paths.scratch_db())
        main()
