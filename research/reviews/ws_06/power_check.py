"""
The power estimate (report 02a, "What the bars would miss", and its script research/workstreams/phase_2/bars_power.py, both
on another branch at commit 039086e), recomputed another way by the red team from the recorded figures.

NO NEW RETURN IS READ, and the harness is not run. The inputs are the 26 committed reports of WS-06 (each month's rank IC at
21 trading days, with the bars each report holds) and, for one table, the spreads recorded for the existing score
(research/workstreams/phase-1/results/ws00_h2016.json). The report's own figures are read from its result file as
committed (bars_power.json at 039086e), only to be set beside these.

HOW THIS DIFFERS FROM THE SCRIPT IT CHECKS, on purpose
  the formula       the chance that t is above the bar is worked out by integrating the normal's upper tail over the
                    chi-squared spread of the sample variance (scipy.integrate.quad), not by scipy's noncentral t; and
                    again by drawing the mean and the variance of n normal months directly (200,000 draws)
  the recorded      the entries' own months, their mean taken out and the true IC put in, resampled five ways, each with
  months            a seed of this script's own: one month at a time (no order kept at all); circular blocks of 3, of 6
                    (the report's choice) and of 12; and the stationary bootstrap, whose blocks have a random length of
                    6 on average. If the report's gap between "formula" and "recorded months" comes from the order of
                    the months, resampling one month at a time must give back the formula's figure, and the blocks must
                    not. If it comes from months that are not normal, one month at a time must already differ.
  the rest          the rule with the signs and the S&P 400, by drawing both indexes' months together; the bar a lone
                    discovery needs in the FDR step; the true IC needed for a 50% and an 80% chance; the table of calmer
                    spreads.

THE RULE, written before this is run. A figure of the report "comes back" when
  - by formula: this script's figure, rounded as the report prints it, is the report's figure, for the middle one of the
    13, the lowest and the highest;
  - by resampling in circular blocks of 6: within 1.5 points of the report's figure (two runs of 20,000 draws with
    different seeds differ by about half a point at most; the report's own check allowed 1.5).
Anything else is said. Nothing is changed in the report or its script.

WS-06'S WORDS ON POWER, set beside the same arithmetic: its findings report says "a t of 2 then needs a mean IC of about
0.024 for a signal as calm as the score, and 0.043 for one as jumpy as momentum", an estimate made before any run. For
each entry this script writes down what its own recorded spread and months give: the mean IC at which t would be 2, and
the true IC needed for a 50% and an 80% chance of clearing both bars at its own registered tier.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.ws_06.power_check
"""
from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
RESULT = Path(__file__).resolve().parent / "results" / "power_check.json"
REPORTS = REPO / "research" / "workstreams" / "ws_06" / "results"
REGISTRY = REPO / "research" / "registry" / "ws_06.yaml"
EXISTING = REPO / "research" / "workstreams" / "phase-1" / "results" / "ws00_h2016.json"
THEIRS_AT, THEIRS = "039086e", "research/workstreams/phase_2/results/bars_power.json"
ENTRIES = ("REV1M", "LOWVOL", "SEASON", "HIGH52", "REVIND", "INDMOM", "GOLDEN", "RSI", "MACD", "BOLL", "LOWIVOL", "STEADY", "RESMOM")
TRUE_ICS = (0.0, 0.01, 0.02, 0.03, 0.05)
SEED = 606_2026
DRAWS_NORMAL, DRAWS = 200_000, 20_000
LAST_DISCOVERY = "2021-10"
TESTS, FDR, WINDOW = 54, 0.10, 101
WITHIN = 0.015

