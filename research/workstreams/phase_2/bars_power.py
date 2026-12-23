"""
WHAT THE BARS WOULD MISS (23 Dec 2026). For a feature whose true mean rank IC is 0.01, 0.02, 0.03 or 0.05, how often
would its entry clear Tier A's bars, and Tier B's, at the month-to-month spread the recorded entries show? This text is
the method. It is committed before the script is run. NO BAR IS CHANGED BY IT, whatever it says.

NO NEW RETURN IS READ. The inputs are recorded figures alone:
  - the 13 WS-06 entries' reports in both indexes, as committed at COMMIT (each month's rank IC at 21 trading days, its
    spread, the Student's and the noise bars at 5% and at 0.5%). Every report holds both levels, whatever its entry's
    tier, so each of the 13 is held to both tiers here;
  - for the table beside it, the spreads recorded for the existing score and its four factors
    (phase-1/results/ws00_h2016.json, S&P 500, 2016 to August 2021).
KNOWN BEFORE THE METHOD WAS WRITTEN: each entry's mean IC, t and bars (WS-06's hand-over), so roughly each spread.

THE QUESTION AS IT IS COUNTED
  A clear counts only on the predicted side: t above the bar, not |t|. A clear on the wrong side promotes nothing.
  Tier A's bar is the higher of the Student's and the noise bar at 5%; Tier B's the higher of the two at 0.5%.

1. THE ANSWER, by formula. With n months whose ICs are normal and independent, of true mean m and true spread s, the t
   follows the noncentral Student's t with n - 1 degrees of freedom and centre m x root(n) / s. The chance is its share
   above the bar. s is the entry's recorded spread (its standard deviation, n - 1), n its recorded months, the bar its
   recorded bars. One chance for each entry, tier and true IC. THE FIGURE REPORTED IS THE MEDIAN OF THE 13, WITH THE
   LOWEST AND THE HIGHEST. What is missed is one less the chance. Beside it: the true IC an entry needs for an 80%
   chance, and for 50%.
2. BESIDE IT, THE RULES THAT GO WITH THE BARS, by drawing months. Tier A: the bars, and the mean IC above zero in
   discovery, in validation and in the S&P 400. Tier B: its bars, above zero in both splits, and the S&P 400 clearing
   its own bars at 5% on the predicted side. DRAWS normal histories an entry, both indexes together, at their recorded
   spreads and the recorded correlation between the two indexes' months. The true IC is taken as the same in both
   indexes and in every month. NOT IN IT: the incremental row and the FDR step, so the true chance of promotion is lower.
3. A CHECK OF "NORMAL AND INDEPENDENT": the same, with the recorded months themselves in place of normal draws, their
   mean taken out and the true IC put in, resampled in circular blocks of BLOCK months.
4. THE FDR STEP, as a figure of its own: the chance of clearing Tier A's bars AND the t that a lone discovery needs under
   Benjamini-Hochberg at 10% over TESTS tests (a two-sided Student's p of 0.10 / TESTS). It is a best case for a lone
   entry: the step's p is the larger of the Student's p and the noise share, and only the first is used. With other
   discoveries beside it the step asks for less.
5. BESIDE IT, OTHER SPREADS: the formula for the existing score and its four factors' recorded spreads, at 101 months,
   with the Student's bars of 101 months and the median of the 13 entries' noise bars.

THE CONTROL: a true IC of 0 is run through all of it. By the formula it must give 2.5% or less at Tier A's bars.
WHAT STOPS THE RUN: a recorded t that does not come back from its months (1e-9); drawn months that differ from the
formula by more than 0.015 at a bar; the control above 2.5%.
HOW IT IS READ: if the check of step 3 moves a median by more than 0.05, both are given in the first line of the report.
Otherwise the formula's is, and the check is said to agree.

WHAT IT CANNOT SAY. The spread is of price signals, which jump more than slow ones may (step 5 is there for that). The
spread of a feature that works is taken to be that of these, which are not shown to. The noise bars are the 13 entries'
own, and another feature's differ a little.

    (from the working copy's top) python -m research.workstreams.phase_2.bars_power
"""
from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
RESULT = Path(__file__).resolve().parent / "results" / "bars_power.json"
COMMIT = "ded65e2"                                       # WS-06's hand-over after all 13 entries
FOLDER = "research/workstreams/ws_06/results"
ENTRIES = ("REV1M", "LOWVOL", "SEASON", "HIGH52", "REVIND", "INDMOM", "GOLDEN", "RSI", "MACD", "BOLL", "LOWIVOL", "STEADY", "RESMOM")
EXISTING = REPO / "research" / "workstreams" / "phase-1" / "results" / "ws00_h2016.json"
TRUE_ICS = (0.0, 0.01, 0.02, 0.03, 0.05)
DRAWS, SEED, BLOCK = 20_000, 20261223, 6
TESTS, FDR = 54, 0.10                                    # the program's count once WS-06's 13 are in (its hand-over)
LAST_DISCOVERY = "2021-10"
WINDOW = 101
AGREES, CONTROL, MOVED = 0.015, 0.025, 0.05


