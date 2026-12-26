"""
THE REVIEW OF THE RETURNS FIXES, STEP 6: FAULTS PLANTED THAT PART B DID NOT TRY (method.md, committed before this was written). Each is planted in COPIES of the
lab's tables in a folder that is thrown away. The lab's doors and its checks' own functions then read the copies, for the one key. First the same key with
nothing planted. A plant is SEEN by a check when the check says something of it that it does not say of the control; it is MISSED when none does.

WHAT IS ASKED, for the one key (as the lab's own returns_b_plants.py asks, and more):
  the door           the price door's own error, where it refuses the copies
  returns_events     the ruled days that are not as a holder's day is (still_wrong)
  returns_opposite   what it calls each day of the key on which something is taken out and a table names it (what_of): "TWICE OR ANOTHER AMOUNT" is its alarm
  every_key          the comparison with `before`, held to the ruled rows (held): a day changed that none names, a ruled day not changed, one not as ruled
and, shown and held by no check: the lab's day, what momentum reads and the share-count factor on the day.

WHAT WAS DONE OTHER THAN AS THE METHOD SAYS (said, not hidden):
  - returns_same_company is not asked: it compares the keys of one company, and no plant here is on a key that has another.
  - the pull's own check of a first close is not asked: it reads the answers saved by the pull, and a plant in the result file does not touch them. Nothing
    runs it again after the pull, so it cannot see a close changed afterwards. That is said as a finding, not tested.
  - RUN AGAIN, with two plants added after the first run was read (its result is kept as plants_run1.json). The first run's three forms of the wrong day were
    all stopped by the door, and only because the copy kept the step measured on the right day (0.9999) where the wrong day's is 1.0000: a row really made on
    the wrong day would carry that day's step. So a fourth form writes the step the file holds on the wrong day. And the door refuses a split row that scales
    a price and no count, so "a stock dividend in the price and not in the share count" could not be planted that way: a second form puts the new shares in
    the table of days as ruled and leaves the split row out, which the door allows. The first eleven are run again unchanged.
  - RUN A THIRD TIME, with one more plant (the second run is kept as plants_run2.json). The fourth form of the wrong day was seen, by 0.17 points over the
    events check's line of half a point, and for a reason of the plant alone: its factor was left on the closes of the right day. A pull really made for the
    wrong day would hold that day's closes of both companies. The fifth form writes those. The first thirteen are run again unchanged.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.returns.plants
"""
from __future__ import annotations

import copy
import dataclasses
import json
import tempfile
from contextlib import contextmanager
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
PHASE_2 = HERE.parents[1] / "workstreams" / "phase_2"
PLANTS = [  # (what, key, the ruled day, the day to look at)
    ("the wrong day: in the fix table alone", "PNR", "2018-05-01", "2018-05-02"),
    ("the wrong day: in the fix table and the file of closes", "PNR", "2018-05-01", "2018-05-02"),
    ("the wrong day: in every table, the ruled rows too", "PNR", "2018-05-01", "2018-05-02"),
    ("a wrong ratio, far off (ZD, one for one): in the factor alone", "ZD", "2021-10-08", "2021-10-08"),
    ("a wrong ratio, far off (ZD, one for one): in the terms and the factor", "ZD", "2021-10-08", "2021-10-08"),
    ("a wrong ratio, near (JCI, one for eleven): in the factor alone", "JCI", "2016-10-31", "2016-10-31"),
    ("a wrong ratio, near (JCI, one for eleven): in the terms and the factor", "JCI", "2016-10-31", "2016-10-31"),
    ("a stock dividend in the price and not in the share count", "CBSH", "2016-11-30", "2016-11-30"),
    ("a stock dividend in the share count and not in the price", "CBSH", "2016-11-30", "2016-11-30"),
    ("a wrong company's close, far off (KAR's own for IAA's)", "KAR", "2019-06-28", "2019-06-28"),
    ("a wrong company's close, near (4 dollars under Embecta's)", "BDX", "2022-04-01", "2022-04-01"),
    ("the wrong day: a row made on the wrong day, with that day's step, in every table", "PNR", "2018-05-01", "2018-05-02"),
    ("a stock dividend in the returns alone: new shares in the table of days as ruled and no split row", "CBSH", "2016-11-30", "2016-11-30"),
    ("the wrong day: a row made on the wrong day, with that day's step and both closes of that day, in every table", "PNR", "2018-05-01", "2018-05-02"),
]


