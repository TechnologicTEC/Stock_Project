"""
The controls: what a feature's incremental IC is measured beyond (PROGRAM.md
Section 6.2, item 7: "IC after regressing out existing and already-promoted
features").

The owner, 12 Dec 2026, session 3: "the four existing factors, scored by the
engine's own code (features/existing), for every month months_in() gives in
both indexes, written once through the results door as a control table, with
the commit it was made from inside it. run_settings hands it to every run.
The incremental row regresses out those four. 'Already promoted' is none
until Phase 3."

WHAT THE TABLE IS. One row for every member of every month of both indexes
(`score`, `with_commit`): the engine's four factor scores for the name as of
the day the month is scored on, from research.lab.features.existing
.score_names. Nothing about a factor is written here. Nothing reads a return.

  valuation, growth, profitability, momentum
                     the four controls. Valuation reads the market cap the
                     existing score is measured with in the lab ("phase0
                     fixed": Phase 0's correction with the split scaling
                     fixed; WS00-H2016 and the 2021-26 baseline use it).
  valuation_engine   the engine's own valuation score from the same scoring
                     run, kept beside it. Not a control.
  status             "scored", or why the name has no score: the engine's
                     own status, "no sector profile" (the engine's curves
                     are by sector: research.lab.profiles), or a second
                     share class (never priced by design, never asked of
                     the source).
  sector_bucket, profile_source
                     the profile the engine scored the name on, and which
                     part of the profile rule gave it.
  commit             the commit the table was made from, in every row.

WRITTEN ONCE (`write`): a Parquet file in the data folder
(panels/phase1/control_table.parquet), through the results door, which
refuses to write over a file. The script that makes it writes a JSON result
beside itself through the same door (RESULT), with the table's hash. READ
(`read`, `from_result`) only if the file is the one that result names, by
its hash: any other file is refused.

A CONTROL (`features`) is a feature that gives the table's value for the
names of the view's month, and reads nothing else: no name is loaded. A name
with no row or no value has no value: nothing is filled in, and the harness
leaves a name that lacks any control out of the incremental row
(research.lab.stats.residual). A month the table does not hold (the lockbox)
is refused loudly: it is never read as "no value".
"""
from __future__ import annotations

import hashlib
import json
from datetime import date
from pathlib import Path

import pandas as pd

from research.lab import membership, paths, results
from research.lab.features import existing
from research.lab.features.interface import Feature, Label

MARKET_CAP = "phase0 fixed"                      # what the existing score is measured with in the lab (WS00-H2016, split_scaling_fixed)
FACTORS = existing.FACTORS                       # valuation, growth, profitability, momentum
_SCORE_COLUMN = {"valuation": "f_valuation_corrected", "growth": "f_growth", "profitability": "f_profitability", "momentum": "f_momentum"}
COLUMNS = ("universe", "month", "date", "key", "ticker", "status", "sector_bucket", "profile_source", *FACTORS, "valuation_engine")
SECOND_CLASS = "a second share class: never priced, not scored"
NO_PROFILE = "no sector profile"
RESULT = Path(__file__).resolve().parents[1] / "workstreams" / "phase-1" / "results" / "control_table.json"


class NoControl(LookupError):
    """The control table has nothing for what was asked: another index, or a month it does not hold."""


class NotTheControlTable(RuntimeError):
    """The file is not the control table the committed result names. Nothing was read from it."""


def table_path() -> Path:
    """Where the lab's own control table is: in the data folder, with the lab's other tables."""
    return paths.panels("phase1", "control_table.parquet")


