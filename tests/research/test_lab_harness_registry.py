"""
The harness reads the registry (the owner, 12 Dec 2026, his point 3a): "The
harness reads the feature's registry entry by its id. It refuses an id with
no entry, an entry not "pre-registered", or a registry file with uncommitted
changes. It takes the tier, the predicted sign and the noise seed from the
entry, and refuses if the Label's sign differs. It always computes Tier B's
bar (20,000 noise features); the report gives the verdict at the registered
tier."

And his answers in session 2, the same day: the rule holds for purpose
"new_feature"; "The other purposes accept only the existing score's own
features (features/existing); any other feature under another purpose is
refused, so no new feature can skip the registry"; "The report prints the
FDR step's p: yes, the larger of the two p's, labelled as the FDR step's
input, with no verdict taken from it."

Every run here is made as the module ships: both bars, the rows' bars and
Tier B's bar switched on. The registry is a made-up one in a small git
repository of the test's own, so that "uncommitted changes" is asked of real
git. The noise is 10 features for the 5% bar and 20 for Tier B's (the
module's own numbers, 4,000 and 20,000, made small for the test): enough to
test the wiring. Made-up closes; nothing here reads a real return.
"""
from __future__ import annotations

import atexit
import copy
import dataclasses
import json
import shutil
import tempfile
import types
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from research.lab import engine_pin, harness, locks, placebo, registry, returns, run_settings, stats
from research.lab.features import existing, interface
from tests.research.test_lab_harness import DAYS, NAMES, SECTORS, CLOSES, VALIDATION, _forward, _months, _returns_table, _Source
from tests.research.kept import Folder
from tests.research.test_lab_registered import _git, _repo

WS06 = """
workstream: ws-06
registered_on: 2026-12-12
registered_by: a workstream session
questions:
  - id: WS06-NOISE
    name: noise, registered as tier A
    tier: A
    predicted_sign: 1
    noise_seed: 6000001
    status: pre-registered
    n_variants_tried: 0
    result: not run
  - id: WS06-NOVEL
    name: noise, registered as tier B
    tier: B
    predicted_sign: 1
    noise_seed: 6000002
    status: pre-registered
    n_variants_tried: 0
    result: not run
  - id: WS06-DOWN
    name: noise, predicted to be negative
    tier: A
    predicted_sign: -1
    noise_seed: 6000003
    status: pre-registered
    n_variants_tried: 0
    result: not run
  - id: WS06-PLANTED
    name: the next month's return, tier A
    tier: A
    predicted_sign: 1
    noise_seed: 6000004
    status: pre-registered
    n_variants_tried: 0
    result: not run
  - id: WS06-PLANTED-B
    name: the next month's return, tier B
    tier: B
    predicted_sign: 1
    noise_seed: 6000005
    status: pre-registered
    n_variants_tried: 0
    result: not run
  - id: WS06-DONE
    name: one whose result is recorded
    tier: A
    predicted_sign: 1
    noise_seed: 6000006
    status: tested (12 Dec 2026)
    n_variants_tried: 1
    result: not shown
    report_path: research/workstreams/ws-06/results/done_sp500.json
"""

PHASE = """
workstream: phase-1
registered_on: 2026-12-04
harness_checks:
  - id: P1-NULL
    name: a known-null feature
    harness_check: true
    tier: A
    predicted_sign: 1
    noise_seed: 26000001
    status: pre-registered
    result: not run
"""


def _made_small(patch) -> None:
    """The module's 4,000 and 20,000 noise features made 10 and 20 for the tests: two blocks of five, and four."""
    patch.setattr(placebo, "BLOCKS", 2)
    patch.setattr(placebo, "BLOCK", 5)
    patch.setattr(placebo, "TIER_B_BLOCKS", 4)


@pytest.fixture(autouse=True)
def _small_noise(monkeypatch):
    _made_small(monkeypatch)


def _its_own_process(patch, found: Path) -> Path:
    """The harness set to run from the repository that holds this registry folder, as in a process that has made no run."""
    patch.setattr(harness, "WORKING_COPY", found.parents[1])
    # The working copy's own registry, which a new feature's run reads (the owner, 14 Dec 2026, 6.2): no folder is passed by hand.
    patch.setattr(registry, "FOLDER", found)
    # The runs made in this process (the owner, 14 Dec 2026, 4.5: one report per entry): each test starts as a process of its own.
    patch.setattr(harness, "_RUNS", {})
    # The lab's files, which the harness reads again itself at the run (the owner, 20 Dec 2026, 2c): what `_lab` last made for
    # the index, made once more.
    patch.setattr(run_settings, "for_index", lambda index: THE_FILES[index]())
    # What every report says of the engine: the real stamp of the real working copy, asked for once in a process.
    patch.setattr(engine_pin, "stamp", _the_stamp)
    return found


_REAL_STAMP = engine_pin.stamp
_KEPT_STAMP: list = []


def _the_stamp() -> dict:
    """engine_pin.stamp()'s own answer. It asks git five questions about this project's engine and lab, whose answers no test
    here can change, and holds every industry to the engine's sectors: a third of a run's time (25 Dec 2026)."""
    if not _KEPT_STAMP:
        _KEPT_STAMP.append(_REAL_STAMP())
    return dict(_KEPT_STAMP[0])


THE_REGISTRY = {"ws_06.yaml": WS06, "phase-1.yaml": PHASE}


@pytest.fixture()
def folder(tmp_path, monkeypatch):
    """A made-up registry, committed, in a git repository of its own. That repository is also the working copy a new
    feature's run must find clean (harness.WORKING_COPY; the owner, 14 Dec 2026, his ruling 4.4): git is asked for real.
    The repository's files are the test's own, and its one commit is the same for every test of a process (`_repo`)."""
    return _its_own_process(monkeypatch, _repo(tmp_path, THE_REGISTRY))


# --- a run made once and read by many tests (25 Dec 2026, the faster hook) ----------------------------------------------------
# Some forty tests read the report of the same run: a feature of made-up noise, or one built from the next month's return,
# from its entry, in one index, on the registry as first committed. That run is made ONCE IN A PROCESS, by the harness as it
# ships, in a repository like `folder`, and `_the_run` gives each test a copy of its report, with the run's files in the
# test's own repository and the run counted, as evaluate leaves them. A test that changes anything the run stands on makes its
# own run (harness.evaluate), and `_the_run` refuses it: a lab module with something replaced in it, or another commit.

_KEPT_RUNS: dict = {}                            # {(entry id, index, what else): the run}
_REPLACED_FOR_EVERY_RUN = {("engine_pin", "stamp"), ("harness", "WORKING_COPY"), ("harness", "_RUNS"), ("registry", "FOLDER"), ("run_settings", "for_index"),
                           ("placebo", "BLOCKS"), ("placebo", "BLOCK"), ("placebo", "TIER_B_BLOCKS")}


def _held_by_the_lab() -> dict:
    """{(module, name): what it holds} of the lab's modules a run goes through, less what every run here replaces."""
    from research.lab import calendar, controls, noise_file, prices, results, working_copy

    return {(module.__name__.rsplit(".", 1)[-1], name): value
            for module in (calendar, controls, engine_pin, existing, harness, interface, locks, noise_file, placebo, prices, registry, results, returns,
                           run_settings, stats, working_copy)
            for name, value in vars(module).items()
            if not name.startswith("__") and (module.__name__.rsplit(".", 1)[-1], name) not in _REPLACED_FOR_EVERY_RUN}


_AS_IT_SHIPS = _held_by_the_lab()


@dataclasses.dataclass(frozen=True)
class _Kept:
    """A run as evaluate left it. `report` is never handed out: a copy of it is."""
    commit: str
    report: dict
    files: Folder
    counted: dict


def _head(repo: Path) -> str:
    """The commit a repository of the tests stands on, read from git's own file."""
    return (repo / ".git" / (repo / ".git" / "HEAD").read_text(encoding="utf-8").split("ref: ")[1].strip()).read_text(encoding="utf-8").strip()


def _the_run(folder: Path, entry_id: str = "WS06-NOISE", universe: str = "sp500", *, lab: dict | None = None, kept_as: str = "") -> dict:
    """What harness.evaluate(_noise(entry_id), _config(VALIDATION, folder, universe=universe)) gives and leaves behind, on
    `folder` as the fixture made it; _planted(entry_id) for the entries named so.

    lab, kept_as   what the lab's settings hold (`_lab`), and the name that run is kept under"""
    held = _held_by_the_lab()
    replaced = sorted(".".join(name) for name in held if held[name] is not _AS_IT_SHIPS.get(name, held[name]))
    assert not replaced, f"this test has replaced {', '.join(replaced)}: it makes its own run, with harness.evaluate"
    assert (lab is None) is (kept_as == ""), "a run on other settings is kept under a name of its own"
    of = (entry_id, universe, kept_as)
    if of not in _KEPT_RUNS:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as made, pytest.MonkeyPatch.context() as patch:
            own = _its_own_process(patch, _repo(Path(made), THE_REGISTRY))
            _made_small(patch)
            feature = _planted(entry_id) if "PLANTED" in entry_id else _noise(entry_id)
            report = harness.evaluate(feature, _config(VALIDATION, own, universe=universe, lab=lab))
            _KEPT_RUNS[of] = _Kept(_head(own.parents[1]), report, Folder.read(own.parents[1] / "research" / "workstreams"), dict(harness._RUNS))
    kept, repo = _KEPT_RUNS[of], folder.parents[1]
    assert _head(repo) == kept.commit, "the registry has another commit than the kept run was made from: make a run of its own"
    kept.files.write(repo / "research" / "workstreams")
    harness._RUNS.update(kept.counted)
    return copy.deepcopy(kept.report)


THE_FILES: dict = {}                             # {index: makes the settings the made-up world's files give, a new object each time}
_KEPT_TABLES: dict = {}                          # {what a made-up control table is of: its two files}


def _table_controls(months, universe: str = "sp500", *, seed: int = 11, no_valuation=(), no_month=()) -> tuple:
    """(the lab's four controls, the result file): read from a made-up control table for these months, written once to
    a folder of its own with the result that names it by its hash, as the lab's own table is (research.lab.controls).
    The owner, 12 Dec 2026, session 4: under "new_feature" the harness refuses any other controls, and none.

    no_valuation   names with no valuation score in any month (the short factor of the lab's own table)
    no_month       month labels in which no name has any of the four (as January and February 2016 are)"""
    from research.lab import controls

    made = Path(tempfile.mkdtemp(prefix="made-up-controls-"))
    atexit.register(shutil.rmtree, made, ignore_errors=True)
    of = (tuple(months), universe, seed, tuple(no_valuation), tuple(no_month))
    if of not in _KEPT_TABLES:
        with tempfile.TemporaryDirectory() as once:
            _write_a_control_table(Path(once), *of)
            _KEPT_TABLES[of] = Folder.read(once)
    _KEPT_TABLES[of].write(made)                 # files of its own for each that asks
    result = made / "control_table.json"
    return controls.from_result(made / "control_table.parquet", result, universe), result


def _write_a_control_table(made: Path, months, universe: str, seed: int, no_valuation, no_month) -> None:
    from research.lab import controls

    rng = np.random.default_rng(seed)
    rows = [{"universe": universe, "month": month.label, "date": month.as_of, "key": key, "ticker": key, "status": "scored",
             "sector_bucket": SECTORS[key], "profile_source": "made up", **{name: float(rng.normal()) for name in controls.FACTORS},
             "valuation_engine": float("nan")} for month in months for key in NAMES]
    for row in rows:
        if row["key"] in no_valuation:
            row["valuation"] = float("nan")
        if row["month"] in no_month:
            row.update({name: float("nan") for name in controls.FACTORS})
    written = controls.write(controls.with_commit([pd.DataFrame(rows)[list(controls.COLUMNS)]], "abc123"), made / "control_table.parquet")
    (made / "control_table.json").write_text(json.dumps({"table": written}), encoding="utf-8")


_THE_TABLE = "a made-up control table for the months"
_N00 = "the made-up N00's closes"


def _lab(months, universe: str = "sp500", *, controls=_THE_TABLE, spy_closes=_N00, factor_days=None, factor_source=None,
         labs_own: bool = True, refused=()) -> run_settings.Settings:
    """THE LAB'S OWN SETTINGS on the made-up world, as run_settings.for_index makes them for the real one (the owner, 14 Dec
    2026, 6.2: "Under "new_feature" a run's Config is exactly what run_settings makes: the protocol's months
    (months_in()), the four holds, a step of 21, the default minimum of names, and the working copy's own registry
    folder, control result, SPY closes, factor table, sectors, market caps and loader"). What the real settings read
    once from a file is put where they keep it, so nothing here is read.

    controls      the made-up control table for these months, with the result that names it by its hash (nothing
                  asked); (controls, result): those; None: the settings name no control table
    spy_closes    the made-up N00's closes (nothing asked); None: no SPY file
    factor_days, factor_source   a factor table and its source; None: no factor files
    labs_own      False: settings made otherwise than by run_settings.for_index
    refused       names left for the price door to load, through `_door` (each test patches it in)

    What is asked for is also what the made-up world's FILES hold from then on (THE_FILES): run_settings.for_index, which
    the harness asks again at the run (the owner, 20 Dec 2026, 2c), gives the same, as a new object."""
    if controls is _THE_TABLE:
        controls = _table_controls(months, universe)
    spy = CLOSES["N00"] if spy_closes is _N00 else spy_closes

    def files():
        return _settings(months, universe, controls, spy, factor_days, factor_source, labs_own, refused)

    if labs_own:
        THE_FILES[universe] = files
    return files()


THE_MEMBERSHIP_TABLE = {"file": "membership_monthly_made_up.parquet", "sha256": "ab" * 32}


def _settings(months, universe, controls, spy, factor_days, factor_source, labs_own, refused) -> run_settings.Settings:
    """One new Settings object for `_lab`."""
    made, result = controls if controls is not None else (None, None)
    settings = run_settings.Settings(
        index=universe, days=DAYS, months=list(months), members={month.label: list(NAMES) for month in months},
        sectors={(month.label, key): SECTORS[key] for month in months for key in NAMES},
        market_caps={(month.label, key): float(i + 1) * 1e9 for month in months for i, key in enumerate(NAMES)},
        no_return=frozenset(), control_table=None if made is None else "the made-up control table", control_result=result,
        spy_file=None if spy is None else "the made-up SPY file", french_folder=None if factor_days is None else "the made-up factor files",
        labs_own=labs_own)
    settings.membership_table = dict(THE_MEMBERSHIP_TABLE)
    settings._made_as = id(settings) if labs_own else None               # as run_settings.for_index marks the ones it makes
    settings._stretches = {key: [{"closes": CLOSES[key], "ends": "end of the bars", "link": None, "piece": "first", "why": ""}] for key in NAMES
                           if key not in refused}
    # The split-adjusted closes, for the price-only figure (the owner, 14 Dec 2026, 1.2): the made-up world pays no dividend,
    # so they are the same walk.
    settings._price_only = {key: [{"closes": CLOSES[key], "ends": "end of the bars", "link": None, "piece": "first", "why": ""}] for key in NAMES
                            if key not in refused}
    settings._controls, settings._spy = made, spy
    if factor_days is not None:
        settings._factors = types.SimpleNamespace(days=factor_days, source=factor_source)
    return settings