# The report's main table as printed (02a at 039086e): {true IC: {column: (middle, lowest, highest)}}, in %.
PRINTED = {
    0.01: {"A formula": (5.0, 3.6, 6.4), "A recorded": (1.7, 0.3, 8.5), "B formula": (0.5, 0.4, 0.8), "B recorded": (0.1, 0.0, 1.7)},
    0.02: {"A formula": (14.0, 7.4, 21.9), "A recorded": (8.7, 1.9, 18.7), "B formula": (2.0, 1.0, 4.3), "B recorded": (0.8, 0.1, 4.4)},
    0.03: {"A formula": (30.8, 13.8, 48.7), "A recorded": (22.9, 7.9, 48.7), "B formula": (6.9, 2.4, 16.3), "B recorded": (3.6, 0.3, 11.0)},
    0.05: {"A formula": (73.9, 35.0, 92.8), "A recorded": (74.4, 36.5, 98.0), "B formula": (36.6, 10.1, 68.7), "B recorded": (30.6, 7.7, 75.5)},
}
PRINTED_NEEDED = {"50% A": (0.039, 0.030, 0.061), "80% A": (0.054, 0.042, 0.085), "50% B": (0.056, 0.043, 0.087), "80% B": (0.071, 0.055, 0.111)}
PRINTED_CALMER = {  # spread, Tier A at 0.02, Tier A at 0.03, Tier B at 0.03 (%), true IC for 80% at A and at B
    "profitability": (0.118, 31, 63, 28, 0.036, 0.047), "composite": (0.125, 27, 58, 23, 0.038, 0.050), "growth": (0.143, 21, 46, 15, 0.044, 0.057),
    "valuation": (0.169, 16, 34, 9, 0.052, 0.068), "momentum": (0.205, 11, 23, 5, 0.063, 0.082)}


def chance(ic: float, *, sd: float, n: int, bar: float) -> float:
    """P(t > bar) for n independent normal months of true mean `ic` and spread `sd`: t = (Z + centre) / root(V / df) with V
    chi-squared on df = n - 1, so it is the mean over V of the normal's share above bar x root(V / df) - centre."""
    from scipy import integrate
    from scipy import stats as st

    df, centre = n - 1, ic * math.sqrt(n) / sd
    lo, hi = max(0.0, df - 14.0 * math.sqrt(2.0 * df)), df + 14.0 * math.sqrt(2.0 * df)
    value, _ = integrate.quad(lambda v: st.norm.sf(bar * math.sqrt(v / df) - centre) * st.chi2.pdf(v, df), lo, hi, limit=400, epsabs=1e-13, epsrel=1e-11)
    return float(value)


def chance_drawn(ic: float, *, sd: float, n: int, bar: float, rng) -> float:
    mean = ic + sd / math.sqrt(n) * rng.standard_normal(DRAWS_NORMAL)
    spread = sd * np.sqrt(rng.chisquare(n - 1, DRAWS_NORMAL) / (n - 1))
    return float((mean / (spread / math.sqrt(n)) > bar).mean())


def needed(wanted: float, *, sd: float, n: int, bar: float) -> float:
    from scipy.optimize import brentq

    return float(brentq(lambda ic: chance(ic, sd=sd, n=n, bar=bar) - wanted, 0.0, 1.0, xtol=1e-10))


def t_rows(x: np.ndarray) -> np.ndarray:
    return x.mean(axis=1) / (x.std(axis=1, ddof=1) / math.sqrt(x.shape[1]))


def picks(n: int, way: str, rng) -> np.ndarray:
    """Which recorded months make each resampled history: DRAWS rows of n places."""
    if way == "one month at a time":
        return rng.integers(0, n, size=(DRAWS, n))
    if way.startswith("circular blocks of "):
        block = int(way.rsplit(" ", 1)[1])
        starts = rng.integers(0, n, size=(DRAWS, math.ceil(n / block)))
        return ((starts[:, :, None] + np.arange(block)) % n).reshape(DRAWS, -1)[:, :n]
    if way == "stationary, 6 on average":
        take = np.empty((DRAWS, n), dtype=np.int64)
        take[:, 0] = rng.integers(0, n, size=DRAWS)
        for k in range(1, n):
            fresh = rng.random(DRAWS) < 1.0 / 6.0
            take[:, k] = np.where(fresh, rng.integers(0, n, size=DRAWS), (take[:, k - 1] + 1) % n)
        return take
    raise ValueError(way)


WAYS = ("one month at a time", "circular blocks of 3", "circular blocks of 6", "circular blocks of 12", "stationary, 6 on average")


