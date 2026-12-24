"""
CHECK 5 OF THE FILED FIGURES: WHAT IS STILL EXTREME (the owner, 24 Dec 2026): "list, by item, the largest and smallest values over
assets, and read the ten strangest against their filings." The method and the rule are this text, committed before the new table is made. NO
RETURN IS READ, NO CALL IS MADE.

THE VALUES. Every figure a feature is handed by default in the member months of January 2016 to May 2024, both indexes, through the
lab's own view (share counts as filed, before splits), OVER THE ASSETS HANDED FOR THE SAME NAME THAT DAY, where those are above zero.
Assets themselves are taken over the assets of a year before (`before`). A share count over dollars has no meaning as a size; it is
listed all the same, since a count a thousand times too large stands out there too.

THE LIST. By item, the MANY largest and the MANY smallest, each company (set of filings) once, at its most extreme month.

THE TEN STRANGEST, chosen by this and not by eye. For each item, over its member months in both indexes, m is the median and lo and hi
the 1st and 99th percentiles. A figure's strangeness is how far it lies beyond hi, in units of hi - m, or below lo, in units of m - lo
(in units of hi - lo where one of those is zero). The ten with the most, in order; a company once, at its strangest figure, and an item
twice at most, so that one heavy-tailed item or one company with wrong assets does not fill the list. The assets a figure is over are
read with it, since either can be the odd one.

READ. For each of the ten: every filing's own data for that line and each period the figure was made of, and for the assets, as SEC holds
it (value, period, filing, form, day), with the day it became public; and the filing's printed page where it is on disk. Nothing is
fetched: a page that is not on disk is said not to have been read. Each is then called, with the line that shows it:
  right        the filing gives that value for that line and that period, and what stands around it fits: another filing, or another
               line of the same one
  wrong        a filing shows that the value was mistyped, at another scale, for another period or on another basis
  not settled  what is on disk cannot say

WHAT FOLLOWS. A wrong figure that a rule or a known limit already covers is counted under it. A WRONG FIGURE THAT NO RULE COVERS IS BROUGHT TO
THE OWNER, and the work stops there: no rule is made or changed for it here. It is a reading, not a proof: ten figures of over a
million say what kind of fault is left, and not how many.

RUN AGAIN on 24 Dec 2026, the last round, after his rulings on what the first run found (results/filed_check_extremes_run1.json): a
figure below zero in a line that can never be is blank; a figure at another scale, and a new holding company's own balance sheet before
its merger, are known limits. The same method and choice. What is brought to him from this run was written down before it
(filed-figures-items.md, Section 6): a kind of wrong figure that touches more than 1% of an index's member months in any one item. The
rest is a known limit.

RUN A THIRD TIME that day, after the decisions on the red team's review: the same method and choice. The run before is _run2. A year before
that was filed again far from the first is blank now, so WestRock's and Amcor's assets of a few dollars a year before may leave the ten, and
others take their place. Each new one is read as above.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.filed_check_extremes
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd

from research.lab import filed_figures as filed
from research.workstreams.phase_2 import filed_check_two_ways as two_ways
from research.workstreams.phase_2 import filed_figures_make as make
from research.workstreams.phase_2 import filings_coverage as cover

RESULT = Path(__file__).resolve().parent / "results" / "filed_check_extremes.json"
MANY, MOST, OF_ONE_ITEM = 5, 10, 2
SAID = ["index", "month", "key", "filings", "item", "tag", "period_end", "known_on", "value", "over", "ratio", "stands_in"]


def handed(job: tuple) -> pd.DataFrame:
    """SAID, for each figure handed in some months of one index."""
    from research.lab import run_settings
    from research.lab.features import filed as helper

    index, labels = job
    settings = run_settings.for_index(index)
    tables = settings.lab_tables("filed_figures", "filed_for", "market_caps")
    whose = {(row.date, row.key): row.filings for row in tables["filed_for"].itertuples()}
    months = [month for month in settings.months_in() if month.label in labels]
    panel, out = settings.panel(months, source=two_ways._NoSplits(), tables=tables), []
    for month in months:
        view = panel.at(month.as_of)
        assets = helper.figures(view, "assets")
        for item in filed.ITEMS:
            got = helper.figures(view, item)
            over = assets["before"] if item == "assets" else assets["value"]
            got = got.assign(over=over, ratio=got["value"] / over, item=item, index=index, month=month.label, key=got.index)[(got["value"].notna() & (over > 0)).to_numpy()]
            out.append(got.assign(filings=[whose[(month.as_of, key)] for key in got["key"]])[SAID])
        panel.forget(month.as_of)
    return pd.concat(out, ignore_index=True)


def _said(row) -> dict:
    return {name: getattr(row, name) for name in SAID if name != "index"} | {"index": row.index_}


def _named(frame: pd.DataFrame) -> pd.DataFrame:
    return frame.rename(columns={"index": "index_"})                         # itertuples has an `index` of its own


def ends(every: pd.DataFrame, *, many: int = MANY) -> dict:
    """{item: {"largest", "smallest"}}: each company once, at its most extreme month (the first of equals)."""
    out = {}
    for item, rows in _named(every).groupby("item", sort=False):
        out[item] = {}
        for word, up in (("largest", False), ("smallest", True)):
            order = rows.sort_values(["ratio", "month"], ascending=[up, True], kind="mergesort").drop_duplicates("filings")
            out[item][word] = [_said(row) for row in order.head(many).itertuples(index=False)]
    return out


def strangest(every: pd.DataFrame, *, most: int = MOST) -> list[dict]:
    """The strangest figures by the text above, each with its item's median, percentiles and its strangeness."""
    found = []
    for item, rows in _named(every).groupby("item", sort=False):
        lo, m, hi = rows["ratio"].quantile([0.01, 0.5, 0.99])
        if hi == lo:
            continue
        up, down = (hi - m) or (hi - lo), (m - lo) or (hi - lo)
        far = ((rows["ratio"] - hi) / up).clip(lower=0) + ((lo - rows["ratio"]) / down).clip(lower=0)
        found.append(rows.assign(strangeness=far, lo=lo, median=m, hi=hi)[far > 0])
    order = pd.concat(found, ignore_index=True).sort_values(["strangeness", "month"], ascending=[False, True], kind="mergesort")
    taken, of_item, out = set(), {}, []
    for row in order.itertuples(index=False):
        if row.filings in taken or of_item.get(row.item, 0) == OF_ONE_ITEM:
            continue
        taken.add(row.filings)
        of_item[row.item] = of_item.get(row.item, 0) + 1
        out.append(_said(row) | {"strangeness": round(float(row.strangeness), 1), "1st percentile": row.lo, "median": row.median, "99th percentile": row.hi})
        if len(out) == most:
            break
    return out


