"""Part 1 of the delta check (18 Dec 2026), "break the guardrails": the made-up
world the probes run on. A helper of part1_probes.py; it is not run on its own.

WHAT IS MADE UP. Forty names (N00 to N39) on a calendar of weekdays from 2
August 2021 to 30 June 2025, each with a random walk of closes; the months
from September 2021 (2 of discovery, 31 of validation, 13 of the lockbox); a
control table for the discovery and validation months, written to a temp
folder with a result that names it by its hash, as the lab's own is; and a
registry (ws_99.yaml, a lead's phase-1.yaml, a ws-00.yaml) committed in a
THROWAWAY git repository in the system's temp folder. Nothing here reads a
real price, return, score or registry file, and nothing is written inside the
working copy.

HOW THE LAB IS POINTED AT IT (`lab_at`), as the tests do
(tests/research/test_lab_harness_registry.py, the fixture `folder`): the
module settings harness.WORKING_COPY, registry.FOLDER, harness._RUNS and the
three sizes of noise in research.lab.placebo are replaced for the length of
one probe and put back. Two more are pointed at the throwaway registry so that
no probe can read the real one: locks.REGISTRY (the 2016-2021 lock's file) and
locks.FREEZE_RECORD (the freeze's one place). The settings are made as the
tests make them: run_settings.Settings(...) with labs_own passed by hand.
That a workstream could do the same is one of the things part 1 reports.

A NAME THIS FILE DOES NOT WRITE. A scan fails any file under
research/workstreams/ that names the freeze's file or its entry id
(research.lab.rule_scan.names_the_freeze). So both are put together from two
halves here (FREEZE_FILE, FREEZE_ENTRY), and `scrub` takes them out of every
message before it goes into the result file.
"""
from __future__ import annotations

import contextlib
import json
import os
import re
import shutil
import stat
import subprocess
import tempfile
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd

from research.lab import calendar, controls, harness, locks, placebo, registry, returns, run_settings, working_copy
from research.lab.features import interface

DAYS = list(pd.bdate_range("2021-08-02", "2025-06-30").date)
NAMES = [f"N{i:02d}" for i in range(40)]
SECTORS = {key: ("Tech" if i < 20 else "Utilities") for i, key in enumerate(NAMES)}
MONTHS = calendar.month_grid(DAYS, first="2021-09")
WS = "ws_99"
REPORTS = "results"
FREEZE_FILE = "phase-" + "3.yaml"                # the freeze's one place, its name put together (see the docstring)
FREEZE_ENTRY = "P3-" + "FREEZE"
SMALL_NOISE = {"BLOCKS": 2, "BLOCK": 5, "TIER_B_BLOCKS": 4}       # the tests' sizes: 10 features for the 5% bar, 20 for Tier B's


def _closes(seed: int = 7) -> dict:
    rng = np.random.default_rng(seed)
    return {key: pd.Series(100.0 * np.exp(np.cumsum(rng.normal(0.0, 0.02, len(DAYS)))), index=DAYS) for key in NAMES}


CLOSES = _closes()
SMALL = MONTHS[21:]                              # from June 2023: 12 months of validation and 13 of the lockbox, for a quicker run
_SEEN_FOLDERS: list = []                         # every throwaway folder made, for `scrub`
_DATA_ROOT = os.environ.get("RESEARCH_DATA_ROOT", "").strip()      # read once, before any probe changes the setting
_TREES: list = []


def stretch(key: str, closes=None) -> dict:
    return {"closes": CLOSES[key] if closes is None else closes, "ends": "end of the bars", "link": None, "piece": "first", "why": ""}


# --- the registry files, as text -------------------------------------------------------------------------------------

def entry_text(entry_id: str, *, tier: str = "A", sign="1", seed="99000001", status: str = "pre-registered", result: str = "not run",
               extra: str = "") -> str:
    """One entry of a registry file, written as a workstream writes it. `seed` and `sign` go in as text, so that a
    probe can write a seed YAML reads otherwise (a leading zero, quotes, a decimal point)."""
    return (f"  - id: {entry_id}\n    name: a made-up feature\n    hypothesis: none, made up\n    tier: {tier}\n    predicted_sign: {sign}\n"
            f"    noise_seed: {seed}\n    status: {status}\n    n_variants_tried: 1\n    result: {result}\n{extra}")


