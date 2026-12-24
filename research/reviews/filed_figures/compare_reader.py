"""
THE RED TEAM'S READER BESIDE WHAT THE LAB HANDS A FEATURE: every item, both indexes, every month. NO RETURN IS READ, NO
ENTRY IS RUN, NO CALL IS MADE.

THE RULE is the text of own_reader.py, committed at 2f4fd0c before any of the lab's code for these tables was opened: for
a member month and an item the two AGREE when (a) both have a figure or both are blank, (b) the figures are within
1e-9 x max(1, |figure|), (c) the same holds for the figure a year before, and (d) `may_be_zero` is the same. The first
of (a) to (d) that fails names the kind of difference. This script and the switches in own_reader.py were written after
the lab's code was read and committed before any figure was compared.

THE LAB'S SIDE is a feature's own way in: the lab's settings, a panel of every month the index has (the months after
May 2024 too: these are filed figures, not returns), a view of each month, and research.lab.features.filed.figures for
each of the 40 items. Share counts are asked for with no splits, so they come as filed.

THIS SIDE reads SEC's company facts and the acceptance times from the raw files, with code of its own
(own_reader.py), for the set of filings that the table `filed_for` names for each member month. So the question of whose
filings a month is handed is NOT tested here: right_company.py is for that.

COUNTED, by index, in every month and in the months of the test window (as-of days to 30 April 2024) apart:
  - member months x items compared, and each kind of difference, by item, under the reading as committed;
  - the same with each ONE of the five switches moved to the lab's choice, and with all five moved. A kind of
    difference that falls when one switch is moved is put down to that choice;
  - what is left with all five moved, with rows to read (at most ROWS_TO_READ of each item and kind);
  - where the two agree on a figure with all five moved: the day the lab says it was known beside this side's, counted
    as the same, the lab's earlier, the lab's later. The lab's day EARLIER is the one that could be a lookahead;
  - member months with no set of filings: both sides must be blank.

The whole of both sides, a row a set of filings, day and item, is kept in the working copy's own research/data/reviews/
filed_figures/ (git-ignored: about five million rows): `lab_handed_<index>.parquet` and `compared_<index>.parquet`.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.filed_figures.compare_reader
"""
from __future__ import annotations

import gzip
import json
import subprocess
import types
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from research.reviews.filed_figures import own_reader as R

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "compare_reader.json"
LOCAL = HERE.parents[1] / "data" / "reviews" / "filed_figures"
INDEXES = ("sp500", "sp400")
WINDOW_END = date(2024, 4, 30)
WORKERS_LAB, WORKERS_OWN, MONTHS_A_JOB = 3, 4, 6
ROWS_TO_READ = 6
CLOSE = 1e-9
SWITCHES = {"as committed": R.COMMITTED, "forms": R.Choices(forms="periodic"), "pieces": R.Choices(pieces="lab"),
            "tenth": R.Choices(tenth_of="larger"), "before": R.Choices(before="days"), "zero": R.Choices(zero="twelve months"),
            "all five": R.THE_LABS}
AGREE = "agree"
LAB_COLUMNS = ("date", "key", "item", "value", "before", "tag", "period_end", "before_period_end", "known_on", "stands_in", "may_be_zero")


def _start_worker() -> None:
    """Every process starts as the script does: on the lab's scratch database, and unable to make a call."""
    from research.lab import paths, pull
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    _KEPT.append(pull.no_network())
    _KEPT[-1].__enter__()


_KEPT: list = []
_SETTINGS: dict = {}


class _NoSplits:
    """A source that hands over a name with no splits: share counts come as filed."""

    @staticmethod
    def name(key, as_of, entry):
        return types.SimpleNamespace(splits=())


def _number(value):
    return None if value is None or value != value else float(value)


