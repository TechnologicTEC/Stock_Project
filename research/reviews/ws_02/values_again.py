"""
The red team's third and sixth questions on WS-02's findings report, from one pass over the features' values. Written and committed
before it is run.

NO RETURN IS COMPUTED OR READ, the harness is not run, and no month from June 2024 on is asked for. The values are made as a run
makes them: by the eight features' own functions (research/lab/features/ws_02/) on the lab's own panel, with the lab's tables
handed over by research.lab.run_settings.for_index, as they are on disk today. The reports are read only for what is set beside.

QUESTION 3: WERE THE REPORTS MADE ON THESE FEATURES AND THESE TABLES? A report saves no value of the feature, but it saves two
things that only the values decide, month by month: how many names had one, and how much of the top fifth was new.
  the tables          each table's hash today, beside the hash the report names for it
  coverage            for every month: the names of the month and the names with a value, beside the report's `coverage.by_date`;
                      the window's total beside `coverage.all`; and the same by the lab's sector beside `coverage.by_sector`
  the top fifth       worked out here and not by the lab's function: the names with a value, in order of value and then of ticker;
                      the top fifth is the last n // 5 of them, and one more where n does not divide by 5; a month with fewer than
                      20 names has none. What is new is the share of this month's top fifth that was not in the last month's.
                      Each of the 100 months beside the report's `turnover.by_date`, and their mean beside `turnover.mean`
  equal values        in how many months the top fifth's lowest value is also the next name's below it (the ticker then decided),
                      beside the report's `turnover.ties.top_edge`
THE RULE, written before this is run: a report "was made on these values" when every month's two counts are the report's own,
every sector's two counts are, every month's share of the top fifth that is new is within 1e-12 of the report's, and the tables'
hashes are the same. One month apart, in either, and the entry is listed with the months.

QUESTION 6: ARE THE COMPANIES WITH NO VALUE A DIFFERENT KIND OF COMPANY? For each entry, over the member months that are not
financial companies (an industry code from 6000 to 6999 has no value by rule; a name with no code is kept), those with a value
beside those without:
  by size             the lab's own market cap on the scoring day (the table a feature is handed). Each month the names that are
                      not financial and have a market cap are put in fifths by it, the smallest first, sizes within one of each
                      other. The share with a value in each fifth; the median market cap of each group, as the median of the
                      months' medians; and the mean place by size (0 the smallest, 1 the largest) of each group
  by industry         the lab's sector, which is the one the reports use, and the division of the industry code (its first two
                      digits). For each: the member months and the share with a value
  what the ranking    two figures on the ranking itself, since a ranking that mostly sorts industries or sizes tests those and
  is made of          not the idea. The share of the spread of an entry's ranks that lies between the lab's sectors (the squared
                      correlation ratio, on ranks scaled 0 to 1), and the rank correlation of the entry with market cap: the
                      median over the months of each
THE WORDS, settled before any count is known. For an entry in an index, the companies with no value are
  "of another size"       where the share with a value in the largest fifth and in the smallest differ by 10 points or more
  "of other industries"   where a sector that holds 3% or more of the member months that are not financial has a share with a
                          value 20 points or more from the entry's own share over all of them
Otherwise no word is used, and the figures are given. These say who is left out. They do not say what a result would have been
with them in: no return is read here.

A CHECK OF ITSELF comes first, on made-up values, and the script stops if it fails: a top fifth and what is new in it, by hand;
fifths by size; the share of the spread between groups.

    (from the working copy's top, one index a run) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.ws_02.values_again sp500
    and the same with sp400.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[3]
RUNS = REPO / "research" / "workstreams" / "ws_02" / "results"
RESULTS = Path(__file__).resolve().parent / "results"
ENTRIES = ("WS02-GPA", "WS02-NOA", "WS02-INVCH", "WS02-PACC", "WS02-ACCR", "WS02-CFOA", "WS02-DGPA", "WS02-ALL")
GROUPS, MIN_NAMES = 5, 20
WITHIN = 1e-12
SIZE_APART, SECTOR_APART, SECTOR_HOLDS = 10.0, 20.0, 3.0
DIVISIONS = ((1, 9, "farming, forestry, fishing"), (10, 14, "mining, oil and gas"), (15, 17, "building"), (20, 39, "making things"),
             (40, 49, "transport, communications, utilities"), (50, 51, "wholesale"), (52, 59, "retail"), (60, 67, "finance, insurance, property"),
             (70, 89, "services"), (90, 99, "public bodies and others"))


def the_features() -> tuple:
    from research.lab.features.ws_02 import accr, cfoa, combined, dgpa, gpa, invch, noa, pacc

    modules = (gpa, noa, invch, pacc, accr, cfoa, dgpa, combined)
    made = {module.FEATURE.label.id: module.FEATURE for module in modules}
    if tuple(made) != ENTRIES:
        raise RuntimeError("the features are not the eight entries, in the registry's order")
    return made, tuple(combined.TABLES)


def top_fifth(values: dict) -> tuple:
    """(the names of the top fifth, whether its lowest value is also the value of the next name below it) of {name: value}; (None, None) under 20 names."""
    ordered = sorted(values.items(), key=lambda item: (item[1], item[0]))
    n = len(ordered)
    if n < max(MIN_NAMES, GROUPS):
        return None, None
    size = n // GROUPS + (1 if n % GROUPS else 0)
    return {name for name, _ in ordered[n - size:]}, bool(ordered[n - size][1] == ordered[n - size - 1][1])


def share_new(tops: dict) -> dict:
    """{month: the share of its top fifth that was not in the top fifth of the month before that has one}."""
    labels = [label for label in sorted(tops) if tops[label] is not None]
    return {label: 1.0 - len(tops[label] & tops[before]) / len(tops[label]) for before, label in zip(labels, labels[1:])}


def fifths_by(caps: pd.Series) -> pd.Series:
    """Each name's fifth by market cap, 1 the smallest to 5 the largest, sizes within one of each other (the larger last); ties by name."""
    ordered = sorted(caps.items(), key=lambda item: (item[1], item[0]))
    size, extra = divmod(len(ordered), GROUPS)
    out, start = {}, 0
    for g in range(GROUPS):
        stop = start + size + (1 if g >= GROUPS - extra else 0)
        out.update({name: g + 1 for name, _ in ordered[start:stop]})
        start = stop
    return pd.Series(out, dtype="int64")