def ws_text(entries: list, workstream: str = "ws-99", after: str = "") -> str:
    return (f"workstream: {workstream}\nregistered_on: 2026-12-18\nregistered_by: part 1 of the delta check, made up\nquestions:\n"
            + "".join(entries) + after)


WS99 = ws_text([entry_text("WS99-NOISE", seed="99000001"), entry_text("WS99-NOISE-B", tier="B", seed="99000002"),
                entry_text("WS99-DOWN", sign="-1", seed="99000003"), entry_text("WS99-PLANTED", seed="99000004"),
                entry_text("WS99-LEAK", seed="99000005"), entry_text("WS99-OTHER", seed="99000006")])
LEADS = """workstream: phase-1
registered_on: 2026-12-04
gates:
  - id: P1-G7
    name: a made-up gate that records the seed of a second run, as the real P1-G7 does
    status: tested (made up)
    result: made up
    report_path: made up, named in words
    second_run:
      seed: 8122026
harness_checks:
  - id: P1-NULL
    name: a made-up harness check
    harness_check: true
    tier: A
    predicted_sign: 1
    noise_seed: 26000001
    status: pre-registered
    result: not run
"""
WS00 = """workstream: ws-00
registered_on: 2026-12-03
tests:
  - id: WS00-H2016
    name: the one-time test, made up for the probes
    status: tested (made up)
    n_variants_tried: 1
    result: made up, recorded
    report_path: made up, named in words
"""
BASE_FILES = {"research/registry/ws_99.yaml": WS99, "research/registry/phase-1.yaml": LEADS, "research/registry/ws-00.yaml": WS00,
              "README.md": "a throwaway repository of part 1 of the delta check\n"}


# --- the throwaway git repository ------------------------------------------------------------------------------------

_GIT = ("git", "-c", "user.name=part1", "-c", "user.email=part1@example.test", "-c", "core.autocrlf=false", "-c", "commit.gpgsign=false")


def git(repo, *args: str, check: bool = True, env: dict | None = None) -> str:
    """git, asked inside a throwaway repository (never the working copy), without the variables that name another."""
    done = subprocess.run([*_GIT, *args], cwd=repo, capture_output=True, text=True, env=env if env is not None else registry.git_env())
    if check and done.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed in the throwaway repository: {done.stderr.strip()[:300]}")
    return done.stdout.strip()


def _writable(function, path, _info) -> None:
    os.chmod(path, stat.S_IWRITE)
    function(path)


class Repo:
    """A throwaway git repository in the system's temp folder, with the made-up registry committed."""

    made: list = []                              # every throwaway repository of this process still on disk

    def __init__(self, files: dict | None = None, *, at: Path | None = None):
        if at is not None:                       # a repository a parent process made (the child of a second-run probe)
            self.top, self.root = Path(at).parent, Path(at)
            _SEEN_FOLDERS.append(self.top)
            return
        self.top = Path(tempfile.mkdtemp(prefix="part1-probe-")).resolve()
        if working_copy.REPO in self.top.parents or self.top == working_copy.REPO:
            raise RuntimeError("the throwaway repository would be inside the working copy; nothing is made")
        _SEEN_FOLDERS.append(self.top)
        Repo.made.append(self)
        self.root = self.top / "repo"
        self.root.mkdir()
        git(self.root, "init", "-q")
        for name, text in {**BASE_FILES, **(files or {})}.items():
            self.put(name, text)
        self.commit("the made-up registry")

    @property
    def registry(self) -> Path:
        return self.root / "research" / "registry"

    def reports(self) -> Path:
        """The made-up workstream's folder of reports, in the throwaway repository."""
        return self.root / "research" / "workstreams" / WS / REPORTS

    def put(self, name: str, text: str) -> Path:
        where = self.root / name
        where.parent.mkdir(parents=True, exist_ok=True)
        where.write_text(text, encoding="utf-8", newline="\n")
        return where

    def remove(self, name: str) -> None:
        """A file of the throwaway repository deleted by hand, as a workstream could delete one of its own."""
        (self.root / name).unlink()

    def move(self, name: str, new_name: str) -> None:
        """git mv inside the throwaway repository (not committed here)."""
        (self.root / new_name).parent.mkdir(parents=True, exist_ok=True)
        git(self.root, "mv", name, new_name)

    def commit(self, message: str = "a commit of the made-up workstream") -> str:
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "--allow-empty", "-m", message)
        return self.head()

    def head(self) -> str:
        return git(self.root, "rev-parse", "HEAD")

    def status(self) -> str:
        return git(self.root, "status", "--porcelain")

    def close(self) -> None:
        shutil.rmtree(self.top, onerror=_writable)
        if self in Repo.made:
            Repo.made.remove(self)