def step_on(key: str, day: str, files) -> float:
    """The step the fully adjusted file holds on a day, as the lab measures it: what a row made on that day would carry."""
    from research.lab import prices

    return prices.series_step(key, date.fromisoformat(day), files)["fully_adjusted_step"]


def rewritten(text: str, start: str, new_start: str) -> str:
    """A table's text with the one row that begins `start` made to begin `new_start`. Not exactly one such row is an error."""
    lines = text.splitlines(keepends=True)
    found = [at for at, line in enumerate(lines) if line.startswith(start)]
    if len(found) != 1:
        raise ValueError(f"{len(found)} rows begin {start!r}, not one")
    lines[found[0]] = new_start + lines[found[0]][len(start):]
    return "".join(lines)


def closes_with(body: dict, key: str, day: str, *, close: float | None = None, rate: str | None = None, in_the_terms: bool = False, new_day: str | None = None, parent: float | None = None) -> dict:
    """A copy of the result file of the closes with one event changed: another close on the day, another rate (in the factor alone, or written as the rate too),
    another day, or another close of the parent. The factor is the engine's, as the pull would have written it from what the copy holds: the parent's close over
    that and rate x the new close."""
    from research.reviews.returns.own_days import number

    out = copy.deepcopy(body)
    for one in out["each"]:
        if one["key"] == key and one["day"] == day:
            if close is not None:
                one["the_check"]["close_on_the_day"] = close
            if parent is not None:
                one["the_series"]["close_as_traded_on_the_day"] = parent
            parent = one["the_series"]["close_as_traded_on_the_day"]
            one["the_engines_spin_off_factor"] = parent / (parent + number(rate or one["rate_after_the_day"]) * one["the_check"]["close_on_the_day"])
            if rate is not None and in_the_terms:
                one["rate_after_the_day"] = rate
            if new_day is not None:
                one["day"] = new_day
            return out
    raise ValueError(f"{key} {day} is not in the file of closes")