def between_groups(ranks: pd.Series, groups: pd.Series) -> float | None:
    """The share of the spread of `ranks` that lies between the groups: sum of n x (group mean - mean)^2 over sum of (x - mean)^2."""
    both = pd.DataFrame({"rank": ranks, "group": groups}).dropna()
    total = float(((both["rank"] - both["rank"].mean()) ** 2).sum())
    if len(both) < MIN_NAMES or total == 0:
        return None
    means = both.groupby("group")["rank"].agg(["mean", "count"])
    return float((means["count"] * (means["mean"] - both["rank"].mean()) ** 2).sum() / total)


def division_of(code) -> str:
    if code is None or (isinstance(code, float) and code != code) or not str(code).strip():
        return "no code"
    two = int(str(code).strip()[:-2] or 0) if len(str(code).strip()) > 2 else 0
    return next((name for low, high, name in DIVISIONS if low <= two <= high), "no division")


def is_financial(code) -> bool:
    if code is None or (isinstance(code, float) and code != code) or not str(code).strip():
        return False
    return 6000 <= int(str(code).strip()) <= 6999


def check_of_itself() -> None:
    made = {f"N{i:02d}": float(i) for i in range(22)}                    # 22 names: the top fifth is 4 + 1 = 5 names, N17 to N21
    top, tied = top_fifth(made)
    if top != {"N17", "N18", "N19", "N20", "N21"} or tied:
        raise AssertionError("the top fifth of 22 made-up names is not the five highest")
    later = {**made, "N00": 100.0, "N17": 17.0, "N16": 17.0}             # N00 comes in; N16 and N17 are equal, and the ticker decides: N17 stays, N21..N18 stay
    top_later, tied_later = top_fifth(later)
    if top_later != {"N00", "N18", "N19", "N20", "N21"} or tied_later:
        raise AssertionError("the top fifth after a name comes in is not as worked out by hand")
    if abs(share_new({"a": top, "b": top_later})["b"] - 0.2) > 1e-15:
        raise AssertionError("one new name of five is not a fifth new")
    equal = {f"N{i:02d}": float(min(i, 17)) for i in range(22)}          # N17 to N21 all 17: the top five; the next below, N16, is 16
    if top_fifth(equal) != ({"N17", "N18", "N19", "N20", "N21"}, False) or top_fifth({f"N{i:02d}": float(min(i, 16)) for i in range(22)})[1] is not True:
        raise AssertionError("equal values at the edge of the top fifth are not seen")
    if top_fifth({f"N{i:02d}": 1.0 for i in range(19)}) != (None, None):
        raise AssertionError("19 names were given a top fifth")
    fifths = fifths_by(pd.Series({f"N{i:02d}": float(i) for i in range(12)}))
    if fifths.value_counts().sort_index().tolist() != [2, 2, 2, 3, 3] or fifths["N00"] != 1 or fifths["N11"] != 5:
        raise AssertionError("twelve names are not put in fifths of 2, 2, 2, 3 and 3")
    ranks = pd.Series([0.0, 0.1, 0.2, 0.3, 0.4] * 4 + [1.0] * 20)
    if abs(between_groups(ranks, pd.Series(["a"] * 20 + ["b"] * 20)) - (40 * 0.4 ** 2) / (40 * 0.4 ** 2 + 20 * 0.02 * 2 / 2 * 1)) > 1e-12:
        raise AssertionError("the share of the spread between two made-up groups is not as worked out by hand")
    if division_of("2834") != "making things" or division_of("6021") != "finance, insurance, property" or division_of(None) != "no code" \
            or not is_financial("6798") or is_financial("7372") or is_financial(None):
        raise AssertionError("an industry code is not read as written")