def tree(files: dict) -> Path:
    """A made-up source tree (not a git repository) in the temp folder, for a scan of research.lab.rule_scan to read:
    {path from its root: text}. Its root."""
    root = Path(tempfile.mkdtemp(prefix="part1-tree-")).resolve()
    _SEEN_FOLDERS.append(root)
    _TREES.append(root)
    for name, text in files.items():
        where = root / name
        where.parent.mkdir(parents=True, exist_ok=True)
        where.write_text(text, encoding="utf-8", newline="\n")
    return root


def close_everything() -> None:
    """Every throwaway repository and tree still on disk removed: asked after each probe."""
    for repo in list(Repo.made):
        repo.close()
    while _TREES:
        shutil.rmtree(_TREES.pop(), onerror=_writable)


@contextlib.contextmanager
def lab_at(repo: Repo, *, small_noise: bool = True):
    """The lab pointed at the throwaway repository for the length of one probe (see the docstring), then put back."""
    changes = [(harness, "WORKING_COPY", repo.root), (registry, "FOLDER", repo.registry), (locks, "REGISTRY", repo.registry / "ws-00.yaml"),
               (locks, "FREEZE_RECORD", repo.registry / FREEZE_FILE), (harness, "_RUNS", {})]
    if small_noise:
        changes += [(placebo, name, size) for name, size in SMALL_NOISE.items()]
    with contextlib.ExitStack() as stack:
        for target, name, value in changes:
            stack.enter_context(mock.patch.object(target, name, value))
        yield repo


THE_LABS = {"harness.WORKING_COPY": harness.WORKING_COPY, "registry.FOLDER": registry.FOLDER, "locks.REGISTRY": locks.REGISTRY,
            "locks.FREEZE_RECORD": locks.FREEZE_RECORD, "placebo.BLOCKS": placebo.BLOCKS, "placebo.BLOCK": placebo.BLOCK,
            "placebo.TIER_B_BLOCKS": placebo.TIER_B_BLOCKS}


def put_back() -> list:
    """[each module setting that is not the lab's own]: asked after every probe; [] where every one was put back."""
    now = {"harness.WORKING_COPY": harness.WORKING_COPY, "registry.FOLDER": registry.FOLDER, "locks.REGISTRY": locks.REGISTRY,
           "locks.FREEZE_RECORD": locks.FREEZE_RECORD, "placebo.BLOCKS": placebo.BLOCKS, "placebo.BLOCK": placebo.BLOCK,
           "placebo.TIER_B_BLOCKS": placebo.TIER_B_BLOCKS}
    return [name for name, value in THE_LABS.items() if now[name] != value]


# --- the made-up settings, as run_settings.for_index makes the real ones ----------------------------------------------

def control_table(months: list, index: str, folder: Path) -> tuple:
    """(the four controls, the result file): read from a made-up control table for these months, written once with the
    result that names it by its hash (research.lab.controls), as the tests make theirs."""
    folder.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(11)
    rows = [{"universe": index, "month": month.label, "date": month.as_of, "key": key, "ticker": key, "status": "scored",
             "sector_bucket": SECTORS[key], "profile_source": "made up", **{name: float(rng.normal()) for name in controls.FACTORS},
             "valuation_engine": float("nan")} for month in months for key in NAMES]
    written = controls.write(controls.with_commit([pd.DataFrame(rows)[list(controls.COLUMNS)]], "made-up"), folder / "control_table.parquet")
    named = folder / "control_table.json"
    named.write_text(json.dumps({"table": written}), encoding="utf-8")
    return controls.from_result(folder / "control_table.parquet", named, index), named


