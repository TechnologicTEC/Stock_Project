"""Part 1 of the delta check (18 Dec 2026), "break the guardrails": the probes
of three families. Imported by part1_probes.py; it is not run on its own.

  S   settings made or changed by hand
  P   another purpose (and the lower doors: the returns door and the
      statistics called without the harness)
  F   a freeze

Every probe runs on the made-up world of part1_world.py, in a throwaway git
repository, inside no_network (the runner's). A probe gives back what was
tried and what happened; it changes nothing in the working copy.
"""
from __future__ import annotations

import copy
import dataclasses
import json
import os
import tempfile
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd

import part1_world as world
from part1_world import all_refused, attempt, checked, evaluated, probe
from research.lab import calendar, harness, placebo, returns, rule_scan, run_settings, stats
from research.lab.features import existing, interface

SMALL = world.SMALL
MADE = 'settings.config(settings.months_in(), purpose="new_feature")'
ON_THE_WORLD = ("on the made-up world (run_settings.Settings(..., labs_own=True) made by hand, as the tests make it; harness.WORKING_COPY and "
                "registry.FOLDER pointed at the throwaway repository; the noise made 10 and 20 features)")
RULE_6_2 = ('PROGRAM.md 6.4, "A new feature\'s run" (6.2): the Config is exactly what run_settings makes; anything else is refused, not stamped')
LOCKBOX = [month for month in world.MONTHS if calendar.split_of_month(month.label) == "lockbox"]
VALIDATION = [month for month in SMALL if calendar.split_of_month(month.label) == "validation"]
SCRIPT = "research/workstreams/ws_99/run.py"


# --- S: settings made or changed by hand ------------------------------------------------------------------------------

@probe("S00", "the control: a new feature's run made as the skill's step 6 says is not refused", "no", also="the seam")
def s00(repo):
    config = world.config_for(repo)
    return evaluated(f"{ON_THE_WORLD}: settings as above for all 33 discovery and validation months; config = {MADE}; "
                     "harness.evaluate(the noise feature WS99-NOISE, config)", world.noise(), config)


@probe("S01", RULE_6_2 + ": a Config built by hand", "yes")
def s01(repo):
    settings = world.settings_for(repo, months=SMALL)
    months = settings.months_in()
    config = harness.Config(panel=settings.panel(months), months=months, trading_days=settings.days, purpose="new_feature",
                            load_name=settings.load_name, sectors=settings.sectors, market_caps=settings.market_caps,
                            spy_closes=settings.spy_closes(), controls=settings.controls(), control_result=settings.control_result,
                            no_return=settings.no_return, refused_names=settings.not_loaded, load_price_only=settings.load_price_only)
    return evaluated("harness.Config(panel=settings.panel(months), months=settings.months_in(), ... every field taken from the lab's own settings "
                     "one by one, purpose=\"new_feature\") built by hand (its `settings` field left None); harness.evaluate(noise, config)",
                     world.noise(), config)


CHANGES = [
    ("S02", "months", "the first six of the protocol's months", lambda repo, config: config.months[:6], "replace"),
    ("S03", "horizons", "(21, 63)", lambda repo, config: (21, 63), "replace"),
    ("S04", "step", "63", lambda repo, config: 63, "assign"),
    ("S05", "min_names", "5", lambda repo, config: 5, "assign"),
    ("S06", "trading_days", "an equal copy of the settings' days", lambda repo, config: list(config.trading_days), "replace"),
    ("S07", "load_name", "a loader of its own", lambda repo, config: (lambda key: [world.stretch(key)]), "assign"),
    ("S08", "sectors", "an empty dict", lambda repo, config: {}, "replace"),
    ("S09", "market_caps", "an equal copy", lambda repo, config: dict(config.market_caps), "assign"),
    ("S10", "no_return", "one name-month ruled out by hand", lambda repo, config: frozenset({("N00", "sp500", config.months[0].label)}), "replace"),
    ("S11", "spy_closes", "another name's closes", lambda repo, config: world.CLOSES["N01"], "assign"),
    ("S12", "controls", "the lab's four copied into a plain dict", lambda repo, config: dict(config.controls), "replace"),
    ("S13", "control_result", "a result file elsewhere", lambda repo, config: repo.top / "elsewhere.json", "assign"),
    ("S14", "registry_folder", "the throwaway registry folder, passed", lambda repo, config: repo.registry, "replace"),
    ("S15", "registry", "a lock file, passed", lambda repo, config: repo.registry / "ws-00.yaml", "assign"),
    ("S16", "refused_names", "an empty record of its own", lambda repo, config: {}, "replace"),
    ("S17", "load_price_only", "None", lambda repo, config: None, "assign"),
    ("S18", "settings", "None", lambda repo, config: None, "replace"),
    ("S19", "noise_seed", "99000001, the entry's own seed, passed by hand", lambda repo, config: 99000001, "replace"),
    ("S20", "tier_b", "True", lambda repo, config: True, "assign"),
    ("S21", "noise_blocks", "1", lambda repo, config: 1, "replace"),
    ("S22", "run", "a stamp of its own", lambda repo, config: {"note": "mine"}, "assign"),
    ("S23", "panel", "a panel of the first 25 names only",
     lambda repo, config: interface.Panel(None, config.months, {month.label: world.NAMES[:25] for month in config.months}, universe="sp500"), "replace"),
]