def lab_side(job: tuple) -> list[tuple]:
    """What the lab's helper hands a feature in some months of one index: a row a name and item (LAB_COLUMNS)."""
    index, labels = job
    from research.lab import filed_figures, run_settings
    from research.lab.features import filed as helper

    if index not in _SETTINGS:
        _SETTINGS.clear()
        settings = run_settings.for_index(index)
        _SETTINGS[index] = (settings, settings.lab_tables("filed_figures", "filed_for", "market_caps"))
    settings, tables = _SETTINGS[index]
    months = [month for month in settings.months if month.label in labels]
    panel = settings.panel(months, source=_NoSplits(), tables=tables)
    out = []
    for month in months:
        view = panel.at(month.as_of)
        for item in filed_figures.ITEMS:
            for row in helper.figures(view, item).itertuples():
                out.append((month.as_of, str(row.Index), item, _number(row.value), _number(row.before), row.tag, row.period_end,
                            row.before_period_end, row.known_on, bool(row.stands_in), bool(row.may_be_zero)))
        panel.forget(month.as_of)
    return out


def _read_json(path: Path):
    body = path.read_bytes()
    return json.loads(gzip.decompress(body) if body[:2] == b"\x1f\x8b" else body)


def facts_of(cik: str):
    """SEC's company facts of one company as saved, or None where the lab holds no file."""
    from research.lab import paths

    for folder in ("edgar", "edgar_phase1"):
        path = paths.raw(folder, "companyfacts") / f"CIK{cik}.json.gz"
        if path.is_file():
            return _read_json(path)
    return None


def acceptance_of(cik: str) -> dict:
    """{accession number: SEC's acceptance time as written} from every filing list held for the company."""
    from research.lab import paths

    out: dict[str, str] = {}
    for folder in ("edgar/submissions", "edgar_phase1/submissions", "edgar_phase1/submissions_older"):
        for path in sorted(paths.raw(*folder.split("/")).glob(f"CIK{cik}[.-]*")):
            body = _read_json(path)
            lists = body["filings"]["recent"] if "filings" in body else body
            for number, stamp in zip(lists["accessionNumber"], lists["acceptanceDateTime"]):
                if stamp:
                    out[number] = stamp
    return out


def close(one, other) -> bool:
    return abs(one - other) <= CLOSE * max(1.0, abs(one), abs(other))


def kind_of(lab: tuple, own: tuple) -> str:
    """The first of (a) to (d) that fails, or AGREE. Each side: (figure, the figure a year before, may_be_zero)."""
    for word, there, here in (("a figure", lab[0], own[0]), ("a year before", lab[1], own[1])):
        if (there is None) != (here is None):
            return f"{word} there, blank here" if here is None else f"blank there, {word} here"
        if there is not None and not close(there, here):
            return f"{word}: two apart"
    if bool(lab[2]) != bool(own[2]):
        return "may be zero there, not here" if lab[2] else "not there, may be zero here"
    return AGREE


def own_side(job: tuple) -> tuple[list[tuple], Counter, dict]:
    """One set of filings on each of its days, read by own_reader under every switch and set beside the lab's.

    job   (the set's name, {as-of day: how many names it stands for that day}, {(day, item): the lab's (figure, year before,
          may_be_zero, tag, period end, the day known)})
    Gives (rows for the table kept, {(switch, item, in the window, kind): member months}, a note or two)."""
    name, days, lab = job
    sources, acceptance, notes = [], {}, {}
    for cik, until in R.parse_filings(name):
        facts = facts_of(cik)
        if facts is None:
            notes[f"no facts file: {cik}"] = 1
            continue
        sources.append((facts, until))
        acceptance.update(acceptance_of(cik))
    rows = R.read_rows(sources, acceptance)
    companies = {word: R.Company(None, None, choices, rows=rows) for word, choices in SWITCHES.items()}
    counts: Counter = Counter()
    kept = []
    for day in sorted(days):
        handed = {word: company.handed(day) for word, company in companies.items()}
        for item in R.ITEMS:
            there = lab[(day, item)]
            kinds = {}
            for word in SWITCHES:
                got = handed[word][item]
                kinds[word] = kind_of(there[:3], (got.value, got.year_before, got.may_be_zero))
                counts[(word, item, day <= WINDOW_END, kinds[word])] += days[day]
            mine, moved = handed["as committed"][item], handed["all five"][item]
            kept.append((name, day, item, days[day], *there,
                         mine.value, mine.year_before, mine.may_be_zero, mine.tag, mine.period_end, mine.kind, mine.day, mine.stands_in,
                         moved.value, moved.year_before, moved.may_be_zero, moved.tag, moved.period_end, moved.kind, moved.day,
                         kinds["as committed"], kinds["all five"]))
    return kept, counts, notes


