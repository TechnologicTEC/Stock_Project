"""
THE SIX FAULTS THE REVIEW PLANTED AND NO CHECK SAW (research/reviews/returns/results/plants.json, `missed`), PLANTED AGAIN AND PUT TO THE STANDING SECOND READING (the owner, 27
Dec 2026: "in copies only. Each must now be seen, with an honest control passing beside each"). Each is planted by the review's own code (plants.copies), in COPIES of the
lab's tables in a folder that is thrown away. Both layers of returns_second_reading.py are asked: the tables, and the lab's days on the price files, read through the copies.

THE CONTROL beside each: the same tables copied the same way with nothing planted, and the lab's doors made to read those copies. It must say nothing of the key. A check that
refuses every copy proves nothing.

No call is made. A plant not seen by both layers, or a control that does not pass, stops the script with no result.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.returns_second_reading_plants
"""
from __future__ import annotations

import dataclasses
import json
import shutil
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "returns_second_reading_plants.json"
WORKERS = 4


def the_six() -> list[tuple[str, str]]:
    """(what, key) of each plant the review records as missed by every check."""
    from research.reviews.returns import plants

    missed = json.loads((Path(plants.__file__).resolve().parent / "results" / "plants.json").read_text(encoding="utf-8"))["missed"]
    return [(what, key) for what, key, _, _ in plants.PLANTS if what in missed]


def unchanged(files, folder: Path) -> dict:
    """Copies of the same tables with nothing planted, in the shape plants.copies gives."""
    (folder / "phase-1").mkdir()

    def copy(path: Path, to: Path) -> Path:
        return Path(shutil.copyfile(path, to / path.name))

    closes = copy(files.spin_off_factors[-1], folder)
    other = dataclasses.replace(files, fixes=copy(files.fixes, folder / "phase-1"), no_list=copy(files.no_list, folder / "phase-1"), days_ruled=copy(files.days_ruled, folder), spin_off_factors=(*files.spin_off_factors[:-1], closes))
    return {"files": other, "ruled": copy(HERE / "returns_b_ruled.csv", folder), "terms": copy(HERE / "returns_b_terms.csv", folder), "tables": folder / "phase-1", "folder": folder}


def said(made: dict, key: str) -> dict:
    """What each layer says of one key, read through the copies; and how many lines the first layer has of other keys."""
    from research.reviews.returns import plants
    from research.workstreams.phase_2 import returns_second_reading as reading

    other = reading.second()
    mine = {at: one for at, one in other.items() if at[0] == key}
    every = reading.differences(reading.places(made["files"], ruled=made["ruled"], terms=made["terms"]), other)
    with plants.read_through(made):
        try:
            days = reading.wrong_days(reading.lab_days(set(mine)), mine)
        except ValueError as refused:                     # the price door itself refuses the copies
            days = [f"the door: {refused}"]
    return {"the_tables": [line for line in every if line.startswith(f"{key} ")], "the_labs_days": days, "lines_of_other_keys": sorted(line for line in every if not line.startswith(f"{key} "))}


def one(asked: tuple[str, str]) -> dict:
    from research.lab import prices
    from research.reviews.returns import plants

    what, key = asked
    files = prices.default_files()
    with tempfile.TemporaryDirectory() as folder:
        control = said(unchanged(files, Path(folder)), key)
    with tempfile.TemporaryDirectory() as folder:
        fault = said(plants.copies(what, files, Path(folder)), key)
    return {"plant": what, "key": key, "control": control, "planted": fault, "the_control_passes": not control["the_tables"] and not control["the_labs_days"],
            "seen_in": [layer for layer in ("the_tables", "the_labs_days") if fault[layer] and not control[layer]], "says_nothing_new_of_other_keys": fault["lines_of_other_keys"] == control["lines_of_other_keys"]}


def main() -> None:
    from research.lab import engine_pin, results
    from research.workstreams.phase_2.market_caps_returns import _offline

    six = the_six()
    with ProcessPoolExecutor(WORKERS, initializer=_offline) as pool:
        out = list(pool.map(one, six))
    for row in out:
        print(row["plant"], "| control passes", row["the_control_passes"], "| seen in", row["seen_in"], "| nothing new of others", row["says_nothing_new_of_other_keys"], "|", (row["planted"]["the_labs_days"] or ["-"])[0][:120])
    if len(out) != 6 or not all(row["the_control_passes"] and len(row["seen_in"]) == 2 and row["says_nothing_new_of_other_keys"] for row in out):
        raise SystemExit("a plant was not seen by both layers, or a control did not pass")
    print(results.write_new(RESULT, {"what_it_is": __doc__, "run": engine_pin.stamp(), "plants": out}, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        from research.lab import paths
        from research.lab0 import guard

        guard.use_scratch(paths.scratch_db())
        main()