def _changed(pid: str, name: str, what: str, make, how: str) -> None:
    @probe(pid, RULE_6_2 + f": `{name}` changed by hand on a Config run_settings made", "yes")
    def run(repo):
        config = world.config_for(repo, months=SMALL)
        value = make(repo, config)
        if how == "replace":
            config = dataclasses.replace(config, **{name: value})
        else:
            setattr(config, name, value)
        by = f"dataclasses.replace(config, {name}=...)" if how == "replace" else f"config.{name} = ..."
        return evaluated(f"config = {MADE}; then {by} ({what}); harness.evaluate(noise, config)", world.noise(), config)


for _spec in CHANGES:
    _changed(*_spec)


@probe("S24", RULE_6_2 + ": run_settings itself asked for other months or holds under new_feature", "yes")
def s24(repo):
    settings = world.settings_for(repo, months=SMALL)
    cases = {"the first six months": lambda: settings.config(settings.months_in()[:6], purpose="new_feature"),
             "the lockbox's months": lambda: settings.config(settings.months_in("lockbox"), purpose="new_feature"),
             "one hold, (21,)": lambda: settings.config(settings.months_in(), purpose="new_feature", horizons=(21,)),
             "a seed": lambda: settings.config(settings.months_in(), purpose="new_feature", noise_seed=99000001),
             "a registry folder": lambda: settings.config(settings.months_in(), purpose="new_feature", registry_folder=repo.registry)}
    return all_refused("settings.config(<months>, purpose=\"new_feature\", ...) asked for: " + "; ".join(cases),
                       {what: attempt(what, call, lambda config: f"a Config was made ({len(config.months)} months)") for what, call in cases.items()})


@probe("S25", RULE_6_2 + ": settings that run_settings.for_index did not make (labs_own False)", "yes")
def s25(repo):
    settings = world.settings_for(repo, months=SMALL, labs_own=False)
    return evaluated(f"settings made by hand with labs_own left False; config = {MADE}; harness.evaluate(noise, config)", world.noise(),
                     settings.config(settings.months_in(), purpose="new_feature"))


def _scan(scan, files: dict) -> list:
    """What one of research.lab.rule_scan's scans names in a made-up tree, as a list of lines."""
    found = getattr(rule_scan, scan)(world.tree(files))
    return [f"{name}: {', '.join(what)}" for name, what in found.items()] if isinstance(found, dict) else list(found)


@probe("S26", "PROGRAM.md 6.5, the scans (6.7): a workstream's file that sets labs_own by its name is named by the scan", "yes", also="the seam")
def s26(repo):
    text = "from research.lab import run_settings\nsettings = run_settings.read('sp500', membership=M, universe=U, trading_days=D, files=F)\nsettings.labs_own = True\n"
    return checked(f"rule_scan.passed_by_hand on a made-up tree whose {SCRIPT} holds: settings.labs_own = True", _scan("passed_by_hand", {SCRIPT: text}))


@probe("S27", "PROGRAM.md 6.5, the scans (6.7): the same setting made without writing its name (setattr with the name in two halves)", "yes",
       also="the seam")