def score(panel, *, profile_source: dict | None = None, said=None) -> pd.DataFrame:
    """One index's rows: every member of every month of the panel, scored by the engine's own code as of the day the
    month is scored on. COLUMNS, in month and key order.

    panel            research.lab.features.interface.Panel, whose source hands over a name with its sector profile
                     (research.lab.run_settings.Settings.scoring_source)
    profile_source   {key: which part of the profile rule gave its profile} (research.lab.profiles.Rule.source), read
                     after the scoring; None: the column is empty
    said             said(text) once a month, for a long run's screen"""
    months = sorted(panel.months.values(), key=lambda month: month.label)
    frames = []
    for n, month in enumerate(months):
        view = panel.at(month.as_of)
        keys = view.keys()
        companies = [key for key in keys if key not in membership.SECOND_CLASSES]
        handed = {key: view.name(key) for key in companies}
        left_out: list = []
        scored = existing.score_names(handed, month.as_of, market_cap=MARKET_CAP, left_out=left_out).set_index("key")
        rows = []
        for key in keys:
            row = {"universe": panel.universe, "month": month.label, "date": month.as_of.isoformat(), "key": key}
            if key in scored.index:
                got = scored.loc[key]
                row.update({"ticker": got["ticker"], "status": got["status"], "sector_bucket": got["sector_bucket"],
                            "valuation_engine": got["f_valuation"], **{name: got[column] for name, column in _SCORE_COLUMN.items()}})
            elif key in left_out:
                row.update({"ticker": handed[key].ticker, "status": NO_PROFILE})
            else:
                row.update({"ticker": key, "status": SECOND_CLASS})
            rows.append(row)
        frames.append(pd.DataFrame(rows, columns=list(COLUMNS)))
        panel.forget(month.as_of)
        if said is not None:
            said(f"{panel.universe} {month.label}: {len(scored)} of {len(keys)} members scored ({n + 1} of {len(months)} months)")
    table = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=list(COLUMNS))
    for name in (*FACTORS, "valuation_engine"):
        table[name] = pd.to_numeric(table[name], errors="coerce")
    for name in ("ticker", "status", "sector_bucket"):
        table[name] = table[name].astype("object").where(table[name].notna(), None)
    table["profile_source"] = [(profile_source or {}).get(key) for key in table["key"]]
    return table[list(COLUMNS)]


def with_commit(frames: list, commit: str) -> pd.DataFrame:
    """The table: every index's rows, one after the other, with the commit it was made from in every row."""
    table = pd.concat(list(frames), ignore_index=True)
    table["commit"] = commit
    return table


def summary(table: pd.DataFrame) -> dict:
    """{index: counts}: its months, its member months, how many have each factor, how many have all four (the names
    the incremental row can use), the rows by status, and the months in which no name has all four."""
    out = {}
    for index, rows in table.groupby("universe", sort=False):
        has = rows[list(FACTORS)].notna()
        every = has.all(axis=1)
        by_month = every.groupby(rows["month"]).sum()
        out[index] = {"months": int(rows["month"].nunique()), "first_month": str(rows["month"].min()), "last_month": str(rows["month"].max()),
                      "member_months": int(len(rows)), "with_a_value": {name: int(has[name].sum()) for name in FACTORS},
                      "with_all_four": int(every.sum()), "share_with_all_four": float(every.mean()) if len(rows) else None,
                      "by_status": {str(status): int(count) for status, count in rows["status"].value_counts().items()},
                      "months_where_no_name_has_all_four": sorted(str(label) for label, count in by_month.items() if count == 0)}
    return out