def the_values(index: str) -> tuple:
    """(one row a member month: month, date, key, sector, market_cap, sic, and each entry's value; the tables' hashes today)."""
    from research.lab import calendar, run_settings

    features, table_names = the_features()
    lab = run_settings.for_index(index)
    months = lab.months_in()
    if any(calendar.split_of_month(month.label) not in ("discovery", "validation") for month in months):
        raise RuntimeError("a month outside discovery and validation was handed over: nothing is measured")
    panel = lab.panel(months, source=lab.source(), tables=lab.lab_tables(*table_names))
    hashes = {name: {"file": lab.lab_table(name).about["file"], "sha256": lab.lab_table(name).about["sha256"]} for name in table_names}
    rows = []
    for month in months:
        view = panel.at(month.as_of)
        keys = list(view.keys())
        found = {entry: pd.to_numeric(feature.values(view), errors="coerce") for entry, feature in features.items()}
        codes = view.table("sic_codes")
        today = codes[(codes["date"] == view.as_of).to_numpy()]
        code = dict(zip(today["key"], today["sic"]))
        caps = view.table("market_caps")
        caps = caps[(caps["date"] == view.as_of).to_numpy()]
        cap = dict(zip(caps["key"], caps["market_cap"]))
        for key in keys:
            row = {"month": month.label, "date": month.entry.isoformat(), "key": key, "sector": lab.sectors.get((month.label, key)),
                   "market_cap": cap.get(key), "sic": code.get(key)}
            for entry in ENTRIES:
                value = found[entry].get(key)
                row[entry] = None if value is None or value != value else float(value)
            rows.append(row)
        panel.forget(month.as_of)
    table = pd.DataFrame(rows)
    table["market_cap"] = pd.to_numeric(table["market_cap"], errors="coerce")
    return table, hashes


