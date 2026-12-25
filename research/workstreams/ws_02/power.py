"""How often each of WS-02's entries would have cleared its bars, had its true rank IC been 0.01, 0.02, 0.03 or 0.05. Written and
committed before it is run.

NO NEW RETURN IS READ and no entry is run. The inputs are the 16 committed reports: each month's rank IC at 21 trading days, and
the bars each report holds.

THE METHOD IS WS-06's, its review's own functions (research/reviews/ws_06/power_check.py), so the two workstreams' figures can be
set side by side. Of an entry's record only the spread of its months, their number, their order and its bars go in: the mean that
was measured does not.
  the bar               the higher of the two at the entry's own tier: 5% for tier A, 0.5% for tier B
  by_formula            the chance that t is above the bar, months taken as independent of each other and normal. This is the
                        figure WS-06's findings report gives
  by_recorded_months    the entry's own months, their mean taken out and the true IC put in, drawn again 20,000 times in
                        circular blocks of 6. It keeps the order of the months and their shape
Only a t above the bar on the predicted side counts. The signs, the S&P 400 and the FDR step are not in it, so a chance of being
promoted is lower than the chance given here.

THE S&P 400: a tier B entry's clause there asks for both bars at 5%, so its chance is given too. A tier A entry's clause asks
only for the sign.

THE WORDS, settled before any chance is known. Of a true IC, for one entry:
  "ruled out"           both chances are 95% or more: had that been the true IC, the entry would almost surely have cleared
  "mostly missed"       both chances are under 50%: had that been the true IC, "not shown" was still the likelier result
  "neither"             anything else: the chance is given and no word is used
"Ruled out" is of a rank IC that holds on average over these 101 months, for this definition, over the names it covers.

    (from the working copy's top) python -m research.workstreams.ws_02.power
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np
import yaml

from research.reviews.ws_06 import power_check as theirs

ROOT = Path(__file__).resolve().parents[3]
RUNS = ROOT / "research" / "workstreams" / "ws_02" / "results"
RESULT = RUNS / "power.json"
TRUE_ICS = (0.01, 0.02, 0.03, 0.05)
CHANCES = (0.5, 0.8, 0.95)
BLOCKS = "circular blocks of 6"
SEED = 202_2026
RULED_OUT, MOSTLY_MISSED = 0.95, 0.50


def entries() -> dict[str, str]:
    """{entry: its registered tier}, in the registry's order."""
    listed = yaml.safe_load((ROOT / "research" / "registry" / "ws_02.yaml").read_text(encoding="utf-8"))["questions"]
    return {entry["id"]: entry["tier"] for entry in listed}


def word_for(by_formula: float, by_recorded_months: float) -> str:
    if min(by_formula, by_recorded_months) >= RULED_OUT:
        return "ruled out"
    return "mostly missed" if max(by_formula, by_recorded_months) < MOSTLY_MISSED else "neither"


def of_one_row(ic: dict, tier: str, rng) -> dict:
    """One headline row of a report, held to the bars of a tier."""
    months = np.array([ic["by_date"][day] for day in sorted(ic["by_date"])], dtype="float64")
    n, sd = len(months), float(months.std(ddof=1))
    if n != ic["n_dates"] or abs(float(months.mean()) / (sd / n ** 0.5) - ic["both_bars"]["t"]) > 1e-9:
        raise ValueError("the recorded t does not come back from the row's months")
    bars = ic["both_bars"] if tier == "A" else ic["tier_b"]
    bar = max(bars["students_bar"], bars["noise_bar"])
    centred = months - months.mean()
    drawn = centred[theirs.picks(n, BLOCKS, rng)]
    by_formula = {str(true): theirs.chance(true, sd=sd, n=n, bar=bar) for true in TRUE_ICS}
    by_months = {str(true): float((theirs.t_rows(drawn + true) > bar).mean()) for true in TRUE_ICS}
    return {"months": n, "sd": sd, "students_bar": bars["students_bar"], "noise_bar": bars["noise_bar"], "bar": bar,
            "mean_ic_at_which_t_is_the_bar": bar * sd / n ** 0.5,
            "month_to_month_corr": float(np.corrcoef(centred[:-1], centred[1:])[0, 1]),
            "by_formula": by_formula, "by_recorded_months": by_months,
            "word": {true: word_for(by_formula[true], by_months[true]) for true in by_formula},
            "true_ic_for_a_chance_of": {f"{round(100 * wanted)}%": theirs.needed(wanted, sd=sd, n=n, bar=bar) for wanted in CHANCES}}


def main() -> None:
    from research.lab import results

    rng, each = np.random.default_rng(SEED), {}
    for name, tier in entries().items():
        rows = {index: json.loads((RUNS / f"{name}_{index}.json").read_text(encoding="utf-8"))["by_horizon"]["21"]["ic"] for index in ("sp500", "sp400")}
        each[name] = {"tier": tier, "sp500": of_one_row(rows["sp500"], tier, rng),
                      "sp400_at_5_percent": of_one_row(rows["sp400"], "A", rng) if tier == "B" else None}
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, check=True, text=True).stdout.strip()
    path = results.write_new(RESULT, {
        "what_it_is": "how often each entry would clear its own tier's bars at a supposed true rank IC; the method and the words are this script's own text",
        "commit": commit, "no_return_read": True, "seed": SEED, "draws": theirs.DRAWS, "blocks": BLOCKS,
        "ruled_out_at": RULED_OUT, "mostly_missed_under": MOSTLY_MISSED, "each": each})
    print(path.name)
    for name, one in each.items():
        for index in ("sp500", "sp400_at_5_percent"):
            if row := one[index]:
                print(name, one["tier"], index, f"bar {row['bar']:.2f}", " ".join(
                    f"{true}: {100 * row['by_formula'][true]:.1f}/{100 * row['by_recorded_months'][true]:.1f} {row['word'][true]};" for true in row["by_formula"]),
                    "80% at", round(row["true_ic_for_a_chance_of"]["80%"], 3))


if __name__ == "__main__":
    from research.lab import paths, pull
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    with pull.no_network():
        main()