def file_hash(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(table: pd.DataFrame, path) -> dict:
    """Write the table ONCE, through the results door (it refuses to write over a file), and give back what the
    script's result says of it: the file's name, its rows, its hash and the commit in it."""
    commits = sorted(set(table["commit"]))
    if len(commits) != 1:
        raise ValueError(f"a control table is made from one commit; this one names {len(commits)}")
    written = results.write_new_table(path, table)
    return {"file": written.name, "rows": int(len(table)), "sha256": file_hash(written), "commit": commits[0]}


def read(path, *, sha256: str) -> pd.DataFrame:
    """The control table at `path`, only if it is the file with this hash. A file that is not there is an error
    (paths.DataMissingError), and so is any other file (NotTheControlTable): neither is "no controls"."""
    path = paths.must_exist(Path(path))
    found = file_hash(path)
    if found != sha256:
        raise NotTheControlTable(f"{path} is not the file its result names (its hash is {found[:12]}..., the result's {str(sha256)[:12]}...). "
                                 "Nothing was read from it.")
    return pd.read_parquet(path)


_PAPERS = {"valuation": "Fama and French (1992); Basu (1977)", "growth": "the platform's own definition",
           "profitability": "Novy-Marx (2013)", "momentum": "Jegadeesh and Titman (1993)"}


def features(table: pd.DataFrame, index: str) -> dict[str, Feature]:
    """{"valuation", "growth", "profitability", "momentum"}: the four controls for one index, as features that read
    the table and nothing else. A view of another index, or of a month the table does not hold, raises NoControl."""
    rows = table[table["universe"] == index]
    if not len(rows):
        raise NoControl(f"the control table holds no row of {index}")
    by_day = {date.fromisoformat(str(day)[:10]): frame.set_index("key")[list(FACTORS)] for day, frame in rows.groupby("date", sort=True)}

    def make(name: str) -> Feature:
        label = Label(id=f"P1-CONTROL-{name.upper()}", workstream="phase-1", inputs=("the lab's control table",),
                      lag_rule="scored as of the month's own as-of day by the engine's code (research.lab.features.existing); read from the "
                               "control table, a month's row for that month only",
                      expected_sign=1, literature_ref=_PAPERS[name])

        def compute(view, as_of):
            if view.universe != index:
                raise NoControl(f"these controls are the {index}'s; the view is of {view.universe}")
            if as_of not in by_day:
                raise NoControl(f"the control table holds no month scored on {as_of} for {index}: it covers the months a new feature may "
                                f"be measured on, {min(by_day)} to {max(by_day)}. Nothing is read as 'no value'.")
            column = by_day[as_of][name]
            return column.reindex([key for key in view.keys() if key in column.index]).astype("float64")

        return Feature(label, compute)

    return {name: make(name) for name in FACTORS}


class FromTheTable(dict):
    """The four controls {name: Feature} as `from_result` makes them, with what they were read from beside them: the
    hash of the control table (`sha256`) and the index they are for (`index`). The harness asks for exactly this under
    "new_feature" (`require_the_table`)."""

    def __init__(self, made: dict, *, sha256: str, index: str):
        super().__init__(made)
        self.sha256, self.index = sha256, index


def from_result(table, result, index: str) -> FromTheTable:
    """The four controls for one index, from the table at `table`, held to the hash the result file names
    (`result`: the JSON the script that made the table wrote, its "table" block)."""
    named = json.loads(paths.must_exist(Path(result)).read_text(encoding="utf-8"))["table"]
    return FromTheTable(features(read(table, sha256=named["sha256"]), index), sha256=named["sha256"], index=index)


def require_the_table(given, result, index: str, *, who: str) -> str:
    """The owner, 12 Dec 2026, session 4: "Under "new_feature", the harness refuses a run whose controls are not the control
    table held to its hash: no other controls, and not none." The table's hash, or NotTheControlTable.

    given    the run's controls (research.lab.harness.Config.controls)
    result   the result file that names the lab's control table by its hash; None: the working copy's own (RESULT)
    index    the run's index
    who      the feature's id, for the error

    What passes: controls made by `from_result` (FromTheTable), for this index, that are the four factors and no
    other, read from the table whose hash the result names."""
    if not given:
        raise NotTheControlTable(f"{who}: the run has no controls. A new feature's incremental IC is measured beyond the lab's four "
                                 "controls, read from the control table held to its hash. Nothing is run.")
    if not isinstance(given, FromTheTable):
        raise NotTheControlTable(f"{who}: the run's controls ({', '.join(map(str, given))}) are not read from the lab's control table "
                                 "(research.lab.controls.from_result). A new feature's run takes no other controls. Nothing is run.")
    ids = {name: f"P1-CONTROL-{name.upper()}" for name in FACTORS}
    if list(given) != list(FACTORS) or any(given[name].label.id != ids[name] for name in FACTORS):
        raise NotTheControlTable(f"{who}: the run's controls ({', '.join(map(str, given))}) are not the lab's four "
                                 f"({', '.join(FACTORS)}) and no other. Nothing is run.")
    if given.index != index:
        raise NotTheControlTable(f"{who}: the run's controls are the {given.index}'s, and the run is of the {index}. Nothing is run.")
    named = json.loads(paths.must_exist(Path(result) if result is not None else RESULT).read_text(encoding="utf-8"))["table"]["sha256"]
    if given.sha256 != named:
        raise NotTheControlTable(f"{who}: the run's controls were read from a table that is not the table its result names (its hash is "
                                 f"{str(given.sha256)[:12]}..., the result's {str(named)[:12]}...). Nothing is run.")
    return given.sha256
