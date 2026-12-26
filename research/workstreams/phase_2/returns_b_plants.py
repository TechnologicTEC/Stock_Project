"""
THREE FAULTS PLANTED, TO SHOW THAT THE CHECKS ON THE PRICES SEE EACH (the owner, 26 Dec 2026): "Plant one missed hand-out, one event taken out twice and one stock
dividend read as cash." Each is planted in COPIES of the lab's own tables, in a folder that is thrown away; the lab's doors then read the copies, for the one key, and the
checks' own functions are asked. Beside the three, the same key with nothing planted must pass every one: a check that refuses everything proves nothing.

  a missed hand-out            Yum, 1 Nov 2016: its row is taken out of spin_offs_in_no_list.csv
  an event taken out twice     Pentair, 1 May 2018: the engine's factor for nVent is squared
  a stock dividend as cash     Commerce Bancshares, 30 Nov 2016: its split row is taken out, and 1.05 dollars are taken out with the quarter's 0.225

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.returns_b_plants
"""
from __future__ import annotations

import dataclasses
import json
import tempfile
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "returns_b_plants.json"
PLANTS = {"a missed hand-out": ("YUM", "2016-11-01"), "an event taken out twice": ("PNR", "2018-05-01"), "a stock dividend read as cash": ("CBSH", "2016-11-30")}


def without(path: Path, start: str, folder: Path) -> Path:
    """A copy of a table without the one row that begins so."""
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    kept = [line for line in lines if not line.startswith(start)]
    if len(kept) != len(lines) - 1:
        raise ValueError(f"{path.name}: {len(lines) - len(kept)} rows begin {start!r}, not one")
    out = folder / path.name
    out.write_text("".join(kept), encoding="utf-8")
    return out


def planted(what: str, files, folder: Path):
    if what == "a missed hand-out":
        return dataclasses.replace(files, no_list=without(files.no_list, "YUM,2016-11-01", folder))
    if what == "an event taken out twice":
        body = json.loads(files.spin_off_factors[-1].read_text(encoding="utf-8"))
        for one in body["each"]:
            if one["key"] == "PNR":
                one["the_engines_spin_off_factor"] **= 2
        twice = folder / "factors.json"
        twice.write_text(json.dumps(body), encoding="utf-8")
        return dataclasses.replace(files, spin_off_factors=(*files.spin_off_factors[:-1], twice))
    if what == "a stock dividend read as cash":
        table = folder / files.days_ruled.name
        table.write_text(files.days_ruled.read_text(encoding="utf-8") + "CBSH,2016-11-30,once,1,1.275,1.003989,planted,planted,planted\n", encoding="utf-8")
        return dataclasses.replace(files, fixes=without(files.fixes, "CBSH,2016-11-30", folder), days_ruled=table)
    raise ValueError(what)


def asked(key: str, day: str, before) -> dict:
    """What each check says of one key, read through the doors as they stand: True where it passes."""
    from research.workstreams.phase_2 import returns_b_every_key as every
    from research.workstreams.phase_2 import returns_carried, returns_events, returns_opposite

    import pandas as pd

    at = {(key, row["day"]): row for row in returns_carried.of_key((key, (key,)))}
    bar = at[key, date.fromisoformat(day)]
    gaps = [one for one in returns_events.ruled_gaps(at) if one["key"] == key]
    ruled = {(one["key"], one["day"]) for one in gaps}
    engine, named = returns_opposite.factors(), returns_opposite.ruled_events()
    seen = {place: returns_opposite.what_of(row, named.get(place), engine.get(place), None, None)[0] for place, row in at.items() if abs(row["left"] - 1) > returns_opposite.LEFT and place in named}
    after = pd.DataFrame(every.of_key(key), columns=["key", "day", *every.FIGURES])
    changed = every.changed(before[before["key"] == key], after)
    as_ruled = {(one["key"], date.fromisoformat(one["day"])): at[one["key"], date.fromisoformat(one["day"])]["carried"] * at[one["key"], date.fromisoformat(one["day"])]["raw"]
                / at[one["key"], date.fromisoformat(one["day"])]["raw_before"] - one["gap"] for one in gaps}
    held = every.held(changed, as_ruled, {(key, row["day"]): row["returns"] for row in after.to_dict("records")})
    return {"the_labs_day": round(bar["carried"] * bar["raw"] / bar["raw_before"] - 1, 4), "the_gap": round(next(one["gap"] for one in gaps if one["day"] == day), 4),
            "returns_events": not returns_events.still_wrong(gaps, ruled), "returns_opposite": not any(what.startswith("TWICE") for what in seen.values()),
            "every_key": not (held["changed_and_no_ruling_names_it"] or held["ruled_and_not_changed"] or held["changed_and_not_as_ruled"])}


def main() -> None:
    import pandas as pd

    from research.lab import engine_pin, paths, prices, results
    from research.lab0 import guard
    from research.workstreams.phase_2 import returns_carried

    guard.use_scratch(paths.scratch_db())
    returns_carried._start()
    before, files = pd.read_parquet(paths.scratch_db().parent / "returns_part_b_before.parquet"), prices.default_files()
    out: dict = {}
    for what, (key, day) in PLANTS.items():
        plain = asked(key, day, before)
        with tempfile.TemporaryDirectory() as folder:
            other = planted(what, files, Path(folder))
            engine = prices.default_spin_off_factors
            prices.default_files = lambda: other
            try:
                fault = asked(key, day, before)
            finally:
                prices.default_files = lambda: files
                assert prices.default_spin_off_factors is engine
        out[what] = {"key": key, "day": day, "nothing_planted": plain, "planted": fault, "seen_by": [name for name in ("returns_events", "returns_opposite", "every_key") if plain[name] and not fault[name]]}
        print(what, "| plain", plain, "| planted", fault, "| seen by", out[what]["seen_by"])
    if not all(one["seen_by"] for one in out.values()) or not all(all(one["nothing_planted"][name] for name in ("returns_events", "returns_opposite", "every_key")) for one in out.values()):
        raise SystemExit("a planted fault was not seen, or a key with nothing planted did not pass")
    print(results.write_new(RESULT, {"what_it_is": __doc__, "run": engine_pin.stamp(), "plants": out}, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