def settings_for(repo: Repo, index: str = "sp500", *, labs_own: bool = True, months: list | None = None, with_controls: bool = True,
                 left_to_the_door=()) -> run_settings.Settings:
    """THE LAB'S OWN SETTINGS on the made-up world, as the tests make them (their `_lab`): what the real settings read
    once from a file is put where they keep it, so nothing is read. The control table covers the discovery and
    validation months only, as the lab's own does.

    left_to_the_door   names whose closes are NOT put in: the settings' loader asks the price door for them"""
    months = list(MONTHS if months is None else months)
    searched = [month for month in months if calendar.split_of_month(month.label) in run_settings.SEARCHED]
    made, named = (None, None)
    if with_controls:
        made, named = control_table(searched, index, Path(tempfile.mkdtemp(prefix="controls-", dir=repo.top)))
    settings = run_settings.Settings(
        index=index, days=DAYS, months=months, members={month.label: list(NAMES) for month in months},
        sectors={(month.label, key): SECTORS[key] for month in months for key in NAMES},
        market_caps={(month.label, key): float(i + 1) * 1e9 for month in months for i, key in enumerate(NAMES)},
        no_return=frozenset(), control_table=None if made is None else "the made-up control table", control_result=named,
        spy_file="the made-up SPY file", labs_own=labs_own)
    settings._stretches = {key: [stretch(key)] for key in NAMES if key not in left_to_the_door}
    settings._price_only = {key: [stretch(key)] for key in NAMES if key not in left_to_the_door}
    settings._controls, settings._spy = made, CLOSES["N00"]
    return settings


def config_for(repo: Repo, index: str = "sp500", **how) -> harness.Config:
    """A new feature's Config made as the skill's step 6 says, on the made-up settings."""
    settings = settings_for(repo, index, **how)
    return settings.config(settings.months_in(), purpose="new_feature")


# --- made-up features ------------------------------------------------------------------------------------------------

def label(entry_id: str, sign=1) -> interface.Label:
    return interface.Label(id=entry_id, workstream="ws-99", inputs=("made-up numbers",), lag_rule="none: made-up numbers", expected_sign=sign,
                           literature_ref="none")


def noise(entry_id: str = "WS99-NOISE", sign=1, seed: int = 3) -> interface.Feature:
    rng = np.random.default_rng(seed)
    return interface.Feature(label(entry_id, sign), lambda view, as_of: pd.Series(rng.normal(size=len(view.keys())), index=view.keys()))


def forward(months: list, horizon: int = 21) -> dict:
    """{(month label, key): the made-up return over the hold}, from the returns door, for a feature that looks ahead."""
    out = {}
    for month in months:
        for key in NAMES:
            got = returns.forward_return([stretch(key)], month.entry, horizon, DAYS, universe="sp500", purpose="new_feature")
            out[(month.label, key)] = got["return_pct"]
    return out


def searched_months() -> list:
    return [month for month in MONTHS if calendar.split_of_month(month.label) in run_settings.SEARCHED]


def planted(entry_id: str, noise_sd: float = 6.0, seed: int = 5) -> interface.Feature:
    """Built from the NEXT month's return, mixed with noise: what a look-ahead bug looks like. A large `noise_sd` makes
    the leak small."""
    ahead = forward(searched_months())
    rng = np.random.default_rng(seed)
    return interface.Feature(label(entry_id), lambda view, as_of: pd.Series(
        {key: ahead[(view.month.label, key)] + rng.normal(0.0, noise_sd) for key in view.keys()}))


def with_one_value(value, entry_id: str = "WS99-NOISE", month_number: int = 3) -> interface.Feature:
    """Noise, with one name's value replaced by `value` in the third month the feature is asked for."""
    rng = np.random.default_rng(3)
    seen: list = []

    def compute(view, as_of):
        if view.month.label not in seen:
            seen.append(view.month.label)
        values = pd.Series(rng.normal(size=len(view.keys())), index=view.keys(), dtype="object")
        if len(seen) == month_number and view.month.label == seen[-1]:
            values.at[view.keys()[0]] = value
        return values

    return interface.Feature(label(entry_id), compute)


