"""
The red team's first check of WS-18's findings report: THE KEY NUMBERS, MADE AGAIN. Written and committed before it is run.

NO ENTRY IS RUN AND NO RETURN IS READ. The inputs are the six committed reports (each month's rank IC), the six files of
noise t values that the runs saved beside them, the registry, and, to be held to these, the workstream's power.json and
left_possible.json and the findings report as printed. The arithmetic is this file's own: it imports nothing of the
workstream's, of WS-02's or of an earlier review's, and of the lab only the door that writes a result.

WHAT WAS KNOWN WHEN THIS WAS WRITTEN. The reports, the findings report and the two files on size had been read, as a
red team must. Of the noise files only their layout and their first few values had been seen. No figure below had
been worked out.

WHAT IS MADE AGAIN, for each entry in each index
  the headline          the months' count, mean, spread (n - 1 below) and t at 21 trading days; Student's bar at 5% and
                        at 0.5% on n - 1; the noise bar at 5% (the size of t that 5% of the run's first 4,000 noise
                        features are beyond, as numpy places the 95% point) and at 0.5% (of all 20,000); the share of
                        the noise at or beyond the t; the digest of the noise file; the seed
  the rows judged by    discovery (months to 2021-10) and validation (2021-11 to 2024-05), cut here by the month's own
  their sign            date, and the incremental row from its own months: each mean, t and side, and its noise bar
  the longer holds      63 and 126 trading days on the fixed offset: mean, t, both bars, and whether it clears both
  the verdict           S&P 500: "clears both bars" only with a t above both bars at the registered tier's level (5%
                        for tier A, 0.5% for tier B), else "not shown"; the tier, sign and seed are the registry's
  the S&P 400's clause  the side of its headline mean; for tier B also both bars at 5%
  the FDR step's input  the larger of Student's two-sided p and the share of all 20,000 noise features at or beyond the
                        t. It is only made again: the step is not applied, and nothing is said of how it would come out
  the registry's words  each entry's recorded result, written again from these figures
  what a test could     by formula: the chance that a noncentral t on n - 1 is above the higher of the entry's bars,
  see                   from the months' spread and number. By blocks: the months, their mean taken out and the true IC
                        put in, drawn 20,000 times in circular blocks of 6, with this file's own seed. Also the mean
                        that reaches the bar and the true IC for an 80% chance
  what a result leaves  three intervals round the mean, each entry by itself at 95% and all three at once (each at
  possible              1 - 0.05 / 3): by Student's t; by the noise bar's width (the first 4,000 at 5%; all 20,000 at
                        0.05 / 3); by blocks (the wider, at each end, of the middle of the drawn means and of the
                        studentised interval). A size is "inside" all three, "outside" all three, or "at the edge"
  WS18-ALL's make-up    name-months resting on both entries: WS18-RDM's with a value, plus WS18-OCFP's, less
                        WS18-ALL's, from the six reports' own coverage. That holds only if each of the two has 20
                        names or more in every month with a value, which is checked. The earlier review's blind second
                        version (own_values_<index>.json) is the second source for the three counts
  WS18-RDM by sector    the share of its values in the lab's sectors Technology / Software, Biotech / Pharma,
                        Healthcare Services and Industrials / Materials, from its reports' coverage by sector

THE RULE FOR "COMES BACK", set here before any of it is worked out
  from the months       1e-9 of the report file's figure; a side or a word must be the same
  a noise bar           within 0.0001 of the report file's: the t values are saved to four decimals
  a share of the noise  within one noise feature of the report file's (1 / 4,000 or 1 / 20,000)
  a chance by formula   within 0.0005 of power.json; by blocks within 0.015 (another seed and other draws)
  an interval's end     Student's within 1e-7 and the noise bar's width within 1e-5 of left_possible.json; by blocks
                        within a quarter of the mean's standard error
  a word                the same as the file's and as the findings report's
  a printed figure      this file's figure at the cell's own rounding, with the tolerance above where it has one

WS18-RDM'S NOISE BAR, WHICH ITS VERDICT TURNS ON. Its t passes Student's bar, so "not shown" rests on the noise bar.
Beside the bar made again: the bar of each of the five sets of 4,000 that the 20,000 saved values hold in the order
drawn (the report's is the first); the 5% bar of all 20,000; the share s of all 20,000 at or beyond the t; and the
chance that a new draw of 4,000 has 200 or fewer beyond the t, which is what a bar at or below the t needs, with s
taken at the low end of its own 99.9% interval (Clopper and Pearson). THE WORD, fixed here: another draw "could have
changed the verdict" if any of the five bars is at or below the t, or if that chance is 1 in 1,000 or more; otherwise
it "could not have, short of a chance under 1 in 1,000". The seed was registered before the run, so which draw was
used was not a choice made with a result in hand; this asks only how far the bar is from the t.

    (from the working copy's top) python -m research.reviews.ws_18.numbers_again
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import subprocess
from pathlib import Path

import numpy as np
import yaml
from scipy import optimize, stats

REPO = Path(__file__).resolve().parents[3]
RUNS = REPO / "research" / "workstreams" / "ws_18" / "results"
FINDINGS = REPO / "research" / "findings" / "ws_18.md"
REGISTRY = REPO / "research" / "registry" / "ws_18.yaml"
RESULT = Path(__file__).resolve().parent / "results" / "numbers_again.json"
INDEXES = (("sp500", "S&P 500"), ("sp400", "S&P 400"))
TRUE_ICS = (0.01, 0.02, 0.03, 0.05)
SIZES = (0.0, 0.01, 0.02, 0.03, 0.05)
DRAWS, BLOCK, SEED = 20_000, 6, 30_12_2026
EXACT, NOISE_BAR, FORMULA, BLOCK_CHANCE, BLOCK_END_IN_SE = 1e-9, 1e-4, 5e-4, 0.015, 0.25
FIRST_MONTH, LAST_DISCOVERY, LAST_VALIDATION = "2016-01", "2021-10", "2024-05"
SECTORS = ("Technology / Software", "Biotech / Pharma", "Healthcare Services", "Industrials / Materials")
NUMBER = re.compile(r"(?<![A-Za-z0-9&.])(?<!S&P )([-+]?\d[\d,]*(?:\.\d+)?)(?![A-Za-z0-9-])")
ONE_IN_A_THOUSAND = 0.001


def summary(values) -> dict:
    x = np.asarray(list(values), dtype=float)
    n, mean, sd = len(x), float(x.mean()), float(x.std(ddof=1))
    return {"n": n, "mean": mean, "sd": sd, "t": mean / (sd / math.sqrt(n))}


def students_bar(alpha: float, df: float) -> float:
    return float(stats.t.ppf(1 - alpha / 2, df))


def students_p(t: float, df: float) -> float:
    return float(2 * stats.t.sf(abs(t), df))


def noise_bar(ts, share: float) -> float:
    return float(np.quantile(np.abs(ts), 1 - share))


def share_at_or_beyond(ts, t: float) -> float:
    return float(np.mean(np.abs(ts) >= abs(t)))


def ts_of(text: str) -> np.ndarray:
    return np.array([int(word) for word in text.split()], dtype=float) / 10_000


def digest(rows: dict) -> str:
    return hashlib.sha256("\n".join(f"{name}: {rows[name]}" for name in sorted(rows)).encode("ascii")).hexdigest()


def split_of(day: str) -> str:
    month = day[:7]
    if month < FIRST_MONTH or month > LAST_VALIDATION:
        raise ValueError(f"{day} is outside discovery and validation")
    return "discovery" if month <= LAST_DISCOVERY else "validation"


def reads(t: float, students: float, noise: float) -> str:
    return "clears both bars" if abs(t) > students and abs(t) > noise else "not shown"


def chance_by_formula(true: float, *, sd: float, n: int, bar: float) -> float:
    return float(stats.nct.sf(bar, n - 1, true * math.sqrt(n) / sd))


def true_ic_for(chance: float, *, sd: float, n: int, bar: float) -> float:
    return float(optimize.brentq(lambda ic: chance_by_formula(ic, sd=sd, n=n, bar=bar) - chance, 0.0, 1.0, xtol=1e-12))


def drawn_in_blocks(x: np.ndarray, rng, *, draws: int = DRAWS, block: int = BLOCK) -> np.ndarray:
    n = len(x)
    starts = rng.integers(0, n, size=(draws, math.ceil(n / block)))
    places = (starts[:, :, None] + np.arange(block)[None, None, :]) % n
    return x[places.reshape(draws, -1)[:, :n]]


def chances_by_blocks(months, bar: float, rng, *, draws: int = DRAWS) -> dict:
    x = np.asarray(months, dtype=float)
    rows = drawn_in_blocks(x - x.mean(), rng, draws=draws)
    means, errors = rows.mean(axis=1), rows.std(axis=1, ddof=1) / math.sqrt(len(x))
    return {true: float(np.mean((means + true) / errors > bar)) for true in TRUE_ICS}


def word_for_chances(by_formula: float, by_blocks: float) -> str:
    if by_formula >= 0.95 and by_blocks >= 0.95:
        return "almost surely seen"
    return "mostly missed" if by_formula < 0.5 and by_blocks < 0.5 else "neither"


def interval_students(mean: float, se: float, n: int, alpha: float) -> tuple:
    width = students_bar(alpha, n - 1) * se
    return mean - width, mean + width


def interval_by_blocks(months, alpha: float, rng, *, draws: int = DRAWS) -> tuple:
    x = np.asarray(months, dtype=float)
    n, mean = len(x), float(x.mean())
    se = float(x.std(ddof=1)) / math.sqrt(n)
    rows = drawn_in_blocks(x, rng, draws=draws)
    means, errors = rows.mean(axis=1), rows.std(axis=1, ddof=1) / math.sqrt(n)
    plain = np.quantile(means, [alpha / 2, 1 - alpha / 2])
    drawn_t = np.quantile((means - mean) / errors, [alpha / 2, 1 - alpha / 2])
    return float(min(plain[0], mean - drawn_t[1] * se)), float(max(plain[1], mean - drawn_t[0] * se))


def word_for_size(size: float, ways) -> str:
    inside = [low <= size <= high for low, high in ways]
    return "inside" if all(inside) else "at the edge" if any(inside) else "outside"


def chance_another_draws_bar_is_at_or_below(share: float, *, features: int, level: float) -> float:
    """The chance that at most level x features of a new draw are beyond a t that a share of all noise is beyond."""
    return float(stats.binom.cdf(int(level * features), features, share))


def tables(text: str) -> list:
    """[(the cells of the first row, [the cells of each row under the rule])] for every table of a page."""
    found, lines = [], text.splitlines()
    cells = lambda line: [cell.strip() for cell in line.strip().strip("|").split("|")]
    at = 0
    while at < len(lines):
        if lines[at].startswith("|") and at + 1 < len(lines) and lines[at + 1].startswith("|---"):
            end = at + 2
            while end < len(lines) and lines[end].startswith("|"):
                end += 1
            found.append((cells(lines[at]), [cells(line) for line in lines[at + 2:end]]))
            at = end
        else:
            at += 1
    return found


def table_headed(found: list, start: str, holding: str | None = None) -> tuple:
    for head, rows in found:
        if head[0].startswith(start) and (holding is None or any(holding in cell for cell in head)):
            return head, rows
    raise LookupError(f"no table whose first cell starts {start!r}" + (f" and holds {holding!r}" if holding else ""))


def numbers_in(cell: str) -> list:
    """[(the figure, its decimals)] for each figure printed in a cell; the digits of a name are not one."""
    return [(float(word.replace(",", "")), len(word.split(".")[1]) if "." in word else 0) for word in NUMBER.findall(cell)]


def printed_agrees(printed: float, decimals: int, value: float, within: float = 0.0) -> bool:
    return abs(printed - value) <= 0.5 * 10 ** -decimals + within + 1e-9


class Held:
    """What was held, and what did not come back."""

    def __init__(self):
        self.count, self.not_back = 0, []

    def number(self, where: str, mine: float, theirs, within: float) -> None:
        self.count += 1
        if theirs is None or abs(mine - theirs) > within:
            self.not_back.append({"where": where, "mine": mine, "theirs": theirs, "within": within})

    def same(self, where: str, mine, theirs) -> None:
        self.count += 1
        if mine != theirs:
            self.not_back.append({"where": where, "mine": mine, "theirs": theirs})

    def printed(self, where: str, cell: str, values: list, within: float = 0.0) -> None:
        found = numbers_in(cell)
        self.count += len(values)
        if len(found) != len(values):
            self.not_back.append({"where": where, "mine": values, "theirs": cell, "why": "another number of figures"})
            return
        for (printed, decimals), value in zip(found, values):
            if not printed_agrees(printed, decimals, value, within):
                self.not_back.append({"where": where, "mine": value, "theirs": cell, "within": within})


def _json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def of_one_report(entry: str, tier: str, sign: int, seed: int, index: str, held: Held) -> dict:
    where = f"{entry}, {index}"
    report, saved = _json(RUNS / f"{entry}_{index}.json"), _json(RUNS / f"{entry}_{index}_noise1.json")
    rows, first = saved["t_in_ten_thousandths"], saved["the_5_percent_bar_reads_the_first"]
    held.same(f"{where}: the digest of the noise t values", digest(rows), report["noise_t_values"]["sha256_of_the_values"])
    hold = report["by_horizon"]["21"]
    ic = hold["ic"]
    held.same(f"{where}: the seed in the noise file and in the report", (saved["noise_seed"], ic["both_bars"]["seed"], ic["tier_b"]["seed"]), (seed, seed, seed))
    months = dict(sorted(ic["by_date"].items()))
    splits = [split_of(day) for day in months]                                            # a month outside the two splits stops the script
    x = np.array(list(months.values()), dtype=float)
    got = summary(x)
    for name, key in (("months", "n_dates"), ("mean", "mean"), ("spread", "sd"), ("t", "t")):
        held.number(f"{where}: the headline's {name}", got["n" if key == "n_dates" else key], ic[key], EXACT)
    n, t, ts = got["n"], got["t"], ts_of(rows["21, every month"])
    at_5, at_half = (students_bar(0.05, n - 1), noise_bar(ts[:first], 0.05)), (students_bar(0.005, n - 1), noise_bar(ts, 0.005))
    held.number(f"{where}: Student's bar at 5%", at_5[0], ic["both_bars"]["students_bar"], EXACT)
    held.number(f"{where}: the noise bar at 5%", at_5[1], ic["both_bars"]["noise_bar"], NOISE_BAR)
    held.number(f"{where}: Student's bar at 0.5%", at_half[0], ic["tier_b"]["students_bar"], EXACT)
    held.number(f"{where}: the noise bar at 0.5%", at_half[1], ic["tier_b"]["noise_bar"], NOISE_BAR)
    shares = share_at_or_beyond(ts[:first], t), share_at_or_beyond(ts, t)
    held.number(f"{where}: the share of the first noise features beyond the t", shares[0], ic["both_bars"]["share_of_noise_beyond_the_t"], 1 / first + 1e-9)
    held.number(f"{where}: the share of all the noise features beyond the t", shares[1], ic["tier_b"]["share_of_noise_beyond_the_t"], 1 / len(ts) + 1e-9)
    judged = {}
    for name, theirs, values in [(split, hold["by_split"][split], [value for value, its in zip(x, splits) if its == split]) for split in ("discovery", "validation")] \
            + [("incremental", hold["incremental"]["ic"], list(hold["incremental"]["ic"]["by_date"].values()))]:
        part = summary(values)
        for key in ("n", "mean", "t"):
            held.number(f"{where}: {name}, {key}", part[key], theirs["n_dates" if key == "n" else key], EXACT)
        side = part["mean"] * sign > 0
        held.same(f"{where}: {name}, on the predicted side", side, theirs["sign"]["holds"])
        row = f"21, by split: {name}" if name != "incremental" else "21, incremental"
        bar = noise_bar(ts_of(rows[row])[:first], 0.05)
        held.number(f"{where}: {name}, its noise bar", bar, theirs["bars_beside"]["noise_bar"], NOISE_BAR)
        judged[name] = {"months": part["n"], "mean": part["mean"], "t": part["t"], "on_the_predicted_side": side, "noise_bar": bar}
    neutral = summary(hold["sector_neutral"]["ic"]["by_date"].values())
    for key in ("n", "mean", "t"):
        held.number(f"{where}: sector-neutral, {key}", neutral[key], hold["sector_neutral"]["ic"]["n_dates" if key == "n" else key], EXACT)
    longer = {}
    for days in ("63", "126"):
        whole = report["by_horizon"][days]["ic"]
        non = whole["non_overlapping"]
        fixed = next(one for one in non["by_offset"] if one["offset"] == non["fixed_offset"])
        for day in fixed["dates"]:
            split_of(day)
        part = summary(whole["by_date"][day] for day in fixed["dates"])
        for key in ("n", "mean", "t"):
            held.number(f"{where}: {days} days, {key}", part[key], fixed["n_dates" if key == "n" else key], EXACT)
        bars = students_bar(0.05, part["n"] - 1), noise_bar(ts_of(rows[f"{days}, the fixed offset"])[:first], 0.05)
        held.number(f"{where}: {days} days, Student's bar", bars[0], non["both_bars"]["students_bar"], EXACT)
        held.number(f"{where}: {days} days, the noise bar", bars[1], non["both_bars"]["noise_bar"], NOISE_BAR)
        clears = reads(part["t"], *bars) == "clears both bars"
        held.same(f"{where}: {days} days, clears both", clears, non["both_bars"]["clears_both"])
        longer[days] = {"dates": part["n"], "t": part["t"], "students_bar": bars[0], "noise_bar": bars[1], "clears_both": clears}
    one = {"months": n, "mean": got["mean"], "sd": got["sd"], "se": got["sd"] / math.sqrt(n), "t": t, "at_5_percent": at_5, "at_half_a_percent": at_half,
           "share_of_the_first_noise_at_or_beyond_the_t": shares[0], "share_of_all_the_noise_at_or_beyond_the_t": shares[1], "students_p": students_p(t, n - 1),
           "judged_by_their_sign": judged, "sector_neutral": {"months": neutral["n"], "mean": neutral["mean"], "t": neutral["t"]}, "longer_holds": longer,
           "on_the_predicted_side": got["mean"] * sign > 0, "price_only_mean_as_the_report_has_it": report["price_only_headline"]["mean"]}
    if index == "sp500":
        bars = at_5 if tier == "A" else at_half
        one["verdict"] = reads(t, *bars)
        one["fdr_input"] = max(one["students_p"], shares[1])
        held.same(f"{where}: the verdict at tier {tier}", one["verdict"], report["verdict_at_the_registered_tier"]["reads"])
        held.same(f"{where}: the registered tier, sign and seed in the report", (tier, sign, seed), tuple(report["registered"][key] for key in ("tier", "predicted_sign", "noise_seed")))
        held.number(f"{where}: the FDR step's input", one["fdr_input"], report["fdr_input"]["p"], 1 / len(ts) + 1e-9)
        held.same(f"{where}: no clause in the S&P 500", None, report["the_sp400s_clause"])
    else:
        clause = report["the_sp400s_clause"]
        one["clears_both_at_5_percent"] = reads(t, *at_5) == "clears both bars"
        held.same(f"{where}: the clause's side", one["on_the_predicted_side"], clause["on_the_predicted_side"])
        if tier == "B":
            held.same(f"{where}: the clause's two bars at 5%", one["clears_both_at_5_percent"], clause["clears_both_at_5_percent"])
        held.same(f"{where}: no verdict at the tier in the S&P 400", (None, None), (report["verdict_at_the_registered_tier"], report["fdr_input"]["p"]))
    one["_months"], one["_ts"], one["_first"], one["_report"] = x, ts, first, report
    return one


def yes(holds: bool) -> str:
    return "yes" if holds else "no"


def clause_words(tier: str, sp400: dict) -> str:
    words = f"on the predicted side: {yes(sp400['on_the_predicted_side'])}"
    return words + (f"; clears both bars at 5%: {yes(sp400['clears_both_at_5_percent'])}" if tier == "B" else "")


def main() -> None:
    from research.lab import results

    held, rng = Held(), np.random.default_rng(SEED)
    registered = {one["id"]: one for one in yaml.safe_load(REGISTRY.read_text(encoding="utf-8"))["questions"]}
    each = {entry: {index: of_one_report(entry, one["tier"], one["predicted_sign"], one["noise_seed"], index, held) for index, _ in INDEXES} for entry, one in registered.items()}
    for entry, one in registered.items():
        sp500, sp400 = each[entry]["sp500"], each[entry]["sp400"]
        held.same(f"{entry}: the registry's recorded result", f"{sp500['verdict']} (t {sp500['t']:.2f}); the S&P 400, " + clause_words(one["tier"], sp400).replace(";", ","), one["result"])

    power, left = _json(RUNS / "power.json")["each"], _json(RUNS / "left_possible.json")["each"]
    could_see, gaps = {}, {"by_formula": 0.0, "by_blocks": 0.0}
    for entry, one in registered.items():
        could_see[entry] = {}
        for key, index, tier in [("sp500", "sp500", one["tier"])] + ([("sp400_at_5_percent", "sp400", "A")] if one["tier"] == "B" else []):
            mine, theirs, where = each[entry][index], power[entry][key], f"{entry}, {key}: what the test could see"
            bar = max(mine["at_5_percent"] if tier == "A" else mine["at_half_a_percent"])
            formula = {true: chance_by_formula(true, sd=mine["sd"], n=mine["months"], bar=bar) for true in TRUE_ICS}
            blocks = chances_by_blocks(mine["_months"], bar, rng)
            reach, for_80 = bar * mine["se"], true_ic_for(0.80, sd=mine["sd"], n=mine["months"], bar=bar)
            held.number(f"{where}, the higher bar", bar, theirs["bar"], NOISE_BAR)
            held.number(f"{where}, the mean that reaches the bar", reach, theirs["mean_ic_at_which_t_is_the_bar"], 1e-5)
            held.number(f"{where}, the true IC for an 80% chance", for_80, theirs["true_ic_for_a_chance_of"]["80%"], FORMULA)
            for true in TRUE_ICS:
                held.number(f"{where}, by formula at {true}", formula[true], theirs["by_formula"][str(true)], FORMULA)
                held.number(f"{where}, by blocks at {true}", blocks[true], theirs["by_recorded_months"][str(true)], BLOCK_CHANCE)
                held.same(f"{where}, the word at {true}", word_for_chances(formula[true], blocks[true]), theirs["word"][str(true)])
                gaps["by_formula"] = max(gaps["by_formula"], abs(formula[true] - theirs["by_formula"][str(true)]))
                gaps["by_blocks"] = max(gaps["by_blocks"], abs(blocks[true] - theirs["by_recorded_months"][str(true)]))
            could_see[entry][key] = {"bar": bar, "by_formula": {str(true): formula[true] for true in TRUE_ICS}, "by_blocks": {str(true): blocks[true] for true in TRUE_ICS},
                                     "mean_that_reaches_the_bar": reach, "true_ic_for_an_80_percent_chance": for_80}

    possible, widest_gap = {}, 0.0
    for entry in registered:
        possible[entry] = {}
        for index, _ in INDEXES:
            mine, possible[entry][index] = each[entry][index], {}
            for level, alpha, noise in (("95%", 0.05, noise_bar(mine["_ts"][:mine["_first"]], 0.05)), ("all three at once", 0.05 / 3, noise_bar(mine["_ts"], 0.05 / 3))):
                theirs, where = left[entry][index], f"{entry}, {index}, {level}: what the result leaves possible"
                ways = {"by_students_t": interval_students(mine["mean"], mine["se"], mine["months"], alpha),
                        "by_the_noise_bars_width": (mine["mean"] - noise * mine["se"], mine["mean"] + noise * mine["se"]),
                        "by_blocks": interval_by_blocks(mine["_months"], alpha, rng)}
                ways["the_widest"] = (min(low for low, _ in ways.values()), max(high for _, high in ways.values()))
                for way, within in (("by_students_t", 1e-7), ("by_the_noise_bars_width", 1e-5), ("by_blocks", BLOCK_END_IN_SE * mine["se"]), ("the_widest", BLOCK_END_IN_SE * mine["se"])):
                    for end, name in enumerate(("lower", "upper")):
                        held.number(f"{where}, {way}, {name} end", ways[way][end], theirs[level][way][end], within)
                        if way in ("by_blocks", "the_widest"):
                            widest_gap = max(widest_gap, abs(ways[way][end] - theirs[level][way][end]) / mine["se"])
                words = {str(size): word_for_size(size, [ways[way] for way in ("by_students_t", "by_the_noise_bars_width", "by_blocks")]) for size in SIZES}
                for size, word in words.items():
                    held.same(f"{where}, the word at {size}", word, theirs["word"][level][size])
                possible[entry][index][level] = {**{way: list(ends) for way, ends in ways.items()}, "word": words}

    rdm = each["WS18-RDM"]["sp500"]
    t, ts, first = abs(rdm["t"]), rdm["_ts"], rdm["_first"]
    five = [noise_bar(ts[start:start + first], 0.05) for start in range(0, len(ts), first)]
    beyond = int(np.sum(np.abs(ts) >= t))
    low_share = float(stats.beta.ppf(ONE_IN_A_THOUSAND / 2, beyond, len(ts) - beyond + 1))
    chance = chance_another_draws_bar_is_at_or_below(low_share, features=first, level=0.05)
    could = any(bar <= t for bar in five) or chance >= ONE_IN_A_THOUSAND
    another = {"the_t": rdm["t"], "students_bar": rdm["at_5_percent"][0], "the_noise_bar_made_again": rdm["at_5_percent"][1], "the_reports_own_interval_of_its_bar": rdm["_report"]["by_horizon"]["21"]["ic"]["both_bars"]["noise_bar_interval"],
               "the_bar_of_each_4000_in_the_order_drawn": five, "the_5_percent_bar_of_all_20000": noise_bar(ts, 0.05), "noise_features_at_or_beyond_the_t": beyond, "of": len(ts),
               "share_at_or_beyond_the_t": beyond / len(ts), "that_share_at_the_low_end_of_its_99_9_percent_interval": low_share,
               "chance_a_new_draws_bar_is_at_or_below_the_t_at_that_low_end": chance, "the_same_chance_at_the_share_itself": chance_another_draws_bar_is_at_or_below(beyond / len(ts), features=first, level=0.05),
               "the_word": "could have changed the verdict" if could else "could not have, short of a chance under 1 in 1,000",
               "the_others_fail_on_students_bar_alone": {entry: abs(each[entry]["sp500"]["t"]) < each[entry]["sp500"]["at_5_percent" if registered[entry]["tier"] == "A" else "at_half_a_percent"][0] for entry in ("WS18-OCFP", "WS18-ALL")}}

    page = FINDINGS.read_text(encoding="utf-8")
    found, made_of, sectors = tables(page), {}, {}
    printed_made_of = {row[0]: row for row in table_headed(found, "Index", "From both entries")[1]}
    for index, label in INDEXES:
        cover = {entry: each[entry][index]["_report"]["coverage"] for entry in registered}
        have = {entry: cover[entry]["all"]["with_a_value"] for entry in registered}
        fewest = {entry: min(day["with_a_value"] for name, day in cover[entry]["by_date"].items() if name not in cover[entry]["too_few_names"]["months"] and name[:7] not in cover[entry]["too_few_names"]["months"])
                  for entry in ("WS18-RDM", "WS18-OCFP")}
        both, total = have["WS18-RDM"] + have["WS18-OCFP"] - have["WS18-ALL"], have["WS18-ALL"]
        parts = {"with_a_value": total, "from_both": both, "from_rdm_alone": total - have["WS18-OCFP"], "from_ocfp_alone": total - have["WS18-RDM"], "fewest_names_in_a_month": fewest,
                 "the_count_holds": min(fewest.values()) >= 20}
        made_of[index] = parts
        held.same(f"{index}: each of the two has 20 names or more in every month with a value", parts["the_count_holds"], True)
        second = _json(Path(__file__).resolve().parent / "results" / f"own_values_{index}.json")["each"]
        for entry in registered:
            held.same(f"{entry}, {index}: values, the report's coverage and the blind second version", have[entry], second[entry]["member_months_with_a_value"])
        row = printed_made_of[label]
        held.printed(f"{index}: WS18-ALL's make-up as printed, the total", row[1], [total])
        for cell, key in ((row[2], "from_both"), (row[3], "from_rdm_alone"), (row[4], "from_ocfp_alone")):
            held.printed(f"{index}: WS18-ALL's make-up as printed, {key}", cell, [parts[key], 100 * parts[key] / total])
        by_sector = cover["WS18-RDM"]["by_sector"]
        sectors[index] = {"with_a_value": have["WS18-RDM"], "in_the_four_sectors": sum(by_sector[name]["with_a_value"] for name in SECTORS), "every_sector_sums_to_the_total": sum(one["with_a_value"] for one in by_sector.values()) == have["WS18-RDM"]}
        sectors[index]["share_pct"] = 100 * sectors[index]["in_the_four_sectors"] / have["WS18-RDM"]

    hypotheses, rules = {row[0]: row for row in table_headed(found, "ID")[1]}, {row[0]: row for row in table_headed(found, "Entry", "Predicted sign, discovery")[1]}
    see = {row[0]: row for row in table_headed(found, "Entry", "Spread of its months")[1]}
    see_b = {row[0]: row for row in table_headed(found, "Entry, tier B")[1]}
    for entry, one in registered.items():
        sp500, sp400, where = each[entry]["sp500"], each[entry]["sp400"], f"{entry}: the findings report as printed"
        bars, row = sp500["at_5_percent" if one["tier"] == "A" else "at_half_a_percent"], hypotheses[entry]
        for cell, values in ((row[4], [sp500["mean"]]), (row[5], [sp500["t"]]), (row[6], [bars[0]]), (row[7], [bars[1]]), (row[9], [sp500["price_only_mean_as_the_report_has_it"]]), (row[10], [sp400["mean"]]),
                             (row[12], [sp500["judged_by_their_sign"]["incremental"]["mean"], sp500["judged_by_their_sign"]["incremental"]["t"]]), (row[13], [sp500["sector_neutral"]["mean"]])):
            held.printed(f"{where}, the table of hypotheses", cell, values)
        held.same(f"{where}, the table of hypotheses, tier, verdict and clause", (row[3], row[8], row[11]), (one["tier"], sp500["verdict"], clause_words(one["tier"], sp400)))
        row = rules[entry]
        held.same(f"{where}, Section 6.4's rules", tuple(row[1:6]), (sp500["verdict"], *(yes(sp500["judged_by_their_sign"][name]["on_the_predicted_side"]) for name in ("discovery", "validation", "incremental")), clause_words(one["tier"], sp400)))
        held.printed(f"{where}, the FDR step's input", row[6], [sp500["fdr_input"]], 1 / 20_000)
        for row, mine in [(see[entry], could_see[entry]["sp500"])] + ([(see_b[entry], could_see[entry]["sp400_at_5_percent"])] if one["tier"] == "B" else []):
            chances = row[5:9] if len(row) > 6 else row[2:6]
            if len(row) > 6:
                held.printed(f"{where}, what the test could see: spread, months, bar", " ".join(row[2:5]), [sp500["sd"], sp500["months"], mine["bar"]])
                held.printed(f"{where}, what the test could see: the mean that reaches the bar, the true IC for 80%", " ".join(row[9:11]), [mine["mean_that_reaches_the_bar"], mine["true_ic_for_an_80_percent_chance"]], FORMULA)
            else:
                held.printed(f"{where}, tier B in the S&P 400: the bar", row[1], [mine["bar"]])
            for cell, true in zip(chances, TRUE_ICS):
                figures = numbers_in(cell)
                held.count += 2
                if len(figures) != 2 or not printed_agrees(figures[0][0], figures[0][1], 100 * mine["by_formula"][str(true)], 100 * FORMULA) \
                        or not printed_agrees(figures[1][0], figures[1][1], 100 * mine["by_blocks"][str(true)], 100 * BLOCK_CHANCE):
                    held.not_back.append({"where": f"{where}, the chances as printed at {true}", "mine": [mine["by_formula"][str(true)], mine["by_blocks"][str(true)]], "theirs": cell})
    for index, label in INDEXES:
        alone = {row[0]: row for row in table_headed(found, f"Each entry by itself, {label}")[1]}
        at_once = {row[0]: row for row in table_headed(found, f"All three read at once, {label}")[1]}
        for entry in registered:
            mine, se, where = possible[entry][index], each[entry][index]["se"], f"{entry}, {index}: the intervals as printed"
            row = alone[entry]
            held.printed(f"{where}, the mean", row[1], [each[entry][index]["mean"]])
            held.printed(f"{where}, by Student's t", row[2], mine["95%"]["by_students_t"], 1e-7)
            held.printed(f"{where}, by the noise bar's width", row[3], mine["95%"]["by_the_noise_bars_width"], 1e-5)
            held.printed(f"{where}, by blocks", row[4], mine["95%"]["by_blocks"], BLOCK_END_IN_SE * se)
            held.same(f"{where}, the words, each by itself", row[5:10], [mine["95%"]["word"][str(size)] for size in SIZES])
            held.printed(f"{where}, the widest with all three at once", at_once[entry][1], mine["all three at once"]["the_widest"], BLOCK_END_IN_SE * se)
            held.same(f"{where}, the words, all three at once", at_once[entry][2:7], [mine["all three at once"]["word"][str(size)] for size in SIZES])
    neutral = {row[0]: row for row in table_headed(found, "WS18-RDM, sector-neutral")[1]}
    for index, label in INDEXES:
        mine = each["WS18-RDM"][index]["sector_neutral"]
        held.printed(f"WS18-RDM, {index}: its sector-neutral row as printed", " ".join(neutral[label][1:4]), [mine["mean"], mine["t"], mine["months"]])
        held.same(f"WS18-RDM, {index}: its sector-neutral row has no verdict", neutral[label][4], "no verdict")
    sp500 = each["WS18-RDM"]["sp500"]
    at = lambda true: [100 * could_see[entry]["sp500"]["by_formula"][str(true)] for entry in registered]
    longer_clear = sum(each[entry][index]["longer_holds"][days]["clears_both"] for entry in registered for index, _ in INDEXES for days in ("63", "126"))
    sentences = {
        "the bottom line's t and bars for WS18-RDM": f"(t {sp500['t']:+.2f}, bars {sp500['at_5_percent'][0]:.2f} and {sp500['at_5_percent'][1]:.2f})",
        "the share of the 4,000 noise features with a t as large": f"Of those, {100 * sp500['share_of_the_first_noise_at_or_beyond_the_t']:.1f}% have a t as large as this entry's",
        "WS18-RDM's share in the four sectors": f"hold {sectors['sp500']['share_pct']:.1f}% of its values in the S&P 500 and {sectors['sp400']['share_pct']:.1f}% in the S&P 400",
        "the bottom line's chances at 0.01": f"an entry clears its bars {min(at(0.01)):.1f}% to {max(at(0.01)):.1f}% of the time",
        "the bottom line's chances at 0.03": f"with a true rank IC of 0.03 it is {min(at(0.03)):.1f}% to {max(at(0.03)):.1f}%",
        "the longer holds that clear both bars": f"Of 12 such rows {longer_clear} clear both bars"}
    for name, sentence in sentences.items():
        held.same(f"a sentence of the findings report: {name}: {sentence!r}", sentence in page, True)

    strip = lambda one: {key: (list(value) if isinstance(value, tuple) else value) for key, value in one.items() if not key.startswith("_")}
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, check=True, text=True).stdout.strip()
    written = results.write_new(RESULT, {
        "what_it_is": "WS-18's key numbers made again by the red team from the six committed reports and their saved noise t values; the method and the rules are this script's own text",
        "commit": commit, "no_return_read": True, "seed": SEED, "draws": DRAWS, "blocks": f"circular blocks of {BLOCK}",
        "figures_held": held.count, "came_back": held.count - len(held.not_back), "not_back": held.not_back,
        "largest_gap_from_power_json": gaps, "largest_gap_of_a_block_interval_in_standard_errors": widest_gap,
        "each": {entry: {index: strip(one) for index, one in by_index.items()} for entry, by_index in each.items()},
        "what_a_test_could_see": could_see, "what_a_result_leaves_possible": possible, "ws18_rdm_another_draw_of_the_noise": another,
        "ws18_all_made_of": made_of, "ws18_rdm_in_the_four_sectors": sectors, "sentences_looked_for": sentences})
    print(written.name, "| held", held.count, "| came back", held.count - len(held.not_back), "| not back", len(held.not_back))
    for one in held.not_back[:25]:
        print("  NOT BACK:", one)
    print("  largest gaps from power.json:", {key: round(value, 5) for key, value in gaps.items()}, "| block intervals, in standard errors:", round(widest_gap, 3))
    print("  WS18-RDM, another draw:", {key: (round(value, 6) if isinstance(value, float) else value) for key, value in another.items() if not isinstance(value, (list, dict))})
    print("  the five bars:", [round(bar, 4) for bar in five])


if __name__ == "__main__":
    from research.lab import paths, pull
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    with pull.no_network():
        main()