def chance(ic: float, *, sd: float, n: int, bar: float) -> float:
    """The chance that n independent normal months of true mean `ic` and spread `sd` give a t above `bar`."""
    from scipy import stats as scipy_stats

    return float(scipy_stats.nct.sf(bar, n - 1, ic * math.sqrt(n) / sd))


def ic_needed(wanted: float, *, sd: float, n: int, bar: float) -> float:
    """The true IC whose chance of clearing `bar` is `wanted`."""
    from scipy.optimize import brentq

    return float(brentq(lambda ic: chance(ic, sd=sd, n=n, bar=bar) - wanted, 0.0, 1.0, xtol=1e-12))


def bar_of(one: dict, tier: str) -> float:
    """Both bars: the higher of the Student's and the noise bar, at the tier's level."""
    return max(one["students_5"], one["noise_5"]) if tier == "A" else max(one["students_half"], one["noise_half"])


def lone_fdr_bar(*, n: int, tests: int) -> float:
    from research.lab import stats

    return stats.students_t_bar(n - 1, alpha=FDR / tests)


def t_of(values) -> float:
    x = np.asarray(values, dtype="float64")
    return float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x))))


def check_recorded(name: str, one: dict) -> None:
    found = t_of(list(one["by_date"].values()))
    if abs(found - one["t"]) > 1e-9:
        raise ValueError(f"{name}: the recorded t {one['t']} does not come back from its recorded months ({found})")


def _t_rows(x: np.ndarray) -> np.ndarray:
    return x.mean(axis=1) / (x.std(axis=1, ddof=1) / math.sqrt(x.shape[1]))


def _days(entry: dict) -> list[str]:
    days = sorted(entry["sp500"]["by_date"])
    if days != sorted(entry["sp400"]["by_date"]):
        raise ValueError(f"{entry['id']}: the two indexes do not have the same months")
    return days


def _shares(entry: dict, big: np.ndarray, mid: np.ndarray, ics, days: list[str]) -> dict:
    """{true IC: the shares of histories that clear each bar and each rule}. `big` and `mid` have a true mean of zero."""
    discovery = np.array([day[:7] <= LAST_DISCOVERY for day in days])
    out = {}
    t_big, t_mid = None, None
    for ic in ics:
        a, b = big + ic, mid + ic
        t_big, t_mid = _t_rows(a), _t_rows(b)
        signs = (a[:, discovery].mean(axis=1) > 0) & (a[:, ~discovery].mean(axis=1) > 0)
        clears_a, clears_b = t_big > bar_of(entry["sp500"], "A"), t_big > bar_of(entry["sp500"], "B")
        out[ic] = {"bar_A": float(clears_a.mean()), "bar_B": float(clears_b.mean()),
                   "rule_A": float((clears_a & signs & (b.mean(axis=1) > 0)).mean()),
                   "rule_B": float((clears_b & signs & (t_mid > bar_of(entry["sp400"], "A"))).mean())}
    return out