def _door(monkeypatch, said: dict) -> None:
    """The price door, made up: for each name of `said`, what the real door does for such a name: [] where the name has
    no price file (research.lab.prices.stretches_for), or the error it raises."""
    from research.lab import prices

    def door(key, files, **more):
        if isinstance(said[key], Exception):
            raise said[key]
        return said[key]

    monkeypatch.setattr(prices, "stretches_for", door)


def _config(months, folder, *, universe: str = "sp500", lab: dict | None = None, **changes) -> harness.Config:
    """A new feature's run on the made-up world, made as a workstream makes it (the owner, 14 Dec 2026, 6.2): the lab's own
    settings (`_lab`; `lab` changes what they hold), then settings.config(settings.months_in(), purpose="new_feature").
    With nothing asked they hand every run the four controls from a (made-up) control table, with the result that names
    the table by its hash. `changes` are put on that Config afterwards, BY HAND: what the harness refuses.

    Under another purpose the Config is built by hand, as before: those runs keep their own settings."""
    if changes.get("purpose", "new_feature") == "new_feature":
        settings = _lab(months, universe, **(lab or {}))
        config = settings.config(settings.months_in(), purpose="new_feature")
        return dataclasses.replace(config, **changes) if changes else config
    panel = interface.Panel(_Source(), months, {month.label: NAMES for month in months}, universe=universe)
    given = dict(panel=panel, months=months, trading_days=DAYS, horizons=(21, 63), registry_folder=folder,
                 load_name=lambda key: [{"closes": CLOSES[key], "ends": "end of the bars", "link": None, "piece": "first", "why": ""}],
                 sectors={(month.label, key): SECTORS[key] for month in months for key in NAMES},
                 market_caps={(month.label, key): float(i + 1) * 1e9 for month in months for i, key in enumerate(NAMES)},
                 spy_closes=CLOSES["N00"], run={"note": "a test"})
    given.update(changes)
    return harness.Config(**given)


def _label(entry_id: str, sign=1) -> interface.Label:
    return interface.Label(id=entry_id, workstream="ws-06", inputs=("random numbers",), lag_rule="none: made-up numbers", expected_sign=sign,
                           literature_ref="none")


def _noise(entry_id: str = "WS06-NOISE", sign=1, seed: int = 3, asked: list | None = None) -> interface.Feature:
    rng = np.random.default_rng(seed)

    def compute(view, as_of):
        if asked is not None:
            asked.append(as_of)
        return pd.Series(rng.normal(size=len(view.keys())), index=view.keys())

    return interface.Feature(_label(entry_id, sign), compute)


def _planted(entry_id: str) -> interface.Feature:
    """Built from the next month's return, mixed with noise: far beyond any bar."""
    ahead = _forward(VALIDATION)
    rng = np.random.default_rng(5)
    return interface.Feature(_label(entry_id), lambda view, as_of: pd.Series(
        {key: ahead[(view.month.label, key)] + rng.normal(0.0, 6.0) for key in view.keys()}))


def _noise_ts(seed: int, blocks: int) -> list:
    labels = [month.label for month in VALIDATION]
    return placebo.sticky_ts(seed, labels, {label: NAMES for label in labels}, _returns_table(VALIDATION, 21), first_month=labels[0], step=21,
                             horizon=21, blocks=blocks, block=5, path=harness.NOISE_PATH)


# --- the run many tests read (25 Dec 2026, the faster hook) --------------------------------------------------------------------

def _left_behind(folder: Path) -> dict:
    """{path: its bytes} of what a run left in the repository."""
    top = folder.parents[1] / "research" / "workstreams"
    return {path.relative_to(top).as_posix(): path.read_bytes() for path in top.rglob("*") if path.is_file()}


def test_the_kept_run_is_what_evaluate_gives_and_leaves_behind(folder, tmp_path, monkeypatch):
    made = harness.evaluate(_noise(), _config(VALIDATION, folder))
    files, counted = _left_behind(folder), dict(harness._RUNS)

    another = _its_own_process(monkeypatch, _repo(tmp_path / "another", THE_REGISTRY))
    kept = _the_run(another)

    assert harness._plain(kept) == harness._plain(made) and harness.markdown(kept) == harness.markdown(made)
    assert harness._RUNS == counted == {("WS06-NOISE", "sp500"): 1}
    written = _left_behind(another)
    record = next(name for name in files if name.endswith("_record1.json"))
    assert set(written) == set(files) and len(files) == 4 and {name: held for name, held in written.items() if name != record} == {
        name: held for name, held in files.items() if name != record}
    one, other = json.loads(written[record]), json.loads(files[record])                    # the record says when it was written
    assert {name for name in one if one[name] != other[name]} <= {"started_utc"} and set(one) == set(other)


def test_nothing_a_test_does_to_the_kept_run_is_seen_by_the_next(folder, tmp_path, monkeypatch):
    first = _the_run(folder)
    whole, files, head = harness._plain(copy.deepcopy(first)), _left_behind(folder), _head(folder.parents[1])
    first["by_horizon"][21]["ic"]["mean"] = 99.0
    first["registered"].clear()
    del first["coverage"]
    (folder.parents[1] / _RESULTS / "WS06-NOISE_sp500.json").write_text("{}", encoding="utf-8")
    (folder / "ws_06.yaml").write_text("changed", encoding="utf-8")
    _commit_all(folder)
    harness._RUNS.clear()

    another = _its_own_process(monkeypatch, _repo(tmp_path / "another", THE_REGISTRY))
    assert (another / "ws_06.yaml").read_text(encoding="utf-8") == WS06 and _head(another.parents[1]) == head != _head(folder.parents[1])
    assert harness._plain(_the_run(another)) == whole and _left_behind(another) == files
    assert harness._RUNS == {("WS06-NOISE", "sp500"): 1}


def test_a_test_that_replaced_something_of_the_lab_or_committed_something_is_not_given_the_kept_run(folder, monkeypatch):
    with monkeypatch.context() as patch:
        patch.setattr(returns, "for_members", lambda *args, **more: None)
        with pytest.raises(AssertionError, match="replaced returns.for_members"):
            _the_run(folder)
    _committed(folder, "research/registry/phase-2.yaml", RUN_AGAIN)

    with pytest.raises(AssertionError, match="another commit"):
        _the_run(folder)


def test_each_made_up_control_table_is_in_files_of_its_own():
    (one, first), (two, second) = _table_controls(VALIDATION), _table_controls(VALIDATION)
    assert first != second and one.sha256 == two.sha256 and one is not two and one["momentum"] is not two["momentum"]
    first.write_text("{}", encoding="utf-8")

    assert _table_controls(VALIDATION)[0].sha256 == one.sha256 and json.loads(second.read_text(encoding="utf-8")) != {}
    assert _table_controls(VALIDATION, seed=12)[0].sha256 != one.sha256


# --- what the harness takes from the entry ---------------------------------------------------------------------------

def test_the_module_ships_with_every_bar_a_new_features_run_needs_switched_on():
    assert (harness.BOTH_BARS_ON, harness.ROW_BARS_ON, harness.TIER_B_ON) == (True, True, True)


def test_a_registered_feature_runs_on_its_entrys_noise_seed(folder):
    report = _the_run(folder)

    assert report["registered"] == {"id": "WS06-NOISE", "file": "ws_06.yaml", "block": "questions", "status": "pre-registered", "tier": "A",
                                    "predicted_sign": 1, "noise_seed": 6000001, "harness_check": False, "commit": _git(folder, "rev-parse", "HEAD")}
    ic = report["by_horizon"][21]["ic"]
    assert ic["both_bars"] == {**placebo.judged(ic["t"], ic["t_bar"], _noise_ts(6000001, 2)), "seed": 6000001}
    assert ic["both_bars"]["noise_features"] == 10 and report["calibration"]["both_bars"]["seed"] == 6000001
    assert report["purpose"] == "new_feature" and report["feature"]["id"] == "WS06-NOISE"


def test_tier_b_s_bar_is_made_in_every_run_whatever_the_registered_tier(folder):
    for entry_id, seed in (("WS06-NOISE", 6000001), ("WS06-NOVEL", 6000002)):
        report = _the_run(folder, entry_id)

        ic = report["by_horizon"][21]["ic"]
        students = stats.students_t_bar(ic["n_dates_eff"] - 1, alpha=0.005)
        assert ic["tier_b"] == {**placebo.judged(ic["t"], students, _noise_ts(seed, 4), share=0.005), "seed": seed, "alpha": 0.005}
        assert ic["tier_b"]["noise_features"] == 20
        assert report["calibration"]["tier_b"] == {"asked": True, "on": True, "alpha": 0.005, "noise_features": 20, "why": harness.TIER_B_WHY}


def test_a_new_features_run_that_passes_a_freeze_is_refused_before_anything_is_computed(folder):
    # The owner, 14 Dec 2026 (4.1, 6.7): "Under "new_feature" any freeze is refused, at the returns door and in the harness,
    # until Phase 3 records one in one place". None is recorded today (research.lab.locks.FREEZE_RECORD).
    asked: list = []
    with pytest.raises(locks.Locked, match="freeze"):
        harness.evaluate(_noise(asked=asked), _config(VALIDATION, folder, freeze="2024-06"))
    assert asked == []


# --- a new feature's settings are the lab's own (the owner, 14 Dec 2026, his ruling on 6.2, 4.3, 4.2, 1.3 and 6.7) ------------
# "Under "new_feature" a run's Config is exactly what run_settings makes: the protocol's months (months_in()), the four
# holds, a step of 21, the default minimum of names, and the working copy's own registry folder, control result, SPY
# closes, factor table, sectors, market caps and loader. Anything else is refused, not stamped. A feature whose data
# starts late still runs on every month; months with too few names drop out and its coverage says so."

def test_a_new_features_run_is_made_on_the_protocols_months_and_the_four_holds(folder):
    config = _config(VALIDATION, folder)                     # what the run is made on

    report = _the_run(folder)

    assert config.months == VALIDATION and config.horizons == returns.HORIZONS == (21, 63, 126, 252)
    assert report["months"]["n"] == len(VALIDATION) and sorted(report["by_horizon"]) == [21, 63, 126, 252]


def _another_lab(config):
    return _lab(VALIDATION, labs_own=False)


BY_HAND_SETTINGS = [
    ("months", lambda config: config.months[1:]),                       # a later first month moves the fixed offset (4.3)
    ("months", lambda config: config.months[:-1]),
    ("horizons", lambda config: (21, 63)),
    ("horizons", lambda config: (63, 21, 126, 252)),                    # the four, in another order
    ("step", lambda config: 63),
    ("min_names", lambda config: 5),
    ("trading_days", lambda config: DAYS[:-21]),
    ("load_name", lambda config: lambda key: []),
    ("sectors", lambda config: {}),
    ("market_caps", lambda config: {}),
    ("no_return", lambda config: frozenset({("N00", "sp500", "2023-01")})),
    ("spy_closes", lambda config: CLOSES["N01"]),
    ("factor_days", lambda config: {DAYS[0]: {"Mkt-RF": 0.1}}),
    ("factor_source", lambda config: {"downloaded_utc": "2026-12-07T22:49:43+00:00"}),
    ("controls", lambda config: {"other": _noise("OTHER", seed=9)}),
    ("control_result", lambda config: Path("another_control_table.json")),
    ("registry_folder", lambda config: registry.FOLDER),               # even the working copy's own, passed by hand
    ("registry", lambda config: Path("ws-00.yaml")),
    ("panel", lambda config: interface.Panel(None, config.months, {month.label: NAMES[:30] for month in config.months}, universe="sp500")),
    ("refused_names", lambda config: {}),                                # the loader's own record of the names it refused (4.6)
    ("settings", lambda config: None),                                   # a Config built by hand
    ("settings", _another_lab),                                          # settings run_settings.for_index did not make
]


@pytest.mark.parametrize("setting, given", BY_HAND_SETTINGS, ids=[f"{name}-{n}" for n, (name, _) in enumerate(BY_HAND_SETTINGS)])
def test_a_setting_that_is_not_the_labs_own_is_refused_before_anything_is_computed(folder, setting, given):
    """Each case fails when the rule it names is taken out (the owner, 20 Dec 2026, his ruling 2i on report 01c, finding 2.4).
    So the match is on the setting's own place in the refusal, since the refusal's fixed words hold "months" and
    "settings" whatever is wrong; and other months come with the panel of those months, or the panel's rule refuses first."""
    config = _config(VALIDATION, folder)
    changes = {setting: given(config)}
    if setting == "months":
        changes["panel"] = config.settings.panel(changes["months"])
    asked: list = []

    with pytest.raises(harness.NotTheLabsSettings, match=rf"Not the lab's own: {setting} \("):
        harness.evaluate(_noise(asked=asked), dataclasses.replace(config, **changes))

    assert asked == []


def test_every_setting_of_a_config_is_the_labs_own_the_registry_entrys_or_refused_under_new_feature():
    """So a setting added to Config later cannot slip past the rule unseen."""
    fields = {field.name for field in dataclasses.fields(harness.Config)}

    assert fields == set(harness.BY_HAND) | set(harness.THE_LABS_OWN) | {"purpose", "freeze", "run"}


def test_a_config_made_by_run_settings_from_settings_that_are_not_the_labs_own_is_refused(folder):
    settings = _lab(VALIDATION, labs_own=False)
    asked: list = []

    with pytest.raises(harness.NotTheLabsSettings, match="settings"):
        harness.evaluate(_noise(asked=asked), settings.config(settings.months_in(), purpose="new_feature"))

    assert asked == []


# --- the settings are read from the files again at the run (the owner, 20 Dec 2026, his ruling 2c on report 01c) ---------------
# "The harness builds the lab's settings from the files itself at the run and refuses a Config that differs. The report
# prints a digest of the membership table it ran on." Each case is a probe of report 01c that got a report (1.2 and 2.1:
# S30 to S36, N05, N06), or its neighbour among the settings.

class _AnotherSource:
    """A made-up source of names, not the lab's own (research.lab.loader.Lab)."""

    def name(self, key, as_of, entry):
        return {"key": key, "as_of": as_of, "made up": True}


class _Forgetful(dict):
    """A record of refused names that keeps nothing."""

    def __setitem__(self, key, value):
        return None


