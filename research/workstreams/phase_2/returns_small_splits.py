"""
SMALL STOCK DIVIDENDS AND SPLITS THE SERIES LACKS. Part A of the returns (26 Dec 2026). ADDED AFTER returns_method.md WAS COMMITTED, and said so in the report: the
wider search turned up a stock dividend of 3% (Tootsie Roll, March 2026) on Alpaca's typed list that the lab does not carry, and none of the three ways can see one:
nothing is handed out but the company's own shares. Report 02c looked for splits of 1.5 times and more only. NOTHING IS CHANGED and no call is made.

The rule, written before it is run. A stock dividend is seen in a company's own filings: the average number of shares of a past quarter or year is filed again, larger by
the dividend. For each company, each average (basic and diluted) filed again in another filing at 1.01 to 1.49 times the figure before. A stock dividend is counted where
FOUR or more averages filed again in one filing moved by one ratio, all within 0.15% of their median, and by nothing else: a correction or a merger moves each period
by an amount of its own. It took effect after the last filing on the old basis and by the first on the new. For each, every key of the company: whether the lab scales for
it (its splits) in that time, to within 0.5%; and if not, whether what is carried holds it on some day of that time.
A split the lab scales for is counted and not listed.

A SECOND READING, ADDED AFTER THE FIRST RUN. The first found M.D.C.'s four and Lennar's one, and neither Tootsie Roll's nor Commerce Bancshares', which Alpaca's typed list
holds from 2020 on: they file too few averages again. So a stock dividend is also counted where TWO or more averages filed again in one filing moved by one whole percentage from 2
to 25, all that moved by 1% or more alike to within 0.1%; the same of the dividends a share a company files (of 20 cents or more), which fall by it; and a tag whose name says a
stock dividend, not zero, in a period that ends in 2016 or later. Each row says which reading found it. The first reading was then widened to counts that FELL by as much, since
one of the 43 days (Charter, 18 May 2016) was an exchange of one share for 0.9042. The first reading is kept as it was.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.returns_small_splits
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "returns_small_splits.json"
SMALLEST, LARGEST, FEWEST, ALIKE, WITHIN = 1.01, 1.49, 4, 0.0015, 0.005
WORKERS = 4


TAGS = ("StockIssuedDuringPeriodValueStockDividend", "StockIssuedDuringPeriodSharesStockDividends", "CommonStockDividendsShares", "DividendsCommonStockStock", "DividendsStock")


def whole(ratio: float) -> float | None:
    """The whole percentage from 2 to 25 a ratio is within 0.1% of, as a ratio."""
    near = round(ratio * 100) / 100
    return near if 1.02 <= near <= 1.25 and abs(ratio / near - 1) <= 0.001 else None


def restated_whole(rows: list[dict]) -> list[dict]:
    """The second reading: two or more averages filed again in one filing, all that moved by 1% or more alike, at one whole percentage."""
    series: dict = {}
    for row in rows:
        series.setdefault((row["tag"], row["start"], row["end"]), {}).setdefault((row["filed"], row["accn"]), float(row["val"]))
    moved: dict = {}
    for by_filing in series.values():
        filed = sorted(by_filing.items())
        for (first, old), (second, new) in zip(filed, filed[1:]):
            if old > 0 and new > 0 and abs(new / old - 1) >= 0.01:
                moved.setdefault(second, []).append((first[0], whole(new / old)))
    out = []
    for (by, _), found in sorted(moved.items()):
        sizes = {size for _, size in found}
        if len(found) >= 2 and len(sizes) == 1 and None not in sizes:
            one = {"ratio": sizes.pop(), "after": max(after for after, _ in found), "by": by, "figures": len(found)}
            if out and out[-1]["ratio"] == one["ratio"] and one["after"] < out[-1]["by"]:
                out[-1]["figures"] += one["figures"]
            else:
                out.append(one)
    return out


def restated_small(rows: list[dict]) -> list[dict]:
    """The first reading: the small stock dividends a company's averages show: [{"ratio", "after", "by", "figures"}], oldest first.
    rows   [{"tag", "start", "end", "filed", "accn", "val"}]"""
    series: dict = {}
    for row in rows:
        series.setdefault((row["tag"], row["start"], row["end"]), {}).setdefault((row["filed"], row["accn"]), float(row["val"]))
    moved: dict = {}
    for by_filing in series.values():
        filed = sorted(by_filing.items())
        for (first, old), (second, new) in zip(filed, filed[1:]):
            if old > 0 and new > 0:
                moved.setdefault(second, []).append((first[0], new / old))
    out = []
    for (by, _), found in sorted(moved.items()):
        changed = [(after, ratio) for after, ratio in found if SMALLEST <= max(ratio, 1 / ratio) <= LARGEST]
        if len(changed) < FEWEST:
            continue
        middle = median(ratio for _, ratio in changed)
        alike = [(after, ratio) for after, ratio in changed if abs(ratio / middle - 1) <= ALIKE]
        if len(alike) >= FEWEST and len(alike) >= 0.8 * len(changed):
            one = {"ratio": round(median(ratio for _, ratio in alike), 5), "after": max(after for after, _ in alike), "by": by, "figures": len(alike)}
            if out and abs(out[-1]["ratio"] / one["ratio"] - 1) <= ALIKE and one["after"] < out[-1]["by"]:
                out[-1]["figures"] += one["figures"]
                out[-1]["after"] = max(out[-1]["after"], one["after"]) if out[-1]["after"] < out[-1]["by"] else out[-1]["after"]
            else:
                out.append(one)
    return out


def of_company(cik: str) -> list[dict]:
    from research.lab import paths
    from research.lab0 import edgar_raw
    from research.workstreams.phase_2.market_caps_returns import AVERAGES

    path = next((path for path in (paths.raw(folder, "companyfacts") / f"CIK{cik}.json.gz" for folder in ("edgar", "edgar_phase1")) if path.is_file()), None)
    if path is None:
        return []
    facts = (edgar_raw.read_json(path).get("facts") or {}).get("us-gaap", {})
    rows = [{"tag": tag, **{word: fact[word] for word in ("start", "end", "filed", "accn", "val")}} for tag in AVERAGES
            for fact in (facts.get(tag, {}).get("units", {}) or {}).get("shares", []) if fact.get("start") and fact.get("val") and fact.get("accn")]
    first = [{**one, "reading": "four averages"} for one in restated_small(rows)]
    second = [{**one, "reading": "two averages at a whole percentage"} for one in restated_whole(rows)
              if not any(other["after"] < one["by"] and one["after"] < other["by"] and abs(other["ratio"] / one["ratio"] - 1) < 0.002 for other in first)]
    paid = [{"tag": tag, "start": fact["start"], "end": fact["end"], "filed": fact["filed"], "accn": fact["accn"], "val": 1 / fact["val"]}
            for tag in ("CommonStockDividendsPerShareDeclared", "CommonStockDividendsPerShareCashPaid") for found in facts.get(tag, {}).get("units", {}).values()
            for fact in found if fact.get("start") and fact.get("accn") and (fact.get("val") or 0) >= 0.2]
    second += [{**one, "reading": "dividends a share at a whole percentage"} for one in restated_whole(paid)
               if not any(other["after"] < one["by"] and one["after"] < other["by"] and abs(other["ratio"] / one["ratio"] - 1) < 0.002 for other in first + second)]
    told: dict = {}
    for tag in TAGS:
        for unit, found in facts.get(tag, {}).get("units", {}).items():
            for fact in found:
                if fact.get("start") and fact.get("val") and fact["end"] >= "2016-01-04" and (date.fromisoformat(fact["end"]) - date.fromisoformat(fact["start"])).days <= 370:
                    told.setdefault((tag, fact["start"], fact["end"]), {"ratio": None, "after": fact["start"], "by": fact["end"], "figures": 1, "reading": f"the tag {tag}", "value": fact["val"], "unit": unit})
    spans = [one for one in told.values() if not any(other is not one and one["after"] <= other["after"] and other["by"] <= one["by"] for other in told.values())]
    return first + second + sorted(spans, key=lambda one: one["by"])


def main() -> None:
    from research.lab import engine_pin, paths, results
    from research.lab0 import guard
    from research.workstreams.phase_2 import returns_carried
    from research.workstreams.phase_2.market_caps_deals import table_rows

    guard.use_scratch(paths.scratch_db())
    keys: dict[str, set[str]] = {}
    for index in ("sp500", "sp400"):
        for row in table_rows(index):
            if row["cik"]:
                keys.setdefault(row["cik"], set()).add(row["ticker"])
    ciks = sorted(keys)
    with ProcessPoolExecutor(WORKERS) as pool:
        found = {cik: got for cik, got in zip(ciks, pool.map(of_company, ciks, chunksize=20)) if got}
    frame = returns_carried.frame()
    wanted = {key for cik in found for key in keys[cik]}
    of_key = {key: part.to_dict("records") for key, part in frame[frame["key"].isin(wanted)].groupby("key")}
    scaled, listed, before = 0, [], 0
    for cik, dividends in found.items():
        for one in dividends:
            after, by = date.fromisoformat(one["after"]), date.fromisoformat(one["by"])
            if by < date(2016, 1, 5):
                before += 1
                continue
            for key in sorted(keys[cik]):
                rows = [row for row in of_key.get(key, []) if after < row["day"] <= by]
                if one["ratio"] is None:
                    listed.append({"key": key, "cik": cik, **one, "carried_on": None, "days_in_that_time": len(rows), "a_split_of_another_size": [[row["day"], row["split"]] for row in rows if row["split"] != 1]})
                    continue
                if any(abs(row["split"] / one["ratio"] - 1) <= WITHIN for row in rows):
                    scaled += 1
                    continue
                near = [row for row in rows if abs(row["left"] / one["ratio"] - 1) <= WITHIN]
                listed.append({"key": key, "cik": cik, **one, "carried_on": near[0]["day"] if near else None, "days_in_that_time": len(rows),
                               "a_split_of_another_size": [[row["day"], row["split"]] for row in rows if row["split"] != 1]})
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "companies_read": len(ciks), "scaled_for_already": scaled, "before_the_first_bar": before, "not_scaled_for": listed}
    print(len(ciks), "companies;", scaled, "scaled for already;", before, "before the first bar;", len(listed), "not scaled for")
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
