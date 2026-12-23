"""
Were the 26 reports made on the values the red team rebuilt? A report does not save its feature's values, but it saves
three things that follow from the values alone, with no return in them:
  coverage.by_date      for each month, the members and how many had a value
  turnover.by_date      for each month, the share of the top fifth (of the names with a value) that is new since the month
                        before: who is in the top fifth, so the order of the values and whose value each is
  turnover.ties         in how many months equal values cross the edge of a fifth (not in WS06-REV1M's reports, which were
                        made before that count was added)
This script works the same three out from the red team's own values (blind_features.py) by the rules written in
research/lab/stats.py (`_groups_on`, `turnover`, `ties_at_the_edges`), and sets them beside each report.
NO RETURN IS COMPUTED OR READ, the harness is not run, and no month from June 2024 on is asked for.

THE RULE, written before this is run. An entry's report in an index "is tied" when, for every month:
  - the number of members and the number with a value are the report's, exactly;
  - the top fifth's turnover is the report's to within 1e-12;
and, where the report has the count, the months in which equal values cross an edge (any edge; the top edge) are the same.
A wrong month read, a turned sign or a value given to the wrong name would change who is in the top fifth, so the
turnover would not come back. Anything that does not come back is counted and shown.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.ws_06.tie_to_reports sp500
    and the same with sp400
"""
from __future__ import annotations

import json
from pathlib import Path

from research.reviews.ws_06 import blind_features

RESULTS = Path(__file__).resolve().parent / "results"
REPORTS = Path(__file__).resolve().parents[2] / "workstreams" / "ws_06" / "results"
GROUPS, MIN_NAMES, WITHIN = 5, 20, 1e-12


def fifths(values: dict) -> list[list]:
    """The names with a value in five parts from the lowest value to the highest, sizes within one of each other (the
    larger parts last), equal values ordered by key: research.lab.stats._groups_on."""
    ordered = sorted(values.items(), key=lambda item: (item[1], item[0]))
    size, extra = divmod(len(ordered), GROUPS)
    out, start = [], 0
    for g in range(GROUPS):
        stop = start + size + (1 if g >= GROUPS - extra else 0)
        out.append(ordered[start:stop])
        start = stop
    return out


def measure(index: str) -> dict:
    from research.lab import calendar, run_settings

    lab = run_settings.for_index(index)
    months = lab.months_in()
    if any(calendar.split_of_month(month.label) not in ("discovery", "validation") for month in months):
        raise RuntimeError("a month outside discovery and validation was handed over: nothing is measured")
    panel = lab.panel(months, source=lab.source(), tables=lab.lab_tables("sic_codes", "spy_closes"))
    members, valued, tops, edges = {}, {entry: {} for entry in blind_features.IDS}, {entry: {} for entry in blind_features.IDS}, {}
    edges = {entry: {"n_dates": 0, "any_edge": 0, "top_edge": 0} for entry in blind_features.IDS}
    for month in months:
        view = panel.at(month.as_of)
        day = month.entry.isoformat()
        members[day] = len(view.keys())
        mine = blind_features.all_entries(view)
        for entry in blind_features.IDS:
            values = mine[entry].to_dict()
            valued[entry][day] = len(values)
            if len(values) >= max(MIN_NAMES, GROUPS):
                parts = fifths(values)
                tops[entry][day] = {key for key, _ in parts[-1]}
                crossed = [low[-1][1] == high[0][1] for low, high in zip(parts, parts[1:])]
                edges[entry]["n_dates"] += 1
                edges[entry]["any_edge"] += any(crossed)
                edges[entry]["top_edge"] += bool(crossed[-1])
        panel.forget(month.as_of)

    each = {}
    for entry in blind_features.IDS:
        report = json.loads((REPORTS / f"{entry}_{index}.json").read_text(encoding="utf-8"))
        coverage, turned = report["coverage"]["by_date"], report["turnover"]["by_date"]
        wrong_counts = [day for day in sorted(set(coverage) | set(members))
                        if day not in coverage or day not in members or coverage[day]["names"] != members[day]
                        or coverage[day]["with_a_value"] != valued[entry][day]]
        days = sorted(tops[entry])
        mine_turned = {day: 1.0 - len(tops[entry][day] & tops[entry][before]) / len(tops[entry][day]) for before, day in zip(days, days[1:])}
        apart = {day: abs(mine_turned[day] - turned[day]) for day in set(mine_turned) & set(turned)}
        wrong_turnover = sorted(day for day, gap in apart.items() if gap > WITHIN)
        ties = report["turnover"].get("ties")
        each[entry] = {"months_in_the_report": len(coverage), "months_whose_counts_differ": len(wrong_counts), "first_of_them": wrong_counts[:5],
                       "name_months_with_a_value": {"mine": sum(valued[entry].values()), "the_reports": report["coverage"]["all"]["with_a_value"]},
                       "turnover_months": {"mine": len(mine_turned), "the_reports": len(turned), "in_one_only": sorted(set(mine_turned) ^ set(turned))[:5]},
                       "turnover_months_apart": len(wrong_turnover), "first_of_those": wrong_turnover[:5],
                       "largest_turnover_gap": max(apart.values()) if apart else None,
                       "ties": {"mine": edges[entry], "the_reports": ties, "same": (ties == edges[entry]) if ties else None},
                       "is_tied": bool(not wrong_counts and not wrong_turnover and set(mine_turned) == set(turned) and (ties is None or ties == edges[entry]))}
    return {"index": index, "months": [months[0].label, months[-1].label, len(months)], "within": WITHIN, "no_return_read": True,
            "every_report_is_tied": all(one["is_tied"] for one in each.values()), "each": each}


def main(index: str) -> None:
    from research.lab import paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    got = measure(index)
    written = results.write_new(RESULTS / f"tie_to_reports_{index}.json", got)
    print(index, got["months"], "every report is tied:", got["every_report_is_tied"], "| written to", written.name)
    for entry, one in got["each"].items():
        print(f"  {entry:13s} tied {one['is_tied']!s:5s} | counts differ in {one['months_whose_counts_differ']} months | turnover months "
              f"{one['turnover_months']['mine']}/{one['turnover_months']['the_reports']} apart {one['turnover_months_apart']} largest "
              f"{one['largest_turnover_gap']} | ties same {one['ties']['same']}")


if __name__ == "__main__":
    import sys

    from research.lab import pull

    with pull.no_network():
        main(*sys.argv[1:])