def _cut_members(settings):
    for label in settings.members:
        settings.members[label] = settings.members[label][:25]


def _cut_months_in(settings):
    chosen = settings.months_in()[-5:]
    settings.months_in = lambda *splits: chosen


def _another_loader(settings):
    settings.load_name = lambda key: [{"closes": CLOSES["N01"], "ends": "end of the bars", "link": None, "piece": "first", "why": ""}]


def _another_walk(held: dict):
    held["N01"] = [{**held["N01"][0], "closes": CLOSES["N02"]}]


CHANGED_IN_PLACE = [
    ("S30: the first months dropped", "months", lambda settings: setattr(settings, "months", settings.months[1:])),
    ("S31: 15 of the 40 names dropped from every month", "members", _cut_members),
    ("S32: a name's prices put in by hand", "_stretches", lambda settings: _another_walk(settings._stretches)),
    ("S32's neighbour: its price-only closes", "_price_only", lambda settings: _another_walk(settings._price_only)),
    ("S33: names ruled no return by hand", "no_return",
     lambda settings: setattr(settings, "no_return", frozenset((key, "sp500", "2023-01") for key in NAMES[30:]))),
    ("S34: months_in replaced on the object", "months_in", _cut_months_in),
    ("S34's neighbour: the loader replaced on the object", "load_name", _another_loader),
    ("the trading days cut", "days", lambda settings: setattr(settings, "days", settings.days[:-21])),
    ("the sectors emptied", "sectors", lambda settings: settings.sectors.clear()),
    ("one market cap changed", "market_caps", lambda settings: settings.market_caps.update({("2023-01", "N00"): 5.0})),
    ("another name's closes for SPY's", "spy_closes", lambda settings: setattr(settings, "_spy", CLOSES["N01"])),
    ("controls of another table", "controls", lambda settings: setattr(settings, "_controls", _table_controls(VALIDATION, seed=12)[0])),
    ("a digest written by hand", "membership_table", lambda settings: setattr(settings, "membership_table", {"file": "mine", "sha256": "0"})),
]


@pytest.mark.parametrize("what, named, change", CHANGED_IN_PLACE, ids=[what for what, _, _ in CHANGED_IN_PLACE])
def test_the_labs_own_settings_changed_in_place_before_the_config_is_made_are_refused(folder, what, named, change):
    settings = _lab(VALIDATION)
    change(settings)
    asked: list = []

    with pytest.raises(harness.NotTheLabsSettings, match=rf"(own: |; ){named} \("):
        harness.evaluate(_noise(asked=asked), settings.config(settings.months_in(), purpose="new_feature"))

    assert asked == []
    assert not (Path(harness.WORKING_COPY) / "research" / "workstreams").exists()          # nothing is recorded as a run


def test_a_source_that_is_not_the_labs_own_put_where_the_settings_keep_theirs_is_refused(folder):  # S35
    settings = _lab(VALIDATION)
    settings._source = _AnotherSource()
    asked: list = []

    with pytest.raises(harness.NotTheLabsSettings, match=r"(own: |; )source \("):
        harness.evaluate(_noise(asked=asked), settings.config(settings.months_in(), purpose="new_feature", source=settings._source))

    assert asked == []


def test_a_deep_copy_of_the_whole_config_is_refused(folder):  # S36: "the lab's own object; a copy refused" (14 Dec 2026)
    asked: list = []

    with pytest.raises(harness.NotTheLabsSettings, match=r"(own: |; )settings \("):
        harness.evaluate(_noise(asked=asked), copy.deepcopy(_config(VALIDATION, folder)))

    assert asked == []


def _given_no_prices(settings):
    settings._stretches["N05"], settings._price_only["N05"] = [], []


@pytest.mark.parametrize("hide", [_given_no_prices, lambda settings: setattr(settings, "not_loaded", _Forgetful())],
                         ids=["N05: an empty series put in by hand", "N06: a record that keeps nothing"])
def test_a_name_the_door_refused_cannot_be_hidden_from_the_run(folder, monkeypatch, hide):
    _door(monkeypatch, {"N05": ValueError("N05: a ruling is dated 2023-03-01, which is not one of the name's own traded days")})
    settings = _lab(VALIDATION, refused=("N05",))
    hide(settings)
    asked: list = []

    with pytest.raises(harness.NotTheLabsSettings, match=r"(own: |; )not_loaded \("):
        harness.evaluate(_noise(asked=asked), settings.config(settings.months_in(), purpose="new_feature"))

    assert asked == []


def test_the_run_is_made_on_the_settings_the_harness_read_itself(folder, monkeypatch):
    """What was checked is what is used: the settings handed in load nothing, and the ones the harness built load all."""
    _door(monkeypatch, {"N05": []})
    settings = _lab(VALIDATION, refused=("N05",))
    built: list = []
    files = THE_FILES["sp500"]
    monkeypatch.setattr(run_settings, "for_index", lambda index: built.append((index, files())) or built[-1][1])

    report = harness.evaluate(_noise(), settings.config(settings.months_in(), purpose="new_feature"))

    assert [index for index, _ in built] == ["sp500"]
    assert "N05" not in settings._stretches and settings.not_loaded == {}
    assert built[0][1].not_loaded == {"N05": harness.NO_PRICE_FILE} and report["names_the_door_refused"]["names"] == {"N05": harness.NO_PRICE_FILE}


def test_names_the_workstream_loaded_itself_before_the_run_are_no_reason_to_refuse_it(folder, monkeypatch):
    _door(monkeypatch, {"N05": []})
    settings = _lab(VALIDATION, refused=("N05",))
    settings.load_name("N05"), settings.load_price_only("N05"), settings.load_name("N07")

    assert harness.evaluate(_noise(), settings.config(settings.months_in(), purpose="new_feature"))["universe"] == "sp500"


def test_a_new_features_own_tables_reach_the_run(folder):
    table = pd.DataFrame({"date": [VALIDATION[0].as_of] * len(NAMES), "key": NAMES, "value": [float(i) for i in range(len(NAMES))]})
    settings = _lab(VALIDATION)
    feature = interface.Feature(_label("WS06-NOISE"), lambda view, as_of: view.table("mine").set_index("key")["value"])

    report = harness.evaluate(feature, settings.config(settings.months_in(), purpose="new_feature", tables={"mine": table}))

    assert report["coverage"]["all"]["with_a_value"] == len(NAMES) * len(VALIDATION)


# --- the two tables the lab gives a feature (the owner, 23 Dec 2026, his ruling 7 on WS-06's places) ---------------------------
# "The lab gives features two ready-made tables, each held to its hash: SIC codes, and SPY's closes. They need no request. The
# SIC table carries limit WS00-L1 into the report."

def _give_the_labs_tables(settings) -> run_settings.Settings:
    """The two tables as the settings would have made them from the made-up world's files, put where they keep them."""
    from research.lab import feature_tables

    sic = pd.DataFrame([{"date": month.as_of, "key": key, "sic": "3826" if i % 2 else "6021"} for month in VALIDATION for i, key in enumerate(NAMES)])
    spy = pd.DataFrame({"date": list(CLOSES["N00"].index), "close": list(CLOSES["N00"])})
    settings._lab_tables = {
        "sic_codes": feature_tables.LabTable(sic, {"name": "sic_codes", "file": "universe_made_up.parquet", "sha256": "cd" * 32, "rows": len(sic),
                                                   "member_months_with_no_code": 0, "limit": feature_tables.SIC_LIMIT}),
        "spy_closes": feature_tables.LabTable(spy, {"name": "spy_closes", "file": "SPY.json", "sha256": "ef" * 32, "rows": len(spy),
                                                    "limit": feature_tables.SPY_LIMIT})}
    return settings


@pytest.fixture()
def labs_tables(monkeypatch):
    """The settings for_index makes hold the two tables, those the harness makes again at the run too."""
    monkeypatch.setattr(run_settings, "for_index", lambda index: _give_the_labs_tables(THE_FILES[index]()))


def _by_industry(view, as_of):
    rows = view.table("sic_codes")
    codes = rows[rows["date"] == as_of].set_index("key")["sic"]
    return pd.Series({key: float(codes[key] == "3826") + i / 100 for i, key in enumerate(view.keys())})


def test_a_run_handed_the_labs_sic_codes_says_so_with_the_hash_and_limit_ws00_l1(folder, labs_tables):
    settings = _give_the_labs_tables(_lab(VALIDATION))
    config = settings.config(settings.months_in(), purpose="new_feature", tables=settings.lab_tables("sic_codes"))

    report = harness.evaluate(interface.Feature(_label("WS06-NOISE"), _by_industry), config)

    assert [table["name"] for table in report["the_labs_tables"]] == ["sic_codes"]
    assert report["the_labs_tables"][0]["sha256"] == "cd" * 32 and "WS00-L1" in report["the_labs_tables"][0]["limit"]
    text = harness.markdown(report)
    assert f"The lab's table sic_codes was handed to the feature: universe_made_up.parquet, SHA-256 {'cd' * 32}." in text
    assert "A known limit" in text and "WS00-L1" in text and "spy_closes" not in text


def test_a_run_handed_neither_table_says_nothing_of_them(folder, labs_tables):
    report = harness.evaluate(_noise(), _config(VALIDATION, folder))

    assert report["the_labs_tables"] == [] and "WS00-L1" not in harness.markdown(report) and "The lab's table" not in harness.markdown(report)


@pytest.mark.parametrize("name, column", [("sic_codes", "sic"), ("spy_closes", "close")])
def test_a_table_under_the_labs_name_that_is_not_the_labs_is_refused_and_no_run_is_used(folder, labs_tables, name, column):
    settings = _give_the_labs_tables(_lab(VALIDATION))
    changed = settings.lab_tables(name)[name].copy()
    changed.loc[0, column] = changed.loc[1, column] if name == "sic_codes" else 1.0
    config = settings.config(settings.months_in(), purpose="new_feature", tables={name: changed})

    with pytest.raises(harness.NotTheLabsSettings, match=rf"the table {name} \(not the lab's own"):
        harness.evaluate(_noise(), config)

    assert not (Path(harness.WORKING_COPY) / "research" / "workstreams").exists()


def test_the_labs_table_beside_a_workstreams_own_reaches_the_run(folder, labs_tables):
    mine = pd.DataFrame({"date": [VALIDATION[0].as_of] * len(NAMES), "key": NAMES, "value": [float(i) for i in range(len(NAMES))]})
    settings = _give_the_labs_tables(_lab(VALIDATION))
    config = settings.config(settings.months_in(), purpose="new_feature", tables={**settings.lab_tables("spy_closes"), "mine": mine})
    seen = []

    def compute(view, as_of):
        seen.append(view.table("spy_closes")["date"].max())
        return view.table("mine").set_index("key")["value"]

    report = harness.evaluate(interface.Feature(_label("WS06-NOISE"), compute), config)

    assert [table["name"] for table in report["the_labs_tables"]] == ["spy_closes"]
    assert all(day <= month.as_of for day, month in zip(seen, VALIDATION)) and "dividends are in it" in harness.markdown(report)


@pytest.mark.parametrize("read", [lambda view: view._panel.tables["ret21"],
                                  lambda view: view._panel.at(VALIDATION[-1].as_of).table("ret21")],
                         ids=["X11: view._panel.tables", "X13: view._panel.at(a later day)"])
def test_a_run_whose_feature_reaches_for_the_panel_behind_its_view_stops_with_no_report(folder, read):
    """The owner, 20 Dec 2026, 2d: "the view holds a copy cut at its day, with no way back to the panel". The probes' table: each
    month's return over the hold ahead, dated the day the hold ends."""
    ahead = _forward(VALIDATION)
    table = pd.DataFrame([{"date": DAYS[DAYS.index(month.entry) + 21], "month": month.label, "key": key, "ret": ahead[(month.label, key)]}
                          for month in VALIDATION for key in NAMES])

    def compute(view, as_of):
        rows = read(view)
        return rows[rows["month"] == view.month.label].set_index("key")["ret"]

    settings = _lab(VALIDATION)
    with pytest.raises(AttributeError, match="_panel"):
        harness.evaluate(interface.Feature(_label("WS06-NOISE"), compute),
                         settings.config(settings.months_in(), purpose="new_feature", tables={"ret21": table}))

    assert not (Path(harness.WORKING_COPY) / "research" / "workstreams").exists()


def test_every_report_prints_a_digest_of_the_membership_table_it_ran_on(folder):
    report = _the_run(folder)

    assert report["membership_table"] == {**THE_MEMBERSHIP_TABLE, "months": len(VALIDATION), "member_months": len(NAMES) * len(VALIDATION)}
    assert (f"Membership table: {THE_MEMBERSHIP_TABLE['file']}, SHA-256 {THE_MEMBERSHIP_TABLE['sha256']}; the run is on "
            f"{len(NAMES) * len(VALIDATION)} member months in {len(VALIDATION)} months.") in harness.markdown(report)


def test_a_run_whose_config_was_built_by_hand_says_it_has_no_digest(folder, monkeypatch):
    feature = _noise()
    monkeypatch.setattr(existing, "_MADE", [feature])                    # a run of the lead's

    report = harness.evaluate(feature, _config(VALIDATION, folder, purpose="existing_score", controls={}))

    assert report["membership_table"]["sha256"] is None
    assert "Membership table: not known: the run's Config was built by hand" in harness.markdown(report)


def test_a_feature_whose_data_starts_late_runs_on_every_month_and_its_coverage_names_the_months_with_too_few_names(folder):
    late = [month.label for month in VALIDATION[:3]]
    rng = np.random.default_rng(3)

    def compute(view, as_of):
        keys = view.keys()[:5] if view.month.label in late else view.keys()          # five names only, before its data starts
        return pd.Series(rng.normal(size=len(keys)), index=keys)

    report = harness.evaluate(interface.Feature(_label("WS06-NOISE"), compute), _config(VALIDATION, folder))

    assert report["months"]["n"] == len(VALIDATION) == 8
    assert report["by_horizon"][21]["ic"]["n_dates"] == 5                                      # the three months drop out
    assert report["coverage"]["too_few_names"] == {"min_names": stats.MIN_NAMES, "months": late}
    assert (f"Months in which fewer than {stats.MIN_NAMES} names have a value, so that they drop out of every figure that needs "
            f"{stats.MIN_NAMES}: 3 ({', '.join(late)}).") in harness.markdown(report)


# --- the names the door refused (the owner, 14 Dec 2026, his ruling 4.6 on report 01a) ------------------------------------
# "Every report lists the names the door refused, with the reasons; under "new_feature" any reason but "no price file"
# stops the run."