def held_to_the_report(table: pd.DataFrame, entry: str, index: str, hashes: dict) -> dict:
    report = json.loads((RUNS / f"{entry}_{index}.json").read_text(encoding="utf-8"))
    has = table[entry].notna()
    # the tables
    named = {one["name"]: one["sha256"] for one in report["the_labs_tables"]}
    tables_apart = sorted(name for name, sha in named.items() if hashes.get(name, {}).get("sha256") != sha)
    # coverage
    mine = table.assign(has=has).groupby("date", sort=True)["has"].agg(["size", "sum"])
    theirs = report["coverage"]["by_date"]
    months_apart = sorted(day for day in set(mine.index) | set(theirs)
                          if day not in theirs or day not in mine.index
                          or (int(mine.loc[day, "size"]), int(mine.loc[day, "sum"])) != (theirs[day]["names"], theirs[day]["with_a_value"]))
    by_sector = table.assign(has=has).dropna(subset=["sector"]).groupby("sector", sort=True)["has"].agg(["size", "sum"])
    theirs_by_sector = report["coverage"].get("by_sector", {})
    sectors_apart = sorted(sector for sector in set(by_sector.index) | set(theirs_by_sector)
                           if sector not in theirs_by_sector or sector not in by_sector.index
                           or (int(by_sector.loc[sector, "size"]), int(by_sector.loc[sector, "sum"])) != (theirs_by_sector[sector]["names"], theirs_by_sector[sector]["with_a_value"]))
    # the top fifth
    tops, tied = {}, 0
    for day, rows in table[has].groupby("date", sort=True):
        tops[day], edge = top_fifth(dict(zip(rows["key"], rows[entry])))
        tied += bool(edge)
    new = share_new(tops)
    theirs_new = report["turnover"]["by_date"]
    turnover_apart = sorted(day for day in set(new) | set(theirs_new) if day not in new or day not in theirs_new or abs(new[day] - theirs_new[day]) > WITHIN)
    largest = max((abs(new[day] - theirs_new[day]) for day in set(new) & set(theirs_new)), default=None)
    mean = float(np.mean([new[day] for day in sorted(new)])) if new else None
    out = {"the_reports_commit": report["run"]["repo_commit"],
           "tables": {"named_in_the_report": named, "apart": tables_apart},
           "coverage": {"months": int(len(mine)), "months_apart": months_apart, "name_months": int(len(table)), "with_a_value": int(has.sum()),
                        "the_reports": [report["coverage"]["all"]["names"], report["coverage"]["all"]["with_a_value"]], "sectors": int(len(by_sector)),
                        "sectors_apart": sectors_apart},
           "top_fifth": {"months_with_a_figure": len(new), "the_reports_months": len(theirs_new), "months_apart": turnover_apart, "largest_difference": largest,
                         "mean": mean, "the_reports_mean": report["turnover"]["mean"], "months_with_equal_values_at_its_edge": tied,
                         "the_reports_months_with_equal_values_at_its_edge": report["turnover"]["ties"]["top_edge"]}}
    out["made_on_these_values"] = bool(not tables_apart and not months_apart and not sectors_apart and not turnover_apart
                                       and out["coverage"]["the_reports"] == [out["coverage"]["name_months"], out["coverage"]["with_a_value"]]
                                       and mean is not None and abs(mean - report["turnover"]["mean"]) <= WITHIN)
    return out


def who_has_no_value(table: pd.DataFrame, entry: str) -> dict:
    """Among the member months that are not financial companies: those with a value beside those without, by size and by industry."""
    kept = table[~table["sic"].map(is_financial)].copy()
    kept["has"] = kept[entry].notna()
    overall = 100.0 * float(kept["has"].mean())
    # by size
    sized = kept.dropna(subset=["market_cap"]).copy()
    sized["fifth"] = np.nan
    sized["place"] = np.nan
    medians, corr, between = {True: [], False: []}, [], []
    for _, rows in sized.groupby("month", sort=True):
        caps = pd.Series(rows["market_cap"].to_numpy(), index=rows["key"].to_numpy())
        fifth = fifths_by(caps)
        sized.loc[rows.index, "fifth"] = fifth.reindex(rows["key"]).to_numpy()
        sized.loc[rows.index, "place"] = ((caps.rank(method="average") - 1) / max(len(caps) - 1, 1)).reindex(rows["key"]).to_numpy()
        for group in (True, False):
            part = rows.loc[rows["has"] == group, "market_cap"]
            if len(part):
                medians[group].append(float(part.median()))
        valued = rows[rows["has"]]
        if len(valued) >= MIN_NAMES and valued[entry].nunique() > 1:
            corr.append(float(valued[entry].rank().corr(valued["market_cap"].rank())))
    for _, rows in kept[kept["has"]].groupby("month", sort=True):
        if len(rows) >= MIN_NAMES:
            ranks = (rows[entry].rank(method="average") - 1) / max(len(rows) - 1, 1)
            found = between_groups(ranks, rows["sector"])
            if found is not None:
                between.append(found)
    by_fifth = sized.groupby("fifth", sort=True)["has"].agg(["size", "sum"])
    share_by_fifth = {str(int(fifth)): round(100.0 * float(row["sum"]) / float(row["size"]), 1) for fifth, row in by_fifth.iterrows()}
    size_gap = share_by_fifth["5"] - share_by_fifth["1"]
    # by industry
    def shares(column: str) -> dict:
        grouped = kept.assign(group=kept[column].fillna("no sector")).groupby("group", sort=True)["has"].agg(["size", "sum"])
        return {str(name): {"member_months": int(row["size"]), "share_of_the_member_months_pct": round(100.0 * float(row["size"]) / len(kept), 1),
                            "with_a_value": int(row["sum"]), "pct": round(100.0 * float(row["sum"]) / float(row["size"]), 1)} for name, row in grouped.iterrows()}

    kept["division"] = kept["sic"].map(division_of)
    by_sector, by_division = shares("sector"), shares("division")
    far = {name: one["pct"] for name, one in by_sector.items()
           if one["share_of_the_member_months_pct"] >= SECTOR_HOLDS and abs(one["pct"] - overall) >= SECTOR_APART}
    return {"member_months_not_financial": int(len(kept)), "with_a_value": int(kept["has"].sum()), "pct": round(overall, 1),
            "by_size": {"member_months_with_a_market_cap": int(len(sized)), "share_with_a_value_by_fifth_smallest_first": share_by_fifth,
                        "largest_fifth_less_smallest_points": round(size_gap, 1),
                        "median_market_cap_with_a_value": float(np.median(medians[True])) if medians[True] else None,
                        "median_market_cap_with_no_value": float(np.median(medians[False])) if medians[False] else None,
                        "mean_place_by_size_with_a_value": round(float(sized.loc[sized["has"], "place"].mean()), 3),
                        "mean_place_by_size_with_no_value": round(float(sized.loc[~sized["has"], "place"].mean()), 3) if (~sized["has"]).any() else None},
            "by_sector": by_sector, "by_division": by_division,
            "the_ranking": {"share_of_the_spread_between_sectors_median_month": round(float(np.median(between)), 3) if between else None,
                            "rank_correlation_with_market_cap_median_month": round(float(np.median(corr)), 3) if corr else None},
            "words": {"of_another_size": bool(abs(size_gap) >= SIZE_APART), "of_other_industries": bool(far), "sectors_far_from_the_entrys_share": far}}


