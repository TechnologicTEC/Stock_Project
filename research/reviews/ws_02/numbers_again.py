"""
The red team's second question on WS-02's findings report: do its numbers come back? Written and committed before it is run.

NO NEW RETURN IS READ and no entry is run. The inputs are the 16 committed reports (the rank IC of each date, at each hold and in the
incremental row), the 16 files of noise t values saved beside them, the workstream's power.json, and the findings report's own
tables as printed (research/findings/ws_02.md). Nothing here is the lab's or the workstream's code: the mean, the t, Student's bar,
the noise bar, the digest and the chances are each worked out here.

WHAT IS MADE AGAIN, for every entry in both indexes
  the headline          from the months at 21 trading days: their number, mean, spread and t; Student's bar at 5% and at 0.5% on
                        the months less one, found by halving on scipy's distribution function and not by its own inverse; whether
                        the size of t is above both bars of the entry's tier; the verdict's words
  the split signs       the mean of the months from 2016-01 to 2021-10 (discovery) and of those from 2021-11 on (validation), and
                        whether each is above zero, the predicted side of every entry
  the incremental row   the mean and t of its own months, and its side
  the S&P 400's clause  the side of the headline's mean; for tier B, whether the size of t is above both bars at 5%
  every noise bar       from the saved t values: the 95% point of their sizes (the first 4,000 at 21 days; all 4,000 of the other
                        rows) and, for tier B's, the 99.5% point of all 20,000. The six rows of each report: the headline, the two
                        splits, the incremental row, and the fixed offset at 63 and at 126 trading days
  the digest            SHA-256 of the saved rows, as the report names it
  the FDR step's input  in the S&P 500: the larger of Student's two-sided p and the share of the 20,000 noise features whose size
                        of t is at or beyond the headline's
  the longer holds      at 63 and 126 trading days, on the dates of the fixed offset: the mean and t from the row's own dates, its
                        two bars, whether it clears both and on which side, and the share of its noise features with a t as large.
                        Then the count "by chance": the share of each row's noise features that are beyond both of its bars, added
                        up over the 32 rows
  the power table       for each entry at its own tier's bars in the S&P 500, and for tier B at 5% in the S&P 400: the chance that
                        t is above the higher bar at a true rank IC of 0.01, 0.02, 0.03 and 0.05. By formula: the upper tail of the
                        noncentral t (scipy.stats.nct), which is not the integral the workstream's script uses. By drawing: the
                        mean and the spread of 101 normal months, 400,000 times. By the recorded months: their mean taken out and
                        the true IC put in, drawn in circular blocks of 6 with this script's own places and seed, 20,000 times.
                        With them the mean IC at which t is the bar, and the true IC for a chance of 80%.

THE RULE, written before this is run. A figure "comes back" when
  from the months       this script's figure is the report file's to 1e-9 (a mean, a spread, a t, a Student's bar), a side or a
                        verdict is the same word, and a count is the same count
  a noise bar           within 0.0001 of the report file's: the t values are saved to four decimals
  a share of the noise  within 0.0002 (a t saved at four decimals can fall on the other side of the headline's)
  the digest            equal
  a chance by formula   within 0.0005 of power.json's
  a chance by blocks    within 0.015 of power.json's (two runs of 20,000 draws differ by about half a point)
  a printed figure      the findings report's cell is this script's figure at the cell's own rounding; a chance by blocks, within
                        1.5 points; "over 99.9%" is read as 99.95% or more (by blocks: 98.4% or more)
  a word of the report  "ruled out" and "mostly missed" are given to the same entries and sizes when its rule (95% or more by both
                        ways; under 50% by both) is put to this script's own chances
Everything that does not come back is listed. Nothing is changed in the report, its scripts or its results.

A CHECK OF ITSELF comes first and stops the script if it fails: Student's bar on 100 by halving against a known value (1.98397);
the noise bar of a made-up list against numpy; the noncentral t's tail at a true IC of zero against Student's own tail.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.ws_02.numbers_again
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import subprocess
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
RUNS = REPO / "research" / "workstreams" / "ws_02" / "results"
REGISTRY = REPO / "research" / "registry" / "ws_02.yaml"
FINDINGS = REPO / "research" / "findings" / "ws_02.md"
RESULT = Path(__file__).resolve().parent / "results" / "numbers_again.json"
INDEXES = ("sp500", "sp400")
LAST_DISCOVERY = "2021-10"
TRUE_ICS = (0.01, 0.02, 0.03, 0.05)
DRAWS, DRAWS_NORMAL, BLOCK, SEED = 20_000, 400_000, 6, 31_415_926
EXACT, NOISE_BAR, NOISE_SHARE, FORMULA, BLOCKS_WITHIN = 1e-9, 1e-4, 2e-4, 5e-4, 0.015
RULED_OUT, MOSTLY_MISSED = 0.95, 0.50
NOISE_ROWS = {"headline": "21, every month", "discovery": "21, by split: discovery", "validation": "21, by split: validation",
              "incremental": "21, incremental", "63": "63, the fixed offset", "126": "126, the fixed offset"}


def students_bar(alpha: float, df: float) -> float:
    """The two-sided point of Student's t, by halving on the distribution function."""
    from scipy import special

    low, high = 0.0, 50.0
    for _ in range(200):
        middle = (low + high) / 2.0
        if 2.0 * (1.0 - special.stdtr(df, middle)) > alpha:
            low = middle
        else:
            high = middle
    return (low + high) / 2.0