KEPT_COLUMNS = ("filings", "date", "item", "names", "lab_value", "lab_before", "lab_may_be_zero", "lab_tag", "lab_period_end", "lab_known_on",
                "own_value", "own_before", "own_may_be_zero", "own_tag", "own_period_end", "own_kind", "own_day", "own_stands_in",
                "moved_value", "moved_before", "moved_may_be_zero", "moved_tag", "moved_period_end", "moved_kind", "moved_day",
                "kind_as_committed", "kind_all_five")


def _commit() -> dict:
    def git(*words):
        return subprocess.run(["git", *words], cwd=HERE, capture_output=True, text=True, check=True).stdout.strip()

    return {"commit": git("rev-parse", "HEAD"), "working_copy_clean": git("status", "--porcelain") == ""}


def _tally(counts: Counter, index: str) -> dict:
    """{switch: {"every month" / "the test window": {kind: member months x items}}} and, as committed and with all five
    moved, the same by item."""
    out: dict = {"by switch": {}, "by item": {}}
    for word in SWITCHES:
        every, window = Counter(), Counter()
        for (switch, item, inside, kind), n in counts.items():
            if switch == word:
                every[kind] += n
                if inside:
                    window[kind] += n
        out["by switch"][word] = {"every month": dict(sorted(every.items(), key=lambda one: -one[1])),
                                  "the test window": dict(sorted(window.items(), key=lambda one: -one[1]))}
    for word in ("as committed", "all five"):
        items: dict = {}
        for (switch, item, inside, kind), n in counts.items():
            if switch == word and kind != AGREE:
                items.setdefault(item, Counter())[kind] += n
        out["by item"][word] = {item: dict(sorted(kinds.items(), key=lambda one: -one[1])) for item, kinds in sorted(items.items())}
    return out