def recorded(name: str, index: str) -> dict:
    ic = json.loads((REPORTS / f"WS06-{name}_{index}.json").read_text(encoding="utf-8"))["by_horizon"]["21"]["ic"]
    days = sorted(ic["by_date"])
    months = np.array([ic["by_date"][day] for day in days], dtype="float64")
    sd, n = float(months.std(ddof=1)), len(months)
    t = float(months.mean() / (sd / math.sqrt(n)))
    if abs(t - ic["both_bars"]["t"]) > 1e-9 or n != ic["n_dates"]:
        raise ValueError(f"WS06-{name} {index}: the recorded t does not come back from its months")
    return {"days": days, "months": months, "sd": sd, "n": n, "mean": float(months.mean()), "t": t,
            "bar_A": max(ic["both_bars"]["students_bar"], ic["both_bars"]["noise_bar"]),
            "bar_B": max(ic["tier_b"]["students_bar"], ic["tier_b"]["noise_bar"])}


def middle(values) -> dict:
    return {"middle": float(np.median(values)), "lowest": float(min(values)), "highest": float(max(values))}


def with_the_rest_of_the_rule(big: dict, mid: dict, ic: float, rng) -> dict:
    """Both indexes' months drawn together, normal, at the recorded spreads and the recorded correlation of the two:
    the bars alone, then with the mean above zero in discovery, in validation and in the S&P 400 (tier A), or the S&P
    400 clearing its own 5% bars (tier B)."""
    if big["days"] != mid["days"]:
        raise ValueError("the two indexes do not have the same months")
    a, b = big["months"] - big["months"].mean(), mid["months"] - mid["months"].mean()
    corr, n = float(np.corrcoef(a, b)[0, 1]), big["n"]
    x, y = rng.standard_normal((DRAWS, n)), rng.standard_normal((DRAWS, n))
    one, other = ic + big["sd"] * x, ic + mid["sd"] * (corr * x + math.sqrt(1.0 - corr ** 2) * y)
    discovery = np.array([day[:7] <= LAST_DISCOVERY for day in big["days"]])
    signs = (one[:, discovery].mean(axis=1) > 0) & (one[:, ~discovery].mean(axis=1) > 0)
    t_one, t_other = t_rows(one), t_rows(other)
    clears_a, clears_b = t_one > big["bar_A"], t_one > big["bar_B"]
    return {"bar_A": float(clears_a.mean()), "rule_A": float((clears_a & signs & (other.mean(axis=1) > 0)).mean()),
            "bar_B": float(clears_b.mean()), "rule_B": float((clears_b & signs & (t_other > mid["bar_A"])).mean()), "corr": corr}