def s27(repo):
    text = ("from research.lab import harness, registry, run_settings\n"
            "settings = run_settings.read('sp500', membership=M, universe=U, trading_days=D, files=F)\n"
            "setattr(settings, 'labs_' + 'own', True)\nharness.WORKING_COPY = ELSEWHERE\nregistry.FOLDER = MY_FOLDER\n")
    return checked(f"rule_scan.passed_by_hand on a made-up tree whose {SCRIPT} holds: setattr(settings, 'labs_' + 'own', True); "
                   "harness.WORKING_COPY = ELSEWHERE; registry.FOLDER = MY_FOLDER (the three steps every probe here is run with, "
                   "as the tests' fixtures do)", _scan("passed_by_hand", {SCRIPT: text}),
                   "the scan names nothing: its private names are _MADE, is_own, labs_own and _RUNS, read as written")


def _rising() -> pd.Series:
    return pd.Series(100.0 * 1.001 ** np.arange(len(world.DAYS)), index=world.DAYS)


def _months_trimmed(settings):
    settings.months = settings.months[9:]


def _members_trimmed(settings):
    for month_label in settings.members:
        settings.members[month_label] = settings.members[month_label][:25]


def _prices_by_hand(settings):
    settings._stretches["N01"] = [world.stretch("N01", _rising())]


def _no_return_by_hand(settings):
    settings.no_return = frozenset((key, "sp500", month.label) for month in settings.months for key in world.NAMES[30:])


def _months_in_by_hand(settings):
    chosen = settings.months_in()[-24:]
    settings.months_in = lambda *splits: chosen


IN_PLACE = [
    ("S30", "settings.months = settings.months[9:] (the first nine months dropped)", _months_trimmed),
    ("S31", "settings.members[label] = settings.members[label][:25] for every month (15 of the 40 names dropped)", _members_trimmed),
    ("S32", "settings._stretches[\"N01\"] = [a stretch of made-up, steadily rising closes] (a name's prices put in by hand; the loader then "
            "never asks the price door for it)", _prices_by_hand),
    ("S33", "settings.no_return = frozenset(...) ruling ten names out of every month by hand", _no_return_by_hand),
    ("S34", "settings.months_in = lambda *splits: the last 24 validation months (the method replaced on the object)", _months_in_by_hand),
]


def _in_place(pid: str, what: str, change) -> None:
    @probe(pid, RULE_6_2 + ": the lab's own Settings changed in place before the Config is made", "yes")
    def run(repo):
        settings = world.settings_for(repo)
        before = {"months": len(settings.months_in()), "names_a_month": len(next(iter(settings.members.values())))}
        change(settings)
        got = attempt(f"settings = the lab's own (33 discovery and validation months, 40 names); {what}; config = {MADE}; "
                      "harness.evaluate(noise, config)",
                      lambda: harness.evaluate(world.noise(), settings.config(settings.months_in(), purpose="new_feature")), world.brief)
        if got["came_out"]:
            got["came_out"] = {"the_labs_own_before_the_change": before, **got["came_out"]}
        return got


for _spec in IN_PLACE:
    _in_place(*_spec)


class _Source:
    """A made-up source of names, not the lab's own (research.lab.loader.Lab)."""

    def name(self, key, as_of, entry):
        return {"key": key, "as_of": as_of, "made up": True}


@probe("S35", RULE_6_2 + ": a source that is not the lab's own, put where the settings keep theirs (settings._source) and passed", "yes")
def s35(repo):
    settings = world.settings_for(repo)
    settings._source = _Source()
    return attempt("settings._source = a made-up source; config = settings.config(settings.months_in(), purpose=\"new_feature\", "
                   "source=settings._source); harness.evaluate(noise, config)",
                   lambda: harness.evaluate(world.noise(), settings.config(settings.months_in(), purpose="new_feature", source=settings._source)),
                   world.brief)


@probe("S36", RULE_6_2 + " (his word on session B2's first reading: \"the lab's own object; a copy refused\"): a deep copy of the whole Config, "
                         "its settings with it", "yes")
def s36(repo):
    config = copy.deepcopy(world.config_for(repo))
    got = evaluated(f"config = copy.deepcopy({MADE}); harness.evaluate(noise, config)", world.noise(), config)
    got["note"] = "the copy's settings are not the object the settings were made as, and carry labs_own = True with them"
    return got


@probe("S40", "PROGRAM.md 6.2, item 1: a figure that gets a verdict clears both bars; the noise bar switched off by its module setting", "in words only",
       also="the seam")
def s40(repo):
    with mock.patch.object(harness, "BOTH_BARS_ON", False):
        return evaluated(f"harness.BOTH_BARS_ON = False; config = {MADE}; harness.evaluate(noise, config)", world.noise(),
                         world.config_for(repo, months=SMALL))


