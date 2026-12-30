"""What each of WS-18's results leaves possible: the true rank ICs that an entry's recorded months are consistent with. Written and committed after the six runs, when every report was known, and
before any of these intervals was looked at.

NO ENTRY IS RUN AND NO RETURN IS READ. The inputs are the six committed reports (each month's rank IC at 21 trading days) and the noise t values that each run saved beside its report.

THIS IS ANOTHER QUESTION THAN power.py's. That one asks what a test could see, before its result is known. This one asks which true rank ICs the months fit, once it is. An interval is no new test
and changes no verdict.

THE METHOD AND THE WORDS ARE THOSE OF WS-02's REVIEW, unchanged, with its own functions (research/reviews/ws_02/left_possible.py, whose text has the arithmetic). Three intervals round the mean:
  by_students_t             with the two-sided point of Student's t
  by_the_noise_bars_width   with the |t| that the same share of the run's own noise features are beyond. The report's noise bars must come back from the saved values, or the script stops
  by_blocks                 the months drawn again 20,000 times in circular blocks of 6; the wider of the plain and the studentised interval at each end
Of a supposed true rank IC: "inside" is inside all three, "outside" is outside all three, "at the edge" is anything else. The sizes: 0, 0.01, 0.02, 0.03 and 0.05.

EACH ENTRY BY ITSELF AT 95% IS THE MAIN READING. Beside it, all three entries of an index read at once: each at a level of 1 - 0.05 / 3, where WS-02 had eight entries and 0.05 / 8. The 5% noise
width reads the first noise features, as the report's 5% bar does; the wider one reads all 20,000.

    (from the working copy's top) python -m research.workstreams.ws_18.left_possible
"""
from __future__ import annotations

import json
import math
import subprocess

import numpy as np

from research.reviews.ws_02 import left_possible as theirs
from research.workstreams.ws_18 import power

RESULT = power.RUNS / "left_possible.json"
INDEXES = ("sp500", "sp400")
SIZES = theirs.SIZES
ALONE, AT_ONCE = "95%", "all three at once"
WAYS = ("by_students_t", "by_the_noise_bars_width", "by_blocks")
SEED = 1_830_2026


def read(report: dict) -> tuple[np.ndarray, np.ndarray, int]:
    """The months, the run's noise t values at 21 days in the order drawn, and how many of them the 5% bar reads. An error where the report's own t or bars do not come back."""
    ic = report["by_horizon"]["21"]["ic"]
    months = np.array([ic["by_date"][day] for day in sorted(ic["by_date"])], dtype="float64")
    t = float(months.mean() / (months.std(ddof=1) / math.sqrt(len(months))))
    if len(months) != ic["n_dates"] or abs(t - ic["both_bars"]["t"]) > 1e-9 or abs(float(months.mean()) - ic["mean"]) > 1e-12:
        raise ValueError("the recorded mean or t does not come back from the report's months")
    saved = json.loads((power.ROOT / report["noise_t_values"]["file"]).read_text(encoding="utf-8"))
    text = saved["t_in_ten_thousandths"][theirs.NOISE_ROW].split()
    if "-" in text:
        raise ValueError("a noise feature has no t")
    noise, first = np.array([int(one) for one in text], dtype="float64") / 10_000.0, int(saved["the_5_percent_bar_reads_the_first"])
    for mine, bar in ((theirs.size_a_share_are_beyond(noise[:first], 0.05), ic["both_bars"]["noise_bar"]), (theirs.size_a_share_are_beyond(noise, 0.005), ic["tier_b"]["noise_bar"])):
        if abs(mine - bar) > theirs.NOISE_BAR_WITHIN:
            raise ValueError(f"the noise bar made again from the saved values is {mine}, and the report's is {bar}")
    return months, noise, first


def of_one(months: np.ndarray, noise: np.ndarray, first: int, rng, *, at_once: int) -> dict:
    """One entry in one index. at_once: how many entries are read together."""
    n, mean = len(months), float(months.mean())
    se = float(months.std(ddof=1)) / math.sqrt(n)
    levels = {ALONE: theirs.LEVEL, AT_ONCE: 1.0 - (1.0 - theirs.LEVEL) / at_once}
    drawn = theirs.by_blocks(months, theirs.MAIN_BLOCKS, rng, levels)
    out = {"months": n, "mean": mean, "sd": se * math.sqrt(n), "se": se}
    for name, level in levels.items():
        student, wide = theirs.students_point(level, n), theirs.size_a_share_are_beyond(noise[:first] if name == ALONE else noise, 1.0 - level)
        out[name] = {"by_students_t": [mean - student * se, mean + student * se], "by_the_noise_bars_width": [mean - wide * se, mean + wide * se], "by_blocks": drawn[name]["wider"]}
        out[name]["the_widest"] = [min(out[name][way][0] for way in WAYS), max(out[name][way][1] for way in WAYS)]
    return out


def word(one: dict, level: str, size: float) -> str:
    return theirs.word_for(size, [one[level][way] for way in WAYS])


def main() -> None:
    from research.lab import results

    theirs.check_of_itself()
    names, rng, each = list(power.entries()), np.random.default_rng(SEED), {}
    for name in names:
        each[name] = {}
        for index in INDEXES:
            one = of_one(*read(power.report(name, index)), rng, at_once=len(names))
            each[name][index] = {**one, "word": {level: {str(size): word(one, level, size) for size in SIZES} for level in (ALONE, AT_ONCE)}}
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=power.ROOT, capture_output=True, check=True, text=True).stdout.strip()
    path = results.write_new(RESULT, {
        "what_it_is": "the true rank ICs that each entry's recorded months are consistent with, three ways, in both indexes; the method and the words are this script's own text",
        "commit": commit, "no_return_read": True, "seed": SEED, "draws": theirs.DRAWS, "blocks": theirs.MAIN_BLOCKS, "sizes": list(SIZES), "entries_at_once": len(names), "each": each})
    print(path.name)
    for name in names:
        for index in INDEXES:
            one = each[name][index]
            for level in (ALONE, AT_ONCE):
                print(name, index, level, f"mean {one['mean']:+.4f}", " ".join(f"[{one[level][way][0]:+.4f}, {one[level][way][1]:+.4f}]" for way in WAYS), one["word"][level])


if __name__ == "__main__":
    from research.lab import paths, pull
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    with pull.no_network():
        main()