def copies(what: str, files, folder: Path) -> dict:
    """The copies of one plant: {"files": the lab's Files on the copies, "ruled": a ruled table or None, "terms": the same, "closes": the file of closes}."""
    text = {name: path.read_text(encoding="utf-8") for name, path in (("fixes", files.fixes), ("no_list", files.no_list), ("days", files.days_ruled), ("ruled", PHASE_2 / "returns_b_ruled.csv"), ("terms", PHASE_2 / "returns_b_terms.csv"))}
    closes = json.loads(files.spin_off_factors[-1].read_text(encoding="utf-8"))
    if what.startswith("a stock dividend in the returns alone"):
        text["fixes"] = "".join(line for line in text["fixes"].splitlines(keepends=True) if not line.startswith("CBSH,2016-11-30,"))
        text["days"] += f"CBSH,2016-11-30,holder,1.05,0.225,{step_on('CBSH', '2016-11-30', files):.6f},planted,planted,planted\n"
    elif what.startswith("the wrong day: a row made on the wrong day"):
        text["no_list"] = rewritten(text["no_list"], "PNR,2018-05-01,NVT,spin-off factor,0.999900,", f"PNR,2018-05-02,NVT,spin-off factor,{step_on('PNR', '2018-05-02', files):.6f},")
        if "both closes" in what:                # as a pull made for the wrong day would have written it: nVent's close and Pentair's, both of 2 May
            from research.lab import prices
            from research.reviews.returns.own_days import handed_close

            closes = closes_with(closes, "PNR", "2018-05-01", new_day="2018-05-02", close=handed_close("NVT", date(2018, 5, 2)),
                                 parent=prices.series_step("PNR", date(2018, 5, 2), files)["close_as_traded_on_the_day"])
        else:
            closes = closes_with(closes, "PNR", "2018-05-01", new_day="2018-05-02")
        text["ruled"], text["terms"] = rewritten(text["ruled"], "PNR,2018-05-01,", "PNR,2018-05-02,"), rewritten(text["terms"], "PNR,2018-05-01,", "PNR,2018-05-02,")
    elif what.startswith("the wrong day"):
        text["no_list"] = rewritten(text["no_list"], "PNR,2018-05-01,", "PNR,2018-05-02,")
        if "alone" not in what:
            closes = closes_with(closes, "PNR", "2018-05-01", new_day="2018-05-02")
        if "every table" in what:
            text["ruled"], text["terms"] = rewritten(text["ruled"], "PNR,2018-05-01,", "PNR,2018-05-02,"), rewritten(text["terms"], "PNR,2018-05-01,", "PNR,2018-05-02,")
    elif "ZD" in what or "JCI" in what:
        key, day, wrong, right = ("ZD", "2021-10-08", "1", "1/3") if "ZD" in what else ("JCI", "2016-10-31", "1/11", "1/10")
        both = "terms and the factor" in what
        closes = closes_with(closes, key, day, rate=wrong, in_the_terms=both)
        if both:
            start = next(line for line in text["terms"].splitlines() if line.startswith(f"{key},{day},"))
            if f",{right},new," not in start:
                raise ValueError(f"{key}: the terms' row does not hold the rate {right} where it is looked for")
            text["terms"] = text["terms"].replace(start, start.replace(f",{right},new,", f",{wrong},new,", 1))
    elif what == "a stock dividend in the price and not in the share count":
        text["fixes"] = rewritten(text["fixes"], "CBSH,2016-11-30,,1.05,split 1.05,", "CBSH,2016-11-30,,none,split 1.05,")
    elif what == "a stock dividend in the share count and not in the price":
        text["fixes"] = rewritten(text["fixes"], "CBSH,2016-11-30,,1.05,split 1.05,", "CBSH,2016-11-30,,1.05,as is,")
    elif "KAR" in what:
        closes = closes_with(closes, "KAR", "2019-06-28", close=25.0)
    elif "Embecta" in what:
        closes = closes_with(closes, "BDX", "2022-04-01", close=26.5)
    else:
        raise ValueError(what)
    tables = folder / "phase-1"
    (folder / "results").mkdir()
    tables.mkdir()
    paths = {"fixes": tables / "split_list_fixes.csv", "no_list": tables / "spin_offs_in_no_list.csv", "days": folder / "days_as_ruled.csv", "ruled": folder / "returns_b_ruled.csv", "terms": folder / "returns_b_terms.csv"}
    for name, path in paths.items():
        path.write_text(text[name], encoding="utf-8")
    (folder / "results" / "returns_b_first_closes.json").write_text(json.dumps(closes), encoding="utf-8")
    other = dataclasses.replace(files, fixes=paths["fixes"], no_list=paths["no_list"], days_ruled=paths["days"], spin_off_factors=(*files.spin_off_factors[:-1], folder / "results" / "returns_b_first_closes.json"))
    return {"files": other, "ruled": paths["ruled"], "terms": paths["terms"], "tables": tables, "folder": folder}


@contextmanager
def read_through(made: dict | None):
    """The lab's doors and checks made to read the copies, and put back after. None: nothing planted."""
    from research.lab import prices
    from research.workstreams.phase_2 import returns_b_every_key as every
    from research.workstreams.phase_2 import returns_events, returns_same_company

    kept = (prices.default_files, prices.default_spin_off_factors, prices.default_days_ruled, every.RULED, every.TERMS, returns_events.HERE, returns_same_company.TABLES)
    try:
        if made is not None:
            other = made["files"]
            prices.default_files, prices.default_spin_off_factors, prices.default_days_ruled = (lambda: other), (lambda: other.spin_off_factors), (lambda: other.days_ruled)
            every.RULED, every.TERMS, returns_events.HERE, returns_same_company.TABLES = made["ruled"], made["terms"], made["folder"], made["tables"]
        yield
    finally:
        prices.default_files, prices.default_spin_off_factors, prices.default_days_ruled, every.RULED, every.TERMS, returns_events.HERE, returns_same_company.TABLES = kept