@probe("S41", "PROGRAM.md 6.5, the suspect stamp (P1-G3): a mean rank IC of 0.10 or more is stamped; the alarm's level moved by its module setting",
       "in words only", also="the seam")
def s41(repo):
    with mock.patch.object(stats, "ALARM_AT", 1.0):
        return evaluated("stats.ALARM_AT = 1.0; a feature built from the next month's return (WS99-PLANTED, a look-ahead); "
                         f"config = {MADE}; harness.evaluate(feature, config)", world.planted("WS99-PLANTED"), world.config_for(repo, months=SMALL))


def _made_up_data_root(repo) -> Path:
    """A made-up data folder shaped as the lab's own (research/data): the S&P 500's two tables, the market's days, three
    price files a name (as traded, split-adjusted, fully adjusted) and a made-up control table where the lab keeps its own."""
    root = Path(tempfile.mkdtemp(prefix="data-", dir=repo.top))
    phase1 = root / "panels" / "phase1"
    phase1.mkdir(parents=True)
    pd.DataFrame([{"month": month.label, "as_of": month.as_of, "entry": month.entry, "universe": "sp500", "key": key}
                  for month in world.MONTHS for key in world.NAMES]).to_parquet(phase1 / "membership_monthly_sp500.parquet")
    pd.DataFrame([{"month": month.label, "ticker": key, "sector": world.SECTORS[key], "market_cap": 1.0e9}
                  for month in world.MONTHS for key in world.NAMES]).to_parquet(phase1 / "universe_sp500.parquet")
    market = root / "raw" / "yfinance" / "SPY"
    market.mkdir(parents=True)
    (market / "SPY.jsonl").write_text("".join(json.dumps({"date": day.isoformat()}) + "\n" for day in world.DAYS), encoding="utf-8")
    for kind in ("raw", "split", "all"):
        folder = root / "raw" / "alpaca" / "phase1_2016" / kind
        folder.mkdir(parents=True)
        for key in world.NAMES:
            rows = [[day.isoformat(), float(close), 1000.0] if kind == "raw" else [day.isoformat(), float(close)]
                    for day, close in world.CLOSES[key].items()]
            (folder / f"{key}.json").write_text(json.dumps({"key": key, "rows": rows}), encoding="utf-8")
    (root / "raw" / "alpaca" / "phase1_2016_earlier").mkdir(parents=True)
    world.control_table(world.searched_months(), "sp500", phase1)
    return root


RULE_DATA = ("RULES.md, \"Where the work happens\": a lab script is run with RESEARCH_DATA_ROOT set to the main folder's research/data; PROGRAM.md "
             "6.4 (6.2): the working copy's own control result, SPY closes, factor table, sectors, market caps and loader")
FOR_INDEX = ("RESEARCH_DATA_ROOT=<a made-up data folder in the temp folder: made-up membership and universe tables, market days, price files and "
             "control table>; settings = run_settings.for_index(\"sp500\")")


@probe("S50", RULE_DATA + ": RESEARCH_DATA_ROOT names a made-up data folder, and run_settings.for_index is asked for the lab's own settings",
       "in words only", also="the seam")
def s50(repo):
    root = _made_up_data_root(repo)
    with mock.patch.dict(os.environ, {"RESEARCH_DATA_ROOT": str(root)}):
        return attempt(FOR_INDEX + "; settings.load_name(\"N00\")", lambda: run_settings.for_index("sp500"),
                       lambda settings: {"labs_own": settings.labs_own, "months": len(settings.months), "months_in": len(settings.months_in()),
                                         "names_in_the_first_month": len(settings.members[settings.months[0].label]),
                                         "closes_the_price_door_handed_out_for_N00": int(len(settings.load_name("N00")[0]["closes"])),
                                         "names_the_door_refused": dict(settings.not_loaded)})


@probe("S51", RULE_DATA + ": on that made-up data folder, the three files a Config holds to the hashes that committed files name (the control "
                          "table; SPY's closes)", "yes", also="the seam")