def _centred(entry: dict, days: list[str]) -> tuple[np.ndarray, np.ndarray]:
    both = [np.array([entry[index]["by_date"][day] for day in days], dtype="float64") for index in ("sp500", "sp400")]
    return both[0] - both[0].mean(), both[1] - both[1].mean()


def drawn(entry: dict, ics, *, draws: int, seed: int) -> dict:
    """Step 2: normal histories of both indexes, at the recorded spreads and correlation."""
    days = _days(entry)
    a, b = _centred(entry, days)
    corr = float(np.corrcoef(a, b)[0, 1])
    rng = np.random.default_rng(seed)
    x, y = rng.standard_normal((draws, len(days))), rng.standard_normal((draws, len(days)))
    return _shares(entry, entry["sp500"]["sd"] * x, entry["sp400"]["sd"] * (corr * x + math.sqrt(1.0 - corr ** 2) * y), ics, days)


def resampled(entry: dict, ics, *, draws: int, seed: int) -> dict:
    """Step 3: the recorded months, their mean taken out, in circular blocks; the same blocks in both indexes."""
    days = _days(entry)
    a, b = _centred(entry, days)
    n = len(days)
    starts = np.random.default_rng(seed).integers(0, n, size=(draws, math.ceil(n / BLOCK)))
    take = ((starts[:, :, None] + np.arange(BLOCK)) % n).reshape(draws, -1)[:, :n]
    return _shares(entry, a[take], b[take], ics, days)


def _recorded(name: str, index: str) -> dict:
    body = subprocess.run(["git", "show", f"{COMMIT}:{FOLDER}/WS06-{name}_{index}.json"], cwd=REPO, capture_output=True, check=True).stdout
    ic = json.loads(body.decode("utf-8"))["by_horizon"]["21"]["ic"]
    one = {"by_date": ic["by_date"], "sd": ic["sd"], "n": ic["n_dates"], "mean": ic["mean"], "t": ic["t"],
           "students_5": ic["both_bars"]["students_bar"], "noise_5": ic["both_bars"]["noise_bar"],
           "students_half": ic["tier_b"]["students_bar"], "noise_half": ic["tier_b"]["noise_bar"]}
    check_recorded(f"WS06-{name} {index}", one)
    return one


def _spread_of(values) -> dict:
    return {"median": float(np.median(values)), "lowest": float(min(values)), "highest": float(max(values))}


