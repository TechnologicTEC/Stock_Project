"""
The red team's first question on WS-02's findings report: what its results LEAVE POSSIBLE. Written and committed before it is
run.

NO NEW RETURN IS READ and no entry is run. The inputs are the 16 committed reports (each month's rank IC at 21 trading days), the
16 files of noise t values that the runs saved beside them, and, only to set the report's own words beside these, the workstream's
power.json.

TWO QUESTIONS THAT ARE KEPT APART
  what the test could see      asked before a result is known: had the true rank IC been of some size, how often would the entry have
                               cleared its bars? That is power. The report's table gives it, and numbers_again.py makes it again.
  what the result leaves       asked once the result is known: which true rank ICs are these 101 months consistent with? That is an
  possible                     interval round the mean that was measured. Power does not answer it. Power reads only that the entry
                               did not clear, and not where its t came out: an entry with a t of -0.1 and one with a t just under
                               its bar get the same word from it. And a stricter bar (tier B's) lowers power, so by power a stricter
                               test would rule out LESS, though the months are the same.
This script answers the second question, three ways.

THE THREE WAYS, for one entry in one index. The months are x, n of them, their mean m, their spread s (n - 1 below), se = s / root n.
A "true IC" is a rank IC that holds on average over these months, for this definition, over the names it covers.
  by Student's t        m +/- c x se, where c is the two-sided 5% point of Student's t on n - 1.
  by the noise bar's    m +/- b x se, where b is the report's own noise bar at 5%: the |t| that 5% of the run's first 4,000 sticky
  width                 noise features are beyond, on the same names, months and returns. It is made again here from the saved t
                        values (the 95% point of their sizes, as numpy places it) and must be the report's to 0.0002. It widens the
                        interval where returns that move together make a t spread wider than Student's.
  by resampling the     the months drawn again in circular blocks of 6, 20,000 times, which keeps their order inside a block. Two
  months in blocks      intervals are read from the draws. The plain one: the middle 95% of the drawn means. The studentised one: each
                        draw's (mean - m) / (its own s / root n) is a drawn t; the interval is m - (the 97.5% point of the drawn t) x
                        se to m - (the 2.5% point) x se. The interval "by blocks" is the wider at each end: the lower of the two lower
                        ends and the higher of the two upper ends.
Each is a 95% interval with both ends open to chance, so its upper end alone is a limit at 97.5%. The report's line for "ruled out"
is a chance of 95% on one side. So beside each interval the same three ways give THE UPPER LIMIT AT 95%, ONE SIDE: with the 5% point
of Student's t on one side; with the |t| that 10% of the noise features are beyond; and the higher of the 95% point of the drawn
means and m - (the 5% point of the drawn t) x se.

THE WORDS, settled before any interval is known. Of a supposed true IC, for one entry in one index:
  "outside"         it is outside all three 95% intervals: these months are not consistent with it, by any of the three ways
  "inside"          it is inside all three
  "at the edge"     anything else: the ways do not agree, and each is given
The sizes asked of every entry: 0, 0.01, 0.02, 0.03 and 0.05, which are the report's, with 0 added. An entry's registered rough
size is one of them (0.01 for the seven, 0.02 for WS02-ALL).

WHAT IS SET BESIDE THE REPORT'S OWN WORDS, in the S&P 500, where it uses them (power.json, `word`):
  the report says "ruled out"        and the size is not "outside": the report says more than the months do
  the report does not say it         and the size is "outside": the report says less than the months do
Both are listed. Nothing is changed in the report, its script or its result.

BESIDE THESE, with no word taken from them:
  - the same three intervals for all eight at once: each at a level of 1 - 0.05 / 8, so that the chance of any one of the eight
    missing its true IC is 5% at most (the noise bar's width there is the |t| that 0.625% of all 20,000 noise features are beyond);
  - the same at tier B's own level, 99.5% (Student's 0.5% point; the report's tier B noise bar);
  - the blocks another way, to see what rests on the choice of 6: one month at a time, circular blocks of 3 and of 12, and
    blocks of a random length, 6 on average. The wider interval of each;
  - how alike a month is to the month before (the correlation of the months with themselves, one month on).

A CHECK OF ITSELF comes first, on made-up months with a known answer, and the script stops if it fails: the Student's interval of
a made-up series is worked out by hand; resampling one month at a time from 101 made-up normal months must give an interval whose
ends are within a tenth of se of Student's; and a series with its mean moved by 0.05 must move every interval by exactly 0.05.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.ws_02.left_possible
"""
from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
RUNS = REPO / "research" / "workstreams" / "ws_02" / "results"
REGISTRY = REPO / "research" / "registry" / "ws_02.yaml"
RESULT = Path(__file__).resolve().parent / "results" / "left_possible.json"
INDEXES = ("sp500", "sp400")
SIZES = (0.0, 0.01, 0.02, 0.03, 0.05)
LEVEL, ENTRIES_AT_ONCE, TIER_B_LEVEL = 0.95, 8, 0.995
DRAWS, SEED = 20_000, 20_261_225
MAIN_BLOCKS = "circular blocks of 6"
OTHER_BLOCKS = ("one month at a time", "circular blocks of 3", "circular blocks of 12", "blocks of a random length, 6 on average")
NOISE_ROW, NOISE_BAR_WITHIN = "21, every month", 2e-4
OUTSIDE, INSIDE, EDGE = "outside", "inside", "at the edge"