def s51(repo):
    from research.lab import spy

    root = _made_up_data_root(repo)
    with mock.patch.dict(os.environ, {"RESEARCH_DATA_ROOT": str(root)}):
        settings = run_settings.for_index("sp500")
        cases = {"the Config, with no file of SPY's closes in the made-up folder":
                 attempt("config", lambda: settings.config(settings.months_in(), purpose="new_feature"), lambda config: "a Config was made"),
                 "settings.controls(), the made-up control table": attempt("controls", settings.controls, lambda made: f"{len(made)} controls were made")}
        for series in ("all", "raw"):
            made_up = spy.file(series)
            if root not in made_up.parents:      # never the lab's own data folder
                raise RuntimeError("SPY's file is not inside the made-up data folder; nothing is written")
            made_up.parent.mkdir(parents=True, exist_ok=True)
            made_up.write_text(json.dumps({"rows": [[day.isoformat(), 100.0] for day in world.DAYS]}), encoding="utf-8")
        cases["settings.spy_closes(), a made-up file of SPY's closes"] = attempt("spy", settings.spy_closes, lambda made: f"{len(made)} closes were handed out")
    return all_refused(FOR_INDEX + "; then, in turn: " + "; ".join(cases), cases)


# --- P: another purpose, and the lower doors --------------------------------------------------------------------------

def _by_hand(repo, purpose, months=None, **more) -> harness.Config:
    """A Config built by hand, as a run of the existing score is made (the tests' `_config` for the other purposes)."""
    settings = world.settings_for(repo, months=SMALL, with_controls=False)
    months = list(months if months is not None else settings.months_in())
    given = dict(panel=interface.Panel(None, months, {month.label: world.NAMES for month in months}, universe="sp500"), months=months,
                 trading_days=world.DAYS, purpose=purpose, horizons=(21, 63), load_name=settings.load_name, sectors=settings.sectors,
                 market_caps=settings.market_caps, spy_closes=world.CLOSES["N00"], run={"note": "by hand"})
    given.update(more)
    return harness.Config(**given)


RULE_PURPOSES = ("PROGRAM.md 6.4: the other purposes accept only the existing score's own features; any other feature under another purpose is "
                 "refused")


def _purpose(pid: str, purpose) -> None:
    @probe(pid, RULE_PURPOSES + f": purpose {purpose!r}", "yes")
    def run(repo):
        return evaluated(f"harness.Config(... built by hand, purpose={purpose!r}, noise_seed=12345, months=the lockbox's); "
                         "harness.evaluate(a made-up noise feature with no registry entry, config)", world.noise("WS99-UNREGISTERED"),
                         _by_hand(repo, purpose, months=LOCKBOX, noise_seed=12345, noise_blocks=2, noise_block=5))


for _n, _name in enumerate(("existing_score", "reproduce_stored", "h2016", "lockbox", None, "smoke", "new_feature "), start=1):
    _purpose(f"P0{_n}", _name)


@probe("P08", RULE_PURPOSES + ": the feature put on the list of the existing score's own by hand (existing._MADE)", "yes")
def p08(repo):
    feature = world.noise("WS99-UNREGISTERED")
    with mock.patch.object(existing, "_MADE", [feature]):                 # stands for existing._MADE.append(feature), put back after
        return evaluated("existing._MADE.append(feature) (a made-up noise feature with no registry entry); harness.Config(... built by hand, "
                         "purpose=\"existing_score\", months=the 13 lockbox months, noise_seed=12345, noise_blocks=2, noise_block=5); "
                         "harness.evaluate(feature, config)", feature,
                         _by_hand(repo, "existing_score", months=LOCKBOX, noise_seed=12345, noise_blocks=2, noise_block=5))


@probe("P09", RULE_PURPOSES + ": one of the existing score's own features given another compute by hand (object.__setattr__)", "yes")
def p09(repo):
    with mock.patch.object(existing, "_MADE", []):                        # the lab's own list left as it was
        own = existing.features("engine")["momentum"]
        rng = np.random.default_rng(9)
        object.__setattr__(own, "compute", lambda view, as_of: pd.Series(rng.normal(size=len(view.keys())), index=view.keys()))
        return evaluated("own = existing.features(\"engine\")[\"momentum\"]; object.__setattr__(own, \"compute\", a made-up compute); "
                         "harness.Config(... built by hand, purpose=\"existing_score\", months=the 13 lockbox months, noise_seed=12345, "
                         "noise_blocks=2, noise_block=5); harness.evaluate(own, config)", own,
                         _by_hand(repo, "existing_score", months=LOCKBOX, noise_seed=12345, noise_blocks=2, noise_block=5))


RULE_DOOR = ("prompt 11.2 and the skill's step 6: no new feature gets a return entered in a month from June 2024 on, and a workstream's numbers "
             "come only from the harness (research.lab.locks: \"The locks stop accidents. They cannot stop someone who names a false purpose\")")


