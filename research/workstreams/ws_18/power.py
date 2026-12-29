"""What each of WS-18's tests could see: how often each entry would have cleared its bars, had its true rank IC been 0.01, 0.02, 0.03 or 0.05. Written and committed after the six runs, when every
report was known, and before any of these chances was looked at.

NO ENTRY IS RUN AND NO RETURN IS READ. The inputs are the six committed reports: each month's rank IC at 21 trading days, and the bars each report holds.

THE METHOD AND THE LINES ARE WS-02's, unchanged (research/workstreams/ws_02/power.py, whose own function works out each row), so the two workstreams' figures can be set side by side:
  the bar               the higher of the two at the entry's own tier: 5% for tier A, 0.5% for tier B
  by_formula            the chance that t is above the bar, months taken as independent of each other and normal, from the spread of the entry's own months and their number
  by_recorded_months    the entry's own months, their mean taken out and the true IC put in, drawn again 20,000 times in circular blocks of 6
The mean that was measured does not go in. Only a t above the bar on the predicted side counts. The other rules of PROGRAM.md Section 6.4 are not in it, so a chance of being promoted is lower.
A tier B entry's clause in the S&P 400 asks for both bars at 5%, so its chance is given too. A tier A entry's clause asks only for the sign.

THE WORDS, of a true rank IC and one entry:
  "almost surely seen"  both chances are 95% or more (WS-02's file calls this "ruled out")
  "mostly missed"       both are under 50%
  "neither"             anything else

    (from the working copy's top) python -m research.workstreams.ws_18.power
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np
import yaml

from research.workstreams.ws_02.power import BLOCKS, MOSTLY_MISSED, TRUE_ICS, of_one_row
from research.workstreams.ws_02.power import RULED_OUT as SURE
from research.workstreams.ws_02.power import word_for

ROOT = Path(__file__).resolve().parents[3]
RUNS = ROOT / "research" / "workstreams" / "ws_18" / "results"
RESULT = RUNS / "power.json"
SEED = 1_829_2026
WORDS = {"ruled out": "almost surely seen", "mostly missed": "mostly missed", "neither": "neither"}


def entries() -> dict[str, str]:
    """{entry: its registered tier}, in the registry's order."""
    listed = yaml.safe_load((ROOT / "research" / "registry" / "ws_18.yaml").read_text(encoding="utf-8"))["questions"]
    return {entry["id"]: entry["tier"] for entry in listed}


def report(name: str, index: str) -> dict:
    return json.loads((RUNS / f"{name}_{index}.json").read_text(encoding="utf-8"))


def _row(name: str, index: str, tier: str, rng) -> dict:
    one = of_one_row(report(name, index)["by_horizon"]["21"]["ic"], tier, rng)
    return {**one, "word": {true: WORDS[word_for(one["by_formula"][true], one["by_recorded_months"][true])] for true in one["by_formula"]}}


def worked_out() -> dict:
    rng = np.random.default_rng(SEED)
    return {name: {"tier": tier, "sp500": _row(name, "sp500", tier, rng), "sp400_at_5_percent": _row(name, "sp400", "A", rng) if tier == "B" else None} for name, tier in entries().items()}


def main() -> None:
    from research.lab import results

    each = worked_out()
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, check=True, text=True).stdout.strip()
    path = results.write_new(RESULT, {
        "what_it_is": "how often each entry would clear its own tier's bars at a supposed true rank IC; the method and the words are this script's own text",
        "commit": commit, "no_return_read": True, "seed": SEED, "blocks": BLOCKS, "true_ics": list(TRUE_ICS), "almost_surely_seen_at": SURE, "mostly_missed_under": MOSTLY_MISSED, "each": each})
    print(path.name)
    for name, one in each.items():
        for index in ("sp500", "sp400_at_5_percent"):
            if row := one[index]:
                print(name, one["tier"], index, f"bar {row['bar']:.2f}", " ".join(f"{true}: {100 * row['by_formula'][true]:.1f}/{100 * row['by_recorded_months'][true]:.1f} {row['word'][true]};"
                                                                                 for true in row["by_formula"]), "80% at", round(row["true_ic_for_a_chance_of"]["80%"], 3))


if __name__ == "__main__":
    from research.lab import paths, pull
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    with pull.no_network():
        main()