def asked(key: str, day: str, before) -> dict:
    """What the door and each check say of one key, through whatever the doors read now."""
    import pandas as pd

    from research.workstreams.phase_2 import returns_b_every_key as every
    from research.workstreams.phase_2 import returns_carried, returns_events, returns_opposite
    from research.workstreams.phase_2.market_caps_returns import price_facts

    try:
        refused = price_facts(key)["none"]
    except Exception as exc:                     # the door's own error, of any kind, is an answer here
        refused = f"{type(exc).__name__}: {exc}"[:200]
    if refused is not None:
        return {"the_door": refused[:200]}
    at = {(key, row["day"]): row for row in returns_carried.of_key((key, (key,)))}
    gaps = [one for one in returns_events.ruled_gaps(at) if one["key"] == key]
    ruled = {(one["key"], one["day"]) for one in gaps}
    engine, named = returns_opposite.factors(), returns_opposite.ruled_events()
    labels = {str(place[1]): returns_opposite.what_of(row, named.get(place), engine.get(place), None, None)[0] for place, row in at.items() if abs(row["left"] - 1) > returns_opposite.LEFT and place in named}
    after = pd.DataFrame(every.of_key(key), columns=["key", "day", *every.FIGURES])
    changed = every.changed(before[before["key"] == key], after)
    as_ruled = {}
    for one in gaps:
        bar = at.get((one["key"], date.fromisoformat(one["day"])))
        if bar is not None and one["gap"] is not None:
            as_ruled[one["key"], date.fromisoformat(one["day"])] = bar["carried"] * bar["raw"] / bar["raw_before"] - one["gap"]
    held = every.held(changed, as_ruled, {(key, row["day"]): row["returns"] for row in after.to_dict("records")})
    on = after[after["day"] == date.fromisoformat(day)].to_dict("records")
    return {"the_door": None, "returns_events": returns_events.still_wrong(gaps, ruled), "returns_opposite": {when: label for when, label in sorted(labels.items()) if label != "ruled, once" and "vendor" not in label},
            "every_key": {name: [str(place) for place in places] for name, places in held.items() if places},
            "shown": {"the_labs_day": on[0]["returns"] if on else None, "momentum": on[0]["momentum"] if on else None, "a_share_count": on[0]["count"] if on else None}}


def main() -> None:
    import pandas as pd

    from research.lab import paths, prices, results
    from research.workstreams.phase_2 import returns_carried

    returns_carried._start()
    before, files = pd.read_parquet(paths.scratch_db().parent / "returns_part_b_before.parquet"), prices.default_files()
    out, checks = [], ("the_door", "returns_events", "returns_opposite", "every_key")
    for what, key, ruled_day, look_at in PLANTS:
        with read_through(None):
            control = {day: asked(key, day, before) for day in {ruled_day, look_at}}
        with tempfile.TemporaryDirectory() as folder:
            with read_through(copies(what, files, Path(folder))):
                planted = {day: asked(key, day, before) for day in {ruled_day, look_at}}
        seen = [name for name in checks if planted[look_at].get(name) != control[look_at].get(name)]
        clean = control[look_at]["the_door"] is None and not control[look_at]["returns_events"] and not control[look_at]["every_key"] and not any("TWICE" in label for label in control[look_at]["returns_opposite"].values())
        one = {"plant": what, "key": key, "the_control_passes": clean, "seen_by": seen, "missed": not seen,
               "nothing_planted": {day: control[day].get("shown") for day in sorted(control)}, "planted": {day: planted[day].get("shown") for day in sorted(planted)},
               "what_each_said_of_the_plant": {name: planted[look_at].get(name) for name in checks}}
        out.append(one)
        print(f"{what} | control passes {clean} | SEEN BY {seen or 'NONE'} | day {one['nothing_planted'].get(look_at)} -> {one['planted'].get(look_at)} | said: " + json.dumps(one["what_each_said_of_the_plant"], default=str)[:420])
    print(results.write_new(HERE / "results" / "plants.json", {"what_it_is": __doc__, "plants": out, "missed": [one["plant"] for one in out if one["missed"]]}, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        from research.lab import paths
        from research.lab0 import guard

        guard.use_scratch(paths.scratch_db())
        main()