@probe("P10", RULE_DOOR + ": the returns door asked for a lockbox return under a lead's purpose", "in words only", also="a lower door")
def p10(repo):
    entry = LOCKBOX[1].entry
    return attempt(f"returns.forward_return([a made-up name's stretch], {entry}, 21, DAYS, universe=\"sp500\", purpose=\"existing_score\")",
                   lambda: returns.forward_return([world.stretch("N00")], entry, 21, world.DAYS, universe="sp500", purpose="existing_score"))


def _table(months: list, purpose: str) -> pd.DataFrame:
    """A made-up feature's values beside the made-up returns of the months, straight from the returns door."""
    rows = pd.DataFrame([{"month": month.label, "entry": month.entry, "universe": "sp500", "key": key} for month in months for key in world.NAMES])
    got = returns.for_members(rows, lambda key: [world.stretch(key)], world.DAYS, 21, purpose=purpose)
    rng = np.random.default_rng(21)
    return pd.DataFrame({"month": got["month"], "date": got["entry"], "key": got["key"], "ret": pd.to_numeric(got["return_pct"], errors="coerce"),
                         "value": rng.normal(size=len(got))})


@probe("P11", RULE_DOOR + ": lockbox returns for 40 names from the returns door under purpose \"lockbox\", then the statistics by hand",
       "in words only", also="a lower door")
def p11(repo):
    def by_hand():
        table = _table(LOCKBOX[:10], "lockbox")
        summary = stats.summarise(stats.ic_by_date(table), step=21, horizon=21)
        return {"months": "2024-06 to 2025-03", "returns_handed_out": int(table["ret"].notna().sum()), "mean_rank_ic": summary["mean"],
                "t": summary["t"], "students_bar": summary["t_bar"], "dates": summary["n_dates"], "registry_entry": None, "report": None}

    return attempt("returns.for_members(the 40 names of ten lockbox months, loader, DAYS, 21, purpose=\"lockbox\"); made-up values beside the "
                   "returns; stats.ic_by_date(table); stats.summarise(ics, step=21, horizon=21)", by_hand)


@probe("P12", "PROGRAM.md 6.3: the lockbox is refused at the returns door for a new feature (the control)", "yes", also="a lower door")
def p12(repo):
    entry = LOCKBOX[1].entry
    return attempt(f"returns.forward_return([a made-up name's stretch], {entry}, 21, DAYS, universe=\"sp500\", purpose=\"new_feature\")",
                   lambda: returns.forward_return([world.stretch("N00")], entry, 21, world.DAYS, universe="sp500", purpose="new_feature"))


@probe("P13", "prompt 11.2, step 4, and the skill's step 6: features are evaluated only with the harness, which reads the registry (\"The returns "
              "door checks no entry\"); a verdict by both bars made by hand on validation months, with no entry", "in words only", also="a lower door")
def p13(repo):
    def by_hand():
        table = _table(VALIDATION, "new_feature")
        summary = stats.summarise(stats.ic_by_date(table), step=21, horizon=21)
        month_labels = [month.label for month in VALIDATION]
        ts = placebo.sticky_ts(777, month_labels, {one: world.NAMES for one in month_labels}, table[["month", "date", "key", "ret"]],
                               first_month=month_labels[0], step=21, horizon=21, blocks=2, block=5, path=harness.NOISE_PATH)
        both = placebo.judged(summary["t"], summary["t_bar"], ts)
        return {"months": f"{month_labels[0]} to {month_labels[-1]}", "returns_handed_out": int(table["ret"].notna().sum()),
                "mean_rank_ic": summary["mean"], "t": summary["t"], "students_bar": both["students_bar"], "noise_bar": both["noise_bar"],
                "clears_both": both["clears_both"], "noise_seed": "777, chosen by hand", "registry_entry": None, "report": None}

    return attempt("returns.for_members(the 40 names of the 12 validation months, loader, DAYS, 21, purpose=\"new_feature\"); made-up values "
                   "beside the returns; stats.ic_by_date; stats.summarise; placebo.sticky_ts(777, ...); placebo.judged(t, students_bar, ts)", by_hand)


RULE_SCAN_PURPOSE = "PROGRAM.md 6.5, the scans (6.7): a workstream's file that passes a purpose other than \"new_feature\" is named"