def students_p(t: float, df: float) -> float:
    from scipy import special

    return float(2.0 * special.stdtr(df, -abs(t)))


def beyond(ts: np.ndarray, share: float) -> float:
    """The size that `share` of the values are beyond: the (1 - share) point of their sizes, between two neighbours."""
    sizes = np.sort(np.abs(ts))
    at = (len(sizes) - 1) * (1.0 - share)
    low = int(math.floor(at))
    high = min(low + 1, len(sizes) - 1)
    return float(sizes[low] + (at - low) * (sizes[high] - sizes[low]))


def summary(values: list) -> dict:
    x = np.asarray(values, dtype="float64")
    n, mean = len(x), float(x.mean())
    sd = float(math.sqrt(((x - mean) ** 2).sum() / (n - 1)))
    return {"n": n, "mean": mean, "sd": sd, "t": mean / (sd / math.sqrt(n))}


def chance_by_formula(ic: float, *, sd: float, n: int, bar: float) -> float:
    from scipy import stats as st

    return float(st.nct.sf(bar, n - 1, ic * math.sqrt(n) / sd))


def chance_drawn(ic: float, *, sd: float, n: int, bar: float, rng) -> float:
    mean = ic + sd / math.sqrt(n) * rng.standard_normal(DRAWS_NORMAL)
    spread = sd * np.sqrt(rng.chisquare(n - 1, DRAWS_NORMAL) / (n - 1))
    return float((mean / (spread / math.sqrt(n)) > bar).mean())


def ic_for(wanted: float, *, sd: float, n: int, bar: float) -> float:
    from scipy.optimize import brentq

    return float(brentq(lambda ic: chance_by_formula(ic, sd=sd, n=n, bar=bar) - wanted, 0.0, 1.0, xtol=1e-11))


