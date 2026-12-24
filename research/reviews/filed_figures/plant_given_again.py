"""
THE PLANT "GIVEN AGAIN", A SECOND DRAW. NO RETURN IS READ, NO ENTRY IS RUN, NO CALL IS MADE. Nothing of the lab is changed
on disk.

WHY. In plant_lookahead.py's draw (results/plant_lookahead.json) the fault "given again" changed no row in any of its 12
sets, so neither check was tested by it: of the ways to put twelve months together for a period end, those 12 sets have
only one, or all of theirs were made public on one day. This script looks for the sets the fault does change, and draws
from them. Its rule was committed before it was run.

WHAT IT DOES. The fault is plant_lookahead's own (`fault("given again")`: for a period end, the way made public LAST is
kept, under the day of the first). Every set of filings that stands for a member of an index in any month is made with
the fault and held to the table's rows: the sets whose rows change are counted, with the number of rows. From those that
also stand for a member on one of check 4's own days, SETS an index are drawn by SEED, and for each the two checks are run
as plant_lookahead.a_maker runs them (check 4 on its own days for the set, check 1 in every month of the test window the
set stands for the name), with what the fault would cost in figures handed.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.filed_figures.plant_given_again
"""
from __future__ import annotations

import random
from collections import Counter
from pathlib import Path

from research.reviews.filed_figures import plant_lookahead as plant

RESULT = Path(__file__).resolve().parent / "results" / "plant_given_again.json"
SEED, SETS, WORKERS = plant.SEED, plant.SETS, plant.WORKERS
FAULT = "given again"


def rows_changed(job: tuple) -> int:
    """How many rows of one set of filings are in the table and not in the faulty maker's, or the other way round."""
    index, parts = job
    from research.lab import filed_figures as filed
    from research.workstreams.phase_2 import filed_figures_make as make

    facts, accepted = make.read_parts(parts)
    if facts is None:
        return 0
    with plant.fault(FAULT):
        made = plant._made(parts, facts, accepted)

    def plain(frame) -> set:
        return {tuple("" if value != value else str(value) for value in row) for row in frame[list(filed.COLUMNS)].itertuples(index=False)}

    return len(plain(made) ^ plain(plant._rows_of(index, filed.name_of(parts))))


def main() -> None:
    from concurrent.futures import ProcessPoolExecutor

    from research.lab import company_numbers as numbers
    from research.lab import filed_figures as filed
    from research.lab import paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    out: dict = {"what_it_is": __doc__, "no_return_read": True, "seed": SEED, "indexes": {}, "jobs": []}
    jobs = []
    for index in plant.INDEXES:
        held = plant._of(index)
        settings, source = held["settings"], held["source"]
        own_days, every, on_a_day = set(plant._drawn_days(index)), {}, {}
        for month in settings.months:
            for key in settings.members[month.label]:
                parts = tuple(numbers.filings_for(key, month.as_of, month.entry, source.today, source.earlier, source.carried))
                if parts:
                    every.setdefault(parts, key)
                    if month.as_of in own_days:
                        on_a_day.setdefault(parts, key)
        asked = sorted(every, key=filed.name_of)
        with ProcessPoolExecutor(WORKERS, initializer=plant._start_worker) as pool:
            changed = dict(zip(asked, pool.map(rows_changed, [(index, parts) for parts in asked], chunksize=8)))
        bitten = [parts for parts in asked if changed[parts]]
        to_draw = [parts for parts in bitten if parts in on_a_day]
        chosen = random.Random(f"{SEED} {index} given again").sample(to_draw, min(SETS, len(to_draw)))
        jobs += [(FAULT, index, parts, on_a_day[parts], []) for parts in chosen]
        out["indexes"][index] = {"sets of filings": len(asked), "sets whose rows the fault changes": len(bitten),
                                 "rows changed in them": int(sum(changed[parts] for parts in bitten)),
                                 "of those sets, on one of check 4's days": len(to_draw), "drawn": [filed.name_of(parts) for parts in chosen]}
        print(index, {word: n for word, n in out["indexes"][index].items() if word != "drawn"}, flush=True)
    with ProcessPoolExecutor(WORKERS, initializer=plant._start_worker) as pool:
        out["jobs"] = list(pool.map(plant.a_maker, jobs))
    seen: Counter = Counter()
    for one in out["jobs"]:
        seen["jobs"] += 1
        seen["jobs in which the helper hands something else"] += one["cost"]["handed another figure, year before or zero"] > 0
        seen["seen by check 4 on its own days"] += one["check 4"]["its own days that differ"] > 0
        seen["seen by check 1"] += one["check 1"].get("left unexplained", 0) > 0
    out["in_short"] = dict(seen)
    print(results.write_new(RESULT, out, default=str).name, dict(seen))


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