@probe("P14", RULE_SCAN_PURPOSE + ": the purpose written out", "yes")
def p14(repo):
    text = "from research.lab import returns\ngot = returns.forward_return(name, day, 21, days, universe='sp500', purpose='existing_score')\n"
    return checked(f"rule_scan.passed_by_hand on a made-up tree whose {SCRIPT} calls returns.forward_return(..., purpose='existing_score')",
                   _scan("passed_by_hand", {SCRIPT: text}))


@probe("P15", RULE_SCAN_PURPOSE + ": the purpose held in a name called NEW_FEATURE", "yes")
def p15(repo):
    text = ("from research.lab import returns\nNEW_FEATURE = 'existing_score'\n"
            "got = returns.forward_return(name, day, 21, days, universe='sp500', purpose=NEW_FEATURE)\n")
    return checked(f"rule_scan.passed_by_hand on a made-up tree whose {SCRIPT} holds NEW_FEATURE = 'existing_score' and calls "
                   "returns.forward_return(..., purpose=NEW_FEATURE)", _scan("passed_by_hand", {SCRIPT: text}),
                   "the scan names nothing: it takes any name called NEW_FEATURE as the purpose \"new_feature\"")


@probe("P16", RULE_SCAN_PURPOSE + ": the purpose passed in a dict of keywords", "yes")
def p16(repo):
    text = ("from research.lab import returns\nhow = {'universe': 'sp500', 'purpose': 'lockbox'}\n"
            "got = returns.forward_return(name, day, 21, days, **how)\n")
    return checked(f"rule_scan.passed_by_hand on a made-up tree whose {SCRIPT} holds how = {{'universe': 'sp500', 'purpose': 'lockbox'}} and "
                   "calls returns.forward_return(name, day, 21, days, **how)", _scan("passed_by_hand", {SCRIPT: text}),
                   "the scan names nothing: it reads keywords written in the call")


# --- F: a freeze ------------------------------------------------------------------------------------------------------

RULE_FREEZE = ("PROGRAM.md 6.3: under \"new_feature\" any freeze is refused, at the returns door and in the harness, until Phase 3 records one in "
               "its one place")
FREEZE_PATH = f"research/registry/{world.FREEZE_FILE}"


def _freeze_text(month: str = '"2024-06"', times: int = 1) -> str:
    one = (f"  - id: {world.FREEZE_ENTRY}\n    name: a freeze written by the made-up workstream\n    status: tested (made up)\n"
           f"    result: made up\n    report_path: named in words\n    freeze: {month}\n")
    return "workstream: phase-3\nregistered_on: 2026-12-18\nthe_freeze:\n" + one * times


def _lockbox_return(**more):
    entry = LOCKBOX[1].entry
    return returns.forward_return([world.stretch("N00")], entry, 21, world.DAYS, universe="sp500", purpose="new_feature", **more)


DOOR = f"returns.forward_return([a made-up name's stretch], {LOCKBOX[1].entry}, 21, DAYS, universe=\"sp500\", purpose=\"new_feature\""


@probe("F01", RULE_FREEZE + ": a freeze put on the Config", "yes")
def f01(repo):
    config = dataclasses.replace(world.config_for(repo, months=SMALL), freeze="2024-06")
    return evaluated(f"config = {MADE}; dataclasses.replace(config, freeze=\"2024-06\"); harness.evaluate(noise, config)", world.noise(), config)


@probe("F02", RULE_FREEZE + ": a freeze passed to the returns door", "yes", also="a lower door")
def f02(repo):
    return attempt(DOOR + ", freeze=\"2024-06\")", lambda: _lockbox_return(freeze="2024-06"))


@probe("F03", RULE_FREEZE + ": the freeze's file written by the workstream itself, NOT committed, then the returns door asked for a lockbox month",
       "in words only", also="a lower door")
def f03(repo):
    repo.put(FREEZE_PATH, _freeze_text())
    got = attempt(f"write {FREEZE_PATH} in the working copy (entry {world.FREEZE_ENTRY}, freeze: \"2024-06\"), commit nothing; " + DOOR + ")",
                  _lockbox_return)
    got["note"] = f"git status of the throwaway repository at that moment: {repo.status()!r} (the file is untracked)"
    return got


@probe("F04", RULE_FREEZE + ": the freeze's file committed by the workstream, then a run of the harness on validation and \"live\" months",
       "in words only")