def main() -> None:
    from concurrent.futures import ProcessPoolExecutor

    import pandas as pd

    from research.lab import feature_tables, paths, results, run_settings
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    LOCAL.mkdir(parents=True, exist_ok=True)
    record = json.loads(paths.must_exist(feature_tables.FILED_RESULT).read_text(encoding="utf-8"))
    out: dict = {"what_it_is": __doc__, "no_return_read": True, **_commit(), "the_rule_was_committed_at": "2f4fd0c",
                 "tables": {name: record[name] for name in (feature_tables.FILED_FIGURES, feature_tables.FILED_FOR)}, "indexes": {}}
    for index in INDEXES:
        settings = run_settings.for_index(index)
        labels = [month.label for month in settings.months]
        member_months = sum(len(settings.members[label]) for label in labels)
        jobs = [(index, labels[at:at + MONTHS_A_JOB]) for at in range(0, len(labels), MONTHS_A_JOB)]
        with ProcessPoolExecutor(WORKERS_LAB, initializer=_start_worker) as pool:
            lab = pd.DataFrame([row for rows in pool.map(lab_side, jobs) for row in rows], columns=LAB_COLUMNS)
        whose = settings.lab_tables("filed_for")["filed_for"]
        lab = lab.merge(whose, on=["date", "key"], how="left")
        lab.to_parquet(LOCAL / f"lab_handed_{index}.parquet", index=False)
        print(index, "the lab's side:", len(lab), "rows,", member_months, "member months", flush=True)

        no_set = lab[lab["filings"].isna()]
        with_set = lab[lab["filings"].notna()]
        per_set: dict = defaultdict(dict)
        days: dict = defaultdict(Counter)
        two_answers = 0
        for row in with_set.itertuples(index=False):
            there = (_number(row.value), _number(row.before), bool(row.may_be_zero), row.tag, row.period_end, row.known_on)
            earlier = per_set[row.filings].setdefault((row.date, row.item), there)
            two_answers += earlier[:3] != there[:3]
            if row.item == "assets":
                days[row.filings][row.date] += 1
        own_jobs = [(name, dict(days[name]), per_set[name]) for name in sorted(per_set)]
        kept, counts, notes = [], Counter(), Counter()
        with ProcessPoolExecutor(WORKERS_OWN, initializer=_start_worker) as pool:
            for rows, tally, note in pool.map(own_side, own_jobs, chunksize=4):
                kept += rows
                counts.update(tally)
                notes.update(note)
        frame = pd.DataFrame(kept, columns=KEPT_COLUMNS)
        frame.to_parquet(LOCAL / f"compared_{index}.parquet", index=False)

        # a member month with no set of filings: blank on this side by the rule; the lab's side must be blank too
        blank_there = int((no_set["value"].isna() & ~no_set["may_be_zero"]).sum())
        for word in SWITCHES:
            for inside, rows in ((True, no_set[no_set["date"] <= WINDOW_END]), (False, no_set[no_set["date"] > WINDOW_END])):
                good = int((rows["value"].isna() & ~rows["may_be_zero"]).sum())
                counts[(word, "(no set of filings)", inside, AGREE)] += good
                counts[(word, "(no set of filings)", inside, "a figure or a zero there, no set of filings")] += len(rows) - good

        agreed = frame[(frame["kind_all_five"] == AGREE) & frame["lab_value"].notna() & (frame["lab_period_end"] == frame["moved_period_end"])]
        known = {"the same day": int((agreed["lab_known_on"] == agreed["moved_day"]).sum()),
                 "the lab's day earlier": int((agreed["lab_known_on"] < agreed["moved_day"]).sum()),
                 "the lab's day later": int((agreed["lab_known_on"] > agreed["moved_day"]).sum())}
        tags = frame[(frame["kind_as_committed"] == AGREE) & frame["lab_value"].notna()]
        left = frame[frame["kind_all_five"] != AGREE]
        to_read = []
        for (item, kind), rows in left.groupby(["item", "kind_all_five"], sort=True):
            for row in rows.drop_duplicates("filings").head(ROWS_TO_READ).itertuples(index=False):
                to_read.append({name: getattr(row, name) for name in KEPT_COLUMNS})
        early = agreed[agreed["lab_known_on"] < agreed["moved_day"]]
        out["indexes"][index] = {
            "member_months": member_months, "items": len(R.ITEMS), "compared": member_months * len(R.ITEMS),
            "sets_of_filings": len(own_jobs), "member_months_with_no_set_of_filings": int(len(no_set) / len(R.ITEMS)),
            "of_them_blank_on_the_labs_side_x_items": blank_there,
            "a_set_with_two_answers_on_one_day": int(two_answers), "notes": dict(notes),
            **_tally(counts, index),
            "where_both_have_the_figure_as_committed": {
                "rows": int(tags["names"].sum()),
                "another_tag": int(tags.loc[tags["lab_tag"] != tags["own_tag"], "names"].sum()),
                "another_period_end": int(tags.loc[tags["lab_period_end"] != tags["own_period_end"], "names"].sum())},
            "the_day_known_where_all_five_agree": {"sets_days_items": len(agreed), **known,
                                                   "rows_where_the_labs_is_earlier": [{name: getattr(row, name) for name in KEPT_COLUMNS}
                                                                                      for row in early.head(40).itertuples(index=False)]},
            "left_with_all_five_moved": {"sets_days_items": len(left), "member_months_x_items": int(left["names"].sum()),
                                         "by_item_and_kind": {f"{item} | {kind}": int(n) for (item, kind), n in
                                                              left.groupby(["item", "kind_all_five"])["names"].sum().items()},
                                         "rows_to_read": to_read}}
        mine = out["indexes"][index]["by switch"]
        print(index, {word: sum(n for kind, n in mine[word]["every month"].items() if kind != AGREE) for word in SWITCHES}, flush=True)
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