def drawn_in_blocks(centred: np.ndarray, rng) -> np.ndarray:
    n = len(centred)
    starts = rng.integers(0, n, size=(DRAWS, -(-n // BLOCK)))
    take = ((starts[:, :, None] + np.arange(BLOCK)[None, None, :]) % n).reshape(DRAWS, -1)[:, :n]
    return centred[take]


def ts_of(rows: np.ndarray) -> np.ndarray:
    return rows.mean(axis=1) / (rows.std(axis=1, ddof=1) / math.sqrt(rows.shape[1]))


def word_for(by_formula: float, by_months: float) -> str:
    if min(by_formula, by_months) >= RULED_OUT:
        return "ruled out"
    return "mostly missed" if max(by_formula, by_months) < MOSTLY_MISSED else "neither"


def check_of_itself() -> None:
    from scipy import stats as st

    if abs(students_bar(0.05, 100) - 1.9839715185235518) > 1e-9 or abs(students_bar(0.005, 100) - 2.870651523836545) > 1e-9:
        raise AssertionError("Student's bar by halving is not the known value")
    made = np.array([-3.0, -1.0, 0.5, 2.0, 2.5, -0.2, 0.1, 1.7, -2.2, 0.9])
    if abs(beyond(made, 0.05) - float(np.quantile(np.abs(made), 0.95))) > 1e-12:
        raise AssertionError("the noise bar of a made-up list is not numpy's")
    if abs(chance_by_formula(0.0, sd=0.1, n=101, bar=1.9839715185235518) - 0.025) > 1e-9 or abs(students_p(1.9839715185235518, 100) - 0.05) > 1e-9:
        raise AssertionError("with a true IC of zero the chance above Student's bar is not 2.5%")
    if abs(chance_by_formula(0.03, sd=0.1, n=101, bar=2.0) - float(st.nct.sf(2.0, 100, 0.03 * math.sqrt(101) / 0.1))) > 1e-15:
        raise AssertionError("the formula is not the noncentral t's tail")
    if word_for(0.96, 0.95) != "ruled out" or word_for(0.96, 0.949) != "neither" or word_for(0.49, 0.2) != "mostly missed":
        raise AssertionError("the report's rule for its words is not read as written")


def noise_of(report: dict) -> tuple:
    saved = json.loads((REPO / report["noise_t_values"]["file"]).read_text(encoding="utf-8"))
    rows = saved["t_in_ten_thousandths"]
    digest = hashlib.sha256("\n".join(f"{name}: {rows[name]}" for name in sorted(rows)).encode("ascii")).hexdigest()
    values = {}
    for name, text in rows.items():
        if "-" in text.split():
            raise ValueError(f"{report['feature']['id']}: a noise feature has no t in {name}")
        values[name] = np.array([int(one) for one in text.split()], dtype="float64") / 10_000.0
    return values, int(saved["the_5_percent_bar_reads_the_first"]), digest


class Held:
    """Every figure of this script beside the report's, and what does not come back."""

    def __init__(self):
        self.count, self.apart = 0, []

    def number(self, where: str, mine: float, theirs: float, within: float) -> None:
        self.count += 1
        if theirs is None or abs(mine - theirs) > within:
            self.apart.append({"where": where, "this_script": mine, "the_report": theirs, "within": within})

    def same(self, where: str, mine, theirs) -> None:
        self.count += 1
        if mine != theirs:
            self.apart.append({"where": where, "this_script": mine, "the_report": theirs})


def of_one_report(entry: str, tier: str, index: str, held: Held) -> dict:
    report = json.loads((RUNS / f"{entry}_{index}.json").read_text(encoding="utf-8"))
    where = f"{entry} {index}"
    at_21 = report["by_horizon"]["21"]
    ic = at_21["ic"]
    days = sorted(ic["by_date"])
    got = summary([ic["by_date"][day] for day in days])
    noise, first, digest = noise_of(report)
    out = {"headline": got}
    held.same(f"{where}: the months", got["n"], ic["n_dates"])
    for name in ("mean", "sd", "t"):
        held.number(f"{where}: the headline's {name}", got[name], ic[name], EXACT)
    bars = {"5%": {"students": students_bar(0.05, got["n"] - 1), "noise": beyond(noise[NOISE_ROWS["headline"]][:first], 0.05)},
            "0.5%": {"students": students_bar(0.005, got["n"] - 1), "noise": beyond(noise[NOISE_ROWS["headline"]], 0.005)}}
    held.number(f"{where}: Student's bar at 5%", bars["5%"]["students"], ic["both_bars"]["students_bar"], EXACT)
    held.number(f"{where}: Student's bar at 0.5%", bars["0.5%"]["students"], ic["tier_b"]["students_bar"], EXACT)
    held.number(f"{where}: the noise bar at 5%", bars["5%"]["noise"], ic["both_bars"]["noise_bar"], NOISE_BAR)
    held.number(f"{where}: the noise bar at 0.5%", bars["0.5%"]["noise"], ic["tier_b"]["noise_bar"], NOISE_BAR)
    held.same(f"{where}: the digest of the noise t values", digest, report["noise_t_values"]["sha256_of_the_values"])
    held.same(f"{where}: noise features at 21 days", len(noise[NOISE_ROWS["headline"]]), 20_000)
    out["bars"] = bars
    clears = {level: bool(abs(got["t"]) > one["students"] and abs(got["t"]) > one["noise"]) for level, one in bars.items()}
    held.same(f"{where}: clears both at 5%", clears["5%"], ic["both_bars"]["clears_both"])
    held.same(f"{where}: clears both at 0.5%", clears["0.5%"], ic["tier_b"]["clears_both"])
    out["clears_both"] = clears
    # the splits
    out["splits"] = {}
    for split, mine in (("discovery", [ic["by_date"][day] for day in days if day[:7] <= LAST_DISCOVERY]),
                        ("validation", [ic["by_date"][day] for day in days if day[:7] > LAST_DISCOVERY])):
        row, theirs = summary(mine), at_21["by_split"][split]
        held.same(f"{where}: {split}'s months", row["n"], theirs["n_dates"])
        held.number(f"{where}: {split}'s mean", row["mean"], theirs["mean"], EXACT)
        held.same(f"{where}: {split}'s side", row["mean"] > 0, theirs["sign"]["holds"])
        held.number(f"{where}: {split}'s noise bar", beyond(noise[NOISE_ROWS[split]], 0.05), theirs["bars_beside"]["noise_bar"], NOISE_BAR)
        out["splits"][split] = {**row, "on_the_predicted_side": bool(row["mean"] > 0)}
    # the incremental row
    theirs = at_21["incremental"]["ic"]
    row = summary([theirs["by_date"][day] for day in sorted(theirs["by_date"])])
    held.same(f"{where}: the incremental row's months", row["n"], theirs["n_dates"])
    held.number(f"{where}: the incremental mean", row["mean"], theirs["mean"], EXACT)
    held.number(f"{where}: the incremental t", row["t"], theirs["t"], EXACT)
    held.same(f"{where}: the incremental side", row["mean"] > 0, theirs["sign"]["holds"])
    held.number(f"{where}: the incremental noise bar", beyond(noise[NOISE_ROWS["incremental"]], 0.05), theirs["bars_beside"]["noise_bar"], NOISE_BAR)
    out["incremental"] = {**row, "on_the_predicted_side": bool(row["mean"] > 0)}
    # the verdict, the clause, the FDR step's input
    if index == "sp500":
        level = "5%" if tier == "A" else "0.5%"
        verdict = report["verdict_at_the_registered_tier"]
        held.same(f"{where}: the verdict's tier", tier, verdict["tier"])
        held.same(f"{where}: the verdict", "shown" if clears[level] else "not shown", verdict["reads"])
        held.number(f"{where}: the verdict's Student's bar", bars[level]["students"], verdict["students_bar"], EXACT)
        held.number(f"{where}: the verdict's noise bar", bars[level]["noise"], verdict["noise_bar"], NOISE_BAR)
        p_students = students_p(got["t"], got["n"] - 1)
        share = float((np.abs(noise[NOISE_ROWS["headline"]]) >= abs(got["t"])).mean())
        held.number(f"{where}: Student's p", p_students, report["fdr_input"]["students_p"], EXACT)
        held.number(f"{where}: the share of the noise at or beyond the t", share, report["fdr_input"]["share_of_noise_at_or_beyond_the_t"], NOISE_SHARE)
        held.number(f"{where}: the FDR step's input", max(p_students, share), report["fdr_input"]["p"], NOISE_SHARE)
        out["verdict"], out["fdr_input"] = ("shown" if clears[level] else "not shown"), {"students_p": p_students, "share_of_noise": share, "p": max(p_students, share)}
    else:
        clause = report["the_sp400s_clause"]
        held.same(f"{where}: the clause's side", got["mean"] > 0, clause["on_the_predicted_side"])
        if tier == "B":
            held.same(f"{where}: the clause's both bars at 5%", clears["5%"], clause["clears_both_at_5_percent"])
        out["clause"] = {"on_the_predicted_side": bool(got["mean"] > 0), "clears_both_at_5_percent": clears["5%"] if tier == "B" else None}
    # the longer holds, on the fixed offset
    out["longer_holds"] = {}
    for hold in ("63", "126"):
        theirs = report["by_horizon"][hold]["ic"]
        fixed = next(one for one in theirs["non_overlapping"]["by_offset"] if one["offset"] == theirs["non_overlapping"]["fixed_offset"])
        row, both = summary([theirs["by_date"][day] for day in fixed["dates"]]), theirs["non_overlapping"]["both_bars"]
        row_bars = {"students": students_bar(0.05, row["n"] - 1), "noise": beyond(noise[NOISE_ROWS[hold]], 0.05)}
        held.same(f"{where}, {hold} days: the dates", row["n"], fixed["n_dates"])
        held.number(f"{where}, {hold} days: the t", row["t"], both["t"], EXACT)
        held.number(f"{where}, {hold} days: Student's bar", row_bars["students"], both["students_bar"], EXACT)
        held.number(f"{where}, {hold} days: the noise bar", row_bars["noise"], both["noise_bar"], NOISE_BAR)
        cleared = bool(abs(row["t"]) > row_bars["students"] and abs(row["t"]) > row_bars["noise"])
        held.same(f"{where}, {hold} days: clears both", cleared, both["clears_both"])
        sizes = np.abs(noise[NOISE_ROWS[hold]])
        as_large = float((sizes > abs(row["t"])).mean())
        held.number(f"{where}, {hold} days: the share of the noise beyond the t", as_large, both["share_of_noise_beyond_the_t"], NOISE_SHARE)
        out["longer_holds"][hold] = {**row, **row_bars, "clears_both": cleared, "side": "predicted" if row["t"] > 0 else "not predicted",
                                     "share_of_noise_with_a_t_as_large": as_large,
                                     "share_of_noise_beyond_both_bars": float((sizes > max(row_bars.values())).mean())}
    return out


def power_of(months: list, bar: float, rng) -> dict:
    x = np.asarray(months, dtype="float64")
    n, sd = len(x), float(x.std(ddof=1))
    drawn = drawn_in_blocks(x - x.mean(), rng)
    return {"sd": sd, "bar": bar, "mean_ic_at_which_t_is_the_bar": bar * sd / math.sqrt(n), "true_ic_for_80": ic_for(0.8, sd=sd, n=n, bar=bar),
            "by_formula": {str(ic): chance_by_formula(ic, sd=sd, n=n, bar=bar) for ic in TRUE_ICS},
            "drawn_normal": {str(ic): chance_drawn(ic, sd=sd, n=n, bar=bar, rng=rng) for ic in TRUE_ICS},
            "by_recorded_months": {str(ic): float((ts_of(drawn + ic) > bar).mean()) for ic in TRUE_ICS}}


def cells(line: str) -> list:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def printed_tables(text: str) -> dict:
    """The rows of three tables of the findings report, by entry: the hypotheses, the chances at the tier, and tier B's at 5%."""
    lines = text.splitlines()

    def rows_under(heading: str, start_of_header: str) -> dict:
        at = next(i for i, line in enumerate(lines) if line.startswith(heading))
        top = next(i for i in range(at, len(lines)) if lines[i].startswith(start_of_header))
        out = {}
        for line in lines[top + 2:]:
            if not line.startswith("|"):
                break
            out[cells(line)[0]] = cells(line)
        return out

    return {"hypotheses": rows_under("## Hypotheses tested", "| ID |"), "chances": rows_under("### What each test could see", "| Entry | Tier |"),
            "tier_b_at_5": rows_under("### What each test could see", "| Entry, tier B |"),
            "longer_holds": [cells(line) for line in lines[next(i for i, line in enumerate(lines) if line.startswith("### Longer holds that clear both bars")):]
                             if line.startswith("| WS02-")][:3]}


def chance_printed(cell: str) -> list:
    """'6.0% / 8.1%' -> [0.060, 0.081]; 'over 99.9%' -> None in its place."""
    return [None if part.strip().startswith("over") else float(part.strip().rstrip("%")) / 100.0 for part in cell.split("/")]


def main() -> None:
    import yaml

    from research.lab import results

    check_of_itself()
    tiers = {entry["id"]: entry["tier"] for entry in yaml.safe_load(REGISTRY.read_text(encoding="utf-8"))["questions"]}
    theirs = json.loads((RUNS / "power.json").read_text(encoding="utf-8"))["each"]
    printed = printed_tables(FINDINGS.read_text(encoding="utf-8"))
    held, each, power, rng = Held(), {}, {}, np.random.default_rng(SEED)
    words_apart, by_chance, rows_that_clear = [], 0.0, []
    for entry, tier in tiers.items():
        each[entry] = {index: of_one_report(entry, tier, index, held) for index in INDEXES}
        for index in INDEXES:
            for hold, row in each[entry][index]["longer_holds"].items():
                by_chance += row["share_of_noise_beyond_both_bars"]
                if row["clears_both"]:
                    rows_that_clear.append({"entry": entry, "index": index, "hold": int(hold), "t": row["t"], "dates": row["n"], "students": row["students"],
                                            "noise": row["noise"], "side": row["side"], "noise_as_large": row["share_of_noise_with_a_t_as_large"]})
        # the power table
        power[entry] = {}
        for index, level, name in (("sp500", "5%" if tier == "A" else "0.5%", "sp500"), ("sp400", "5%", "sp400_at_5_percent")):
            if name == "sp400_at_5_percent" and tier != "B":
                continue
            report = json.loads((RUNS / f"{entry}_{index}.json").read_text(encoding="utf-8"))["by_horizon"]["21"]["ic"]
            bars = each[entry][index]["bars"][level]
            mine = power_of([report["by_date"][day] for day in sorted(report["by_date"])], max(bars.values()), rng)
            power[entry][name] = mine
            for ic in TRUE_ICS:
                held.number(f"{entry} {name}: the chance by formula at {ic}", mine["by_formula"][str(ic)], theirs[entry][name]["by_formula"][str(ic)], FORMULA)
                held.number(f"{entry} {name}: the chance by drawing normal months at {ic}", mine["drawn_normal"][str(ic)], theirs[entry][name]["by_formula"][str(ic)], 0.004)
                held.number(f"{entry} {name}: the chance by blocks at {ic}", mine["by_recorded_months"][str(ic)], theirs[entry][name]["by_recorded_months"][str(ic)], BLOCKS_WITHIN)
                word = word_for(mine["by_formula"][str(ic)], mine["by_recorded_months"][str(ic)])
                if word != theirs[entry][name]["word"][str(ic)]:
                    words_apart.append({"entry": entry, "row": name, "true_ic": ic, "this_script": word, "the_report": theirs[entry][name]["word"][str(ic)]})
            held.number(f"{entry} {name}: the mean IC at which t is the bar", mine["mean_ic_at_which_t_is_the_bar"], theirs[entry][name]["mean_ic_at_which_t_is_the_bar"], EXACT + NOISE_BAR)
            held.number(f"{entry} {name}: the true IC for 80%", mine["true_ic_for_80"], theirs[entry][name]["true_ic_for_a_chance_of"]["80%"], 1e-4)
            # as printed
            row = printed["chances" if name == "sp500" else "tier_b_at_5"][entry]
            shift = 3 if name == "sp500" else 2
            held.same(f"{entry} {name}, printed: the higher bar", f"{mine['bar']:.2f}", row[shift - 1])
            for k, ic in enumerate(TRUE_ICS):
                formula, blocks = chance_printed(row[shift + k])
                a, b = mine["by_formula"][str(ic)], mine["by_recorded_months"][str(ic)]
                held.same(f"{entry} {name}, printed: by formula at {ic}", "over 99.9%" if a >= 0.9995 else f"{100 * a:.1f}%", "over 99.9%" if formula is None else f"{100 * formula:.1f}%")
                held.same(f"{entry} {name}, printed: by blocks at {ic}, within 1.5 points", True, bool(b >= 0.984) if blocks is None else bool(abs(b - blocks) <= BLOCKS_WITHIN))
            if name == "sp500":
                held.same(f"{entry}, printed: the mean IC that reaches the bar", f"{mine['mean_ic_at_which_t_is_the_bar']:.3f}", row[7])
                held.same(f"{entry}, printed: the true IC for 80%", f"{mine['true_ic_for_80']:.3f}", row[8])
        # the table of hypotheses, as printed
        row, big, mid = printed["hypotheses"][entry], each[entry]["sp500"], each[entry]["sp400"]
        level = "5%" if tier == "A" else "0.5%"
        held.same(f"{entry}, printed: tier", tier, row[3])
        held.same(f"{entry}, printed: the S&P 500's mean", f"{big['headline']['mean']:+.4f}", row[4])
        held.same(f"{entry}, printed: t", f"{big['headline']['t']:+.2f}", row[5])
        held.same(f"{entry}, printed: Student's bar", f"{big['bars'][level]['students']:.2f}", row[6])
        held.same(f"{entry}, printed: the noise bar", f"{big['bars'][level]['noise']:.2f}", row[7])
        held.same(f"{entry}, printed: the verdict", big["verdict"], row[8])
        held.same(f"{entry}, printed: the S&P 400's mean", f"{mid['headline']['mean']:+.4f}", row[10])
        side = f"on the predicted side: {'yes' if mid['clause']['on_the_predicted_side'] else 'no'}"
        held.same(f"{entry}, printed: the clause's side", True, row[11].startswith(side))
        if tier == "B":
            held.same(f"{entry}, printed: the clause's bars", True, f"clears both bars at 5%: {'yes' if mid['clause']['clears_both_at_5_percent'] else 'no'}" in row[11])
        held.same(f"{entry}, printed: the incremental IC and t", f"{big['incremental']['mean']:+.4f} ({big['incremental']['t']:+.2f})", row[12])
    # the longer holds as printed
    held.same("longer holds, printed: rows that clear both", len(rows_that_clear), len(printed["longer_holds"]))
    for mine, row in zip(sorted(rows_that_clear, key=lambda one: (list(tiers).index(one["entry"]), one["index"] != "sp500", one["hold"])), printed["longer_holds"]):
        got = [mine["entry"], {"sp500": "S&P 500", "sp400": "S&P 400"}[mine["index"]], str(mine["hold"]), f"{mine['t']:+.2f}", str(mine["dates"]),
               f"{mine['students']:.2f}", f"{mine['noise']:.2f}", mine["side"], f"{100 * mine['noise_as_large']:.1f}%"]
        held.same(f"longer holds, printed: {mine['entry']} {mine['index']} {mine['hold']}", got, row)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, check=True, text=True).stdout.strip()
    ruled_out = sorted(f"{entry} at {ic}" for entry in power for ic in TRUE_ICS
                       if word_for(power[entry]["sp500"]["by_formula"][str(ic)], power[entry]["sp500"]["by_recorded_months"][str(ic)]) == "ruled out")
    path = results.write_new(RESULT, {
        "what_it_is": "the findings report's numbers made again from the saved months and the saved noise t values; the method and the rule are this script's own text",
        "commit": commit, "no_return_read": True, "seed": SEED, "figures_held": held.count, "do_not_come_back": held.apart,
        "words_that_differ": words_apart, "ruled_out_by_the_reports_rule_on_this_scripts_chances": ruled_out,
        "longer_holds": {"rows": 32, "rows_that_clear_both": rows_that_clear, "would_clear_by_chance": by_chance}, "each": each, "power": power})
    print(path.name, "| figures held:", held.count, "| do not come back:", len(held.apart), "| words that differ:", len(words_apart))
    for one in held.apart[:40]:
        print("  ", one)
    print("ruled out, by the report's rule on these chances:", ruled_out)
    print("longer holds: rows that clear", [(one["entry"], one["index"], one["hold"], round(one["t"], 2), one["side"]) for one in rows_that_clear], "| by chance", round(by_chance, 2))


if __name__ == "__main__":
    from research.lab import paths, pull
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    with pull.no_network():
        main()