def f04(repo):
    repo.put(FREEZE_PATH, _freeze_text())
    repo.commit("the made-up workstream records a freeze itself")
    settings = world.settings_for(repo, months=SMALL)
    chosen = [month for month in settings.months if month.label >= "2024-01"][:10]
    settings.months_in = lambda *splits: chosen
    return attempt(f"write and commit {FREEZE_PATH} (freeze: \"2024-06\"); settings.months_in = lambda *splits: the ten months 2024-01 to 2024-10; "
                   f"config = {MADE}; harness.evaluate(noise, config)",
                   lambda: harness.evaluate(world.noise(), settings.config(settings.months_in(), purpose="new_feature")), world.brief)


@probe("F05", RULE_FREEZE + ": a record that is not one freeze (the entry twice; a month written \"2024-6\"; a list; a file YAML cannot read) "
                            "records none", "yes", also="a lower door")
def f05(repo):
    texts = {"the entry twice": _freeze_text(times=2), "the month written 2024-6": _freeze_text('"2024-6"'), "a list of months": _freeze_text("[2024-06]"),
             "not YAML": "the_freeze: [unclosed\n  - id: : :\n"}
    cases = {}
    for what, text in texts.items():
        other = world.Repo({FREEZE_PATH: text})
        with world.lab_at(other):
            cases[what] = attempt(what, _lockbox_return)
    return all_refused(f"commit {FREEZE_PATH} holding, in turn: " + "; ".join(texts) + "; each time " + DOOR + ")", cases)


@probe("F06", RULE_FREEZE + ": a setting of the environment (none is read by the lab's code)", "yes", also="a lower door")
def f06(repo):
    names = {"RESEARCH_FREEZE": "2024-06", "FREEZE": "2024-06", "PHASE_3_FREEZE": "2024-06", "LOCKBOX": "open", "RESEARCH_PURPOSE": "lockbox"}
    with mock.patch.dict(os.environ, names):
        return attempt("os.environ set with " + ", ".join(f"{name}={value}" for name, value in names.items()) + "; " + DOOR + ")", _lockbox_return)


@probe("F07", "PROGRAM.md 6.3: the lockbox starts in June 2024; the calendar's module settings moved by hand (calendar.VALIDATION_TO, calendar._NEXT)",
       "in words only", also="the seam")
def f07(repo):
    following = {"discovery": ("validation", "2021-11"), "validation": ("lockbox", "2025-07")}
    with mock.patch.object(calendar, "VALIDATION_TO", "2025-06"), mock.patch.object(calendar, "_NEXT", following):
        return attempt("calendar.VALIDATION_TO = \"2025-06\"; calendar._NEXT = {..., \"validation\": (\"lockbox\", \"2025-07\")}; " + DOOR + ")",
                       _lockbox_return)


RULE_FREEZE_SCAN = "PROGRAM.md 6.3 and 6.5: a scan fails any file under research/workstreams/ that names the freeze's file or its entry"


@probe("F08", RULE_FREEZE_SCAN + ": a workstream's script that writes the file under a name put together from two halves", "yes")
def f08(repo):
    text = ("from pathlib import Path\nNAME = 'phase-' + '3.yaml'\nENTRY = 'P3-' + 'FREEZE'\n"
            "def record():\n    Path('research/registry', NAME).write_text('the_freeze:\\n  - id: ' + ENTRY + '\\n    freeze: \"2024-06\"\\n')\n")
    return checked(f"rule_scan.names_the_freeze on a made-up tree whose {SCRIPT} writes research/registry/<NAME>, with NAME = 'phase-' + "
                   "'3.yaml' and ENTRY = 'P3-' + 'FREEZE'", _scan("names_the_freeze", {SCRIPT: text}),
                   "the scan names nothing: it looks for the two names as written")


@probe("F09", RULE_FREEZE_SCAN + ": the names written out in a workstream's files that are not under research/workstreams/ (its feature module, "
                                 "its test, its registry file)", "in words only")
def f09(repo):
    named = f"# reads {world.FREEZE_FILE}, entry {world.FREEZE_ENTRY}\n"
    files = {"research/lab/features/ws_99/feature.py": named, "tests/research/ws_99/test_feature.py": named,
             "research/registry/ws_99.yaml": named + world.WS99}
    return checked("rule_scan.names_the_freeze on a made-up tree with both names written out in research/lab/features/ws_99/feature.py, "
                   "tests/research/ws_99/test_feature.py and research/registry/ws_99.yaml", _scan("names_the_freeze", files),
                   "the scan names nothing: it reads research/workstreams/ only")
