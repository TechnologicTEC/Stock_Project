"""
The checking session's own version of WS18-RDM, WS18-OCFP and WS18-ALL, made from the words of
research/registry/ws_18.yaml and the lab's tables themselves, before the entries' first run.

WRITTEN BLIND. When this file was written the checking session had read research/RULES.md, research/HANDOFF.md, the
workstream's design.md, LOG.md and HANDOFF.md, its three registry entries, the evaluate-factor skill, research/lab/README.md,
the design of the filed figures (research/plans/filed-figures-design.md), the module that makes the lab's table
(research/lab/filed_figures.py), the one that hands the tables over (research/lab/feature_tables.py), the feature
interface (research/lab/features/interface.py), parts of research/lab/run_settings.py, and the first 80 lines (the
opening text and the imports) of the earlier review's research/reviews/ws_02/own_version.py. It had NOT opened
research/lab/features/ws_18/ (the features), research/lab/features/filed.py (the lab's helper),
research/lab/features/combination.py, the workstream's values_only.py and features_match.py, nor any test of them. No
line here is taken from any of those, and nothing here imports them. So a value that agrees here agrees with the
registry's words as a second reader took them, not with the first reader's code.

WHAT IT READS. The four tables as research.lab.run_settings hands them over for an index, each held to its hash by the
lab: filed_figures, filed_for, market_caps and sic_codes; and the index's months and members from the same settings.
NOTHING HERE COMPUTES OR READS A RETURN, nothing runs the harness, and nothing makes a call.

HOW THE REGISTRY'S WORDS WERE TAKEN (each is a second reader's choice; where the features chose otherwise, the
comparison shows it)
  the day           the month's as-of day, as the settings give it. Every row read is dated on or before it
  a company         the set of filings that filed_for names for the name in its row dated the as-of day. A name with no
                    such row has no figure. No figure of any other set is read
  a figure          the rows of the item of kind "twelve months", "full year", "two bases" or "below zero", made public
                    on or before the as-of day, whose period ended on or before it and at most 200 days before it. Of
                    the item's two tags in the lab's order, the FIRST with such a row is used, whatever the second has;
                    of that tag, the row with the newest period end. A row with no value ("two bases") is a figure the
                    lab blanks: the value is blank, and neither the second tag nor an older period fills it
  one day, two rows where a year as filed and twelve months put together end on the same day, the year as filed is taken.
                    The registry's words do not settle it. The other reading is made beside it, and how many values it
                    would change is written into the result
  the market cap    the market_caps row dated the as-of day. No row, or one that is not a number above zero: no value
  the SIC code      the sic_codes row dated the as-of day. No row: the name is kept. WS18-RDM: "6798" has no value.
                    WS18-OCFP: 6000 to 6999 have no value
  WS18-RDM          figure / market cap. No figure: blank, never zero. A filed zero: zero. Below zero: blank
  WS18-OCFP         figure / market cap. A negative cash flow is kept
  WS18-ALL          each entry's values ranked over the month's names that have one, equal values sharing the average
                    rank, then (rank - 1) / (names - 1) - 0.5; an entry with fewer than 20 names that month gives no
                    rank; a name's value is the sum of its ranks, in the order of `combines`, over 2, rounded to 12
                    decimals; a name with no rank has none

THE RULE OF THE COMPARISON: WHAT COUNTS AS THE SAME VALUE. Written and committed before any value of the workstream's
features was read (research/RULES.md, "How a measurement is made"). For an entry, an index and a month the two versions
are THE SAME when
  (a) the same names have a value;
  (b) every value is close to the other: for WS18-RDM and WS18-OCFP no further apart than 1e-12 of the larger of the
      two in size (so a zero is the same only as a zero); for WS18-ALL, which is rounded to 12 decimals, no further
      apart than 1.5e-12; and
  (c) every name has the same rank in both, among the names with a value in both: values equal in one are equal in the
      other. The harness reads ranks, so this is what a run would see.
Anything else is a difference. Each is counted by kind (a value here only, a value in the features only, values apart,
ranks apart) and named, with its cause, and the review says which side the registry's words support. How many values
are the same to the last digit is given too. Nothing is changed in either version to make them agree. If a difference
turns out to be a slip in THIS file against the words above, the review says so, the fix is a new commit, and the
first result is kept beside the second. WS18-ALL is compared twice: this file's combination of this file's two, and
this file's combination of the FEATURES' two, each beside the features' own. The second isolates the combination's
arithmetic.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.ws_18.own_values sp500
    and the same with sp400: this version's values, their counts and their hash, written before the comparison
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import pandas as pd

RDM, OCFP, ALL = "WS18-RDM", "WS18-OCFP", "WS18-ALL"
ENTRIES = (RDM, OCFP, ALL)
COMBINES = (RDM, OCFP)                                    # the order of `combines` in the registry
# The items' tags in the lab's order, as the skill's table gives them. A test holds them to the table's maker.
TAGS = {"research_and_development": ("ResearchAndDevelopmentExpense", "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost"),
        "operating_cash_flow": ("NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations")}
TWELVE, YEAR, TWO_BASES, BELOW = "twelve months", "full year", "two bases", "below zero"
FIGURE_KINDS = (TWELVE, YEAR, TWO_BASES, BELOW)           # the rows that are a figure, with a value or blanked. Marks and days filed again are not
MAX_AGE = 200                                             # days from the period's end to the as-of day
LEAST = 20                                                # names an entry needs in a month to give a rank
CLOSE = {RDM: 1e-12, OCFP: 1e-12, ALL: 1.5e-12}           # rule (b)
RESULTS = Path(__file__).resolve().parent / "results"
SHORT = {"research_and_development": "rd", "operating_cash_flow": "cf"}


@dataclass(frozen=True)
class Figure:
    """What a name's item is on a day. state: "none" (no figure in date), "value", or "blanked" (the lab's row has no value)."""
    state: str
    value: float | None = None
    tag: str | None = None
    period_end: date | None = None
    public: date | None = None
    kind: str | None = None


def figure_on(rows, tags, day: date, *, max_age: int = MAX_AGE, same_day: str = YEAR) -> Figure:
    """The figure of one company's item on `day`. rows: (the day public, tag, period end, kind, value) of that company and item.

    same_day   which of a year as filed and twelve months put together is taken where both end on the newest day"""
    in_date = [one for one in rows if one[3] in FIGURE_KINDS and one[0] <= day and one[2] <= day and (day - one[2]).days <= max_age]
    for tag in tags:
        of_tag = [one for one in in_date if one[1] == tag]
        if not of_tag:
            continue
        newest = max(one[2] for one in of_tag)
        there = sorted((one for one in of_tag if one[2] == newest), key=lambda one: (one[0], one[3]))      # the first made public first
        as_filed = [one for one in there if one[3] == YEAR]
        put_together = [one for one in there if one[3] != YEAR]
        first, second = (as_filed, put_together) if same_day == YEAR else (put_together, as_filed)
        public, _, end, kind, value = (first or second)[0]
        if kind in (TWO_BASES, BELOW) or value != value:
            return Figure("blanked", None, tag, end, public, kind)
        return Figure("value", float(value), tag, end, public, kind)
    return Figure("none")


def ranks(values: dict, least: int = LEAST) -> dict:
    """{name: its rank on a scale from -0.5 (lowest) to +0.5 (highest)}, equal values sharing the average rank; {} with fewer than `least` names."""
    count = len(values)
    if count < least:
        return {}
    ordered = sorted(values.items(), key=lambda one: one[1])
    out, at = {}, 0
    while at < count:
        upto = at
        while upto + 1 < count and ordered[upto + 1][1] == ordered[at][1]:
            upto += 1
        shared = ((at + 1) + (upto + 1)) / 2                                         # the average of the places the equal values take, counted from 1
        for name, _ in ordered[at:upto + 1]:
            out[name] = (shared - 1) / (count - 1) - 0.5 if count > 1 else 0.0
        at = upto + 1
    return out


def combine(entries: list, least: int = LEAST) -> dict:
    """{name: the sum of its ranks over the number of entries, rounded to 12 decimals}, for the names with a rank in at least half of them."""
    ranked = [ranks(values, least) for values in entries]
    out = {}
    for name in sorted({name for one in ranked for name in one}):
        has = [one[name] for one in ranked if name in one]
        if 2 * len(has) >= len(entries):
            out[name] = round(sum(has) / len(entries), 12)
    return out


def _is_financial(sic) -> bool:
    """A SIC code from 6000 to 6999. No code (None, or the blank a table of member months holds in its place) is not one."""
    return isinstance(sic, str) and 6000 <= int(sic) <= 6999


def _by(frame: pd.DataFrame, value: str) -> dict:
    """{(day, key): the column `value`} of a table with a row a name and day; two rows for one is an error."""
    out = {}
    for day, key, got in zip(frame["date"], frame["key"], frame[value]):
        if (day, key) in out:
            raise ValueError(f"two rows for {key} on {day}")
        out[(day, str(key))] = got
    return out


def every_month(months: list, members: dict, tables: dict, *, same_day: str = YEAR) -> pd.DataFrame:
    """A row a member month: the three values, and what is behind the two (whose filings, the figure with its tag, period
    end, kind and the day it became public, the market cap and the SIC code). A blank value is NaN."""
    figures = tables["filed_figures"]
    figures = figures[figures["item"].isin(list(TAGS)) & figures["kind"].isin(list(FIGURE_KINDS))]
    rows_of: dict[tuple, list] = {}
    for public, filings, item, tag, end, kind, value in zip(figures["date"], figures["filings"], figures["item"], figures["tag"],
                                                           figures["period_end"], figures["kind"], figures["value"]):
        rows_of.setdefault((str(filings), str(item)), []).append((public, str(tag), end, str(kind), value))
    filings_of, caps, codes = _by(tables["filed_for"], "filings"), _by(tables["market_caps"], "market_cap"), _by(tables["sic_codes"], "sic")
    out = []
    for month in months:
        day, here = month.as_of, []
        for key in members[month.label]:
            filings, cap, sic = filings_of.get((day, key)), caps.get((day, key)), codes.get((day, key))
            filings = None if filings is None else str(filings)
            sic = None if sic is None else str(sic).strip()
            cap = float(cap) if cap is not None and cap == cap and cap > 0 else None
            one = {"month": month.label, "as_of": day, "key": key, "filings": filings, "market_cap": cap, "sic": sic}
            for item, short in SHORT.items():
                found = figure_on(rows_of.get((filings, item), ()), TAGS[item], day, same_day=same_day) if filings is not None else Figure("none")
                one.update({short: found.value, f"{short}_state": found.state, f"{short}_tag": found.tag, f"{short}_period_end": found.period_end,
                            f"{short}_public": found.public, f"{short}_kind": found.kind})
            spent, cash = one["rd"], one["cf"]
            one[RDM] = spent / cap if spent is not None and spent >= 0 and cap is not None and sic != "6798" else None
            one[OCFP] = cash / cap if cash is not None and cap is not None and not _is_financial(sic) else None
            here.append(one)
        both = combine([{one["key"]: one[entry] for one in here if one[entry] is not None} for entry in COMBINES])
        for one in here:
            one[ALL] = both.get(one["key"])
        out += here
    frame = pd.DataFrame(out)
    for column in (*ENTRIES, "rd", "cf", "market_cap"):
        frame[column] = frame[column].astype("float64")
    return frame


def differences(mine: dict, theirs: dict, *, close: float, relative: bool = True) -> list:
    """The rule of the comparison for one entry and month: [(name, kind, this version's value, the features')], empty when the same."""
    out = [(name, "a value here only", mine[name], None) for name in mine if name not in theirs]
    out += [(name, "a value in the features only", None, theirs[name]) for name in theirs if name not in mine]
    shared = sorted(set(mine) & set(theirs))
    for name in shared:
        a, b = mine[name], theirs[name]
        if abs(a - b) > close * (max(abs(a), abs(b)) if relative else 1.0):
            out.append((name, "values apart", a, b))
    if shared:
        here, there = ranks({name: mine[name] for name in shared}, least=0), ranks({name: theirs[name] for name in shared}, least=0)
        apart = {name for name, kind, _, _ in out if kind == "values apart"}
        out += [(name, "ranks apart", mine[name], theirs[name]) for name in shared if here[name] != there[name] and name not in apart]
    order = {"a value here only": 0, "a value in the features only": 1, "values apart": 2, "ranks apart": 3}
    return sorted(out, key=lambda one: (one[0], order[one[1]]))


def hash_of(frame: pd.DataFrame) -> str:
    """One hash of every value: a line a member month and entry, in order, a blank written as "blank" and a number in full."""
    lines = []
    for entry in ENTRIES:
        for month, key, value in zip(frame["month"], frame["key"], frame[entry]):
            lines.append(f"{entry},{month},{key},{'blank' if value != value else repr(float(value))}")
    return hashlib.sha256("\n".join(sorted(lines)).encode("utf-8")).hexdigest()


def told(index: str, frame: pd.DataFrame, other: pd.DataFrame, about: dict, commit: str) -> dict:
    """What the result file says of this version's values. `other`: the same made with the other reading of one day, two rows."""
    months = sorted(set(frame["month"]))
    each = {}
    for entry in ENTRIES:
        has = frame[frame[entry].notna()]
        a_month = has.groupby("month").size().reindex(months, fill_value=0)
        by_year = {year: round(100 * len(rows[rows[entry].notna()]) / len(rows), 1) for year, rows in frame.groupby(frame["month"].str[:4])}
        moved = int(((frame[entry] != other[entry]) & ~(frame[entry].isna() & other[entry].isna())).sum())
        each[entry] = {"member_months_with_a_value": int(len(has)), "share_of_member_months_pct": round(100 * len(has) / len(frame), 1),
                       "by_year_pct": by_year, "months_with_20_names_or_more": int((a_month >= LEAST).sum()),
                       "fewest_names_in_a_month": int(a_month.min()), "most_names_in_a_month": int(a_month.max()),
                       "first_month_with_a_value": None if has.empty else str(has["month"].min()),
                       "values_the_other_reading_of_one_day_two_rows_would_change": moved}
    figures = {}
    for item, short in SHORT.items():
        state, tag = frame[f"{short}_state"], frame[f"{short}_tag"]
        figures[item] = {"member_months_by_state": {name: int(count) for name, count in state.value_counts().sort_index().items()},
                         "with_a_value_by_tag": {name: int(count) for name, count in tag[state == "value"].value_counts().sort_index().items()},
                         "blanked_by_kind": {name: int(count) for name, count in frame[f"{short}_kind"][state == "blanked"].value_counts().sort_index().items()},
                         "below_zero": int((frame[short] < 0).sum()), "zero": int((frame[short] == 0).sum())}
    return {"what": "the checking session's own version of WS-18's values, made before the features' own were read; no return is read",
            "index": index, "made_from_commit": commit, "months": len(months), "first_month": months[0], "last_month": months[-1],
            "member_months": int(len(frame)), "tables": about,
            "member_months_with_no_filings": int(frame["filings"].isna().sum()), "member_months_with_no_market_cap": int(frame["market_cap"].isna().sum()),
            "member_months_with_no_sic_code": int(frame["sic"].isna().sum()),
            "member_months_of_sic_6798": int((frame["sic"] == "6798").sum()),
            "member_months_of_sic_6000_to_6999": int(sum(_is_financial(sic) for sic in frame["sic"])),
            "each": each, "figures": figures, "sha256_of_every_value": hash_of(frame)}