def behind(facts: dict, accepted: dict, tag: str, end: date, unit: str) -> list[dict]:
    """Every filing's value for each period a figure of this tag to this day can be made of: a balance's own day and the ones a year either
    side, or the twelve months to the day, the year before them, and the two parts of a year."""
    out = []
    for row in filed._rows_of(facts, tag, unit):
        last, first = cover._day(row["end"]), row.get("start") and cover._day(row["start"])
        gap = (end - last).days
        near = abs(gap) <= 9 or abs(abs(gap) - 364) <= 9 or (first and 350 <= (last - first).days <= 380 and 0 <= gap <= 300)
        if near and (not first or (last - first).days >= 75):
            out.append({"period": f"{first} to {last}" if first else last.isoformat(), "value": float(row["val"]), "public": filed.known_on(row, accepted).isoformat(),
                        "form": row.get("form"), "accn": row.get("accn")})
    return sorted(out, key=lambda one: (one["period"], one["public"]))


def pages_on_disk(accns: set) -> list[str]:
    """The names of the files on disk of these filings: annual reports as text, and what was read of others."""
    from research.lab import paths

    return sorted(path.name for folder in ("annual_reports", "filings_read") for path in paths.raw("edgar_phase1", folder).glob("CIK*") if any(accn in path.name for accn in accns))


def main() -> None:
    from concurrent.futures import ProcessPoolExecutor

    from research.lab import paths, results, run_settings
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    thirds, parts_of = [], {}
    for index in make.INDEXES:
        settings = run_settings.for_index(index)
        source, months = settings.source(), settings.months_in()
        thirds += [(index, frozenset(month.label for month in months[k::3])) for k in range(3)]
        for month in months:
            for key in settings.members[month.label]:
                parts = make.parts_for(key, month, source)
                parts_of[filed.name_of(parts)] = parts
    with ProcessPoolExecutor(len(thirds), initializer=cover.start_worker) as pool:
        every = pd.concat(pool.map(handed, thirds), ignore_index=True)
    ten = strangest(every)
    for one in ten:
        facts, accepted = make.read_parts(parts_of[one["filings"]])
        unit = filed.ITEMS[one["item"]].unit
        lines = {tag: behind(facts, accepted, tag, one["period_end"], unit) for tag in one["tag"].replace(" plus ", " less ").split(" less ")}
        one["company"] = facts.get("entityName")
        one["filings_data"] = {**lines, "Assets": behind(facts, accepted, "Assets", one["period_end"], "USD")}
        one["pages_on_disk"] = pages_on_disk({row["accn"] for rows in one["filings_data"].values() for row in rows})
    result = {"what": "the most extreme figures handed, over assets; the ten strangest with what stands behind each", "the_method": __doc__, "no_return_read": True,
              "figures": len(every), "ten_strangest": ten, "by_item": ends(every)}
    print(results.write_new(RESULT, result, default=str).name, len(every), "figures")
    for one in ten:
        print(one["strangeness"], one["key"], one["month"], one["item"], one["tag"][:40], one["period_end"], f"{one['value']:.4g} over {one['over']:.4g} = {one['ratio']:.4g} (median {one['median']:.3g})", "pages", len(one["pages_on_disk"]))


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