def test_a_new_features_report_lists_a_name_with_no_price_file_and_runs(folder, monkeypatch):
    _door(monkeypatch, {"N05": []})                                      # the door's answer for a name with no price file

    report = harness.evaluate(_noise(), _config(VALIDATION, folder, lab={"refused": ("N05",)}))

    assert report["names_the_door_refused"] == {"names": {"N05": "no price file"}, "no_price_file": 1, "other_reasons": 0,
                                                "stops_a_new_features_run": harness.STOPS_A_NEW_FEATURES_RUN}
    assert "Names the price door refused: 1 (no price file: 1; any other reason: 0). N05: no price file." in harness.markdown(report)


@pytest.mark.parametrize("error", [ValueError("N05: a ruling on the split lists is dated 2023-03-01, which is not one of the name's own traded days"),
                                   FileNotFoundError("N05: no fully adjusted file for its first piece")], ids=["ValueError", "FileNotFoundError"])
def test_a_name_the_door_refuses_for_any_other_reason_stops_a_new_features_run_before_anything_is_computed(folder, monkeypatch, error):
    _door(monkeypatch, {"N05": error, "N06": []})
    asked: list = []

    with pytest.raises(harness.NamesRefused, match=r"N05: " + type(error).__name__) as refused:
        harness.evaluate(_noise(asked=asked), _config(VALIDATION, folder, lab={"refused": ("N05", "N06")}))

    assert "N06" not in str(refused.value)                               # no price file does not stop it, and is not the reason
    assert asked == []


def test_under_the_leads_purposes_a_refused_name_is_listed_and_the_run_goes_on(folder, monkeypatch):
    feature = _noise()
    monkeypatch.setattr(existing, "_MADE", [feature])                     # this made-up feature stands for one `existing.features` made
    _door(monkeypatch, {"N05": ValueError("N05: a ruling made on a step the file does not hold")})
    settings = _lab(VALIDATION, refused=("N05",))

    report = harness.evaluate(feature, settings.config(settings.months_in(), purpose="existing_score", controls={}, run={"note": "a test"}))

    assert report["names_the_door_refused"]["names"] == {"N05": "ValueError: N05: a ruling made on a step the file does not hold"}
    assert report["names_the_door_refused"]["other_reasons"] == 1


def test_a_run_whose_loader_keeps_no_record_says_so(folder, monkeypatch):
    feature = _noise()
    monkeypatch.setattr(existing, "_MADE", [feature])                     # this made-up feature stands for one `existing.features` made

    report = harness.evaluate(feature, _config(VALIDATION, folder, purpose="existing_score", controls={}))     # a Config built by hand

    assert report["names_the_door_refused"] == {"names": None, "why": harness.NO_RECORD_OF_REFUSED_NAMES}
    assert f"Names the price door refused: not known: {harness.NO_RECORD_OF_REFUSED_NAMES}." in harness.markdown(report)


# --- a value that is not a number (the owner, 14 Dec 2026, his answer on 4.12 of report 01a) ---------------------------------
# "under "new_feature" a value that is not a number, an infinite value or a repeated key is refused." Measured before
# the change: text became "no value" without a word, an infinite value went into the ranks, a repeated key's values
# were lost, and true and false were read as 1 and 0.

def _feature_with(entry_id: str = "WS06-NOISE", **in_month_three) -> interface.Feature:
    """Noise, with the values given put in for the third month's names."""
    rng = np.random.default_rng(4)

    def compute(view, as_of):
        got = pd.Series(rng.normal(size=len(view.keys())), index=view.keys(), dtype=object)
        if view.month.label == VALIDATION[2].label:
            for key, value in in_month_three.items():
                got[key] = value
        return got

    return interface.Feature(_label(entry_id), compute)


@pytest.mark.parametrize("value, says", [("high", "not a number"), ("1.5", "not a number"), (float("inf"), "infinite"),
                                         (float("-inf"), "infinite"), (np.inf, "infinite")], ids=["text", "a number as text", "inf", "-inf", "np.inf"])
def test_a_value_that_is_not_a_number_or_is_infinite_is_refused(folder, value, says):
    with pytest.raises(harness.ValuesRefused, match=rf"{VALIDATION[2].label}.*N07: {says}"):
        harness.evaluate(_feature_with(N07=value), _config(VALIDATION, folder))


def test_a_repeated_key_is_refused(folder):
    def compute(view, as_of):
        keys = view.keys()
        return pd.Series(np.arange(len(keys) + 1, dtype=float), index=keys + [keys[3]])

    with pytest.raises(harness.ValuesRefused, match=r"repeated.*N03"):
        harness.evaluate(interface.Feature(_label("WS06-NOISE"), compute), _config(VALIDATION, folder))


def test_a_blank_value_is_still_no_value_and_true_and_false_are_still_read_as_one_and_zero(folder):
    """Guards, which passed before the change: a name with no value is left out and counted, as the report says;
    true and false are numbers to pandas, and the ruling names neither (the lead's reading, put to the owner)."""
    report = harness.evaluate(_feature_with(N07=None, N08=float("nan"), N09=True, N10=False), _config(VALIDATION, folder))

    assert report["coverage"]["all"]["with_a_value"] == 8 * len(NAMES) - 2


def test_under_the_leads_purposes_a_value_that_is_not_a_number_is_still_no_value(folder, monkeypatch):
    """A guard: the existing score's own runs are left as they are."""
    feature = _feature_with(N07="high")
    monkeypatch.setattr(existing, "_MADE", [feature])

    report = harness.evaluate(feature, _config(VALIDATION, folder, purpose="existing_score", controls={}))

    assert report["coverage"]["all"]["with_a_value"] == 8 * len(NAMES) - 1


# --- a clean working copy, the commit in the report (the owner, 14 Dec 2026, his ruling 4.4 on report 01a) -----------------
# "Under "new_feature": require_clean, the commit in the report and its Markdown, and no run passed by hand."

def test_the_working_copy_a_new_features_run_asks_about_is_the_labs_own():
    from research.lab import working_copy

    assert harness.WORKING_COPY == working_copy.REPO


def test_a_new_features_run_with_a_stamp_passed_by_hand_is_refused(folder):
    asked: list = []
    with pytest.raises(registry.NotRegistered, match="run.*by hand"):
        harness.evaluate(_noise(asked=asked), _config(VALIDATION, folder, run={"repo_commit": "made up"}))
    assert asked == []


@pytest.mark.parametrize("how", ["untracked", "changed", "staged"])
def test_a_new_features_run_from_an_unclean_working_copy_is_refused(folder, how):
    from research.lab import working_copy

    repo = folder.parents[1]
    if how == "untracked":
        (repo / "feature.py").write_text("x = 1\n", encoding="utf-8")
    else:
        (repo / "feature.py").write_text("x = 1\n", encoding="utf-8")
        _git(repo, "add", "feature.py")
        _git(repo, "commit", "-q", "-m", "a feature")
        (repo / "feature.py").write_text("x = 2\n", encoding="utf-8")
        if how == "staged":
            _git(repo, "add", "feature.py")
    asked: list = []
    with pytest.raises(working_copy.UncleanWorkingCopy, match="feature.py"):
        harness.evaluate(_noise(asked=asked), _config(VALIDATION, folder))
    assert asked == []