def main() -> None:
    import yaml
    from scipy import stats as st

    from research.lab import results

    tiers = {entry["id"]: entry["tier"] for entry in yaml.safe_load(REGISTRY.read_text(encoding="utf-8"))["questions"]}
    theirs = json.loads(subprocess.run(["git", "show", f"{THEIRS_AT}:{THEIRS}"], cwd=REPO, capture_output=True, check=True).stdout.decode("utf-8"))
    rng = np.random.default_rng(SEED)
    each, largest_gap_from_theirs = {}, 0.0
    for name in ENTRIES:
        big, mid = recorded(name, "sp500"), recorded(name, "sp400")
        centred = big["months"] - big["months"].mean()
        one = {"months": big["n"], "sd": big["sd"], "bar_A": big["bar_A"], "bar_B": big["bar_B"], "tier": tiers[f"WS06-{name}"],
               "month_to_month_corr": float(np.corrcoef(centred[:-1], centred[1:])[0, 1]),
               "formula": {}, "drawn_normal": {}, "recorded_months": {way: {} for way in WAYS}, "with_the_rest_of_the_rule": {}}
        took = {way: picks(big["n"], way, rng) for way in WAYS}
        for ic in TRUE_ICS:
            one["formula"][ic] = {tier: chance(ic, sd=big["sd"], n=big["n"], bar=big[f"bar_{tier}"]) for tier in "AB"}
            one["drawn_normal"][ic] = {tier: chance_drawn(ic, sd=big["sd"], n=big["n"], bar=big[f"bar_{tier}"], rng=rng) for tier in "AB"}
            for way in WAYS:
                t = t_rows(centred[took[way]] + ic)
                one["recorded_months"][way][ic] = {tier: float((t > big[f"bar_{tier}"]).mean()) for tier in "AB"}
            one["with_the_rest_of_the_rule"][ic] = with_the_rest_of_the_rule(big, mid, ic, rng)
            lone = max(big["bar_A"], float(st.t.ppf(1.0 - FDR / TESTS / 2.0, big["n"] - 1)))
            one["formula"][ic]["A and a lone FDR discovery"] = chance(ic, sd=big["sd"], n=big["n"], bar=lone)
            for tier in "AB":
                gap = abs(one["formula"][ic][tier] - theirs["each"][f"WS06-{name}"]["formula"][str(ic)][f"bar_{tier}"])
                largest_gap_from_theirs = max(largest_gap_from_theirs, gap)
        one["ic_needed"] = {f"{int(100 * wanted)}% {tier}": needed(wanted, sd=big["sd"], n=big["n"], bar=big[f"bar_{tier}"])
                            for wanted in (0.5, 0.8) for tier in "AB"}
        own = one["tier"]
        one["ws06s_words"] = {"mean_ic_at_which_t_is_2": 2.0 * big["sd"] / math.sqrt(big["n"]),
                              "mean_ic_at_which_t_is_its_own_tiers_bar": big[f"bar_{own}"] * big["sd"] / math.sqrt(big["n"]),
                              "true_ic_for_a_50%_chance_at_its_own_tier": one["ic_needed"][f"50% {own}"],
                              "true_ic_for_an_80%_chance_at_its_own_tier": one["ic_needed"][f"80% {own}"],
                              "chance_at_its_own_tier_if_the_true_ic_is_0.03": one["formula"][0.03][own],
                              "chance_at_its_own_tier_if_the_true_ic_is_0.05": one["formula"][0.05][own]}
        each[f"WS06-{name}"] = one

    def over(pick) -> dict:
        return middle([pick(one) for one in each.values()])

    table = {ic: {"A formula": over(lambda one, ic=ic: one["formula"][ic]["A"]), "B formula": over(lambda one, ic=ic: one["formula"][ic]["B"]),
                  "A drawn normal": over(lambda one, ic=ic: one["drawn_normal"][ic]["A"]), "B drawn normal": over(lambda one, ic=ic: one["drawn_normal"][ic]["B"]),
                  **{f"{tier} recorded, {way}": over(lambda one, ic=ic, way=way, tier=tier: one["recorded_months"][way][ic][tier]) for way in WAYS for tier in "AB"},
                  "A and a lone FDR discovery": over(lambda one, ic=ic: one["formula"][ic]["A and a lone FDR discovery"]),
                  **{what: over(lambda one, ic=ic, what=what: one["with_the_rest_of_the_rule"][ic][what]) for what in ("bar_A", "rule_A", "bar_B", "rule_B")}}
             for ic in TRUE_ICS}
    needed_over = {what: over(lambda one, what=what: one["ic_needed"][what]) for what in PRINTED_NEEDED}

    def pct(value: float) -> float:
        return round(100.0 * value + 1e-9, 1)

    beside, all_back = [], True
    for ic, columns in PRINTED.items():
        for column, printed in columns.items():
            tier, kind = column.split(" ")
            mine = table[ic][f"{tier} formula"] if kind == "formula" else table[ic][f"{tier} recorded, circular blocks of 6"]
            got = (pct(mine["middle"]), pct(mine["lowest"]), pct(mine["highest"]))
            back = got == printed if kind == "formula" else all(abs(a - b) <= 100.0 * WITHIN for a, b in zip(got, printed))
            all_back = all_back and back
            beside.append({"true_ic": ic, "column": column, "the_report_prints": printed, "this_script": got, "comes_back": bool(back)})
    needed_beside = [{"what": what, "the_report_prints": printed, "this_script": tuple(round(needed_over[what][k], 3) for k in ("middle", "lowest", "highest")),
                      "comes_back": tuple(round(needed_over[what][k], 3) for k in ("middle", "lowest", "highest")) == printed}
                     for what, printed in PRINTED_NEEDED.items()]

    known = json.loads(EXISTING.read_text(encoding="utf-8"))["indexes"]["sp500"]
    spreads = {"composite": known["primary_test"]["sd"], **{name: found["sd"] for name, found in known["secondary_tests"]["a_each_factor_alone"].items()}}
    noise = {tier: float(np.median([one[f"bar_{tier}"] for one in each.values()])) for tier in "AB"}
    reports = {name: json.loads((REPORTS / f"WS06-{name}_sp500.json").read_text(encoding="utf-8"))["by_horizon"]["21"]["ic"] for name in ENTRIES}
    calm_bars = {"A": max(float(st.t.ppf(0.975, WINDOW - 1)), float(np.median([ic["both_bars"]["noise_bar"] for ic in reports.values()]))),
                 "B": max(float(st.t.ppf(0.9975, WINDOW - 1)), float(np.median([ic["tier_b"]["noise_bar"] for ic in reports.values()])))}
    calmer = {}
    for name, sd in spreads.items():
        mine = (round(sd, 3), round(100 * chance(0.02, sd=sd, n=WINDOW, bar=calm_bars["A"])), round(100 * chance(0.03, sd=sd, n=WINDOW, bar=calm_bars["A"])),
                round(100 * chance(0.03, sd=sd, n=WINDOW, bar=calm_bars["B"])), round(needed(0.8, sd=sd, n=WINDOW, bar=calm_bars["A"]), 3),
                round(needed(0.8, sd=sd, n=WINDOW, bar=calm_bars["B"]), 3))
        calmer[name] = {"this_script": mine, "the_report_prints": PRINTED_CALMER.get(name), "comes_back": mine == PRINTED_CALMER.get(name)}

    spread = middle([one["sd"] for one in each.values()])
    negative = sum(one["month_to_month_corr"] < 0 for one in each.values())
    corr = middle([one["with_the_rest_of_the_rule"][0.03]["corr"] for one in each.values()])
    path = results.write_new(RESULT, {
        "what": "report 02a's figures worked out another way from the recorded months and bars; the method and the rule are this script's own text",
        "no_return_read": True, "the_reports_result_read_at": THEIRS_AT, "seed": SEED, "draws": {"normal": DRAWS_NORMAL, "recorded_months": DRAWS},
        "the_main_table_comes_back": bool(all_back), "the_main_table": beside,
        "largest_gap_from_the_reports_own_figure_by_formula_any_entry": largest_gap_from_theirs,
        "what_an_entry_needs": needed_beside, "a_calmer_signal": {"bars_used": calm_bars, "median_bars_of_the_13": noise, "each": calmer},
        "spread_of_the_13": spread, "entries_whose_months_correlate_below_zero_with_the_month_before": negative,
        "correlation_of_the_two_indexes_months": corr,
        "over_the_13": {str(ic): columns for ic, columns in table.items()},
        "each": each}, default=str)
    print(path.name, "| the main table comes back:", all_back, "| largest gap from their formula, any entry:", f"{largest_gap_from_theirs:.2e}")
    for ic in TRUE_ICS:
        row = table[ic]
        print(ic, "A formula", pct(row["A formula"]["middle"]), "| normal", pct(row["A drawn normal"]["middle"]),
              "|", " ".join(f"{way.split(',')[0].replace('circular blocks of ', 'b')}: {pct(row[f'A recorded, {way}']['middle'])}" for way in WAYS),
              "|| B formula", pct(row["B formula"]["middle"]), "| b6", pct(row["B recorded, circular blocks of 6"]["middle"]),
              "| one at a time", pct(row["B recorded, one month at a time"]["middle"]))
    print("needs:", [(one["what"], one["this_script"], one["comes_back"]) for one in needed_beside])
    print("calmer:", {name: (one["this_script"], one["comes_back"]) for name, one in calmer.items()})
    print("spread", {k: round(v, 3) for k, v in spread.items()}, "| negative month-to-month:", negative, "of 13 | indexes' corr", {k: round(v, 2) for k, v in corr.items()})


if __name__ == "__main__":
    from research.lab import paths, pull
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    with pull.no_network():
        main()