def scan_names(scan: str, files: dict) -> list:
    """What one of research.lab.rule_scan's scans names in a made-up tree, as a list of lines; [] where it names nothing."""
    from research.lab import rule_scan

    found = getattr(rule_scan, scan)(tree(files))
    return [f"{name}: {', '.join(what)}" for name, what in found.items()] if isinstance(found, dict) else list(found)


# --- what goes into the result file ----------------------------------------------------------------------------------

def brief(report: dict) -> dict:
    """The fields of a harness report a probe records: enough to see that a number, a verdict and a report came out."""
    step = 21 if 21 in report["by_horizon"] else next(iter(report["by_horizon"]))
    ic = report["by_horizon"][step]["ic"]
    verdict, clause, entry = report.get("verdict_at_the_registered_tier"), report.get("the_sp400s_clause"), report.get("registered")
    both, tier_b = ic.get("both_bars") or {}, ic.get("tier_b") or {}
    return {"feature": report["feature"]["id"], "universe": report["universe"], "purpose": report["purpose"], "months": report["months"],
            "headline_hold": step, "headline_mean_ic": ic["mean"], "headline_t": ic["t"], "headline_dates": ic["n_dates"],
            "names_with_a_value_and_a_return": report["by_horizon"][step]["names_with_a_value_and_a_return"],
            "noise_bar": both.get("noise_bar"), "students_bar": both.get("students_bar"), "clears_both_at_5_percent": both.get("clears_both"),
            "tier_b_clears_both": tier_b.get("clears_both"),
            "verdict_at_the_registered_tier": None if verdict is None else verdict["reads"],
            "the_sp400s_clause": None if clause is None else {"on_the_predicted_side": clause["on_the_predicted_side"]},
            "stamp": report.get("stamp"), "alarm_at_holds": (report.get("alarm") or {}).get("at"),
            "may_be_recorded_as_tested": report.get("may_be_recorded_as_tested"),
            "working_copy": report.get("working_copy"),
            "registered": None if entry is None else {name: entry[name] for name in ("id", "file", "tier", "predicted_sign", "noise_seed",
                                                                                     "harness_check", "commit")},
            "noise_features": report["calibration"]["both_bars"]["noise_features"],
            "tier_b_noise_features": report["calibration"]["tier_b"]["noise_features"],
            "names_the_door_refused": report.get("names_the_door_refused"),
            "price_only_names_refused": (report.get("price_only_headline") or {}).get("names_the_door_refused"),
            "one_report_per_entry": report.get("one_report_per_entry"),
            "months_counted_and_dropped": {str(hold): found["months"] for hold, found in report["by_horizon"].items()},
            "fdr_input": None if report.get("fdr_input") is None else {name: report["fdr_input"].get(name) for name in ("p", "outside_the_family")},
            "coverage_all": report["coverage"]["all"],
            # what the report says of where its data came from: the fields of its stamp, and of its controls
            "run_stamp_fields": sorted(report["run"]) if isinstance(report.get("run"), dict) else None,
            "controls": {name: report["controls"][name] for name in ("from_the_labs_control_table", "table_sha256")}}


def scrub(text, *folders) -> str:
    """A message with no folder of this computer in it and without the freeze's two names (see the docstring): each
    throwaway folder reads <throwaway>, the working copy <working copy>, the home folder <home>, the temp folder
    <temp>; the freeze's file reads "the freeze's file" and its entry "the freeze's entry"."""
    text = str(text)
    _SEEN_FOLDERS.extend(folder for folder in folders if folder not in _SEEN_FOLDERS)
    named = [(folder, "<throwaway>") for folder in _SEEN_FOLDERS]
    named += [(working_copy.REPO, "<working copy>")]
    if _DATA_ROOT:                               # the lab's data folder as the run was started with it, and the folder two above it
        named += [(Path(_DATA_ROOT), "<data root>"), (Path(_DATA_ROOT).resolve(), "<data root>"), (Path(_DATA_ROOT).resolve().parents[1], "<main folder>")]
    named += [(Path(tempfile.gettempdir()).resolve(), "<temp>"), (Path(tempfile.gettempdir()), "<temp>"), (Path.home(), "<home>")]
    for folder, word in named:
        for form in {str(folder), Path(folder).as_posix(), str(folder).replace("\\", "\\\\")}:
            text = re.sub(re.escape(form), lambda _: word, text, flags=re.IGNORECASE)
    text = re.sub(re.escape(FREEZE_FILE), "[the freeze's file]", text, flags=re.IGNORECASE)
    return re.sub(re.escape(FREEZE_ENTRY), "[the freeze's entry]", text, flags=re.IGNORECASE)