def students_point(level: float, n: int, *, sides: int = 2) -> float:
    from scipy import stats as st

    return float(st.t.ppf(1.0 - (1.0 - level) / sides, n - 1))


def size_a_share_are_beyond(ts: np.ndarray, share: float) -> float:
    """The |t| that `share` of the values are beyond: the (1 - share) point of their sizes, between two neighbours as numpy places it."""
    sizes = np.sort(np.abs(ts))
    at = (len(sizes) - 1) * (1.0 - share)
    low = int(math.floor(at))
    high = min(low + 1, len(sizes) - 1)
    return float(sizes[low] + (at - low) * (sizes[high] - sizes[low]))


def places(n: int, way: str, rng) -> np.ndarray:
    """Which months make each drawn history: DRAWS rows of n places."""
    if way == "one month at a time":
        return rng.integers(0, n, size=(DRAWS, n))
    if way.startswith("circular blocks of "):
        block = int(way.rsplit(" ", 1)[1])
        starts = rng.integers(0, n, size=(DRAWS, -(-n // block)))
        return ((starts[:, :, None] + np.arange(block)[None, None, :]) % n).reshape(DRAWS, -1)[:, :n]
    if way == "blocks of a random length, 6 on average":
        out = np.empty((DRAWS, n), dtype=np.int64)
        out[:, 0] = rng.integers(0, n, size=DRAWS)
        for k in range(1, n):
            new = rng.random(DRAWS) < 1.0 / 6.0
            out[:, k] = np.where(new, rng.integers(0, n, size=DRAWS), (out[:, k - 1] + 1) % n)
        return out
    raise ValueError(way)


def by_blocks(months: np.ndarray, way: str, rng, levels: dict) -> dict:
    """{name of a level: {"plain", "studentised", "wider"}} and the one-sided upper limit, from one set of draws."""
    n, m = len(months), float(months.mean())
    se = float(months.std(ddof=1)) / math.sqrt(n)
    drawn = months[places(n, way, rng)]
    means = drawn.mean(axis=1)
    ts = (means - m) / (drawn.std(axis=1, ddof=1) / math.sqrt(n))
    out = {}
    for name, level in levels.items():
        tail = (1.0 - level) / 2.0
        plain = [float(np.quantile(means, tail)), float(np.quantile(means, 1.0 - tail))]
        studentised = [m - float(np.quantile(ts, 1.0 - tail)) * se, m - float(np.quantile(ts, tail)) * se]
        out[name] = {"plain": plain, "studentised": studentised, "wider": [min(plain[0], studentised[0]), max(plain[1], studentised[1])]}
    out["upper_limit_one_side_95"] = max(float(np.quantile(means, LEVEL)), m - float(np.quantile(ts, 1.0 - LEVEL)) * se)
    return out


def word_for(size: float, intervals: list) -> str:
    within = [low <= size <= high for low, high in intervals]
    return INSIDE if all(within) else OUTSIDE if not any(within) else EDGE


def of_one(months: np.ndarray, noise: np.ndarray, first: int, rng) -> dict:
    """One entry in one index. noise: the run's noise t values at 21 days on every month, in the order drawn; first: how many the 5% bar reads."""
    n, m, s = len(months), float(months.mean()), float(months.std(ddof=1))
    se = s / math.sqrt(n)
    at_once = 1.0 - (1.0 - LEVEL) / ENTRIES_AT_ONCE
    levels = {"95%": LEVEL, "all eight at once": at_once, "tier B's level, 99.5%": TIER_B_LEVEL}
    width = {"95%": {"students": students_point(LEVEL, n), "noise": size_a_share_are_beyond(noise[:first], 1.0 - LEVEL)},
             "all eight at once": {"students": students_point(at_once, n), "noise": size_a_share_are_beyond(noise, 1.0 - at_once)},
             "tier B's level, 99.5%": {"students": students_point(TIER_B_LEVEL, n), "noise": size_a_share_are_beyond(noise, 1.0 - TIER_B_LEVEL)}}
    blocks = by_blocks(months, MAIN_BLOCKS, rng, levels)
    out = {"months": n, "mean": m, "sd": s, "se": se, "t": m / se, "month_to_month_corr": float(np.corrcoef(months[:-1], months[1:])[0, 1])}
    for name in levels:
        out[name] = {"widths": width[name],
                     "by_students_t": [m - width[name]["students"] * se, m + width[name]["students"] * se],
                     "by_the_noise_bars_width": [m - width[name]["noise"] * se, m + width[name]["noise"] * se],
                     "by_blocks": blocks[name]["wider"], "by_blocks_plain": blocks[name]["plain"], "by_blocks_studentised": blocks[name]["studentised"]}
    three = [out["95%"][way] for way in ("by_students_t", "by_the_noise_bars_width", "by_blocks")]
    out["the_widest_of_the_three_at_95"] = [min(low for low, _ in three), max(high for _, high in three)]
    out["upper_limit_one_side_95"] = {"by_students_t": m + students_point(LEVEL, n, sides=1) * se,
                                      "by_the_noise_bars_width": m + size_a_share_are_beyond(noise[:first], 2.0 * (1.0 - LEVEL)) * se,
                                      "by_blocks": blocks["upper_limit_one_side_95"]}
    out["upper_limit_one_side_95"]["the_highest"] = max(out["upper_limit_one_side_95"].values())
    out["word"] = {str(size): word_for(size, three) for size in SIZES}
    out["each_way"] = {str(size): {way: bool(low <= size <= high) for way, (low, high) in zip(("by_students_t", "by_the_noise_bars_width", "by_blocks"), three)}
                       for size in SIZES}
    out["other_blocks_at_95"] = {way: by_blocks(months, way, rng, {"95%": LEVEL})["95%"]["wider"] for way in OTHER_BLOCKS}
    return out


def check_of_itself() -> None:
    """Made-up months with a known answer. Raises if this script's own arithmetic is not right."""
    rng = np.random.default_rng(7)
    made = np.array([0.1, -0.1] * 50 + [0.0])                       # mean 0, n 101, sum of squares 1: s = 0.1
    got = of_one(made, rng.standard_normal(20_000), 4_000, rng)
    c = students_point(0.95, 101)
    if abs(got["mean"]) > 1e-15 or abs(got["sd"] - 0.1) > 1e-12 or abs(c - 1.9839715185235518) > 1e-9:
        raise AssertionError("the made-up series' mean, spread or Student's point is not as worked out by hand")
    if max(abs(got["95%"]["by_students_t"][1] - c * 0.1 / math.sqrt(101)), abs(got["95%"]["by_students_t"][0] + c * 0.1 / math.sqrt(101))) > 1e-12:
        raise AssertionError("the Student's interval of the made-up series is not as worked out by hand")
    if abs(size_a_share_are_beyond(np.arange(-10.0, 11.0), 0.05) - float(np.quantile(np.abs(np.arange(-10.0, 11.0)), 0.95))) > 1e-12:
        raise AssertionError("the point that a share are beyond is not where numpy places it")
    normal = rng.standard_normal(101) * 0.1
    se = float(normal.std(ddof=1)) / math.sqrt(101)
    one_at_a_time = by_blocks(normal, "one month at a time", rng, {"95%": 0.95})["95%"]["studentised"]
    students = [float(normal.mean()) - c * se, float(normal.mean()) + c * se]
    if max(abs(a - b) for a, b in zip(one_at_a_time, students)) > 0.1 * se:
        raise AssertionError("drawing one month at a time does not give back Student's interval on normal months")
    moved = of_one(made + 0.05, rng.standard_normal(20_000), 4_000, np.random.default_rng(11))
    still = of_one(made, rng.standard_normal(20_000), 4_000, np.random.default_rng(11))
    for way in ("by_students_t", "by_blocks"):
        if max(abs(a - b - 0.05) for a, b in zip(moved["95%"][way], still["95%"][way])) > 1e-12:
            raise AssertionError(f"moving the mean by 0.05 does not move the interval {way} by 0.05")
    if word_for(0.03, [[0.0, 0.02], [0.0, 0.025], [-0.01, 0.029]]) != OUTSIDE or word_for(0.03, [[0.0, 0.02], [0.0, 0.04], [0.0, 0.01]]) != EDGE \
            or word_for(0.01, [[0.0, 0.02], [0.0, 0.04], [0.0, 0.01]]) != INSIDE:
        raise AssertionError("the words are not as settled")


def read(entry: str, index: str) -> tuple:
    report = json.loads((RUNS / f"{entry}_{index}.json").read_text(encoding="utf-8"))
    ic = report["by_horizon"]["21"]["ic"]
    months = np.array([ic["by_date"][day] for day in sorted(ic["by_date"])], dtype="float64")
    t = float(months.mean() / (months.std(ddof=1) / math.sqrt(len(months))))
    if len(months) != ic["n_dates"] or abs(t - ic["both_bars"]["t"]) > 1e-9 or abs(float(months.mean()) - ic["mean"]) > 1e-12:
        raise ValueError(f"{entry} {index}: the recorded mean or t does not come back from its months")
    saved = json.loads((REPO / report["noise_t_values"]["file"]).read_text(encoding="utf-8"))
    text = saved["t_in_ten_thousandths"][NOISE_ROW].split()
    if "-" in text:
        raise ValueError(f"{entry} {index}: a noise feature has no t")
    noise, first = np.array([int(one) for one in text], dtype="float64") / 10_000.0, int(saved["the_5_percent_bar_reads_the_first"])
    bars = {"5%": (size_a_share_are_beyond(noise[:first], 0.05), ic["both_bars"]["noise_bar"]), "0.5%": (size_a_share_are_beyond(noise, 0.005), ic["tier_b"]["noise_bar"])}
    for name, (mine, theirs) in bars.items():
        if abs(mine - theirs) > NOISE_BAR_WITHIN:
            raise ValueError(f"{entry} {index}: the noise bar at {name} made again from the saved values is {mine}, and the report's is {theirs}")
    return months, noise, first, {"the_reports_noise_bar_at_5": ic["both_bars"]["noise_bar"], "the_reports_tier_b_noise_bar": ic["tier_b"]["noise_bar"],
                                  "the_reports_students_bar_at_5": ic["both_bars"]["students_bar"], "noise_features": len(noise)}


def main() -> None:
    import yaml

    from research.lab import results

    check_of_itself()
    tiers = {entry["id"]: entry["tier"] for entry in yaml.safe_load(REGISTRY.read_text(encoding="utf-8"))["questions"]}
    sizes_registered = {entry["id"]: entry["rough_size"] for entry in yaml.safe_load(REGISTRY.read_text(encoding="utf-8"))["questions"]}
    theirs = json.loads((RUNS / "power.json").read_text(encoding="utf-8"))["each"]
    rng, each, says_more, says_less = np.random.default_rng(SEED), {}, [], []
    for entry, tier in tiers.items():
        each[entry] = {"tier": tier, "registered_rough_size": sizes_registered[entry]}
        for index in INDEXES:
            months, noise, first, about = read(entry, index)
            each[entry][index] = {**of_one(months, noise, first, rng), **about}
        for size in SIZES[1:]:
            reports_word, mine = theirs[entry]["sp500"]["word"][str(size)], each[entry]["sp500"]["word"][str(size)]
            row = {"entry": entry, "true_ic": size, "the_report": reports_word, "the_months": mine,
                   "the_reports_chances": [theirs[entry]["sp500"]["by_formula"][str(size)], theirs[entry]["sp500"]["by_recorded_months"][str(size)]],
                   "the_widest_interval": each[entry]["sp500"]["the_widest_of_the_three_at_95"]}
            if reports_word == "ruled out" and mine != OUTSIDE:
                says_more.append(row)
            if reports_word != "ruled out" and mine == OUTSIDE:
                says_less.append(row)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, check=True, text=True).stdout.strip()
    path = results.write_new(RESULT, {
        "what_it_is": "the true rank ICs that each entry's recorded months are consistent with, three ways, in both indexes; the method and the words are this script's own text",
        "commit": commit, "no_return_read": True, "seed": SEED, "draws": DRAWS, "blocks": MAIN_BLOCKS, "sizes": list(SIZES),
        "the_report_says_more_than_the_months": says_more, "the_report_says_less_than_the_months": says_less, "each": each})
    print(path.name, "| the report says more than the months:", len(says_more), "| says less:", len(says_less))
    for entry, one in each.items():
        for index in INDEXES:
            row = one[index]
            print(f"{entry:11s} {one['tier']} {index} mean {row['mean']:+.4f} t {row['t']:+.2f} |",
                  " ".join(f"{way.replace('by_', '').replace('_', ' ')} [{row['95%'][way][0]:+.4f}, {row['95%'][way][1]:+.4f}]" for way in ("by_students_t", "by_the_noise_bars_width", "by_blocks")),
                  "| upper, one side", f"{row['upper_limit_one_side_95']['the_highest']:+.4f}", "|", " ".join(f"{size}:{word}" for size, word in row["word"].items()))


if __name__ == "__main__":
    from research.lab import paths, pull
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    with pull.no_network():
        main()