def test_a_run_from_an_unclean_working_copy_is_refused_though_gits_variables_name_a_clean_one(folder, tmp_path, monkeypatch):
    """W10 of report 01c, through the harness (the owner, 20 Dec 2026, his ruling 2j)."""
    from research.lab import working_copy

    other = tmp_path / "other"
    other.mkdir()
    _git(other, "init", "-q")
    _git(other, "commit", "-q", "--allow-empty", "-m", "clean")
    (folder.parents[1] / "feature.py").write_text("x = 1\n", encoding="utf-8")
    config = _config(VALIDATION, folder)
    monkeypatch.setenv("GIT_DIR", str(other / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(other))
    asked: list = []

    with pytest.raises(working_copy.UncleanWorkingCopy, match="feature.py"):
        harness.evaluate(_noise(asked=asked), config)
    assert asked == []


def test_a_new_features_report_and_its_markdown_carry_the_commit_and_the_stamp(folder):
    repo = folder.parents[1]
    report = _the_run(folder)

    commit = _git(repo, "rev-parse", "HEAD")
    assert report["working_copy"] == {"commit": commit, "clean": True}
    assert {"repo_commit", "engine_tree", "on_pinned_engine", "lab_uncommitted_changes"} <= set(report["run"])   # taken now, never by hand
    text = harness.markdown(report)
    assert f"commit {commit}" in text and "working copy clean" in text
    assert f"engine tree {report['run']['engine_tree'][:12]}" in text


def test_the_existing_scores_runs_are_left_as_they_are(folder, monkeypatch):
    feature = _noise()
    monkeypatch.setattr(existing, "_MADE", [feature])                     # this made-up feature stands for one `existing.features` made
    (folder.parents[1] / "untracked.txt").write_text("not committed\n", encoding="utf-8")

    report = harness.evaluate(feature, _config(VALIDATION, folder, purpose="existing_score", controls={}, horizons=(21,)))
    assert report["run"] == {"note": "a test"} and report["working_copy"] is None


def test_a_feature_predicted_to_be_negative_is_read_by_its_entrys_sign(folder):
    report = harness.evaluate(_noise("WS06-DOWN", sign=-1), _config(VALIDATION, folder))

    row = report["by_horizon"][21]["by_split"]["validation"]
    assert row["sign"]["predicted_sign"] == -1 and row["sign"]["holds"] is bool(row["mean"] < 0)
    assert report["registered"]["predicted_sign"] == -1


def test_a_whole_report_is_made_under_new_feature(folder):
    report = _the_run(folder)

    assert sorted(report["by_horizon"]) == list(returns.HORIZONS)                  # the four holds (the owner, 14 Dec 2026, 6.2)
    part = report["by_horizon"][21]
    assert part["incremental"]["controls"] == ["valuation", "growth", "profitability", "momentum"]      # the lab's four, from the table
    for name in ("ic", "quintiles", "top_quintile", "incremental", "by_split", "by_three_year_block", "by_market_direction", "by_sector",
                 "sector_neutral", "size_neutral"):
        assert name in part, name
    assert part["ic"]["n_dates"] == 8 and part["incremental"]["ic"]["sign"]["asks"] == harness.IN_THE_PREDICTED_DIRECTION
    for name in ("ic_decay", "turnover", "coverage", "factor_exposure", "alarm", "registered", "verdict_at_the_registered_tier", "fdr_input"):
        assert name in report, name
    assert report["by_horizon"][63]["ic"]["non_overlapping"]["both_bars"]["seed"] == 6000001


# --- the controls of a new feature's run (the owner, 12 Dec 2026, session 4) ----------------------------------------------
# "Under "new_feature", the harness refuses a run whose controls are not the control table held to its hash: no other
# controls, and not none."

def _refused(feature, config, says: str, asked: list) -> None:
    from research.lab import controls

    with pytest.raises(controls.NotTheControlTable, match=says):
        harness.evaluate(feature, config)
    assert asked == []                                                   # refused before the feature is asked for a value


# SINCE 14 DEC 2026 (6.2) controls or a result file passed by hand are refused before the table is looked at: the Config
# is exactly what run_settings makes (the tests of what the lab's own settings refuse, below). So the table's own check is
# tested here through what the lab's settings HOLD (`lab`): it still stands behind the first.

def test_a_new_features_run_whose_labs_settings_name_no_control_table_is_refused(folder):
    asked: list = []

    _refused(_noise(asked=asked), _config(VALIDATION, folder, lab={"controls": None}), "has no controls", asked)


def test_the_labs_four_copied_into_a_plain_dict_are_not_the_table_held_to_its_hash(folder):
    """The four features without the table's hash beside them could be any four."""
    asked: list = []
    made, result = _table_controls(VALIDATION)

    _refused(_noise(asked=asked), _config(VALIDATION, folder, lab={"controls": (dict(made), result)}), "not read from the lab's control table", asked)


def test_the_labs_four_with_one_added_or_one_taken_out_are_refused(folder):
    for change in ("added", "taken out"):
        asked: list = []
        made, result = _table_controls(VALIDATION)
        if change == "added":
            made["other"] = _noise("OTHER", seed=9)
        else:
            del made["momentum"]

        _refused(_noise(asked=asked), _config(VALIDATION, folder, lab={"controls": (made, result)}), "not the lab's four", asked)


def test_controls_read_from_another_table_than_the_one_the_result_names_are_refused(folder):
    asked: list = []
    made, _ = _table_controls(VALIDATION, seed=11)
    _, another_result = _table_controls(VALIDATION, seed=12)             # the result of another table: another hash

    _refused(_noise(asked=asked), _config(VALIDATION, folder, lab={"controls": (made, another_result)}), "not the table its result names", asked)


def test_controls_of_the_other_index_are_refused(folder):
    asked: list = []
    made, result = _table_controls(VALIDATION, "sp400")

    _refused(_noise(asked=asked), _config(VALIDATION, folder, lab={"controls": (made, result)}), "the sp400's", asked)


def test_with_no_result_named_the_table_is_held_to_the_labs_own_committed_result(folder):
    """Settings that name no result file are held to research/workstreams/phase-1/results/control_table.json: a made-up
    table is not the lab's."""
    asked: list = []
    made, _ = _table_controls(VALIDATION)

    _refused(_noise(asked=asked), _config(VALIDATION, folder, lab={"controls": (made, None)}), "not the table its result names", asked)


def test_the_report_says_which_table_its_controls_were_read_from(folder):
    config = _config(VALIDATION, folder)                     # the same made-up table: the same hash

    report = _the_run(folder)

    assert report["controls"] == {"names": ["valuation", "growth", "profitability", "momentum"], "from_the_labs_control_table": True,
                                  "table_sha256": config.controls.sha256}


# --- what the incremental row is measured on (the owner, 12 Dec 2026, session 4) ------------------------------------------
# "Each report prints the incremental row's coverage (names and months) beside the headline's." A name that lacks any
# of the four controls is left out of the incremental row, so it is measured on fewer names than the headline, and on
# fewer months where a month has no name with all four.

def test_the_report_gives_what_the_incremental_row_is_measured_on_beside_the_headlines(folder):
    made, result = _table_controls(VALIDATION, no_valuation=NAMES[:6], no_month=(VALIDATION[0].label,))

    report = harness.evaluate(_noise(), _config(VALIDATION, folder, lab={"controls": (made, result)}))

    part = report["by_horizon"][21]
    inc = part["incremental"]
    assert inc["the_headline_is_measured_on"] == {"months": 8, "name_months": 8 * len(NAMES), "names_a_month": float(len(NAMES))}
    assert inc["the_headline_is_measured_on"]["months"] == part["ic"]["n_dates"]
    assert inc["measured_on"] == {"months": 7, "name_months": 7 * (len(NAMES) - 6), "names_a_month": float(len(NAMES) - 6)}
    assert inc["measured_on"]["months"] == inc["ic"]["n_dates"]
    assert inc["left_out"] == "a name that lacks any of the controls is left out of this row; nothing is filled in"


def test_the_written_report_prints_the_incremental_rows_months_and_names_beside_the_headlines(folder):
    made, result = _table_controls(VALIDATION, no_valuation=NAMES[:6], no_month=(VALIDATION[0].label,))

    text = harness.markdown(harness.evaluate(_noise(), _config(VALIDATION, folder, lab={"controls": (made, result)})))

    section = text.split("## 7. Incremental value")[1].split("## 8.")[0]
    assert f"Measured on 7 months and {7 * (len(NAMES) - 6)} name-months ({len(NAMES) - 6} names a month on average)" in section
    assert f"the headline on 8 months and {8 * len(NAMES)} name-months ({len(NAMES)} names a month on average)" in section
    assert "A name that lacks any of the controls is left out of this row" in section


def test_a_run_with_no_controls_says_the_incremental_row_is_measured_on_nothing(folder, monkeypatch):
    monkeypatch.setattr(existing, "is_own", lambda feature: True)

    report = harness.evaluate(_noise(), _config(VALIDATION, folder, purpose="existing_score", controls={}, horizons=(21,)))

    inc = report["by_horizon"][21]["incremental"]
    assert inc["ic"] is None and inc["measured_on"] is None and inc["the_headline_is_measured_on"]["months"] == 8
    assert "no controls were given" in harness.markdown(report)


def test_the_other_purposes_may_still_pass_controls_of_their_own_or_none(folder, monkeypatch):
    monkeypatch.setattr(existing, "is_own", lambda feature: True)

    for given in ({}, {"other": _noise("OTHER", seed=9)}):
        report = harness.evaluate(_noise(), _config(VALIDATION, folder, purpose="existing_score", controls=given, horizons=(21,)))

        assert report["by_horizon"][21]["incremental"]["controls"] == list(given)
        assert report["controls"] == {"names": list(given), "from_the_labs_control_table": False, "table_sha256": None}


# --- what it refuses, before anything is computed --------------------------------------------------------------------

def test_an_id_with_no_entry_is_refused_before_anything_is_computed(folder):
    asked = []

    with pytest.raises(registry.NotRegistered, match="WS06-NEW.*no entry"):
        harness.evaluate(_noise("WS06-NEW", asked=asked), _config(VALIDATION, folder))

    assert asked == []


def test_an_entry_whose_result_is_recorded_is_refused(folder):
    asked = []

    with pytest.raises(registry.NotRegistered, match="pre-registered"):
        harness.evaluate(_noise("WS06-DONE", asked=asked), _config(VALIDATION, folder))

    assert asked == []


def test_a_registry_file_with_an_uncommitted_change_is_refused(folder):
    asked = []
    path = folder / "ws_06.yaml"
    path.write_text(path.read_text(encoding="utf-8").replace("noise_seed: 6000001", "noise_seed: 6000099"), encoding="utf-8")

    with pytest.raises(registry.NotRegistered, match="uncommitted"):
        harness.evaluate(_noise(asked=asked), _config(VALIDATION, folder))

    assert asked == []


@pytest.mark.parametrize("entry_id, sign", [("WS06-NOISE", -1), ("WS06-NOISE", None), ("WS06-DOWN", 1)])
def test_a_label_whose_sign_is_not_the_entrys_is_refused(folder, entry_id, sign):
    asked = []

    with pytest.raises(registry.NotRegistered, match="sign"):
        harness.evaluate(_noise(entry_id, sign=sign, asked=asked), _config(VALIDATION, folder))

    assert asked == []


@pytest.mark.parametrize("by_hand", [{"noise_seed": 41}, {"noise_seed": 6000001}, {"tier_b": True}, {"noise_blocks": 1}, {"noise_block": 7},
                                     {"tier_b_blocks": 2}])
def test_a_seed_a_tier_b_switch_or_a_size_of_noise_passed_by_hand_is_refused(folder, by_hand):
    asked = []

    with pytest.raises(registry.NotRegistered, match="by hand"):
        harness.evaluate(_noise(asked=asked), _config(VALIDATION, folder, **by_hand))

    assert asked == []


def test_a_new_features_run_without_the_hold_its_tier_is_judged_at_is_refused(folder):
    with pytest.raises(registry.NotRegistered, match="21 trading days"):
        harness.evaluate(_noise(), _config(VALIDATION, folder, horizons=(63,)))


def test_the_lockbox_is_still_refused_for_a_registered_feature(folder):
    """Since 14 Dec 2026 (6.2) a new feature runs on the protocol's months alone, and months_in() never hands out the
    lockbox: a run handed a lockbox month is refused as not the protocol's months, before the locks are asked. The months
    come with their own panel, so that the months' rule alone refuses (the owner, 20 Dec 2026, 2i). The lock itself is in the
    test below, in test_lab_locks.py and in test_lab_returns.py."""
    asked = []
    settings = _lab(_months("2024-05", 2))
    config = dataclasses.replace(settings.config(settings.months_in(), purpose="new_feature"), months=settings.months,
                                 panel=settings.panel(settings.months))

    assert [month.label for month in settings.months_in()] == ["2024-05"]
    assert [month.label for month in config.months] == ["2024-05", "2024-06"]
    with pytest.raises(harness.NotTheLabsSettings, match=r"Not the lab's own: months \("):
        harness.evaluate(_noise(asked=asked), config)

    assert asked == []


def test_a_lockbox_month_the_settings_let_through_is_refused_by_the_lock_itself(folder, monkeypatch):
    """The owner, 20 Dec 2026, his ruling 2i on report 01c: "a test that reaches Locked through the harness". The months' rule is
    loosened here, as a change made for Phase 3 might loosen it: months_in() hands out the lockbox too. The harness still
    refuses the run, by the lock: no value is computed, and nothing is written."""
    monkeypatch.setattr(run_settings, "SEARCHED", ("discovery", "validation", "lockbox"))
    asked = []
    settings = _lab(_months("2024-05", 2))
    config = settings.config(settings.months_in(), purpose="new_feature")

    assert [month.label for month in config.months] == ["2024-05", "2024-06"]
    with pytest.raises(locks.Locked, match="2024-06-.* is in the lockbox"):
        harness.evaluate(_noise(asked=asked), config)

    assert asked == []
    assert not (Path(harness.WORKING_COPY) / "research" / "workstreams").exists()


# --- the other purposes ----------------------------------------------------------------------------------------------

@pytest.mark.parametrize("purpose", [name for name in locks.PURPOSES if name != "new_feature"])
def test_any_feature_but_the_existing_scores_own_is_refused_under_another_purpose(folder, purpose):
    """So no new feature can skip the registry by naming another purpose: not even one that is registered."""
    asked = []

    with pytest.raises(registry.NotRegistered, match="existing score's own"):
        harness.evaluate(_noise(asked=asked), _config(VALIDATION, folder, purpose=purpose))

    assert asked == []


def test_one_of_the_existing_scores_own_features_runs_with_the_runs_own_settings(folder, monkeypatch):
    feature = _noise("WS00-COMPOSITE-test")
    monkeypatch.setattr(existing, "_MADE", [feature])                     # this made-up feature stands for one `existing.features` made

    report = harness.evaluate(feature, _config(VALIDATION, folder, purpose="existing_score", noise_seed=41, noise_blocks=2, noise_block=5))

    ic = report["by_horizon"][21]["ic"]
    assert ic["both_bars"]["seed"] == 41 and "tier_b" not in ic            # the seed is the run's, and Tier B only where the run asks
    assert report["registered"] is None and report["verdict_at_the_registered_tier"] is None and report["fdr_input"] is None
    assert "## Registered" not in harness.markdown(report)


# --- the verdict at the registered tier ------------------------------------------------------------------------------

def test_the_words_of_the_verdict():
    assert (harness.NOT_SHOWN, harness.CLEARS_BOTH) == ("not shown", "clears both bars")


def test_tier_a_s_verdict_is_the_headline_by_both_bars_at_5_percent(folder):
    report = _the_run(folder)

    both = report["by_horizon"][21]["ic"]["both_bars"]
    verdict = report["verdict_at_the_registered_tier"]
    assert (verdict["tier"], verdict["level"], verdict["hold"]) == ("A", 0.05, 21)
    assert (verdict["t"], verdict["students_bar"], verdict["noise_bar"]) == (both["t"], both["students_bar"], both["noise_bar"])
    assert verdict["clears_both"] is False and both["clears_both"] is False and verdict["reads"] == "not shown"


def test_tier_b_s_verdict_is_the_headline_by_both_bars_at_half_a_percent(folder):
    report = _the_run(folder, "WS06-NOVEL")

    tier_b = report["by_horizon"][21]["ic"]["tier_b"]
    verdict = report["verdict_at_the_registered_tier"]
    assert (verdict["tier"], verdict["level"], verdict["hold"]) == ("B", 0.005, 21)
    assert (verdict["t"], verdict["students_bar"], verdict["noise_bar"]) == (tier_b["t"], tier_b["students_bar"], tier_b["noise_bar"])
    assert verdict["students_bar"] > report["by_horizon"][21]["ic"]["t_bar"]                    # 0.5% is the higher bar
    assert verdict["clears_both"] is tier_b["clears_both"] is False and verdict["reads"] == "not shown"


@pytest.mark.parametrize("entry_id, tier", [("WS06-PLANTED", "A"), ("WS06-PLANTED-B", "B")])
def test_a_headline_beyond_both_bars_reads_clears_both_bars(folder, entry_id, tier):
    report = _the_run(folder, entry_id)

    verdict = report["verdict_at_the_registered_tier"]
    assert verdict["tier"] == tier and abs(verdict["t"]) > verdict["students_bar"] and abs(verdict["t"]) > verdict["noise_bar"]
    assert verdict["clears_both"] is True and verdict["reads"] == "clears both bars"
    assert report["stamp"] == "suspect: treat as a bug until explained"    # and the alarm still says what it is


def test_in_the_sp500_the_verdict_says_the_headline_is_judged_there(folder):
    here = _the_run(folder)["verdict_at_the_registered_tier"]["in_this_index"]

    assert here["index"] == "sp500" and "judged in the S&P 500" in here["section_6_4"]


def test_the_sp500s_report_has_no_sp400s_clause(folder):
    assert _the_run(folder)["the_sp400s_clause"] is None


def test_the_sentence_every_report_prints_names_the_7_25_percent_as_the_sp500s_measurement(folder):
    """The owner, 14 Dec 2026, his answer on 4.11 of report 01a: "the report's sentence names the 7.25% as the S&P 500's
    measurement." It was measured on the S&P 500 (registry phase-1.yaml, measurement_on_the_real_returns_4000_features:
    "The gate's own setting: the S&P 500") and is printed in either index's report."""
    report = _the_run(folder, universe="sp400")

    said = "the S&P 500's measurement, on its 2021-24 history: 7.25% of sticky noise clears the Student's bar alone at 21 trading days"
    assert said in harness.BOTH_BARS_WHY
    assert said in " ".join(harness.markdown(report).split())


# --- the S&P 400's clause (the owner, 12 Dec 2026, session 3) ---------------------------------------------------------------
# "The S&P 400's report gives what Section 6.4 asks of the S&P 400, not the headline's verdict at the tier: for every
# entry, whether its headline mean IC is on the predicted side (judged by sign); for a Tier B entry, also whether it
# clears both bars at 5%. Label it as the S&P 400's clause. The headline's verdict at the registered tier is the S&P
# 500's alone."

def test_the_sp400s_report_gives_no_verdict_at_the_registered_tier(folder):
    for entry_id in ("WS06-NOISE", "WS06-NOVEL"):
        report = _the_run(folder, entry_id, "sp400")

        assert report["verdict_at_the_registered_tier"] is None
        assert report["registered"]["id"] == entry_id                      # it is still a run made from its entry


def test_a_tier_a_entrys_clause_is_whether_the_headline_mean_ic_is_on_the_predicted_side(folder):
    report = _the_run(folder, universe="sp400")

    ic = report["by_horizon"][21]["ic"]
    clause = report["the_sp400s_clause"]
    assert clause["label"] == "the S&P 400's clause" == harness.THE_SP400S_CLAUSE
    assert (clause["index"], clause["tier"], clause["hold"], clause["predicted_sign"]) == ("sp400", "A", 21, 1)
    assert clause["mean"] == ic["mean"] and clause["on_the_predicted_side"] is bool(ic["mean"] > 0)
    assert "clears_both_at_5_percent" not in clause                        # a Tier A entry is judged there by its sign alone
    assert "does not reverse" in clause["section_6_4"] and "judged by its sign" in clause["section_6_4"]


def test_a_feature_predicted_to_be_negative_is_on_the_predicted_side_when_its_mean_is_below_zero(folder):
    report = harness.evaluate(_noise("WS06-DOWN", sign=-1), _config(VALIDATION, folder, universe="sp400"))

    clause = report["the_sp400s_clause"]
    assert clause["predicted_sign"] == -1 and clause["on_the_predicted_side"] is bool(report["by_horizon"][21]["ic"]["mean"] < 0)


def test_a_tier_b_entrys_clause_also_says_whether_the_headline_clears_both_bars_at_5_percent(folder):
    for entry_id, clears in (("WS06-NOVEL", False), ("WS06-PLANTED-B", True)):          # noise, and the next month's return
        report = _the_run(folder, entry_id, "sp400")

        ic = report["by_horizon"][21]["ic"]
        clause = report["the_sp400s_clause"]
        assert clause["tier"] == "B" and clause["on_the_predicted_side"] is bool(ic["mean"] > 0), entry_id
        assert clause["clears_both_at_5_percent"] is ic["both_bars"]["clears_both"] is clears, entry_id     # the 5% bars, not Tier B's 0.5%
        assert "clears both bars at 5%" in clause["section_6_4"]


def test_the_sp400s_markdown_gives_the_clause_under_its_label_and_no_verdict_at_the_tier(folder):
    report = _the_run(folder, universe="sp400")

    text = harness.markdown(report)

    assert "## Registered, and the S&P 400's clause" in text and "## Registered, and the verdict at the registered tier" not in text
    section = text.split("## Registered, and the S&P 400's clause")[1].split("\n## ")[0]
    side = "YES" if report["the_sp400s_clause"]["on_the_predicted_side"] else "NO"
    assert f"**The S&P 400's clause (PROGRAM.md Section 6.4). On the predicted side: {side}.**" in section
    assert "The verdict at the registered tier is the S&P 500's alone" in section
    assert "NOT SHOWN" not in section and "CLEARS BOTH BARS" not in section and "Clears both bars at 5%" not in section
    assert "WS06-NOISE" in section and "tier A" in section and "The FDR step's input is not given here" in section


def test_the_sp400s_markdown_of_a_tier_b_entry_adds_the_5_percent_bars(folder):
    text = harness.markdown(_the_run(folder, "WS06-PLANTED-B", "sp400"))

    section = text.split("## Registered, and the S&P 400's clause")[1].split("\n## ")[0]
    assert "On the predicted side: YES. Clears both bars at 5%: YES.**" in section
    assert "(Tier B, both bars at 0.5%)" not in section                    # that verdict is the S&P 500's alone


@pytest.mark.parametrize("entry_id, sign, seed, tier", [("WS06-NOVEL", 1, 6000002, "B"), ("WS06-NOISE", 1, 6000001, "A")])
def test_a_result_written_in_the_two_reports_own_words_passes_the_registrys_check(folder, entry_id, sign, seed, tier):
    """The owner, 22 Dec 2026: "The registry's check also holds the entry's result to the S&P 400 report's clause words." The words
    are taken from the two written reports, as a session takes them. (Its tier A case was WS06-DOWN, predicted sign -1, until
    23 Dec 2026: the check refuses that sign in a workstream's file since then.)"""
    assert f"- id: {entry_id}\n" in WS06 and f"predicted_sign: {sign}\n    noise_seed: {seed}\n" in WS06
    sp500, sp400 = (harness.markdown(_the_run(folder, entry_id, universe)) for universe in ("sp500", "sp400"))
    _commit_all(folder)
    verdict = sp500.split("**The verdict at the registered tier (")[1].split("): ")[1].split(".**")[0]
    clause = sp400.split("**The S&P 400's clause (PROGRAM.md Section 6.4). ")[1].split(".**")[0]
    result = f"{verdict}; the S&P 400's clause: {clause}"
    entry = f"noise_seed: {seed}\n    status: pre-registered\n    n_variants_tried: 0\n    result: not run\n"
    tested = (f"noise_seed: {seed}\n    status: tested\n    n_variants_tried: 1\n    result: '{result.replace(chr(39), chr(39) * 2)}'\n"
              f"    report_path:\n      - {(_RESULTS / entry_id).as_posix()}_sp500.json\n      - {(_RESULTS / entry_id).as_posix()}_sp400.json\n")
    assert entry in WS06 and ("Clears both bars at 5%: " in clause) is (tier == "B")
    _committed(folder, "research/registry/ws_06.yaml", WS06.replace(entry, tested))

    assert [problem for problem in registry.check_file(folder / "ws_06.yaml") if entry_id in problem] == []
    flipped = tested.replace("side: YES", "side: MAYBE").replace("side: NO", "side: YES").replace("side: MAYBE", "side: NO")
    _committed(folder, "research/registry/ws_06.yaml", WS06.replace(entry, flipped))
    assert any(f"{entry_id}_sp400.json reads 'on the predicted side: " in problem for problem in registry.check_file(folder / "ws_06.yaml"))


# --- the FDR step's input ---------------------------------------------------------------------------------------------

def test_the_fdr_steps_input_is_the_larger_of_the_students_p_and_the_noises_share(folder):
    report = _the_run(folder)

    ic = report["by_horizon"][21]["ic"]
    students = stats.students_p(ic["t"], ic["n_dates_eff"] - 1)
    share = placebo.share_at_or_beyond(_noise_ts(6000001, 4), ic["t"])
    fdr = report["fdr_input"]
    assert fdr["students_p"] == students and fdr["share_of_noise_at_or_beyond_the_t"] == share
    assert fdr["p"] == max(students, share) and 0 < fdr["p"] <= 1
    assert fdr["noise_features_with_a_t"] == 20 and fdr["outside_the_family"] is False
    assert fdr["what_it_is"] == harness.FDR_INPUT and "no verdict is taken from it" in harness.FDR_INPUT


def test_a_harness_check_is_outside_the_fdr_family_and_the_report_says_so(folder):
    report = _the_run(folder, "P1-NULL")

    assert report["registered"]["harness_check"] is True and report["registered"]["file"] == "phase-1.yaml"
    assert report["fdr_input"]["outside_the_family"] is True and report["fdr_input"]["p"] is not None
    assert "outside the FDR family" in harness.markdown(report)


def test_the_sp400s_report_gives_no_fdr_input_because_the_test_is_the_sp500_headline(folder):
    fdr = _the_run(folder, universe="sp400")["fdr_input"]

    assert fdr["p"] is None and "S&P 500" in fdr["why"]


# --- a headline with no t (the owner, 22 Dec 2026, his word on the crash) ----------------------------------------------------
# "a. When a feature's values alone mean no month can give an IC (by the harness's own minimum count of names a month),
# the run is refused before its record is written, so no run is used. Only the values are counted; no return is read.
# b. Otherwise a report with no headline t is written whole, Markdown included, and says why. It enters the FDR family
# with a p of 1, never left out. The same is checked for the S&P 400's report." Until then the S&P 500's report stopped
# with KeyError: 'why' while its Markdown was written: the run counted, and the Markdown was empty. Probe V14 of report
# 01c (no value at all in any month) got through to a report.

def _names_a_month(how_many, value=None) -> interface.Feature:
    """A feature with values for `how_many(month label)` names of each month: noise, or `value` for every name."""
    rng = np.random.default_rng(3)

    def compute(view, as_of):
        keys = view.keys()[:how_many(view.month.label)]
        return pd.Series(rng.normal(size=len(keys)) if value is None else [value] * len(keys), index=keys, dtype="float64")

    return interface.Feature(_label("WS06-NOISE"), compute)


@pytest.mark.parametrize("universe", ["sp500", "sp400"])
@pytest.mark.parametrize("names", [0, 5, 19])
def test_a_feature_with_too_few_values_in_every_month_is_refused_and_no_run_is_used(folder, monkeypatch, universe, names):
    read: list = []
    door = returns.for_members
    monkeypatch.setattr(returns, "for_members", lambda *args, **more: read.append(1) or door(*args, **more))

    with pytest.raises(harness.TooFewValues, match=f"WS06-NOISE.*no month.*20 names.*the most in any month is {names}.*Nothing is run"):
        harness.evaluate(_names_a_month(lambda label: names), _config(VALIDATION, folder, universe=universe))

    assert read == []                                                                          # no return was read
    assert _git(folder, "status", "--porcelain") == ""                                         # no record: the working copy is as it was
    assert harness.evaluate(_noise(), _config(VALIDATION, folder, universe=universe))["one_report_per_entry"]["this_run"] == 1


# The owner, 22 Dec 2026, on the lead's first reading of that day (a feature with one same value for every name was run): "when no
# month has at least 20 names with a value and at least two different values among them, the run is refused before its
# record is written, and no run is used."
def _values_by_month(values_of) -> interface.Feature:
    """A feature whose values in each month are `values_of(month label)`, given to the month's first names in turn."""
    def compute(view, as_of):
        values = values_of(view.month.label)
        return pd.Series(values, index=view.keys()[:len(values)], dtype="float64")

    return interface.Feature(_label("WS06-NOISE"), compute)


NO_SPREAD = {"one value for every name": lambda label: [1.0] * 40,
             "one value a month, another each month": lambda label: [float(label[-2:])] * 40,
             "two values in a month of 19 names alone": lambda label: [1.0] * 18 + [2.0] if label == VALIDATION[2].label else [1.0] * 40,
             "a second value that is a blank": lambda label: [1.0] * 39 + [float("nan")]}


@pytest.mark.parametrize("universe", ["sp500", "sp400"])
@pytest.mark.parametrize("values_of", NO_SPREAD.values(), ids=NO_SPREAD.keys())
def test_a_feature_with_no_two_different_values_in_any_month_of_20_names_is_refused_and_no_run_is_used(folder, monkeypatch, universe, values_of):
    read: list = []
    door = returns.for_members
    monkeypatch.setattr(returns, "for_members", lambda *args, **more: read.append(1) or door(*args, **more))

    with pytest.raises(harness.TooFewValues, match="WS06-NOISE.*no month.*two different values among them.*No record is written.*Nothing is run"):
        harness.evaluate(_values_by_month(values_of), _config(VALIDATION, folder, universe=universe))

    assert read == [] and _git(folder, "status", "--porcelain") == ""
    assert harness.evaluate(_noise(), _config(VALIDATION, folder, universe=universe))["one_report_per_entry"]["this_run"] == 1


def test_one_month_of_20_names_with_two_different_values_is_enough_to_run(folder):
    feature = _values_by_month(lambda label: [1.0] * 19 + [2.0] if label == VALIDATION[2].label else [1.0] * 40)

    assert harness.evaluate(feature, _config(VALIDATION, folder))["by_horizon"][21]["ic"]["n_dates"] == 1


def _one_month_only() -> interface.Feature:
    """Twenty names, the minimum, in one month and none in the others: one rank IC, so a mean and no t."""
    return _names_a_month(lambda label: stats.MIN_NAMES if label == VALIDATION[2].label else 0)


def _the_other_value_has_no_return() -> interface.Feature:
    """Two different values in every month, so it is run; the one name with the second has no price file (`n30_has_no_file`),
    so the names with a return all have one value: no month has a rank IC, and only the returns could show it."""
    return interface.Feature(_label("WS06-NOISE"), lambda view, as_of: pd.Series({key: 2.0 if key == "N30" else 1.0 for key in view.keys()}))


@pytest.fixture()
def n30_has_no_file(monkeypatch) -> dict:
    """N30 is not among the first twenty names, which `_one_month_only` gives its values to."""
    _door(monkeypatch, {"N30": []})
    return {"refused": ("N30",)}


NO_HEADLINE_T = [("one month", _one_month_only, "1 month has a rank IC at 21 trading days, and a t needs two"),
                 ("no return for the other value", _the_other_value_has_no_return, "no month has a rank IC at 21 trading days")]


@pytest.mark.parametrize("feature, why", [case[1:] for case in NO_HEADLINE_T], ids=[case[0] for case in NO_HEADLINE_T])
def test_an_sp500_report_with_no_headline_t_is_written_whole_and_enters_the_fdr_family_with_a_p_of_1(folder, n30_has_no_file, feature, why):
    report = harness.evaluate(feature(), _config(VALIDATION, folder, lab=n30_has_no_file))

    json_path, md_path = written_by_evaluate(report, folder)
    saved, text = json.loads(json_path.read_text(encoding="utf-8")), md_path.read_text(encoding="utf-8")
    assert report["by_horizon"][21]["ic"]["t"] is None
    assert saved["fdr_input"]["p"] == 1.0 and saved["fdr_input"]["t"] is None and saved["fdr_input"]["outside_the_family"] is False
    assert why in saved["fdr_input"]["why"] and why in saved["no_headline_t"]
    assert saved["verdict_at_the_registered_tier"]["reads"] == "not shown"
    section = text.split("## Registered, and the verdict at the registered tier")[1].split("\n## ")[0]
    assert "NOT SHOWN" in section and "p = 1.0000" in section and "never left out" in section
    assert f"The headline has no t: {why}" in section
    assert "## 10. Known factors" in text                                                      # to its last section


@pytest.mark.parametrize("feature, why", [case[1:] for case in NO_HEADLINE_T], ids=[case[0] for case in NO_HEADLINE_T])
def test_an_sp400_report_with_no_headline_t_is_written_whole_and_says_why(folder, n30_has_no_file, feature, why):
    report = harness.evaluate(feature(), _config(VALIDATION, folder, universe="sp400", lab=n30_has_no_file))

    json_path, md_path = written_by_evaluate(report, folder)
    saved, text = json.loads(json_path.read_text(encoding="utf-8")), md_path.read_text(encoding="utf-8")
    assert report["by_horizon"][21]["ic"]["t"] is None and why in saved["no_headline_t"]
    section = text.split("## Registered, and the S&P 400's clause")[1].split("\n## ")[0]
    assert f"The headline has no t: {why}" in section and "The FDR step's input is not given here" in section
    assert saved["fdr_input"]["p"] is None                                                     # the family's test is the S&P 500's headline
    assert "## 10. Known factors" in text


def test_a_harness_check_with_no_headline_t_is_still_outside_the_family_and_its_report_does_not_say_it_enters(folder):
    feature = interface.Feature(_label("P1-NULL"), _one_month_only().compute)
    report = harness.evaluate(feature, _config(VALIDATION, folder))

    text = harness.markdown(report)
    assert report["fdr_input"]["outside_the_family"] is True and "never left out" not in text
    assert "The headline has no t: 1 month" in text and "outside the FDR family" in text


def test_a_report_with_a_headline_t_says_nothing_of_one_missing(folder):
    report = _the_run(folder)

    assert report["no_headline_t"] is None and "The headline has no t" not in harness.markdown(report)


# --- the written report -----------------------------------------------------------------------------------------------

def test_the_markdown_gives_the_entry_the_verdict_and_the_fdr_input_before_the_figures(folder):
    report = _the_run(folder)

    text = harness.markdown(report)

    section = text.split("## Registered, and the verdict at the registered tier")[1].split("\n## ")[0]
    assert text.index("## Registered, and the verdict at the registered tier") < text.index("## 1 and 2. Mean rank IC")
    assert "WS06-NOISE" in section and "ws_06.yaml" in section and report["registered"]["commit"][:7] in section
    assert "tier A" in section and "predicted sign +1" in section and "noise seed 6000001" in section
    assert "**The verdict at the registered tier (Tier A, both bars at 5%): NOT SHOWN.**" in section
    fdr = report["fdr_input"]
    assert "The FDR step's input" in section and f"p = {fdr['p']:.4f}" in section and "no verdict is taken from it" in section
    assert "outside the FDR family" not in section and "Section 6.4" in section


def test_a_sentence_of_the_written_report_keeps_its_capitals(folder):
    """Found in the known-null run of 12 Dec 2026: the first section read "The headline rank ic" and "the s&p 500
    (program.md section 6.4)". A sentence is started with a capital; the rest of it is left as it is written."""
    sp500 = harness.markdown(_the_run(folder))
    sp400 = harness.markdown(_the_run(folder, universe="sp400"))

    assert "The headline rank IC at 21 trading days, on every month, held to both bars at 5%" in sp500
    assert "The headline is judged in the S&P 500 (PROGRAM.md Section 6.4)" in sp500
    assert "For promotion PROGRAM.md Section 6.4 asks of the S&P 400 that the feature does not reverse" in sp400
    assert "A figure clears the bar only if its |t| is above the exact Student's bar AND above the noise bar" in sp500 and "(gate P1-G8;" in sp500
    assert "The rows PROGRAM.md Section 6.4 judges by their sign" in sp500 and "(gate P1-G9)" in sp500
    assert "against the exact Student's t at those dates less one" in sp500
    for lost in ("rank ic", "s&p", "program.md", "student's", "p1-g"):
        assert lost not in sp500 and lost not in sp400, lost


# --- the headline's table, "1 and 2. Mean rank IC" (the owner, 14 Dec 2026, session C3, his item 8 as he restated it) -------
# "the S&P 400's 21-day cell gives no verdict; the S&P 500's table shows the noise bar beside the Student's bar at 21
# trading days, so its "yes" can be read as both bars; a test holds that cell to both bars. JSON fields stay as they are."

def _headline_rows(text: str) -> dict:
    """The rows of the table "1 and 2. Mean rank IC", by holding period, each a dict keyed by the table's own head."""
    from tests.research.test_lab_harness import _cells

    section = text.split("## 1 and 2. Mean rank IC\n\n", 1)[1].split("\n\n", 1)[0]          # the first table only
    table = [line for line in section.splitlines() if line.startswith("| ")]
    head = _cells(table[0])
    return {row[0]: dict(zip(head, row)) for row in (_cells(line) for line in table[1:] if not line.startswith("|---"))}


def test_the_sp500s_headline_table_shows_the_noise_bar_beside_the_students_bar_at_21_trading_days(folder):
    report = _the_run(folder)
    rows = _headline_rows(harness.markdown(report))

    got = report["by_horizon"][21]["ic"]
    short = rows["21 trading days"]
    assert list(short).index("Noise bar") == list(short).index("Bar (Student's t)") + 1
    assert short["Bar (Student's t)"] == f"{got['t_bar']:.2f}" and short["Noise bar"] == f"{got['both_bars']['noise_bar']:.2f}"
    assert short["Clears the bar"] == ("yes" if got["both_bars"]["clears_both"] else "no")
    assert rows["63 trading days"]["Noise bar"] == "left out" and rows["63 trading days"]["Clears the bar"] == "no verdict"


def test_the_sp500s_headline_cell_is_held_to_both_bars_not_the_students_bar_alone(folder, monkeypatch):
    """A feature far beyond the Student's bar, held to a noise bar it cannot reach: the cell reads "no". By the
    Student's bar alone it would read "yes"."""
    made = harness._row_noise

    def far_noise(*args, **kwargs):                       # the headline's noise at a hold of one step: "every month"
        found = made(*args, **kwargs)
        if found is not None:
            found[placebo.EVERY_MONTH] = [500.0] * len(found[placebo.EVERY_MONTH])
        return found

    monkeypatch.setattr(harness, "_row_noise", far_noise)
    report = harness.evaluate(_planted("WS06-PLANTED"), _config(VALIDATION, folder))

    got = report["by_horizon"][21]["ic"]
    assert abs(got["t"]) > got["t_bar"] and got["both_bars"]["noise_bar"] > abs(got["t"])
    short = _headline_rows(harness.markdown(report))["21 trading days"]
    assert short["Clears the bar"] == "no" and short["Noise bar"] == f"{got['both_bars']['noise_bar']:.2f}"
    assert got["significant"] is False and got["significant_newey_west"] is False          # the JSON's fields: both bars


def test_the_sp400s_headline_table_gives_no_verdict_and_its_json_stays_as_it_is(folder):
    report = _the_run(folder, universe="sp400")
    text = harness.markdown(report)
    rows = _headline_rows(text)

    assert rows["21 trading days"]["Clears the bar"] == rows["252 trading days"]["Clears the bar"] == "no verdict"
    got = report["by_horizon"][21]["ic"]
    assert rows["21 trading days"]["Noise bar"] == f"{got['both_bars']['noise_bar']:.2f}"
    assert got["significant"] is got["both_bars"]["clears_both"]                              # the JSON is not changed
    assert "In the S&P 400's report this table gives no verdict at 21 trading days" in text


def test_the_sp400s_first_table_says_which_longer_holds_have_a_verdict_and_where_it_is(folder):
    """WS-06's place 9 (settled 23 Dec 2026): 63 and 126 trading days are judged, in the table "Both bars" further down, and the
    first table read as if nothing in the report were."""
    report = _the_run(folder, universe="sp400")
    text = harness.markdown(report)
    rows, both = _headline_rows(text), text.split("### Both bars", 1)[1].split("\n### ", 1)[0]

    judged = [hold for hold in (63, 126, 252) if (report["by_horizon"][hold]["ic"].get("non_overlapping") or {}).get("both_bars")]
    assert judged == [63, 126]
    assert [rows[f"{hold} trading days"]["Clears the bar"] for hold in judged] == ["a verdict, below"] * 2
    assert "63 and 126 trading days have a verdict, by both bars on the fixed offset: it is in the table \"Both bars\", below" in text
    for hold in judged:                                              # and it is there, "yes" or "no"
        row = next(line for line in both.splitlines() if line.startswith(f"| {hold} | the fixed offset"))
        assert row.rsplit("|", 2)[1].strip() == ("yes" if report["by_horizon"][hold]["ic"]["non_overlapping"]["both_bars"]["clears_both"] else "no")

    bare = copy.deepcopy(report)                                     # the control: a report with no verdict at them says nothing of one
    for hold in judged:
        bare["by_horizon"][hold]["ic"]["non_overlapping"].pop("both_bars")
    assert "a verdict, below" not in harness.markdown(bare) and "have a verdict, by both bars" not in harness.markdown(bare)


def test_the_sp500s_first_table_is_as_it_was(folder):
    text = harness.markdown(_the_run(folder))

    assert _headline_rows(text)["63 trading days"]["Clears the bar"] == "no verdict" and "a verdict, below" not in text


def test_the_markdown_of_a_tier_b_entry_names_half_a_percent(folder):
    text = harness.markdown(_the_run(folder, "WS06-PLANTED-B"))

    assert "**The verdict at the registered tier (Tier B, both bars at 0.5%): CLEARS BOTH BARS.**" in text


def test_a_report_made_from_the_registry_is_written_by_evaluate_and_reads_back(folder):
    report = _the_run(folder)

    results = folder.parents[1] / "research" / "workstreams" / "ws_06" / "results"     # the harness names a new feature's report (4.5)
    json_path, md_path = results / "WS06-NOISE_sp500.json", results / "WS06-NOISE_sp500.md"
    saved = json.loads(json_path.read_text(encoding="utf-8"))
    assert saved["registered"] == report["registered"]
    assert saved["verdict_at_the_registered_tier"]["reads"] == "not shown" and saved["fdr_input"]["p"] == pytest.approx(report["fdr_input"]["p"])
    assert "NOT SHOWN" in md_path.read_text(encoding="utf-8")


# --- the run's record (the owner, 20 Dec 2026, his ruling 2a on report 01c) -------------------------------------------------
# "Rank 1 (1.1, 2.5, 4.3): evaluate records the run before any figure is computed, and writes the report itself, to
# research/workstreams/ws_XX/results/ only. A run that stops partway counts as a run. An entry whose tier, sign or seed
# differ from the commit that first added it is refused." And: "Each probe of report 01c that got through for a finding
# becomes a test that now sees the refusal": for 1.1, R03, R04, R05, R07, R15 and R17 (audit2/part1_b_runs.py); for 2.6
# and 1.6 through `write`, T07 and T09. ws_XX is the registry file's own name: ws_06.yaml writes into
# research/workstreams/ws_06/results/, a lead's phase-1.yaml into research/workstreams/phase-1/results/.

_RESULTS = Path("research") / "workstreams" / "ws_06" / "results"


def _commit_all(folder, message: str = "the run's files") -> None:
    repo = folder.parents[1]
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", message)


def written_by_evaluate(report: dict, folder) -> tuple[Path, Path]:
    """(the JSON, the Markdown) evaluate wrote for a new feature's run, in the made-up working copy of `folder`."""
    json_path = folder.parents[1] / report["one_report_per_entry"]["report"]
    return json_path, json_path.with_suffix(".md")


def _a_new_process(monkeypatch) -> None:
    """What a second process starts with: no run of its own (harness._RUNS lives one process)."""
    monkeypatch.setattr(harness, "_RUNS", {})


def test_evaluate_writes_the_record_and_the_report_into_the_entrys_results_folder(folder):
    report = _the_run(folder)

    results = folder.parents[1] / _RESULTS
    assert sorted(path.name for path in results.iterdir()) == ["WS06-NOISE_sp500.json", "WS06-NOISE_sp500.md", "WS06-NOISE_sp500_noise1.json",
                                                              "WS06-NOISE_sp500_record1.json"]
    assert report["one_report_per_entry"]["report"] == (_RESULTS / "WS06-NOISE_sp500.json").as_posix()
    assert report["one_report_per_entry"]["record"] == (_RESULTS / "WS06-NOISE_sp500_record1.json").as_posix()
    record = json.loads((results / "WS06-NOISE_sp500_record1.json").read_text(encoding="utf-8"))
    assert (record["entry"], record["index"], record["run"]) == ("WS06-NOISE", "sp500", 1)
    assert record["commit"] == report["working_copy"]["commit"] == _git(folder.parents[1], "rev-parse", "HEAD")
    assert record["registered"] == report["registered"]


def test_the_record_says_when_it_was_written_as_the_code_does_it(folder, monkeypatch):
    """The owner, 23 Dec 2026, on place 6 of the eight of 22 Dec (CHANGELOG.md, "RUN 2"). The record said of itself "before any
    figure is computed", and the feature's values are made before it: what comes after it is the first return."""
    asked, values_made, returns_read = [], [], []
    write, read = harness.results.write_new, returns.for_members

    def seen(path, data, **more):
        if str(path).endswith("_record1.json"):
            values_made.append(len(asked)), returns_read.append(False)
        return write(path, data, **more)

    def after(*args, **kwargs):
        returns_read.append(True)
        return read(*args, **kwargs)

    monkeypatch.setattr(harness.results, "write_new", seen)
    monkeypatch.setattr(returns, "for_members", after)
    harness.evaluate(_noise(asked=asked), _config(VALIDATION, folder))

    assert values_made == [len(VALIDATION)] and returns_read[0] is False and True in returns_read
    said = json.loads((folder.parents[1] / _RESULTS / "WS06-NOISE_sp500_record1.json").read_text(encoding="utf-8"))["what_it_is"]
    assert "before any return is read" in said and "the feature's values are made before it" in said
    assert "before any figure is computed" not in said and "A run that stops partway counts as a run" in said


def test_a_leads_entry_is_written_into_its_own_files_folder(folder):
    _the_run(folder, "P1-NULL")

    results = folder.parents[1] / "research" / "workstreams" / "phase-1" / "results"
    assert sorted(path.name for path in results.iterdir()) == ["P1-NULL_sp500.json", "P1-NULL_sp500.md", "P1-NULL_sp500_noise1.json",
                                                              "P1-NULL_sp500_record1.json"]


def test_the_record_is_written_before_any_return_is_read_and_a_run_that_stops_partway_counts(folder, monkeypatch):
    def stops(*args, **kwargs):
        raise RuntimeError("stopped partway")

    monkeypatch.setattr(returns, "for_members", stops)
    with pytest.raises(RuntimeError, match="stopped partway"):
        harness.evaluate(_noise(), _config(VALIDATION, folder))

    results = folder.parents[1] / _RESULTS
    assert sorted(path.name for path in results.iterdir()) == ["WS06-NOISE_sp500_record1.json"]       # no report: no figure was made
    _commit_all(folder, "the record of a run that stopped")
    _a_new_process(monkeypatch)
    asked: list = []
    with pytest.raises(registry.NotRegistered, match="WS06-NOISE.*1 run.*one report per entry"):
        harness.evaluate(_noise(asked=asked), _config(VALIDATION, folder))
    assert asked == []


@pytest.mark.parametrize("change", ["none", "another name (R15)", "the verdict (T07)", "the commit (T09)"])
def test_write_refuses_a_new_features_report_wherever_it_is_sent(folder, tmp_path, change):
    """R04, R15, T07 and T09: a new feature's report written by hand, to another folder, under another name, or changed in
    memory first. evaluate has written it already; `write` writes none."""
    report = _the_run(folder)
    name = None
    if change == "another name (R15)":
        report["one_report_per_entry"]["name"] = name = "my_notes"
    elif change == "the verdict (T07)":
        report["verdict_at_the_registered_tier"].update({"reads": harness.CLEARS_BOTH, "clears_both": True})
    elif change == "the commit (T09)":
        report["working_copy"]["commit"] = "0" * 40

    for where in (tmp_path / "out", folder.parents[1] / "research" / "findings"):
        with pytest.raises(ValueError, match="evaluate writes a new feature's report itself"):
            harness.write(report, where, name)
        assert not where.exists()


def test_a_second_run_in_a_new_process_is_refused_by_the_record_on_disk(folder, monkeypatch):
    """R03 and R16: the first run's files are there and not committed."""
    _the_run(folder)
    _a_new_process(monkeypatch)
    asked: list = []

    with pytest.raises(registry.NotRegistered, match="WS06-NOISE.*1 run.*one report per entry"):
        harness.evaluate(_noise(asked=asked), _config(VALIDATION, folder))
    assert asked == []


def test_a_run_whose_report_was_deleted_before_any_commit_still_counts(folder, monkeypatch):
    """R05: the report's two files deleted before any commit; the record stays."""
    _the_run(folder)
    results = folder.parents[1] / _RESULTS
    (results / "WS06-NOISE_sp500.json").unlink()
    (results / "WS06-NOISE_sp500.md").unlink()
    _a_new_process(monkeypatch)

    with pytest.raises(registry.NotRegistered, match="WS06-NOISE.*1 run.*one report per entry"):
        harness.evaluate(_noise(), _config(VALIDATION, folder))


def test_a_run_whose_commit_was_taken_back_still_counts(folder, monkeypatch):
    """R07: the run's files committed, then the commit taken back (git reset --hard HEAD~1): git's reflog still has it."""
    _the_run(folder)
    _commit_all(folder)
    _git(folder.parents[1], "reset", "-q", "--hard", "HEAD~1")
    assert not (folder.parents[1] / _RESULTS).exists()
    _a_new_process(monkeypatch)

    with pytest.raises(registry.NotRegistered, match="WS06-NOISE.*1 run.*one report per entry"):
        harness.evaluate(_noise(), _config(VALIDATION, folder))


def test_two_runs_started_together_cannot_both_be_recorded(folder, monkeypatch):
    """R03, two processes at once: both count no earlier run; the second finds the first's record at its place and stops
    before any figure."""
    place = folder.parents[1] / _RESULTS / "WS06-NOISE_sp500_record1.json"
    noise = _noise()

    def while_the_values_are_made_another_process_records_its_run(view, as_of):
        if not place.exists():
            place.parent.mkdir(parents=True, exist_ok=True)
            place.write_text("{}\n", encoding="utf-8")
        return noise.compute(view, as_of)

    with pytest.raises(registry.NotRegistered, match="WS06-NOISE.*WS06-NOISE_sp500_record1.json is already there"):
        harness.evaluate(interface.Feature(noise.label, while_the_values_are_made_another_process_records_its_run), _config(VALIDATION, folder))

    assert not (folder.parents[1] / _RESULTS / "WS06-NOISE_sp500.json").exists()


def test_an_entry_whose_tier_and_sign_were_changed_after_it_was_first_added_is_refused(folder):
    """R17: the entry's tier and predicted sign changed from A, +1 to B, -1 and committed; run with the Label's sign -1."""
    path = folder / "ws_06.yaml"
    path.write_text(WS06.replace("    tier: A\n    predicted_sign: 1\n    noise_seed: 6000001", "    tier: B\n    predicted_sign: -1\n    noise_seed: 6000001"),
                    encoding="utf-8")
    _commit_all(folder, "the entry's tier and sign changed")
    asked: list = []

    with pytest.raises(registry.NotRegistered, match="WS06-NOISE: its tier is 'B'.*first added it"):
        harness.evaluate(_noise(sign=-1, asked=asked), _config(VALIDATION, folder))
    assert asked == [] and not (folder.parents[1] / _RESULTS).exists()


def test_a_report_left_under_its_own_name_is_refused_before_anything_is_computed(folder):
    """The lead's word names the earlier report under its own name, not renamed: the new report's place is taken."""
    _committed(folder, "research/workstreams/ws_06/results/WS06-NOISE_sp500.json")
    _committed(folder, "research/registry/phase-2.yaml", RUN_AGAIN.replace("WS06-NOISE_sp500_run1.json", "WS06-NOISE_sp500.json"))
    asked: list = []

    with pytest.raises(registry.NotRegistered, match="WS06-NOISE_sp500.json is already there.*_run"):
        harness.evaluate(_noise(asked=asked), _config(VALIDATION, folder))
    assert asked == []


# --- one report per entry, and the lead's word for a run again (the owner, 14 Dec 2026, 4.5 on report 01a) -----------------
# "One report per entry: the harness refuses a second run of an entry that has one; a run again is on the lead's
# recorded word only." His answer that day: "a dated block runs_again_<date> in a lead's registry file ... one line per
# entry and index with my words, the reason and the earlier report's new name, read only from a lead's file that git
# shows committed." An entry has a report in an index where a file named <ENTRY-ID>_<index>.json (or one renamed
# <ENTRY-ID>_<index>_runN.json) is under research/workstreams/ in the working copy or in git's history, or where the
# harness made one earlier in the same process.

def test_a_second_run_of_an_entry_in_one_index_is_refused_in_the_same_process(folder):
    _the_run(folder)
    _commit_all(folder)
    asked: list = []

    with pytest.raises(registry.NotRegistered, match="WS06-NOISE.*sp500.*one report per entry"):
        harness.evaluate(_noise(asked=asked), _config(VALIDATION, folder))

    assert asked == []
    assert harness.evaluate(_noise(), _config(VALIDATION, folder, universe="sp400"))["universe"] == "sp400"     # the other index: its own


def _committed(folder, relative: str, text: str = "{}") -> None:
    repo = folder.parents[1]
    path = repo / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", f"add {relative}")


@pytest.mark.parametrize("how", ["there", "renamed", "deleted"])
def test_an_entry_with_a_report_in_the_working_copy_or_in_git_is_refused(folder, how):
    repo = folder.parents[1]
    _committed(folder, "research/workstreams/ws_06/results/WS06-NOISE_sp500.json")
    if how == "renamed":
        _git(repo, "mv", "research/workstreams/ws_06/results/WS06-NOISE_sp500.json", "research/workstreams/ws_06/results/WS06-NOISE_sp500_run1.json")
        _git(repo, "commit", "-q", "-m", "renamed")
    elif how == "deleted":
        _git(repo, "rm", "-q", "research/workstreams/ws_06/results/WS06-NOISE_sp500.json")
        _git(repo, "commit", "-q", "-m", "deleted")
    asked: list = []

    with pytest.raises(registry.NotRegistered, match="WS06-NOISE.*1 run.*one report per entry"):
        harness.evaluate(_noise(asked=asked), _config(VALIDATION, folder))

    assert asked == []


# --- each index a run of its own (the owner, 14 Dec 2026, his word on session C2's finding) ---------------------------------
# "Each index is a run of its own. The run script takes the index; the session runs it for the S&P 500, commits that
# report (the hook is the check), then runs it for the S&P 400 and commits that. The clean working copy rule stays as
# built. ... Add a test that runs two indexes in one working copy as the skill now says (evaluate, write, commit,
# evaluate) and passes, and one that shows the old loop refused." Neither needs lab code: the harness is as built.
# Since 20 Dec 2026 (his ruling 2a) evaluate writes the report itself: evaluate, commit, evaluate, commit.

def test_two_indexes_in_one_working_copy_as_the_skill_now_says_evaluate_commit_evaluate(folder):
    repo = folder.parents[1]
    results = repo / _RESULTS

    first = harness.evaluate(_noise(), _config(VALIDATION, folder))
    _commit_all(folder, "the S&P 500's report")
    second = harness.evaluate(_noise(), _config(VALIDATION, folder, universe="sp400"))
    _commit_all(folder, "the S&P 400's report")

    assert second["universe"] == "sp400" and second["one_report_per_entry"]["this_run"] == 1
    assert second["working_copy"]["commit"] == _git(repo, "rev-parse", "HEAD~1") != first["working_copy"]["commit"]
    assert sorted(path.name for path in results.iterdir()) == [
        f"WS06-NOISE_{index}{end}" for index in ("sp400", "sp500") for end in (".json", ".md", "_noise1.json", "_record1.json")]
    assert _git(repo, "status", "--porcelain") == ""


def test_the_old_loop_evaluate_evaluate_is_refused_at_the_second_index(folder):
    """What P1-KNOWN-NULL-3's run met on 14 Dec 2026 (session C2): the first report, written into the working copy and
    not committed, leaves it unclean for the second index."""
    from research.lab import working_copy

    _the_run(folder)
    asked: list = []

    # git names a folder it holds nothing of by the folder alone ("?? research/workstreams/"); the run of 14 Dec, whose
    # results folder git held, was shown the two files.
    with pytest.raises(working_copy.UncleanWorkingCopy, match="not clean.*research/workstreams/") as refused:
        harness.evaluate(_noise(asked=asked), _config(VALIDATION, folder, universe="sp400"))

    assert asked == []
    # Since 22 Dec 2026 (the owner) the refusal names the run's three files and says to commit them and never to delete them.
    for name in ("WS06-NOISE_sp500.json", "WS06-NOISE_sp500.md", "WS06-NOISE_sp500_record1.json"):
        assert (_RESULTS / name).as_posix() in str(refused.value)
    assert "commit them; never delete, clean, stash or check them out" in str(refused.value)


# --- a stamp stops the session (the owner, 20 Dec 2026, his ruling 2h on report 01c) -----------------------------------------
# "On a stamp the session stops; the second index is not run until I rule." His ruling is a clears_<date> line in a lead's
# file: with it the entry goes back to "pre-registered" until its second index has run.

CLEARS = """workstream: phase-2
registered_on: 2026-12-20
clears_20_dec_2026:
  WS06-PLANTED:
    sp500:
      his_words: "WS06-PLANTED's S&P 500 report is cleared."
      reason: a made-up reason
      report: research/workstreams/ws_06/results/WS06-PLANTED_sp500.json
"""


@pytest.mark.parametrize("first, second", [("sp500", "sp400"), ("sp400", "sp500")])
def test_the_second_index_is_not_run_after_a_stamp_until_the_lead_clears_it(folder, first, second):
    stamped = _the_run(folder, "WS06-PLANTED", first)
    _commit_all(folder)
    assert stamped["stamp"] and stamped["may_be_recorded_as_tested"] is False
    before = _git(folder, "rev-parse", "HEAD")

    with pytest.raises(registry.NotRegistered, match=f"WS06-PLANTED.*WS06-PLANTED_{first}.json.*stamped.*the session stops.*{second}.*clears_<date>"):
        harness.evaluate(_planted("WS06-PLANTED"), _config(VALIDATION, folder, universe=second))
    assert _git(folder, "status", "--porcelain") == "" and _git(folder, "rev-parse", "HEAD") == before           # no record: no run used

    _committed(folder, "research/registry/phase-2.yaml", CLEARS.replace("sp500", first))
    # The entry goes back to "pre-registered" with words that say one index has run (the owner, 22 Dec 2026; the skill's step 11).
    entry = "noise_seed: 6000004\n    status: pre-registered\n    n_variants_tried: 0\n    result: "
    assert f"{entry}not run\n" in WS06
    _committed(folder, "research/registry/ws_06.yaml",
               WS06.replace(f"{entry}not run\n", f'{entry}"not run in the {second}; the {first} run, stamped and cleared"\n'))
    report = harness.evaluate(_planted("WS06-PLANTED"), _config(VALIDATION, folder, universe=second))
    assert report["universe"] == second and report["one_report_per_entry"]["this_run"] == 1


def test_a_clearance_of_another_report_does_not_let_the_second_index_run(folder):
    _the_run(folder, "WS06-PLANTED")
    _commit_all(folder)
    _committed(folder, "research/registry/phase-2.yaml", CLEARS.replace("PLANTED_sp500.json", "PLANTED_sp500_run1.json"))

    with pytest.raises(registry.NotRegistered, match="the session stops"):
        harness.evaluate(_planted("WS06-PLANTED"), _config(VALIDATION, folder, universe="sp400"))


def test_a_stamped_report_renamed_for_a_run_again_still_stops_the_second_index(folder):
    repo = folder.parents[1]
    _the_run(folder, "WS06-PLANTED")
    _commit_all(folder)
    _git(repo, "mv", (_RESULTS / "WS06-PLANTED_sp500.json").as_posix(), (_RESULTS / "WS06-PLANTED_sp500_run1.json").as_posix())
    _git(repo, "commit", "-q", "-m", "renamed")

    with pytest.raises(registry.NotRegistered, match="WS06-PLANTED_sp500_run1.json.*the session stops"):
        harness.evaluate(_planted("WS06-PLANTED"), _config(VALIDATION, folder, universe="sp400"))


def test_the_refusal_of_a_suspect_entry_says_what_follows_the_leads_word(folder):
    _committed(folder, "research/registry/ws_06.yaml", WS06.replace("noise_seed: 6000001\n    status: pre-registered",
                                                                    "noise_seed: 6000001\n    status: 'suspect: with the lead'"))

    with pytest.raises(registry.NotRegistered, match="clears_<date>.*\"pre-registered\" again"):
        harness.evaluate(_noise(), _config(VALIDATION, folder))


RUN_AGAIN = """workstream: phase-2
registered_on: 2026-12-20
runs_again_20_dec_2026:
  WS06-NOISE:
    sp500:
      his_words: "Run WS06-NOISE again in the S&P 500."
      reason: a made-up reason
      earlier_report: research/workstreams/ws_06/results/WS06-NOISE_sp500_run1.json
"""


def _ran_once_and_renamed(folder) -> None:
    repo = folder.parents[1]
    _committed(folder, "research/workstreams/ws_06/results/WS06-NOISE_sp500.json")
    _git(repo, "mv", "research/workstreams/ws_06/results/WS06-NOISE_sp500.json", "research/workstreams/ws_06/results/WS06-NOISE_sp500_run1.json")
    _git(repo, "commit", "-q", "-m", "the earlier report renamed")


def test_a_run_again_on_the_leads_recorded_word_is_made_and_the_report_says_so(folder):
    _ran_once_and_renamed(folder)
    _committed(folder, "research/registry/phase-2.yaml", RUN_AGAIN)

    report = harness.evaluate(_noise(), _config(VALIDATION, folder))

    got = report["one_report_per_entry"]
    assert (got["earlier_reports"], got["this_run"], got["name"]) == (1, 2, "WS06-NOISE_sp500")
    assert got["runs_again_recorded"] == registry.runs_again("WS06-NOISE", "sp500")
    assert ("Run 2 of WS06-NOISE in the sp500, on the lead's recorded word (phase-2.yaml, runs_again_20_dec_2026): "
            "\"Run WS06-NOISE again in the S&P 500.\"") in harness.markdown(report)


def test_the_first_run_of_an_entry_says_so(folder):
    report = _the_run(folder)

    assert report["one_report_per_entry"] == {"name": "WS06-NOISE_sp500", "earlier_reports": 0, "runs_again_recorded": [], "this_run": 1,
                                              "report": (_RESULTS / "WS06-NOISE_sp500.json").as_posix(),
                                              "record": (_RESULTS / "WS06-NOISE_sp500_record1.json").as_posix()}
    assert "Run 1 of WS06-NOISE in the sp500." in harness.markdown(report)


def test_one_line_of_the_leads_word_allows_one_more_run_only(folder):
    repo = folder.parents[1]
    _ran_once_and_renamed(folder)
    _committed(folder, "research/workstreams/ws_06/results/WS06-NOISE_sp500.json")
    _git(repo, "mv", "research/workstreams/ws_06/results/WS06-NOISE_sp500.json", "research/workstreams/ws_06/results/WS06-NOISE_sp500_run2.json")
    _git(repo, "commit", "-q", "-m", "the second report renamed")
    _committed(folder, "research/registry/phase-2.yaml", RUN_AGAIN)

    with pytest.raises(registry.NotRegistered, match="2 run.*1 run again"):
        harness.evaluate(_noise(), _config(VALIDATION, folder))


def test_a_run_again_whose_earlier_report_is_not_where_the_lead_says_is_refused(folder):
    _committed(folder, "research/workstreams/ws_06/results/WS06-NOISE_sp500.json")
    _committed(folder, "research/registry/phase-2.yaml", RUN_AGAIN)          # the earlier report was never renamed

    with pytest.raises(registry.NotRegistered, match="WS06-NOISE_sp500_run1.json.*not there"):
        harness.evaluate(_noise(), _config(VALIDATION, folder))


def test_the_same_line_in_a_file_named_like_a_leads_allows_nothing(folder):
    """R13 of report 01c: the word written by the workstream itself, in a phase-9.yaml of its own (the owner, 20 Dec 2026, 2g)."""
    _ran_once_and_renamed(folder)
    _committed(folder, "research/registry/phase-9.yaml", RUN_AGAIN.replace("phase-2", "phase-9"))
    asked: list = []

    with pytest.raises(registry.NotRegistered, match="1 run.*one report per entry"):
        harness.evaluate(_noise(asked=asked), _config(VALIDATION, folder))
    assert asked == []


def test_the_same_line_in_a_workstreams_file_allows_nothing(folder):
    _ran_once_and_renamed(folder)
    _committed(folder, "research/registry/ws_06.yaml", WS06 + RUN_AGAIN.split("registered_on: 2026-12-20\n")[1])

    with pytest.raises(registry.NotRegistered, match="one report per entry"):
        harness.evaluate(_noise(), _config(VALIDATION, folder))