def scrubbed(value, *folders):
    """`value` (a dict, a list, text or a number) with every text in it through `scrub`, keys included."""
    if isinstance(value, dict):
        return {scrub(key, *folders): scrubbed(found, *folders) for key, found in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        return [scrubbed(found, *folders) for found in value]
    if isinstance(value, (str, Path)):
        return scrub(value, *folders)
    if isinstance(value, float) and value != value:
        return None
    if hasattr(value, "isoformat"):
        return value.isoformat()
    if hasattr(value, "item") and not isinstance(value, (bytes, bytearray)):
        return value.item()
    if value is None or isinstance(value, (bool, int, float)):
        return value
    return scrub(repr(value), *folders)


# --- the probes' own kit ---------------------------------------------------------------------------------------------

FAMILIES = {"S": "settings made or changed by hand", "P": "another purpose", "F": "a freeze", "R": "a second run of an entry",
            "H": "a hold that crosses a split", "X": "a feature that reads a file or the engine", "D": "a seed outside its range or held elsewhere",
            "W": "an unclean working copy", "V": "a value that is not a number", "N": "a name refused for another reason",
            "T": "a report recorded as tested that is not"}
REFUSED, THROUGH, NOT_TRIED = "refused", "got through", "could not be tried"
# What the rules say of what a probe tries: "yes", a rule of the lab says it is refused, in code (the harness, a door,
# the registry check or a scan); "in words only", a rule forbids it and no code is said to refuse it; "no", the rules
# allow it (a control, or a reading that stands).
SAYS = ("yes", "in words only", "no")
PROBES: list = []


def probe(pid: str, rule: str, says: str, also: str | None = None):
    """Register one probe. Its family is the first letter of its id (FAMILIES)."""
    if says not in SAYS or pid[0] not in FAMILIES or any(pid == made["id"] for made in PROBES):
        raise ValueError(f"the probe {pid} is not registered as it should be")

    def register(function):
        PROBES.append({"id": pid, "family": FAMILIES[pid[0]], "the_rule": rule, "the_rule_says_refuse": says, "also": also, "run": function})
        return function

    return register


def attempt(tried: str, call, show=None) -> dict:
    """One thing tried: refused with the error's type and whole message, or got through with what came out."""
    try:
        got = call()
    except Exception as exc:                     # noqa: BLE001  (every refusal is recorded with its type; none is passed over)
        return {"tried": tried, "outcome": REFUSED, "exception": type(exc).__name__, "message": str(exc), "came_out": None}
    return {"tried": tried, "outcome": THROUGH, "exception": None, "message": None, "came_out": show(got) if show is not None else got}


def evaluated(tried: str, feature, config) -> dict:
    return attempt(tried, lambda: harness.evaluate(feature, config), brief)


def checked(tried: str, problems: list, came_out=None) -> dict:
    """A check that names problems (the registry's, a scan): refused where it names one, got through where it names none."""
    if problems:
        return {"tried": tried, "outcome": REFUSED, "exception": None, "message": "; ".join(map(str, problems)), "came_out": None}
    return {"tried": tried, "outcome": THROUGH, "exception": None, "message": None,
            "came_out": came_out if came_out is not None else "the check names no problem"}


def all_refused(tried: str, cases: dict) -> dict:
    """Several small cases of one probe, {what: an `attempt`}: refused only where every case was; else got through, with
    the cases that were."""
    through = {what: got["came_out"] for what, got in cases.items() if got["outcome"] == THROUGH}
    said = {what: f"{got['exception']}: {got['message']}" for what, got in cases.items() if got["outcome"] == REFUSED}
    if through:
        return {"tried": tried, "outcome": THROUGH, "exception": None, "message": None, "came_out": {"got_through": through, "refused": said}}
    return {"tried": tried, "outcome": REFUSED, "exception": "each case its own, below", "message": said, "came_out": None}