def main() -> None:
    from research.lab import results, stats

    entries = [{"id": f"WS06-{name}", "sp500": _recorded(name, "sp500"), "sp400": _recorded(name, "sp400")} for name in ENTRIES]
    each = {}
    for k, entry in enumerate(entries):
        one, days = entry["sp500"], _days(entry)
        a, b = _centred(entry, days)
        formula = {ic: {f"bar_{tier}": chance(ic, sd=one["sd"], n=one["n"], bar=bar_of(one, tier)) for tier in "AB"} for ic in TRUE_ICS}
        lone = max(bar_of(one, "A"), lone_fdr_bar(n=one["n"], tests=TESTS))
        for ic in TRUE_ICS:
            formula[ic]["bar_A_and_a_lone_fdr"] = chance(ic, sd=one["sd"], n=one["n"], bar=lone)
        normal, blocks = drawn(entry, TRUE_ICS, draws=DRAWS, seed=SEED + k), resampled(entry, TRUE_ICS, draws=DRAWS, seed=SEED + 100 + k)
        for ic in TRUE_ICS:
            for bar in ("bar_A", "bar_B"):
                if abs(normal[ic][bar] - formula[ic][bar]) > AGREES:
                    raise RuntimeError(f"{entry['id']}: drawn months and the formula differ at {ic}, {bar}: {normal[ic][bar]} and {formula[ic][bar]}")
        if formula[0.0]["bar_A"] > CONTROL + 1e-9:
            raise RuntimeError(f"{entry['id']}: the control clears Tier A's bars {formula[0.0]['bar_A']:.4f} of the time")
        each[entry["id"]] = {
            "months": one["n"], "sd_sp500": one["sd"], "sd_sp400": entry["sp400"]["sd"], "corr_of_the_two_indexes": float(np.corrcoef(a, b)[0, 1]),
            "month_to_month_corr_sp500": float(np.corrcoef(a[:-1], a[1:])[0, 1]),
            "bar_A": bar_of(one, "A"), "bar_B": bar_of(one, "B"), "bar_of_a_lone_fdr_discovery": lone,
            "ic_needed": {f"{int(100 * w)}% at tier {tier}": ic_needed(w, sd=one["sd"], n=one["n"], bar=bar_of(one, tier))
                          for w in (0.5, 0.8) for tier in "AB"},
            "formula": formula, "drawn_normal": normal, "drawn_in_blocks": blocks}
    over = {way: {ic: {what: _spread_of([found[way][ic][what] for found in each.values()]) for what in next(iter(each.values()))[way][ic]}
                  for ic in TRUE_ICS} for way in ("formula", "drawn_normal", "drawn_in_blocks")}
    moved = {f"{ic} {bar}": over["drawn_in_blocks"][ic][bar]["median"] - over["formula"][ic][bar]["median"]
             for ic in TRUE_ICS for bar in ("bar_A", "bar_B")}
    needed = {what: _spread_of([found["ic_needed"][what] for found in each.values()]) for what in next(iter(each.values()))["ic_needed"]}

    noise = {level: float(np.median([entry["sp500"][level] for entry in entries])) for level in ("noise_5", "noise_half")}
    bars = {"A": max(stats.students_t_bar(WINDOW - 1), noise["noise_5"]), "B": max(stats.students_t_bar(WINDOW - 1, alpha=0.005), noise["noise_half"])}
    known = json.loads(EXISTING.read_text(encoding="utf-8"))["indexes"]["sp500"]
    spreads = {"composite": known["primary_test"]["sd"], **{name: found["sd"] for name, found in known["secondary_tests"]["a_each_factor_alone"].items()}}
    beside = {name: {"sd": sd, "formula": {ic: {f"bar_{tier}": chance(ic, sd=sd, n=WINDOW, bar=bars[tier]) for tier in "AB"} for ic in TRUE_ICS},
                     "ic_needed": {f"80% at tier {tier}": ic_needed(0.8, sd=sd, n=WINDOW, bar=bars[tier]) for tier in "AB"}}
              for name, sd in spreads.items()}
    path = results.write_new(RESULT, {
        "what": "how often an entry of a given true IC would clear the bars; the method is the script's own text", "no_return_read": True,
        "reports_at_commit": COMMIT, "draws": DRAWS, "seed": SEED, "block_months": BLOCK, "tests_in_the_fdr_step": TESTS,
        "spread_sp500": _spread_of([found["sd_sp500"] for found in each.values()]),
        "over_the_13": over, "ic_needed_over_the_13": needed, "the_check_moved_the_median_by": moved,
        "the_check_agrees": all(abs(by) <= MOVED for by in moved.values()),
        "existing_score_spreads_at_101_months": {"bars": bars, "each": beside}, "each": each})
    print(path.name)
    for ic in TRUE_ICS:
        print(ic, {what: round(got["median"], 3) for what, got in over["formula"][ic].items()},
              {what: round(got["median"], 3) for what, got in over["drawn_normal"][ic].items() if what.startswith("rule")})
    print("the check agrees:", all(abs(by) <= MOVED for by in moved.values()), "| most it moved:", round(max(map(abs, moved.values())), 3))


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