def main(index: str) -> None:
    from research.lab import paths, results
    from research.lab0 import guard

    check_of_itself()
    guard.use_scratch(paths.scratch_db())
    table, hashes = the_values(index)
    held = {entry: held_to_the_report(table, entry, index, hashes) for entry in ENTRIES}
    who = {entry: who_has_no_value(table, entry) for entry in ENTRIES}
    financial = table["sic"].map(is_financial)
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, check=True, text=True).stdout.strip()
    path = results.write_new(RESULTS / f"values_again_{index}.json", {
        "what_it_is": "the features' values made again on today's tables: their monthly coverage and top fifth held to the reports, and who has no value by size and industry; "
                      "the method, the rule and the words are this script's own text",
        "index": index, "commit": commit, "no_return_read": True, "months": int(table["month"].nunique()), "member_months": int(len(table)),
        "member_months_financial": int(financial.sum()), "financial_with_a_value_in_any_entry": int((financial & table[list(ENTRIES)].notna().any(axis=1)).sum()),
        "member_months_with_no_code": int(table["sic"].isna().sum()), "member_months_with_no_market_cap": int(table["market_cap"].isna().sum()),
        "the_tables_today": hashes, "every_report_was_made_on_these_values": all(one["made_on_these_values"] for one in held.values()),
        "held_to_the_reports": held, "who_has_no_value": who})
    print(path.name, "| member months", len(table), "| every report was made on these values:", all(one["made_on_these_values"] for one in held.values()))
    for entry in ENTRIES:
        one, kind = held[entry], who[entry]
        print(f"  {entry:11s} made on these values: {one['made_on_these_values']} | coverage months apart {len(one['coverage']['months_apart'])}, sectors apart "
              f"{len(one['coverage']['sectors_apart'])}, top fifth months apart {len(one['top_fifth']['months_apart'])} (largest {one['top_fifth']['largest_difference']}) | "
              f"with a value {kind['pct']}% | by size fifth {list(kind['by_size']['share_with_a_value_by_fifth_smallest_first'].values())} | "
              f"another size: {kind['words']['of_another_size']}, other industries: {kind['words']['of_other_industries']} | "
              f"between sectors {kind['the_ranking']['share_of_the_spread_between_sectors_median_month']}, with size {kind['the_ranking']['rank_correlation_with_market_cap_median_month']}")


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main(*sys.argv[1:])