def values_file(index: str) -> Path:
    """Where this version's values are kept: in the data folder's scratch, which git does not hold. The result file names its hash."""
    from research.lab import paths

    return paths.data_root() / "scratch" / "ws_18_review" / f"own_values_{index}.parquet"


def main(index: str) -> None:
    from research.lab import paths, results, run_settings, working_copy
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    commit = working_copy.require_clean()
    settings = run_settings.for_index(index)
    months = settings.months_in()
    names = ("filed_figures", "filed_for", "market_caps", "sic_codes")
    tables = settings.lab_tables(*names)
    about = {name: {part: settings.lab_table(name).about[part] for part in ("file", "sha256", "rows")} for name in names}
    frame = every_month(months, settings.members, tables)
    other = every_month(months, settings.members, tables, same_day=TWELVE)
    got = told(index, frame, other, about, commit)
    kept = results.write_new_table(values_file(index), frame)
    got["values_file"] = {"name": kept.name, "sha256": hashlib.sha256(kept.read_bytes()).hexdigest(), "where": "the data folder's scratch/ws_18_review"}
    written = results.write_new(RESULTS / f"own_values_{index}.json", got)
    print(index, got["months"], "months,", got["member_months"], "member months | written to", written.name)
    for entry, one in got["each"].items():
        print(f"  {entry:10s} with a value {one['member_months_with_a_value']:6d} ({one['share_of_member_months_pct']}%)  months with 20 names "
              f"{one['months_with_20_names_or_more']:3d}  the other reading would change {one['values_the_other_reading_of_one_day_two_rows_would_change']}")
    print("  sha256 of every value:", got["sha256_of_every_value"])


if __name__ == "__main__":
    import sys

    from research.lab import pull

    with pull.no_network():
        main(*sys.argv[1:])
